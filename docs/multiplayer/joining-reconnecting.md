# Подключение, готовность, spectators и переподключение

Страница описывает жизненный цикл участника сетевого матча Recoil Engine `2026.11.11`: от пакета `ATTEMPTCONNECT` и проверки пароля/версии до готовности, старта, переподключения и режима наблюдателя. Она нужна, если клиент не подключается, «зависает» на загрузке, не может переподключиться или нужно понять права spectator. Все утверждения сверены с pinned-коммитом `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Идентичность игрока и состав участников

Состав участников задаётся в start script:

- секции `[PLAYER0] .. [PLAYERn]`, `[TEAMn]`, `[ALLYTEAMn]`, `[AI0]..`;
- `CGameSetup::Init()` читает их и убирает «дыры» в нумерации (`RemapPlayers/Teams/Allyteams`);
- результат сохраняется в `playerStartingData`, `teamStartingData`, `allyStartingData`, `skirmishAIStartingData` ([GameSetup.cpp:557](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L557), [GameSetup.cpp:321](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L321) — `VERIFIED_SOURCE`).
- `CGameServer::Initialize()` копирует стартовые данные в `players` (`GameParticipant`), `teams` (`GameTeam`) и `skirmishAIs`; `players.size()` ограничен `MAX_PLAYERS = 251`, AIs — `MAX_AIS = 255` ([GameServer.cpp:219](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L219), [GlobalConstants.h:87](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L87) — `VERIFIED_SOURCE`).
- Игрок различается по `Name=` (чистое имя без пробелов после `SanityCheck`: пробелы заменяются на `_`, [ClientSetup.cpp:33](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L33)) и паролю `Password=`; `MyPasswd` клиента передаётся в `NETMSG_ATTEMPTCONNECT` в открытом виде (см. [security.md](security.md)).
- `Player 0` не имеет особого сетевого статуса хоста; «хост» — это процесс, в котором запущен `CGameServer` (и, возможно, локальный клиент). Фраза в `start-script-format` «player 0 is the host only if IsHost is not set» относится к историческому соглашению, но в текущем коде ростер и `IsHost` разделены; серверные команды разрешены только `players[a].isLocal` (локальному клиенту).

## 2. Поток подключения (join flow)

```mermaid
sequenceDiagram
  participant C as CPreGame (клиент)
  participant S as CGameServer
  participant P as players[]
  participant O as Остальные клиенты

  C->>S: UDP: ATTEMPTCONNECT(netversion, name, passwd, version, platform, reconnect=0, netloss)
  S->>S: HandleConnectionAttempts(): UnpackPacket, netversion==NETWORK_VERSION?
  S->>S: BindConnection(): canReconnect |= link.CanReconnect()
  S->>S: refClientVersion = версия первого клиента
  S->>S: найти участника по name
  alt имя не найдено и allowSpecJoin/demo
    S->>S: AddAdditionalUser(name="~"+name, spectator=true, team=0)
  end
  S->>S: CheckPlayerPassword() (кроме isLocal)
  alt ошибка
    S-->>C: QUIT("Connection rejected: ...") (или REJECT_CONNECT для лимита адреса)
  else успех
    S->>P: Connected(link) / SendData(GAMEDATA, SETPLAYERNUM)
    S->>O: CREATE_NEWPLAYER (если midgame join)
    S->>O: JOIN_TEAM (если не spectator)
    S-->>C: GAME_FRAME_PROGRESS + packetCache (если игра уже идёт)
    C->>C: GameDataReceived() → загрузка → CLoadScreen
    C->>S: PLAYERNAME (state=INGAME)
    C->>S: PATH_CHECKSUM
    C->>S: CLIENTDATA (сразу после SETPLAYERNUM)
  end
