# Строительство

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Раздел описывает нативную систему строительства: `CBuilder`, `CFactory`, `CBuilderCAI`, `CFactoryCAI`, `CUnitLoader`, `UnitDef`, `BuildInfo`, `CGameHelper` и синхронизированные `Allow*` call-in'ы.

## Общая архитектура

```mermaid
flowchart TD
    UD["UnitDef: builder / isFactory / yardMap / buildOptions / buildDistance / workerTime"] --> H["CUnitHandler::NewUnit"]
    H -->|isFactory| F["CFactory + CFactoryCAI"]
    H -->|IsBuilderUnit| B["CBuilder + CBuilderCAI"]
    H -->|IsBuildingUnit && IsExtractorUnit| E["CExtractorBuilding"]
    H -->|иначе| C["CUnit + CCommandAI"]
    B -->|"build-заказ (cmdID = -unitDefID)"| BC["CBuilderCAI::ExecuteBuildCmd"]
    F -->|build queue (отрицательный cmdID)| FC["CFactoryCAI::SlowUpdate → QueueBuild"]
    BC --> SB["CBuilder::StartBuild → TestUnitBuildSquare → LoadUnit(beingBuilt)"]
    FC --> FB["CFactory::Update → StartBuild → LoadUnit(beingBuilt)"]
    SB --> P["CUnit::AddBuildPower(builder, buildSpeed)"]
    FB --> P
    P --> R["cost * step, проверка ресурсов, AllowUnitBuildStep"]
    P -->|buildProgress >= 1| FIN["FinishedBuilding → UnitFinished"]
    FB -->|FinishBuild| FF["AssignBuildeeOrders → UnitFromFactory"]
```

Источники: [`UnitHandler.cpp#L67-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L67-L82), [`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70), [`BuilderCAI.cpp#L606-L720`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L606-L720), [`FactoryCAI.cpp#L374-L437`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L374-L437), [`Factory.cpp#L179-L360`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L179-L360), [`Unit.cpp#L2071-L2143`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2143) (`VERIFIED_SOURCE`).

