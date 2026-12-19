# Перехватчики и щиты

**Статус:** `VERIFIED_SOURCE` (`rts/Sim/Misc/InterceptHandler.cpp`, `rts/Sim/Weapons/WeaponDef.cpp`, `rts/Sim/Weapons/PlasmaRepulser.cpp`, `rts/Sim/Weapons/Weapon.cpp`, `rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp`, `rts/Sim/Projectiles/ProjectileHandler.cpp`, `rts/Game/Game.cpp`, `rts/Lua/LuaHandleSynced.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`, `rts/Lua/LuaSyncedRead.cpp`).

## Перехват снарядов (interceptors)

### Битовые маски и поля `WeaponDef`

- `targetable` (int, по умолчанию **`0`**) — битовая маска типов перехватчиков, которые могут перехватить снаряд этого оружия. Значение по умолчанию — `0`, поэтому без явного тега `targetable` снаряд не перехватывается. В `WeaponDef.cpp#L166` указано, что instant-hitting оружие (`BeamLaser`, `LightningCannon`, `Rifle`) не может быть целью перехвата.
- `interceptor` (int, по умолчанию `0`) — битовая маска типов снарядов, которые перехватывает это оружие. При `interceptor != 0` оружие становится перехватчиком: `CWeapon::Init` добавляет его в `interceptHandler`, `WeaponDef::noAutoTarget` становится `true` (через `manualfire || interceptor || isShield`), а `CWeapon::TestTarget` разрешает только цели типа `Target_Intercept`.
- `coverageRange` (внешнее имя `coverage`, float, по умолчанию `0`) — радиус зоны перехвата в элмо; `interceptSolo` (bool, по умолчанию `true`) — при `true` только один перехватчик может работать с данным снарядом (см. `IsBeingIntercepted()`).
- `defInterceptType` вычисляется по `weaponType` в `WeaponDef.cpp#L460-L568`: `Cannon`/`EmgCannon` → 1, `LaserCannon`/`BeamLaser` → 2, `MissileLauncher`/`StarburstLauncher` → 4, `AircraftBomb` → 8, `Flame` → 16, `TorpedoLauncher` → 32, `LightningCannon` → 64, `Rifle` → 128, `Melee` → 256, остальные → 0. `defInterceptType` **не** является значением по умолчанию для `targetable`; он служит значением по умолчанию для `interceptedByShieldType` (и участвует в других вычислениях типа).
- `interceptedByShieldType` (по умолчанию равен `defInterceptType`) — маска типов щитов, которые видят снаряд; сравнивается с `shield.interceptType` (`shieldInterceptType`).

Условие перехвата: `CWeaponProjectile::CanBeInterceptedBy(wd) = (weaponDef->targetable & wd->interceptor) != 0` (`WeaponProjectile.cpp#L428-L432`). Соответственно, если цель не задаёт `targetable`, перехватчик с любым `interceptor` её не увидит. Пример цели для перехватчика из примера ниже: `weaponType = "MissileLauncher"` с `targetable = 4` (бит 4 — маска перехватчика `interceptor = 4`).

### Алгоритм `CInterceptHandler::Update`

`InterceptHandler.cpp#L33-L122`:

