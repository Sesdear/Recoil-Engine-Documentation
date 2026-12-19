# Модель безопасности и античит

Эта страница объясняет, кому и что доверяет Recoil Engine `2026.11.11` в сетевом матче: клиенту, серверу, лобби и autohost. Вы увидите, какие проверки выполняет сервер, что он принципиально проверить не может, и какие практические меры стоит принять хостингу и разработчику мода. Утверждения сверены с pinned-коммитом `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

> **Главный вывод:** Recoil не предоставляет полноценного античита и конфиденциальности состояния в
> мультиплеере. Клиент считается доверенным исполнителем симуляции; сервер — это relay/координатор с
> ограниченной проверкой пакетов. Модифицированный клиент может видеть всё состояние игры и влиять на
> собственную симуляцию. Ниже — что именно проверяется движком, а что нет.

## 1. Модель доверия

| Участник | Что ему доверено | Последствия | Статус |
|---|---|---|---|
| Клиент-игрок | Выполняет synced C++ и synced Lua (LuaRules/LuaGaia), симулирует всё состояние мира; отправляет команды и `NETMSG_SYNCRESPONSE` | Может менять бинарник/память, выдавать любые команды для своих юнитов, слать поддельные checksum'ы; synced-мод (LuaRules) имеет полный доступ к симуляции | `VERIFIED_SOURCE` ([Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741), [LuaSyncedCtrl.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L125)) |
| Сервер (host/dedicated) | Проверяет отправителя, пароль, версию, права на отдельные действия, ведёт frame clock и sync checks, ретранслирует пакеты | Не симулирует мир и не проверяет семантику команд юнитам; доверяет стартовому составу и Lua-моду | `VERIFIED_SOURCE` ([GameServer.cpp:1067](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1067), [main.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L111)) |
| Лобби/autohost | Генерирует start script, передаёт его движку, управляет запуском/киком/чатом | Компрометация хоста/лобби = контроль над матчем; движок не аутентифицирует autohost, кроме адреса/порта | `VERIFIED_SOURCE` ([AutohostInterface.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/AutohostInterface.h#L15), [GameServer.cpp:397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L397)) |

Игроки не могут «выиграть» через изменение своего истинного состояния и отправку его серверу — сервер не
принимает состояние; но они могут:
- модифицировать локальный рендер/UI и видеть скрытые юниты (maphack);
- на стороне своего клиента исполнять произвольный synced-код (модифицированный мод/бинарник) и менять свои
  вычисления, что приведёт к desync, а не к преимуществу над другими клиентами, **если только** изменение не
  воспроизводится одинаково у всех (например, подмена файлов мода/карты у всех участников);
- эксплуатировать ошибки в недоверенных данных (парсинг пакетов, строк, Lua API), если они есть.

## 2. Что сервер проверяет

| Проверка | Где | Что проверяется | Статус |
|---|---|---|---|
| Версия сети | `HandleConnectionAttempts` | `netversion == NETWORK_VERSION` (major версии) | `VERIFIED_SOURCE` ([GameServer.cpp:1915](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1915)) |
| Версия клиента | `BindConnection` | Строка `version` всех клиентов должна совпадать с первым (`refClientVersion`) | `VERIFIED_SOURCE` ([GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959)) |
| Пароль | `CheckPlayerPassword` | Сравнение с `Password` из start script; для `isLocal` не проверяется | `VERIFIED_SOURCE` ([GameServer.cpp:2921](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2921)) |
| Имя/спектатор | `BindConnection` | Неизвестное имя допускается только если `allowSpecJoin`/demo и получает spectator-слот с префиксом `~`; иначе отказ | `VERIFIED_SOURCE` ([GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959)) |
| Отправитель пакета | `ProcessPacket` | Для большинства сообщений `playerNum` в пакете должен равняться `playerNum` соединения; иначе `WrongPlayer` и drop | `VERIFIED_SOURCE` ([GameServer.cpp:1067](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1067)) |
| Границы ID/команд | обработчики `ProcessPacket`, `UnpackPacket` | Проверка `teams.size()`, `IsValidTeam`, `IsValidAllyTeam`, `IsValidPlayer`, `MAX_AIS` и т.п.; `UnpackPacket` кидает исключение при выходе за границы | `VERIFIED_SOURCE` ([GameServer.cpp:1498](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1498), [UnpackPacket.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UnpackPacket.h#L18)) |
| Права на команды AI | `ValidateAICommandTeam` | AI-команды можно адресовать только своим AI/команде; проверяется `aiTeamID`, `hostPlayer` | `VERIFIED_SOURCE` ([GameServer.cpp:1971](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1971)) |
| Server-only команды | `IsServerCommand` / `commandBlacklist` | `/kick`, `/mute`, `/cheat`, `/godmode`, `/globallos`, `/nocost`, `/forcestart`, `/spec`, `/skip`, `/devlua`, `/editdefs` и др. исполняются только если отправитель `players[a].isLocal`; иначе `CommandNotAllowed` | `VERIFIED_SOURCE` ([GameServer.h:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L141), [GameServer.cpp:1797](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1797)) |
| Права команд/пейзажа | `ProcessPacket` (`TEAM`, `STARTPOS`, `DIRECT_CONTROL`, `MAPDRAW`, `AI_CREATED`, `AI_STATE_CHANGED`, `ALLIANCE`) | Лидерство/альянс/spectator/godmode/cheat проверяются на сервере для этих действий | `VERIFIED_SOURCE` ([GameServer.cpp:1498](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1498), [GameServer.cpp:1210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1210)) |
| Частота/флуд | `ProcessPacket`, `ServerReadNet` | `PING` не чаще 1/20 мс; `MAPDRAW` drop при >25 «быстрых» (<50 мс) подряд; лимиты входящего трафика; `chatMutedFlags` | `VERIFIED_SOURCE` ([GameServer.cpp:1087](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1087), [GameServer.cpp:1437](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1437), [GameServer.cpp:2020](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2020)) |
| Длина сообщений | `ProtocolDef::PacketLength`, `IsValidLength`, `UnpackPacket` | Проверяется размер по таблице; повреждённые/неполные пакеты отбрасываются с логом; после `UnpackPacketException` обработчик продолжает работу | `VERIFIED_SOURCE` ([ProtocolDef.cpp:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/ProtocolDef.cpp#L30), [UDPConnection.cpp:524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L524)) |
| Целостность UDP-пакета | `Packet::GetChecksum` | 8-битная CRC (не криптографическая) | `VERIFIED_SOURCE` ([UDPConnection.cpp:524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L524)) |
| Reconnect-защита | `BindConnection` | Нельзя перехватить активное соединение: требуется истёкший `ReconnectTimeout`, иначе отказ | `VERIFIED_SOURCE` ([GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959)) |

## 3. Что сервер НЕ проверяет (и не может проверить)

1. **Семантику команд юнитам.** `NETMSG_COMMAND` и `NETMSG_SELECT` ретранслируются после проверки только
   `playerNum` и размера пакета; сервер не знает состояния юнитов. Клиенты проверяют `CanControlTeam` и
   `AllowCommand` в `SelectedUnitsAI::GiveCommandNet` и `CCommandAI::GiveCommandReal`
   ([GameServer.cpp:1239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1239),
   [SelectedUnitsAI.cpp:88](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L88), [CommandAI.cpp:818](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L818) — `VERIFIED_SOURCE`).
   Это означает, что модифицированный клиент может отправить «невозможную» команду, но она будет выполнена
   только если её примут все клиенты (и иначе приведёт к desync).
2. **Полноту симуляции.** Сервер не запускает `SimFrame`; он не может проверить, что клиент честно считает
   состояние, и не может откатить/пересчитать спорную ситуацию. `CSyncChecker` проверяет лишь совпадение
   контрольных сумм, а не корректность по отношению к правилам игры.
3. **Скрытую информацию.** Все клиенты симулируют полный мир, включая вражеские юниты за пределами LOS.
   `readAllyTeam`/`readTeam`/`fullRead` в Lua и `spectatingFullView`/LOS-фильтры — это **ограничения
   API/отображения**, а не защита данных в памяти
   ([LuaContextData.h:76](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L76),
   [LuaSyncedRead.cpp:3362](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3362),
   [netcode-overview.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown) — `VERIFIED_SOURCE`/`DOCUMENTED`).
   Mod-разработчики могут ограничить информацию, которую *предоставляет их API* (например, не отдавать
   координаты врага из synced Lua в не-allied read), но клиент всё равно может прочитать память/подменить
   бинарник.
4. **Synced Lua-мод.** `LuaRules`/`LuaGaia` (synced) имеют полный доступ к движковым API создания/удаления
   юнитов, изменения здоровья/ресурсов и т.п. — в `LuaSyncedCtrl` большинство функций не проверяет «FullCtrl»
   или права игрока. Примеры: `Spring.SetGlobalLos` вызывает `losHandler->SetGlobalLOS(...)` без проверки
   `FullCtrl`; `Spring.SetGodMode`, `Spring.SetCheatingEnabled`, `Spring.CreateUnit`, `Spring.DestroyUnit`,
   `Spring.SetUnitHealth`, `Spring.SetTeamResource` и т.д. доступны synced-контексту напрямую
   ([LuaSyncedCtrl.cpp:1037](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1037), [LuaSyncedCtrl.cpp:1055](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1055), [LuaSyncedCtrl.cpp:1329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1329) — `VERIFIED_SOURCE`).
   Безопасность матча зависит от доверия к моду (и к его Lua-коду), а не от движка.
5. **Пароли и транспорт.** `NETMSG_ATTEMPTCONNECT` передаёт пароль открытым текстом по UDP; канал не
   шифруется и не аутентифицируется криптографически (CRC не защищает от подмены/повтора злоумышленником с
   доступом к сети). `StripGameSetupText` убирает `Password` из рассылаемого `GameData`, но не из
   `ATTEMPTCONNECT` ([BaseNetProtocol.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L237), [GameServer.cpp:367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L367) — `VERIFIED_SOURCE`).
6. **Модификацию клиентских файлов/конфигурации.** Клиент может менять `springsettings.cfg` (в т.ч. отключать
   ограничения UI), логи, локальные Lua-виджеты (LuaUI) и т.п. Влияние на симуляцию будет только через
   отправляемые команды/сообщения; но, например, LuaUI может слать заказы (так и делают виджеты), а
   `Spring.SendLuaRulesMsg` передаёт данные в `LuaRules` у всех клиентов — мод должен сам валидировать
   отправителя (`playerID` передаётся в `RecvLuaMsg`).

## 4. `CallAsTeam`, permissions и `fullRead`/`fullCtrl`

`luaContextData` хранит права: `fullCtrl`, `fullRead`, `ctrlTeam`, `readTeam`, `readAllyTeam`, `selectTeam`, `running`, `synced`, `gcCtrl` ([LuaContextData.h:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L31) — `VERIFIED_SOURCE`).

- **Права по умолчанию.** В `CSplitLuaHandle::Init()` synced и unsynced handles получают `fullCtrl=true`, `fullRead=true`, `ctrlTeam/readTeam/readAllyTeam = AllAccessTeam` для LuaRules/LuaGaia (selectTeam — из `GetInitSelectTeam()`: у LuaRules `AllAccessTeam`, у LuaGaia — `GaiaTeamID()`).
  LuaUI создаётся как unsynced (`CLuaHandle("LuaUI", ..., userMode=true, synced=false)`) и получает права через `UpdateTeams()`/`CallAsTeam` ([LuaHandleSynced.cpp:2462](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2462), [LuaRules.cpp:67](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L67), [LuaUI.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73) — `VERIFIED_SOURCE`).
- **`CallAsTeam`.** Глобальная функция `CallAsTeam(teamID|options, func, ...)` (не `Spring.CallAsTeam`; в LuaUI отсутствует) временно меняет `ctrl/read/select` права, вызывает функцию через `lua_pcall` и восстанавливает права даже при ошибке.
  Это **не** повышает права: вызов лишь переключает контекст чтения/управления в пределах уже разрешённых движком возможностей и помогает корректно работать API от лица команды (synced-код и так обычно имеет `AllAccessTeam`). Для unsynced-виджетов ограничения LOS применяются в `LuaSyncedRead`/`LuaUnsyncedRead` при `GetFullRead()==false` ([LuaHandleSynced.cpp:2563](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2563), [LuaSyncedRead.cpp:3362](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3362) — `VERIFIED_SOURCE`).
- **Удалённые глобалы.** Удалённые/опасные глобалы в synced Lua отключены (`dofile`, `loadfile`, `require`, `rawget/rawset`, `collectgarbage` и т.п.), но это защита от случайных ошибок/недетерминизма, а не от вредоносного мода, который может использовать разрешённые `Spring.*` функции ([LuaHandleSynced.cpp:444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L444) — `VERIFIED_SOURCE`).
- **Межскриптовые сообщения.** `Spring.SendLuaRulesMsg`/`SendLuaUIMsg`/`SendLuaGaiaMsg` отправляют `NETMSG_LUAMSG`; сервер пересылает его всем (кроме демо), а клиент вызывает `CLuaHandle::HandleLuaMsg(playerID, script, mode, data)`.
  Мод должен валидировать `playerID` и `data` в `RecvLuaMsg` — движок не ограничивает содержимое ([LuaUnsyncedCtrl.cpp:3834](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834), [LuaHandle.cpp:2517](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2517) — `VERIFIED_SOURCE`).

## 5. Риски `godmode`, `cheat`, `SetGlobalLos`, `GiveMe`/`Give`

- `/cheat` включает `gs->cheatEnabled` (synced state); многие synced-команды помечены `cheatRequired=true` и
  отказывают без читов (`IActionExecutor::ExecuteAction`: проверка `IsCheatRequired() && !gs->cheatEnabled`)
  ([IActionExecutor.h:96](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IActionExecutor.h#L96), [SyncedGameCommands.cpp:41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L41) — `VERIFIED_SOURCE`).
- `/godmode` (`GodModeActionExecutor`, `cheatRequired=true`) выставляет `gs->godMode` биты
  `GODMODE_ATC_BIT`/`GODMODE_ETC_BIT`; `CPlayer::SetControlledTeams()` добавляет все команды в
  `controlledTeams`, `CanISelectTeam`/`SelectedUnitsHandler::GiveCommand` разрешают выбирать/управлять чужими
  юнитами (spectator с godmode тоже может управлять). Это синхронная настройка матча; включение в живой
  соревновательной игре равносильно отказу от ограничений и может привести к desync в реплее
  ([SyncedGameCommands.cpp:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L86), [Player.cpp:47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Players/Player.cpp#L47), [SelectedUnitsHandler.cpp:260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.cpp#L260) — `VERIFIED_SOURCE`).
- `/globallos` и `Spring.SetGlobalLos(allyTeamID, bool)` переключают глобальный LOS для команды/союзников через
  `CLosHandler::SetGlobalLOS`; `/globallos` требует cheat, а synced Lua `SetGlobalLos` — нет (полагается на
  доверие к моду) ([SyncedGameCommands.cpp:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L121), [LuaSyncedCtrl.cpp:1037](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1037) — `VERIFIED_SOURCE`).
- `/give` / `/atm` / `/nospecdraw` и т.п. — synced-команды; часть требует cheat. `/give` меняет ресурсы команды
  отправителя (по `action.GetPlayerID()`), `/atm` — тоже. Сервер исполняет их как `NETMSG_CCOMMAND`, но в
  `ProcessPacket` не проверяет `cheatEnabled` — это делает клиентский `IActionExecutor` в synced-симуляции;
  значит, модифицированный клиент может попытаться послать `/cheat`/`/give` текстом, но команда применяется
  детерминированно у всех клиентов только если она разрешена правилами `IActionExecutor` (и вообще команда
  `cheat` может быть синхронной) ([SyncedGameCommands.cpp:178](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L178), [SyncedGameCommands.cpp:487](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L487) — `VERIFIED_SOURCE`).
- `/desync` (cheatRequired=true) намеренно рассинхронизирует локального игрока для отладки; не используйте на
  продакшн-сервере без ограничения прав ([SyncedGameCommands.cpp:445](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L445) — `VERIFIED_SOURCE`).
- `Spring.SetConfigInt/Float/String` — **только локальные** настройки клиента, не синхронизируются и не влияют
  на сервер; не считайте их средством защиты ([LuaUnsyncedCtrl.cpp:3336](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3336) — `VERIFIED_SOURCE`).

## 6. Практические рекомендации

### Хостинг

1. Запускайте только доверенный мод и карту; проверяйте SHA-512 хэши (логи `[PreGame] map-checksums/mod-checksums`) — движок их сравнивает, но при mismatch лишь логирует предупреждение (`CheckArchive` вызывается в `try/catch`) ([PreGame.cpp:562](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L562) — `VERIFIED_SOURCE`).
2. Для соревновательных матчей используйте `spring-dedicated` с `AllowSpectatorJoin=0` (dedicated default) и `ReconnectTimeout` по политике; задайте пароли игрокам, не публикуйте start script с паролями.
3. Не открывайте `AutohostPort` в интернет без фильтрации: autohost-канал не аутентифицирован, команды от него исполняются как серверные (`PushAction`).
4. Используйте внешний контроль версий/клиента (например, обязательный лаунчер/проверка подписи бинарника), если нужна защита от модифицированных клиентов; внутри движка такой проверки нет.
5. Не полагайтесь на `fullRead=false`/LOS как на защиту от maphack: клиентская симуляция получает полное состояние.

### Разработка мода

- Проверяйте `playerID` и аргументы во всех `RecvLuaMsg`/`RecvFromSynced`/чатовых API, не доверяйте данным от клиента.
- Не используйте synced Lua для «секретных» данных, которые не должны быть видны клиенту: любой synced-код исполняется на всех клиентах.
- Ограничивайте выдачу информации в своих API в зависимости от `Script.GetReadAllyTeam()`/`GetFullRead()`, если хотите затруднить maphack на уровне мода (но это не криптографическая защита).
- Учитывайте, что `/godmode`, `/cheat`, `/globallos`, `/desync` и `Spring.SetGlobalLos`/`SetGodMode` меняют synced-состояние и должны быть запрещены/ограничены в правилах игры для рейтинговых матчей.

## 7. Типичные ошибки

| Ошибка | Последствия | Как правильно |
|---|---|---|
| Полагаться на `fullRead=false`/LOS как на защиту информации | Клиент всё равно симулирует полный мир и может читать память | Ограничения API — только удобство/анти-maphack на уровне мода, не безопасность |
| Считать `SYNCCHECK` античитом | Клиент может подменить бинарник/память и присылать любые checksum'ы | Внешний контроль сборки/лаунчер; см. [../networking/desync.md](../networking/desync.md) |
| Передавать пароли в открытом канале и считать их защищёнными | `ATTEMPTCONNECT` идёт по UDP без шифрования | Не используйте важные пароли; ограничивайте доступ к сети |
| Открывать `AutohostPort` в интернет | Любой может слать команды, исполняемые как серверные | Держите autohost-канал на loopback/защищённой сети |
| Доверять `playerID`/`data` в `RecvLuaMsg` без проверки | Мод может исполнять чужие данные | Валидируйте отправителя и формат |
| Оставлять `/cheat`/`/godmode`/`/globallos` доступными в рейтинговой игре | Меняется synced-состояние, ломаются правила и реплеи | Ограничивайте правами/правилами матча |

## Связанные материалы

- [Multiplayer: обзор и проверка матча](index.md)
- [Архитектура multiplayer-матча](architecture.md)
- [Подключение и переподключение](joining-reconnecting.md)
- [Протокол и сообщения](protocol.md)
- [Детерминизм и отладка desync](../networking/desync.md)
- [Сеть и синхронизация](../networking/index.md)

## Следующий шаг

Изучите, как устроены реплеи и почему они тоже зависят от детерминизма: [Реплеи и сохранения](replays.md).

??? info "Источники и проверка достоверности"

    Все утверждения о коде сверены с исходниками pinned-коммита `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`
    (`VERIFIED_SOURCE`), кроме явно отмеченных `DOCUMENTED` (netcode-overview). Runtime-тесты безопасности (fuzzing
    пакетов, попытки эксплойтов) не проводились; статус таких утверждений — `PARTIAL`/`UNVERIFIED`, если они не
    подтверждены кодом.

    Основные исходники: `rts/Net/GameServer.cpp`, `rts/Net/Protocol/BaseNetProtocol.cpp`,
    `rts/Net/Protocol/NetMessageTypes.h`, `rts/System/Net/UnpackPacket.h`, `rts/System/Net/ProtocolDef.cpp`,
    `rts/System/Net/UDPConnection.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`, `rts/Lua/LuaHandleSynced.cpp`,
    `rts/Lua/LuaContextData.h`, `rts/Lua/LuaUnsyncedCtrl.cpp`, `rts/Game/SyncedGameCommands.cpp`,
    `rts/Game/UnsyncedGameCommands.cpp`, `rts/Game/SelectedUnitsHandler.cpp`, `rts/Game/Players/Player.cpp`,
    `rts/Game/IActionExecutor.h`, `rts/Game/PreGame.cpp`, `doc/site/content/articles/netcode-overview.markdown`.
