# Архитектура multiplayer-матча

Страница разбирает, как в Recoil Engine `2026.11.11` устроен сетевой матч изнутри: кто владеет состоянием, как проходит handshake, как сервер задаёт кадровый такт и проверяет синхронизацию. Она нужна разработчику движка или мода, которому важно понимать порядок пакетов и точки, где возникает desync. Ссылки на исходники ведут на pinned-коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Топология и владение состоянием

```mermaid
flowchart TB
  subgraph SS["Start script / lobby metadata"]
    S[script.txt или spring://]
  end
  S --> PG["CPreGame"]
  PG -->|"IsHost=1"| GS["CGameServer<br/>(поток netcode)"]
  PG -->|"IsHost=0"| CC["CClient: CNetProtocol"]
  GS -->|"CLocalConnection"| CC
  GS -->|"UDPListener :HostPort"| U[("UDP-клиенты")]
  U --> C2["CNetProtocol клиента"]
  C2 --> G2["CGame::ClientReadNet()"]
  CC --> G1["CGame::ClientReadNet()"]
  G1 --> SF1["CGame::SimFrame()"]
  G2 --> SF2["CGame::SimFrame()"]
  GS -->|"Broadcast NETMSG_NEWFRAME<br/>+ команды/события"| U
  GS -->|"Broadcast"| CC
```