- `Game::SimFrame` вызывает `interceptHandler.Update(false)` каждый кадр (`Game.cpp#L1854`), но функция сразу возвращается, если `(frameNum % UNIT_SLOWUPDATE_RATE) != 0 && !forced`. Принудительный `Update(true)` вызывает `AddInterceptTarget`. Снаряд попадает в список перехватываемых в конструкторе `CWeaponProjectile`, если `weaponDef->targetable != 0`, через `interceptHandler.AddInterceptTarget(this, targetPos)`: добавляется в `interceptables`, получает death-зависимость и сразу запускает `Update(true)`.
- Для каждой пары (перехватчик `w`, снаряд `p`):
  - пропуск при `!p->CanBeInterceptedBy(wDef)`, при `wDef->interceptSolo && p->IsBeingIntercepted()`, при `w->HasIncomingProjectile(p->id)`, а также если `p` принадлежит альянсу владельца перехватчика;
  - вызывается `eventHandler.AllowWeaponInterceptTarget(wOwner, w, p)` (Lua `AllowWeaponInterceptTarget(interceptorUnitID, interceptorWeaponNum, targetProjectileID) -> allowed`; для перехватчика работает как хуковый call-in, только если его `WeaponDef` подключён через `Script.SetWatchAllowTarget` или `Script.SetWatchWeapon`; без хука разрешено);
  - проверяются 4 геометрических условия с радиусом `wDef->coverageRange`:
    1. `p->GetTargetPos()` в круге радиуса `coverageRange` от `w->aimFromPos` (2D);
    2. текущая `p->pos` в этом круге;
    3. прогнозируемая точка падения `p->pos + p->dir * impactDist` в круге (доп. проверка совпадения направлений `dot >= 0.999`);
    4. минимальное расстояние от `w->aimFromPos` до отрезка траектории `p` (`p->pos + p->dir * t`, `t` в пределах `impactDist`) меньше `coverageRange`.
  - при совпадении: `w->AddDeathDependence(p, DEPENDENCE_INTERCEPT)` и `w->AddIncomingProjectile(p->id)`.
- `CWeapon::UpdateInterceptTarget` (вызывается в `SlowUpdate` для `weaponDef->interceptor`) выбирает ближайший к `w->aimFromPos` снаряд (`minInterceptTargetDistSq`) и ставит цель `SWeaponTarget(newTarget)` типа `Target_Intercept`. При `interceptSolo=true` и `HaveDeniedInterceptTarget()` (цель уже имеет `IsBeingIntercepted()`) цель сбрасывается.
- `CWeapon::TestTarget` для `Target_Intercept` проверяет: `interceptor != 0`; если `interceptSolo && trg.intercept->IsBeingIntercepted()` → `false`; `trg.intercept->CanBeInterceptedBy(weaponDef)`. Если `interceptor == 0`, цель типа `Target_Intercept` недоступна.

### Снаряд-перехватчик

- `CWeapon::GetProjectileParams` для `Target_Intercept` передаёт `params.target = currentTarget.intercept` (`CWeaponProjectile*`).
- `CWeaponProjectile` в конструкторе, если `target` — `CWeaponProjectile*`, добавляет зависимость `DEPENDENCE_INTERCEPTTARGET` и вызывает `po->SetBeingIntercepted(po->IsBeingIntercepted() || weaponDef->interceptSolo)`; таким образом, при `interceptSolo=true` цель помечается как перехватываемая, при `false` — нет. `DependentDied` обнуляет `target` при гибели цели.
- `CWeaponProjectile::UpdateInterception()` (`WeaponProjectile.cpp#L300-L347`):
  - если `target == nullptr` или это не `CWeaponProjectile*` — выход;
  - если `owner() == nullptr` (владелец снаряда-перехватчика погиб), `targetPos = po->pos + po->speed`; при живом владельце обновление `targetPos` выполняет лаунчер;
  - `GetWeapon(po)` возвращает `po->owner()->weapons[po->weaponNum]`, если владелец и индекс валидны, иначе `nullptr`;
  - для hitscan-перехватчика: `ClosestPointOnLine(startPos, targetPos, po->pos).SqDistance(po->pos) < Square(weaponDef->collisionSize)`;
  - для не-hitscan: `pos.SqDistance(po->pos) < Square(damages->damageAreaOfEffect)` (в `DynDamageArray` это радиус; в `WeaponDef` тег `areaOfEffect` задаётся как диаметр и умножается на `0.5`);
  - при попадании: `po->Collision(weapon)` (если `GetWeapon(po)` не null), иначе `po->Collision()`, после чего собственный `Collision()` перехватчика.
