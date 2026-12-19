# Ускорение, торможение и разворот

Источники: `rts/Sim/MoveTypes/GroundMoveType.cpp/.h`, `MoveType.*`, `StrafeAirMoveType.cpp`, `HoverAirMoveType.cpp`, `rts/Sim/Path/IPathController.*`, `rts/Sim/Units/UnitDef.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Единицы измерения

| Величина | Где | Единицы | Примечание |
|---|---|---|---|
| `UnitDef.speed` / `rSpeed` | `UnitDef.cpp` | эльмы/с | Внутри `AMoveType` делится на `GAME_SPEED=30` → `maxSpeed` эльмы/кадр |
| `maxVelocity` / `maxReverseVelocity` (legacy) | `UnitDef.cpp` | эльмы/кадр | Умножаются на `GAME_SPEED` при чтении `speed`/`rSpeed` |
| `maxAcc`/`acceleration`, `maxDec`/`brakeRate` | `UnitDef.cpp` | эльмы/кадр² | `maxDec` по умолчанию = `maxAcc` (или `acceleration`, default `0.5`) |
| `turnRate` | `UnitDef.cpp` / MoveType | 1/65536 оборота за кадр | `SPRING_CIRCLE_DIVS=65536`; в `CGroundMoveType` клампится к `[1, 32767]` |
| `turnAccel` | `CGroundMoveType` | 1/65536 оборота за кадр² | `turnRate * mix(0.333, 0.033, Ship)` |
| `verticalSpeed`/`altitudeRate` | авиация | эльмы/кадр | default `3` |
| `wingDrag`, `crashDrag`, `invDrag` | Strafe Air | безразмерный множитель за кадр | `spd *= invDrag` |

`VERIFIED_SOURCE`: [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L443-L464), [MoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.cpp#L65-L79), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L515-L524).

> Внимание: `speed` и `maxAcc` в `UnitDef` имеют разные единицы! В коде `speed` явно документирован как эльмы/с, а `maxAcc`/`maxDec` — эльмы/кадр² (комментарий в `UnitDef.cpp`: «The unit here is elmo/frame^2 for both spellings of the key»). Не путайте при расчётах.

## Наземные юниты (`CGroundMoveType`)

### Разгон и торможение

- `accRate = max(0.01, UnitDef.maxAcc)`, `decRate = max(0.01, UnitDef.maxDec)` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L523-L524)).
- Целевая скорость в `ChangeSpeed` формируется из `maxSpeed`/`maxReverseSpeed`, ограничивается `groundSpeedMod`, торможением у цели, `turnInPlace`/`turnInPlaceAngleLimit`, `maxSpeedToMakeTurn` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1285-L1424)).
- `GMTDefaultPathController::GetDeltaSpeed` ([IPathController.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathController.cpp#L6-L45)):
  - `rawSpeedDiff = targetSigned - currentSigned` (знак зависит от `wantReverse`/`isReversing`);
  - `delta = mix(min(|diff|, maxAccRate), -min(|diff|, maxDecRate), rawSpeedDiff < 0)`;
  - если юнит в воздухе (`IsInAir()`), ускорение/торможение **не применяются** (`delta *= 1 - IsInAir()`);
  - при смене направления (вперёд ↔ назад) используется `decRate` до нуля, затем `accRate` — т.е. сначала торможение, потом разгон в обратную сторону.
- `BrakingDistance(speed, rate) = 0.5 * rate * (speed/rate)² = speed²/(2*rate)` — используется для начала торможения у цели (`startBraking`) и в `WantReverse` ([MoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.h#L76-L84)).
- `accRate`/`decRate` можно менять точечно через `Spring.MoveCtrl.SetGroundMoveTypeData(unitID, {accRate=..., decRate=...})`.

### Поворот с инерцией (`MODEL_TURN_INERTIA`)

В `GroundMoveType.cpp` `#define MODEL_TURN_INERTIA 1` — инерционная модель включена для **всех** наземных юнитов, в т.ч. кораблей; разница только в `turnAccel` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L86), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L520-L521), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1444-L1449)).

