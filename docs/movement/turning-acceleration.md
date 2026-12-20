# Ускорение, торможение и разворот

Страница объясняет, как в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) настраиваются разгон, торможение, скорость поворота, инерция разворота и задний ход юнитов. Сначала — единицы измерения, практическая настройка и проверка, затем — формулы и внутреннее устройство.

## Что это такое

Движение юнитов в Recoil Engine — кинематическое: каждый `MoveType` хранит текущую скорость/угловую скорость и каждый кадр стремится к целевой скорости с ограничениями `accRate`/`decRate` (наземные) или `accRate` + `invDrag` (самолёты). Поворот наземных юнитов использует модель инерции `MODEL_TURN_INERTIA = 1`: угловая скорость накапливается с `turnAccel` и ограничивается `turnRate`.

## Зачем это нужно

Правильные `speed`, `maxAcc`, `maxDec`, `turnRate` и `rSpeed` определяют ощущение от управления:

- тяжёлый танк медленно трогается и долго разворачивается;
- корабль имеет `turnAccel` в 10 раз меньше и описывает широкие циркуляции;
- самолёт разгоняется тягой и теряет скорость из-за drag, а рули работают тем сильнее, чем выше скорость;
- задний ход позволяет выехать из тупика, но требует разворота или `turnInPlace`.

## Практическая реализация

### Шаг 1. Задайте параметры в `UnitDef`

```lua
local unitDef = {
    canmove  = true,
    speed    = 96,    -- эльмы/с
    rSpeed   = 40,    -- эльмы/с (задний ход)
    maxAcc   = 0.2,   -- эльмы/кадр²
    maxDec   = 0.25,  -- эльмы/кадр²
    turnRate = 700,   -- 1/65536 оборота за кадр
    turnInPlace = true,
    turnInPlaceSpeedLimit = 0.0,
    turnInPlaceAngleLimit = 0,
}
```

Помните: `speed`/`rSpeed` — в эльмах/с, а `maxAcc`/`maxDec` — в **эльмах/кадр²** (делится на `GAME_SPEED² = 900` для перевода в эльмы/с²).

### Шаг 2. Настройте в runtime

```lua
-- Тяжёлый танк: плавный разгон, медленный разворот, задний ход быстрый
Spring.MoveCtrl.SetGroundMoveTypeData(unitID, {
    maxSpeed = 120,         -- эльмов/с
    maxReverseSpeed = 90,   -- эльмов/с
    accRate = 0.08,         -- эльмов/кадр^2
    decRate = 0.20,
    turnRate = 1800,        -- 1/65536 оборота за кадр
    turnAccel = 60,         -- 1/65536 оборота за кадр^2 (0.033 от 1800 ~ 60)
    maxReverseDist = 100,
    minReverseAngle = 120,
})
```

Статус примера — `PARTIAL` (иллюстрация API, не запускался в движке в рамках документации).

### Шаг 3. Проверьте в игре

1. Создайте юнит, отдайте приказ на движение и наблюдайте разгон/торможение; проверьте `Spring.GetUnitMoveTypeData(unitID)` (поля `maxSpeed`, `maxReverseSpeed`, `wantedSpeed`, `currentSpeed`, `accRate`, `decRate`, `turnRate`).
2. Отдайте приказ развернуться на 180°: при `turnInPlace = true` юнит снизит скорость до `turnModSpeed` и развернётся на месте; при `turnInPlace = false` он будет описывать дугу с минимальной скоростью `turnInPlaceSpeedLimit`.
3. Проверьте задний ход: при `rSpeed > 0` и цели позади юнит (особенно с `turnInPlace = false`) может поехать назад. Если `rSpeed = 0`, задний ход недоступен.
4. Подбросьте юнит импульсом (`Spring.AddUnitImpulse`): в воздухе (`IsInAir()`) разгон/торможение и поворот не применяются (см. `GMTDefaultPathController`).

## Единицы измерения

