# Транспорт

**Статус:** `VERIFIED_SOURCE` (`Unit.cpp`, `UnitDef.cpp`, `MobileCAI.cpp`, `UnitScript.h`, `LuaSyncedCtrl.cpp`).

## Когда юнит считается транспортом

`UnitDef::IsTransportUnit()` = `transportCapacity > 0 && transportMass > 0` (`UnitDef.h#L66`). Только такой юнит может перевозить других (`CUnit::CanTransport`, [`Unit.cpp#L2586`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2586)). Транспорт может быть наземным, воздушным (обычно `CHoverAirMoveType`, коды `isFirePlatform`, `holdSteady`, `releaseHeld`) или кораблём.

## Ограничения `CUnit::CanTransport(unit)`

Проверки по порядку (`Unit.cpp#L2586`):

1. Транспорт должен быть `IsTransportUnit()`; перевозимый не должен уже иметь транспортера.
2. Событие `AllowUnitTransport(transporterID, transporterDefID, transporterTeam, transporteeID, transporteeDefID, transporteeTeam)`.
3. `transportByEnemy` (по умолчанию `true`): если `false`, нельзя перевозить врагов; свои/союзные разрешены (проверка `teamHandler.AlliedTeams`).
4. `transportCapacityUsed < transportCapacity`; у перевозимого `cantBeTransported == false`. `cantBeTransported` по умолчанию: `true` для неподвижных юнитов (`!RequireMoveDef()`), иначе `false`; может быть переопределён в `UnitDef`. Глобальные `modInfo.transportGround/Hover/Ship/Air` (по умолчанию ground=true, hover/ship/air=false) в `UnitDef.cpp` принудительно запрещают транспорт для соответствующих классов движения (`UnitDef.cpp#L620-L630`).
5. Нельзя перевозить замаскированного врага (`unit->isCloaked && !AlliedTeams`).
6. Габариты: `unit->xsize <= transportSize * SPRING_FOOTPRINT_SCALE`, `unit->xsize >= minTransportSize * SPRING_FOOTPRINT_SCALE` (сравнение идёт по `xsize`, который уже `footprint * 2`; `SPRING_FOOTPRINT_SCALE = 2`). Аналогично масса: `unit->mass < CSolidObject::DEFAULT_MASS` (нельзя перевозить «недоделанные»/неинициализированные), `mass >= minTransportMass` (по умолчанию 0), `mass + transportMassUsed <= transportMass`.
7. `CanLoadUnloadAtPos(unit->pos, unit)`: проверка рельефа/воды/уклона с учётом ограничений перевозимого и возможностей транспорта (для воды/хова/построек — `GetTransporteeWantedHeight`), а также отсутствия циклов перевозки (транспорт не может везти того, кто везёт его).

## Погрузка, удержание и выгрузка

- **`AttachUnit(unit, piece, force=false)`** ([`Unit.cpp#L2637`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2637)):
  - если юнит уже на этом транспорте — просто меняет `piece` (событие `UnitLoaded` повторно не шлётся);
  - если на другом транспорте — сначала `DetachUnit`;
  - иначе проверяет `CanTransport` (если не `force`), добавляет зависимости `DEPENDENCE_TRANSPORTEE`/`TRANSPORTER`, ставит `transporter`, `loadingTransportId=-1`, **оглушает** перевозимого, если транспорт не `isFirePlatform` (`unit->SetStunned(!isFirePlatform && IsTransportUnit())`); снимает с выделения, `UnBlock`, при необходимости возвращает терраин (`RestoreGround` для зданий), добавляет в `transportedUnits`, увеличивает `transportCapacityUsed` на `unit->xsize / SPRING_FOOTPRINT_SCALE`, `transportMassUsed += unit->mass`, `mass += unit->mass`, останавливает moveType, уведомляет `UnitLoaded(unitID, unitDefID, team, transportID, transportTeam)` и `BuggerOff` вокруг транспорта.
  - Оглушение снимается только для `isFirePlatform=true` (перевозимые могут стрелять из платформы); в остальных случаях перемещаемый юнит не получает обычных приказов и не обновляет оружие, пока его не выгрузят.