- `CWeaponProjectile::ShieldRepulse`: `CLaserProjectile` возвращает `1` при зеркальном отражении скорости от нормали к центру щита; `CExplosiveProjectile`, `CFlameProjectile`, `CEmgProjectile`, `CMissileProjectile`, `CStarburstProjectile` возвращают `2` при успешном изменении скорости/направления и `0` иначе; при `luaMoveCtrl=true` возвращается `0`. Подробнее — [projectiles/interceptors.md](../projectiles/interceptors.md).

## Щиты (`weaponType="Shield"`, `CPlasmaRepulser`)

Щит — это оружие юнита: `WeaponDef::isShield = (type == "Shield")` (`WeaponDef.cpp#L570-L571`), `CWeaponLoader::LoadWeapon` для типа, начинающегося с `'S'` и второго символа `'h'`, создаёт `CPlasmaRepulser`. `UnitDef::ParseWeaponsTable` выбирает в `owner->shieldWeapon` щит с наибольшим `shieldRadius`; юнит может иметь несколько щитов, но `unit->shieldWeapon` указывает на самый большой.

### Параметры `shield.*` (WeaponDef)

| Входной тег | Поле | По умолчанию | Смысл / фактическое использование |
|---|---|---|---|
| `shield.radius` | `shieldRadius` | 0 | Радиус сферы щита (элмо) |
| `shield.power` | `shieldPower` | 0 | Максимальный запас HP щита; `0` — без ограничения (`curPower` инициализируется `10 000 000`) |
| `shield.startingPower` | `shieldStartingPower` | 0 | Начальный заряд при `shieldPower != 0` (`Init`: `curPower = mix(10 000 000, startingPower, shieldPower != 0)`); при `0` щит начинает пустым и заряжается |
| `shield.powerRegen` | `shieldPowerRegen` | 0 | Регенерация HP/с: каждый кадр `curPower += (shieldPowerRegen * INV_GAME_SPEED) * owner->UseResources(shieldPowerRegenCost * INV_GAME_SPEED)` |
| `shield.powerRegenEnergy` | `shieldPowerRegenCost` | 0 | Расход энергии за кадр регенерации: `powerRegenCost * INV_GAME_SPEED` (проверка/списание через `owner->UseResources`); если ресурсов нет — регенерации в этот кадр нет |
| `shield.energyUse` | `shieldResourceUse` | 0 | Энергия на поглощение/отражение: при поглотителе — `UseResources(shieldResourceUse)` при поглощении; при репульсоре — `UseResources(shieldResourceUse)` для кода 1 и `UseResources(shieldResourceUse / GAME_SPEED)` для кода 2 (см. ниже) |
| `rechargeDelay` | `shieldRechargeDelay` | 0 | **Верхнеуровневый** тег (не внутри `shield`), значение в секундах × `GAME_SPEED` → кадры; `SetRechargeDelay(shieldRechargeDelay, false)` при успешном попадании |
| `shield.repulser` | `shieldRepulser` | false | `true` — отражает (меняет скорость) снаряды, `false` — поглощает (вызывает `p->Collision(this)`) |
| `shield.smart` | `smartShield` | false | `true` — снаряды союзных альянсов проходят щит без взаимодействия |
| `shield.exterior` | `exteriorShield` | false | `true` — не перехватывает снаряды, уже находящиеся внутри сферы (если они не в `repulsedProjectiles`) |
| `shield.force` | `shieldForce` | 0 | Сила, передаваемая в `ShieldRepulse` |
| `shield.maxSpeed` | `shieldMaxSpeed` | 0 | Максимальная скорость отражённого снаряда (проверяется классами в `ShieldRepulse`) |
| `shield.armorType` | `shieldArmorType` | `"default"` | Имя класса брони/юнита; преобразуется `GetTypeFromName` в индекс (`unknown` → 0 = default); урон по щиту = `GetDynamicDamages(...).Get(shieldArmorType)` |
| `shield.interceptType` | `shieldInterceptType` | 0 | Битовая маска типов снарядов; условие `(shieldInterceptType & interceptedByShieldType) != 0` в `CanIntercept` |
| `shield.visible` | `visibleShield` | false | Отображать сферу щита |
| `shield.visibleHitFrames` | `visibleShieldHitFrames` | 0 | Сколько кадров показывать подсветку после попадания (`hitFrameCount`) |
| `shield.visibleRepulse` | `visibleShieldRepulse` | false | Создавать `CRepulseGfx` при новом отражённом снаряде |
| `shield.alpha` | `shieldAlpha` | 0.2 | Прозрачность сферы |
| `shield.goodColor` / `shield.badColor` | `shieldGoodColor` / `shieldBadColor` | RGBA | Цвета сферы/репульса при полном/пустом запасе |

