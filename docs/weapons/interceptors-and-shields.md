# Перехватчики и щиты

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`rts/Sim/Misc/InterceptHandler.cpp`, `rts/Sim/Weapons/WeaponDef.cpp`, `rts/Sim/Weapons/PlasmaRepulser.cpp`, `rts/Sim/Weapons/Weapon.cpp`, `rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp`, `rts/Sim/Projectiles/ProjectileHandler.cpp`, `rts/Game/Game.cpp`, `rts/Lua/LuaHandleSynced.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`, `rts/Lua/LuaSyncedRead.cpp`).

Страница объясняет две связанные механики: **перехватчики** (`interceptor`) сбивают летящие снаряды, а **щиты** (`weaponType = "Shield"`) поглощают или отражают их. Со стороны снаряда те же процессы описаны в [projectiles/interceptors.md](../projectiles/interceptors.md).

## Перехват снарядов (interceptors)

### Битовые маски и поля `WeaponDef`

| Тег | Тип | По умолчанию | Назначение |
|---|---|---|---|
| `targetable` | int | `0` | Битовая маска типов перехватчиков, которые могут перехватить снаряд этого оружия. Значение по умолчанию — `0`, поэтому без явного тега снаряд не перехватывается. Instant-hitting оружие (`BeamLaser`, `LightningCannon`, `Rifle`) не может быть целью перехвата |
| `interceptor` | int | `0` | Битовая маска типов снарядов, которые перехватывает это оружие. При `interceptor != 0` оружие становится перехватчиком: `CWeapon::Init` добавляет его в `interceptHandler`, `WeaponDef::noAutoTarget` становится `true` (через `manualfire \|\| interceptor \|\| isShield`), а `CWeapon::TestTarget` разрешает только цели типа `Target_Intercept` |
| `coverage` (внутр. `coverageRange`) | float | `0` | Радиус зоны перехвата в элмо |
| `interceptSolo` | bool | `true` | При `true` только один перехватчик может работать с данным снарядом (см. `IsBeingIntercepted()`) |
| `interceptedByShieldType` | int | `defInterceptType` | Маска типов щитов, которые видят снаряд; сравнивается с `shield.interceptType` (`shieldInterceptType`) |

`defInterceptType` вычисляется по `weaponType`:

| `weaponType` | `defInterceptType` |
|---|---|
| `Cannon`, `EmgCannon` | `1` |
| `LaserCannon`, `BeamLaser` | `2` |
| `MissileLauncher`, `StarburstLauncher` | `4` |
| `AircraftBomb` | `8` |
| `Flame` | `16` |
| `TorpedoLauncher` | `32` |
| `LightningCannon` | `64` |
| `Rifle` | `128` |
| `Melee` | `256` |
| остальные | `0` |

**Важно:** `defInterceptType` **не** является значением по умолчанию для `targetable` — он используется как значение по умолчанию для `interceptedByShieldType` (и в других вычислениях типа).

Условие перехвата: `CWeaponProjectile::CanBeInterceptedBy(wd) = (weaponDef->targetable & wd->interceptor) != 0`. Если цель не задаёт `targetable`, перехватчик с любым `interceptor` её не увидит. Пример цели для перехватчика из примера ниже: `weaponType = "MissileLauncher"` с `targetable = 4` (бит 4 — маска перехватчика `interceptor = 4`).

### Как перехватчик находит цель

`CInterceptHandler::Update` вызывается из `Game::SimFrame` каждый кадр (`Game.cpp`), но сразу возвращается, если `(frameNum % UNIT_SLOWUPDATE_RATE) != 0 && !forced`. Принудительный `Update(true)` вызывает `AddInterceptTarget`. Снаряд попадает в список перехватываемых в конструкторе `CWeaponProjectile`, если `weaponDef->targetable != 0`, через `interceptHandler.AddInterceptTarget(this, targetPos)`: добавляется в `interceptables`, получает death-зависимость и сразу запускает `Update(true)`.

Для каждой пары (перехватчик `w`, снаряд `p`) движок:

1. Пропускает пару, если `!p->CanBeInterceptedBy(wDef)`, `wDef->interceptSolo && p->IsBeingIntercepted()`, `w->HasIncomingProjectile(p->id)`, а также если `p` принадлежит альянсу владельца перехватчика.
2. Вызывает `eventHandler.AllowWeaponInterceptTarget(wOwner, w, p)` (Lua `AllowWeaponInterceptTarget(interceptorUnitID, interceptorWeaponNum, targetProjectileID) -> allowed`; хук работает, только если `WeaponDef` перехватчика подключён через `Script.SetWatchAllowTarget` или `Script.SetWatchWeapon`; без хука разрешено).
3. Проверяет 4 геометрических условия с радиусом `wDef->coverageRange`:
   1. `p->GetTargetPos()` в круге радиуса `coverageRange` от `w->aimFromPos` (2D);
   2. текущая `p->pos` в этом круге;
   3. прогнозируемая точка падения `p->pos + p->dir * impactDist` в круге (доп. проверка совпадения направлений `dot >= 0.999`);
   4. минимальное расстояние от `w->aimFromPos` до отрезка траектории `p` (`p->pos + p->dir * t`, `t` в пределах `impactDist`) меньше `coverageRange`.
4. При совпадении: `w->AddDeathDependence(p, DEPENDENCE_INTERCEPT)` и `w->AddIncomingProjectile(p->id)`.

`CWeapon::UpdateInterceptTarget` (вызывается в `SlowUpdate` для `weaponDef->interceptor`) выбирает ближайший к `w->aimFromPos` снаряд (`minInterceptTargetDistSq`) и ставит цель `SWeaponTarget(newTarget)` типа `Target_Intercept`. При `interceptSolo=true` и `HaveDeniedInterceptTarget()` (цель уже имеет `IsBeingIntercepted()`) цель сбрасывается.

`CWeapon::TestTarget` для `Target_Intercept` проверяет: `interceptor != 0`; если `interceptSolo && trg.intercept->IsBeingIntercepted()` → `false`; `trg.intercept->CanBeInterceptedBy(weaponDef)`. Если `interceptor == 0`, цель типа `Target_Intercept` недоступна.

### Снаряд-перехватчик

- `CWeapon::GetProjectileParams` для `Target_Intercept` передаёт `params.target = currentTarget.intercept` (`CWeaponProjectile*`).
- `CWeaponProjectile` в конструкторе, если `target` — `CWeaponProjectile*`, добавляет зависимость `DEPENDENCE_INTERCEPTTARGET` и вызывает `po->SetBeingIntercepted(po->IsBeingIntercepted() || weaponDef->interceptSolo)`; таким образом, при `interceptSolo=true` цель помечается как перехватываемая, при `false` — нет. `DependentDied` обнуляет `target` при гибели цели.
- `CWeaponProjectile::UpdateInterception()`:
  - если `target == nullptr` или это не `CWeaponProjectile*` — выход;
  - если `owner() == nullptr` (владелец снаряда-перехватчика погиб), `targetPos = po->pos + po->speed`; при живом владельце обновление `targetPos` выполняет лаунчер;
  - `GetWeapon(po)` возвращает `po->owner()->weapons[po->weaponNum]`, если владелец и индекс валидны, иначе `nullptr`;
  - для hitscan-перехватчика: `ClosestPointOnLine(startPos, targetPos, po->pos).SqDistance(po->pos) < Square(weaponDef->collisionSize)`;
  - для не-hitscan: `pos.SqDistance(po->pos) < Square(damages->damageAreaOfEffect)` (в `DynDamageArray` это радиус; в `WeaponDef` тег `areaOfEffect` задаётся как диаметр и умножается на `0.5`);
  - при попадании: `po->Collision(weapon)` (если `GetWeapon(po)` не `null`), иначе `po->Collision()`, после чего собственный `Collision()` перехватчика.
- `CWeaponProjectile::ShieldRepulse`: `CLaserProjectile` возвращает `1` при зеркальном отражении скорости от нормали к центру щита; `CExplosiveProjectile`, `CFlameProjectile`, `CEmgProjectile`, `CMissileProjectile`, `CStarburstProjectile` возвращают `2` при успешном изменении скорости/направления и `0` иначе; при `luaMoveCtrl=true` возвращается `0`.

## Щиты (`weaponType="Shield"`, `CPlasmaRepulser`)

Щит — это оружие юнита: `WeaponDef::isShield = (type == "Shield")`, `CWeaponLoader::LoadWeapon` для типа, начинающегося с `'S'` и второго символа `'h'`, создаёт `CPlasmaRepulser`. `UnitDef::ParseWeaponsTable` выбирает в `owner->shieldWeapon` щит с наибольшим `shieldRadius`; юнит может иметь несколько щитов, но `unit->shieldWeapon` указывает на самый большой.