| Величина | Где | Единицы | Примечание |
|---|---|---|---|
| `UnitDef.speed` / `rSpeed` | `UnitDef.cpp` | эльмы/с | Внутри `AMoveType` делится на `GAME_SPEED = 30` → `maxSpeed` эльмы/кадр |
| `maxVelocity` / `maxReverseVelocity` (legacy) | `UnitDef.cpp` | эльмы/кадр | Умножаются на `GAME_SPEED` при чтении `speed`/`rSpeed` |
| `maxAcc`/`acceleration`, `maxDec`/`brakeRate` | `UnitDef.cpp` | эльмы/кадр² | `maxDec` по умолчанию = `maxAcc` (или `acceleration`, default `0.5`) |
| `turnRate` | `UnitDef.cpp` / MoveType | 1/65536 оборота за кадр | `SPRING_CIRCLE_DIVS = 65536`; в `CGroundMoveType` клампится к `[1, 32767]` |
| `turnAccel` | `CGroundMoveType` | 1/65536 оборота за кадр² | `turnRate * mix(0.333, 0.033, Ship)` |
| `verticalSpeed`/`altitudeRate` | авиация | эльмы/кадр | default `3` |
| `wingDrag`, `crashDrag`, `invDrag` | Strafe Air | безразмерный множитель за кадр | `spd *= invDrag` |

> Внимание: `speed` и `maxAcc` в `UnitDef` имеют разные единицы! В коде `speed` явно документирован как эльмы/с, а `maxAcc`/`maxDec` — эльмы/кадр² (комментарий в `UnitDef.cpp`: «The unit here is elmo/frame^2 for both spellings of the key»). Не путайте при расчётах.

## Наземные юниты (`CGroundMoveType`)

### Разгон и торможение

- `accRate = max(0.01, UnitDef.maxAcc)`, `decRate = max(0.01, UnitDef.maxDec)`.
- Целевая скорость в `ChangeSpeed` формируется из `maxSpeed`/`maxReverseSpeed`, ограничивается `groundSpeedMod`, торможением у цели, `turnInPlace`/`turnInPlaceAngleLimit`, `maxSpeedToMakeTurn`.
- `GMTDefaultPathController::GetDeltaSpeed`:
  - `rawSpeedDiff = targetSigned - currentSigned` (знак зависит от `wantReverse`/`isReversing`);
  - `delta = mix(min(|diff|, maxAccRate), -min(|diff|, maxDecRate), rawSpeedDiff < 0)`;
  - если юнит в воздухе (`IsInAir()`), ускорение/торможение **не применяются** (`delta *= 1 - IsInAir()`);
  - при смене направления (вперёд ↔ назад) используется `decRate` до нуля, затем `accRate` — т.е. сначала торможение, потом разгон в обратную сторону.
- `BrakingDistance(speed, rate) = 0.5 * rate * (speed/rate)² = speed²/(2*rate)` — используется для начала торможения у цели (`startBraking`) и в `WantReverse`.
- `accRate`/`decRate` можно менять точечно через `Spring.MoveCtrl.SetGroundMoveTypeData(unitID, {accRate=..., decRate=...})`.

### Поворот с инерцией (`MODEL_TURN_INERTIA`)

В `GroundMoveType.cpp` `#define MODEL_TURN_INERTIA 1` — инерционная модель включена для **всех** наземных юнитов, в т.ч. кораблей; разница только в `turnAccel`.

`GMTDefaultPathController::GetDeltaHeading(newHeading, oldHeading, maxTurnSpeed, maxTurnAccel, turnBrakeDist, &curTurnSpeed)`:

1. `curTurnSpeed` — текущая угловая скорость (1/65536 оборота за кадр).
2. `brakeDist = FloatToHeading(turnBrakeDist * sign(curTurnSpeed))`, `stopTurnHeading = oldHeading + brakeDist * (|curTurnSpeed| >= maxTurnAccel)`. `turnBrakeDist` = `BrakingDistance(turnSpeed, turnAccel)` из `GroundMoveType.cpp`.
3. `curDelta = newHeading - stopTurnHeading`.
4. Если `|curTurnSpeed| < maxTurnAccel`: `curTurnSpeed = sign(curDelta) * min(|curDelta|, maxTurnAccel)` (начало разгона вращения). Иначе: `curTurnSpeed += sign(curDelta) * min(|curDelta|, maxTurnAccel)` (набор/сброс угловой скорости шагом `turnAccel`).
5. Результат `clamp(curTurnSpeed, -maxTurnSpeed, maxTurnSpeed) * (1 - IsInAir())`. Т.е. в воздухе вращение мгновенно замораживается (не сбрасывается, а возвращается 0 на этот кадр).
6. `ChangeHeading()` применяет `rawDeltaHeading` к `owner->AddHeading(...)` и уведомляет скрипт (`script->ChangeHeading(rawDeltaHeading)`), если `|delta| >= minScriptChangeHeading`.