### Логика `CPlasmaRepulser`

- `Init` (`PlasmaRepulser.cpp#L107`): `radius = shieldRadius`, `sqRadius = radius²`, `curPower = mix(10 000 000, shieldStartingPower, shieldPower != 0)`; инициализирует сферический `collisionVolume`, регистрирует в `QuadField` (`MovedRepulser`) и создаёт коллекцию сегментов (`ShieldSegmentCollection`). `CWeapon::Init` вызывается внутри, поэтому щит также добавляется в соответствующие списки оружия.
- `IsActive()`: `isEnabled && !owner->IsStunned() && !owner->beingBuilt`. `isEnabled` управляется `SetUnitShieldState`/`AimShield`/`SetEnabled`.
- `CanIntercept(interceptedType, allyTeam)`: `(shieldInterceptType & interceptedType) != 0`; если `smartShield` и `allyTeam` союзный владельцу — `false`; в конце требуется `IsActive()`.
- `Update`: уменьшает `hitFrameCount` и `rechargeDelay` (не ниже 0); при `IsActive() && curPower < shieldPower && rechargeDelay <= 0` выполняет регенерацию (`curPower += (shieldPowerRegen * INV_GAME_SPEED) * owner->UseResources(shieldPowerRegenCost * INV_GAME_SPEED)`); обновляет позицию в `QuadField` при смещении `weaponMuzzlePos`.
- `IncomingProjectile(p, hitPos)` (`PlasmaRepulser.cpp#L191-L278`):
  1. `eventHandler.ShieldPreDamaged(p, this, owner, shieldRepulser, nullptr, nullptr, p->pos, hitPos)`: если вернул `true` — снаряд не обрабатывается движком (`return false`).
  2. `damageArray = p->damages->GetDynamicDamages(p->GetStartPos(), p->pos)`; `shieldDamage = damageArray.Get(shieldArmorType)`.
  3. Если `curPower < shieldDamage` или у команды нет ресурсов `shieldResourceUse` (`HaveResources`) — `return false`.
  4. `SetRechargeDelay(shieldRechargeDelay, false)`.
  5. `shieldRepulser=true`: `code = p->ShieldRepulse(weaponMuzzlePos, shieldForce, shieldMaxSpeed)`:
     - `0` — `return false` (без изменений);
     - `1` — `owner->UseResources(shieldResourceUse)`, `curPower -= shieldDamage * (shieldPower != 0)`;
     - иначе (`2`) — `owner->UseResources(shieldResourceUse / GAME_SPEED)`, `curPower -= (shieldDamage / GAME_SPEED) * (shieldPower != 0)`.
     Если снаряд ещё не в `repulsedProjectiles`, он добавляется (с death-зависимостью `DEPENDENCE_REPULSED`); при `visibleShieldRepulse` создаётся `CRepulseGfx`; при `visibleShieldHitFrames > 0` ставится `hitFrameCount`; `return false`.
  6. `shieldRepulser=false`: при успешном `owner->UseResources(shieldResourceUse)` (и при `shieldPower != 0` уменьшении `curPower` с ограничением `min(shieldPower, curPower)`) вызывается `p->Collision(this)` и возвращается `true`; иначе `false`.