### Параметры `shield.*` (`WeaponDef`)

| Входной тег | Поле | По умолчанию | Смысл / фактическое использование |
|---|---|---|---|
| `shield.radius` | `shieldRadius` | `0` | Радиус сферы щита (элмо) |
| `shield.power` | `shieldPower` | `0` | Максимальный запас HP щита; `0` — без ограничения (`curPower` инициализируется `10 000 000`) |
| `shield.startingPower` | `shieldStartingPower` | `0` | Начальный заряд при `shieldPower != 0` (`Init`: `curPower = mix(10 000 000, startingPower, shieldPower != 0)`); при `0` щит начинает пустым и заряжается |
| `shield.powerRegen` | `shieldPowerRegen` | `0` | Регенерация HP/с: каждый кадр `curPower += (shieldPowerRegen * INV_GAME_SPEED) * owner->UseResources(shieldPowerRegenCost * INV_GAME_SPEED)` |
| `shield.powerRegenEnergy` | `shieldPowerRegenCost` | `0` | Расход энергии за кадр регенерации: `powerRegenCost * INV_GAME_SPEED`; если ресурсов нет — регенерации в этот кадр нет |
| `shield.energyUse` | `shieldResourceUse` | `0` | Энергия на поглощение/отражение: при поглотителе — `UseResources(shieldResourceUse)` при поглощении; при репульсоре — `UseResources(shieldResourceUse)` для кода 1 и `UseResources(shieldResourceUse / GAME_SPEED)` для кода 2 |
| `rechargeDelay` | `shieldRechargeDelay` | `0` | **Верхнеуровневый** тег (не внутри `shield`), значение в секундах × `GAME_SPEED` → кадры; `SetRechargeDelay(shieldRechargeDelay, false)` при успешном попадании |
| `shield.repulser` | `shieldRepulser` | `false` | `true` — отражает (меняет скорость) снаряды, `false` — поглощает (вызывает `p->Collision(this)`) |
| `shield.smart` | `smartShield` | `false` | `true` — снаряды союзных альянсов проходят щит без взаимодействия |
| `shield.exterior` | `exteriorShield` | `false` | `true` — не перехватывает снаряды, уже находящиеся внутри сферы (если они не в `repulsedProjectiles`) |
| `shield.force` | `shieldForce` | `0` | Сила, передаваемая в `ShieldRepulse` |
| `shield.maxSpeed` | `shieldMaxSpeed` | `0` | Максимальная скорость отражённого снаряда (проверяется классами в `ShieldRepulse`) |
| `shield.armorType` | `shieldArmorType` | `"default"` | Имя класса брони/юнита; преобразуется `GetTypeFromName` в индекс (`unknown` → `0` = default); урон по щиту = `GetDynamicDamages(...).Get(shieldArmorType)` |
| `shield.interceptType` | `shieldInterceptType` | `0` | Битовая маска типов снарядов; условие `(shieldInterceptType & interceptedByShieldType) != 0` в `CanIntercept` |
| `shield.visible` | `visibleShield` | `false` | Отображать сферу щита |
| `shield.visibleHitFrames` | `visibleShieldHitFrames` | `0` | Сколько кадров показывать подсветку после попадания (`hitFrameCount`) |
| `shield.visibleRepulse` | `visibleShieldRepulse` | `false` | Создавать `CRepulseGfx` при новом отражённом снаряде |
| `shield.alpha` | `shieldAlpha` | `0.2` | Прозрачность сферы |
| `shield.goodColor` / `shield.badColor` | `shieldGoodColor` / `shieldBadColor` | RGBA | Цвета сферы/репульса при полном/пустом запасе |

### Как работает `CPlasmaRepulser`