Следствия:

- Юнит трогается с места и разворачивается плавно: `turnSpeed` накапливается до `turnRate` с ускорением `turnAccel`. Для `Ship` `turnAccel` в 10 раз меньше (`0.033 * turnRate`), чем у Tank/KBot (`0.333 * turnRate`) — корабли «тяжелее» разворачиваются.
- Из-за `brakeDistFactor` при большой угловой скорости целевой курс смещается на тормозной путь, чтобы не проскочить нужный heading.
- При `turnInPlace = true` (default) на больших углах `ChangeSpeed` снижает линейную скорость до `turnModSpeed`, которая зависит от `maxTurnAngle`/`reqTurnAngle` (см. [ground.md](ground.md)). При `turnInPlace = false` минимальная скорость на повороте ограничена `turnInPlaceSpeedLimit`.
- `turnRate`/`turnAccel`/`turnInPlaceSpeedLimit` можно менять через `SetGroundMoveTypeData` (`turnRate`, `turnAccel`; `turnInPlaceSpeedLimit` — только через `UnitDef`, в списке `MoveCtrl` его нет — `PARTIAL`).

### Задний ход

- Доступен, если `rSpeed > 0`. `WantReverse` оценивает ETA переднего и заднего хода:
  `goalFwdETA = goalDist/maxSpeed`, `goalRevETA = goalDist/maxReverseSpeed`;
  `turnAngleDeg = acos(clamp(wpDir·frontdir, -1, 0))`, `fwdTurnAngle = (angle/360)*65536`, `revTurnAngle = 65536 - fwdTurnAngle`;
  `turnTimeMod = 5` кадров; `apxFwdSpd = max(0, currentSpeed - 0.125*(fwdTurnAngleTime*decRate))` и аналогично назад;
  ETA включают время разгона/торможения; выбирается направление с меньшим ETA.
- Если заданы Lua-поля `maxReverseDist > 0` и `minReverseAngle > 0`, решение проще: задний ход включается только при `currWayPointDist <= maxReverseDist && turnAngleDeg >= minReverseAngle`.
- `maxReverseSpeed` меняется через `SetGroundMoveTypeData("maxReverseSpeed", эльмы/с)` — значение делится на `GAME_SPEED`.

### Влияние terrain speed mod

`ChangeSpeed` умножает `targetSpeed` на `CMoveMath::GetPosSpeedMod(*md, owner->pos, flatFrontDir)` (клетка с учётом направления), а `wantedSpeed *= max(groundSpeedMod, 1)` — бонусы > 1 сохраняются, штрафы применяются к `targetSpeed`. Т.е. на уклоне/в воде/в типе местности юнит может не достигать `maxSpeed`, но ускорение `accRate` остаётся прежним.

## Авиация

### `CStrafeAirMoveType`

- `accRate = max(0.01, UnitDef.maxAcc)` (для fighter/bomber default `0.065`), `decRate = max(0.01, maxDec)`.
- В `UpdateAirPhysics` скорость меняется через `spd += frontdir * accRate * throttle`, затем `spd *= invDrag` (или `crashDrag`); установившаяся скорость определяется `invDrag`, а не жёстким клампом `maxSpeed` (`SetMaxSpeed` подбирает drag под `accRate` и `maxSpeed`).
- Угловые скорости: `yprDelta = control * (maxRudder/maxElevator/maxAileron) * linearSpeed`; т.е. управляемость растёт с текущей скоростью (`linearSpeed = spd.w`), при `speed = 0` поверхности не работают.
- Ограничения `maxBank`/`maxPitch`: часть проверок в `UpdateAirPhysics` закомментирована (`#if 0`), реально `maxBodyAngles` передаются в `GetControlSurfaceAngles` при расчёте отклонений; эффективность элеронов/рулей зависит от скорости и высоты (эвристики).
- `turnRadius` используется как подсказка в навигации (`TurnRadius = min(1000, turnRadius * speed)`), а не как физический радиус.
- `BrakingDistance` переопределён в `CStrafeAirMoveType` с учётом `invDrag` (`a_i = a_{i-1}*r - d`) для планирования посадки.