```

Детали:

1. **Первый контакт**. Пока идёт `CPreGame::UpdateClientNet()`, `CNetProtocol::InitClient()` уже отправил
   `ATTEMPTCONNECT` (`netversion`, `name`, `passwd`, `version`, `platform`, `netloss`) через `UDPConnection`;
   соединение изначально `muted`, но при `InitClient()` вызывается `Unmute()`, затем `Flush(true)`
   ([NetProtocol.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L52),
   [BaseNetProtocol.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L237) — `VERIFIED_SOURCE`).
2. **Приём на сервере**. `UDPListener::Update()` создаёт `UDPConnection` для нового endpoint только если пришёл
   валидный начальный chunk (`lastContinuous == -1`, `nakType == 0`, `chunkNumber == 0`), затем
   `ServerReadNet()` → `HandleConnectionAttempts()` читает `ATTEMPTCONNECT`, проверяет длину ≥3, ID, минимальный
   формат и `netversion == NETWORK_VERSION`
   ([UDPListener.cpp:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPListener.cpp#L121), [GameServer.cpp:1895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1895) — `VERIFIED_SOURCE`).
3. **Ограничение отказов**. При ошибке разбора сервер отправляет `NETMSG_REJECT_CONNECT` не более 5 раз на IP
   (счётчик `rejectedConnections`), затем молча дропает; `BindConnection` при отказе отправляет
   `NETMSG_QUIT("Connection rejected: ...")` (для non-reconnect соединение `Unmute()` вызывается перед отправкой)
   ([GameServer.cpp:1952](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1952), [GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959) — `VERIFIED_SOURCE`).
4. **Поиск/добавление участника**. `BindConnection()` ищет `players[i].name == clientName`.
   - Если запись найдена и это повторное подключение к уже активному/отключившемуся слоту — проверяются
     `canReconnect`, таймаут старого соединения и флаг `reconnect` (см. §4).
   - Если не найдена и `newPlayerNumber >= players.size()` — допускается только при `demoReader != nullptr ||
     allowSpecJoin`: имя получает префикс `~` (кроме demo), создаётся новый `GameParticipant` через
     `AddAdditionalUser(name, passwd)` с параметрами по умолчанию `spectator=true, team=0`, `isMidgameJoin=true`;
     остальным рассылается `NETMSG_CREATE_NEWPLAYER`.
   - Если не найдена и `allowSpecJoin == false` (по умолчанию для `spring-dedicated`) — отказ
     `"User name not authorized to connect"`.
   ([GameServer.cpp:2933](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2933), [GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959) — `VERIFIED_SOURCE`; `AllowSpectatorJoin` default/dedicatedValue — [GameServer.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L73)).
5. **Пароль**. Для `!isLocal` вызывается `CheckPlayerPassword(newPlayerNumber, passwd)`; пароль хранится в
   `PlayerBase` custom values (ключ `"password"`), `StripGameSetupText` удаляет `Password` из рассылаемого
   `GameData` ([GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959), [GameServer.cpp:367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L367) — `VERIFIED_SOURCE`).
6. **Проверка версии**. Первый подключившийся задаёт `refClientVersion`; все последующие должны иметь ту же
   строку `clientVersion`, иначе отказ `"client version '...' mismatch..."`. `NETWORK_VERSION` проверяется в
   `HandleConnectionAttempts()` до `BindConnection` ([GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959), [GameServer.cpp:1915](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1915) — `VERIFIED_SOURCE`).
7. **Данные для входа**. После `Connected()` сервер посылает `GameData` (`start script` после
   `StripGameSetupText`, две SHA-512 суммы, seed) и `SetPlayerNum`; если клиент — не spectator и его команда
   неактивна, активирует команду и рассылает `SendJoinTeam`. Далее при уже идущей игре посылает
   `NETMSG_GAME_FRAME_PROGRESS(serverFrameNum)` и копии всех пакетов `packetCache`
   ([GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959), [GameServer.cpp:579](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L579) — `VERIFIED_SOURCE`).
8. **Клиентская сторона**. `CPreGame::UpdateClientNet()` принимает `GAMEDATA`, асинхронно запускает
   `GameDataReceived()` (проверка скрипта, SHA-512 карты/мода, создание клиентского `CDemoRecorder`), затем при
   `SETPLAYERNUM` выставляет `gu->SetMyPlayer`, шлёт `NETMSG_CLIENTDATA(ClientData::GetCompressed())` и создаёт
   `CLoadScreen` ([PreGame.cpp:344](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L344), [PreGame.cpp:562](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L562) — `VERIFIED_SOURCE`).
9. **Готовность**. После загрузки `FinishedLoading()` шлёт `NETMSG_PLAYERNAME` и `NETMSG_PATH_CHECKSUM`
   ([LoadScreen.cpp:182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L182),
   [LoadScreen.cpp:191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L191)).
   Сервер в `ProcessPacket(NETMSG_PLAYERNAME)` выставляет `myState = INGAME`, рассылает имя и уведомляет
   autohost ([GameServer.cpp:1144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1144),
   [GameServer.cpp:1154](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1154)).
   Клиент при получении `NETMSG_PLAYERNAME` вызывает `SetReadyToStart(startPosType != StartPos_ChooseInGame)`
   ([NetCommands.cpp:451](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L451),
   [NetCommands.cpp:465](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L465));
   при `NETMSG_STARTPOS` готовность пересчитывается как `rdyState != PLAYER_RDYSTATE_UPDATED`
   ([NetCommands.cpp:502](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L502),
   [NetCommands.cpp:528](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L528) — `VERIFIED_SOURCE`).

## 3. Ready-check и старт

`CGameServer::CheckForGameStart()`:

- считает игру готовой, если все участники (кроме `isFromDemo`) в состоянии ≥ `INGAME`, а не-spectator игроки
  активных команд имеют `IsReadyToStart()`. Участники, оставшиеся `UNCONNECTED` спустя 30 секунд после старта
  сервера, игнорируются (автостарт, когда все реально подключившиеся готовы). При `demoReader != nullptr` проверка
  готовности игроков не блокирует старт;
- при `allReady && anyReady` (или `forced`) фиксирует `readyTime` и рассылает `NETMSG_STARTPLAYING(countdownMs)`
  (минимум 1 мс), затем по истечении `GameStartDelay` (`GAME\GameStartDelay`, default 4 с) вызывает `StartGame()`.
  ([GameServer.cpp:2216](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2216), [GameSetup.cpp:631](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L631) — `VERIFIED_SOURCE`.)
- Принудительный старт: команда `/forcestart` входит в `commandBlacklist` и обрабатывается серверным
  `PushAction()` — если игра ещё не началась (`!gameHasStarted`), вызывается `CheckForGameStart(true)`
  ([GameServer.cpp:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L121),
  [GameServer.cpp:2530](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2530) — `VERIFIED_SOURCE`).
  В `ProcessPacket(NETMSG_STARTPLAYING)` сервер также вызывает `CheckForGameStart(true)`, но только при
  `players[a].isLocal && gameHasStarted` (буквально как в коде) ([GameServer.cpp:1493](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1493) — `VERIFIED_SOURCE`).
  На клиенте `NETMSG_STARTPLAYING(timeToStart)` с `timeToStart > 0` запускает `GameSetupDrawer::StartCountdown`,
  а `0` — `StartPlaying()` ([NetCommands.cpp:351](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L351) — `VERIFIED_SOURCE`).

## 4. Переподключение (reconnect) и mid-game join

**Reconnect есть**, но только для UDP-соединения и при `ReconnectTimeout > 0` (default 15 с). Алгоритм:

1. Клиент после потери связи: `CGame::Update()` вызывает `clientNet->NeedsReconnect()` → `AttemptReconnect()`.
   `AttemptReconnect()` создаёт временный `UDPConnection` из текущего (копирует адрес/сокет), шлёт
   `ATTEMPTCONNECT(..., reconnect=true)` и `Flush(true)`. `NeedsReconnect()` наращивает `reconnectTime`, пока
   не истечёт таймаут, и возвращает `true` периодически ([NetProtocol.cpp:74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L74),
   [UDPConnection.cpp:786](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L786) — `VERIFIED_SOURCE`).
2. На сервере `BindConnection(..., reconnect=true)`:
   - имя ищется в `players`; если участник не найден или его ссылка `nullptr`/`DISCONNECTING` → отказ
     `"User is not ingame"`;
   - если старый линк ещё активен, но не превысил `CheckTimeout(-1)` (т.е. `ReconnectTimeout`) → отказ
     `"User can not reconnect"`; это защищает от угона активного соединения;
   - если старый линк уже молчит дольше `ReconnectTimeout`: `reconnect=true` с другого адреса разрешён,
     с того же адреса → `"User is already ingame"`; `reconnect=false` с тем же именем при истёкшем линке
     допускается как новое соединение с заменой старого (`forceNewLink`, старый линк уничтожается);
   - для reconnect ответ клиенту не отправляется (комментарий: чтобы не вмешиваться в протокол/не вызвать
     desync) — `if (!reconnect) clientLink->Unmute()`;
   - при успехе `newPlayer.clientLink->ReconnectTo(*clientLink)` копирует новый endpoint/сокет в существующий
     `UDPConnection`, состояние `DISCONNECTING -> CONNECTED`, `SetLossFactor(netloss)`, `Flush(!gameHasStarted)`,
     возвращается тот же `playerNum`; `isReconn` выставляется в `gameHasStarted`.
   ([GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959), [GameServer.cpp:3030](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L3030) — `VERIFIED_SOURCE`.)
3. `canReconnect` на сервере выставляется один раз, если `clientLink->CanReconnect()` хотя бы у одного
   соединения (т.е. если `ReconnectTimeout > 0`); при `ReconnectTimeout=0` переподключение выключено, а
   `UDPListener::CanReconnect()`/`NeedsReconnect()` возвращают false.
4. `GameParticipant::CheckForExpiredConnection()` и `ServerReadNet()` закрывают соединения по таймауту
   `CheckTimeout(0, !gameHasStarted)`, рассылая `NETMSG_PLAYERLEFT(id, 0)`; `lastFrameResponse` обновляется по
   `NETMSG_KEYFRAME`/`NETMSG_SYNCRESPONSE` и используется для ping/лаг-защиты
   ([GameServer.cpp:2020](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2020), [GameServer.cpp:1067](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1067) — `VERIFIED_SOURCE`).
5. **Mid-game join** возможен только как spectator (новый `AddAdditionalUser` создаёт `spectator=true,
   team=0`) при `AllowSpectatorJoin`/`OnlyLocal` (или для demo); полноценный вход нового игрока в команду
   посреди партии не поддерживается: новый слот создаётся зрителем, а `/team`/`TEAMMSG_JOIN_TEAM` на сервере
   разрешён только в singleplayer или при `cheating` (`NoTeamChange` иначе)
   ([GameServer.cpp:2933](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2933), [GameServer.cpp:1498](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1498) — `VERIFIED_SOURCE`).
   Mid-game spectator получает весь `packetCache` с начала и догоняет симуляцию; прогресс отображается через
   `NETMSG_GAME_FRAME_PROGRESS`/`GameProgress`/`GameSetup` UI. Без `packetCache` (когда на старте не было
   `canReconnect`/`allowSpecJoin`) догон невозможен.
6. **Ограничения**: переподключение не восстанавливает потерянные входы матча, если клиент не получил
   `packetCache`/повторную доставку; оно восстанавливает транспортный линк к тому же `GameParticipant` и
   продолжает получение новых кадров (пропущенные кадры сервер не переигрывает, но при reconnect на активной
   игре клиент обычно сохраняет свою симуляцию/очередь). В коде нет отдельного протокола снапшота/resync
   состояния; `GameEndOnConnectionLoss` (default `true`) завершает игру при таймауте, если не отключён
   ([GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959), [Game.cpp:1890](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1890) — `VERIFIED_SOURCE`).

## 5. Spectators, `/spectator`, `/specfullview`

- В start script `[PLAYERn] Spectator=1` создаёт `GameParticipant`/`CPlayer` с `spectator=true`. Spectator
  получает все пакеты, симулирует мир, но сервер не разрешает ему паузу (`Spectators cannot pause the game`),
  смену скорости (`Spectators cannot change game speed`), direct control и смену стартовой позиции
  ([GameServer.cpp:1100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1100), [GameServer.cpp:1123](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1123), [GameServer.cpp:1471](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1471) — `VERIFIED_SOURCE`).
- Локальная команда `/spectator` (`SpectatorActionExecutor`) отправляет `NETMSG_TEAM` с `TEAMMSG_RESIGN`;
  сервер вызывает `ResignPlayer()` и рассылает обновление, клиент `TEAMMSG_RESIGN` переводит `CPlayer` в
  spectator (`StartSpectating()`), включая `gu->spectatingFullView = true`, `spectatingFullSelect = true`
  ([UnsyncedGameCommands.cpp:1114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1114), [Player.cpp:88](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Players/Player.cpp#L88), [NetCommands.cpp:1151](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1151) — `VERIFIED_SOURCE`).
- `/specfullview [0..3]` — **локальная unsynced** команда только для spectator: биты `1=FullView`,
  `2=FullSelect`; по умолчанию `3` (видеть всё и выбирать все юниты). Меняет только клиентские `gu->spectatingFullView`,
  `gu->spectatingFullSelect` и копирование synced→unsynced карты; сервер об этом не уведомляется. Это не
  серверная защита и не меняет симуляцию
  ([UnsyncedGameCommands.cpp:1176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1176) — `VERIFIED_SOURCE`).
- `/spectator` vs `/team`: `/team <id>` (`TeamActionExecutor`) шлёт `SendJoinTeam`, но сервер принимает
  `TEAMMSG_JOIN_TEAM` только в singleplayer или при `cheating` (см. выше), поэтому в обычной сетевой игре
  перейти из spectator в команду нельзя.
- AllowSpectatorJoin/`OnlyLocal`:
  - `AllowSpectatorJoin` default `true` для обычного движка, `dedicatedValue(false)` для `spring-dedicated`;
    `allowSpecJoin = config || myGameSetup->onlyLocal` ([GameServer.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L73), [GameServer.cpp:163](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L163)).
  - `WhiteListAdditionalPlayers` читается, но не используется (см. [dedicated-server.md](dedicated-server.md)).
  - `OnlyLocal` берётся из `GAME\OnlyLocal`, modinfo `onlyLocal` или CLI `--only-local`; при `OnlyLocal=1`
    UDP-сокет не создаётся, реальные удалённые клиенты не подключаются, но локальный клиент работает
    ([GameSetup.cpp:676](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L676), [GameServer.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L171) — `VERIFIED_SOURCE`).
- **Скрытность данных**: поскольку все клиенты симулируют полное состояние, spectator-клиент технически имеет
  полные данные в памяти; `SpecFullView`/`fullRead`/LOS-ограничения — это клиентская/UI-логика, а не защита от
  модифицированного клиента (подробнее [security.md](security.md)).

## 6. Команды, роли и права

- `CPlayer::SetControlledTeams()` / `CanControlTeam(teamID)` определяет, какими юнитами игрок может управлять:
  своя команда, плюс другие при `gs->godMode`; spectator без godmode не контролирует ни одной команды
  ([Player.cpp:47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Players/Player.cpp#L47) — `VERIFIED_SOURCE`).
- `TeamLeader` из start script используется для прав `TEAMMSG_GIVEAWAY` (лидер может отдать команду; или если
  в команде нет игроков), `TEAMMSG_RESIGN`, `AI_CREATED` и т.п.
  ([GameServer.cpp:1498](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1498) — `VERIFIED_SOURCE`).
- Allyteam определяет союзников (`AllyTeam=`), `FixedAllies=1` запрещает `NETMSG_ALLIANCE`; при `FixedAllies=0`
  сервер разрешает смену союза, если `whichAllyTeam` не совпадает с текущей allyteam игрока
  ([GameServer.cpp:1779](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1779) — `VERIFIED_SOURCE`).
- Смена команды (`TEAMMSG_JOIN_TEAM`) в мультиплеере без читов запрещена (`NoTeamChange`), передача команды
  (`TEAMMSG_GIVEAWAY`) разрешена лидеру своей команды или для команд без игроков; `TEAMMSG_TEAM_DIED`
  обрабатывается только локальным хостом (не-dedicated) или не-desynced клиентом на dedicated и переводит
  игроков команды в spectator ([GameServer.cpp:1498](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1498) — `VERIFIED_SOURCE`).

## 7. Типичные ошибки

| Симптом | Вероятная причина | Что проверить |
|---|---|---|
| `User name not authorized to connect` | Имени нет в `[PLAYERn]`, а `AllowSpectatorJoin=0` (default у `spring-dedicated`) | Добавьте игрока в start script или включите `AllowSpectatorJoin` |
| `User can not reconnect` / `User is already ingame` | Попытка reconnect с того же адреса при ещё активном линке или попытка занять чужой слот | Дождитесь `ReconnectTimeout`, проверьте адрес/порт; см. §4 |
| Клиент застрял на загрузке | Сервер считает соединение истёкшим (`InitialNetworkTimeout`/`NetworkTimeout`) | Проверьте heartbeat и таймауты; см. [../networking/index.md](../networking/index.md) |
| Игрок не может стать spectator / выйти из spectator | `/team` в мультиплеере без cheat запрещён (`NoTeamChange`); спектатор получает слот через join | Используйте `/spectator` (resign) или `Spectator=1` в скрипте |
| Mid-game join не работает | Сервер не хранит `packetCache`, если `canReconnect == false && allowSpecJoin == false` | Включите `ReconnectTimeout > 0` или `AllowSpectatorJoin` до старта игры |
| Spectator видит не всё | `/specfullview` — локальная unsynced-команда, по умолчанию `3` (FullView+FullSelect) | Проверьте `/specfullview [0..3]`; настройка не серверная и не влияет на симуляцию |

## Связанные материалы

- [Multiplayer: обзор и проверка матча](index.md)
- [Архитектура multiplayer-матча](architecture.md)
- [Dedicated server, headless и хостинг](dedicated-server.md)
- [Безопасность и модель доверия](security.md)
- [Сеть и синхронизация](../networking/index.md)
- [Реплеи и сохранения](replays.md)

## Следующий шаг

Разберитесь, где заканчивается доверие к клиенту и что сервер проверяет: [Безопасность и античит](security.md).

??? info "Источники и проверка достоверности"

    Утверждения проверены по pinned-коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`).
    Исходники: `rts/Game/PreGame.cpp`, `rts/Net/GameServer.cpp` (`HandleConnectionAttempts`, `BindConnection`,
    `CheckForGameStart`, `StartGame`, `ResignPlayer`), `rts/Net/GameParticipant.{h,cpp}`,
    `rts/Net/Protocol/NetProtocol.cpp`, `rts/System/Net/UDPConnection.cpp`, `rts/Game/Players/Player.{h,cpp}`,
    `rts/Game/UnsyncedGameCommands.cpp`, `rts/Game/SelectedUnitsHandler.cpp`.
    Многоклиентские сценарии при подготовке не запускались (`PARTIAL` для прикладных рекомендаций).