- И хост, и удалённые клиенты создают `CGameServer`/`CNetProtocol` так, что игра всегда общается с сервером через
  `CConnection`. В локальном случае используется `CLocalConnection` — статическая очередь пакетов в памяти процесса
  ([LocalConnection.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LocalConnection.h#L18)).
- `CPreGame` в конструкторе решает, кем быть: при `isHost=0` вызывает `CNetProtocol::InitClient()` с UDP-соединением,
  иначе `InitLocalClient()` ([PreGame.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L71),
  [NetProtocol.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L52),
  [NetProtocol.cpp:65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L65)).
- Сервер не запускает `CUnitHandler`, `CProjectileHandler`, `CLuaRules` и т.п. В `spring-dedicated` `main()` создаёт
  `ClientSetup`, `GameData`, `CGameSetup`, затем `CGameServer` и ждёт `HasFinished()`
  ([main.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L111)).
- `CGameServer` читает пакеты в собственном потоке `netcode` (`UpdateLoop()`), а клиент разбирает входящую очередь в
  главном потоке в `CGame::ClientReadNet()` ([GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798),
  [NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259)).

## 2. Установка соединения и handshake

### 2.1 Хост / локальный запуск

1. `CPreGame::StartServer()` разбирает start script, загружает архивы карты/мода в VFS, считает SHA-512
   контрольные суммы архивов, создаёт `CGameServer`, затем добавляет локального клиента
   `gameServer->AddLocalClient(...)` ([PreGame.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L277)).
2. `CGameServer::Initialize()` читает конфиг, поднимает `UDPListener` на `clientSetup->hostPort` (если не `onlyLocal`),
   подключает autohost-интерфейс, очищает пароли в тексте setup-скрипта, упаковывает `GameData`, инициализирует
   `players`/`teams`/`skirmishAIs`, запускает поток `UpdateLoop`, генерирует `GameID` и `NETMSG_RANDSEED`
   ([GameServer.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L158)).
3. `AddLocalClient` создаёт `CLocalConnection` и вызывает `BindConnection(..., isLocal=true)`
   ([GameServer.cpp:389](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L389)).

### 2.2 Удалённый клиент

```mermaid
sequenceDiagram
  participant C as CPreGame (клиент)
  participant N as CNetProtocol
  participant U as UDPListener/CGameServer
  participant S as CGameServer
  participant L as CLoadScreen/CGame

  C->>N: InitClient(hostIP, hostPort, name, passwd, version)
  N->>U: NETMSG_ATTEMPTCONNECT (netversion, name, passwd, version, platform, reconnect, netloss)
  U->>S: HandleConnectionAttempts()
  S->>S: BindConnection(): версия, пароль, имя, состояние
  S-->>N: NETMSG_GAMEDATA (zlib setup + SHA512 + seed), затем NETMSG_SETPLAYERNUM
  N-->>C: UpdateClientNet(): GameDataReceived(), создание LoadScreen
  C->>S: NETMSG_CLIENTDATA (сжатые клиентские данные)
  C->>L: LoadScreen/CGame::Load()
  L->>S: NETMSG_PLAYERNAME + NETMSG_PATH_CHECKSUM (после загрузки)
  S->>S: CheckForGameStart() / StartGame()
  S-->>L: NETMSG_STARTPLAYING(countdown), NETMSG_STARTPOS, затем NEWFRAME/KEYFRAME
```

Детали проверки на сервере (`BindConnection`):

- Проверяется согласованность `NETWORK_VERSION` (это major-версия движка:
  `NETWORK_VERSION = atoi(SpringVersion::GetMajor().c_str())`) с полем `netversion` в `ATTEMPTCONNECT`; при
  несовпадении клиент получает отказ ([BaseNetProtocol.h:29](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.h#L29),
  [GameServer.cpp:1915](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1915)).
- Дополнительно сервер запоминает версию первого подключившегося клиента (`refClientVersion`) и отклоняет клиентов с
  другой строкой версии — комментарий в коде объясняет, что одной major-версии недостаточно для maintenance-сборок
  ([GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959)).
- Пароль проверяется через `CheckPlayerPassword()` для нелокальных клиентов; локальный клиент не проверяется
  ([GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959)).
- Новый неизвестный игрок допускается только как зритель при `demoReader != nullptr` или `allowSpecJoin`
  (`AllowSpectatorJoin || onlyLocal`); имя получает префикс `~` ([GameServer.cpp:163](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L163),
  [GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959)).
- После принятия сервер отправляет `NETMSG_GAMEDATA`, `NETMSG_SETPLAYERNUM`, при необходимости
  `NETMSG_CREATE_NEWPLAYER`, `NETMSG_JOIN_TEAM` (через `SendJoinTeam`), `NETMSG_GAME_FRAME_PROGRESS` (если игра уже
  идёт) и затем весь `packetCache` ([GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959)).
- Клиент в `CPreGame::UpdateClientNet()` ожидает `NETMSG_GAMEDATA`, запускает `GameDataReceived()` (в `std::async`),
  при `NETMSG_SETPLAYERNUM` сохраняет свой номер и создаёт `CLoadScreen`; до этого момента сеть продолжает
  обновляться ([PreGame.cpp:344](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L344),
  [PreGame.cpp:562](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L562)).

### 2.3 Загрузка и готовность

`CLoadScreen::Init()` запускает heartbeat-поток `CNetProtocol::UpdateLoop()` («heartbeat», обновление раз в 100 мс),
чтобы сервер не счёл загружающегося клиента таймаутнутым, и при необходимости создаёт поток загрузки игры
(`LoadingMT > 0`). После завершения загрузки `FinishedLoading()` посылает `NETMSG_PLAYERNAME` и
`NETMSG_PATH_CHECKSUM` ([LoadScreen.cpp:89](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L89),
[LoadScreen.cpp:182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L182),
[LoadScreen.cpp:191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L191),
[NetProtocol.cpp:155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L155)).

Состояния участника на сервере (`GameParticipant::State`):
`UNCONNECTED -> CONNECTED -> INGAME -> DISCONNECTING -> DISCONNECTED`
([GameParticipant.h:27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameParticipant.h#L27)).
`CONNECTED` выставляется в `Connected()`, `INGAME` — после получения `NETMSG_PLAYERNAME`.

## 3. PREGAME, INGAME и старт партии

- Пока `gameHasStarted == false`, `CGameServer::Update()` вызывает `CheckForGameStart()`; тот проверяет, что все
  участники (кроме ещё не подключившихся и истёкших по 30-секундному грейсу и игроков из демо) находятся в `INGAME` и
  готовы (не-spectator с активной командой и `IsReadyToStart()`), после чего запускает обратный отсчёт
  `NETMSG_STARTPLAYING(countdown)`; по истечении `GameStartDelay` вызывается `StartGame()`
  ([GameServer.cpp:2216](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2216),
  [GameServer.cpp:2264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2264)).
- `StartGame()`:
  - выставляет `gameHasStarted = true`, `startTime = gameTime`;
  - при `!canReconnect && !allowSpecJoin` очищает `packetCache` и перестаёт принимать новые соединения;
  - отправляет `NETMSG_USER_SPEED` (если нужно), `NETMSG_STARTPOS` для каждой команды и `NETMSG_STARTPLAYING(0)`;
  - при наличии `hostif` уведомляет autohost `SERVER_STARTPLAYING`;
  - вызывает `CreateNewFrame(true, false)` для первого кадра.
  ([GameServer.cpp:2264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2264))
- На клиенте `NETMSG_STARTPLAYING(0)` вызывает `CGame::StartPlaying()`; ненулевой countdown запускает
  `GameSetupDrawer::StartCountdown()` ([NetCommands.cpp:351](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L351),
  [Game.cpp:1716](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1716)).
- До старта сервер рассылает `NETMSG_PLAYERINFO`, `NETMSG_RANDSEED`, `NETMSG_GAMEID` и т.п. `GenerateAndSendGameID()`
  формирует 16-байтовый ID из времени, RNG, CRC setup-скрипта и энтропии; при наличии `GameID=` в скрипте
  используется заданное hex-значение ([GameServer.cpp:2169](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2169)).

## 4. Время, кадры и очередь

- Базовая частота симуляции — `GAME_SPEED = 30` кадров в секунду; `INV_GAME_SPEED = 1/30`
  ([GlobalConstants.h:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52)).
- Сервер продвигает `serverFrameNum` в `CreateNewFrame()` на основе реального времени и `internalSpeed`:
  накапливает `frameTimeLeft`, считает `numNewFrames = ceil(frameTimeLeft)` и рассылает на каждый кадр
  `NETMSG_KEYFRAME(frameNum)` раз в 16 кадров либо `NETMSG_NEWFRAME` в остальных случаях. Дополнительно каждые
  `15 * 5` кадров рассылается `NETMSG_GAME_FRAME_PROGRESS(frameNum)` в обход очереди/кеша.
  ([GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662))
- В не-dedicated хосте `CreateNewFrame()` ограничивает `numNewFrames`, если локальный клиент отстаёт (по
  `lastFrameResponse`), чтобы не убежать вперёд; `LagProtection()` каждые 2 секунды считает CPU/ping игроков и
  подстраивает `internalSpeed` (ориентир 60% CPU для median-режима `SpeedControl=1` или 75% для max-режима),
  ограничивая `[0.1, userSpeedFactor]` (и дополнительный предел для не-dedicated хоста)
  ([GameServer.cpp:910](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L910),
  [GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662)).
- Клиент не вызывает `SimFrame()` на каждый draw-кадр, а «потребляет» очередь кадровых сообщений. `UpdateNumQueuedSimFrames()`
  оценивает размер очереди `NETMSG_NEWFRAME/KEYFRAME`, при `UseNetMessageSmoothingBuffer=true` поддерживает
  сглаженную задержку (несколько кадров), а `UpdateNetMessageProcessingTimeLeft()` начисляет бюджет
  `msgProcTimeLeft` пропорционально реальному времени. `ClientReadNet()` ограничивает время обработки
  `GetNetMessageProcessingTimeLimit()` (баланс sim/draw, `MinSimDrawBalance`, `MinDrawFPS`).
  ([NetCommands.cpp:161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L161),
  [NetCommands.cpp:218](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L218),
  [NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259))
- `NETMSG_KEYFRAME` на клиенте проверяет, что `gs->frameNum == serverFrameNum - 1`, и отправляет свой
  `NETMSG_KEYFRAME(serverFrameNum)` обратно как ответ; оба типа (`KEYFRAME`/`NEWFRAME`) затем вызывают `SimFrame()`
  ([NetCommands.cpp:593](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L593)).
- `CGame::Update()` в synced-секции отправляет `SendClientProcUsage()` (CPU load раз в секунду), затем вызывает
  `ClientReadNet()`; при таймауте соединения — `GameEnd(..., timeout=true)` (см. `GameEndOnConnectionLoss`)
  ([Game.cpp:1187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1187),
  [NetCommands.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L73)).

## 5. Sync checks (сверка детерминизма)

```mermaid
sequenceDiagram
  participant Cl as Клиент
  participant Sv as CGameServer
  Cl->>Cl: SimFrame() (gs->frameNum++)
  Cl->>Cl: CSyncChecker::GetChecksum()
  Cl->>Sv: NETMSG_SYNCRESPONSE(playerNum, frameNum, checksum)
  Sv->>Sv: CheckSync(): сравнить checksum'ы
  alt есть расхождение
    Sv->>Cl: NETMSG_SYSTEMMSG / NETMSG_PAUSE / NETMSG_GAMESTATE_DUMP (при DumpGameStateOnDesync)
  else все совпали
    Sv->>Sv: удалить frameNum из outstandingSyncFrames
  end
```

- При сборке с `SYNCCHECK` (опция CMake по умолчанию `ON`) каждый клиент после `SimFrame()` отправляет серверу
  `NETMSG_SYNCRESPONSE` с 32-битной контрольной суммой `CSyncChecker::GetChecksum()`. Каждые 4096 кадров
  контрольная сумма сбрасывается `CSyncChecker::NewFrame()`, а закрытая сумма сохраняется для Lua
  (`Spring.GetPrevFrameSyncChecksum`) ([NetCommands.cpp:607](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L607),
  [SyncChecker.cpp:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncChecker.cpp#L17)).
- `CGameServer::CheckSync()`:
  - Если на сервере есть локальный клиент (хост), используется **диктатура**: эталон — checksum локального клиента.
  - На dedicated-сервере (`HasLocalClient()==false`) — **демократия**: за эталон берётся checksum, который совпал у
    наибольшего числа игроков.
  - Расхождение фиксируется в `desyncGroups`/`desyncSpecs`; при `DumpGameStateOnDesync` рассылается
    `NETMSG_GAMESTATE_DUMP`, клиенты вызывают `DumpState(...)`; при `SYNCDEBUG` дополнительно запускается
    `CSyncDebugger`. Сообщение о desync ограничивается по частоте (`SYNCCHECK_MSG_TIMEOUT = 400`), а ожидание
    ответов — `SYNCCHECK_TIMEOUT = 300` ([GameServer.cpp:617](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L617),
    [GameServer.cpp:90](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L90)).
  - В сборке без `SYNCCHECK` сервер периодически пишет `NoSyncCheck` ([GameServer.cpp:617](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L617)).
- В демо-режиме `NETMSG_SYNCRESPONSE` дополнительно служит для обнаружения расхождения с записанной демо-партией;
  при `DemoFromDemo`/godmode checksum-пакеты исходного демо подменяются локальными перед повторной записью
  ([NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259),
  [NetCommands.cpp:643](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L643)).

## 6. Команды и состояние

- Команды юнитам не содержат состояния мира: `NETMSG_SELECT` сообщает серверу выбранные ID, `NETMSG_COMMAND` —
  команду (`cmdID`, timeout, options, params). Сервер проверяет, что `playerNum` отправителя совпадает с заявленным, и
  ретранслирует пакет всем (`Broadcast(packet)`); сервер не валидирует семантику команды (это делается в симуляции
  клиентов через `AllowCommand`/`CommandAI`) ([GameServer.cpp:1239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1239),
  [GameServer.cpp:1260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1260)).
- Аналогично ретранслируются AI-команды `NETMSG_AICOMMAND`, `NETMSG_AICOMMAND_TRACKED`, `NETMSG_AICOMMANDS`
  (серверные проверки `ValidateAICommandTeam` контролируют, что игрок имеет право управлять этим AI/командой). Более
  подробно — [protocol.md](protocol.md) и [../engine-internals/commands.md](../engine-internals/commands.md).
- «Диффы состояния» как отдельный механизм по сети не передаются. Единственные близкие вещи:
  - `NETMSG_GAMESTATE_DUMP` — запрос всем клиентам локально сдампить состояние для диагностики desync
    ([NetCommands.cpp:1582](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1582));
  - `NETMSG_MAPDRAW`, `NETMSG_STARTPOS`, `NETMSG_PAUSE`, `NETMSG_SHARE` и т.п. — отдельные синхронные/несинхронные
    события, которые повторяются в симуляции у всех клиентов;
  - `CDemoRecorder` записывает поток пакетов, а не снимки состояния; сохранения (`CregLoadSaveHandler`) —
    отдельный механизм, не используемый для mid-game join (см. [replays.md](replays.md), [../networking/desync.md](../networking/desync.md)).
- Снимок состояния для подключения нового клиента отсутствует: новому зрителю сервер отправляет кэшированные пакеты
  с начала партии (`packetCache`), и клиент «догоняет» симуляцию с кадра 0; `NETMSG_GAME_FRAME_PROGRESS` сообщает
  прогресс загрузки. Это возможно, только если `canReconnect || allowSpecJoin` — иначе `packetCache` очищается на
  старте игры ([GameServer.cpp:579](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L579),
  [GameServer.cpp:2264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2264)).
- Протокол не использует `creg` для сетевых сообщений: пакеты собираются вручную через `RawPacket`/`UnpackPacket`
  (`rts/Net/**` не содержит сериализации `creg`); `creg` применяется для сохранений состояния и сериализации Lua
  state в save-файлах (`rts/System/LoadSave/CregLoadSaveHandler`, `CR_*`-макросы) — `VERIFIED_SOURCE` по
  [CregLoadSaveHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.h)
  и [Game.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp).

## 7. Потоки и блокировки сервера

- Серверный поток создаётся в `Initialize()` как `thread = spring::thread(std::bind(&CGameServer::UpdateLoop, this))`
  ([GameServer.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L158)).
- В `UpdateLoop()` поток получает имя `netcode`, снимает affinity (`SetAffinity(~0)`), в цикле вызывает
  `udpListener->Update(loopSleepTime)`, берёт `gameServerMutex`, затем `ServerReadNet()` и `Update()`; при выходе
  рассылает `NETMSG_QUIT` и делает `Flush()` ([GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798)).
- `ServerReadNet()` сначала обрабатывает новые подключения (`HandleConnectionAttempts`), затем читает пакеты каждого
  `GameParticipant`, разделяя поток на `aiClientLinks` (обычный `MAX_AIS` и loopback-ссылка для «общих» команд игрока),
  и применяет лимиты входящего трафика (`globalConfig.linkIncoming*`); пакеты, кроме `NETMSG_SYNCRESPONSE` и
  `NETMSG_KEYFRAME`, могут быть отброшены при превышении лимитов ([GameServer.cpp:2020](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2020)).
- `CGameServer::CreateNewFrame()` при вызове не из серверного потока (например, при записи видео или из `CGame::Update`)
  берёт `gameServerMutex`, чтобы сериализовать доступ к `serverFrameNum` и рассылке ([GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662)).
- На стороне клиента `CNetProtocol` защищает `serverConnPtr` спинлоком `serverConnMutex` в `Send`, `GetData`, `Update`,
  `Close`; во время загрузки heartbeat-поток вызывает `Update()` каждые 100 мс, а `CLoadScreen` позднее его
  останавливает через `KeepUpdating(false)` и `join()` ([NetProtocol.cpp:129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L129),
  [NetProtocol.cpp:155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L155),
  [LoadScreen.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L73)).

## 8. Ограничения архитектуры

| Ограничение | Следствие | Источник/статус |
|---|---|---|
| Нет репликации состояния и снапшотов | Новый участник должен проиграть всю историю; «прыжок» в середину реплея невозможен; сохранения не используются для mid-game join | `DOCUMENTED` ([netcode-overview.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown)), `VERIFIED_SOURCE` (механизм `packetCache`/`DemoStreamChunkHeader`) |
| Любой desync ломает партию | Нужна строгая детерминированность C++/Lua/FP и `SYNCCHECK` | `VERIFIED_SOURCE` ([SyncChecker.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncChecker.h)) |
| Все клиенты симулируют полное состояние | Возможен maphack; античит на уровне движка невозможен | `DOCUMENTED` ([netcode-overview.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown)), `VERIFIED_SOURCE` ([security.md](security.md)) |
| Высокая латентность сглаживается буфером | Значение «ping» в `/info` и `Spring.GetPlayerInfo` измеряется в sim-кадрах с учётом очереди | `DOCUMENTED` ([netcode-overview.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown)) |

## 9. Типичные ошибки

| Ошибка | Что на самом деле | Где проверить |
|---|---|---|
| Ждать, что сервер пришлёт состояние мира | Сервер ретранслирует вводы и кадровый такт; состояние считают клиенты | §1, §6; [../networking/desync.md](../networking/desync.md) |
| Думать, что `spring-dedicated` симулирует игру | В нём нет `CUnitHandler`/`CLuaRules`; только `CGameServer` | §1; [dedicated-server.md](dedicated-server.md) |
| Считать, что mid-game join использует снапшот состояния | Новый зритель получает `packetCache` с начала партии и догоняет симуляцией | §6; [joining-reconnecting.md](joining-reconnecting.md) |
| Проверять только `netversion` | После первого клиента сервер помнит и сверяет полную строку sync-версии (`refClientVersion`) | §2.2 |
| Искать «диффы состояния» в протоколе | Их нет; есть отдельные синхронные события и `GAMESTATE_DUMP` для диагностики | §5, §6 |
| Считать, что `player 0` — всегда хост | «Хост» — процесс с `CGameServer`; серверные команды разрешены только `players[a].isLocal` | [joining-reconnecting.md](joining-reconnecting.md) |

## Связанные материалы

- [Multiplayer: обзор и проверка матча](index.md)
- [Протокол и сообщения](protocol.md)
- [Подключение, готовность и reconnect](joining-reconnecting.md)
- [Поиск и переподключение: транспорт UDP](../networking/index.md)
- [Детерминизм и отладка desync](../networking/desync.md)
- [Dedicated server, headless и хостинг](dedicated-server.md)

## Следующий шаг

Разберите конкретные сообщения и лимиты протокола: [Протокол и сообщения](protocol.md).