`GMTDefaultPathController::GetDeltaHeading(newHeading, oldHeading, maxTurnSpeed, maxTurnAccel, turnBrakeDist, &curTurnSpeed)` ([IPathController.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathController.cpp#L66-L95)):

1. `curTurnSpeed` — текущая угловая скорость (1/65536 оборота за кадр).
2. `brakeDist = FloatToHeading(turnBrakeDist * sign(curTurnSpeed))`, `stopTurnHeading = oldHeading + brakeDist * (|curTurnSpeed| >= maxTurnAccel)`.
   `turnBrakeDist` = `BrakingDistance(turnSpeed, turnAccel)` из `GroundMoveType.cpp`.
3. `curDelta = newHeading - stopTurnHeading`.
4. Если `|curTurnSpeed| < maxTurnAccel`: `curTurnSpeed = sign(curDelta) * min(|curDelta|, maxTurnAccel)` (начало разгона вращения).
   Иначе: `curTurnSpeed += sign(curDelta) * min(|curDelta|, maxTurnAccel)` (набор/сброс угловой скорости шагом `turnAccel`).
5. Результат `clamp(curTurnSpeed, -maxTurnSpeed, maxTurnSpeed) * (1 - IsInAir())`. Т.е. в воздухе вращение мгновенно замораживается (не сбрасывается, а возвращается 0 на этот кадр).
6. `ChangeHeading()` применяет `rawDeltaHeading` к `owner->AddHeading(...)` и уведомляет скрипт (`script->ChangeHeading(rawDeltaHeading)`), если `|delta| >= minScriptChangeHeading` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1431-L1458)).

Следствия:
- Юнит трогается с места и разворачивается плавно: `turnSpeed` накапливается до `turnRate` с ускорением `turnAccel`. Для `Ship` `turnAccel` в 10 раз меньше (`0.033 * turnRate`), чем у Tank/KBot (`0.333 * turnRate`) — корабли «тяжелее» разворачиваются.
- Из-за `brakeDistFactor` при большой угловой скорости целевой курс смещается на тормозной путь, чтобы не проскочить нужный heading.
- При `turnInPlace=true` (default) на больших углах `ChangeSpeed` снижает линейную скорость до `turnModSpeed`, которая зависит от `maxTurnAngle`/`reqTurnAngle` (см. [ground.md](ground.md)). При `turnInPlace=false` минимальная скорость на повороте ограничена `turnInPlaceSpeedLimit`.
- `turnRate`/`turnAccel`/`turnInPlaceSpeedLimit` можно менять через `SetGroundMoveTypeData` (`turnRate`, `turnAccel`; `turnInPlaceSpeedLimit` — только через UnitDef/Lua? В списке MoveCtrl нет `turnInPlaceSpeedLimit` — `PARTIAL`; меняется в UnitDef).

### Задний ход

- Доступен, если `rSpeed > 0`. `WantReverse` оценивает ETA переднего и заднего хода:
  `goalFwdETA = goalDist/maxSpeed`, `goalRevETA = goalDist/maxReverseSpeed`;
  `turnAngleDeg = acos(clamp(wpDir·frontdir, -1, 0))`, `fwdTurnAngle = (angle/360)*65536`, `revTurnAngle = 65536 - fwdTurnAngle`;
  `turnTimeMod=5` кадров; `apxFwdSpd = max(0, currentSpeed - 0.125*(fwdTurnAngleTime*decRate))` и аналогично назад;
  ETA включают время разгона/торможения; выбирается направление с меньшим ETA ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3616-L3669)).
- Если заданы Lua-поля `maxReverseDist > 0` и `minReverseAngle > 0`, решение проще: задний ход включается только при `currWayPointDist <= maxReverseDist && turnAngleDeg >= minReverseAngle`.
- `maxReverseSpeed` меняется через `SetGroundMoveTypeData("maxReverseSpeed", эльмы/с)` — значение делится на `GAME_SPEED` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3703-L3707)).

### Влияние terrain speed mod

`ChangeSpeed` умножает `targetSpeed` на `CMoveMath::GetPosSpeedMod(*md, owner->pos, flatFrontDir)` (клетка с учётом направления), а `wantedSpeed *= max(groundSpeedMod, 1)` — бонусы >1 сохраняются, штрафы применяются к `targetSpeed` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1306-L1409)). Т.е. на уклоне/в воде/в типе местности юнит может не достигать `maxSpeed`, но ускорение `accRate` остаётся прежним.

## Авиация

### `CStrafeAirMoveType`

- `accRate = max(0.01, UnitDef.maxAcc)` (для fighter/bomber default `0.065`), `decRate = max(0.01, maxDec)` ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L640-L646), [AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L102-L110)).
- В `UpdateAirPhysics`: скорость меняется через `spd += frontdir * accRate * throttle`, затем `spd *= invDrag` (или `crashDrag`); установившаяся скорость определяется `invDrag`, а не жёстким клампом `maxSpeed` (`SetMaxSpeed` подбирает drag под `accRate` и `maxSpeed`) ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1084-L1088), [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1313-L1325)).
- Угловые скорости: `yprDelta = control * (maxRudder/maxElevator/maxAileron) * linearSpeed`; т.е. управляемость растёт с текущей скоростью (`linearSpeed = spd.w`), при `speed=0` поверхности не работают ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1090-L1126)).
- Ограничения `maxBank`/`maxPitch`: часть проверок в `UpdateAirPhysics` закомментирована (`#if 0`), реально `maxBodyAngles` передаются в `GetControlSurfaceAngles` при расчёте отклонений; эффективность элеронов/рулей зависит от скорости и высоты (эвристики) ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1099-L1121), [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L881-L887)).
- `turnRadius` используется как подсказка в навигации (`TurnRadius = min(1000, turnRadius * speed)`), а не как физический радиус ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L100-L103), [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L840)).
- `BrakingDistance` переопределён в `CStrafeAirMoveType` с учётом `invDrag` (`a_i = a_{i-1}*r - d`) для планирования посадки ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1281-L1310)).