| Класс / файл | Роль | Статус |
|---|---|---|
| `CUnitLoader::NewCommandAI` | Выбирает тип CommandAI по `UnitDef`: `CFactoryCAI`, `CBuilderCAI`, `CAirCAI`, `CMobileCAI` или базовый `CCommandAI` | `VERIFIED_SOURCE` [`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70) |
| `CUnitHandler::NewUnit` | Выбирает C++-класс юнита: `CFactory`, `CBuilder`, `CExtractorBuilding`, `CUnit` | `VERIFIED_SOURCE` [`UnitHandler.cpp#L67-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L67-L82) |
| `CBuilder` | Мобильный/статический строитель: `StartBuild`, `UpdateBuild`, `UpdateReclaim`, `UpdateResurrect`, `UpdateCapture`, `UpdateTerraform` | `VERIFIED_SOURCE` [`Builder.cpp#L103-L890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103-L890) |
| `CBuilderCAI` | Обработка команд строителя: `CMD_REPAIR` (в т. ч. assist), `CMD_RECLAIM`, `CMD_RESURRECT`, `CMD_CAPTURE`, `CMD_RESTORE`, `CMD_GUARD`, build-заказы | `VERIFIED_SOURCE` [`BuilderCAI.cpp#L529-L1418`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L529-L1418) |
| `CFactory` / `CFactoryCAI` | Очередь производства, выход юнитов, `fullHealthFactory`, отмена с возвратом | `VERIFIED_SOURCE` [`Factory.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp), [`FactoryCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp) |

## Предикаты `UnitDef`: строитель, фабрика, здание

`UnitDef` ([`UnitDef.h#L66-L89`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L66-L89), `VERIFIED_SOURCE`):

- `IsBuilderUnit()` = `builder && buildSpeed > 0 && buildDistance > 0`;
- `IsMobileBuilderUnit()` — `IsBuilderUnit() && !IsImmobileUnit()`;
- `IsStaticBuilderUnit()` — `IsBuilderUnit() && IsImmobileUnit()`;
- `IsImmobileUnit()` = `pathType == -1 && !canfly && speed <= 0`;
- `IsBuildingUnit()` = `IsImmobileUnit() && !yardmap.empty()`;
- `IsFactoryUnit()` = `isFactory`;
- `IsExtractorUnit()` = `extractsMetal > 0 && extractRange > 0`;
- `IsAirUnit()` = `pathType == -1 && canfly`;
- `RequireMoveDef()` = `canmove && speed > 0 && !canfly`.

Парсинг ключевых тегов ([`UnitDef.cpp#L344-L421`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L344-L421), [`UnitDef.cpp#L674-L708`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L674-L708), `VERIFIED_SOURCE`):

| Тег UnitDef | Значение / особенность |
|---|---|
| `builder` | `builder = udTable.GetBool("builder", false) && IsBuilderUnit()`; только после этого строитель считается `IsBuilderUnit` |
| `workerTime` | `buildSpeed`; без него `builder` не проходит `IsBuilderUnit()` (`buildSpeed > 0`) |
| `buildDistance` | по умолчанию `128`, принудительно не меньше `38` |
| `buildRange3D` | 3D-проверка дистанции (иначе 2D-цилиндр) |
| `canRepair` | `builder && repairSpeed > 0` |
| `canReclaim` | `builder && reclaimSpeed > 0` |
| `canCapture` | `canCapture && captureSpeed > 0` (по умолчанию `false`) |
| `canResurrect` | `canResurrect && resurrectSpeed > 0` (по умолчанию `false`) |
| `canRestore` | `builder && terraformSpeed > 0` |
| `canAssist` | по умолчанию `builder`; `false` у мобильного строителя означает, что он может начать стройку, но не сможет возобновить/ассистировать (подробнее см. [buildpower-assist.md](buildpower-assist.md)) |
| `isFactory` | по умолчанию `IsBuilderUnit() && IsBuildingUnit()`; если `true` без этих условий — сбрасывается с предупреждением |
| `footprintX`/`footprintZ` | умножаются на `SPRING_FOOTPRINT_SCALE` (2), результат — `xsize`/`zsize` |
| `yardMap` | обязателен для `IsBuildingUnit()`; парсится `CreateYardMap` |
| `buildOptions` | таблица имён юнитов; превращается в `UnitDef.buildOptions` (`std::unordered_map<int,std::string>`) |

### Yardmap и footprint

`xsize`/`zsize` задаются `footprintX`/`footprintZ` в единицах TA (умножаются на `SPRING_FOOTPRINT_SCALE`) ([`UnitDef.cpp#L674-L675`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L674-L675), `VERIFIED_SOURCE`). Для неподвижных юнитов `yardMap` разбирается в `CreateYardMap` ([`UnitDef.cpp#L818-L895`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L818-L895), `VERIFIED_SOURCE`). Если строка пустая — `yardmap` остаётся пустым, и юнит не считается зданием (`IsBuildingUnit() == false`).

Строка `yardMap` может начинаться с `h` (high-res: один символ на клетку `SQUARE_SIZE`); без `h` карта в 2 раза грубее и затем апскейлится 2:1. Символы ([`UnitDef.cpp#L848-L895`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L848-L895), [`SolidObject.h#L36-L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L36-L55), `VERIFIED_SOURCE`):

| Символ | `YardmapStates` | Смысл |
|---|---|---|
| `y` | `YARDMAP_OPEN` (0) | Всегда свободно: проходимо и застраиваемо |
| `s` | `YARDMAP_STACKABLE` (1) | Можно ставить поверх заблокированной клетки |
| `j` | `YARDMAP_GEOSTACKABLE` (2) | То же + требуется геотермаль (`needGeo`) |
| `c` | `YARDMAP_YARD` (4) | Проходимо, когда двор фабрики открыт |
| `i` | `YARDMAP_YARDINV` (8) | Проходимо, когда двор закрыт |
| `u` | `YARDMAP_UNBUILDABLE` (16) | Проходимо, но не застраиваемо |
| `b` | `YARDMAP_BUILDONLY` (32) | Застраиваемо, но не проходимо |
| `e` | `YARDMAP_EXITONLY` (64) | Закрыто для входа и для застройки |
| `g` | `YARDMAP_GEO` (= `BLOCKED`) | Блокирует, выставляет `needGeo = true` |
| `w`, `x`, `f`, `o` | `YARDMAP_BLOCKED` | Всегда блокирует (по умолчанию для незаданных клеток) |

`buildingMask` (по умолчанию `1`) — 16-битная маска, проверяемая по `buildingMaskMap` при размещении; клетки можно менять в Lua через `Spring.SetSquareBuildingMask(x, z, mask)` ([`LuaSyncedCtrl.cpp#L7266-L7285`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7266-L7285), `VERIFIED_SOURCE`).

## Размещение здания

`BuildInfo` ([`BuildInfo.h#L11-L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/BuildInfo.h#L11-L59), [`BuildInfo.cpp#L38-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/BuildInfo.cpp#L38-L69), `VERIFIED_SOURCE`) хранит `def`, `pos`, `buildFacing` и умеет `Parse(Command)`: требует минимум 3 параметра позиции, `cmdID < 0`; четвёртый параметр (если есть) — `buildFacing % 4`. `GetXSize/GetZSize` меняют местами размеры при нечётном `buildFacing`.

1. **Сетка постройки.** `CGameHelper::Pos2BuildPos` привязывает позицию к сетке с шагом `BUILD_SQUARE_SIZE` (16 эльмов; `BUILD_GRID_RESOLUTION == 2`) и вычисляет высоту через `GetBuildHeight` ([`GameHelper.cpp#L992-L1012`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L992-L1012), `VERIFIED_SOURCE`). Lua-обёртка — `Spring.Pos2BuildPos(unitDefID, x, y, z [, facing])` ([`LuaSyncedRead.cpp#L8342-L8372`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8342-L8372), `VERIFIED_SOURCE`).
2. **Проверка площадки.** `CGameHelper::TestUnitBuildSquare` перебирает клетки footprint и вызывает `TestBuildSquare` ([`GameHelper.cpp#L1252-L1470`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L1252-L1470), `VERIFIED_SOURCE`). Проверяются:
   - `needGeo` (наличие геотермальной фичи рядом);
   - `CheckTerrainConstraints` — глубина воды (`minWaterDepth`/`maxWaterDepth`), уклон/`maxHeightDif`, `floatOnWater` ([`GameHelper.cpp#L1566-L1628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L1566-L1628), `VERIFIED_SOURCE`);
   - `buildingMaskMap` и эффекты yardmap (`BLOCK_BUILDING`);
   - блокирующие объекты: фичи (reclaimable → `BUILDSQUARE_RECLAIMABLE` + возврат `feature`, иначе `BUILDSQUARE_BLOCKED`), неподвижные юниты (stackable/`TestBlockSquareForBuildOnly` → OPEN, иначе BLOCKED), мобильные юниты → `BUILDSQUARE_OCCUPIED`.
   - Статусы: `BUILDSQUARE_BLOCKED = 0`, `BUILDSQUARE_OCCUPIED = 1`, `BUILDSQUARE_RECLAIMABLE = 2`, `BUILDSQUARE_OPEN = 3` ([`GameHelper.h#L122-L127`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.h#L122-L127), `VERIFIED_SOURCE`).
   - Если `synced`, дополнительно обновляются блокировочные карты соседних движущихся юнитов, чтобы не «замуровать» их устаревшими позициями ([`GameHelper.cpp#L1308-L1330`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L1308-L1330), `VERIFIED_SOURCE`).
3. **Lua-проверки.** `Spring.TestBuildOrder(unitDefID, x, y, z, facing)` → `blocking` и, если есть, `featureID` ([`LuaSyncedRead.cpp#L8228-L8296`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8228-L8296), `VERIFIED_SOURCE`). Нюанс: **значение 3 (`OPEN`) приводится к 2 (`RECLAIMABLE`)** для обратной совместимости, поэтому `3` эта функция фактически не возвращает; `2` без `featureID` означает свободно ([`LuaSyncedRead.cpp#L8248-L8258`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8248-L8258), `VERIFIED_SOURCE`). `Spring.TestBuildOrderOverlap(queuedBuild, proposedBuild)` проверяет пересечение с очередью строителя/фабрики с учётом `system.useYardmapsForQueuedBuildOverlap` ([`LuaSyncedRead.cpp#L8310-L8340`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8310-L8340), `VERIFIED_SOURCE`).
4. **Старт постройки.** У строителя `CBuilderCAI::ExecuteBuildCmd` после сближения с площадкой вызывает `AllowUnitCreation(build.def, owner, &build)`, проверяет лимит команды и вызывает `CBuilder::StartBuild` ([`BuilderCAI.cpp#L606-L720`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L606-L720), `VERIFIED_SOURCE`). `StartBuild` ещё раз проверяет площадку (`TestUnitBuildSquare` с `allyteam = -1`, чтобы видеть замаскированные объекты), проверяет `maxThisUnit`, ждёт `inBuildStance` у скрипта, создаёт юнит через `UnitLoader::LoadUnit(..., beingBuilt=true)` и при необходимости запускает терраформирование ([`Builder.cpp#L748-L888`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L748-L888), `VERIFIED_SOURCE`). Если в точке уже стоит недостроенный нанофрейм, который можно ассистить, строитель начинает помогать (`CMD_REPAIR` internal) ([`BuilderCAI.cpp#L490-L540`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L490-L540), `VERIFIED_SOURCE`).
5. **Блокировка фичами.** Если площадка занята reclaimable-фичей, строитель автоматически кладёт `CMD_RECLAIM` на фичу (`ReclaimFeature`), а затем повторяет стройку; если фича не reclaimable — заказ отменяется ([`BuilderCAI.cpp#L573-L606`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L573-L606), [`BuilderCAI.cpp#L690-L710`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L690-L710), `VERIFIED_SOURCE`).

## Синхронизированные call-in'ы строительства

Вызываются только в synced-контексте (`LuaRules`/`LuaGaia`); по умолчанию возвращают `true`/`allow`, если функция не определена ([`LuaHandleSynced.cpp#L587-L830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L587-L830), [`LuaHandleSynced.cpp#L1094-L1135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1094-L1135), [`LuaHandleSynced.cpp#L1278-L1320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1278-L1320), `VERIFIED_SOURCE`):

| Call-in | Аргументы | Возврат | Где вызывается |
|---|---|---|---|
| `AllowUnitCreation` | `unitDefID, builderID, builderTeam [, x, y, z, facing]` | `allow, dropOrder` | Фабрика (`QueueBuild`, без координат) и строитель (`ExecuteBuildCmd`, с координатами) |
| `AllowUnitBuildStep` | `builderID, builderTeam, unitID, unitDefID, part` | `allow` | Каждый шаг `CUnit::AddBuildPower`: стройка, ремонт, реклейм юнита; `part` — доля прогресса за шаг |
| `AllowUnitCaptureStep` | `builderID, builderTeam, unitID, unitDefID, part` | `allow` | Дополнительно к `AllowUnitBuildStep` при захвате (`CBuilder::UpdateCapture`) |
| `AllowFeatureBuildStep` | `builderID, builderTeam, featureID, featureDefID, part` | `allow` | Реклейм/ремонт/ресёррект фич; знак `part` зависит от операции |
| `AllowUnitTransfer` | `unitID, unitDefID, oldTeam, newTeam, capture` | `allow` | `CUnit::ChangeTeam` (передача/захват) |
| `AllowCommand` | 10 аргументов: `unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua` | `allowCmd` | Перед постановкой команды в очередь (`CCommandAI::GiveCommand`) |
| `AllowBuilderHoldFire` | `unitID, unitDefID, action` (`-1` build, `CMD.REPAIR`, `CMD.RECLAIM`, `CMD.RESTORE`, `CMD.RESURRECT`, `CMD.CAPTURE`) | `actionAllowed` | `CUnit::TempHoldFire` при начале строительных действий |
| `TerraformComplete` | `unitID, unitDefID, unitTeam, buildUnitID, buildUnitDefID, buildUnitTeam` | `stop` | После выравнивания грунта под здание (`levelGround`) |

> Примечание: `AllowCommand` в C++ получает `playerNum` восьмым аргументом (итого 10 значений), хотя doc-комментарий и инвентаризация перечисляют 9 ([`LuaHandleSynced.cpp#L625-L650`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L625-L650), [`LuaUtils.cpp#L970-L983`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L970-L983), `VERIFIED_SOURCE`; doc — `PARTIAL`). Подробнее — [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md).

## Подстраницы

| Страница | Содержание |
|---|---|
| [buildpower-assist.md](buildpower-assist.md) | `buildPower`/`buildSpeed`, `AddBuildPower`, несколько строителей, assist, лимиты, `GetUnitBuildParams` |
| [factories-and-queues.md](factories-and-queues.md) | Очереди `CFactoryCAI`, `GiveOrderToUnit`, отмена/возврат, `GetFactoryCommands`, `fullHealthFactory`, `InsertUnitCmdDesc` |
| [construction-decay.md](construction-decay.md) | `constructionDecay`/`constructionDecayTime`/`constructionDecaySpeed`, `Game.*`, формула распада |
| [repair-reclaim-assist.md](repair-reclaim-assist.md) | Ремонт, реклейм, ресёррект, assist/guard, `SetUnitResourcing`, `SetFeature*`, что нативно, а что нет |
| [capture.md](capture.md) | Захват: `canCapture`, `captureEnergyCostFactor`, `TransferUnit`, `UnitTaken/Given` |
| [terraforming.md](terraforming.md) | `craterMult`, `Spring.AdjustHeightMap`, `LevelHeightMap`, `SetHeightMapFunc`, `RevertHeightMap`, `CMD_RESTORE` |
| [examples.md](examples.md) | Завод с очередью, цепочка строительства, ремонт, техдерево и терраформинг |

## Связанные разделы

- [../economy/construction-costs.md](../economy/construction-costs.md) — стоимость/время и `AddBuildPower`.
- [../economy/production.md](../economy/production.md) — фабрики и `stockpile`.
- [../units/builders-and-factories.md](../units/builders-and-factories.md) — обзорная страница по строителям/фабрикам.
- [../maps/heightmap-terrain.md](../maps/heightmap-terrain.md) — рельеф и `SmoothHeightMesh`.
