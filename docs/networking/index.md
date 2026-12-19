# Сетевой транспорт (`UDPConnection`, таймауты, NAT, потери)

> Источники: pinned-коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, `rts/System/Net/UDPConnection.{h,cpp}`,
> `UDPListener.{h,cpp}`, `Socket.{h,cpp}`, `LocalConnection.*`, `LoopbackConnection.*`, `ProtocolDef.*`,
> `rts/System/GlobalConfig.cpp`, `rts/Game/ClientSetup.cpp`, `rts/Net/Protocol/NetProtocol.cpp`, `rts/Net/GameServer.cpp`.

## 1. Что представляет собой транспорт

`UDPConnection` — собственный протокол поверх UDP (asio), реализующий **надёжную доставку сообщений с
фрагментацией, ACK/NAK и повторами**, но не TCP. Он не использует `TCP`, TLS или шифрование; в коде `rts/Net` и
`rts/System/Net` нет реализации шифрования/аутентификации, кроме проверки пароля в `ATTEMPTCONNECT` и 8-битной CRC
UDP-пакета ([UDPConnection.cpp:524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L524) — `VERIFIED_SOURCE`).

| Механизм | Реализация | Статус |
|---|---|---|
| Надёжность | Chunks нумеруются `int32`; получатель отслеживает `lastInOrder`, `waitingPackets`, `incomingChunkNums`; дубликаты и старые chunks отбрасываются; пропуски запрашиваются NAK; отправитель повторяет по таймауту `400 мс >> netLossFactor` | `VERIFIED_SOURCE` ([UDPConnection.cpp:846](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L846), [UDPConnection.cpp:524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L524)) |
| Подтверждения | Кумулятивный ACK через `Packet::lastContinuous` (наибольший непрерывный полученный chunk); `AckChunks()` удаляет `unackedChunks` с `chunkNumber <= lastAck` | `VERIFIED_SOURCE` ([UDPConnection.cpp:1070](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L1070)) |
| NAK | `nakType < 0`: число последовательных пропусков (negative cumulative); `nakType > 0`: массив смещений относительно `lastInOrder+1`; NAK шлётся не чаще `unackTime * 0.5` и не больше 127 записей | `VERIFIED_SOURCE` ([UDPConnection.cpp:846](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L846)) |
| Повторы | `resendRequested` хранит запрошенные chunks; при `netLossFactor==0` повторяется только по запросу/таймауту; при `netLossFactor>0` — до ACK с ограничением `maxResend = 20 * netLossFactor` и чередованием front/middle/back | `VERIFIED_SOURCE` ([UDPConnection.cpp:846](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L846)) |
| Фрагментация | Прикладное сообщение режется на chunks ≤ 254 байт; на приёме частичное прикладное сообщение собирается в `fragmentBuffer`; `Flush` склеивает chunks в UDP Packet до `mtu` | `VERIFIED_SOURCE` ([UDPConnection.cpp:696](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L696), [UDPConnection.cpp:524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L524)) |
| CRC | `Packet::GetChecksum()` — 8-битная CRC от `lastContinuous`, `nakType`, naks и chunks; несовпадение → discard | `VERIFIED_SOURCE` ([UDPConnection.cpp:155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L155)) |
| Ограничение частоты создания chunks | Не чаще `chunksPerSec = 30` (30 chunks/с); дополнительно маленькие пакеты ждут порог `requiredLength = ((200 >> netLossFactor) - elapsedMs) / 10` | `VERIFIED_SOURCE` ([UDPConnection.cpp:26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L26), [UDPConnection.cpp:696](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L696)) |
| Bandwidth | Исходящий лимит `LinkOutgoingBandwidth` (default 64 KiB/s); `BandwidthUsage` считает скользящее среднее; входящий лимит на сервере — `LinkIncoming*` (sustained 2 KiB/s, peak 32 KiB/s, max packet rate 64, max waiting 512) | `VERIFIED_SOURCE` ([GlobalConfig.cpp:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L38), [GameServer.cpp:2020](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2020)) |
| Обработка дублей/переподключений | `incomingChunkNums` и `lastInOrder`; суперфлуорный reconnect attempt (`lastContinuous < 0` при уже установленном порядке) отбрасывается | `VERIFIED_SOURCE` ([UDPConnection.cpp:524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L524)) |