### `CHoverAirMoveType`

- Горизонтальная скорость плавно стремится к `wantedSpeed` шагом `accRate`/`decRate`: `delta = wantedSpeed - spd`; `deltaRate = mix(accRate, decRate, delta·spd < 0)`; если `|delta| < deltaRate` — сразу `wantedSpeed`, иначе `spd + delta/|delta| * deltaRate` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L848-L860)).
- Вертикальная скорость имеет свой `altitudeRate` и ограничения ускорения (`accRate * 1.5` вверх, `*0.7` вниз, `*2` у земли) ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L749-L793)).
- `turnRate` — максимальный шаг heading за кадр; `UpdateBanking` ограничивает крен `min(1, goalDist²*0.15²)` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L660-L745)).

## Lua-настройка

`Spring.MoveCtrl.SetGroundMoveTypeData(unitID, key, value)` поддерживает `turnRate`, `turnAccel`, `accRate`, `decRate`, `maxReverseSpeed`, `maxReverseDist`, `minReverseAngle`, `myGravity`, `maxSpeed`, `maxWantedSpeed` ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L911-L974)). `SetAirMoveTypeData` — `accRate`, `decRate`, `maxAcc`, `maxDec`, `maxBank`, `maxPitch`, `maxAileron`, `maxElevator`, `maxRudder`, `myGravity`, `turnRadius`; `SetGunshipMoveTypeData` — `accRate`, `decRate`, `turnRate`, `altitudeRate`, `maxDrift`, `wantedHeight` ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L780-L974)).

Пример (иллюстрация, `PARTIAL`):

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

## Типичные ошибки и ограничения

- **Ожидание, что `maxAcc` в эльмах/с²**: в `2026.11.11` `maxAcc`/`acceleration` и `maxDec`/`brakeRate` читаются как эльмы/кадр² (комментарий в `UnitDef.cpp`); для перевода в эльмы/с² умножьте на `GAME_SPEED² = 900`. Это может измениться в будущих версиях (`PARTIAL` — зафиксировано для pinned commit).
- **`turnRate=0`**: у `CGroundMoveType` клампится к минимуму `1` (не «мгновенный поворот» и не «без поворота»); у `CHoverAirMoveType` `turnRate = UnitDef.turnRate` без клампа, при `0` `UpdateHeading` не меняет heading (`AddHeading(0)`). `VERIFIED_SOURCE`.
- **Торможение в воздухе**: `GMTDefaultPathController::GetDeltaSpeed` обнуляет изменение скорости, если `owner->IsInAir()` — наземный юнит, подброшенный взрывом, не может разгоняться/тормозить в воздухе ([IPathController.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathController.cpp#L38-L44)).
- **`turnInPlace=false`**: скорость не падает ниже `turnInPlaceSpeedLimit` (но не выше `turnMaxSpeed`), из-за чего юнит может описывать широкие дуги; при `turnInPlaceAngleLimit=0` (default) `turnInPlace=true` фактически всегда снижает скорость до `turnModSpeed` при любом отклонении heading.
- **`accRate`/`decRate` не ограничиваются сверху** в `SetGroundMoveTypeData` (только `TurnRate` клампится в конструкторе; Lua может поставить любое число, включая отрицательное/NaN — `ASSERT_SYNCED` проверяет только NaN/Inf для `MoveCtrl.SetPhysics`, но не для `SetGroundMoveTypeData`; используйте разумные значения).
- **`allowGroundUnitGravity` и ускорение**: при включённом modrule гравитация карты добавляет вертикальную скорость в `CalcSpeedVectorInclGravity`, но `GetDeltaSpeed` всё ещё возвращает горизонтальное ускорение; поведение на склонах может отличаться (`PARTIAL`).
- **Авиация**: нет углового ускорения/инерции вращения — ориентация меняется пропорционально управлению и скорости; `maxBank`/`maxPitch` — мягкие ограничения эвристик (`PARTIAL`).
