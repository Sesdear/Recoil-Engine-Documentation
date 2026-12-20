# Перезарядка, бурсты и точность

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`Weapon.cpp`, `WeaponDef.cpp`, `WeaponLoader.cpp`, `Cannon.cpp`, `BeamLaser.cpp`). Все временные интервалы внутри симуляции — в кадрах при `GAME_SPEED = 30`; в тегах `WeaponDef` — секунды, если не указано иное.

Страница объясняет, как настраивать темп стрельбы (`reloadTime`, `burst`, `burstRate`, `windup`, `projectiles`), накопление боеприпасов (`stockpile`) и неточность (`accuracy`, `sprayAngle`, `movingAccuracy`). Готовый пример очереди — в конце страницы.

## Тайминги стрельбы

| Тег `WeaponDef` | Поле `CWeapon` | Значение по умолчанию | Поведение |
|---|---|---|---|
| `reloadTime` (сек) | `reloadTime = max(1, int(reloadTime * 30))` | `1.0` | Минимальный интервал между **началом** очередей (burstable). `reloadStatus` выставляется в `frame + reloadTime / owner->reloadSpeed` в момент выстрела (`CWeapon::UpdateFire`), а не после последнего выстрела очереди. Поэтому при `reloadTime < burst * burstRate` оружие может стрелять непрерывно |
| `burst` | `salvoSize` | `1` | Число выстрелов в очереди (salvo) |
| `burstRate` (сек) | `salvoDelay = int(burstRate * 30)` | `0.1` | Задержка между выстрелами внутри очереди (`nextSalvo = frame + salvoDelay`) |
| `windup` (сек) | `salvoWindup = max(0, int(windup*30))` | `0` | Задержка между `UpdateFire` (списание ресурсов/`FireWeapon`) и первым выстрелом (`nextSalvo = frame + salvoWindup`) |
| `projectiles` | `projectilesPerShot` | `1` | Снарядов за один выстрел; для каждого вызывается `Shot(weaponNum)` и `Fire()`; `QueryWeapon` обновляется после каждого |
| `stockpile` | — | `false` | Оружие не стреляет без `numStockpiled > 0` |
| `stockpileTime` (сек) | — | fallback `reload` | Время «производства» одного боеприпаса (в `CWeapon::UpdateStockpile`: `owner->UseResources(cost * 1/stockpileTime)`; шкала `buildPercent`, по завершении `numStockpiled++`, `StockpileChanged`) |
| `flighttime` (сек) | `ttl` | `0` | Время жизни/топливо снаряда (в зависимости от типа; `WeaponLoader.cpp`) |

Цикл `CWeapon::Update` (`Weapon.cpp`): `UpdateAim` → `UpdateFire` → `UpdateSalvo`.

- **`UpdateFire`** проверяет `CanFire(false,false,false)` (`angleGood`, `salvoLeft == 0`, `nextSalvo <= frame`, `reloadStatus <= frame`, наличие цели, `stockpile`, `fireSubmersed`, `wantedDir.dot(lastRequestedDir) > maxFireAngle`, FPS-кнопки), вызывает `TryTarget`, проверяет ресурсы (кроме stockpile), `CobBlockShot()`, списывает `WeaponDef::cost` (`metalPerShot`/`energyPerShot`) или `numStockpiled--`, выставляет `reloadStatus`, `salvoLeft = salvoSize`, `nextSalvo = frame + salvoWindup`, генерирует `salvoError` и вызывает `script->FireWeapon(weaponNum)`.
- **`UpdateSalvo`** при `salvoLeft > 0 && frame >= nextSalvo`: `salvoLeft--`, `nextSalvo = frame + salvoDelay`; при `burstControlWhenOutOfArc` (см. `UnitDefWeapon::burstControlWhenOutOfArc`: `0` — без контроля, `1` — `BURST_CONTROL_OUT_OF_ARC_HOLD` не стрелять вне сектора, `2` — `BURST_CONTROL_OUT_OF_ARC_FIRE_FORWARD` стрелять по текущему направлению) проверяет дугу; `decloakOnFire` снимает маскировку; для `projectilesPerShot` вызывает `script->Shot(weaponNum)`, обновляет piece/векторы и `Fire(false)`; вызывает `script->WorldRockUnit(-wantedDir)`, если скрипт имеет `RockUnit`; `commandAI->WeaponFired(this, searchForNewTarget)`; при `salvoLeft == 0` — `script->EndBurst(weaponNum)`.
- **`CanFire`** проверяет `angleGood`, отсутствие активной очереди (`salvoLeft == 0 && nextSalvo <= frame`), `reloadStatus <= frame`, наличие цели, `stockpile`, `aimFromPos.y <= 0 && !fireSubmersed`, `wantedDir.dot(lastRequestedDir) <= maxFireAngle` (если `maxFireAngle > -1`) и FPS-кнопки мыши.