### `CHoverAirMoveType`

- Горизонтальная скорость плавно стремится к `wantedSpeed` шагом `accRate`/`decRate`: `delta = wantedSpeed - spd`; `deltaRate = mix(accRate, decRate, delta·spd < 0)`; если `|delta| < deltaRate` — сразу `wantedSpeed`, иначе `spd + delta/|delta| * deltaRate`.
- Вертикальная скорость имеет свой `altitudeRate` и ограничения ускорения (`accRate * 1.5` вверх, `*0.7` вниз, `*2` у земли).
- `turnRate` — максимальный шаг heading за кадр; `UpdateBanking` ограничивает крен `min(1, goalDist²*0.15²)`.

## Lua-настройка

`Spring.MoveCtrl.SetGroundMoveTypeData(unitID, key, value)` поддерживает `turnRate`, `turnAccel`, `accRate`, `decRate`, `maxReverseSpeed`, `maxReverseDist`, `minReverseAngle`, `myGravity`, `maxSpeed`, `maxWantedSpeed`. `SetAirMoveTypeData` — `accRate`, `decRate`, `maxAcc`, `maxDec`, `maxBank`, `maxPitch`, `maxAileron`, `maxElevator`, `maxRudder`, `myGravity`, `turnRadius`; `SetGunshipMoveTypeData` — `accRate`, `decRate`, `turnRate`, `altitudeRate`, `maxDrift`, `wantedHeight`.

## Пример кода

