# Команды и `CommandAI`

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`Command.h`, `CommandAI.h/.cpp`, `MobileCAI.cpp`, `BuilderCAI.cpp`, `FactoryCAI.cpp`, `LuaConstCMD.cpp`). Полный список CMD-констант с описаниями — в [Lua API](../lua-api/index.md) (`inventory/lua-api.json`, enum `CMD`) и [`LuaConstCMD.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp#L12).

Команда — это приказ юниту: двигаться в точку, атаковать цель, строиться, включить маскировку или самоуничтожиться. Страница описывает структуру команды, очереди `CommandAI`, константы `CMD`, события и функции для выдачи приказов из Lua.

## Практическое использование из Lua

```lua
-- Synced-гаджет: приказ идти, атаковать и сменить режим огня.
local function OrderExample(unitID, targetID, x, y, z)
    -- Движение в точку: параметры {x, y, z}
    Spring.GiveOrderToUnit(unitID, CMD.MOVE, { x, y, z }, 0)

    -- Атака цели: параметр — UnitID
    Spring.GiveOrderToUnit(unitID, CMD.ATTACK, { targetID }, 0)

    -- Очистить очередь и добавить приказ с опцией SHIFT (в конец очереди)
    Spring.GiveOrderToUnit(unitID, CMD.STOP, {}, 0)
    Spring.GiveOrderToUnit(unitID, CMD.MOVE, { x, y, z }, CMD.OPT_SHIFT)

    -- Режим огня: 0 hold fire, 1 return fire, 2 fire at will
    Spring.GiveOrderToUnit(unitID, CMD.FIRE_STATE, { 2 }, 0)

    -- Режим движения: 0 hold position, 1 maneuver, 2 roam
    Spring.GiveOrderToUnit(unitID, CMD.MOVE_STATE, { 2 }, 0)
end
```

Чтение очереди и текущей команды:

```lua
local count = Spring.GetUnitCommandCount(unitID)
local cmds = Spring.GetUnitCommands(unitID, -1) -- -1 = все команды
for i, cmd in ipairs(cmds or {}) do
    Spring.Echo(i, "id:", cmd.id, "tag:", cmd.tag, "options:", cmd.options)
end

local cmdID, opts, tag, p1, p2, p3 = Spring.GetUnitCurrentCommand(unitID)
```

`Spring.GiveOrderToUnit(unitID, cmdID, params?, options?, timeout?)` существует в двух вариантах: synced-версия в `LuaSyncedCtrl` (для `LuaRules`/`LuaGaia` synced) и unsynced-версия в `LuaUnsyncedCtrl` (для `LuaUI` и unsynced-контекстов), которая отправляет команду через сетевой клиент. Для фабрики очередь новых юнитов (`newUnitCommands`) читается через `GetUnitCommands`/`GetUnitCurrentCommand`/`GetUnitCommandCount`, а команды самой фабрики — через `GetFactoryCommands`/`GetFactoryCommandCount`.

Чтобы запретить или переписать команду на лету, используйте `AllowCommand`:

```lua
-- Synced-гаджет: запрещает гражданским юнитам атаковать вручную.
function gadget:AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams,
                             cmdOptions, cmdTag, playerID, fromSynced, fromLua)
    if cmdID == CMD.ATTACK and UnitDefs[unitDefID].customParams.civilian == "1" then
        return false
    end
    return true
end
```

## Структура `Command`

`Command` (`rts/Sim/Units/CommandAI/Command.h#L127`) содержит:

| Поле | Смысл |
|---|---|
| `id[0]` | ID команды (`CMD_*`; отрицательные значения `-unitDefID` — команды постройки здания/юнита) |
| `id[1]` | Внутренний ID AI-колбэка |
| `timeOut` | Абсолютный кадр, после которого команда удаляется (по умолчанию `INT_MAX`) |
| `numParams` | Число параметров; до `MAX_COMMAND_PARAMS = 8` хранятся inline в `params[]`, больше — в пуле по `pageIndex` |
| `tag` | Уникальный тег команды в очереди (используется `CMD.REMOVE`, callin'ами) |
| `options` | Битовая маска: `META_KEY=4`, `INTERNAL_ORDER=8`, `RIGHT_MOUSE_KEY=16`, `SHIFT_KEY=32`, `CONTROL_KEY=64`, `ALT_KEY=128` |
| `pageIndex` | Индекс страницы параметров в пуле (для `numParams > 8`) |

В Lua команда представлена таблицей с полями `id`, `params` (массив), `options` (таблица булевых ключей `alt/ctrl/shift/right/meta/internal` или число). `CommandOptions` описан в `LuaSyncedCtrl`/`LuaSyncedRead` (`inventory/lua-api.json`).

Соглашение о параметрах: позиция — три числа `x,y,z`, объект — ID юнита (или `featureID + unitHandler.MaxUnits()` для фич), радиус — дополнительное число. `Command::IsObjectCommand`, `IsMoveCommand`, `IsAttackCommand`, `IsAreaCommand`, `IsBuildCommand` (`Command.h#L280-L360`) определяют обработку зависимостей и очереди.

## Константы `CMD`

Основные константы (`Command.h#L12-L61`):

| ID | Имя | Назначение (кратко) |
|---:|---|---|
| 0 | `CMD_STOP` | Остановить текущее действие и очистить очередь (у фабрики — очередь производства) |
| 1 | `CMD_INSERT` | Вставить команду в очередь (параметры: позиция вставки, id, opts и параметры команды) |
| 2 | `CMD_REMOVE` | Удалить команды из очереди по тегам/ID (см. описание в `LuaConstCMD.cpp`) |
| 5 | `CMD_WAIT` | Приостановить очередь (снимается `CMD_WAIT`/`STOP` или вручную) |
| 6 | `CMD_TIMEWAIT` | Ждать `seconds` |
| 7 | `CMD_DEATHWAIT` | Ждать смерти юнита или всех юнитов в прямоугольнике |
| 8 | `CMD_SQUADWAIT` | Ждать накопления группы `squadSize` |
| 9 | `CMD_GATHERWAIT` | Ждать, пока все выделенные юниты достигнут точки |
| 10 | `CMD_MOVE` | Движение в точку (`x,y,z[,radius]`) |
| 15 | `CMD_PATROL` | Патруль между точками; при достижении конца очередь разворачивается |
| 16 | `CMD_FIGHT` | Движение к точке с автоматическим боем |
| 20 | `CMD_ATTACK` | Атака цели/области/земли (`unitID` или `x,y,z[,radius]`) |
| 21 | `CMD_AREA_ATTACK` | Атака области (с автоматическим поиском целей) |
| 25 | `CMD_GUARD` | Следовать/охранять юнита |
| 35–37 | `CMD_GROUPSELECT/ADD/CLEAR` | Управление группами |
| 40 | `CMD_REPAIR` | Ремонт/ассист (юнит или область) |
| 45 | `CMD_FIRE_STATE` | `FIRESTATE_HOLDFIRE=0`, `RETURNFIRE=1`, `FIREATWILL=2`, `FIREATNEUTRAL=3` |
| 50 | `CMD_MOVE_STATE` | `MOVESTATE_HOLDPOS=0`, `MANEUVER=1`, `ROAM=2` |
| 55 | `CMD_SETBASE` | Установить базу/точку сбора (внутреннее) |
| 60 | `CMD_INTERNAL` | Внутренняя команда UI (страницы, `CMDTYPE_NEXT/PREV/CUSTOM`) |
| 65 | `CMD_SELFD` | Самоуничтожение (обрабатывается в `CUnit::Update`/`UpdateState` по таймеру) |
| 75/76 | `CMD_LOAD_UNITS` / `CMD_LOAD_ONTO` | Погрузка юнитов / погрузка на транспорт |
| 80/81 | `CMD_UNLOAD_UNITS` / `CMD_UNLOAD_UNIT` | Выгрузка группы / одного юнита |
| 85 | `CMD_ONOFF` | Вкл/выкл (`onoffable`) |
| 90 | `CMD_RECLAIM` | Реклейм юнита/фичи или области |
| 95 | `CMD_CLOAK` | Вкл/выкл маскировку |
| 100 | `CMD_STOCKPILE` | Пополнить/убавить stockpile (только при наличии stockpile-оружия) |
| 105 | `CMD_MANUALFIRE` | Ручной выстрел по точке/юниту |
| 110 | `CMD_RESTORE` | Восстановление рельефа |
| 115 | `CMD_REPEAT` | Повтор очереди |
| 120 | `CMD_TRAJECTORY` | Переключение низкой/высокой траектории (`highTrajectoryType == 2`) |
| 125 | `CMD_RESURRECT` | Ресёррект фичи-трупа |
| 130 | `CMD_CAPTURE` | Захват юнита/области |
| 135 | `CMD_AUTOREPAIRLEVEL` | Уровень авторемонта |
| 145 | `CMD_IDLEMODE` | Режим простоя |
| 150 | `CMD_FAILED` | Служебная команда неудачи |

`CMDTYPE_*` (`Command.h#L63-L83`) определяют, какие параметры должно вернуть меню/UI при выборе команды: `ICON=0`, `ICON_MODE=5`, `ICON_MAP=10`, `ICON_AREA=11`, `ICON_UNIT=12`, `ICON_UNIT_OR_MAP=13`, `ICON_FRONT=14`, `ICON_UNIT_OR_AREA=16`, `NEXT=17`, `PREV=18`, `ICON_UNIT_FEATURE_OR_AREA=19`, `ICON_BUILDING=20`, `CUSTOM=21`, `ICON_UNIT_OR_RECTANGLE=22`, `NUMBER=23`.

## Как устроен `CCommandAI`

- `CCommandAI` хранит `possibleCommands` (указатели на `SCommandDescription` из кэша `CCommandDescriptionCache`), `commandQue`, `nonQueingCommands`, `repeatOrders`, `lastUserCommand`, `lastFinishCommand`. Очередь — `std::deque<Command>` (`CommandQueue.h`): исполняется `front()`, остальные ждут.
- Выбор реализации в `CUnitLoader::NewCommandAI` ([`UnitLoader.cpp#L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44)):
  - `CFactoryCAI` — `IsFactoryUnit()`;
  - `CBuilderCAI` (наследник `CMobileCAI`) — мобильный/статический строитель;
  - `CAirCAI` (наследник `CMobileCAI`) — `IsStrafingAirUnit()` (самолёты);
  - `CMobileCAI` — остальные летающие (`CHoverAirMoveType`), наземные и транспортные юниты;
  - `CCommandAI` — прочие (в основном статические здания).
- `GiveCommand(const Command&, ...)` → `GiveCommandReal` → `AllowedCommand(c, fromSynced)` (проверяет флаги `UnitDef` и параметры) → `GiveAllowedCommand` → `ExecuteStateCommand` (мгновенные команды состояния: `FIRE_STATE`, `MOVE_STATE`, `REPEAT`, `TRAJECTORY`, `ONOFF`, `CLOAK`, `STOCKPILE`) либо добавление в очередь с учётом `SHIFT`/очереди и вызовом `FinishCommand` для текущей.
- Состояния (`CommandAI.h#L44-L56`): `CMD_STOP` — простой; текущая команда хранится в `inCommand`/`front()`. `SlowUpdate` (каждые `UNIT_SLOWUPDATE_RATE = 15` кадров) разбирает `front()` и вызывает `Execute*`; `FinishCommand` сдвигает очередь, уведомляет `UnitCmdDone`, при `repeatOrders` возвращает выполненную команду в конец (кроме `STOP`/`PATROL`), иначе очередь может опустеть → `UnitIdle`.
- Ожидания (`CMD_WAIT`, `CMD_TIMEWAIT` и др.) обрабатываются `WaitCommandsAI` (`rts/Game/WaitCommandsAI.cpp`); `CMD_INSERT`/`CMD_REMOVE` реализованы в `CommandAI.cpp#L1118-L1320`.
- `SCommandDescription` (`rts/Sim/Units/CommandAI/CommandDescription.h#L18`): `id`, `type`, `queueing`, `hidden`, `disabled`, `showUnique`, `onlyTexture`, `name`, `action`, `iconname`, `mouseicon`, `tooltip`, `params` (подписи параметров). Интернируются в `CCommandDescriptionCache` (2048 слотов). Команды с `type=CMDTYPE_CUSTOM` рисуются по данным, заданным `Spring.SetCustomCommandDrawData`.

## События Lua

- `AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua)` — вызывается до принятия команды; может отклонить или изменить команду.
- `UnitCommand(...)` — после того, как команда принята.
- `UnitCmdDone(...)` — при завершении команды (`FinishCommand`).
- `UnitIdle(unitID, unitDefID, team)` — очередь пуста.
- `CommandFallback(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)` — для неизвестных/неочередных команд (возврат `true` означает, что команда обработана, иначе очередь может быть снята).
- `ActiveCommandChanged`, `CommandNotify` — UI-события.

## Полезные Lua API

- `Spring.GiveOrderToUnit(unitID, cmdID, params?, options?, timeout?)` — synced-версия в `LuaRules`/`LuaGaia` и unsynced-версия в `LuaUI`/unsynced-контекстах (отправляет команду по сети); в LuaUI также доступна `Spring.GiveOrder` для выделенных юнитов.
- `Spring.GetUnitCommands(unitID, count)` / `Spring.GetUnitCommandCount(unitID)`, `Spring.GetUnitCurrentCommand(unitID[, idx])`, `Spring.GetFactoryCommands(factoryID, count)` / `Spring.GetFactoryCommandCount(factoryID)` (`LuaSyncedRead.cpp#L6406-L6565`): для `CFactoryCAI` `GetUnitCommands`/`GetUnitCurrentCommand`/`GetUnitCommandCount` работают с очередью `newUnitCommands` (команды, назначенные новым юнитам), для остальных — с `commandAI->commandQue`; `GetFactoryCommands`/`GetFactoryCommandCount` работают с `CFactoryCAI::commandQue` (и возвращают пустой результат для не-фабрики). В `GetUnitCommands`/`GetFactoryCommands` второй аргумент — `count` (`-1` — все команды), третий boolean-аргумент устарел; `count=0` в старом API возвращал число команд (с предупреждением `LOG_DEPRECATED`) — используйте `GetUnitCommandCount`/`GetFactoryCommandCount`. Также доступны `Spring.GetCommandQueue(unitID, count)`, `Spring.GetUnitCmdDescs(unitID)`, `Spring.FindUnitCmdDesc(unitID, cmdID)`.
- Переключение состояний: прямых функций установки состояния (`SetUnitFireState`/`SetUnitMoveState`/`SetUnitTrajectory`) в `2026.11.11` нет — отправляйте state-команды через `Spring.GiveOrderToUnit(unitID, CMD.FIRE_STATE, {value}, 0)` (`CMD.FIRE_STATE=45`), `CMD.MOVE_STATE=50`, `CMD.TRAJECTORY=120`; обработка — `CCommandAI::ExecuteStateCommand`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Команда игнорируется | `AllowCommand` вернул `false`, команда не разрешена флагами `UnitDef` или юнит мёртв | Подпишитесь на `AllowCommand`/`UnitCommand`, проверьте `UnitDefs[id]` и `Spring.ValidUnitID(unitID)` |
| Команда не выполняется | Нет прав/контроля над юнитом, `AllowCommand` вернул `false` или неверен `cmdID`/параметры | Проверьте `Spring.ValidUnitID`, права и `AllowCommand`; `Spring.GiveOrderToUnit` доступна и в `LuaUI` (unsynced-версия отправляет команду по сети), и в synced-гаджетах |
| `GetUnitCommands` возвращает команды не того типа | Для фабрики это очередь `newUnitCommands`, а не очередь самой фабрики | Используйте `GetFactoryCommands` для команд фабрики |
| `CMD.FIRE_STATE` не меняет поведение | Оружие/юнит не поддерживает режимы или передан неверный параметр | Проверьте `canFireControl`, значения `0..3`; отправляйте через `GiveOrderToUnit` |
| Порядок команд сбивается | Используются разные опции (`SHIFT`, `RIGHT_MOUSE`, `META`) или неправильные параметры | Сверьте `Command::IsObjectCommand`/`IsMoveCommand` и формат параметров |
| Очередь не очищается | `CMD_STOP` у фабрики очищает очередь производства, но не текущую стройку | Для отмены используйте соответствующую команду/логику фабрики |

## Технические подробности

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/CommandAI/Command.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L127)
    - [`rts/Sim/Units/CommandAI/CommandAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L637)
    - [`rts/Sim/Units/CommandAI/MobileCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L1463)
    - [`rts/Sim/Units/CommandAI/FactoryCAI.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.h#L12)
    - [`rts/Lua/LuaConstCMD.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp#L12)
    - [`rts/Sim/Units/UnitLoader.cpp#L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44) — выбор `CommandAI`.
    - Примеры Lua-гаджетов иллюстративные; имена констант и функций сверены с `LuaConstCMD.cpp`/`LuaSyncedRead.cpp`/`LuaSyncedCtrl.cpp`.

## Связанные материалы

- [Строители и фабрики](builders-and-factories.md) · [Транспорт](transports.md) · [Ремонт, реклейм, захват](repair-reclaim-capture.md)
- [Жизненный цикл](lifecycle.md) · [Что такое юнит](what-is-unit.md) · [Lua API](../lua-api/index.md)
- [Примеры для юнитов](examples.md) · [Создать юнит (cookbook)](../cookbook/create-unit.md)

## Следующий шаг

Изучите [строителей и фабрики](builders-and-factories.md) — как команды постройки и очереди производства работают на практике.