- `Init`: `radius = shieldRadius`, `sqRadius = radius²`, `curPower = mix(10 000 000, shieldStartingPower, shieldPower != 0)`; создаёт сферический `collisionVolume`, регистрируется в `QuadField` (`MovedRepulser`) и создаёт коллекцию сегментов (`ShieldSegmentCollection`). `CWeapon::Init` вызывается внутри, поэтому щит также добавляется в списки оружия.
- `IsActive()`: `isEnabled && !owner->IsStunned() && !owner->beingBuilt`. Флаг `isEnabled` управляется `SetUnitShieldState`/`AimShield`/`SetEnabled`.
- `CanIntercept(interceptedType, allyTeam)`: `(shieldInterceptType & interceptedType) != 0`; если `smartShield` и `allyTeam` союзный владельцу — `false`; в конце требуется `IsActive()`.
- `Update`: уменьшает `hitFrameCount` и `rechargeDelay` (не ниже 0); при `IsActive() && curPower < shieldPower && rechargeDelay <= 0` выполняет регенерацию (`curPower += (shieldPowerRegen * INV_GAME_SPEED) * owner->UseResources(shieldPowerRegenCost * INV_GAME_SPEED)`); обновляет позицию в `QuadField` при смещении `weaponMuzzlePos`.
- `IncomingProjectile(p, hitPos)`:
  1. `eventHandler.ShieldPreDamaged(p, this, owner, shieldRepulser, nullptr, nullptr, p->pos, hitPos)`: если вернул `true` — снаряд не обрабатывается движком (`return false`).
  2. `damageArray = p->damages->GetDynamicDamages(p->GetStartPos(), p->pos)`; `shieldDamage = damageArray.Get(shieldArmorType)`.
  3. Если `curPower < shieldDamage` или у команды нет ресурсов `shieldResourceUse` (`HaveResources`) — `return false`.
  4. `SetRechargeDelay(shieldRechargeDelay, false)`.
  5. При `shieldRepulser=true`: `code = p->ShieldRepulse(weaponMuzzlePos, shieldForce, shieldMaxSpeed)`:
     - `0` — `return false` (без изменений);
     - `1` — `owner->UseResources(shieldResourceUse)`, `curPower -= shieldDamage * (shieldPower != 0)`;
     - иначе (`2`) — `owner->UseResources(shieldResourceUse / GAME_SPEED)`, `curPower -= (shieldDamage / GAME_SPEED) * (shieldPower != 0)`.
     Если снаряд ещё не в `repulsedProjectiles`, он добавляется (с death-зависимостью `DEPENDENCE_REPULSED`); при `visibleShieldRepulse` создаётся `CRepulseGfx`; при `visibleShieldHitFrames > 0` ставится `hitFrameCount`; `return false`.
  6. При `shieldRepulser=false`: при успешном `owner->UseResources(shieldResourceUse)` (и при `shieldPower != 0` уменьшении `curPower` с ограничением `min(shieldPower, curPower)`) вызывается `p->Collision(this)` и возвращается `true`; иначе `false`.
- `IncomingBeam(emitter, startPos, hitPos, damageMultiplier)`: `ShieldPreDamaged(nullptr, this, owner, shieldRepulser, emitter, emitter->owner, startPos, hitPos)`; при `true` — `false`; `shieldDamage = emitter->damages->GetDynamicDamages(startPos, weaponMuzzlePos).Get(shieldArmorType)`; если `curPower < shieldDamage` или нет `HaveResources(shieldResourceUse)` — `false`; иначе `curPower -= shieldDamage * damageMultiplier * (shieldPower > 0)` и `true` (луч обрезается/отражается в `CBeamLaser::FireInternal`/`CLightningCannon::FireImpl`). `SetRechargeDelay`/`hitFrameCount` здесь не изменяются, ресурсы только проверяются (`HaveResources`).
- `SlowUpdate` вызывает `owner->script->AimShieldWeapon(this)` (в Lua-скрипте — `AimShield(weaponNum)`). `CBeamLaser`/`CLightningCannon` вызывают `TraceRay::TraceRayShields` вдоль луча; при `IncomingBeam(...) == true` луч останавливается на щите, при `shieldRepulser` отражается и трассировка повторяется.

### Взаимодействие снаряда со щитом

`CProjectileHandler::CheckShieldCollisions` для каждого снаряда-оружия с `interceptedByShieldType != 0` перебирает `CPlasmaRepulser` из `QuadField` в радиусе; проверяет `CanIntercept(interceptedByShieldType, projectileAllyTeam)`; сферу — через `DetectHit(repulser->owner, &repulser->collisionVolume, CMatrix44f{cvpos}, rppos0, ppos1, &cq)` (сдвиг `rppos0` на `GetDeltaDist()` учитывает движение щита); если `InsideHit() && IgnoreInteriorHit(projectile)` — пропуск; иначе `IncomingProjectile(projectile, hitPos)`. Если `IncomingProjectile` вернул `true` (поглощение), проверка щитов для снаряда прекращается; `IncomingProjectile` уже вызвал `p->Collision(this)`. Отражённый репульсором снаряд продолжает жить с изменённой скоростью (`IncomingProjectile` вернул `false`).