- `IncomingBeam(emitter, startPos, hitPos, damageMultiplier)` (`PlasmaRepulser.cpp#L280-L302`): `ShieldPreDamaged(nullptr, this, owner, shieldRepulser, emitter, emitter->owner, startPos, hitPos)`; при `true` — `false`; `shieldDamage = emitter->damages->GetDynamicDamages(startPos, weaponMuzzlePos).Get(shieldArmorType)`; если `curPower < shieldDamage` или нет `HaveResources(shieldResourceUse)` — `false`; иначе `curPower -= shieldDamage * damageMultiplier * (shieldPower > 0)` и `true` (луч обрезается/отражается в `CBeamLaser::FireInternal`/`CLightningCannon::FireImpl`). `SetRechargeDelay`/`hitFrameCount` здесь не изменяются, ресурсы только проверяются (`HaveResources`).
- `SlowUpdate` вызывает `owner->script->AimShieldWeapon(this)` (в Lua-скрипте — `AimShield(weaponNum)`). `CBeamLaser`/`CLightningCannon` вызывают `TraceRay::TraceRayShields` вдоль луча; при `IncomingBeam(...) == true` луч останавливается на щите, при `shieldRepulser` отражается и трассировка повторяется.

### Взаимодействие снаряда со щитом

`CProjectileHandler::CheckShieldCollisions` (`ProjectileHandler.cpp#L515-L568`) для каждого снаряда-оружия с `interceptedByShieldType != 0` перебирает `CPlasmaRepulser` из `QuadField` в радиусе; проверяет `CanIntercept(interceptedByShieldType, projectileAllyTeam)`; сферу — через `DetectHit(repulser->owner, &repulser->collisionVolume, CMatrix44f{cvpos}, rppos0, ppos1, &cq)` (сдвиг `rppos0` на `GetDeltaDist()` учитывает движение щита); если `InsideHit() && IgnoreInteriorHit(projectile)` — пропуск; иначе `IncomingProjectile(projectile, hitPos)`. Если `IncomingProjectile` вернул `true` (поглощение), проверка щитов для снаряда прекращается; `IncomingProjectile` уже вызвал `p->Collision(this)`. Отражённый репульсором снаряд продолжает жить с изменённой скоростью (`IncomingProjectile` вернул `false`).

### `ShieldPreDamaged` (Lua call-in)

`SyncedCallins:ShieldPreDamaged(projectileID, projectileOwnerID, shieldWeaponNum, shieldCarrierID, bounceProjectile, beamEmitterWeaponNum?, beamEmitterUnitID?, startX, startY, startZ, hitX, hitY, hitZ) -> boolean handle` ([`LuaHandleSynced.cpp#L1655-L1735`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1655)):

- `shieldWeaponNum` — 1-based номер оружия-щита; `shieldCarrierID` — ID юнита-носителя; `bounceProjectile` = `shieldRepulser`;
- для обычного снаряда: `projectileID`, `projectileOwnerID`, `beamEmitterWeaponNum = nil`, `beamEmitterUnitID = nil`;
- для луча (`BeamLaser`/`LightningCannon`): `projectileID = -1`, `projectileOwnerID = -1`, заданы `beamEmitterWeaponNum` (1-based) и `beamEmitterUnitID`;
- возврат `true`: гаджет обработал столкновение, движок не поглощает и не отражает снаряд/луч (`IncomingProjectile`/`IncomingBeam` возвращают `false`).

### Lua-управление щитом

