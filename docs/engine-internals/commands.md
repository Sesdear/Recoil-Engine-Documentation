# Система команд: `Action`, `Command`, `CCommandQueue`, `CCommandAI`

Страница разбирает две разные системы команд Recoil Engine: текстовые чат/консольные команды (`Action`/`IActionExecutor`) и приказы юнитам (`Command`/`CCommandQueue`/`CCommandAI`), а также их путь через сеть и симуляцию. Она нужна C++-разработчику, который добавляет команду/приказ или разбирается, почему команда не доходит до юнита.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Практическое руководство — [../engine-development/adding-game-command.md](../engine-development/adding-game-command.md).

## 1. Два разных «Command» и один «Action»

| Понятие | Где | Назначение | Статус |
|---|---|---|---|
| `Action` | `rts/Game/Action.h` | Текстовая команда консоли/чата/биндинга: `command`, `extra`, `line`, `rawline`, `boundWith`, `keyChain` | `VERIFIED_SOURCE` ([Action.h:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Action.h#L11)) |
| `Command` | `rts/Sim/Units/CommandAI/Command.h` | Приказ юниту: `id[2]` (int), `timeOut`, `options`, `params[8]`, `tag`, `pageIndex`, `numParams`; отрицательные ID — build options (`-x` = unit def x) | `VERIFIED_SOURCE` ([Command.h:150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L150)) |
| `CommandMessage` | `rts/Game/CommandMessage.*` | Упаковка `Action` в `NETMSG_CCOMMAND` (чат-команды/серверные команды) | `VERIFIED_SOURCE` ([CommandMessage.h:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/CommandMessage.h#L16)) |
| `RawCommand` | `Command.h:124` | C-совместимое представление `Command` для AI-интерфейсов | `VERIFIED_SOURCE` ([Command.h:124](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L124)) |

??? note "Константы и опции `Command` (C++)"
    - `CMD_STOP=0`, `CMD_INSERT=1`, `CMD_REMOVE=2`, `CMD_WAIT=5`, `CMD_MOVE=10`, `CMD_PATROL=15`, `CMD_FIGHT=16`, `CMD_ATTACK=20`, `CMD_AREA_ATTACK=21`, `CMD_GUARD=25`, `CMD_REPAIR=40`, `CMD_FIRE_STATE=45`, `CMD_MOVE_STATE=50`, `CMD_SELFD=65`, `CMD_LOAD_UNITS=75`, `CMD_UNLOAD_UNITS=80`, `CMD_ONOFF=85`, `CMD_RECLAIM=90`, `CMD_CLOAK=95`, `CMD_STOCKPILE=100`, `CMD_MANUALFIRE=105`, `CMD_RESTORE=110`, `CMD_REPEAT=115`, `CMD_TRAJECTORY=120`, `CMD_RESURRECT=125`, `CMD_CAPTURE=130`, `CMD_AUTOREPAIRLEVEL=135`, `CMD_IDLEMODE=145`, `CMD_FAILED=150` и др.
      ([Command.h:12](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L12) — `VERIFIED_SOURCE`).
    - Биты опций: `META_KEY=1<<2`, `INTERNAL_ORDER=1<<3`, `RIGHT_MOUSE_KEY=1<<4`, `SHIFT_KEY=1<<5`, `CONTROL_KEY=1<<6`, `ALT_KEY=1<<7`; комментарий предупреждает, что `SHIFT_KEY` на деле означает «в очередь», `ALT_KEY` — «заменить очередь» и т.д. ([Command.h:104](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L104) — `VERIFIED_SOURCE`).
    - `MAX_COMMAND_PARAMS = 8` — максимум inline-параметров (в `Command` есть `params[8]`), большие команды могут использовать пул параметров (`CommandParamsPool.hpp`) ([Command.h:146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L146) — `VERIFIED_SOURCE`).
    - `CCommandQueue` — обёртка над `std::deque<Command>` с `tagCounter` (`maxTagValue = 1<<24`, циклический тег `1..maxTagValue-1`) и типами `CommandQueueType`, `NewUnitQueueType`, `BuildQueueType` ([CommandQueue.h:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandQueue.h#L10) — `VERIFIED_SOURCE`).

## 2. Текстовые команды (`/command`)

### 2.1 Путь ввода

```mermaid
sequenceDiagram
  participant U as Пользователь/консоль/чат
  participant CG as CGame::ProcessCommandText / ProcessAction
  participant UGC as UnsyncedGameCommands
  participant NET as CNetProtocol → CGameServer
  participant CL as CGame::ClientReadNet (у всех)
  participant SGC as SyncedGameCommands

  U->>CG: "text" или "/команда аргументы"
  CG->>CG: ProcessAction(Action)
  CG->>UGC: ActionPressed(action, isRepeat)
  alt unsynced executor найден
    UGC-->>CG: выполнить локально
  else CGameServer::IsServerCommand
    CG->>NET: CommandMessage (NETMSG_CCOMMAND)
    NET->>NET: сервер: server command от локального хоста → PushAction; иначе CommandNotAllowed
  else
    CG->>CG: gameCommandConsole.ExecuteAction(action)
  end
  Note over NET,CL: для NETMSG_CCOMMAND сервер решает: Broadcast или отказ
  CL->>SGC: ActionReceived(action, playerID)
  SGC->>SGC: найти ISyncedActionExecutor → ExecuteAction(SyncedAction)
```

- `CGame::ProcessCommandText(command)`: если строка начинается с `/` и не `//`, отрезает `/` и вызывает
  `ProcessAction(Action(...), false)` ([Game.cpp:2199](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2199) — `VERIFIED_SOURCE`).
- `CGame::ProcessAction(action, isRepeat)`:
  1. `ActionPressed(action, isRepeat)`:
     - `unsyncedGameCommands->ActionPressed(action, isRepeat)` — ищет `IUnsyncedActionExecutor` по имени
       (case-insensitive), выполняет `ExecuteAction(UnsyncedAction(action, isRepeat))`;
     - если `CGameServer::IsServerCommand(action.command)` (binary search по `commandBlacklist`) — отправляет
       `CommandMessage(action, gu->myPlayerNum)` через `clientNet->Send(pckt.Pack())`;
     - иначе `gameCommandConsole.ExecuteAction(action)` — старые/встроенные команды консоли;
  2. если не обработано — `luaUI->GotChatMsg(action.rawline, false)` и `luaMenu->GotChatMsg(...)`.
  ([Game.cpp:2213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2213), [Game.cpp:2247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2247) — `VERIFIED_SOURCE`).
- `CGame::ActionReceived(action, playerID)` (вызывается при получении `NETMSG_CCOMMAND`):
  - `syncedGameCommands->GetActionExecutor(action.command)`; если найден — `ExecuteAction(SyncedAction(action,
    playerID))`;
  - иначе, если `!gs->PreSimFrame()`, `eventHandler.SyncedActionFallback(action.rawline, playerID)` (Lua
    synced can register fallback через `Script.AddActionFallback`).
  ([Game.cpp:2230](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2230) — `VERIFIED_SOURCE`).

### 2.2 Серверная обработка `NETMSG_CCOMMAND`

`CGameServer::ProcessPacket` ([GameServer.cpp:1797](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1797) — `VERIFIED_SOURCE`):
- разбирает `CommandMessage` (проверяет, что `playerID == отправитель`);
- `serverCommand = IsServerCommand(msg.GetAction().command)`;
  - если `serverCommand && players[a].isLocal` — `PushAction(action, false)` (сервер исполняет локально:
    `kick`, `mute`, `forcestart`, `cheat`, `godmode`, ...);
  - если `!serverCommand` — `Broadcast(packet)` (все клиенты исполнят synced-команду через `ActionReceived`);
  - если `serverCommand` от не-локального — `CommandNotAllowed`.
- `PushAction()` в `CGameServer` разбирает команды по `hashString`: `kick`, `kickbynum`, `mute`, `mutebynum`,
  `aictrl`, `aictrlbynum`, `spec`, `specbynum`, `nopause`, `nohelp`, `nospecdraw`, `setmaxspeed`, `setminspeed`,
  `forcestart`, `skip`, `cheat`, `singlestep`, `adduser`, `kill`, `pause` и др.
  ([GameServer.cpp:2358](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2358) — `VERIFIED_SOURCE`).
- `commandBlacklist` (26 строк) включает `"kick","kickbynum","mute","mutebynum","aictrl","aictrlbynum",
  "setminspeed","setmaxspeed","nopause","nohelp","cheat","desync","godmode","globallos","nocost","forcestart",
  "nospectatorchat","nospecdraw","skip","reloadcob","reloadcegs","devlua","editdefs","singlestep","spec","specbynum"`
  ([GameServer.cpp:115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L115) — `VERIFIED_SOURCE`).

### 2.3 `IActionExecutor` / `SyncedActionExecutor` / `UnsyncedActionExecutor`

- `IActionExecutor<action_t, synced_v>` хранит `command`, `description`, `cheatRequired`, `arguments`; метод
  `ExecuteAction` проверяет `IsCheatRequired() && !gs->cheatEnabled` и вызывает `Execute(action)`.
  ([IActionExecutor.h:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IActionExecutor.h#L35) — `VERIFIED_SOURCE`).
- `ISyncedActionExecutor`/`SyncedAction` (с `playerID`) — команды, исполняемые в synced-симуляции у всех
  клиентов; регистрируются в `SyncedGameCommands::AddDefaultActionExecutors()` (сейчас: `Cheat`, `NoHelp`,
  `NoSpecDraw`, `GodMode`, `GlobalLOS`, `NoCost`, `Give`, `Destroy`, `Remove`, `NoSpectatorChat`, `ReloadCob`,
  `ReloadCegs`, `DevLua`, `EditDefs`, `LuaRules`, `LuaGaia`, `Desync`, `Atm`, `Take` (если `modInfo.allowTake`),
  `Skip`) ([SyncedGameCommands.cpp:580](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L580) — `VERIFIED_SOURCE`).
- `IUnsyncedActionExecutor`/`UnsyncedAction` (с `repeat`) — локальные команды (UI/камера/настройки/chаt/`Say`,
  `/spectator`, `/specfullview`, `/luagc`, `/pause`, `/debug`, `/dumpstate`, `/set`, `/team`, `/aicontrol` и др.)
  ([UnsyncedGameCommands.cpp:4067](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L4067) — `VERIFIED_SOURCE`).
- `IGameCommands<TActionExecutor>` хранит `spring::unsynced_map<std::string, TActionExecutor*>` (ключ в нижнем
  регистре), пул памяти `actionExecutorMem[1<<16]` через `AllocActionExecutor<T>`, `GetActionExecutor`,
  `JsonOutput()` для `--list-*-commands` ([IGameCommands.h:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IGameCommands.h#L121), [IGameCommands.h:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IGameCommands.h#L137) — `VERIFIED_SOURCE`).
- `SyncedGameCommands::CreateInstance`/`UnsyncedGameCommands::CreateInstance` вызываются в `CGame` конструкторе,
  `AddDefaultActionExecutors` — в `CGame::LoadInterface` (и при `--list-*-commands` в `SpringApp::ParseCmdLine`).

## 3. Команды юнитам: сеть и симуляция

### 3.1 Отправка (клиент)

- UI/SelectedUnitsHandler формирует `Command` (ID, опции, параметры), `CSelectedUnitsHandler::SendCommand(c)`:
  - сначала `SendSelect()` — если `selectionChanged`, отправляет `NETMSG_SELECT(gu->myPlayerNum,
    selectedUnitIDs)`;
  - затем `clientNet->Send(CBaseNetProtocol::Get().SendCommand(gu->myPlayerNum, c.GetID(), c.GetTimeOut(),
    c.GetOpts(), c.GetNumParams(), c.GetParams()))`.
  ([SelectedUnitsHandler.cpp:1010](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.cpp#L1010) — `VERIFIED_SOURCE`).
- `CSelectedUnitsHandler::GiveCommand(c, fromUser)` проверяет `gu->spectating && gs->godMode == 0` (spectator без
  godmode не может командовать), обрабатывает групповые/ожидающие команды (`CMD_GROUPCLEAR`, `CMD_GROUPSELECT`,
  `CMD_GROUPADD`, `CMD_TIMEWAIT`/`DEATHWAIT`/`SQUADWAIT`/`GATHERWAIT` → `waitCommandsAI`) и вызывает `SendCommand(c)`
  ([SelectedUnitsHandler.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.cpp#L171) — `VERIFIED_SOURCE`).
- Массовые команды из LuaUnsyncedCtrl (`Spring.GiveOrderToUnit` и т.п.) отправляются `NETMSG_AICOMMAND(S)` /
  `NETMSG_AICOMMAND_TRACKED` через `CSelectedUnitsHandler::SendCommandsToUnits(unitIDs, commands, pairwise)`
  ([SelectedUnitsHandler.cpp:1034](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.cpp#L1034) — `VERIFIED_SOURCE`).

### 3.2 Сервер

- `NETMSG_SELECT`/`NETMSG_COMMAND`: проверка `playerNum == a`, затем `Broadcast(packet)` (все клиенты получают
  команду с тем же `playerNum`); `NETMSG_AICOMMAND*`: проверка `ValidateAICommandTeam`, `noHelperAIs` и
  `Broadcast(packet)`, если `!noHelperAIs && !demoReader` ([GameServer.cpp:1239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1239), [GameServer.cpp:1281](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1281) — `VERIFIED_SOURCE`).
- Сервер не проверяет `CanControlTeam` для обычных команд — это делают клиенты при `NetOrder`/`GiveCommandNet`.

### 3.3 Исполнение (все клиенты, synced)

- `ClientReadNet` разбирает `NETMSG_COMMAND` в `Command c`, вызывает `selectedUnitsHandler.NetOrder(c,
  playerNum)` (`NetCommands.cpp:679`).
- `NetOrder` → `selectedUnitsAI.GiveCommandNet(c, playerNum)` → для каждого юнита
  `unit->commandAI->GiveCommand(c, playerNum, true, false)` (`SelectedUnitsHandler.cpp:725`).
- `CCommandAI::GiveCommand(const Command&, int playerNum, bool fromSynced, bool fromLua)` →
  `GiveCommandReal(c, fromSynced)` (виртуальный) ([CommandAI.cpp:818](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L818) — `VERIFIED_SOURCE`).
- В `GiveCommandReal` проверяются `AllowedCommand(c, fromSynced)`, `eventHandler.AllowCommand(unit, c, playerNum,
  fromSynced, fromLua)`, обрабатываются `CMD_INSERT`/`CMD_REMOVE`/состояния (`fireState`, `moveState`, ...),
  команда помещается в `commandQue` (или сразу выполняется); `FinishCommand()`/`SlowUpdate()` продвигают очередь.
  `SlowUpdate()` вызывается в `CUnit::SlowUpdate()` (раз в 15 кадров, см. [simulation-loop.md](simulation-loop.md)),
  а `FinishCommand()` может быть вызван при завершении команды/смерти цели/изменении очереди.
  ([CommandAI.cpp:834](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L834), [CommandAI.cpp:1544](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1544) — `VERIFIED_SOURCE`).
- `CCommandAI::AllowedCommand` проверяет `fromSynced`/ресурсы/ограничения (в подклассах); `AllowCommand` Lua
  call-in может отменить команду (control-событие).

## 4. Очередь и подклассы `CCommandAI`

- Иерархия: `CCommandAI : CObject` → `CMobileCAI`, `CBuilderCAI`, `CFactoryCAI`, `CAirCAI` (см.
  [class-hierarchy.md](class-hierarchy.md) и `rts/Sim/Units/CommandAI/*.h`).
- `CCommandAI` хранит `CCommandQueue commandQue`, `std::vector<const SCommandDescription*> possibleCommands`,
  `orderTarget`, `inCommand`, `lastFinishCommand`, `finishCommandBudget` (защита от рекурсивного
  `FinishCommand`→`SlowUpdate`), `nonQueingCommands`.
- `CBuilderCAI`/`CFactoryCAI` имеют дополнительные очереди (`NewUnitQueue`, build queue), а `CBuilderCAI`
  обрабатывает команды строительства/ремонта/реклама/захвата; `CFactoryCAI` — производство юнитов; `CAirCAI` —
  воздушные юниты; `CMobileCAI` — наземные/обычные.
- Команды с отрицательным `id` — build options (строительство юнита по `UnitDefID` = `-id`); `HandleBuildOption*`
  в `CCommandAI` преобразует их в `CMD_INSERT`/build-команды.
- `WaitCommandsAI` (`rts/Game/WaitCommandsAI.*`) обрабатывает `CMD_TIMEWAIT`/`CMD_DEATHWAIT`/`CMD_SQUADWAIT`/
  `CMD_GATHERWAIT` (ожидания, которые не хранятся в `CCommandAI` как обычные приказы); обновляется в начале
  `SimFrame` (unsynced-часть) и в `SelectedUnitsAI`.

## 5. Ограничения и типичные ошибки

| Проблема | Причина | Источник |
|---|---|---|
| Команда не выполняется | `CPlayer::CanControlTeam` ложно (spectator без godmode), юнит не выбран/нет `netSelected` | `SelectedUnitsAI.cpp:88`, `SelectedUnitsHandler.cpp:171` |
| `WrongPlayer` на сервере | Клиент подставил чужой `playerNum` в `NETMSG_COMMAND`/`SELECT` | `GameServer.cpp:1239` |
| `CommandNotAllowed` | Попытка выполнить server-only команду не с локального хоста | `GameServer.cpp:1797`, `GameServer.h:141` |
| Синхронная команда не сработала | Выполняется только в `ActionReceived` (после `NETMSG_CCOMMAND` через сервер), а не в `ActionPressed`; либо требуется `cheatEnabled` | `Game.cpp:2230`, `IActionExecutor.h:96` |
| Расхождение после изменения `GiveCommandReal`/`FinishCommand` | Изменён порядок synced-операций/вызовов Lua → desync | [../networking/desync.md](../networking/desync.md) |
| Отрицательный ID команды не является build option | Отрицательный ID трактуется как build option (`-x` → `UnitDef` x); проверяйте знак и `IsValidUnitDefID` | `Command.h:12`, `LuaSyncedCtrl.cpp:1871` |

Дополнительно о действиях/командах см. [../configuration/commands.md](../configuration/commands.md) и
[../units/commands.md](../units/commands.md).

## 6. Связанные материалы

- [../engine-development/adding-game-command.md](../engine-development/adding-game-command.md) — как добавить новую чат-команду.
- [../configuration/commands.md](../configuration/commands.md) — справочник команд `/...`.
- [../units/commands.md](../units/commands.md) — пользовательские приказы юнитам.
- [simulation-loop.md](simulation-loop.md) — где обрабатываются сетевые команды и `CCommandAI`.
- [class-hierarchy.md](class-hierarchy.md) — иерархия `CCommandAI`/`CCommandQueue`.
- [../multiplayer/security.md](../multiplayer/security.md) — валидация `playerNum` и серверных команд.

## Следующий шаг

[Изучить юниты и объекты мира →](units-and-objects.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Game/Action.{h,cpp}`, `rts/Game/CommandMessage.{h,cpp}`, `rts/Game/IActionExecutor.h`, `rts/Game/SyncedActionExecutor.h`, `rts/Game/UnsyncedActionExecutor.h`, `rts/Game/IGameCommands.h`, `rts/Game/SyncedGameCommands.cpp`, `rts/Game/UnsyncedGameCommands.cpp`, `rts/Sim/Units/CommandAI/{Command.h,CommandQueue.h,CommandAI.h,CommandAI.cpp}`, `rts/Game/SelectedUnitsHandler.cpp`, `rts/Game/SelectedUnitsAI.cpp`, `rts/Net/NetCommands.cpp`, `rts/Net/GameServer.cpp`, `rts/Game/WaitCommandsAI.*`.

    Ключевые ссылки: [Action.h:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Action.h#L11), [Command.h:150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L150), [Command.h:124](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L124), [CommandMessage.h:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/CommandMessage.h#L16), [Game.cpp:2199](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2199), [Game.cpp:2213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2213), [Game.cpp:2230](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2230), [Game.cpp:2247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2247), [GameServer.cpp:1797](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1797), [GameServer.cpp:2358](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2358), [GameServer.cpp:115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L115), [IActionExecutor.h:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IActionExecutor.h#L35), [IGameCommands.h:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IGameCommands.h#L121), [IGameCommands.h:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IGameCommands.h#L137), [SyncedGameCommands.cpp:580](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L580), [UnsyncedGameCommands.cpp:4067](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L4067), [SelectedUnitsHandler.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.cpp#L171), [SelectedUnitsHandler.cpp:725](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.cpp#L725), [SelectedUnitsHandler.cpp:1010](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.cpp#L1010), [SelectedUnitsHandler.cpp:1034](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.cpp#L1034), [SelectedUnitsAI.cpp:88](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L88), [CommandAI.cpp:818](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L818), [CommandAI.cpp:834](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L834), [CommandAI.cpp:1544](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1544), [CommandAI.h:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.h#L19), [GameServer.h:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L141), [LuaSyncedCtrl.cpp:1871](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1871).

    Статус: пути команд/приказов и таблицы — `VERIFIED_SOURCE`; сборка/запуск не выполнялись. Уточнена формулировка в диаграмме `NETMSG_CCOMMAND`: сервер выполняет server-команду только от локального игрока (`PushAction`), иначе отвечает `CommandNotAllowed`; обычные synced-команды broadcast'ятся.
