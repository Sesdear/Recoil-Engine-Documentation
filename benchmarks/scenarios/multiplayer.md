# Сценарий: мультиплеер и сеть (`multiplayer`)

**Назначение:** измерить поведение движка при сетевой игре: нагрузку сети,
догон симуляции, задержки, стабильность sync и стоимость dedicated-сервера.

**Статус:** шаблон; запусков не было (`PARTIAL`). Сетевые параметры и
поведение подтверждены по исходникам (`VERIFIED_SOURCE`), но реальные
измерения требуют нескольких клиентов/сервера.

## Что проверяется

- Пропускная способность и размер пакетов при массовых приказах/событиях.
- Влияние `UseNetMessageSmoothingBuffer`, `MinDrawFPS`, `MinSimDrawBalance`,
  `Link*` лимитов, `NetworkLossFactor`, `NetworkTimeout`.
- Поведение при джиттере/потерях (эмуляция сети внешними средствами).
- Нагрузка `spring-dedicated` (только ретрансляция, без симуляции) против
  `spring-headless` как хоста (симулирует).

## Параметры

| Параметр | Рекомендуемые серии | Комментарий |
|---|---|---|
| Клиенты | 2 / 4 / N | реальные процессы или сетевые namespace/эмулятор |
| Хост | `spring`/`spring-headless` (симулирует) или `spring-dedicated` (не симулирует) | см. headless/dedicated docs |
| Карта/игра | фиксированные, одинаковые у всех | checksum обязательны |
| `bench_count` | умеренное число юнитов/приказов | не перегружать пакеты |
| `UseNetMessageSmoothingBuffer` | true (default) / false | влияет на лаг/джиттер |
| `LinkOutgoingBandwidth` | 65536 (default), меньшие/большие | байт/с на пользователя |
| `LinkIncomingSustainedBandwidth` / `PeakBandwidth` | 2048 / 32768 (default) | лимиты входящей полосы |
| `LinkIncomingMaxPacketRate` / `MaxWaitingPackets` | 64 / 512 (default) | защита от command spam |
| `NetworkLossFactor` | 0 (default) | применяется при создании соединения |
| `NetworkTimeout` / `InitialNetworkTimeout` | 120 / 30 (default) | таймауты |
| Внешняя сеть | 0 мс / эмуляция задержки/потерь | `tc netem` и т.п. (внешний инструмент) |

Значения: [`GlobalConfig.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L11-L74).
Live-изменение части сетевых параметров поддерживается
(`Engine.FeatureSupport.liveConfigChanges`, PR 3547).

## Как запускать

1. Подготовьте данные с одинаковыми архивами игры/карты у всех участников.
2. Запустите хост (`spring-dedicated` или `spring-headless` с start script
   `[GAME] IsHost=1`) и клиентов с `HostIP`/`HostPort` (см.
   [../../docs/configuration/start-scripts.md](../../docs/configuration/start-scripts.md)
   и `doc/site/content/articles/start-script-format.md`).
3. Запустите сценарий с юнитами/приказами (runner-гаджет можно адаптировать:
   его synced-часть выполняется на всех клиентах; `bench_unit`/`bench_count`
   должны быть одинаковыми в start script).
4. Для воспроизводимого теста без сетевых сокетов используйте `--only-local`
   (для просмотра реплеев/локальных запусков) — но это не заменяет
   многоклиентский тест.

## Что измерять

| Метрика | Инструмент |
|---|---|
| Входящая/исходящая полоса, пакеты/с | системный монитор, логи сети (`LogClientData`, `UDPConnectionLogDebugMessages`, `ServerLogInfoMessages`) |
| Задержка/джиттер, отставание от сервера | `/info`, `Spring.GetPlayerInfo`, время догона в `infolog` (`L_DEBUG` сообщения `currTimeOffset` и др.) |
| Sync checksum | `Spring.GetPrevFrameSyncChecksum()` (если `Platform.hasSyncChecksums`), `--sync-version` |
| Sim/draw производительность | `/debug`, `benchmark_results.csv`, Tracy |
| Нагрузка dedicated | CPU/RAM процесса `spring-dedicated` |

## Как фиксировать

- Одинаковые: версия/`--sync-version`, архивы и checksum, `modoptions`,
  `[MODOPTIONS]`, `FixedRNGSeed`, настройки сети.
- Указывайте топологию (localhost/LAN/WAN), задержки/потери, число клиентов,
  роль dedicated/headless, кто хост.
- Проверяйте отсутствие desync (см.
  [../../docs/networking/desync.md](../../docs/networking/desync.md)) и
  сохраняйте `infolog.txt` всех участников.
- Заполняйте [../RESULTS_TEMPLATE.md](../RESULTS_TEMPLATE.md).

## Ограничения

- `spring-dedicated` не симулирует игру — он не подходит для измерения
  sim-нагрузки, но подходит для проверки ретрансляции/сети
  ([`headless-and-dedicated.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/headless-and-dedicated.md)).
- Задержка/потери в реальной сети непредсказуемы; без эмуляции сети результаты
  трудно воспроизводить (`PARTIAL`).
- В headless-хосте виджеты работают, но рендер отсутствует; на клиентах с
  окном добавляется CPU/GPU-шум.
- Тест требует реального игрового/сетевого окружения; в текущем наборе он не
  выполнялся.

## Связанные разделы

- [../../docs/configuration/springsettings.md](../../docs/configuration/springsettings.md)
- [../../docs/networking/desync.md](../../docs/networking/desync.md)
- [../../docs/multiplayer/index.md](../../docs/multiplayer/index.md)
- [../../docs/performance/level3-engine-settings.md](../../docs/performance/level3-engine-settings.md)