```lua
-- Тяжёлый танк: плавный разгон, медленный разворот, задний ход быстрый
Spring.MoveCtrl.SetGroundMoveTypeData(unitID, {
    maxSpeed = 120,         -- эльмов/с
    maxReverseSpeed = 90,   -- эльмов/с
    accRate = 0.08,         -- эльмов/кадр^2
    decRate = 0.20,
    turnRate = 1800,        -- 1/65536 оборота за кадр
    turnAccel = 60,         -- 1/65536 оборота за кадр^2 (0.033 от 1800 ~ 60)
    maxReverseDist = 100,
    minReverseAngle = 120,
})
```

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `UnitDef.speed` | number | `0` | Макс. скорость, эльмы/с | `speed = 96` |
| `UnitDef.rSpeed` | number | `0` | Скорость заднего хода, эльмы/с | `rSpeed = 40` |
| `UnitDef.maxAcc` / `maxDec` | number | `0.5` / `= maxAcc` | Ускорение/торможение, эльмы/кадр² | `maxAcc = 0.2` |
| `UnitDef.turnRate` | int | `0` | Скорость поворота, 1/65536 оборота/кадр; ground клампится к `[1, 32767]` | `turnRate = 700` |
| `UnitDef.turnInPlace` | bool | `true` | Снижать скорость до `turnModSpeed` на больших углах | `turnInPlace = true` |
| `UnitDef.turnInPlaceSpeedLimit` | number | вычисляется | Мин. скорость при `turnInPlace = false` | `turnInPlaceSpeedLimit = 0.2` |
| `UnitDef.turnInPlaceAngleLimit` | number | `0` | Угол (градусы) до которого разрешено снижение скорости | `turnInPlaceAngleLimit = 0` |
| `SetGroundMoveTypeData.accRate` / `decRate` | number | из `UnitDef` | Ускорение/торможение, эльмы/кадр² | `accRate = 0.25` |
| `SetGroundMoveTypeData.turnRate` / `turnAccel` | number | из `UnitDef`/конструктора | Угловая скорость и ускорение, 1/65536 оборота | `turnRate = 1800` |
| `SetGroundMoveTypeData.maxReverseSpeed` | number | `rSpeed` | Скорость заднего хода, эльмы/с | `maxReverseSpeed = 90` |
| `SetGroundMoveTypeData.maxReverseDist` | number | — | Макс. дистанция для заднего хода | `maxReverseDist = 100` |
| `SetGroundMoveTypeData.minReverseAngle` | number | — | Мин. угол для заднего хода (градусы) | `minReverseAngle = 120` |
| `SetAirMoveTypeData.accRate` / `decRate` | number | `maxAcc`/`maxDec` | Тяга/торможение самолёта, эльмы/кадр² | `accRate = 0.08` |
| `SetAirMoveTypeData.maxBank`/`maxPitch` | number | `0.8`/`0.45` | Ограничения крена/тангажа | `maxBank = 0.7` |
| `SetAirMoveTypeData.maxAileron/Elevator/Rudder` | number | `0.015`/`0.01`/`0.004` | Скорости поверхностей | `maxAileron = 0.015` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Юнит разгоняется мгновенно/слишком медленно | `maxAcc`/`maxDec` заданы в эльмах/с² вместо эльмах/кадр² | Для перевода из эльмов/с² разделите на `GAME_SPEED² = 900` |
| `turnRate = 0` не даёт мгновенный поворот | У `CGroundMoveType` `turnRate` клампится к `[1, 32767]`; `0` → минимальная скорость поворота | Задайте `turnRate` явно (например, `700`–`1800`) |
| `turnRate = 0` у ганшипа не поворачивает | У `CHoverAirMoveType` `turnRate = UnitDef.turnRate` без клампа; при `0` `UpdateHeading` не меняет heading | Задайте `turnRate > 0` |
| Наземный юнит не разгоняется/не тормозит в воздухе | `GMTDefaultPathController::GetDeltaSpeed` обнуляет изменение скорости при `IsInAir()` | Это особенность pinned commit: подброшенный взрывом юнит не управляет скоростью в воздухе |
| При `turnInPlace = false` юнит описывает широкие дуги | Минимальная скорость ограничена `turnInPlaceSpeedLimit` (не ниже), но не выше `turnMaxSpeed` | Уменьшите `turnInPlaceSpeedLimit` или включите `turnInPlace = true` |
| Задний ход не включается | `rSpeed = 0`, либо `maxReverseDist`/`minReverseAngle` не выполнены | Проверьте `rSpeed > 0` и пороги; для простого поведения не задавайте `maxReverseDist`/`minReverseAngle` |
| `accRate`/`decRate` принимают странные значения | `SetGroundMoveTypeData` не клампит их сверху/проверяет NaN/Inf | Передавайте разумные положительные числа; проверяйте возврат `applied` |
| Авиация в воздухе не разворачивается на нулевой скорости | Угловые скорости пропорциональны `linearSpeed`, при `speed = 0` рули не работают | Учитывайте при старте с нулевой скорости; задайте начальную скорость/тягу |
| `allowGroundUnitGravity = true` меняет поведение на склонах | Гравитация добавляет вертикальную скорость в `CalcSpeedVectorInclGravity`, но `GetDeltaSpeed` всё ещё возвращает горизонтальное ускорение | Тестируйте на склонах отдельно (`PARTIAL`) |

## Ограничения