## `BeamLaser`: особенность перезарядки

- Для `BeamLaser` без `beamburst` (`CBeamLaser::Init`): `salvoDelay=0`, `salvoSize = max(1, int(beamtime * GAME_SPEED))`, `salvoDamageMult = 1/salvoSize`. Луч «стреляет» каждый кадр в течение `beamtime`, распределяя урон; `burst`/`burstRate` для него не работают.
- Чтобы включить обычные `burst`/`burstRate`, используйте `beamburst=true`; при этом `beamtime` фактически перестаёт растягивать урон.
- `sweepFire=true`: `CBeamLaser::UpdateSweep` может стрелять при `reloadStatus <= frame` между целями, тратя `cost / salvoSize` за промежуточный луч; в коде оставлен комментарий о неполной проверке списания полной стоимости. `sweepFire` не работает для `!HaveTarget` и при `sweepFireState.StopSweep` (когда направление почти совпало с целью `dot >= 0.95`).

## Stockpile (накопление боеприпасов)

- `stockpile=true`: оружие требует `numStockpiled > 0`; `UpdateStockpile` при `stockpileTime > 0` и `numStockpileQued > 0` тратит `cost * (1/stockpileTime)` каждый кадр (стоимость одного выстрела распределена на `stockpileTime` секунд), по достижении `buildPercent >= 1` увеличивает `numStockpiled`, уменьшает `numStockpileQued`, вызывает `StockpileChanged` (Lua call-in) и обновляет иконку `CMD_STOCKPILE`.
- При `stockpileTime=0` прогресс не идёт — это можно реализовать вручную через Lua.
- Команда `CMD.STOCKPILE` (C++ `CMD_STOCKPILE`): `change = 1`, `RIGHT_MOUSE` инвертирует, `SHIFT` ×5, `CTRL` ×20; изменяет `numStockpileQued` (`CommandAI.cpp`).
- Lua: `Spring.GetUnitStockpile(unitID)` → `numStockpiled, numStockpileQued, buildPercent` (три значения); `Spring.SetUnitStockpile(unitID, stockpileCount?, buildPercent?)`; `Spring.GetUnitWeaponState(unitID, weaponNum, ...)`; команда `CMD.STOCKPILE`.
- `stockpile` работает корректно только для **первого** stockpile-оружия юнита (в `CWeapon::Init` `owner->stockpileWeapon = this`; комментарий в `WeaponDef.cpp`: «Will only correctly function for the first of each stockpiled weapons a unit has»).
- Call-in `StockpileChanged(unitID, unitDefID, team, weaponNum, oldCount, newCount)`.

## Точность и разброс

Все угловые значения — **неточность** (inaccuracy), в 16-битных угловых единицах (65536 = полный оборот), кроме `movingAccuracy` (fallback на `accuracy`) и `targetMoveError` (доля). Преобразование: `sin(angle * π / 0xafff)` (`AccuracyToSin`, `WeaponDef.cpp`) — для `accuracy`, `sprayAngle`, `movingAccuracy`; поэтому большие значения (> ~45°) дают почти случайное направление.

