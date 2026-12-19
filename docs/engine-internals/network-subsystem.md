# Сетевой подсистемный слой (C++)

Страница описывает C++-классы сетевого слоя Recoil Engine: клиентский `CNetProtocol`, транспорт `UDPConnection`/`CLocalConnection`, relay-сервер `CGameServer`, потоки/блокировки и поток пакета от клиента до симуляции. Она нужна разработчику движка, который меняет сетевой протокол, обработку команд/демо или синхронизацию потоков.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Пользовательские/протокольные подробности — [../multiplayer/architecture.md](../multiplayer/architecture.md), [../multiplayer/protocol.md](../multiplayer/protocol.md), [../networking/index.md](../networking/index.md).

## 1. Классы и ответственность

| Класс | Файл | Ответственность | Статус |
|---|---|---|---|
| `CNetProtocol` | `rts/Net/Protocol/NetProtocol.{h,cpp}` | Клиентский фасад: `InitClient`/`InitLocalClient`, `Send`, `GetData`, `Peek`, `Update`, `UpdateLoop` (heartbeat), `AttemptReconnect`, запись клиентского демо, `serverConnMutex` (`spring::spinlock`) | `VERIFIED_SOURCE` ([NetProtocol.h:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.h#L28)) |
| `CBaseNetProtocol` | `rts/Net/Protocol/BaseNetProtocol.{h,cpp}` | Фабрика `RawPacket` для всех `NETMSG_*`, регистрация длин в `ProtocolDef`, `NETWORK_VERSION` | `VERIFIED_SOURCE` ([BaseNetProtocol.h:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.h#L31)) |
| `ProtocolDef` | `rts/System/Net/ProtocolDef.{h,cpp}` | Таблица длин сообщений (фиксированная / `uint8` / `uint16`), `PacketLength`, `IsValidLength`, `IsValidPacket` | `VERIFIED_SOURCE` ([ProtocolDef.h:7](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/ProtocolDef.h#L7)) |
| `netcode::RawPacket` (`PackPacket`) | `rts/System/Net/RawPacket.{h,cpp}`, `PackPacket.h` | Бинарный буфер сообщения; `operator<<` для типов/строк/векторов; `UnpackPacket` — обратное чтение с проверкой границ | `VERIFIED_SOURCE` ([RawPacket.h:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/RawPacket.h#L28)) |
| `netcode::CConnection` | `rts/System/Net/Connection.h` | Абстракция соединения: `SendData`, `Peek`, `GetData`, `DeleteBufferPacketAt`, `Flush`, `CheckTimeout`, `ReconnectTo`, `CanReconnect`, `NeedsReconnect`, `GetPacketQueueSize`, `SetLossFactor` | `VERIFIED_SOURCE` ([Connection.h:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/Connection.h#L16)) |
| `netcode::UDPConnection` | `rts/System/Net/UDPConnection.{h,cpp}` | Надёжный поверх UDP: chunks, ACK/NAK, CRC, повторы, MTU, bandwidth, loss factor, timeout/reconnect | `VERIFIED_SOURCE` ([UDPConnection.h:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.h#L86)) |
| `netcode::UDPListener` | `rts/System/Net/UDPListener.{h,cpp}` | Один UDP-сокет на сервер, маршрутизация endpoint→`UDPConnection`, очередь новых подключений | `VERIFIED_SOURCE` ([UDPListener.h:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPListener.h#L19)) |
| `netcode::CLocalConnection` | `rts/System/Net/LocalConnection.{h,cpp}` | Внутрипроцессная очередь между `CGameServer` и локальным клиентом (два экземпляра, статические очереди + mutex) | `VERIFIED_SOURCE` ([LocalConnection.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LocalConnection.h#L18)) |
| `netcode::CLoopbackConnection` | `rts/System/Net/LoopbackConnection.*` | Возврат пакетов отправителю (внутренние AI-ссылки игрока) | `VERIFIED_SOURCE` |
| `CGameServer` | `rts/Net/GameServer.{h,cpp}` | Relay/координатор: приём пакетов, валидация отправителя, кадры, sync check, `packetCache`, demo, autohost | `VERIFIED_SOURCE` ([GameServer.h:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L55)) |
| `CGame` (сетевые методы) | `rts/Net/NetCommands.cpp` | `ClientReadNet`, `SendClientProcUsage`, `GetNumQueuedSimFrameMessages`, обработка входящих `NETMSG_*` | `VERIFIED_SOURCE` ([NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259)) |
| `GameParticipant` | `rts/Net/GameParticipant.{h,cpp}` | Состояние участника (`UNCONNECTED/CONNECTED/INGAME/DISCONNECTING/DISCONNECTED`), `clientLink`, `syncResponse`, `aiClientLinks`, `Kill`/`SendData` | `VERIFIED_SOURCE` ([GameParticipant.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameParticipant.h#L18)) |
| `AutohostInterface` | `rts/Net/AutohostInterface.*` | UDP-обмен событиями/командами с внешним autohost | `VERIFIED_SOURCE` ([AutohostInterface.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/AutohostInterface.h#L15)) |
| `CDemoRecorder`/`CDemoReader` | `rts/System/LoadSave/Demo*` | Запись/чтение `.sdfz`-демо | `VERIFIED_SOURCE` ([DemoRecorder.h:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.h#L16), [DemoReader.h:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.h#L16)) |
| `ChatMessage`, `CommandMessage`, `Action` | `rts/Game/ChatMessage.*`, `CommandMessage.*`, `Action.*` | Упаковка/разбор сетевых текстовых команд и чата | `VERIFIED_SOURCE` |

## 2. Потоки и блокировки

```mermaid
flowchart LR
  subgraph ClientProcess["Клиент / хост-процесс"]
    Main["Главный поток<br/>CGame::Update → ClientReadNet / SimFrame"]
    HB["heartbeat (во время загрузки)<br/>CNetProtocol::UpdateLoop, 100 мс"]
    Conn["CNetProtocol::serverConnPtr<br/>UDPConnection или CLocalConnection"]
    Mutex["serverConnMutex (spinlock)"]
    Main --> Mutex --> Conn
    HB --> Mutex
  end
  subgraph ServerProcess["Серверный процесс / поток netcode"]
    Srv["CGameServer::UpdateLoop<br/>поток 'netcode'"]
    Lock["gameServerMutex (recursive_mutex)"]
    Srv --> Lock
    Srv --> UL["UDPListener + UDPConnection"]
  end
  Conn <-->|"UDP"| UL
  Conn <-->|"CLocalConnection"| Srv
```

- Поток `netcode` создаётся в `CGameServer::Initialize()`; `UpdateLoop()` (`GameServer.cpp:2798`) вызывает
  `UDPListener::Update(loopSleepTime)` и под `gameServerMutex` — `ServerReadNet()` + `Update()`; при выходе
  рассылает `NETMSG_QUIT`, делает `Flush()`, ждёт 500/1500 мс (кроме reload/onlyLocal) и завершается.
- `CGameServer::CreateNewFrame(bool fromServerThread, bool fixedFrameTime)` берёт `gameServerMutex` только если
  `!fromServerThread` (например, вызов из клиентского `CGame::Update` для видео или локального демо), чтобы не
  было рекурсивного захвата из серверного потока ([GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662) — `VERIFIED_SOURCE`).
- `CNetProtocol` сериализует `Send`/`GetData`/`Update`/`Close` через `spring::spinlock serverConnMutex`
  (пояснение в коде: во время загрузки существует heartbeat-поток, `clientNet->Send` из него/главного должен
  синхронизироваться). Конструктор/деструктор используют placement new в статических буферах
  `serverConnMem[1024]`/`demoRecordMem[512]`, чтобы избежать лишних аллокаций ([NetProtocol.h:84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.h#L84)).
- `CLocalConnection` использует статические `std::deque` и `spring::mutex mutexes[2]` (не более двух
  экземпляров) ([LocalConnection.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LocalConnection.cpp#L16) — `VERIFIED_SOURCE`).
- В `Game::Update()` (главный поток) `clientNet->Update()` и `ClientReadNet()` вызываются до `SimFrame`; при
  локальном хосте `CGameServer::Broadcast` кладёт пакеты в `CLocalConnection`, которые читает тот же главный
  поток через `CNetProtocol`, поэтому серверный поток и клиентский обмениваются через очередь с мьютексом.

## 3. Поток пакета (клиент → сервер → клиенты)

1. **Клиент**: `clientNet->Send(pkt)` → `serverConnPtr->SendData(pkt)` (добавляет `RawPacket` в `outgoingData`);
   `Update()`/`Flush()` нарезает chunks, собирает UDP Packet, шлёт через asio (`UDPConnection.cpp:349`, `:696`).
2. **Сервер**: `UDPListener::Update()` → `UDPConnection::ProcessRawPacket()` → сортировка/сборка сообщений в
   `msgQueue`; `ServerReadNet()` читает `GetData()` участников, проверяет AI-команды, применяет bandwidth limits;
   `ProcessPacket()` разбирает `NETMSG_*`, валидирует `playerNum`, обновляет состояние `players/teams` и вызывает
   `Broadcast(packet)` или `CommandMessage`/`Send*`.
3. **Клиенты**: `CNetProtocol::GetData()` возвращает `RawPacket` (и записывает в демо), `CGame::ClientReadNet()`
   разбирает и применяет: `NETMSG_NEWFRAME/KEYFRAME` → `SimFrame()`, `NETMSG_COMMAND` → `NetOrder`,
   `NETMSG_CCOMMAND` → `ActionReceived`, `NETMSG_LUAMSG` → `CLuaHandle::HandleLuaMsg`, и т.д.

## 4. Инициализация и режимы

- `CPreGame` конструктор: `clientNet = new CNetProtocol()`, `InitClient` (UDP, `ATTEMPTCONNECT`) или
  `InitLocalClient` (`CLocalConnection`) ([PreGame.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L71)).
- `CGameServer::Initialize()`: `UDPListener(hostPort, hostIP)` если `!onlyLocal`; при занятом порте в demo-режиме
  — временный порт (`port_in_use_error`); `AddLocalClient` создаёт `CLocalConnection`; `GenerateAndSendGameID` и
  `SendRandSeed` (если не demo); запуск потока `UpdateLoop`.
- `--only-local`/`OnlyLocal`: UDP-сокет не создаётся, сервер работает только с локальным клиентом
  ([GameServer.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L171) — `VERIFIED_SOURCE`).

## 5. Демо и autohost в сетевом слое

- `CNetProtocol::GetData` при наличии `demoRecordPtr->IsValid()` пишет каждый пакет в демо;
  `CGameServer::Broadcast` пишет в серверное демо (`demoRecorder->SaveToDemo`); в `hostDemo`-режиме
  `CDemoReader` поставляет пакеты в `CGameServer::SendDemoData`.
- `AutohostInterface` не участвует в игровом протоколе: это отдельный UDP-сокет, `SendStart/Quit/StartPlaying/
  GameOver/PlayerJoined/...`, входящие сообщения читаются `GetChatMessage()` в `CGameServer::Update()`.
- Подробности форматов — [replay-system.md](replay-system.md), [../multiplayer/replays.md](../multiplayer/replays.md),
  [../multiplayer/dedicated-server.md](../multiplayer/dedicated-server.md).

## 6. Сборка/платформы

- Сетевой код использует standalone asio (`rts/lib/asio`), `Socket.{h,cpp}` (`netservice`, `ResolveAddr`,
  `WrapIP`, `CheckErrorCode`); `UDPListener` поддерживает IPv4/IPv6 (v6 any по умолчанию, если поддержан).
- В `DEDICATED` сборке `THREADPOOL` отключён, но серверный поток `netcode` всё равно создаётся явно через
  `spring::thread` (`rts/builds/dedicated/CMakeLists.txt`).
- Тесты сети: `test/engine/System/Net/TestUDPListener.cpp` (цель `test_UDPListener`, отключается при `CI` env по
  комментарию в `test/CMakeLists.txt`); `tools/sync-test` и `test/synctest` проверяют синхронность, не транспорт.

## 7. Ограничения

- Сервер не симулирует игру и не может проверить корректность команд/состояния; см. [../multiplayer/security.md](../multiplayer/security.md).
- Транспорт не шифруется, CRC 8-битная; пароль передаётся открытым текстом.
- `CGameServer` использует `std::map<std::string,int> rejectedConnections` для ограничения отказов по IP (5
  попыток), без отдельного rate limiter на все пакеты; лимиты входящего трафика применяются через
  `globalConfig.linkIncoming*` в `ServerReadNet`.
- `packetCache` не ограничен по размеру и растёт при включённых `canReconnect`/`allowSpecJoin` до конца матча
  ([GameServer.cpp:579](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L579) — `VERIFIED_SOURCE`).

## 8. Типичные ошибки

| Симптом | Причина | Как проверить/исправить |
|---|---|---|
| `WrongPlayer`/`CommandNotAllowed` в логе сервера | Клиент подставил чужой `playerNum` или отправил server-only команду не с локального хоста | Проверьте `ProcessPacket`/`commandBlacklist` в `GameServer.cpp`; см. [commands.md](commands.md) |
| Клиент отключается по таймауту во время загрузки | Не работает heartbeat `CNetProtocol::UpdateLoop` (100 мс) | Проверьте жизненный цикл `CLoadScreen`/heartbeat и `serverConnMutex` |
| Утечка/рост памяти в длинном матче | `packetCache` растёт при `canReconnect`/`allowSpecJoin` | Учитывайте лимиты `packetCache`; для изменений протокола проверяйте reconnect/spectate |
| «Залипание»/микро-фризы из-за сети | Сервер не создаёт кадры при `isPaused`/`fixedFrameTime`, либо клиент отстаёт по очереди | Смотрите [game-loop.md](game-loop.md), `ClientReadNet`, `UseNetMessageSmoothingBuffer` |
| Порт занят при запуске demo/локального сервера | `UDPListener` не может занять порт | В demo-режиме используется временный порт; проверьте логи `port_in_use_error`, `--only-local` |
| Desync после изменения протокола | Не обновлены `NetMessageTypes.h`/`BaseNetProtocol`/`ProtocolDef`/обработчики сторон | См. [subsystem-interactions.md](subsystem-interactions.md), [protocol.md](../multiplayer/protocol.md), проверьте `synctest` |

## 9. Связанные материалы

- [../multiplayer/architecture.md](../multiplayer/architecture.md), [../multiplayer/protocol.md](../multiplayer/protocol.md), [../multiplayer/security.md](../multiplayer/security.md), [../multiplayer/replays.md](../multiplayer/replays.md).
- [../networking/index.md](../networking/index.md), [../networking/desync.md](../networking/desync.md), [../multiplayer/protocol.md](../multiplayer/protocol.md).
- [game-loop.md](game-loop.md), [replay-system.md](replay-system.md), [commands.md](commands.md), [subsystem-interactions.md](subsystem-interactions.md).
- [../multithreading/synchronization.md](../multithreading/synchronization.md) — `gameServerMutex`, `serverConnMutex`, `CLocalConnection`.

## Следующий шаг

[Изучить систему событий движка →](event-system.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Net/**`, `rts/System/Net/**`, `rts/Net/Protocol/**`, `rts/System/LoadSave/Demo*`, `rts/Game/PreGame.cpp`, `rts/Net/NetCommands.cpp` (`CGame::ClientReadNet`), `rts/Net/GameServer.cpp`, `test/engine/System/Net/TestUDPListener.cpp`.

    Ключевые ссылки: [NetProtocol.h:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.h#L28), [NetProtocol.h:84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.h#L84), [BaseNetProtocol.h:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.h#L31), [ProtocolDef.h:7](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/ProtocolDef.h#L7), [RawPacket.h:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/RawPacket.h#L28), [Connection.h:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/Connection.h#L16), [UDPConnection.h:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.h#L86), [UDPListener.h:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPListener.h#L19), [LocalConnection.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LocalConnection.h#L18), [LocalConnection.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LocalConnection.cpp#L16), [GameServer.h:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L55), [GameServer.h:214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L214), [NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259), [GameParticipant.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameParticipant.h#L18), [AutohostInterface.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/AutohostInterface.h#L15), [DemoRecorder.h:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.h#L16), [DemoReader.h:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.h#L16), [GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798), [GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662), [GameServer.cpp:1239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1239), [GameServer.cpp:1281](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1281), [GameServer.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L171), [GameServer.cpp:579](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L579), [PreGame.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L71), [UDPConnection.cpp:349](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L349).

    Статус: классы/потоки/инициализация/транспорт — `VERIFIED_SOURCE`; тесты сети (`TestUDPListener`) — наличие/условие `CI` в `test/CMakeLists.txt` (`VERIFIED_SOURCE`), запуск не выполнялся.
