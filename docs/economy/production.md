# Производство: очереди фабрик и stockpile

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Описаны `CFactory`, `CFactoryCAI`, команды очередей и механизм `stockpile`; Lua API — по зарегистрированным функциям и их C++ реализациям.

## Модель фабрики

Фабрика — это `UnitDef`, у которого `IsFactoryUnit()` истинно. По умолчанию `isFactory` вычисляется как `IsBuilderUnit() && IsBuildingUnit()`, то есть неподвижный строитель с непустым `yardMap`; явный `isFactory=true` без этих условий сбрасывается с предупреждением ([`UnitDef.cpp#L680-L688`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L680-L688), `VERIFIED_SOURCE`). Класс юнита — `CFactory` (`CUnitHandler::NewUnit`), CommandAI — `CFactoryCAI` ([`UnitHandler.cpp#L67-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L67-L82), [`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70), `VERIFIED_SOURCE`).

У `CFactoryCAI` две очереди ([`FactoryCAI.cpp#L57-L126`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L57-L126), [`FactoryCAI.h#L13-L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.h#L13-L45), `VERIFIED_SOURCE`):

| Очередь | Поле | Что содержит |
|---|---|---|
| Производство/команды фабрики | `commandQue` (`BuildQueueType`) | Заказы на постройку (отрицательный `cmdID = -unitDefID`) и служебные команды вроде `CMD_STOP`/`CMD_WAIT` |
| Приказы новым юнитам (rally) | `newUnitCommands` (`NewUnitQueueType`) | `CMD_MOVE`, `CMD_PATROL`, `CMD_FIGHT`, `CMD_GUARD`, `CMD_WAIT` и т. п., которые копируются готовому юниту |

`buildOptions` — карта `cmdID -> количество в очереди`; `CFactoryCAI` обновляет её при добавлении/удалении заказов и меняет `params` иконки для отображения счётчика ([`FactoryCAI.cpp#L162-L294`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L162-L294), [`FactoryCAI.cpp#L455-L479`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L455-L479), `VERIFIED_SOURCE`). Список доступных заказов строится из `UnitDef.buildOptions` в конструкторе `CFactoryCAI`; неизвестный `UnitDef` в `buildOptions` приводит к `content_error` ([`FactoryCAI.cpp#L86-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L86-L124), `VERIFIED_SOURCE`).

## Жизненный цикл заказа

```mermaid
sequenceDiagram
    participant L as Lua/UI
    participant FCAI as CFactoryCAI
    participant F as CFactory
    participant U as CUnit (нанофрейм)

    L->>FCAI: GiveOrderToUnit(factory, -unitDefID, {}, opts)
    FCAI->>FCAI: buildOptions / commandQue (множитель SHIFT/CTRL)
    loop SlowUpdate
        FCAI->>F: QueueBuild(buildeeDef, cmd)
        F->>F: проверка maxThisUnit, AtUnitLimit, AllowUnitCreation
        F->>U: StartBuild → LoadUnit(beingBuilt=true)
        F->>U: UpdateBuild → AddBuildPower(buildSpeed)
        U-->>F: buildProgress == 1 → FinishedBuilding → UnitFinished
        F->>F: FinishBuild → AssignBuildeeOrders + UnitFromFactory
        FCAI->>FCAI: FactoryFinishBuild → DecreaseQueueCount
    end
    L->>FCAI: CMD.STOP / отмена
    FCAI->>F: StopBuild → возврат metal, KillUnit(DAMAGE_FACTORY_CANCEL)
```

Источники: [`FactoryCAI.cpp#L162-L294`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L162-L294), [`FactoryCAI.cpp#L370-L437`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L370-L437), [`Factory.cpp#L107-L360`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L107-L360), [`Unit.cpp#L2085-L2109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2085-L2109) (`VERIFIED_SOURCE`).

### `QueueBuild` и `AllowUnitCreation`

`CFactory::QueueBuild` ([`Factory.cpp#L313-L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L313-L335), `VERIFIED_SOURCE`):

1. Если `curBuild != nullptr` или у команды достигнут общий лимит юнитов (`AtUnitLimit()`), возвращает `FACTORY_KEEP_BUILD_ORDER` (заказ остаётся в очереди и будет повторён позже).
2. Если `NumUnitsByTeamAndDef(team, defID) >= maxThisUnit`, возвращает `FACTORY_SKIP_BUILD_ORDER` (заказ удаляется).
3. Вызывает `AllowUnitCreation(buildeeDef, this, nullptr)` (`SyncedCallins:AllowUnitCreation`); для фабрики `buildInfo == nullptr`, поэтому в Lua приходят только `unitDefID, builderID, builderTeam` ([`LuaHandleSynced.cpp#L654-L700`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L654-L700), `VERIFIED_SOURCE`). Возврат `allow=false, dropOrder=true` → `FACTORY_SKIP_BUILD_ORDER`; `allow=false, dropOrder=false` → `FACTORY_KEEP_BUILD_ORDER`.
4. Иначе сохраняет `finishedBuildCommand` и `curBuildDef` и возвращает `FACTORY_NEXT_BUILD_ORDER`.

Для строителя (`CBuilderCAI::ExecuteBuildCmd`) тот же `AllowUnitCreation` вызывается с заполненным `BuildInfo` (передаются `x,y,z,facing`) непосредственно перед попыткой `StartBuild` ([`BuilderCAI.cpp#L606-L720`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L606-L720), `VERIFIED_SOURCE`). Если `allow=false` и `dropOrder=false`, строитель ждёт; при `dropOrder=true` — сбрасывает заказ.

### Открытие/закрытие выходной площадки и `fullHealthFactory`

`CFactory::Update` ([`Factory.cpp#L107-L177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L107-L177), `VERIFIED_SOURCE`):

- Если есть `curBuildDef` (ожидание начала стройки) и площадка закрыта, `CanOpenYard`/`OpenBlockingYard` открывают двор, вызывается `script->Activate()`, после чего фабрика ждёт `inBuildStance` и вызывает `StartBuild`.
- Пока идёт постройка, `UpdateBuild` двигает нанофрейм по `QueryBuildInfo()` и вызывает `buildee->AddBuildPower(this, buildSpeed)`; при `CMD.WAIT` в голове `commandQue` вызывается `AddBuildPower(0)`, чтобы нанофрейм не распадался (decay), но не продвигался.
- При простое без `curBuild` двор закрывается через `GAME_SPEED * (UNIT_SLOWUPDATE_RATE >> 1)` кадров (`script->Deactivate()`), если `CanCloseYard`.
- `fullHealthFactory = true` заставляет `FinishBuild` вернуться без выпуска, пока `buildee->health < buildee->maxHealth`; фактически фабрика продолжает «достраивать» здоровье через ветку ремонта `AddBuildPower` ([`UnitDef.cpp#L417`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L417), [`Factory.cpp#L286-L311`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L286-L311), `VERIFIED_SOURCE`).
- `FinishBuild` при выпуске вызывает `AssignBuildeeOrders`: если у юнита нет приказов или он мобильный, копирует `newUnitCommands` (с `SHIFT_KEY`) и/или отправляет юнита в свободную точку перед фабрикой (`SendToEmptySpot`); затем событие `UnitFromFactory(unitID, unitDefID, unitTeam, factID, factDefID, userOrders)` ([`Factory.cpp#L286-L311`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L286-L311), [`Factory.cpp#L376-L520`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L376-L520), [`LuaHandle.cpp#L1171-L1200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1171-L1200), `VERIFIED_SOURCE`). Правило `construction.insertBuiltUnitMoveCommand` (по умолчанию `true`) добавляет промежуточный `CMD_MOVE` при выпуске наземных юнитов ([`ModInfo.cpp#L62-L72`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L62-L72), `VERIFIED_SOURCE`).

## Опции команд очереди

`GetCountMultiplierFromOptions` в `CFactoryCAI` ([`FactoryCAI.cpp#L146-L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L146-L150), `VERIFIED_SOURCE`): `CMD.OPT_SHIFT` умножает количество на `5`, `CMD.OPT_CTRL` — на `20` (оба — произведение). `CMD.OPT_RIGHT` убирает последний соответствующий заказ из `commandQue` (с `CMD.OPT_ALT` — с начала очереди), заменяя его на `CMD_STOP` ([`FactoryCAI.cpp#L246-L267`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L246-L267), `VERIFIED_SOURCE`). `CMD.OPT_ALT` без right-click вставляет заказ в начало (или после текущего при `repeatOrders`) как внутренний (`INTERNAL_ORDER`) ([`FactoryCAI.cpp#L267-L294`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L267-L294), `VERIFIED_SOURCE`).

Константы опций в Lua: `CMD.OPT_META = 4`, `CMD.OPT_INTERNAL = 8`, `CMD.OPT_RIGHT = 16`, `CMD.OPT_SHIFT = 32`, `CMD.OPT_CTRL = 64`, `CMD.OPT_ALT = 128` ([`LuaConstCMD.cpp#L28-L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp#L28-L41), `VERIFIED_SOURCE`).

### `CMD.INSERT` и `CMD.REMOVE`

- Обычные команды (не build) с `CMD.OPT_SHIFT` попадают в `newUnitCommands` — это приказы, которые получат новые юниты. Без `SHIFT` `newUnitCommands` очищается и заменяется новой командой (кроме `CMD_MOVE` и служебных исключений) ([`FactoryCAI.cpp#L172-L237`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L172-L237), `VERIFIED_SOURCE`).
- `CMD.INSERT` вставляет команду в очередь (в `CCommandAI::ExecuteInsert`) c учётом `tag` и `RIGHT_MOUSE_KEY`; для фабричной очереди вызывается `InsertBuildCommand` ([`CommandAI.cpp#L1118-L1218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1118-L1218), [`FactoryCAI.cpp#L297-L312`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L297-L312), `VERIFIED_SOURCE`). `CMD.INSERT` принимает параметры `{tag, cmdID, options, ...params}` (см. `ExecuteInsert`).
- `CMD.REMOVE` по умолчанию удаляет команды **по `tag`**; с `CMD.OPT_ALT` — по `cmdID`. Для фабрики без `CMD.OPT_CTRL` удаление идёт из `newUnitCommands` (очереди приказов новых юнитов); чтобы удалять из очереди производства, нужны `CMD.OPT_CTRL` (+ `CMD.OPT_ALT` для фильтра по `cmdID`, где build-команда задаётся отрицательным `-unitDefID`) ([`CommandAI.cpp#L1220-L1295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1220-L1295), [`LuaConstCMD.cpp#L117-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp#L117-L145), `VERIFIED_SOURCE`).

## Отмена и возврат ресурсов

`CFactory::StopBuild` ([`Factory.cpp#L337-L353`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L337-L353), `VERIFIED_SOURCE`):

- вызывает `script->StopBuilding()`;
- если `curBuild->beingBuilt`, возвращает **только металл**: `AddResources({cost.metal * buildProgress, 0}, false)` (без множителя дохода и без возврата энергии) и уничтожает нанофрейм с причиной `DAMAGE_FACTORY_CANCEL` ([`Factory.cpp#L343-L350`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L343-L350), `VERIFIED_SOURCE`);
- сбрасывает `curBuild`/`curBuildDef`.

Отмена текущего производства происходит через `CMD_STOP` в `commandQue` (`CFactoryCAI::ExecuteStop` → `fac->StopBuild()`), а также при смене головы очереди/несоответствии `curBuild` заказу (`BuildeeChangeCheck`) ([`FactoryCAI.cpp#L152-L161`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L152-L161), [`FactoryCAI.cpp#L431-L438`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L431-L438), `VERIFIED_SOURCE`). Повторные подряд идущие `CMD_STOP` оптимизированы: выполняется только последний в серии, остальные снимаются со входа очереди ([`FactoryCAI.cpp#L400-L429`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L400-L429), `VERIFIED_SOURCE`).

> **Отличие от строителя:** `CBuilder::StopBuild` не уничтожает поставленный нанофрейм; он лишь отпускает цель и останавливает скрипт/удержание огня ([`Builder.cpp#L714-L746`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L714-L746), `VERIFIED_SOURCE`). Незавершённый нанофрейм затем распадается по `constructionDecay` (с частичным возвратом металла) или может быть достроен другим строителем — см. [../construction/construction-decay.md](../construction/construction-decay.md) и [../construction/buildpower-assist.md](../construction/buildpower-assist.md).

## Lua API очередей фабрики

| API | Что возвращает / делает | Особенности | Статус |
|---|---|---|---|
| `Spring.GetFactoryCommands(unitID, count)` | Список команд из `CFactoryCAI::commandQue` (очередь производства/служебных команд) | `count = -1` — все; `count = 0` — устаревшее количество (используйте `GetFactoryCommandCount`); для не-фабрики возвращает `nil` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6494-L6542`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6494-L6542) |
| `Spring.GetFactoryCommandCount(unitID)` | Размер `commandQue` фабрики | `nil`, если не фабрика | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6567-L6596`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6567-L6596) |
| `Spring.GetFactoryCounts(unitID [, count, addCmds])` | Таблица-массив групп подряд идущих команд: `{ [1] = {[-cmdID] = count}, ..., n = число_групп }` по `commandQue`; по умолчанию только build-команды, `addCmds=true` добавляет остальные | Поле `n` — число групп; это не плоский словарь `{[-cmdID]=count}` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6629-L6716`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6629-L6716) |
| `Spring.GetFullBuildQueue(unitID)` | Очередь сборки: 2 значения — массив таблиц `{unitDefID -> count}` (только `cmdID < 0`) и число групп | Не фильтрует по `buildOptions` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6752-L6834`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6752-L6834) |
| `Spring.GetRealBuildQueue(unitID)` | То же, но только то, что юнит реально может строить (`buildOptions` по имени) | — | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6836-L6849`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6836-L6849) |
| `Spring.GetUnitCommands(unitID, count)` / `GetUnitCurrentCommand(unitID [, idx])` / `GetUnitCommandCount(unitID)` | Для фабрики работают с `newUnitCommands` (rally-очередью новых юнитов), а не с `commandQue` | Это зафиксировано в коде: `queue = factoryCAI ? &factoryCAI->newUnitCommands : &commandAI->commandQue` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6444-L6500`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6444-L6500), [`LuaSyncedRead.cpp#L6390-L6440`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6390-L6440) |
| `Spring.GetFactoryBuggerOff(unitID)` / `SetFactoryBuggerOff(unitID, ...)` | Чтение/запись параметров разгона юнитов с выходной площадки (`boPerform`, `boOffset`, `boRadius`, `boRelHeading`, `boSherical`, `boForced`) | Только `CFactory` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6599-L6632`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6599-L6632), [`LuaSyncedCtrl.cpp#L4335-L4375`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4335-L4375) |
| `Spring.SetUnitFactoryAddOnMenu(...)` | **Не существует** в `2026.11.11`; в `PushEntries` `LuaSyncedCtrl`/`LuaSyncedRead` такой функции нет | Для динамического добавления кнопки используйте `Spring.InsertUnitCmdDesc(unitID, {id=-unitDefID, ...})` (synced, FullCtrl) — см. ниже | `UNSUPPORTED` [`LuaSyncedCtrl.cpp#L128-L397`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L128-L397) |

### Динамические кнопки фабрики

Штатный путь для игр, которым нужны разблокируемые юниты, — `Spring.InsertUnitCmdDesc`/`EditUnitCmdDesc`/`RemoveUnitCmdDesc` (только синхронизированный FullCtrl-контекст, то есть `LuaRules`/`LuaGaia`) либо проверка в `AllowUnitCreation`/`AllowCommand` ([`LuaSyncedCtrl.cpp#L7984-L8128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7984-L8128), [`CommandAI.cpp#L487-L520`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L487-L520), `VERIFIED_SOURCE`). Вставка описания с отрицательным `id = -unitDefID` добавляет элемент в `buildOptions` (`HandleBuildOptionInsertion`), а удаление — убирает его и очищает очередь ([`CommandAI.cpp#L443-L461`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L443-L461), [`CommandAI.cpp#L495-L520`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L495-L520), `VERIFIED_SOURCE`). Полный пример — в [../game-mechanics/tech-tree-research-upgrades.md](../game-mechanics/tech-tree-research-upgrades.md).

### `SetUnitFactoryAddOnMenu` vs `InsertUnitCmdDesc`

| Подход | Доступность | Комментарий |
|---|---|---|
| `CFactoryCAI::buildOptions` из `UnitDef.buildOptions` | Нативно, при загрузке defs | Статический список для всех экземпляров данного `UnitDef` |
| `Spring.InsertUnitCmdDesc(unitID, {id = -unitDefID, type = CMDTYPE.ICON_BUILDING, ...})` | LuaRules/LuaGaia synced, `FullCtrl` | Меняет конкретный экземпляр; добавление отрицательного `id` регистрирует его в `buildOptions` и позволяет ставить заказ |
| `AllowUnitCreation`/`AllowCommand` | LuaRules/LuaGaia synced | Может запрещать/разрешать уже существующие заказы без изменения UI — удобно для скрытых ограничений |
| Изменение `UnitDefs[id].buildOptions` в runtime | Только при `Spring.IsEditDefsEnabled()` (чит `/editdefs`) | `UnitDefNewIndex` выбрасывает ошибку, если `editDefsEnabled == false` ([`LuaUnitDefs.cpp#L183-L205`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L183-L205)) |

## Stockpile (накопление боеприпасов)

`stockpile` — нативный механизм оружия (`WeaponDef.stockpile`), используемый для ракет/перехватчиков/ядерных боеприпасов. Юнит получает `stockpileWeapon` при загрузке оружия; для него в `CommandAI` добавляется команда `CMD_STOCKPILE` с иконкой `N/M` ([`Weapon.cpp#L1257-L1262`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1257-L1262), [`CommandAI.cpp#L1710-L1750`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1710-L1750), `VERIFIED_SOURCE`).

- **Пополнение склада** происходит в `CWeapon::UpdateStockpile()` каждый кадр, пока `numStockpileQued > 0` и `stockpileTime > 0`: `p = 1 / stockpileTime`; из команды списывается `weaponDef->cost * p` (если ресурсов хватает), `buildPercent += p`; при `buildPercent >= 1` — `numStockpileQued--`, `numStockpiled++`, вызывается `StockpileChanged` ([`Weapon.cpp#L522-L545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L522-L545), `VERIFIED_SOURCE`).
- **Выстрел** расходует `numStockpiled--` и уведомляет `StockpileChanged`; при нуле оружие не стреляет ([`Weapon.cpp#L450-L451`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L450-L451), [`Weapon.cpp#L503-L508`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L503-L508), `VERIFIED_SOURCE`).
- **Команда `CMD_STOCKPILE`**: `change = 1`; `RIGHT_MOUSE_KEY` → `-1`; `SHIFT_KEY` → `*5`; `CONTROL_KEY` → `*20`; `numStockpileQued` ограничивается снизу нулём ([`CommandAI.cpp#L927-L938`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L927-L938), `VERIFIED_SOURCE`).
- **Call-in** `StockpileChanged(unitID, unitDefID, unitTeam, weaponNum, oldCount, newCount)`; `weaponNum` — Lua-индекс оружия (`weapon->weaponNum + LUA_WEAPON_BASE_INDEX`) ([`LuaHandle.cpp#L2398-L2433`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2398-L2433), `VERIFIED_SOURCE`).

Lua API:

| API | Описание | Статус |
|---|---|---|
| `Spring.GetUnitStockpile(unitID)` | `numStockpiled, numStockpileQued, buildPercent`; `nil`, если у юнита нет stockpile-оружия | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L3909-L3933`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3909-L3933) |
| `Spring.SetUnitStockpile(unitID, stockpile?, buildPercent?)` | Меняет `numStockpiled` и `buildPercent` (clamp `[0,1]`); `numStockpileQued` не меняет | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L2429-L2462`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2429-L2462) |

```lua
-- Иллюстративно (не запускалось в движке): поставить 5 ракет в очередь накопления.
local unitID = ...               -- юнит с оружием, у которого WeaponDef.stockpile = true
local defID  = Spring.GetUnitDefID(unitID)
local stockpileWeaponDefID = ... -- выберите оружие с stockpile по WeaponDefs[defID].weapons
Spring.GiveOrderToUnit(unitID, CMD.STOCKPILE, {}, 0) -- +1
Spring.GiveOrderToUnit(unitID, CMD.STOCKPILE, {}, CMD.OPT_SHIFT) -- ещё +5
```

## Иллюстративный пример: очередь фабрики и чтение состояния

```lua
-- Не запускалось в движке; LuaRules (synced) или LuaUI-чтение.
local factoryID = ...                 -- ID фабрики
local unitDefID = ...                 -- UnitDefs[...].id
local ud        = UnitDefs[unitDefID]

-- Поставить 3 юнита в очередь (SHIFT умножает количество на 5; для 3 штук —
-- три отдельных вызова без SHIFT либо один вызов с CTRL/ALT по вкусу).
for i = 1, 3 do
    Spring.GiveOrderToUnit(factoryID, -unitDefID, {}, 0)
end

-- Задать rally-точку новым юнитам (Move с SHIFT, чтобы не сбросить другие приказы):
local x, y, z = Spring.GetUnitPosition(factoryID)
Spring.GiveOrderToUnit(factoryID, CMD.MOVE, {x + 300, y, z}, CMD.OPT_SHIFT)

-- Прочитать очередь производства:
local count = Spring.GetFactoryCommandCount(factoryID)
local counts = Spring.GetFactoryCounts(factoryID) -- { [1] = { [-unitDefID] = count }, ..., n = groups }
local buildQueue = Spring.GetRealBuildQueue(factoryID)
```

`Spring.GiveOrderToUnit` синхронизирован/доступен из LuaRules и UI-контроллеров; для фабрики build-команда не требует параметров позиции ([`LuaSyncedCtrl.cpp#L6034-L6069`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6034-L6069), `VERIFIED_SOURCE`; см. также [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md)).

## Связанные разделы

- [construction-costs.md](construction-costs.md) — `buildTime`/`workerTime` и формулы `AddBuildPower`.
- [../construction/factories-and-queues.md](../construction/factories-and-queues.md) — подробный разбор очередей, отмены и `CFactoryCAI`.
- [../construction/index.md](../construction/index.md) — `yardMap`, `AllowUnitCreation`, постановка зданий.
- [custom-resources.md](custom-resources.md) — производственные цепочки и топливо в Lua.
