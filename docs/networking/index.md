# Сеть и синхронизация: UDP-транспорт и диагностика desync

Если второй игрок не подключается, сначала разберитесь, доходит ли он до хоста. Если оба подключились, но видят разные результаты матча, это уже другая проблема: проверяйте синхронизацию и одинаковость игровых файлов.

Этот раздел объясняет два слоя сетевой работы Recoil Engine `2026.11.11`: надёжный транспорт поверх UDP (`UDPConnection`, порты, таймауты, переподключение) и детерминированную симуляцию, расхождения которой ловятся сверкой контрольных сумм. Сначала вы поймёте, как устроен канал и что такое desync, затем получите практический чек-лист диагностики и справочник по переменным и таймаутам. Ссылки на исходники ведут на pinned-коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Что это такое

**Транспорт (`UDPConnection`)** — собственный протокол поверх UDP (asio): он режет сообщения на chunks, нумерует их, подтверждает ACK, запрашивает пропуски NAK и повторяет потерянные chunks. Для приложения это выглядит как **надёжный упорядоченный поток сообщений**, но не TCP: у него нет окна контроля перегрузки и шифрования.

**Desync (рассинхронизация)** — ситуация, когда два клиента одной партии получили одинаковые входы, но вычислили разное состояние мира и разные контрольные суммы. Поскольку движок не пересылает состояние, а каждый клиент симулирует его сам, любое недетерминированное вычисление (Lua, C++, случайные числа, плавающая точка, порядок обхода) рано или поздно проявляется как desync.

## Зачем это нужно

Вы тестируете мод вдвоём через интернет. У одного игрока пакеты теряются, у другого высокий ping; после нескольких минут игры сервер пишет `SyncError` или клиент показывает расхождение `engine_sync`. Чтобы разобраться, нужно:

1. отличать сетевую проблему (потери, таймауты, закрытый порт) от расхождения вычислений;
2. знать, какие настройки влияют на повторы и таймауты;
3. уметь воспроизвести расхождение в headless-режиме и найти первый несовпавший кадр.

## Как это работает

Транспорт и проверка синхронизации независимы:

- **Транспорт** доставляет одинаковые сообщения всем клиентам и поддерживает соединение (ACK/NAK, повторы, таймауты, reconnect). Он не знает о состоянии игры.
- **Симуляция** у каждого клиента идёт по одним и тем же кадрам-сообщениям (`NETMSG_NEWFRAME`/`KEYFRAME`). После `SimFrame()` клиент отправляет серверу 32-битную контрольную сумму (`NETMSG_SYNCRESPONSE`).
- **Сервер** (`CGameServer::CheckSync()`) сравнивает суммы: при наличии локального клиента эталоном считается он, на `spring-dedicated` — сумма, совпавшая у большинства. При расхождении клиенты помечаются `desynced`, сервер пишет ошибку и (при `DumpGameStateOnDesync`) запрашивает дамп состояния.

Подробная модель сети — в [../multiplayer/index.md](../multiplayer/index.md) и [../multiplayer/architecture.md](../multiplayer/architecture.md); устройство `CSyncChecker` и все инструменты диагностики — в [desync.md](desync.md).

### Надёжность и фрагментация `UDPConnection`

`UDPConnection` — собственный протокол поверх UDP (asio), реализующий **надёжную доставку сообщений с фрагментацией, ACK/NAK и повторами**, но не TCP. Он не использует `TCP`, TLS или шифрование; в коде `rts/Net` и `rts/System/Net` нет реализации шифрования/аутентификации, кроме проверки пароля в `ATTEMPTCONNECT` и 8-битной CRC UDP-пакета ([UDPConnection.cpp:524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L524) — `VERIFIED_SOURCE`).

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