- **`accuracy`** — неточность всей очереди (salvo): при `UpdateFire` генерируется `salvoError = randomVector * (owner->IsMoving() ? movingAccuracy : accuracyError)`, который добавляется к направлению каждого выстрела очереди (`SalvoErrorExperience()`). Уменьшается с опытом при `ownerExpAccWeight > 0` (`ExperienceErrorScale = max(0, 1 - limXP * ownerExpAccWeight)`).
- **`sprayAngle`** — неточность отдельных снарядов внутри очереди/залпа: добавляется `randomVector * SprayAngleExperience()` к направлению каждого выстрела.
- **`movingAccuracy`** — используется вместо `accuracy` при `owner->IsMoving()` (см. `CWeapon::UpdateFire`). Fallback — `accuracy`.
- **`targetMoveError`** — случайное смещение точки прицеливания для движущихся целей: `errorVector * (MoveErrorExperience() * GAME_SPEED * unit->speed.w)`, где `MoveErrorExperience() = ExperienceErrorScale() * targetMoveError`.
- **`predictBoost`, `leadLimit`, `leadBonus`, `accurateLeading`** — упреждение (см. [targeting-and-aiming.md](targeting-and-aiming.md)).
- **`ownerExpAccWeight`** — по умолчанию `0` (`WeaponDef.cpp`); задавайте `>0` (обычно `0.25…1.0`), чтобы `ExperienceErrorScale()` уменьшал `accuracy`/`sprayAngle`/`targetMoveError` с ростом `limExperience`.
- **`allowNonBlockingAim`** — см. [custom-logic.md](custom-logic.md) и [targeting-and-aiming.md](targeting-and-aiming.md).

## Пример: очередь с задержкой и разбросом

```lua
-- weapons/autocannon.lua (иллюстративно; ключи сверены с inventory/weapondefs.json)
return {
    autocannon = {
        name        = "autocannon",
        weaponType  = "Cannon",
        turret      = true,
        range       = 420,
        weaponVelocity = 520,
        reloadTime  = 2.4,     -- сек между очередями
        burst       = 5,       -- выстрелов в очереди
        burstRate   = 0.12,    -- сек между выстрелами
        windup      = 0.3,     -- сек задержки перед первым выстрелом
        projectiles = 1,
        accuracy    = 120,     -- неточность очереди
        sprayAngle  = 90,      -- разброс внутри очереди
        movingAccuracy = 300,  -- при движении
        targetMoveError = 0.1,
        ownerExpAccWeight = 0.5,
        damage      = { default = 22, light = 30, heavy = 12 },
        areaOfEffect = 8,
        edgeEffectiveness = 0.2,
        soundStart  = "autocannon_fire",
        soundHitDry = "autocannon_hit",
    },
}
```

Что проверять в этом примере:

- `windup = 0.3` задерживает первый выстрел очереди на 0.3 с после команды; `FireWeapon` при этом вызывается сразу в `UpdateFire`.
- `reloadTime = 2.4` отсчитывается от первого выстрела, а `burst = 5` с `burstRate = 0.12` занимает ~0.48 с; следующая очередь начнётся примерно через 2.4 с от первой, а не от последней.
- Если уменьшить `reloadTime` ниже `burst * burstRate` (0.6 с), оружие будет стрелять практически непрерывно.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Между выстрелами очереди нет паузы / слишком большая | `burstRate` задан в секундах, а не в кадрах | Помнить, что теги задаются в секундах (`0.1` = 3 кадра при 30 FPS) |
| Оружие стреляет быстрее ожидаемого | `reloadTime` отсчитывается от первого выстрела очереди | Увеличить `reloadTime` с учётом `burst * burstRate` |
| Очередь не прерывается по команде/цели | Не настроен `burstControlWhenOutOfArc` в `UnitDef.weapons` | Задать `0`/`1`/`2` по нужному поведению |
| `BeamLaser` не использует `burst`/`burstRate` | Без `beamburst=true` работают `beamtime`/`salvoSize` | Включить `beamburst` или настроить `beamtime` |
| `stockpile` не производит патроны | `stockpileTime = 0` или оружие не первое stockpile-оружие юнита | Задать `stockpileTime > 0`; помнить про ограничение первого оружия |
| `Spring.GetUnitStockpile` возвращает `nil` | У юнита нет `stockpileWeapon` | Включить `stockpile = true` в `WeaponDef` |
| Выстрелы летят «мимо» на большой дальности | `accuracy`/`sprayAngle` — это неточность в 16-битных единицах, большие значения дают почти случайное направление | Уменьшить значения; проверить `ownerExpAccWeight` и опыт |
| `movingAccuracy` не влияет | Задано меньше или равно `accuracy`? Нет: при движении берётся именно `movingAccuracy` (fallback `accuracy`) | Проверить, что юнит действительно движется в момент выстрела |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `rts/Sim/Weapons/Weapon.cpp#L471-L616` — `UpdateFire`, `UpdateStockpile`, `UpdateSalvo`; `reloadTime`/`salvoDelay`/`salvoWindup` инициализируются в `CWeaponLoader::InitWeapon` (значения в кадрах: `max(1, int(reload * GAME_SPEED))`, `int(salvodelay * GAME_SPEED)`, `salvoWindup` из `WeaponDef::salvoWindup`).
    - `UpdateSalvo` для `burstControlWhenOutOfArc`: `BURST_CONTROL_OUT_OF_ARC_HOLD` — не стреляет, удерживая прицел; `BURST_CONTROL_OUT_OF_ARC_FIRE_FORWARD` — перенаправляет `currentTargetPos` вдоль `weaponDir` и стреляет.
    - `CBeamLaser::Init` (`rts/Sim/Weapons/BeamLaser.cpp#L101`) и `CBeamLaser::UpdateSweep` (`#L150-L197`); `CBeamLaser::FireInternal` — до 5 трассировок `TraceRay` и множитель `salvoDamageMult`.
    - `WeaponDef.cpp#L75-L84` — `reload`/`salvodelay`/`salvosize`/`projectilespershot`/`stockpile`/`stockpileTime`; `stockpileTime` имеет `fallbackName("reload")` и `defaultValue(1.0f)`, `minimumValue(0.0f)`, `scaleValue(GAME_SPEED)`.
    - `WeaponDef.cpp#L128-L139` — `AccuracyToSin`, `accuracy`, `sprayAngle`, `movingAccuracy`, `targetMoveError`; `ownerExpAccWeight` по умолчанию `0` (`WeaponDef.cpp#L543`), отрицательное значение логируется как ошибка.
    - `CWeapon::UpdateStockpile` (`Weapon.cpp#L522-L547`) списывает `cost * (1/stockpileTime)` за кадр; `StockpileChanged` при завершении; `CWeapon::Init` назначает `owner->stockpileWeapon = this` — только для первого stockpile-оружия.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Weapons/Weapon.cpp#L471-L616` — UpdateFire/UpdateStockpile/UpdateSalvo](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L471)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L75-L84` — reload/burst/windup](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L75)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L128-L139` — accuracy/spray/lead](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L128)
    - [`rts/Sim/Weapons/BeamLaser.cpp#L101-L116` — Init BeamLaser](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BeamLaser.cpp#L101)
    - Статус: `VERIFIED_SOURCE`.

## Связанные материалы

- [Оружие: как добавить пушку юниту](index.md) · [Как составить WeaponDef](weapon-definition-guide.md) · [Типы оружия](weapon-types.md)
- [Наведение и выбор цели](targeting-and-aiming.md) · [Урон и броня](damage-and-armor.md) · [Перехватчики и щиты](interceptors-and-shields.md)
- [Скриптовая логика оружия](custom-logic.md) · [Опыт юнитов](../units/experience.md)
- [Проект 05-first-weapon-unit](../projects/05-first-weapon-unit.md) · [Проект 06-tank-rotating-turret](../projects/06-tank-rotating-turret.md)

## Следующий шаг

Настройте поведение оружия в скриптах и через Lua API — переходите к [Скриптовой логике и Lua-управлению оружием](custom-logic.md).
