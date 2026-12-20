# Фабрики, очереди и команды

Страница описывает, как в Recoil Engine работать с фабриками и их очередями из Lua: чем отличаются `commandQue` и `newUnitCommands`, как поставить build-заказ через `Spring.GiveOrderToUnit`, какие множители дают `SHIFT`/`CTRL`/`ALT`, как читать очередь (`GetFactoryCommands`/`GetFactoryCounts`), отменять производство с возвратом и добавлять кнопки через `InsertUnitCmdDesc`. Экономическая сторона (стоимость, доход, `stockpile`) вынесена в [../economy/production.md](../economy/production.md); C++-детали — в закрытый блок.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Разбор `CFactoryCAI`/`CFactory`, очередей `commandQue`/`newUnitCommands`, `Spring.GiveOrderToUnit`, отмены/возврата, `Spring.GetFactoryCommands` и `fullHealthFactory`. Экономическая сторона (доход/стоимость) — в [../economy/production.md](../economy/production.md).

## Две очереди фабрики

`CFactoryCAI` — наследник `CCommandAI`; в конструкторе он назначает типам очередей `BuildQueueType` и `NewUnitQueueType` ([`FactoryCAI.cpp#L57-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L57-L125), `VERIFIED_SOURCE`):

| Поле | Содержимое | Как читать в Lua |
|---|---|---|
| `commandQue` | Заказы на постройку (`cmdID = -unitDefID`) + служебные команды производства (`CMD_STOP`, `CMD_WAIT`, при необходимости `CMD_INSERT`/`CMD_REMOVE`) | `Spring.GetFactoryCommands(unitID, count)` / `Spring.GetFactoryCommandCount(unitID)` / `Spring.GetFactoryCounts(unitID)` |
| `newUnitCommands` | Rally-приказы для будущих юнитов (`CMD_MOVE`, `CMD_PATROL`, `CMD_FIGHT`, `CMD_GUARD`, `CMD_WAIT`, `CMD_SELFD` и др.) | `Spring.GetUnitCommands(unitID, count)`, `Spring.GetUnitCommandCount(unitID)`, `Spring.GetUnitCurrentCommand(unitID)` — для фабрики эти функции работают именно с `newUnitCommands` ([`LuaSyncedRead.cpp#L6550-L6585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6550-L6585), [`LuaSyncedRead.cpp#L6398-L6440`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6398-L6440), `VERIFIED_SOURCE`) |

Набор кнопок фабрики строится в конструкторе: build-опции из `UnitDef.buildOptions` (отрицательные `cmdID`, `CMDTYPE_ICON`), а также `CMD_MOVE`/`CMD_PATROL`/`CMD_FIGHT`/`CMD_GUARD` для управления новыми юнитами, если это разрешено их `UnitDef` ([`FactoryCAI.cpp#L61-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L61-L125), `VERIFIED_SOURCE`). `buildOptions` в `CFactoryCAI` — карта `cmdID -> счётчик заказов`; значение обновляется при добавлении/удалении и отражается в `params` описания команды (`UpdateIconName`) ([`FactoryCAI.cpp#L146-L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L146-L150), [`FactoryCAI.cpp#L457-L479`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L457-L479), `VERIFIED_SOURCE`).

## Постановка заказов и `Spring.GiveOrderToUnit`

`Spring.GiveOrderToUnit(unitID, cmdID, params, options [, timeout])` — синхронизированная функция; проверяет контроль над юнитом и глубину рекурсии, затем вызывает `commandAI->GiveCommand(cmd)` ([`LuaSyncedCtrl.cpp#L6034-L6069`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6034-L6069), `VERIFIED_SOURCE`). Варианты для групп: `GiveOrderToUnitMap`, `GiveOrderToUnitArray`, `GiveOrderArrayToUnit`, `GiveOrderArrayToUnitMap`, `GiveOrderArrayToUnitArray` (последняя имеет `pairwise` — при `true` команда i-му юниту, при `false` — все команды каждому) ([`LuaSyncedCtrl.cpp#L6071-L6300`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6071-L6300), `VERIFIED_SOURCE`).

**Build-заказ для фабрики:** `cmdID = -unitDefID`, параметры не нужны (можно передать `{}` или `nil`) — `CFactoryCAI::GiveCommandReal` ищет `cmdID` в `buildOptions` и кладёт команду в `commandQue` ([`FactoryCAI.cpp#L162-L294`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L162-L294), `VERIFIED_SOURCE`). Для строителя (`CBuilderCAI::GiveCommandReal`) build-команда обязана иметь минимум 3 параметра позиции, а четвёртый — `facing` ([`BuilderCAI.cpp#L466-L528`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L466-L528), [`BuildInfo.cpp#L38-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/BuildInfo.cpp#L38-L69), `VERIFIED_SOURCE`).

Опции (`CMD.OPT_*`, значения из [`LuaConstCMD.cpp#L28-L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp#L28-L41), `VERIFIED_SOURCE`):

| Комбинация | Эффект на фабрике |
|---|---|
| без `SHIFT` | не-build команда заменяет `newUnitCommands`; build-команда добавляет 1 в `commandQue` |
| `CMD.OPT_SHIFT` | добавить в очередь; для build-команд множитель `×5` ([`FactoryCAI.cpp#L146-L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L146-L150)) |
| `CMD.OPT_CTRL` | для build-команд множитель `×20`; для `CMD_REMOVE` переключает очередь на производственную (`commandQue`) |
| `CMD.OPT_ALT` | build-команда вставляется в начало очереди как внутренняя; для `CMD_REMOVE` — фильтр по `cmdID` вместо `tag` |
| `CMD.OPT_RIGHT` | для build-команды уменьшает счётчик и заменяет последние совпадения в `commandQue` на `CMD_STOP` (с `ALT` — с начала очереди) ([`FactoryCAI.cpp#L246-L267`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L246-L267), `VERIFIED_SOURCE`) |
| `CMD.OPT_INTERNAL` | помечает команду как внутреннюю (не показывать/не считать пользовательской); используется повторными/сгенерированными заказами |

**`CMD_INSERT`/`CMD_REMOVE`.** `CMD_INSERT` вставляет команду `{tag, cmdID, options, ...params}` в очередь (с учётом `OPT_RIGHT`); для фабричной очереди вызывается `CFactoryCAI::InsertBuildCommand`, обновляющий `buildOptions` ([`CommandAI.cpp#L1118-L1218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1118-L1218), [`FactoryCAI.cpp#L297-L312`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L297-L312), `VERIFIED_SOURCE`). `CMD_REMOVE` удаляет по `tag` (по умолчанию) или по `cmdID` (`OPT_ALT`); для очереди производства фабрики нужен `OPT_CTRL`: `Spring.GiveOrderToUnit(factoryID, CMD.REMOVE, { -unitDefID }, CMD.OPT_CTRL + CMD.OPT_ALT)` ([`CommandAI.cpp#L1220-L1295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1220-L1295), [`LuaConstCMD.cpp#L117-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp#L117-L145), `VERIFIED_SOURCE`).

## Обработка очереди

`CFactoryCAI::SlowUpdate` (вызывается из `CUnit::SlowUpdate` раз в 15 кадров) разбирает `commandQue` ([`FactoryCAI.cpp#L374-L437`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L374-L437), `VERIFIED_SOURCE`):

- если голова очереди — build-заказ, вызывается `CFactory::QueueBuild(unitDef, cmd)`:
  - `FACTORY_KEEP_BUILD_ORDER = 1` — оставить в очереди (занята текущая стройка, достигнут лимит юнита команды, либо `AllowUnitCreation` вернул `allow=false, dropOrder=false`);
  - `FACTORY_SKIP_BUILD_ORDER = 0` — удалить заказ (`DecreaseQueueCount`);
  - `FACTORY_NEXT_BUILD_ORDER = 2` — заказ принят, фабрика начнёт стройку (когда откроется двор/появится `inBuildStance`).
- `CMD_STOP` вызывает `CFactory::StopBuild()` и убирает команду; подряд идущие `STOP` оптимизированы.
- остальные команды (например, `CMD_WAIT`) обрабатываются базовым `CCommandAI::SlowUpdate`.

`QueueBuild` ([`Factory.cpp#L313-L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L313-L335), `VERIFIED_SOURCE`) проверяет `curBuild == nullptr`, `NumUnitsByTeamAndDef < maxThisUnit`, `!AtUnitLimit()`, вызывает `AllowUnitCreation(unitDef, this, nullptr)` (без координат) и сохраняет `curBuildDef`. Сама стройка идёт в `CFactory::Update` → `StartBuild`/`UpdateBuild`/`FinishBuild`; при `CMD_WAIT` в голове `commandQue` `UpdateBuild` вызывает `AddBuildPower(0)`, не убивая нанофрейм ([`Factory.cpp#L107-L284`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L107-L284), `VERIFIED_SOURCE`).

## Отмена, возврат и выпуск

| Событие | Что происходит | Источник | Статус |
|---|---|---|---|
| `CMD_STOP` / отмена текущей стройки | `CFactory::StopBuild`: `StopBuilding()`, возврат `cost.metal * buildProgress` **только металла** без income multiplier, `KillUnit` нанофрейма с причиной `DAMAGE_FACTORY_CANCEL` | [`Factory.cpp#L337-L353`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L337-L353) | `VERIFIED_SOURCE` |
| Удаление заказа из середины очереди | Заказ заменяется `CMD_STOP`; при дохождении до головы срабатывает отмена/сдвиг | [`FactoryCAI.cpp#L314-L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L314-L335) | `VERIFIED_SOURCE` |
| Смена головы очереди при активной стройке | `BuildeeChangeCheck` → `StopBuild` | [`FactoryCAI.cpp#L152-L160`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L152-L160) | `VERIFIED_SOURCE` |
| Уничтожение фабрики | Текущий буилди убивается с `DAMAGE_FACTORY_KILLED` | [`Factory.cpp#L71-L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L71-L79) | `VERIFIED_SOURCE` |
| Смена команды фабрики | `CFactory::ChangeTeam` переносит и `curBuild` | [`Factory.cpp#L545-L556`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L545-L556) | `VERIFIED_SOURCE` |
| Завершение постройки | `FinishedBuilding` → `UnitFinished`; затем `Factory::FinishBuild` → `AssignBuildeeOrders` (rally `newUnitCommands`) → `UnitFromFactory(unit, factory, userOrders)` | [`Factory.cpp#L286-L311`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L286-L311), [`Factory.cpp#L470-L546`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L470-L546), [`LuaHandle.cpp#L1171-L1200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1171-L1200) | `VERIFIED_SOURCE` |

`fullHealthFactory = true` (`UnitDef.cpp#L417`) заставляет `FinishBuild` ждать `buildee->health >= buildee->maxHealth`: фабрика не выпускает юнит и продолжает добавлять build power (ветка ремонта `AddBuildPower`), пока здоровье не восстановится ([`UnitDef.cpp#L417`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L417), [`Factory.cpp#L286-L295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L286-L295), `VERIFIED_SOURCE`).

После выпуска `AssignBuildeeOrders`:

- если у юнита уже есть пользовательские приказы и он не мобильный — приказы фабрики не добавляются; если мобильный — добавляется `CMD_MOVE` с небольшим джиттером и копируется `newUnitCommands` с `SHIFT_KEY` ([`Factory.cpp#L470-L545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L470-L545), `VERIFIED_SOURCE`);
- если приказов нет — `SendToEmptySpot` ищет свободную точку перед фабрикой и выдаёт `CMD_MOVE` (с промежуточной точкой, если включён `system.insertBuiltUnitMoveCommand`, по умолчанию `true`) ([`Factory.cpp#L376-L469`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L376-L469), [`ModInfo.cpp#L62-L72`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L62-L72), `VERIFIED_SOURCE`).

## `Spring.GetFactoryCommands` и родственные функции

| API | Фактическое поведение | Статус |
|---|---|---|
| `Spring.GetFactoryCommands(unitID, count)` | Возвращает команды `CFactoryCAI::commandQue` (очередь производства и служебных команд). `count = -1` — все, `count > 0` — первые N; для `count = 0` — устаревшее число команд (используйте `GetFactoryCommandCount`). Для не-фабрики возвращает `nil` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6494-L6542`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6494-L6542) |
| `Spring.GetFactoryCommandCount(unitID)` | Размер `commandQue` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6567-L6596`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6567-L6596) |
| `Spring.GetFactoryCounts(unitID [, count, addCmds])` | Возвращает таблицу-массив подряд идущих групп команд: `{ [1] = { [-cmdID] = count }, ..., n = число_групп }` (поле `n` — число групп; `count` ограничивает число групп; по умолчанию только build-команды, `addCmds=true` включает остальные). Это **не** плоский словарь `{ [-cmdID] = count }` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6629-L6716`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6629-L6716) |
| `Spring.GetFullBuildQueue(unitID)` | Возвращает 2 значения: массив таблиц `{ [unitDefID] = count }` по `cmdID < 0` без фильтрации и число групп | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6752-L6834`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6752-L6834) |
| `Spring.GetRealBuildQueue(unitID)` | То же, но только то, что юнит реально может строить (`buildOptions`) | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6836-L6849`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6836-L6849) |
| `Spring.GetFactoryBuggerOff` / `SetFactoryBuggerOff` | Чтение/запись параметров разгона зоны выхода фабрики | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6599-L6632`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6599-L6632), [`LuaSyncedCtrl.cpp#L4335-L4375`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4335-L4375) |
| `Spring.GetUnitCommands` / `GetUnitCurrentCommand` / `GetUnitCommandCount` | Для фабрики читают `newUnitCommands` (rally-очередь), а не `commandQue` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L6444-L6500`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6444-L6500), [`LuaSyncedRead.cpp#L6398-L6440`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6398-L6440) |
| `Spring.FactoryCmd` | **Не найдено** в исходниках и зарегистрированных Lua-функциях этой версии; для приказов используйте `Spring.GiveOrderToUnit` | `UNSUPPORTED` (проверено по `rts/Lua/LuaSyncedCtrl.cpp#L128-L397`, `rts/Lua/LuaSyncedRead.cpp#L118-L423`) |
| `Spring.SetUnitFactoryAddOnMenu` | **Не существует** в `2026.11.11` | `UNSUPPORTED` [`LuaSyncedCtrl.cpp#L128-L397`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L128-L397) |

### Динамическое добавление/удаление кнопок фабрики

Штатная альтернатива несуществующему `SetUnitFactoryAddOnMenu` — `Spring.InsertUnitCmdDesc` / `RemoveUnitCmdDesc` / `EditUnitCmdDesc` (synced, `FullCtrl`): вставка описания с `id = -unitDefID` вызывает `HandleBuildOptionInsertion`, который добавляет `cmdID` в `CFactoryCAI::buildOptions` с нулевым счётчиком; удаление делает `HandleBuildOptionRemoval`, очищая очередь от этого заказа ([`LuaSyncedCtrl.cpp#L7984-L8128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7984-L8128), [`CommandAI.cpp#L495-L560`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L495-L560), `VERIFIED_SOURCE`). Для скрытого запрета без изменения UI используйте `AllowUnitCreation` (фабрика получит 3 аргумента: `unitDefID, builderID, builderTeam`) или `AllowCommand`. Полный пример — [../game-mechanics/tech-tree-research-upgrades.md](../game-mechanics/tech-tree-research-upgrades.md).

```lua
-- Иллюстративно (не запускалось; LuaRules, synced):
-- Добавить фабрике кнопку постройки юнита, которого нет в её UnitDef.buildOptions.
local function addFactoryBuildButton(factoryID, targetDefID)
    local ud = UnitDefs[targetDefID]
    if not ud then return false end
    local idx = Spring.FindUnitCmdDesc(factoryID, -targetDefID)
    if idx then return true end -- уже есть
    Spring.InsertUnitCmdDesc(factoryID, {
        id      = -targetDefID,
        type    = CMDTYPE.ICON,
        name    = ud.name,
        action  = "buildunit_" .. string.lower(ud.name),
        tooltip = "Build " .. ud.humanName,
        cursor  = ud.name,
        queueing = true,
    })
    return true
end
```

## Пример кода: очередь, rally и отмена

```lua
-- Не запускалось в движке.
local factoryID = ...                 -- ID фабрики
local tankDefID = ...                 -- UnitDefs[...].id
local x, y, z   = Spring.GetUnitPosition(factoryID)

-- 1) Поставить один заказ; CTRL/Shift-множители — на усмотрение интерфейса.
Spring.GiveOrderToUnit(factoryID, -tankDefID, {}, 0)

-- 2) Rally для новых юнитов (SHIFT, чтобы не сбрасывать прочие приказы).
Spring.GiveOrderToUnit(factoryID, CMD.MOVE, { x + 250, y, z }, CMD.OPT_SHIFT)

-- 3) Узнать очередь производства.
local q = Spring.GetFactoryCommands(factoryID, -1)        -- Command[]
local n = Spring.GetFactoryCommandCount(factoryID)
local counts = Spring.GetFactoryCounts(factoryID)          -- { [1] = { [-tankDefID] = n }, ..., n = groups }
local tankQueued = 0
for i = 1, counts.n or 0 do
    tankQueued = tankQueued + (counts[i][-tankDefID] or 0)
end

-- 4) Отменить всё производство (аналог CMD.STOP).
Spring.GiveOrderToUnit(factoryID, CMD.STOP, {}, 0)

-- 5) Удалить конкретный build-заказ из очереди производства (ALT+CTRL).
Spring.GiveOrderToUnit(factoryID, CMD.REMOVE, { -tankDefID }, CMD.OPT_ALT + CMD.OPT_CTRL)
```

Проверьте семантику `CMD_REMOVE` на своей версии игры: без `OPT_CTRL` он удаляет из `newUnitCommands`, а не из очереди производства ([`CommandAI.cpp#L1220-L1245`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1220-L1245), `VERIFIED_SOURCE`). В `LuaUI` зарегистрирована несинхронизированная версия `Spring.GiveOrderToUnit` (`LuaUnsyncedCtrl`), которая отправляет приказ через сеть; в `LuaRules`/`LuaGaia` используется синхронизированная версия из `LuaSyncedCtrl` ([`LuaUnsyncedCtrl.cpp#L3596-L3628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3596-L3628), [`LuaSyncedCtrl.cpp#L6034-L6069`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6034-L6069), `VERIFIED_SOURCE`). Если нужна серверная валидация приказа, отдавайте его из `LuaRules` (например, по сообщению `RecvLuaMsg` от UI), а не напрямую из виджета.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `buildOptions` (UnitDef) | table | `{}` | Имена юнитов, доступных фабрике/строителю | `buildOptions = { "factory_tank" }` |
| `buildQueue` cmdID | int | `-unitDefID` | Отрицательный ID build-заказа | `Spring.GiveOrderToUnit(factoryID, -tankDefID, {}, 0)` |
| `fullHealthFactory` | bool | `false` | Не выпускать юнит до полного здоровья | `fullHealthFactory = true` |
| `insertBuiltUnitMoveCommand` (modrule) | bool | `true` | Добавлять промежуточный `CMD_MOVE` при выпуске | `construction.insertBuiltUnitMoveCommand = false` |
| `CMD.OPT_SHIFT` | int | `32` | Очередь; для build ×5 | `CMD.OPT_SHIFT` |
| `CMD.OPT_CTRL` | int | `64` | ×20 для build; выбор `commandQue` в `REMOVE` | `CMD.OPT_CTRL` |
| `CMD.OPT_ALT` | int | `128` | Вставка в начало; фильтр по `cmdID` в `REMOVE` | `CMD.OPT_ALT + CMD.OPT_CTRL` |
| `CMD.OPT_RIGHT` | int | `16` | Уменьшить количество/заменить заказ на `CMD_STOP` | `CMD.OPT_RIGHT` |
| `CMD.OPT_INTERNAL` | int | `8` | Пометить команду внутренней | используется движком |
| `GetFactoryCommands(unitID, count)` | int | `-1` — все | Число команд для чтения (`count=0` устарелое) | `Spring.GetFactoryCommands(id, -1)` |

## Проверка в игре

1. Создайте фабрику из [index.md](index.md) или запустите проект [11-factory](../projects/11-factory.md).
2. В локальном матче с читами выполните `/give factory` (или постройте фабрику строителем).
3. Из synced-гаджета или по команде UI поставьте заказ `Spring.GiveOrderToUnit(factoryID, -UnitDefNames["factory_tank"].id, {}, 0)`.
4. Проверьте `Spring.GetFactoryCommandCount(factoryID)` (должен быть > 0), `Spring.GetFactoryCommands(factoryID, -1)` и `Spring.GetFactoryCounts(factoryID)`; убедитесь, что `counts` — массив групп с полем `n`.
5. Попробуйте `CMD.OPT_SHIFT` (ожидается +5 заказов) и `CMD.OPT_CTRL` (+20); затем `CMD.REMOVE` с `CMD.OPT_ALT + CMD.OPT_CTRL` — очередь производства должна уменьшиться, а rally-приказы `newUnitCommands` не пострадают.
6. Выполните `CMD.STOP` во время стройки: нанофрейм исчезнет, а металл `cost.metal * buildProgress` вернётся команде (энергия не возвращается).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `GetUnitCommands(factoryID, -1)` показывает не очередь производства | Для фабрики это `newUnitCommands` (rally) | Используйте `GetFactoryCommands`/`GetFactoryCommandCount`/`GetFactoryCounts` |
| Заказ не ставится или исчезает | `AllowUnitCreation` вернул `false` с `dropOrder=true`, достигнут `maxThisUnit`/лимит команды | Проверьте лог `AllowUnitCreation`, `GetFactoryCommandCount` и лимиты |
| Один вызов `SHIFT` создаёт 5 заказов, а нужен 1 | `OPT_SHIFT` умножает на 5, `OPT_CTRL` — на 20 | Передавайте `options = 0` для одного заказа |
| `CMD.REMOVE` удаляет не то | По умолчанию удаляет из `newUnitCommands` по `tag`; нужен `OPT_CTRL` (+ `OPT_ALT` для фильтра по `cmdID`) | Используйте `CMD.OPT_ALT + CMD.OPT_CTRL` и отрицательный `-unitDefID` |
| `GetFactoryCounts` путают с плоским словарём | Возвращает массив групп + поле `n` | Перебирайте `for i = 1, counts.n or 0 do ... end` |
| Отмена вернула меньше энергии/металла | Возвращается только металл `cost.metal * buildProgress`, энергия не возвращается | Учитывайте в балансе и UI |
| `SetUnitFactoryAddOnMenu` не найден | Функции нет в `2026.11.11` | Используйте `InsertUnitCmdDesc` с `id = -unitDefID` + `AllowUnitCreation`/`AllowCommand` |
| `fullHealthFactory` «зависает» | Юнит не может восстановить здоровье (например, повреждён или повреждена фабрика) | Проверьте `buildee->health`/`maxHealth` и условия ремонта |
| Заказы из LuaUI обходят серверную валидацию | Unsynced `GiveOrderToUnit` отправляет команду по сети, но `LuaRules` может отклонить её через `Allow*` | Для критичных заказов выдавайте их из synced-кода по сообщению UI |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Конструктор `CFactoryCAI`.** Назначает `commandQue.SetQueueType(BuildQueueType)` и `newUnitCommands.SetQueueType(NewUnitQueueType)`; добавляет `CMD_MOVE`/`CMD_PATROL`/`CMD_FIGHT`/`CMD_GUARD` по флагам `unitDef->canmove`/`canPatrol`/`canFight`/`canGuard`; для каждого элемента `fac->unitDef->buildOptions` ищет `UnitDef` по имени, при отсутствии бросает `content_error`, и создаёт `SCommandDescription` с `id = -ud->id`, `type = CMDTYPE_ICON`, `action = "buildunit_" + lower(name)`; заполняет `buildOptions[c.id] = 0` ([`FactoryCAI.cpp#L57-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L57-L125), `VERIFIED_SOURCE`). Поле `spring::unordered_map<int, int> buildOptions` объявлено в `FactoryCAI.h#L38` ([`FactoryCAI.h#L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.h#L38), `VERIFIED_SOURCE`).

    **Множители и правый клик.** `GetCountMultiplierFromOptions`: `SHIFT_KEY` → `*5`, `CONTROL_KEY` → `*20`, оба перемножаются. При `RIGHT_MOUSE_KEY` счётчик `numQueued` уменьшается на `numItems` (не ниже 0), а подходящие заказы в `commandQue` заменяются на `CMD_STOP`: с `ALT_KEY` — с начала очереди, иначе с конца. Без правого клика при `ALT_KEY` команда вставляется в начало (или после текущей при `repeatOrders`) с `INTERNAL_ORDER` ([`FactoryCAI.cpp#L146-L294`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L146-L294), `VERIFIED_SOURCE`).

    **`SlowUpdate` и `ExecuteStop`.** `CFactoryCAI::SlowUpdate` выполняется раз в 15 кадров: при непустой очереди и отсутствии `curBuild` обрабатывает голову — build-заказ вызывает `CFactory::QueueBuild`; при `FACTORY_SKIP_BUILD_ORDER` уменьшает счётчик; `CMD_STOP` вызывает `ExecuteStop` (оптимизация подряд идущих `STOP`); прочие команды уходят в `CCommandAI::SlowUpdate`. `ExecuteStop` вызывает `CFactory::StopBuild()` и `pop_front` ([`FactoryCAI.cpp#L374-L438`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L374-L438), `VERIFIED_SOURCE`).

    **Завершение и выпуск.** `FinishedBuilding` вызывает `UnitFinished`; затем `Factory::FinishBuild` вызывает `AssignBuildeeOrders` (копирует `newUnitCommands` с `SHIFT_KEY` мобильному юниту и/или `SendToEmptySpot`) и `UnitFromFactory(unit, factory, userOrders)` ([`Factory.cpp#L286-L311`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L286-L311), [`Factory.cpp#L470-L546`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L470-L546), [`LuaHandle.cpp#L1171-L1200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1171-L1200), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - Очереди и `CFactoryCAI`: [`FactoryCAI.cpp#L57-L438`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L57-L438), [`FactoryCAI.h#L13-L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.h#L13-L45), [`Factory.cpp#L71-L360`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L71-L360), [`Factory.cpp#L470-L556`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L470-L556).
    - Команды и Lua API: [`CommandAI.cpp#L1118-L1295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1118-L1295), [`LuaSyncedCtrl.cpp#L6034-L6300`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6034-L6300), [`LuaSyncedRead.cpp#L6390-L6849`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6390-L6849).
    - Динамические кнопки: [`LuaSyncedCtrl.cpp#L7984-L8128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7984-L8128), [`CommandAI.cpp#L443-L560`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L443-L560).
    - `VERIFIED_SOURCE`: поведение очередей, API и колбэков подтверждено по pinned-исходникам; `PARTIAL`: примеры Lua (`addFactoryBuildButton`, очередь/rally/отмена) иллюстративные и в движке отдельно не запускались.

## Связанные материалы

- [../economy/production.md](../economy/production.md) — экономическая сторона производства, `stockpile`.
- [index.md](index.md) — `yardMap`, `buildOptions`, `AllowUnitCreation`, общий пайплайн.
- [buildpower-assist.md](buildpower-assist.md) — build power, assist и несколько строителей.
- [construction-decay.md](construction-decay.md) — распад нанофреймов.
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md) — `GiveOrderToUnit`, `CMD.*`, `AllowCommand`, `CommandFallback`.
- [../game-mechanics/tech-tree-research-upgrades.md](../game-mechanics/tech-tree-research-upgrades.md) — динамические кнопки через `InsertUnitCmdDesc`.
- [../projects/11-factory.md](../projects/11-factory.md) — учебный проект с фабрикой и очередью.

## Следующий шаг

[Build power, assist и несколько строителей →](buildpower-assist.md)