- **Позиционирование перевозимых**: `CUnit::UpdateTransportees` вызывается после анимации каждый кадр (`UnitHandler::UpdatePostAnimation`). Если `piece >= 0`, позиция берётся из `script->GetPiecePos(piece)` и `GetObjectSpacePos`; при `holdSteady=true` ориентация перевозимого копируется с матрицы piece (`script->GetPieceMatrix`), иначе — с корпуса транспорта (`heading`, `updir`, `frontdir`, `rightdir`). Перемещаемый `Move(...)` в эту точку и обновляет aim/mid позиции. При `attachUnit` с `piece < 0` юнит скрывается (`UpdateVoidState(true)`).
- **Погрузка через приказы**: `CMobileCAI::ExecuteLoadUnits`/`LoadStillValid` проверяет `loadingRadius` (по умолчанию 220), `AllowUnitTransportLoad`, вычисляет `GetTransporteeWantedHeight`/`GetTransporteeWantedHeading`. Для воздушного транспорта (`CHoverAirMoveType`) требуется совпадение высоты/угла (`AIRTRANSPORT_DOCKING_ANGLE = 50°`, `AIRTRANSPORT_DOCKING_RADIUS = 16` — жёстко заданы в `MobileCAI.h`), после чего вызывает `script->BeginTransport(unit)` и `AttachUnit(unit, script->QueryTransport(unit))`. Для наземного — `script->TransportPickup(unit)` (анимация) и затем погрузка. В Lua callin `BeginTransport(passengerID)` / `QueryTransport(passengerID)` / `TransportPickup(passengerID)`.
- **Выгрузка:** `transportUnloadMethod` (`0` land, `1` drop/flyover, `2` landflood; `UNLOAD_LAND`/`UNLOAD_DROP`/`UNLOAD_LANDFLOOD` в `MobileCAI.cpp`). `CMD_UNLOAD_UNIT` (один юнит) или `CMD_UNLOAD_UNITS` (область/точка, радиус). `MobileCAI` вызывает `script->TransportDrop(passengerID, x, y, z)` для выгружаемого (наземный/воздушный при сбросе) и `script->EndTransport()` по завершении. Для `CHoverAirMoveType` выгрузка идёт через `DetachUnit`/`DetachUnitFromAir`; при `UNLOAD_DROP` — падение с `Drop`; после выгрузки в `landflood` транспорт получает `UpdateLanded`. Lua call-in `TransportDrop` получает `passengerID, x, y, z` в мировых координатах. `StartUnload` в `2026.11.11` не вызывается из `MobileCAI` (см. `events-callins.md`).
- **Смерть транспорта**: `ReleaseTransportees(attacker, selfDestruct, reclaimed)` ([`Unit.cpp#L854`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L854)): если `releaseHeld=false`, перевозимые получают `DoDamage(DamageArray(1e6f), ...)` и `KillUnit` (не выживают при гибели транспорта); если `releaseHeld=true` — выгружаются в ближайшие свободные места (для надземных — с `UpdateVoidState(false)` и `LeaveTransport`, для воздуха — падение/выброс), вызывается `UnitUnloaded`. `fallSpeed`/`unitFallSpeed` задают скорость падения при `Drop` (см. `CUnit::Drop`, `Unit.cpp#L643`).

## `UnitDef`-поля транспорта