- Наземное движение — кинематическая модель с эвристиками, а не физика твёрдого тела; в воздухе (`IsInAir()`) разгон/торможение и поворот не применяются.
- У авиации нет углового ускорения/инерции вращения — ориентация меняется пропорционально управлению и скорости; `maxBank`/`maxPitch` — мягкие ограничения эвристик (`PARTIAL`).
- `SetGroundMoveTypeData` не проверяет отрицательные/NaN значения `accRate`/`decRate` (в отличие от `SetPhysics` с `ASSERT_SYNCED`) — используйте разумные значения.
- `turnInPlaceSpeedLimit` недоступен через `MoveCtrl` (только `UnitDef`).
- У ганшипа `turnRate` не клампится; `maxTurnAngle` в коде вычисляется, но не используется в логике полёта (`PARTIAL`).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Наземные:** `GroundMoveType.cpp#L515-L524` (`accRate`/`decRate`/`turnRate`/`turnAccel`), `#L86` (`MODEL_TURN_INERTIA = 1`), `#L1285-L1424` (`ChangeSpeed`), `#L1431-L1458` (`ChangeHeading`), `#L1444-L1449` (`GetDeltaHeading`), `#L3616-L3669` (`WantReverse`), `#L3703-L3707` (`maxReverseSpeed`). `IPathController.cpp#L6-L45` (`GetDeltaSpeed`), `#L66-L95` (`GetDeltaHeading`). `MoveType.h#L76-L84` (`BrakingDistance`).

    **Авиация:** `StrafeAirMoveType.cpp#L1084-L1088` (тяга и `invDrag`), `#L1090-L1126` (угловые скорости), `#L1313-L1325` (`SetMaxSpeed` → `invDrag`), `#L1281-L1310` (`BrakingDistance`), `#L881-L887`/`#L1099-L1121` (`maxBodyAngles`/`GetControlSurfaceAngles`). `HoverAirMoveType.cpp#L848-L860` (плавное стремление скорости), `#L749-L793` (вертикальная скорость), `#L660-L745` (`UpdateBanking`).

    **Lua:** `LuaSyncedMoveCtrl.cpp#L911-L974` (`SetGroundMoveTypeData`), `#L780-L909` (`SetGunshipMoveTypeData`/`SetAirMoveTypeData`).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Sim/MoveTypes/GroundMoveType.cpp/.h`, `MoveType.*`, `StrafeAirMoveType.cpp`, `HoverAirMoveType.cpp`, `rts/Sim/Path/IPathController.*`, `rts/Sim/Units/UnitDef.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`; строки — в C++-блоке выше.

    Статус: единицы, формулы и ограничения — `VERIFIED_SOURCE`; примеры — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L780-L974`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L780-L974)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L911-L974`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L911-L974)
    - [`rts/Sim/MoveTypes/AAirMoveType.cpp#L102-L110`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L102-L110)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1285-L1424`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1285-L1424)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1306-L1409`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1306-L1409)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1431-L1458`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1431-L1458)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1444-L1449`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1444-L1449)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L3616-L3669`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3616-L3669)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L3703-L3707`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3703-L3707)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L515-L524`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L515-L524)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L520-L521`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L520-L521)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L523-L524`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L523-L524)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L86)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L660-L745`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L660-L745)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L749-L793`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L749-L793)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L848-L860`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L848-L860)
    - [`rts/Sim/MoveTypes/MoveType.cpp#L65-L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.cpp#L65-L79)
    - [`rts/Sim/MoveTypes/MoveType.h#L76-L84`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.h#L76-L84)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L100-L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L100-L103)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1084-L1088`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1084-L1088)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1090-L1126`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1090-L1126)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1099-L1121`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1099-L1121)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1281-L1310`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1281-L1310)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1313-L1325`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1313-L1325)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L840`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L840)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L881-L887`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L881-L887)
    - [`rts/Sim/Path/IPathController.cpp#L38-L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathController.cpp#L38-L44)
    - [`rts/Sim/Path/IPathController.cpp#L6-L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathController.cpp#L6-L45)
    - [`rts/Sim/Path/IPathController.cpp#L66-L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathController.cpp#L66-L95)
    - [`rts/Sim/Units/UnitDef.cpp#L443-L464`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L443-L464)
    - [`rts/Sim/Units/UnitDef.cpp#L640-L646`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L640-L646)

## Связанные материалы

- [ground.md](ground.md) — полное описание `CGroundMoveType`, `MoveDef`, столкновений и воды.
- [air.md](air.md) — `CStrafeAirMoveType`.
- [hover.md](hover.md) — `CHoverAirMoveType`.
- [index.md](index.md) — выбор MoveType и `MoveDef`.
- [physics/falling-and-gravity.md](../physics/falling-and-gravity.md) — гравитация и импульсы.

## Следующий шаг

[Вернуться к разделу «Движение» →](index.md)