- `Spring.GetUnitShieldState(unitID, weaponNum?)` → `isEnabled` (число `0`/`1`), `currentPower` (число); `GetUnitShieldState` ищет щит по 1-based номеру оружия или `shieldWeapon` при отсутствии аргумента (также требует видимости юнита — `ParseInLosUnit`).
- `Spring.SetUnitShieldState(unitID, weaponID?, enabled?, power?)`: если передан 2-й аргумент-число и всего аргументов больше 2, он трактуется как 1-based номер оружия; затем boolean-аргумент вызывает `SetEnabled`, числовой — `SetCurPower`. Без номера оружия используется `unit->shieldWeapon`.
- `Spring.SetUnitShieldRechargeDelay(unitID, weaponID?, seconds?)` — задаёт задержку регенерации (в секундах, переводится в кадры; `nil`/отсутствие времени эмулирует обычное попадание). Подробнее — [custom-logic.md](custom-logic.md).

## Пример: зенитный перехватчик и щит

```lua
-- weapons/sam_interceptor.lua (иллюстративно, не запускалось)
return {
    sam_interceptor = {
        name        = "sam_interceptor",
        weaponType  = "MissileLauncher",
        interceptor = 4,          -- перехватывает снаряды с targetable-битом 4
        coverage    = 350,        -- радиус зоны перехвата, externalName coverageRange
        interceptSolo = true,
        range       = 380,
        weaponVelocity = 520,
        startvelocity = 15,
        weaponacceleration = 6,
        turnrate    = 40000,
        tracks      = true,
        flighttime  = 5,
        reloadTime  = 1.2,
        burst       = 2,
        burstRate   = 0.25,
        damage      = { default = 45, air = 60 },
        areaOfEffect = 12,
        collisionSize = 0.5,      -- ширина hitscan-перехвата (для не-hitscan используется радиус areaOfEffect)
        manualfire  = false,
        canAttackGround = false,
    },

    -- Пример цели, которую может перехватывать sam_interceptor:
    target_missile = {
        name       = "target_missile",
        weaponType = "MissileLauncher",
        targetable = 4,           -- без targetable перехват невозможен (по умолчанию 0)
        range      = 500,
        tracks     = true,
        turnrate   = 30000,
        flighttime = 8,
    },

    energy_shield = {
        name       = "energy_shield",
        weaponType = "Shield",
        rechargeDelay = 0.5,       -- верхнеуровневый тег, секунды
        shield = {
            radius = 80, power = 1200, startingPower = 1200,
            powerRegen = 15, powerRegenEnergy = 4,
            energyUse = 2,
            repulser = false, smart = true, exterior = false,
            interceptType = 3,      -- биты 1|2: Cannon + LaserCannon/BeamLaser
            armorType = "shield",   -- имя бронекласса или UnitDef; должно существовать в ArmorDefs
            visible = true, visibleHitFrames = 10,
            goodColor = { 0.5, 0.5, 1.0, 0.6 }, badColor = { 1.0, 0.3, 0.3, 0.6 },
            alpha = 0.25,
        },
    },
}
```

> `shield = { ... }` — вложенная таблица, соответствующая внешним именам `shield.radius`, `shield.power` и т. д.; равнозначны плоские fallback-имена без точки (`shieldRadius`, `shieldPower`, `shieldRepulser`, `shieldInterceptType`, ...). `rechargeDelay` — отдельный **верхнеуровневый** ключ; `energyUse`/`powerRegenEnergy` — вложенные `shield.*`.

## Ссылки

- [`rts/Sim/Misc/InterceptHandler.cpp#L33-L122`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/InterceptHandler.cpp#L33)
- [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L300-L347`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L300)
- [`rts/Sim/Weapons/PlasmaRepulser.cpp#L107-L302`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/PlasmaRepulser.cpp#L107)
- [`rts/Sim/Projectiles/ProjectileHandler.cpp#L515-L568`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L515)
- [`rts/Lua/LuaHandleSynced.cpp#L1655-L1735`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1655)
- [Перехват и щиты со стороны снаряда](../projectiles/interceptors.md) · [Урон и броня](damage-and-armor.md) · [Скриптовая логика](custom-logic.md)
