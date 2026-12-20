# Пользовательские команды и события команд

Страница объясняет, как в Recoil Engine `2026.11.11` устроены команды юнитов: `Command`, встроенные `CMD.*`, `CMDTYPE.*` и `CMD.OPT_*`, очередь, путь `Spring.GiveOrderToUnit` → `AllowCommand` → `GiveCommandReal` → `AllowedCommand` → `CommandFallback`, описания кнопок `InsertUnitCmdDesc`, UI-хуки `CommandNotify`/`DefaultCommand` и `CWaitCommandsAI`. Практические API и примеры идут первыми, C++-детали и источники — в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Описаны `Command`, `CMD.*`/`CMDTYPE.*`/`CMD.OPT_*`, очередь команд, цепочка `AllowCommand` → `UnitCommand` → `GiveCommandReal` → `AllowedCommand`, `CommandFallback`, `InsertUnitCmdDesc`, `CommandNotify`, UI-хуки и `CWaitCommandsAI`. Все примеры — иллюстративные (не запускались).

## Структура команды

Команда в C++ (`Command`) содержит ([`Command.h#L125-L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L125-L150), `VERIFIED_SOURCE`):

- `id` — целочисленный ID команды (отрицательный = build-опция `-unitDefID`);
- до `MAX_COMMAND_PARAMS = 8` inline-параметров (`float`), для больших наборов используется пул (`RawCommand::numParams > MAX_COMMAND_PARAMS`);
- `options` — битовая маска опций;
- `tag` — уникальный в пределах очереди ID команды (используется для `CMD.REMOVE`/`CMD.INSERT`);
- `timeOut` — абсолютный кадр, после которого подвижный юнит отбрасывает команду (`Spring.GiveOrderToUnit(..., timeout)`).

### Встроенные ID (`Command.h`)

| ID | CMD | ID | CMD |
|---|---|---|---|
| 0 | `CMD.STOP` | 75/76 | `CMD.LOAD_UNITS` / `CMD.LOAD_ONTO` |
| 1 | `CMD.INSERT` | 80/81 | `CMD.UNLOAD_UNITS` / `CMD.UNLOAD_UNIT` |
| 2 | `CMD.REMOVE` | 85 | `CMD.ONOFF` |
| 5 | `CMD.WAIT` | 90 | `CMD.RECLAIM` |
| 6 | `CMD.TIMEWAIT` | 95 | `CMD.CLOAK` |
| 7 | `CMD.DEATHWAIT` | 100 | `CMD.STOCKPILE` |
| 8 | `CMD.SQUADWAIT` | 105 | `CMD.MANUALFIRE` (алиас `CMD.DGUN`) |
| 9 | `CMD.GATHERWAIT` | 110 | `CMD.RESTORE` |
| 10 | `CMD.MOVE` | 115 | `CMD.REPEAT` |
| 15 | `CMD.PATROL` | 120 | `CMD.TRAJECTORY` |
| 16 | `CMD.FIGHT` | 125 | `CMD.RESURRECT` |
| 20 | `CMD.ATTACK` | 130 | `CMD.CAPTURE` |
| 21 | `CMD.AREA_ATTACK` | 135 | `CMD.AUTOREPAIRLEVEL` |
| 25 | `CMD.GUARD` | 145 | `CMD.IDLEMODE` |
| 35/36/37 | `CMD.GROUPSELECT` / `GROUPADD` / `GROUPCLEAR` | 150 | `CMD.FAILED` |
| 40 | `CMD.REPAIR` | | |
| 45 | `CMD.FIRE_STATE` | | |
| 50 | `CMD.MOVE_STATE` | | |
| 55 | `CMD.SETBASE` | | |
| 60 | `CMD.INTERNAL` | | |
| 65 | `CMD.SELFD` | | |

Источник: [`Command.h#L13-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L13-L53); Lua-таблица `CMD` и обратное отображение `CMD[number] = "CMD_NAME"` регистрируются в [`LuaConstCMD.cpp#L28-L72`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp#L28-L72) (`VERIFIED_SOURCE`).

- **Отрицательные ID** (`cmdID < 0`) зарезервированы под постройку: `cmdID = -unitDefID` ([`Command.h#L13`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L13), `VERIFIED_SOURCE`).
- **Пользовательские команды** используют положительные ID, не пересекающиеся со встроенными (отдельного «диапазона модов» в `Command.h` нет — проверяйте список; часто берут значения > 150). Они не обязаны быть зарегистрированы в C++: неизвестная движку команда попадает в `CommandFallback` (см. ниже).
- `CMD_FAILED = 150` — внутренний ID-заглушка; не используйте для своих команд.

### `CMDTYPE` (описания кнопок)

Значения из [`Command.h#L55-L71`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L55-L71) и [`LuaConstCMDTYPE.cpp#L19-L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L19-L52) (`VERIFIED_SOURCE`):

| `CMDTYPE` | Значение | Ожидаемые параметры команды |
|---|---|---|
| `ICON` | 0 | нет параметров |
| `ICON_MODE` | 5 | 1 параметр — выбранный режим (число) |
| `ICON_MAP` | 10 | 3 параметра — позиция на карте |
| `ICON_AREA` | 11 | 4 параметра — позиция + радиус |
| `ICON_UNIT` | 12 | 1 параметр — `unitID` |
| `ICON_UNIT_OR_MAP` | 13 | `unitID` или позиция |
| `ICON_FRONT` | 14 | 3 или 6 параметров — линия фронта |
| `ICON_UNIT_OR_AREA` | 16 | `unitID` или позиция + радиус |
| `NEXT` / `PREV` | 17/18 | номер страницы, используется с `CMD.INTERNAL` |
| `ICON_UNIT_FEATURE_OR_AREA` | 19 | `unitID` / `featureID + Game.maxUnits` или позиция + радиус |
| `ICON_BUILDING` | 20 | 3 параметра — позиция здания |
| `CUSTOM` | 21 | используется с `CMD.INTERNAL` |
| `ICON_UNIT_OR_RECTANGLE` | 22 | `unitID` / позиция / 6 параметров прямоугольника |
| `NUMBER` | 23 | 1 параметр — число |

### Опции (`CMD.OPT_*`)

| Бит | C++ | Lua | Смысл (общий; конкретные CAI могут трактовать иначе) |
|---|---|---|---|
| 4 | `META_KEY` | `CMD.OPT_META` | Meta/Windows-клавиша; также lock-бит для `ATTACK`/`MANUALFIRE` (`ClearTargetLock` не сбрасывает цель) |
| 8 | `INTERNAL_ORDER` | `CMD.OPT_INTERNAL` | Внутренний заказ (не пользовательский) |
| 16 | `RIGHT_MOUSE_KEY` | `CMD.OPT_RIGHT` | Правый клик / уменьшение количества / вставка после тега |
| 32 | `SHIFT_KEY` | `CMD.OPT_SHIFT` | Поставить в очередь (а не выполнить немедленно); у фабрик ×5 |
| 64 | `CONTROL_KEY` | `CMD.OPT_CTRL` | Ctrl; у фабрик ×20, выбор производственной очереди для `REMOVE`/`INSERT` |
| 128 | `ALT_KEY` | `CMD.OPT_ALT` | Alt; «override»/вставка в начало/фильтр по ID в `REMOVE` |

Источник: [`Command.h#L81-L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L81-L94), [`LuaConstCMD.cpp#L30-L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp#L30-L41) (`VERIFIED_SOURCE`).

## Жизненный цикл команды

```mermaid
sequenceDiagram
    participant UI as LuaUI / игрок / LuaRules
    participant G as GiveOrderToUnit / сеть
    participant CAI as CCommandAI::GiveCommand
    participant CB as Call-ins
    participant Real as GiveCommandReal / AllowedCommand
    participant Exec as GiveAllowedCommand
    participant Q as commandQue
    participant Fall as CommandFallback

    UI->>G: Spring.GiveOrderToUnit(unitID, cmdID, params, options)
    G->>CAI: GiveCommand(cmd, playerNum, fromSynced, fromLua)
    CAI->>CB: AllowCommand (synced, 10 args)
    alt false
        CB-->>CAI: заблокировано (очередь не меняется)
    else true
        CAI->>CB: UnitCommand (уведомление)
        CAI->>Real: GiveCommandReal
        Real->>Real: AllowedCommand (валидация движка)
        alt разрешено
            Real->>Exec: GiveAllowedCommand
            Exec->>Exec: ExecuteStateCommand (state / non-queueing CMD → CommandFallback)
            alt не state и не non-queueing
                Exec->>Q: очистить (без SHIFT) + push_back
                loop SlowUpdate (раз в 15 кадров)
                    Q->>Exec: голова очереди
                    Exec->>Fall: неизвестная команда → CommandFallback
                    Fall-->>Exec: true = удалить; false = оставить в голове
                end
            end
        end
    end
```

### 1. `Spring.GiveOrderToUnit` и родственные функции

- `Spring.GiveOrderToUnit(unitID, cmdID, params, options [, timeout])` (synced, `LuaSyncedCtrl`): проверяет `CanControlUnit`, глубину рекурсии `MAX_CMD_RECURSION_DEPTH`, затем вызывает `unit->commandAI->GiveCommand(cmd, -1, true, true)` (синхронизировано, из Lua) ([`LuaSyncedCtrl.cpp#L6025-L6057`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6025-L6057), `VERIFIED_SOURCE`). Возвращает `true` при отправке, `false`, если нет контроля над юнитом.
- Массовые варианты: `GiveOrderToUnitMap`, `GiveOrderToUnitArray`, `GiveOrderArrayToUnit`, `GiveOrderArrayToUnitMap`, `GiveOrderArrayToUnitArray`; последняя принимает `pairwise` ([`LuaSyncedCtrl.cpp#L6060-L6300`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6060-L6300), `VERIFIED_SOURCE`).
- В `LuaUI` доступна unsynced-версия `Spring.GiveOrderToUnit` (отправляет через сеть) ([`LuaUnsyncedCtrl.cpp#L3596-L3628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3596-L3628), `VERIFIED_SOURCE`).
- На уровне выбора юнитов: `Spring.GiveOrder(cmdID, params, options [, timeout])` (unsynced, для выделенных юнитов; проверяет `CanGiveOrders`); `Spring.GiveOrderToUnit` — конкретному юниту; `Spring.SendCommands` — текстовые команды движка ([`LuaUnsyncedCtrl.cpp#L3553-L3628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3553-L3628), `VERIFIED_SOURCE`).

### 2. `AllowCommand` и `UnitCommand`

`CCommandAI::GiveCommand(c, playerNum, fromSynced, fromLua)` ([`CommandAI.cpp#L823-L831`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L823-L831), `VERIFIED_SOURCE`):

1. `eventHandler.AllowCommand(owner, c, playerNum, fromSynced, fromLua)` — если `false`, команда отбрасывается и очередь не меняется;
2. `eventHandler.UnitCommand(...)` — уведомление;
3. `GiveCommandReal(c, fromSynced)` → `AllowedCommand(c, fromSynced)` → `GiveAllowedCommand(c, fromSynced)`.

> **Расхождение документации и кода (`PARTIAL`):** `CSyncedLuaHandle::AllowCommand` вызывает Lua с `argc + 3 = 7 + 3 = 10` аргументами: `unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua` ([`LuaHandleSynced.cpp#L608-L649`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L608-L649), [`LuaUtils.cpp#L970-L983`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L970-L983), `VERIFIED_SOURCE`). Doc-комментарий (`@param synced` без `playerID`) и `inventory/callins.json` перечисляют 9 аргументов; фактически `playerID` — **восьмой** аргумент. `UnitCommand` аналогично получает 10 аргументов (`7 + playerNum + fromSynced + fromLua`), хотя doc перечисляет 7 ([`LuaHandle.cpp#L1363-L1394`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1363-L1394), `VERIFIED_SOURCE`; doc `PARTIAL`).
>
> `AllowCommand` вызывается и для встроенных, и для пользовательских, и для build-команд (`cmdID < 0`). Возврат `false` блокирует команду; для `AllowCommand` с большим количеством вызовов (каждый приказ каждого юнита, в т.ч. AI) держите проверку дешёвой.

### 3. `AllowedCommand` и `GiveAllowedCommand`

- `AllowedCommand` проверяет встроенные команды по `UnitDef`/состоянию: `CMD_MOVE` требует `canmove`, `CMD_FIGHT` — `canFight`, `CMD_GUARD` — `canGuard`, `CMD_PATROL` — `canPatrol`, `CMD_CAPTURE` — `canCapture`, `CMD_RECLAIM` — `canReclaim` (или area-форма), `CMD_RESTORE` — `canRestore && !mapDamage->Disabled()`, `CMD_RESURRECT` — `canResurrect`, `CMD_REPAIR` — `canRepair || canAssist`, `CMD_FIRE_STATE`/`MOVE_STATE`/`REPEAT`/`TRAJECTORY`/`ONOFF`/`CLOAK`/`STOCKPILE` — соответствующие условия ([`CommandAI.cpp#L637-L815`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L637-L815), `VERIFIED_SOURCE`). Неизвестные положительные команды (ваши custom ID) проходят эту проверку (если не попали в special-case). Build-команды (`cmdID < 0`) должны быть в `buildOptions` (или `IsCommandInMap`) и юнит должен быть `CBuilderCAI`/`CFactoryCAI` ([`CommandAI.cpp#L660-L679`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L660-L679), `VERIFIED_SOURCE`).
- `GiveAllowedCommand`:
  - сначала `ExecuteStateCommand`: обрабатывает `CMD_FIRE_STATE`, `MOVE_STATE`, `REPEAT`, `TRAJECTORY`, `ONOFF`, `CLOAK` (0/1), `STOCKPILE` (с множителями `RIGHT=-1`, `SHIFT=×5`, `CTRL=×20`), а затем — если `cmdID` в `nonQueingCommands` — вызывает `CommandFallback` **немедленно** и игнорирует возврат ([`CommandAI.cpp#L857-L949`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L857-L949), `VERIFIED_SOURCE`);
  - `CMD_SELFD`, `CMD_WAIT` (`GiveWaitCommand`), `CMD_INSERT`, `CMD_REMOVE` обрабатываются отдельно ([`CommandAI.cpp#L960-L995`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L960-L995), `VERIFIED_SOURCE`);
  - без `SHIFT` очередь очищается (с `waitCommandsAI.ClearUnitQueue`, `ClearTargetLock`, `AddCommandDependency`); затем команда проходит `CancelCommands` (дубликаты) и `GetOverlapQueued` (пересечения по объектам/зданиям), после чего `push_back`; если очередь была пуста и юнит не строится/не оглушён — сразу `SlowUpdate` ([`CommandAI.cpp#L997-L1070`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L997-L1070), `VERIFIED_SOURCE`).
  - `CMD_PATROL` без параметра/с параметром наследует последнюю позицию/копирует предыдущую патрульную команду (логика в `GiveAllowedCommand`) ([`CommandAI.cpp#L1017-L1042`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1017-L1042), `VERIFIED_SOURCE`).

### 4. `CommandFallback`: выполнение пользовательских команд

`CCommandAI::SlowUpdate` (вызывается `CUnit::SlowUpdate` раз в 15 кадров) для головы очереди, не обработанной встроенными case'ами, вызывает `eventHandler.CommandFallback(owner, c)`; если тот вернул `false`, команда **остаётся в голове** очереди (будет вызвана снова на следующем `SlowUpdate`), если `true` — `FinishCommand()` удаляет её ([`CommandAI.cpp#L1544-L1591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1544-L1591), `VERIFIED_SOURCE`).

`CSyncedLuaHandle::CommandFallback` ([`LuaHandleSynced.cpp#L575-L605`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L575-L605), `VERIFIED_SOURCE`):

- аргументы: `unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag` (7);
- возврат по умолчанию `true` (если колбэк не определён или RunCallIn упал) — команда удаляется;
- `return false` оставляет команду в очереди; используйте для длительных операций, но помните, что `SlowUpdate` вызывается раз в 15 кадров и на каждом вызове будет снова вызываться ваш колбэк. Не блокируйте поток/не делайте тяжёлых действий.

### 5. `CMD.INSERT` и `CMD.REMOVE`

- `CMD.INSERT`: параметры `{tagOrPos, cmdID, options, ...params}` (минимум 3); `CCommandAI::ExecuteInsert` создаёт новую команду, проверяет `AllowedCommand`, выбирает очередь (`commandQue`; для фабрики: `CONTROL_KEY` → `commandQue`, иначе `newUnitCommands`), вставляет перед командой с `tag = param0` (если `ALT` — `param0` трактуется как индекс; отрицательные индексы считаются с конца; при `RIGHT` — после тега). Для фабричной очереди вызывается `CFactoryCAI::InsertBuildCommand` ([`CommandAI.cpp#L1118-L1217`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1118-L1217), `VERIFIED_SOURCE`).
- `CMD.REMOVE`: `ALT` → фильтр по `cmdID` (иначе по `tag`); для фабрики `CONTROL_KEY` → очередь производства `commandQue`, иначе `newUnitCommands`; при удалении головы вызывается `FinishCommand`/`RemoveBuildCommand`; `right`/`ctrl`/`alt` комбинации см. примеры в `LuaConstCMD.cpp` ([`CommandAI.cpp#L1220-L1305`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1220-L1305), `VERIFIED_SOURCE`).

### 6. `CMD.INTERNAL` и страницы команд

`CMD.INTERNAL` — служебная команда для UI: `CMDTYPE.NEXT`/`PREV` (переключение страниц) и `CMDTYPE.CUSTOM` используются с ней; фактическая логика страниц/кастомных кнопок реализуется в LuaUI (`LuaUI` имеет свою обработку `CMD_INTERNAL`/`CMDTYPE`). В synced-ядре `CMD_INTERNAL` не имеет специального `SlowUpdate`-обработчика (если попадёт в очередь без LuaUI, уйдёт в `CommandFallback`). Источник: [`Command.h#L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L35), [`Command.h#L63-L67`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L63-L67), [`LuaConstCMDTYPE.cpp#L38-L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L38-L47) (`VERIFIED_SOURCE`; детали UI-страниц в `LuaUI` не проверялись — `PARTIAL`).

## Описания команд и кнопки

| API | Где доступно | Поведение | Источник | Статус |
|---|---|---|---|---|
| `Spring.GetUnitCmdDescs(unitID [, start, end])` | synced (требует видимости юнита) | Возвращает массив таблиц описаний (`id, type, name, action, tooltip, texture, cursor, queueing, hidden, disabled, showUnique, onlyTexture, params`); `start`/`end` — 1-based включительно; без второго аргумента — все | [`LuaSyncedRead.cpp#L6851-L6887`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6851-L6887), [`LuaUtils.cpp#L1595-L1627`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1595-L1627) | `VERIFIED_SOURCE` |
| `Spring.FindUnitCmdDesc(unitID, cmdID)` | synced | Индекс (1-based) описания с данным `cmdID` или `nil` | [`LuaSyncedRead.cpp#L6890-L6915`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6890-L6915) | `VERIFIED_SOURCE` |
| `Spring.InsertUnitCmdDesc(unitID, cmdDesc)` / `(unitID, index, cmdDesc)` | synced, `FullCtrl` | Вставляет описание в `possibleCommands`; при `queueing=false` добавляет ID в `nonQueingCommands`; при `id < 0` вызывает `HandleBuildOptionInsertion` (добавляет в `buildOptions`) | [`LuaSyncedCtrl.cpp#L8056-L8102`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8056-L8102), [`CommandAI.cpp#L410-L485`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L410-L485) | `VERIFIED_SOURCE` |
| `Spring.EditUnitCmdDesc(unitID, cmdDescID, cmdDesc)` | synced, `FullCtrl` | Редактирует существующее описание (копия + `ParseCommandDescription`; `UpdateCommandDescription` может перестроить `nonQueingCommands`) | [`LuaSyncedCtrl.cpp#L8024-L8053`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8024-L8053) | `VERIFIED_SOURCE` |
| `Spring.RemoveUnitCmdDesc(unitID [, index])` | synced, `FullCtrl` | Удаляет описание (по умолчанию последнее); для `id < 0` очищает очередь от заказов этого типа | [`LuaSyncedCtrl.cpp#L8105-L8128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8105-L8128), [`CommandAI.cpp#L487-L520`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L487-L520) | `VERIFIED_SOURCE` |
| `Spring.GetActiveCmdDescs()`, `GetActiveCommand()`, `GetDefaultCommand()`, `GetCmdDescIndex(cmdID)` | unsynced (LuaUI) | Текущая выбранная команда/описания UI | [`LuaUnsyncedRead.cpp#L255-L259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L255-L259), [`LuaUnsyncedRead.cpp#L3869-L3995`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3869-L3995) | `VERIFIED_SOURCE` |
| `Spring.SetActiveCommand(cmdIndexOrAction [, ...])` | unsynced (LuaUI) | Устанавливает активную команду | [`LuaUnsyncedCtrl.cpp#L2893-L2911`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2893-L2911) | `VERIFIED_SOURCE` |
| `Spring.SetCustomCommandDrawData(cmdID [, icon, color, showArea])` | unsynced (LuaUI) | Задаёт иконку/цвет/отображение зоны для custom-команды (в т. ч. для `CMDTYPE.ICON_*`) | [`LuaUnsyncedCtrl.cpp#L3143-L3179`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3143-L3179) | `VERIFIED_SOURCE` |

> **`Spring.SetUnitFactoryAddOnMenu` не существует** (`UNSUPPORTED`); для добавления кнопки фабрике используйте `InsertUnitCmdDesc` с `id = -unitDefID` (см. [../construction/factories-and-queues.md](../construction/factories-and-queues.md) и пример ниже).

## События команд (Callins)

| Call-in | Контекст | Аргументы | Возврат / эффект | Источник | Статус |
|---|---|---|---|---|---|
| `AllowCommand` | synced | 10: `unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua` | `false` блокирует команду; по умолчанию `true` | [`LuaHandleSynced.cpp#L608-L649`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L608-L649) | `VERIFIED_SOURCE` (doc `PARTIAL`) |
| `UnitCommand` | synced | 10 (см. выше; doc перечисляет 7) | Уведомление после `AllowCommand`; игнорируется возврат | [`LuaHandle.cpp#L1363-L1394`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1363-L1394) | `VERIFIED_SOURCE` (doc `PARTIAL`) |
| `UnitCmdDone` | synced | 7: `unitID, unitDefID, unitTeam, cmdID, cmdParams, options, cmdTag` | Уведомление о завершении/удалении команды | [`LuaHandle.cpp#L1397-L1424`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1397-L1424) | `VERIFIED_SOURCE` |
| `CommandFallback` | synced | 7: `unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag` | `true` (default) удаляет; `false` оставляет в голове очереди | [`LuaHandleSynced.cpp#L575-L605`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L575-L605) | `VERIFIED_SOURCE` |
| `CommandNotify` | unsynced (LuaUI) | 3: `cmdID, cmdParams, cmdOptions` | Вызывается в `CGuiHandler::GiveCommandsNow` **до** отправки; `true` удаляет команду | [`LuaHandle.cpp#L3940-L3975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3940-L3975), [`GuiHandler.cpp#L990-L1006`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L990-L1006) | `VERIFIED_SOURCE` |
| `DefaultCommand` | unsynced (LuaUI) | 3? `type ("unit"\|"feature"), id, currentCmd` | Возврат нового `cmdID` (число) или `nil` — оставить текущую | [`LuaHandle.cpp#L2826-L2877`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2826-L2877) | `VERIFIED_SOURCE` |
| `ActiveCommandChanged` | unsynced (LuaUI) | `cmdID?, cmdType?` или без аргументов | Уведомление о смене активной команды | [`LuaHandle.cpp#L3781-L3805`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3781-L3805) | `VERIFIED_SOURCE` |

> **Внимание:** `CommandNotify` относится к unsynced UI-пути (`GuiHandler`), а не к `LuaRules`; возврат `true` предотвращает отправку команды в сеть/на выбранных юнитов. Для серверной валидации используйте `AllowCommand`/`CommandFallback` в `LuaRules`. `UnitCommand`/`UnitCmdDone` также вызываются для `LuaUI` (как unsynced call-in), но данные приходят синхронизированные.

## `Spring.GetUICommands`, `RegisterCommand` и текстовые команды

- `Spring.GetUICommands()` возвращает массив таблиц `{command, description, synced, cheat}` для зарегистрированных **чат/консольных** `ActionExecutor`'ов (синхронизированных и несинхронизированных), а **не** список custom-команд юнитов ([`LuaUICommand.cpp#L32-L58`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUICommand.cpp#L32-L58), `VERIFIED_SOURCE`).
- `Spring.RegisterUICommand` и `Spring.DeregisterUICommand` **закомментированы** в `LuaUICommand.cpp` и не зарегистрированы ([`LuaUICommand.cpp#L21-L23`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUICommand.cpp#L21-L23), [`LuaUICommand.cpp#L63-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUICommand.cpp#L63-L70), `VERIFIED_SOURCE`). `Spring.RegisterCommand` отсутствует — `UNSUPPORTED`.
- Для пользовательских текстовых команд в чате используйте `Callins:GotChatMsg(text, playerID)` (synced/unsynced) или `Spring.SendCommands`/`/`-команды UI; проверьте права игрока (`Spring.GetPlayerInfo`) и не доверяйте клиенту.

## `CWaitCommandsAI`

`CWaitCommandsAI` (`WaitCommandsAI.*`) — нативная реализация `CMD_TIMEWAIT`, `CMD_DEATHWAIT`, `CMD_SQUADWAIT`, `CMD_GATHERWAIT` ([`WaitCommandsAI.cpp#L28-L200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/WaitCommandsAI.cpp#L28-L200), `VERIFIED_SOURCE`):

- `CMD.WAIT` (5) — простая остановка очереди (обрабатывается в `CCommandAI::SlowUpdate`/`GiveWaitCommand`; при `SHIFT` в конец, без `SHIFT` — в начало или снятие);
- `CMD.TIMEWAIT` — пауза на `{duration}` секунд (с ключом-кодом `CMD.WAITCODE_TIME = 1.0`), регистрируется в `CWaitCommandsAI::AddTimeWait`;
- `CMD.DEATHWAIT` — ждать смерти юнита (`{unitID}`) или исчезновения юнитов в прямоугольнике (`{x1,y1,z1,x2,y2,z2}`);
- `CMD.SQUADWAIT`, `CMD.GATHERWAIT` — ожидание сбора отряда/группы;
- wait-объекты сериализуются в `.ssf` (`CGameStateCollector` включает `waitCommandsAI`) и рисуются иконками; при `CMD.REMOVE` wait-команда удаляется из `waitCommandsAI` ([`CommandAI.cpp#L1273-L1275`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1273-L1275), `VERIFIED_SOURCE`).
- `CMD.INSERT`/`CMD.REMOVE` с `CMD_WAIT` также обрабатываются `CCommandAI`/`WaitCommandsAI`.

## Пример: custom-команда с кнопкой и выполнением

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
local CMD_ACTIVATE_SCAN = 200   -- условный custom ID, не пересекается с Command.h

local function addScanButton(unitID)
    if Spring.FindUnitCmdDesc(unitID, CMD_ACTIVATE_SCAN) then return end
    Spring.InsertUnitCmdDesc(unitID, {
        id       = CMD_ACTIVATE_SCAN,
        type     = CMDTYPE.ICON,
        name     = "Scan",
        action   = "custom_scan",
        tooltip  = "Scan nearby area",
        texture  = "scan_icon",
        cursor   = "scan_cursor",
        queueing = true,            -- можно ставить в очередь (SHIFT)
        hidden   = false,
        disabled = false,
    })
end

function UnitFinished(unitID, unitDefID, teamID)
    -- Например, добавить кнопку всем радарам:
    local ud = UnitDefs[unitDefID]
    if ud and ud.radarDistance and ud.radarDistance > 0 then
        addScanButton(unitID)
    end
end

function AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions,
                      cmdTag, playerID, fromSynced, fromLua)
    if cmdID == CMD_ACTIVATE_SCAN then
        -- Проверка кулдауна/лимита — пример:
        local cd = Spring.GetUnitRulesParam(unitID, "scanCooldown") or 0
        if cd > Spring.GetGameFrame() then return false end
    end
    return true
end

local function performScan(unitID, unitTeam)
    local x, y, z = Spring.GetUnitPosition(unitID)
    if not x then return end
    local found = Spring.GetUnitsInCylinder(x, z, 800, -4) -- враги (в FullRead может быть AllUnits!)
    Spring.SetUnitRulesParam(unitID, "scanCount", #found)
    Spring.SetUnitRulesParam(unitID, "scanCooldown", Spring.GetGameFrame() + 30 * 10)
    -- ... полезная нагрузка: пометить врагов, выдать RulesParam и т. п.
end

function CommandFallback(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
    if cmdID == CMD_ACTIVATE_SCAN then
        performScan(unitID, unitTeam)
        return true     -- удалить команду из очереди
    end
    return true         -- неизвестные команды не держим в очереди
end
```

Замечания к примеру:

- `InsertUnitCmdDesc` требует `FullCtrl` и вызывается в `LuaRules` (synced); в `LuaUI` его нет.
- `queueing = true`: команда ведёт себя как обычная очередь (при `SHIFT` встаёт в очередь и будет вызвана `CommandFallback` в свой черёд); `queueing = false` → ID попадает в `nonQueingCommands`, и `CommandFallback` вызовется сразу при выдаче (см. `ExecuteStateCommand`), а возврат проигнорируется. Для действий, требующих очереди/`return false`, оставляйте `queueing = true`.
- `Spring.GetUnitsInCylinder(..., -4)` в `LuaRules` (`FullRead`) трактует отрицательное значение как `AllUnits` — для фильтра врагов проверяйте команду вручную или передавайте конкретный `teamID` (см. [territory-control.md](territory-control.md)).
- `AllowCommand` фактически получает 10 аргументов (в т.ч. `playerID` восьмым).

### Пример: `CommandNotify` в LuaUI

```lua
-- Иллюстративно; не запускалось. LuaUI (unsynced).
function CommandNotify(cmdID, cmdParams, cmdOptions)
    -- Например, запретить удаление своих юнитов через self-d:
    if cmdID == CMD.SELFD then
        Spring.Echo("Self-D отключён этим UI")
        return true      -- команда не будет отправлена
    end
    return false
end
```

`CommandNotify` вызывается до `selectedUnitsHandler.GiveCommand` в `CGuiHandler::GiveCommandsNow`; возврат `true` приводит к `continue` и команда не отправляется ([`GuiHandler.cpp#L990-L1005`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L990-L1005), `VERIFIED_SOURCE`).

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `cmdID` | int | — | ID команды; `< 0` — build-опция `-unitDefID`; custom > 150 | `CMD_ACTIVATE_SCAN = 200` |
| `params` | table | `{}`/nil | До 8 float-параметров (для больших — пул) | `{ x, y, z }` |
| `options` | int/table | `0` | Битовая маска `CMD.OPT_*` или таблица | `CMD.OPT_SHIFT` |
| `timeout` | int | — | Абсолютный кадр отбрасывания команды | `Spring.GiveOrderToUnit(id, CMD.MOVE, {x,y,z}, 0, frame + 300)` |
| `queueing` (cmdDesc) | bool | — | Ставить ли команду в очередь; `false` → `nonQueingCommands` | `queueing = true` |
| `type` (cmdDesc) | int | — | `CMDTYPE.*` (ICON, ICON_MAP, ICON_UNIT и т. д.) | `type = CMDTYPE.ICON` |
| `id` (cmdDesc) | int | — | ID описания; отрицательный для build-кнопок | `id = -unitDefID` |
| `AllowCommand` | call-in | `true` | 10 аргументов; `false` блокирует команду | `function AllowCommand(unitID, ..., fromLua) ... end` |
| `CommandFallback` | call-in | `true` | 7 аргументов; `false` оставляет команду в голове очереди | `return true` после выполнения |
| `CommandNotify` | call-in | `false` | Unsynced UI-хук; `true` отменяет отправку | `return true` для запрета |
| `CMD.INSERT` параметры | table | — | `{tagOrPos, cmdID, options, ...params}` (минимум 3) | `{tag, CMD.MOVE, 0, x, y, z}` |
| `CMD.REMOVE` фильтр | int | tag | `ALT` — по `cmdID`; `CTRL` — очередь производства фабрики | `Spring.GiveOrderToUnit(id, CMD.REMOVE, {-defID}, CMD.OPT_CTRL + CMD.OPT_ALT)` |

## Проверка в игре

1. Добавьте synced-гаджет с примером `addScanButton`/`AllowCommand`/`CommandFallback` в игру; создайте юнит с `radarDistance > 0` (например, добавьте поле в `units/light_turret.lua`) и выполните `/cheat` + `/give light_turret`.
2. Выделите юнит: в панели команд должна появиться кнопка **Scan**. Нажмите её (или выдайте команду из Lua `Spring.GiveOrderToUnit(unitID, CMD_ACTIVATE_SCAN, {}, 0)`).
3. В `infolog.txt` проверьте `RulesParam` `scanCount`/`scanCooldown` (через свой тестовый вывод); повторная команда в течение 10 секунд должна быть отклонена `AllowCommand`.
4. Проверьте `InsertUnitCmdDesc`/`RemoveUnitCmdDesc` для build-кнопки: `Spring.FindUnitCmdDesc(factoryID, -defID)` должен находить описание после вставки.
5. В LuaUI-виджете проверьте `CommandNotify`: при попытке выполнить `CMD.SELFD` команда не отправляется и печатается сообщение; помните, что серверная валидация должна быть в `AllowCommand`/`CommandFallback`.
6. Проверьте `Spring.GetUICommands()`: он возвращает список чат/консольных команд, а не custom-команды юнитов.

## Типичные ошибки

| Ошибка | Причина / решение | Статус |
|---|---|---|
| Использовать `CMD.ASSIST` | Такой команды нет; assist — `CMD.REPAIR` для `canAssist` | `UNSUPPORTED`; см. [../construction/buildpower-assist.md](../construction/buildpower-assist.md) |
| Регистрировать custom ID, пересекающийся со встроенным | Проверяйте [`Command.h#L13-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L13-L53); отрицательные ID — только build-опции | `VERIFIED_SOURCE` |
| Ожидать `CommandFallback` для команды с `nonQueingCommands` асинхронно | Без `queueing` вызов происходит сразу в `GiveAllowedCommand`, возврат игнорируется; ставьте `queueing=true` для очереди | `VERIFIED_SOURCE` [`CommandAI.cpp#L941-L946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L941-L946) |
| Возвращать `false` из `CommandFallback` навсегда | Команда останется в голове очереди и будет вызывать ваш Lua каждые 15 кадров; очередь заблокируется | `VERIFIED_SOURCE` [`CommandAI.cpp#L1586-L1590`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1586-L1590) |
| Ожидать 9 аргументов `AllowCommand`/7 `UnitCommand` | Фактически 10; `playerID` — 8-й для обоих | `VERIFIED_SOURCE`, doc `PARTIAL` |
| Пытаться зарегистрировать чат-команду через `Spring.RegisterCommand` | API нет; `RegisterUICommand` закомментирован; используйте `GotChatMsg`/`CommandNotify`/`GetUICommands` | `UNSUPPORTED` [`LuaUICommand.cpp#L21-L23`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUICommand.cpp#L21-L23) |
| Вызывать `InsertUnitCmdDesc` из LuaUI | Требует `FullCtrl` synced-контекста; в LuaUI не работает | `VERIFIED_SOURCE` |
| Забыть про `queueing=false` у встроенных ICON_MODE-команд | Такие команды (`FIRE_STATE`, `MOVE_STATE`, `CLOAK`, `ONOFF`, `REPEAT`) обрабатываются `ExecuteStateCommand` сразу при выдаче и не остаются в очереди | `VERIFIED_SOURCE` [`CommandAI.cpp#L941-L949`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L941-L949) |
| Для `CMD.REMOVE` фабрики не указать `OPT_CTRL` | Удалится из `newUnitCommands` (rally), а не из `commandQue` | `VERIFIED_SOURCE` [`CommandAI.cpp#L1235-L1243`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1235-L1243) |
| Делать тяжёлые проверки в `AllowCommand` | Вызывается на каждый приказ, включая AI/массовые приказы; кэшируйте | `VERIFIED_SOURCE` |
| Использовать `GetUnitsInCylinder(..., -4)` и ждать только врагов в LuaRules | В FullRead отрицательные значения трактуются как `AllUnits`; фильтруйте вручную или передавайте `teamID` | `VERIFIED_SOURCE` (см. [territory-control.md](territory-control.md)) |
| Забыть очистить описание кнопки | `RemoveUnitCmdDesc` не вызывается — появится дубль; проверяйте `FindUnitCmdDesc` | `VERIFIED_SOURCE` |
| Ждать синхронного выполнения команды в LuaUI | UI-хуки unsynced; серверная логика в `LuaRules` | `VERIFIED_SOURCE` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **`Command` и очередь.** `Command` хранит `id`, до 8 `float`-параметров inline (или пул для больших наборов), `options`, `tag`, `timeOut` ([`Command.h#L125-L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L125-L150), `VERIFIED_SOURCE`). `CCommandAI::GiveCommand` вызывает `AllowCommand`, `UnitCommand`, затем `GiveCommandReal`; `GiveAllowedCommand` обрабатывает state-команды, `nonQueingCommands`, очистку очереди без `SHIFT`, `CancelCommands`/`GetOverlapQueued` и `push_back` ([`CommandAI.cpp#L823-L1070`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L823-L1070), `VERIFIED_SOURCE`). `SlowUpdate` раз в 15 кадров для неизвестных команд вызывает `CommandFallback`; `false` оставляет команду в голове, `true` удаляет `FinishCommand` ([`CommandAI.cpp#L1544-L1591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1544-L1591), `VERIFIED_SOURCE`).

    **`AllowCommand` args.** `CSyncedLuaHandle::AllowCommand` пушит 7 аргументов (`unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag`) + `playerID, fromSynced, fromLua` = 10 ([`LuaHandleSynced.cpp#L608-L649`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L608-L649), [`LuaUtils.cpp#L970-L983`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L970-L983), `VERIFIED_SOURCE`). `UnitCommand` также получает 10 аргументов ([`LuaHandle.cpp#L1363-L1394`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1363-L1394), `VERIFIED_SOURCE`).

    **`InsertUnitCmdDesc`/`RemoveUnitCmdDesc`.** `ParseCommandDescription` читает поля `id, type, name, action, tooltip, texture, cursor, queueing, hidden, disabled, showUnique, onlyTexture, params`; `queueing=false` добавляет ID в `nonQueingCommands`; `id < 0` вызывает `HandleBuildOptionInsertion` (добавляет в `buildOptions`), удаление — `HandleBuildOptionRemoval` (очищает очередь) ([`LuaSyncedCtrl.cpp#L7984-L8128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7984-L8128), [`CommandAI.cpp#L410-L560`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L410-L560), `VERIFIED_SOURCE`).

    **`CommandNotify`.** `CGuiHandler::GiveCommandsNow` вызывает unsynced Lua-хуки `CommandNotify(cmdID, cmdParams, cmdOptions)`; возврат `true` приводит к `continue`, команда не отправляется ([`LuaHandle.cpp#L3940-L3975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3940-L3975), [`GuiHandler.cpp#L990-L1006`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L990-L1006), `VERIFIED_SOURCE`).

    **`CWaitCommandsAI`.** Реализует `cmdTimeWait`, `cmdDeathWait`, `cmdSquadWait`, `cmdGatherWait`; wait-объекты сериализуются в `.ssf` через `CGameStateCollector` и удаляются при `CMD.REMOVE` ([`WaitCommandsAI.cpp#L28-L200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/WaitCommandsAI.cpp#L28-L200), [`CommandAI.cpp#L1273-L1275`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1273-L1275), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - `Command`/`CMD`/`CMDTYPE`/`OPT`: [`Command.h#L13-L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L13-L150), [`LuaConstCMD.cpp#L28-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp#L28-L145), [`LuaConstCMDTYPE.cpp#L19-L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L19-L52).
    - Жизненный цикл: [`CommandAI.cpp#L637-L1070`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L637-L1070), [`CommandAI.cpp#L1118-L1591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1118-L1591), [`LuaSyncedCtrl.cpp#L6025-L6300`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6025-L6300), [`LuaUnsyncedCtrl.cpp#L3553-L3628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3553-L3628).
    - Call-in'ы и описания команд: [`LuaHandleSynced.cpp#L575-L649`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L575-L649), [`LuaHandle.cpp#L1363-L1424`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1363-L1424), [`LuaHandle.cpp#L2826-L2877`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2826-L2877), [`LuaHandle.cpp#L3781-L3975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3781-L3975), [`LuaSyncedCtrl.cpp#L7984-L8128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7984-L8128), [`LuaSyncedRead.cpp#L6851-L6915`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6851-L6915), [`LuaUtils.cpp#L970-L983`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L970-L983), [`LuaUtils.cpp#L1595-L1627`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1595-L1627).
    - UI/текстовые команды: [`LuaUICommand.cpp#L21-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUICommand.cpp#L21-L70), [`GuiHandler.cpp#L990-L1006`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L990-L1006), [`LuaUnsyncedRead.cpp#L255-L259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L255-L259), [`LuaUnsyncedRead.cpp#L3869-L3995`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3869-L3995), [`LuaUnsyncedCtrl.cpp#L2893-L3179`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2893-L3179).
    - `WaitCommandsAI`: [`WaitCommandsAI.cpp#L28-L200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/WaitCommandsAI.cpp#L28-L200), [`CommandAI.cpp#L1273-L1275`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1273-L1275).
    - `VERIFIED_SOURCE`: структура команд, цепочка вызовов, API и call-in'ы подтверждены по pinned-исходникам; `PARTIAL`: примеры Lua иллюстративные и в движке не запускались; doc-комментарии `AllowCommand`/`UnitCommand` расходятся с фактическим числом аргументов.

## Связанные материалы

- [index.md](index.md), [support-matrix.md](support-matrix.md).
- [../construction/factories-and-queues.md](../construction/factories-and-queues.md) — очередь фабрики, `newUnitCommands`, множители SHIFT/CTRL.
- [../construction/repair-reclaim-assist.md](../construction/repair-reclaim-assist.md) — строительные команды и `AllowBuilderHoldFire`.
- [../construction/capture.md](../construction/capture.md) — `CMD.CAPTURE` и `AllowUnitTransfer`.
- [../configuration/commands.md](../configuration/commands.md), [../configuration/commands-synced.md](../configuration/commands-synced.md), [../configuration/commands-unsynced.md](../configuration/commands-unsynced.md) — команды движка.
- [../lua-api/index.md](../lua-api/index.md) — полный справочник API.

## Следующий шаг

[Территориальный контроль и зоны влияния →](territory-control.md)