| Поле (вход `UnitDef`) | Lua-поле | Смысл |
|---|---|---|
| `transportCapacity` | `transportCapacity` | вместимость в единицах `xsize / SPRING_FOOTPRINT_SCALE` |
| `transportMass` | `transportMass` | максимальная суммарная масса (по умолчанию 100000) |
| `minTransportMass` | `minTransportMass` | минимальная масса перевозимого (по умолчанию 0) |
| `transportSize`/`minTransportSize` | те же | максимальный/минимальный габарит (сравнивается с `xsize` перевозимого) |
| `loadingRadius` | `loadingRadius` | радиус погрузки/выгрузки (по умолчанию 220) |
| `unloadSpread` | `unloadSpread` | разброс точек выгрузки (по умолчанию 5) |
| `isFirePlatform` | `isFirePlatform` | перевозимые не оглушаются и могут стрелять |
| `holdSteady` | `holdSteady` | привязка ориентации перевозимого к piece |
| `releaseHeld` | `releaseHeld` | выживание перевозимых при смерти транспорта |
| `transportByEnemy` | `transportByEnemy` | разрешён ли захват врагов транспортом |
| `transportUnloadMethod` | `transportUnloadMethod` | 0 land, 1 drop, 2 landflood |
| `fallSpeed`, `unitFallSpeed` | те же | скорости падения при сбросе |
| `cantBeTransported` | `cantBeTransported` | запрет перевозки юнита (по умолчанию `!RequireMoveDef()`) |

## Lua API и события

- События: `AllowUnitTransport`, `AllowUnitTransportLoad(..., x,y,z)`, `AllowUnitTransportUnload(..., x,y,z)`, `UnitLoaded(unitID, unitDefID, team, transportID, transportTeam)`, `UnitUnloaded(...)`.
- Команды: `CMD_LOAD_UNITS`, `CMD_LOAD_ONTO`, `CMD_UNLOAD_UNITS`, `CMD_UNLOAD_UNIT`. Приказы `LOAD_ONTO` позволяют загрузить выбранный юнит на указанный транспорт.
- Чтение: `Spring.GetUnitTransporter(unitID)` → ID транспорта или nil; `Spring.GetUnitIsTransporting(unitID)` → список ID перевозимых (или nil); `Spring.GetUnitHeight`, `Spring.GetUnitRadius`.
- Скриптовые callin'ы: `BeginTransport(passengerID)`, `QueryTransport(passengerID) -> piece`, `TransportPickup(passengerID)`, `TransportDrop(passengerID, x,y,z)`, `EndTransport()`, `StartUnload()` (в исходниках `2026.11.11` `StartUnload` объявлен в `UnitScript`/`CobInstance`/`LuaUnitScript`, но вызовов из `MobileCAI` не найдено — `PARTIAL`: не рассчитывайте на него в 2026.11.11). `QueryLandingPads` также не имеет вызовов в симуляции (`PARTIAL`), см. [animations/events-callins.md](../animations/events-callins.md).

## Пример конфигурации (иллюстративно)

```lua
-- units/airtransport.lua (фрагмент, не запускался)
local unitDef = {
    name                = "airtransport",
    objectName          = "airtransport.s3o",
    canFly              = true,
    hoverAttack         = true,      -- CHoverAirMoveType
    builder             = false,
    transportCapacity   = 4,
    transportSize       = 2,
    minTransportSize    = 1,
    transportMass       = 800,
    minTransportMass    = 0,
    loadingRadius       = 180,
    isFirePlatform      = false,     -- перевозимые оглушаются
    holdSteady          = false,
    releaseHeld         = true,      -- пассажиры не гибнут вместе с транспортом
    transportByEnemy    = false,
    transportUnloadMethod = 1,       -- flyover drop
    fallSpeed           = 0.2,
    -- ...
}
return { airtransport = unitDef }
```

## Ссылки

- [`rts/Sim/Units/Unit.cpp` — CanTransport/AttachUnit/DetachUnit/UpdateTransportees/ReleaseTransportees](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2586)
- [`rts/Sim/Units/CommandAI/MobileCAI.cpp` — ExecuteLoadUnits/Unload](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L1463)
- [`rts/Sim/Units/UnitDef.cpp` — транспортные поля и ограничения](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L538)
- [`rts/Sim/Misc/ModInfo.h` — transportGround/Hover/Ship/Air](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.h#L150)