Важно: это **надёжный упорядоченный поток прикладных сообщений**, но не TCP: нет окна скользящего контроля перегрузки, нет криптографической защиты, а потеря пакетов/задержки сглаживаются приложением через `NetworkLossFactor`, `UseNetMessageSmoothingBuffer` и лимиты bandwidth. В тестовом режиме `NETWORK_TEST` (макрос в `UDPConnection.h`) есть эмуляция потерь/задержки/порчи, по умолчанию выключенная ([UDPConnection.h:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.h#L17) — `VERIFIED_SOURCE`).

## Практический чек-лист при desync

Инструменты и подробности — в [desync.md](desync.md).

1. **Версии и контент.** Сравните `--sync-version` у всех участников, убедитесь, что архивы игры и карты идентичны. Проверьте логи на предупреждения о несовпадении SHA-512 карты/мода (`PreGame.cpp`).
2. **Воспроизведение.** Повторите сценарий на `spring-headless` с тем же start script и `FixedRNGSeed` (как в `synctest`), чтобы отделить сеть от вычислений.
3. **Дампы состояния.** Включите `DumpGameStateOnDesync` (по умолчанию `true`) и при необходимости `SYNCDEBUG`/`SYNC_HISTORY`; используйте `/dumpstate` с диапазоном кадров, чтобы сузить интервал.
4. **Первый расходящийся кадр.** Сравните `DumpState`/`DumpHistory` между процессами/платформами; проверьте `Spring.GetPrevFrameSyncChecksum()` (`Platform.hasSyncChecksums` показывает, собрана ли игра с `SYNCCHECK`).
5. **Код.** Проверьте synced Lua: нет чтения unsynced-состояния, `math.random` используется только движковый, порядок `pairs` не влияет на симуляцию (сортируйте ключи), `SendToUnsynced` только передаёт данные наверх и не меняет симуляцию.
6. **Плавающая точка и архитектура.** Сборка должна использовать `streflop`/контроль FPU (`ENABLE_STREFLOP`), без `-ffast-math` и самодельных оптимизаций, меняющих порядок вычислений; проверяйте `tools/sync-test` и `test/synctest`.

| Инструмент | Назначение | Подробности |
|---|---|---|
| Логи `SyncError` / `[DESYNC WARNING]` / `Sync warning` | Первичный сигнал и состав desync-групп | [desync.md](desync.md) |
| `/desync` | Контролируемо вызвать рассинхронизацию (cheat) для проверки диагностики | [desync.md](desync.md) |
| `/dumpstate` | Дамп хэшей состояния по диапазону кадров | [desync.md](desync.md) |
| `DumpGameStateOnDesync` | Автоматический дамп у клиентов при desync | [desync.md](desync.md), [../configuration/engine-config.md](../configuration/engine-config.md) |
| `SYNC_HISTORY` / `SYNCDEBUG` | История checksum'ов и история присваиваний с backtrace | [desync.md](desync.md) |
| `Spring.GetPrevFrameSyncChecksum()` / `Platform.hasSyncChecksums` | Проверка checksum из Lua и наличие `SYNCCHECK` в сборке | [desync.md](desync.md) |
| `test/synctest`, `tools/sync-test` | Кросс-платформенная проверка детерминизма (CI) | [desync.md](desync.md), [../engine-development/build-and-test.md](../engine-development/build-and-test.md) |

## Типичные ошибки

| Симптом | Вероятная причина | Как проверить и исправить |
|---|---|---|
| Сервер не принимает подключение | Порт UDP `HostPort` занят или закрыт файрволом; NAT traversal в движке не реализован | Проверьте `HostIP`/`HostPort`, логи `UDPListener`, проброс порта |
| Клиент отваливается при загрузке | Мал `InitialNetworkTimeout`/`NetworkTimeout` или пропал поток пакетов | Сравните таймауты ([таблица ниже](#конфигурационные-переменные)); проверьте, что клиент не ждёт дольше лимита |
| Reconnect не срабатывает | `ReconnectTimeout=0` или сервер уже удалил соединение по таймауту | Проверьте `ReconnectTimeout`, `NetworkTimeout`, логи `BindConnection` |
| После reconnect не хватает кадров/команд | Переподключение восстанавливает транспортный линк, но не проигрывает пропущенные входы заново | Не полагайтесь на reconnect как на снапшот состояния; см. [../multiplayer/joining-reconnecting.md](../multiplayer/joining-reconnecting.md) |
| Растёт задержка и очереди пакетов | Litte bandwidth, неподходящий `NetworkLossFactor`, потеря пакетов на канале | Смотрите `UDPConnectionLogDebugMessages`, `ServerLogDebugMessages`, `BandwidthUsage` |
| Считаете `SYNCCHECK` защитой от читеров | Проверка ловит только факт расхождения, клиент может подменить checksum | Модель доверия — [../multiplayer/security.md](../multiplayer/security.md) |
| Mod/игра расходятся только в онлайне | Разные версии/контент, недетерминированный synced-код, FPU/порядок обхода | Пройдите [чек-лист](#практический-чек-лист-при-desync) и [desync.md](desync.md) |

## Конфигурационные переменные

| Переменная | Default | Смысл | Источник |
|---|---:|---|---|
| `NetworkLossFactor` | `0` (0..2) | Влияет на частоту повторов/NAK (`unackTime = 400 >> factor`), частоту chunk'ов и `maxResend`; передаётся клиентом в `ATTEMPTCONNECT` и применяется сервером к соединению | [GlobalConfig.cpp:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L11), [GlobalConfig.cpp:81](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L81), [GameServer.cpp:3100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L3100) |
| `InitialNetworkTimeout` | `30` с (min 10) | Таймаут до первого полученного пакета (handshake/загрузка) | [GlobalConfig.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L16) |
| `NetworkTimeout` | `120` с (min 0) | Таймаут после начала обмена данными | [GlobalConfig.cpp:20](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L20) |
| `ReconnectTimeout` | `15` с (min 0) | Порог «связь потеряна» для переподключения/приёма reconnect; `0` отключает reconnect | [GlobalConfig.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L24) |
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

`GlobalConfig::InitConfigNotify()` подписывает ряд ключей (включая сетевые) на изменения; однако комментарий в `ConfigNotify` отмечает, что `NetworkLossFactor` применяется к новым соединениям (сервер берёт его из `ATTEMPTCONNECT`), а лимиты пересчитываются через `ReadLinkLimits()` ([GlobalConfig.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L125) — `VERIFIED_SOURCE`).

## Таймауты и переподключение

`UDPConnection::CheckTimeout(seconds, initial)`:

- `seconds == 0`: если данные уже принимались и это не `initial`, используется `NetworkTimeout`, иначе `InitialNetworkTimeout`;
- `seconds > 0`: таймаут равен `seconds`;
- `seconds < 0` (используется для reconnect): `ReconnectTimeout`.

Возвращает `true`, если с `lastPacketRecvTime` прошло больше таймаута ([UDPConnection.cpp:769](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L769) — `VERIFIED_SOURCE`).

`NeedsReconnect()`:

- доступно только при `CanReconnect() == (globalConfig.reconnectTimeout > 0)`;
- если `CheckTimeout(-1)` становится истинным, `reconnectTime` инициализируется `globalConfig.reconnectTimeout` и затем увеличивается каждую проверку; когда `CheckTimeout(reconnectTime)` истинно, возвращает `true` ([UDPConnection.cpp:786](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L786), [UDPConnection.cpp:800](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L800) — `VERIFIED_SOURCE`).

На клиенте `CGame::Update()` в synced-секции при `clientNet->NeedsReconnect()` вызывает `clientNet->AttemptReconnect(SpringVersion::GetSync(), Platform::GetPlatformStr())`, а при `clientNet->CheckTimeout(0, gs->PreSimFrame())` завершает игру (`GameEnd({}, true)`) ([Game.cpp:1187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1187) — `VERIFIED_SOURCE`). При `GameEndOnConnectionLoss=false` клиент вместо завершения переключается на `clientNet->InitLocalClient()` и продолжает игру локально ([Game.cpp:1890](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1890) — `VERIFIED_SOURCE`).

Подробный join/reconnect flow и условия сервера — в [../multiplayer/joining-reconnecting.md](../multiplayer/joining-reconnecting.md).

## UDP listener, адресация, порты и NAT

- `UDPListener` открывает один UDP-сокет на `port` и `ip` (`HostIP`); при пустом IP выбирает IPv6 any `::`, если IPv6 поддержан, иначе IPv4 `0.0.0.0`; для IPv4-адреса открывается отдельный v4-сокет. Loopback-адрес разрешён, но логируется предупреждение, что другие машины не смогут подключиться ([UDPListener.cpp:53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPListener.cpp#L53) — `VERIFIED_SOURCE`).
- `UDPListener::Update(loopSleepTime)` использует `select()` (или `netservice.poll()` при `loopSleepTime==0`), читает датаграммы, маршрутизирует их по endpoint в `connMap`; новые подключения принимаются только если `acceptNewConnections && data.lastContinuous == -1 && data.nakType == 0 && chunkNumber == 0` — то есть первый пакет `NETMSG_ATTEMPTCONNECT` от нового адреса создаёт `UDPConnection` в очереди `waiting` до `HandleConnectionAttempts` ([UDPListener.cpp:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPListener.cpp#L121) — `VERIFIED_SOURCE`).
- **NAT traversal не реализован**: в коде нет STUN/TURN/ICE/UPnP/hole-punching; клиент подключается к `HostIP:HostPort` напрямую, сервер биндит `HostPort` (по умолчанию 8452). Для игры через интернет порт UDP `HostPort` должен быть проброшен/доступен на хосте; для LAN достаточно локального адреса. `HostIP` может быть конкретным IPv4/IPv6 или `0.0.0.0`/`::` (см. start-script-format) ([start-script-format.md:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md#L11) — `DOCUMENTED`; [ClientSetup.cpp:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L18) — `VERIFIED_SOURCE`).
- **Локальный/оффлайн режим**: `spring --only-local` (`GAME\OnlyLocal` = 1) выставляет `CGameSetup::onlyLocal`; в этом случае `CGameServer::Initialize()` не создаёт `UDPListener` вообще и работает только через локальные соединения; `spring --only-local` описан как принудительный OnlyLocal для параллельного просмотра реплеев ([SpringApp.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L164), [GameServer.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L171), [GameSetup.cpp:676](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L676) — `VERIFIED_SOURCE`).
- **`spring://` URI**: `SpringApp::Startup()` распознаёт `spring://user:password@host:port` через `ParseSpringUri` и создаёт клиентский `CPreGame` с `isHost=false` без полного start script ([SpringApp.cpp:730](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L730) — `VERIFIED_SOURCE`).
- **`--server <ip>`**: в `SpringApp::Startup()`/`RunScript()` задаёт `clientSetup->hostIP` и `isHost=true` ([SpringApp.cpp:713](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L713) — `VERIFIED_SOURCE`).

## LAN, локальные соединения и loopback

| Класс | Назначение | Особенности | Источник |
|---|---|---|---|
| `CLocalConnection` | Связь `CGameServer` ↔ локальный клиент в одном процессе (singleplayer/host/replay) | Две статические очереди и `spring::mutex`; `CheckTimeout` всегда `false`; `GetFullAddress()="Localhost"`; не более двух экземпляров | [LocalConnection.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LocalConnection.h#L18), [LocalConnection.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LocalConnection.cpp#L16) |
| `CLoopbackConnection` | Внутренний канал `aiClientLinks[MAX_AIS]` (общие команды игрока/AI) | Возвращает отправленные пакеты обратно в очередь отправителя; без таймаута | [LoopbackConnection.h:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LoopbackConnection.h#L13) |
| `UDPConnection` | Реальный сетевой клиент/сервер | Chunk/ACK/NAK/CRC, таймауты, bandwidth, `netLossFactor` | [UDPConnection.h:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.h#L86) |

LAN-матч использует тот же UDP-транспорт; `HostIP` в скрипте хоста задаёт адрес bind, клиенты указывают `HostIP` этого хоста в своей секции `[GAME]`. `OnlyLocal=1`/`--only-local` — единственный способ полностью отключить сетевой сокет.

## Сжатие, шифрование, целостность

- Сжатие: только `NETMSG_GAMEDATA` сжимает start script через `zlib::deflate` и распаковывает через `zlib::inflate` ([GameData.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.cpp#L37) — `VERIFIED_SOURCE`). Остальные сетевые сообщения не сжимаются.
- Шифрование: отсутствует. Пароль игрока передаётся в `NETMSG_ATTEMPTCONNECT` в открытом виде; сервер вырезает `Password` из `setupText` перед рассылкой `NETMSG_GAMEDATA` (`StripGameSetupText`), но канал не защищён ([BaseNetProtocol.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L237), [GameServer.cpp:367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L367) — `VERIFIED_SOURCE`; риски — [../multiplayer/security.md](../multiplayer/security.md)).
- Демо-файлы сжимаются gzip (`gzopen(..., "wb9")`), но это не относится к онлайновому каналу ([DemoRecorder.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L37) — `VERIFIED_SOURCE`).

## Диагностика сети

- Включите `UDPConnectionLogDebugMessages=1` в `springsettings.cfg`, чтобы видеть статистику принятых frame-пакетов, размеры и checksum ([UDPConnection.cpp:406](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L406) — `VERIFIED_SOURCE`).
- `UDPConnection::Statistics()` печатает байты/пакеты, overhead, dropped/resent chunks, число обработанных chunks; вызывается в `CNetProtocol` при разрушении ([NetProtocol.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L37) — `VERIFIED_SOURCE`).
- `ServerLogInfoMessages`/`ServerLogDebugMessages` включают подробные логи сервера; `ServerSleepTime` влияет на задержку опроса сокета ([GameServer.cpp:69](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L69) — `VERIFIED_SOURCE`).
- В `Game.cpp` при `globalRendering->drawDebug` логируются `CTO` и размер очереди `clientNet->GetNumWaitingServerPackets()` ([Game.cpp:1488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1488) — `VERIFIED_SOURCE`).
- Для проблем desync см. [desync.md](desync.md).

??? info "Источники и проверка достоверности"

    Утверждения о `UDPConnection` и настройках проверены по pinned-коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`
    (`VERIFIED_SOURCE`), если рядом не указан иной статус.

    Основные файлы: `rts/System/Net/UDPConnection.{h,cpp}`, `UDPListener.{h,cpp}`, `Socket.{h,cpp}`,
    `LocalConnection.*`, `LoopbackConnection.*`, `rts/System/Net/ProtocolDef.*`, `rts/System/GlobalConfig.cpp`,
    `rts/Game/ClientSetup.cpp`, `rts/Net/Protocol/NetProtocol.cpp`, `rts/Net/GameServer.cpp`,
    `rts/Game/Game.cpp`, `rts/Game/GameSetup.cpp`, `rts/System/SpringApp.cpp`.

    Статусы: `VERIFIED_SOURCE` — проверено по исходникам, `DOCUMENTED` — по документации/комментариям,
    `PARTIAL` — подтверждено частично. Поведение проверялось чтением кода; сетевые запуски в рамках подготовки
    раздела не выполнялись.

## Связанные материалы

- [Desync: детерминизм и отладка](desync.md)
- [Multiplayer: обзор и проверка матча](../multiplayer/index.md)
- [Архитектура multiplayer-матча](../multiplayer/architecture.md)
- [Протокол и сообщения](../multiplayer/protocol.md)
- [Конфигурация движка](../configuration/engine-config.md)
- [Многопоточность](../multithreading/index.md)

## Следующий шаг

Разберитесь, как движок использует потоки и почему сеть и симуляция не ломают друг друга: [Многопоточность](../multithreading/index.md).

<div class="lesson-nav" markdown>

[← Multiplayer: обзор](../multiplayer/index.md){ .md-button }

[Далее: Многопоточность →](../multithreading/index.md){ .md-button .md-button--primary .lesson-next }

</div>