### `ShieldPreDamaged` (Lua call-in)

`SyncedCallins:ShieldPreDamaged(projectileID, projectileOwnerID, shieldWeaponNum, shieldCarrierID, bounceProjectile, beamEmitterWeaponNum?, beamEmitterUnitID?, startX, startY, startZ, hitX, hitY, hitZ) -> boolean handle`:

- `shieldWeaponNum` — 1-based номер оружия-щита; `shieldCarrierID` — ID юнита-носителя; `bounceProjectile` = `shieldRepulser`;
- для обычного снаряда: `projectileID`, `projectileOwnerID`, `beamEmitterWeaponNum = nil`, `beamEmitterUnitID = nil`;
- для луча (`BeamLaser`/`LightningCannon`): `projectileID = -1`, `projectileOwnerID = -1`, заданы `beamEmitterWeaponNum` (1-based) и `beamEmitterUnitID`;
- возврат `true`: гаджет обработал столкновение, движок не поглощает и не отражает снаряд/луч (`IncomingProjectile`/`IncomingBeam` возвращают `false`).

### Lua-управление щитом

- `Spring.GetUnitShieldState(unitID, weaponNum?)` → `isEnabled` (число `0`/`1`), `currentPower` (число); `GetUnitShieldState` ищет щит по 1-based номеру оружия или `shieldWeapon` при отсутствии аргумента (также требует видимости юнита — `ParseInLosUnit`).
- `Spring.SetUnitShieldState(unitID, weaponID?, enabled?, power?)`: если передан 2-й аргумент-число и всего аргументов больше 2, он трактуется как 1-based номер оружия; затем boolean-аргумент вызывает `SetEnabled`, числовой — `SetCurPower`. Без номера оружия используется `unit->shieldWeapon`.
- `Spring.SetUnitShieldRechargeDelay(unitID, weaponID?, seconds?)` — задаёт задержку регенерации (в секундах, переводится в кадры; `nil`/отсутствие времени эмулирует обычное попадание).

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

Проверка в игре:

1. Спавньте перехватчик и юнит-цель, стреляющий `target_missile` (например, через `Spring.CreateUnit` и `Spring.GiveOrderToUnit(..., CMD.ATTACK, { enemyID }, 0)`).
2. Убедитесь, что у ракеты-цели в `WeaponDefs` `targetable = 4`, а у перехватчика `interceptor = 4`; иначе перехват не сработает.
3. Убедитесь, что щит включён и имеет `interceptType`, пересекающийся с `interceptedByShieldType` снаряда; проверьте заряд через `Spring.GetUnitShieldState(unitID)`.
4. Следите за `infolog.txt`: ошибок Lua и предупреждений о неизвестных тегах быть не должно.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Перехватчик не сбивает ракеты | У снаряда-цели не задан `targetable` (по умолчанию `0`) | Явно задать `targetable = 4` (для `interceptor = 4`) и убедиться, что `(targetable & interceptor) != 0` |
| Перехват срабатывает, но не для всех снарядов | Маска `interceptor` не покрывает бит типа цели | Сверить таблицу `defInterceptType`: `Cannon` = 1, `LaserCannon` = 2, `MissileLauncher` = 4 и т. д. |
| Несколько перехватчиков целятся в один снаряд / не могут | `interceptSolo` по умолчанию `true` | Для одновременного перехвата несколькими оружиями задать `interceptSolo = false` |
| Перехватчик не реагирует на снаряд в зоне | `coverage` слишком мал или равен `0` | Задать `coverage` в элмо (радиус зоны) |
| Щит пропускает вражеские снаряды | `interceptType` не пересекается с `interceptedByShieldType`, щит выключен/оглушён/строится | Проверить биты и `Spring.GetUnitShieldState`; `IsActive` требует `isEnabled && !IsStunned && !beingBuilt` |
| Щит не отражает снаряды | `shield.repulser = false` | Включить `repulser = true` для отражения |
| `rechargeDelay` не действует | Положен внутрь таблицы `shield = {}` | Вынести `rechargeDelay` на верхний уровень |
| Щит не восстанавливается | `powerRegenEnergy` больше доступной энергии или `shieldPower = 0`/`powerRegen = 0` | Проверить `powerRegen`, `powerRegenEnergy` и ресурсы команды |
| `ShieldPreDamaged` не вызывается | Функция объявлена не в synced-гаджете, имя отличается от `ShieldPreDamaged` или щит не активен | Проверить synced-контекст и имя `gadget:ShieldPreDamaged`; возврат `true` означает, что гаджет сам обработал столкновение |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CInterceptHandler::Update` (`InterceptHandler.cpp#L33-L122`): проверка `(frameNum % UNIT_SLOWUPDATE_RATE) != 0 && !forced`; перебор пар; `AllowWeaponInterceptTarget`; 4 геометрических условия (`GetTargetPos`, `pos`, прогноз `impactDist`, минимальное расстояние до отрезка); `AddDeathDependence(DEPENDENCE_INTERCEPT)` и `AddIncomingProjectile`; `CWeapon::UpdateInterceptTarget` находит ближайший снаряд по `minInterceptTargetDistSq`.
    - `CWeaponProjectile` ctor (`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L49-L187`): при `weaponDef->targetable != 0` вызывает `interceptHandler.AddInterceptTarget(this, targetPos)`; для `target`-снаряда добавляет `DEPENDENCE_INTERCEPTTARGET` и `po->SetBeingIntercepted(po->IsBeingIntercepted() || weaponDef->interceptSolo)`.
    - `CWeaponProjectile::UpdateInterception` (`WeaponProjectile.cpp#L300-L347`): `GetWeapon(po)` → `po->owner()->weapons[po->weaponNum]`; hitscan-проверка `ClosestPointOnLine(...).SqDistance(...) < collisionSize²`; не-hitscan `pos.SqDistance(po->pos) < damageAreaOfEffect²`; `po->Collision(weapon)`/`po->Collision()` и собственный `Collision()`.
    - `CPlasmaRepulser::Init` (`PlasmaRepulser.cpp#L107`): `radius`, `sqRadius`, `curPower = mix(10 000 000, shieldStartingPower, shieldPower != 0)`, `collisionVolume`, `QuadField` (`MovedRepulser`), `ShieldSegmentCollection`.
    - `CPlasmaRepulser::IncomingProjectile` (`PlasmaRepulser.cpp#L191-L278`): `ShieldPreDamaged`, `GetDynamicDamages`, проверка `curPower`/`HaveResources`, `SetRechargeDelay`, `ShieldRepulse` (коды 0/1/2), `repulsedProjectiles`, `CRepulseGfx`, `hitFrameCount`, поглощение `p->Collision(this)`.
    - `CPlasmaRepulser::IncomingBeam` (`#L280-L302`): `ShieldPreDamaged(nullptr, ..., emitter, emitter->owner, startPos, hitPos)`, `GetDynamicDamages(startPos, weaponMuzzlePos)`, проверка `curPower`/`HaveResources`, `curPower -= shieldDamage * damageMultiplier * (shieldPower > 0)`.
    - `CProjectileHandler::CheckShieldCollisions` (`ProjectileHandler.cpp#L515-L568`): перебор `CPlasmaRepulser` из `QuadField`, `CanIntercept`, `DetectHit` с учётом `GetDeltaDist()`, `InsideHit() && IgnoreInteriorHit(projectile)`, затем `IncomingProjectile`.
    - `Game::SimFrame` вызывает `interceptHandler.Update(false)` каждый кадр (`Game.cpp#L1854`).

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Misc/InterceptHandler.cpp#L33-L122`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/InterceptHandler.cpp#L33)
    - [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L300-L347`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L300)
    - [`rts/Sim/Weapons/PlasmaRepulser.cpp#L107-L302`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/PlasmaRepulser.cpp#L107)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L515-L568`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L515)
    - [`rts/Lua/LuaHandleSynced.cpp#L1655-L1735`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1655)
    - Статус: `VERIFIED_SOURCE`; пример `sam_interceptor` и `energy_shield` иллюстративный, не запускался в движке.

## Связанные материалы

- [Перехват и щиты со стороны снаряда](../projectiles/interceptors.md)
- [Оружие: как добавить пушку юниту](index.md) · [Как составить WeaponDef](weapon-definition-guide.md) · [Типы оружия](weapon-types.md)
- [Наведение и выбор цели](targeting-and-aiming.md) · [Урон и броня](damage-and-armor.md) · [Скриптовая логика](custom-logic.md)
- [Примеры оружия](examples.md) · [Справочник WeaponDefs](../definitions/weapondefs/reference.md)

## Следующий шаг

Разберитесь, как управлять оружием и щитами из Lua, — переходите к [Скриптовой логике и Lua-управлению оружием](custom-logic.md).