Важно: это **надёжный упорядоченный поток прикладных сообщений**, но не TCP: нет окна скользящего контроля перегрузки,
нет криптографической защиты, а потеря пакетов/задержки сглаживаются приложением через `NetworkLossFactor`,
`UseNetMessageSmoothingBuffer` и лимиты bandwidth. В тестовом режиме `NETWORK_TEST` (макрос в `UDPConnection.h`)
есть эмуляция потерь/задержки/порчи, по умолчанию выключенная ([UDPConnection.h:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.h#L17) — `VERIFIED_SOURCE`).

## 2. Конфигурационные переменные

| Переменная | Default | Смысл | Источник |
|---|---:|---|---|
| `NetworkLossFactor` | `0` (0..2) | Влияет на частоту повторов/NAK (`unackTime = 400 >> factor`), частоту chunk'ов и `maxResend`; передаётся клиентом в `ATTEMPTCONNECT` и применяется сервером к соединению | [GlobalConfig.cpp:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L11), [GlobalConfig.cpp:81](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L81), [GameServer.cpp:3100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L3100) |
| `InitialNetworkTimeout` | `30` с (min 10) | Таймаут до первого полученного пакета (handshake/загрузка) | [GlobalConfig.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L16) |
| `NetworkTimeout` | `120` с (min 0) | Таймаут после начала обмена данными | [GlobalConfig.cpp:20](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L20) |
| `ReconnectTimeout` | `15` с (min 0) | Порог «связь потеряна» для переподключения/приёма reconNECT; `0` отключает reconnect | [GlobalConfig.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L24) |
| `MaximumTransmissionUnit` | `1400` (min 400) | Максимальный размер UDP Packet, собираемого `SendIfNecessary` | [GlobalConfig.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L34), [UDPConnection.cpp:846](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L846) |
| `LinkOutgoingBandwidth` | `64*1024` Б/с (0 = без лимита) | Исходящий лимит `UDPConnection` | [GlobalConfig.cpp:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L38) |
| `LinkIncomingSustainedBandwidth` | `2048` Б/с | Устойчивый входящий лимит на сервере | [GlobalConfig.cpp:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L42) |
| `LinkIncomingPeakBandwidth` | `32768` Б/с | Пиковый входящий лимит; при превышении droppable-пакеты отбрасываются/задерживаются | [GlobalConfig.cpp:46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L46), [GameServer.cpp:2020](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2020) |
| `LinkIncomingMaxPacketRate` | `64` | Максимальная частота пакетов (влияет на `linkMinPacketSize = sustained/maxRate`) | [GlobalConfig.cpp:50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L50), [GameServer.cpp:282](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L282) |
| `LinkIncomingMaxWaitingPackets` | `512` | Порог отставания очереди входящих пакетов; после него срабатывает forced drop | [GlobalConfig.cpp:56](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L56) |
| `UseNetMessageSmoothingBuffer` | `true` | Буферизует кадровые сообщения на несколько кадров для сглаживания jitter (добавляет фиксированную задержку) | [GlobalConfig.cpp:65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L65) |
| `UDPConnectionLogDebugMessages` | `false` | Подробные логи приёма/отправки UDPConnection (debug stats) | [UDPConnection.cpp:20](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L20) |
| `ServerSleepTime` | `5` мс | Пауза в цикле серверного потока (`UDPListener::Update(loopSleepTime)`) | [GameServer.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L70), [GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798) |
| `SourcePort` | `0` | Локальный UDP-порт клиента (0 — выбирает ОС); читается из `GAME\SourcePort` в `ClientSetup` | [NetProtocol.cpp:21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L21), [ClientSetup.cpp:68](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L68) |
| `HostIPDefault` / `HostPortDefault` | `"localhost"` / `8452` | Значения по умолчанию, если `HostIP`/`HostPort` не заданы в start script | [ClientSetup.cpp:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L18) |
| `MinSimDrawBalance` / `MinDrawFPS` | `0.15` / `2` | Баланс времени между симуляцией и отрисовкой при догоне/переподключении | [GlobalConfig.cpp:72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L72) |

`GlobalConfig::InitConfigNotify()` подписывает ряд ключей (включая сетевые) на изменения; однако комментарий в
`ConfigNotify` отмечает, что `NetworkLossFactor` применяется к новым соединениям (сервер берёт его из
`ATTEMPTCONNECT`), а лимиты пересчитываются через `ReadLinkLimits()`
([GlobalConfig.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L125) — `VERIFIED_SOURCE`).

## 3. Таймауты и переподключение

`UDPConnection::CheckTimeout(seconds, initial)`:

- `seconds == 0`: если данные уже принимались и это не `initial`, используется `NetworkTimeout`, иначе
  `InitialNetworkTimeout`;
- `seconds > 0`: таймаут равен `seconds`;
- `seconds < 0` (используется для reconnect): `ReconnectTimeout`.

Возвращает `true`, если с `lastPacketRecvTime` прошло больше таймаута
([UDPConnection.cpp:769](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L769) — `VERIFIED_SOURCE`).

`NeedsReconnect()`:

- доступно только при `CanReconnect() == (globalConfig.reconnectTimeout > 0)`;
- если `CheckTimeout(-1)` становится истинным, `reconnectTime` инициализируется `globalConfig.reconnectTimeout` и
  затем увеличивается каждую проверку; когда `CheckTimeout(reconnectTime)` истинно, возвращает `true`
  ([UDPConnection.cpp:786](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L786), [UDPConnection.cpp:800](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L800) — `VERIFIED_SOURCE`).

На клиенте `CGame::Update()` в synced-секции при `clientNet->NeedsReconnect()` вызывает
`clientNet->AttemptReconnect(SpringVersion::GetSync(), Platform::GetPlatformStr())`, а при
`clientNet->CheckTimeout(0, gs->PreSimFrame())` завершает игру (`GameEnd({}, true)`)
([Game.cpp:1187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1187) — `VERIFIED_SOURCE`). При `GameEndOnConnectionLoss=false` клиент
вместо завершения переключается на `clientNet->InitLocalClient()` и продолжает игру локально
([Game.cpp:1890](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1890) — `VERIFIED_SOURCE`).

Подробный join/reconnect flow и условия сервера — в [../multiplayer/joining-reconnecting.md](../multiplayer/joining-reconnecting.md).

## 4. UDP listener, адресация, порты и NAT

- `UDPListener` открывает один UDP-сокет на `port` и `ip` (`HostIP`); при пустом IP выбирает IPv6 any `::`, если
  IPv6 поддержан, иначе IPv4 `0.0.0.0`; для IPv4-адреса открывается отдельный v4-сокет. Loopback-адрес разрешён, но
  логируется предупреждение, что другие машины не смогут подключиться
  ([UDPListener.cpp:53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPListener.cpp#L53) — `VERIFIED_SOURCE`).
- `UDPListener::Update(loopSleepTime)` использует `select()` (или `netservice.poll()` при `loopSleepTime==0`), читает
  датаграммы, маршрутизирует их по endpoint в `connMap`; новые подключения принимаются только если
  `acceptNewConnections && data.lastContinuous == -1 && data.nakType == 0 && chunkNumber == 0` — то есть первый
  пакет `NETMSG_ATTEMPTCONNECT` от нового адреса создаёт `UDPConnection` в очереди `waiting` до `HandleConnectionAttempts`
  ([UDPListener.cpp:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPListener.cpp#L121) — `VERIFIED_SOURCE`).
- **NAT traversal не реализован**: в коде нет STUN/TURN/ICE/UPnP/hole-punching; клиент подключается к
  `HostIP:HostPort` напрямую, сервер биндит `HostPort` (по умолчанию 8452). Для игры через интернет порт UDP
  `HostPort` должен быть проброшен/доступен на хосте; для LAN достаточно локального адреса. `HostIP` может быть
  конкретным IPv4/IPv6 или `0.0.0.0`/`::` (см. start-script-format) ([start-script-format.md:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md#L11) — `DOCUMENTED`;
  [ClientSetup.cpp:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L18) — `VERIFIED_SOURCE`).
- **Локальный/оффлайн режим**: `spring --only-local` (`GAME\OnlyLocal` = 1) выставляет `CGameSetup::onlyLocal`;
  в этом случае `CGameServer::Initialize()` не создаёт `UDPListener` вообще и работает только через локальные
  соединения; `spring --only-local` описан как принудительный OnlyLocal для параллельного просмотра реплеев
  ([SpringApp.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L164), [GameServer.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L171), [GameSetup.cpp:676](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L676) — `VERIFIED_SOURCE`).
- **`spring://` URI**: `SpringApp::Startup()` распознаёт `spring://user:password@host:port` через
  `ParseSpringUri` и создаёт клиентский `CPreGame` с `isHost=false` без полного start script
  ([SpringApp.cpp:730](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L730) — `VERIFIED_SOURCE`).
- **`--server <ip>`**: в `SpringApp::Startup()`/`RunScript()` задаёт `clientSetup->hostIP` и `isHost=true`
  ([SpringApp.cpp:713](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L713) — `VERIFIED_SOURCE`).

## 5. LAN, локальные соединения и loopback

| Класс | Назначение | Особенности | Источник |
|---|---|---|---|
| `CLocalConnection` | Связь `CGameServer` ↔ локальный клиент в одном процессе (singleplayer/host/replay) | Две статические очереди и `spring::mutex`; `CheckTimeout` всегда `false`; `GetFullAddress()="Localhost"`; не более двух экземпляров | [LocalConnection.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LocalConnection.h#L18), [LocalConnection.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LocalConnection.cpp#L16) |
| `CLoopbackConnection` | Внутренний канал `aiClientLinks[MAX_AIS]` (общие команды игрока/AI) | Возвращает отправленные пакеты обратно в очередь отправителя; без таймаута | [LoopbackConnection.h:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LoopbackConnection.h#L13) |
| `UDPConnection` | Реальный сетевой клиент/сервер | Chunk/ACK/NAK/CRC, таймауты, bandwidth, `netLossFactor` | [UDPConnection.h:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.h#L86) |

LAN-матч использует тот же UDP-транспорт; `HostIP` в скрипте хоста задаёт адрес bind, клиенты указывают
`HostIP` этого хоста в своей секции `[GAME]`. `OnlyLocal=1`/`--only-local` — единственный способ полностью
отключить сетевой сокет.

## 6. Сжатие, шифрование, целостность

- Сжатие: только `NETMSG_GAMEDATA` сжимает start script через `zlib::deflate` и распаковывает через `zlib::inflate`
  ([GameData.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.cpp#L37) — `VERIFIED_SOURCE`).
  Остальные сетевые сообщения не сжимаются.
- Шифрование: отсутствует. Пароль игрока передаётся в `NETMSG_ATTEMPTCONNECT` в открытом виде; сервер вырезает
  `Password` из `setupText` перед рассылкой `NETMSG_GAMEDATA` (`StripGameSetupText`), но канал не защищён
  ([BaseNetProtocol.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L237), [GameServer.cpp:367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L367) — `VERIFIED_SOURCE`; риски — [../multiplayer/security.md](../multiplayer/security.md)).
- Демо-файлы сжимаются gzip (`gzopen(..., "wb9")`), но это не относится к онлайновому каналу
  ([DemoRecorder.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L37) — `VERIFIED_SOURCE`).

## 7. Диагностика сети

- Включите `UDPConnectionLogDebugMessages=1` в `springsettings.cfg`, чтобы видеть статистику принятых frame-пакетов,
  размеры и checksum ([UDPConnection.cpp:406](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L406) — `VERIFIED_SOURCE`).
- `UDPConnection::Statistics()` печатает байты/пакеты, overhead, dropped/resent chunks, число обработанных chunks;
  вызывается в `CNetProtocol` при разрушении ([NetProtocol.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L37) — `VERIFIED_SOURCE`).
- `ServerLogInfoMessages`/`ServerLogDebugMessages` включают подробные логи сервера; `ServerSleepTime` влияет на
  задержку опроса сокета ([GameServer.cpp:69](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L69) — `VERIFIED_SOURCE`).
- В `Game.cpp` при `globalRendering->drawDebug` логируются `CTO` и размер очереди `clientNet->GetNumWaitingServerPackets()`
  ([Game.cpp:1488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1488) — `VERIFIED_SOURCE`).
- Для проблем desync см. [desync.md](desync.md).
