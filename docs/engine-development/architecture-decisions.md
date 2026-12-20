# Ключевые архитектурные решения и компромиссы

Страница собирает основные архитектурные решения Recoil Engine (lockstep-сеть, relay-сервер, детерминизм, пулы памяти, VFS, реплеи, сохранения и т.д.) и показывает, какие ограничения из них следуют для разработчика. Она нужна C++-разработчику перед крупным изменением, чтобы понять, почему нельзя точечно поменять сеть, симуляцию или память без учёта остальной архитектуры.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Сводная таблица решений

| # | Решение | Как реализовано | Плюсы | Компромиссы/ограничения | Источник |
|---:|---|---|---|---|---|
| 1 | **Input-relay lockstep, а не репликация состояния** | По сети идут только `NETMSG_COMMAND`/`SELECT`/`AICOMMAND*`/события; каждый клиент симулирует мир из входов | Малый трафик, маленькие реплеи, сервер не симулирует, легко воспроизводить баги | Нужна строгая детерминированность; maphack; нет mid-game snapshot/seek; desync ломает партию | `DOCUMENTED` netcode-overview; `VERIFIED_SOURCE` `GameServer.cpp:1239`, `NetCommands.cpp:607` |
| 2 | **Сервер — relay/координатор, не симулятор** | `CGameServer` не содержит `CUnitHandler`/`SimFrame`; `spring-dedicated` запускает только `CGameServer` | Хостинг дёшев, dedicated не требует контента/симуляции; один процесс на матч | Сервер не проверяет семантику команд/состояния; доверие клиентам; лимиты/валидация только по заголовкам/правам | `VERIFIED_SOURCE` `dedicated/main.cpp:111`, `GameServer.cpp:1067` |
| 3 | **Локальный клиент всегда через connection** | Хост/синглплеер использует `CLocalConnection` к своему `CGameServer`; клиент — `UDPConnection`/`CNetProtocol` | Единый путь клиента/хоста/реплея; локальный хост не имеет отдельного кода игры | Дополнительная очередь/поток `netcode` даже локально; нужно контролировать задержки/буфер | `VERIFIED_SOURCE` `PreGame.cpp:71`, `LocalConnection.h:18` |
| 4 | **Кадры задаёт сервер, клиент сглаживает очередь** | Сервер шлёт `NEWFRAME`/`KEYFRAME` (30 Гц × `internalSpeed`); клиент копит/потребляет очередь (`UseNetMessageSmoothingBuffer`, `msgProcTimeLeft`) | Контроль темпа/скорости; устойчивость к jitter; догон после загрузки/переподключения | Дополнительная задержка (несколько кадров), сложность timing/интерполяции, зависимость от CPU клиентов (lag protection) | `VERIFIED_SOURCE` `GameServer.cpp:2662`, `NetCommands.cpp:161` |
| 5 | **Детерминизм C++/Lua через streflop, `SYNCCHECK` и ограничения Lua** | `SyncedPrimitive`/`gsRNG`; synced Lua без `dofile`/`raw*`/GC-глобалов, `pairs/next` с warning; `good_fpu_control_registers`; `NETMSG_SYNCRESPONSE`/`CheckSync`; CI `synctest`/`streflop-float-test` | Ловит desync; совместимость x86-64/ARM64; детерминированные реплеи | Сложность разработки; нельзя использовать стандартные FP/неупорядоченные контейнеры/время в synced-логике; проверка только по checksum, не причина | `VERIFIED_SOURCE` `SyncChecker.h:20`, `LuaHandleSynced.cpp:444`, `GameServer.cpp:617` |
| 6 | **Раздельные synced/unsynced Lua-состояния и ручной GC** | `CSplitLuaHandle` (два `CLuaHandle`); `CLuaHandle::L_GC`; `CollectGarbage` с квантованием, GC остановлен вне него | Изоляция UI/рендера от симуляции; контроль времени GC и sync-детерминизма | Два состояния/памяти на LuaRules/LuaGaia; сложность API (`SYNCED`, `SendToUnsynced`, `CallAsTeam`), GC-паузы нужно тюнить | `VERIFIED_SOURCE` `LuaHandleSynced.h:18`, `LuaHandle.cpp:147`, `LuaHandle.cpp:4442` |
| 7 | **Один главный поток для sim и draw; параллелизм — внутри фаз** | `SpringApp::Update` → `Update`/`Draw` последовательно; `for_mt`/`for_mt_chunk` для гомогенных проходов; QTPFS `for_mt_background` | Простая модель синхронизации/GL; предсказуемость; масштабирование CPU | Sim и draw не перекрываются; ограничение пропускной способности главного потока; сложность с потокобезопасностью Lua/GL/путей | `DOCUMENTED` `ENGINE_PERFORMANCE.md`; `VERIFIED_SOURCE` `SpringApp.cpp:884`, `ThreadPool.h:770` |
| 8 | **Фиксированные лимиты и пулы объектов** | `MAX_UNITS=32000`, `MAX_FEATURES=32000`, `MAX_PROJECTILES=128000`, `UnitMemPool`/`FeatureMemPool`/`ProjMemPool`/`WeaponMemPool`, inline-буферы `CUnit` | Нет частых аллокаций, предсказуемая память, локальность | Большой статический резерв (особенно `WeaponMemPool`), нельзя превышать лимиты; `StaticMemPool` переполнение — assert/UB | `VERIFIED_SOURCE` `GlobalConstants.h:114`, `WeaponMemPool.h:15` |
| 9 | **Глобальные allocator-обёртки: mimalloc + smmalloc + пулы** | `USE_MIMALLOC` (default ON) переопределяет `new/delete`; `smmalloc` для `LuaMemPool`; `MemPoolTypes.h` для объектов | Быстрый общий allocator, контроль Lua-памяти, меньше фрагментации | Дополнительная сложность/зависимости; ASAN/Valgrind требуют интеграции; пулы скрывают ошибки доступа | `VERIFIED_SOURCE` `MemoryOverride.cpp:125`, `LuaMemPool.h:53` |
| 10 | **Собственный бинарный протокол поверх UDP с chunks/ACK/NAK/CRC** | `RawPacket`/`ProtocolDef`, `UDPConnection` (chunks 254, ACK/NAK, 8-бит CRC, MTU/bandwidth/loss) | Контроль над форматом/фрагментацией; UDP без TCP-задержек; простая реализация | Нет шифрования/аутентификации, слабая CRC; протокол/версия жёстко связаны с движком; сложность надёжности/переподключения | `VERIFIED_SOURCE` `UDPConnection.cpp:524`, `BaseNetProtocol.cpp:615` |
| 11 | **VFS-архивы и SHA-512 хэши** | `CVFSHandler` секции Mod/Map/Base/Menu; `CArchiveLoader` (.sdp/.sdd/.sdz/.sd7/.sdv); `CArchiveScanner` с кэшем и SHA-512 (single/complete) | Моды/мутаторы/карты накладываются без копирования; проверка контента; tools (`unitsync`/`pr-downloader`) | Нужно управлять порядком/кэшем; хэширование больших архивов дорого (параллелится); несовпадение версий/архивов = desync/отказ | `VERIFIED_SOURCE` `VFSHandler.cpp:132`, `ArchiveScanner.h:130` |
| 12 | **Реплей = поток пакетов + start script** | `CDemoRecorder`/`CDemoReader`, gzip `.sdfz`, `CGameServer(hostDemo)` проигрывает пакеты | Маленькие реплеи, автоматически воспроизводят ту же симуляцию | Нет seek/снапшотов; зависит от версии/контента; sync-ошибки ловятся, но не исправляются; `StartSkip` отключён | `VERIFIED_SOURCE` `DemoReader.cpp:117`, `PreGame.cpp:485` |
| 13 | **Сохранения — несовершенный снапшот (creg/Lua)** | `CCregLoadSaveHandler`/`CLuaLoadSaveHandler`; `PostLoad` устанавливает паузу; `LoadBadSaves` | Позволяет продолжить одиночную/сетевую игру с сохранения | Не гарантирует идентичность при продолжении с теми же входами; не используется для mid-game join/replay-seek | `DOCUMENTED` netcode-overview; `VERIFIED_SOURCE` `LoadSaveHandler.cpp:13`, `GameServer.cpp:303` |
| 14 | **Lobby/matchmaking вне движка** | Движок принимает start script/`spring://`; LuaMenu — UI; `AutohostInterface` — отдельный UDP-канал | Гибкость: любой лобби-клиент/сервис; движок не привязан к BAR | Нужны внешние unitsync/pr-downloader/lobby; autohost-канал не аутентифицирован | `DOCUMENTED` technicalities-of-starting-a-match; `VERIFIED_SOURCE` `SpringApp.cpp:704`, `AutohostInterface.cpp:24` |
| 15 | **Две системы команд (`Action` и `Command`) и реестр executor'ов** | Текстовые `/commands` → `IActionExecutor` (synced/unsynced); приказы юнитам → `Command`/`CCommandQueue`/`CCommandAI`; `commandBlacklist` на сервере | Гибкое расширение без пересборки ядра (Lua/конфиг), явное разделение UI-команд и приказов | Дублирование понятий, пул executor'ов 64 КБ, легко перепутать synced/unsynced и серверные ограничения | `VERIFIED_SOURCE` `IActionExecutor.h:35`, `IGameCommands.h:16`, `CommandAI.h:19` |
| 16 | **DEFTAG-инфраструктура внедрена частично** | `WeaponDef` использует `WEAPONTAG`/`DEFTAG`/`DefType`; `UnitDef`/`FeatureDef`/`MoveDef` читают `LuaTable` вручную | Гибкие метаданные/`--list-def-tags` для оружия; ручной разбор привычен для остальных | Неоднородность API/подхода, риск неверных ожиданий при добавлении тегов | `VERIFIED_SOURCE` `WeaponDef.cpp:22`, `UnitDef.cpp:274` |

## 2. Диаграмма причинно-следственных связей

```mermaid
flowchart TB
  L["Выбран input-relay lockstep"] --> D["Требуется строгая детерминированность"]
  D --> FP["streflop + SYNCCHECK + synctest"]
  D --> LS["Synced/unsynced Lua split + собственный GC"]
  D --> ORD["Фиксированный порядок SimFrame"]
  L --> NOSNAP["Нет снапшотов состояния"]
  NOSNAP --> REPLAY["Реплей = поток входов/пакетов"]
  NOSNAP --> NOJOIN["Mid-game join только догоном packetCache"]
  NOSNAP --> SAVE["Сохранения не идеальны"]
  L --> MAPHACK["Все клиенты знают полное состояние → maphack возможен"]
  SRV["Relay-сервер без симуляции"] --> CHEAP["Дешёвый хостинг/dedicated"]
  SRV --> TRUST["Сервер не проверяет семантику команд"]
  TRUST --> ANTICHI["Полноценный античит невозможен"]
  MAIN["Один main-поток sim/draw"] --> MT["for_mt только внутри фаз"]
  MAIN --> GLSAFE["GL только в main/CLoadLock"]
  POOLS["Фиксированные пулы/лимиты"] --> MEM["Предсказуемая память, но жёсткие MAX_*"]
```

## 3. Что из этого следует для разработчика

1. **Не пытайтесь добавить снапшоты/репликацию состояния точечно** без пересмотра архитектуры сети/реплеев: это
   затронет `CGameSetup`, `CGameServer`, `CGame::Load`, `CDemo*`, Lua state serialization и безопасность.
2. **Изменения симуляции** должны сохранять детерминизм и совместимость с `synctest`/`streflop`; см.
   [modifying-simulation.md](modifying-simulation.md).
3. **Оптимизации** должны уважать модель «один main-поток, гомогенный `for_mt`, QTPFS как исключение»; см.
   `coding-agents/ENGINE_PERFORMANCE.md` и [../multithreading/index.md](../multithreading/index.md).
4. **Безопасность** — доверие к моду и клиенту; не полагайтесь на `fullRead`/LOS как защиту; см.
   [../multiplayer/security.md](../multiplayer/security.md).
5. **Совместимость** — взвешивайте по `coding-agents/BACKWARDS_COMPATIBILITY.md` и [backward-compatibility.md](backward-compatibility.md);
   для Lua API используйте `Engine.FeatureSupport`/новые поля.

## 4. Известные ограничения/пробелы (по состоянию на 2026.11.11)

- `StartSkip`/`EndSkip` в клиенте отключены (`#if 0`), серверный `SkipTo` не образует полноценного seek
  ([Game.cpp:2074](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2074) — `VERIFIED_SOURCE`).
- `SYNCCHECK` проверяет только хэш присваиваний synced-типов; не все synced-данные обёрнуты в `SyncedPrimitive`,
  а сырые C++-поля/контейнеры могут не попадать в checksum напрямую (см. [../networking/desync.md](../networking/desync.md)).
- `StaticMemPool` не проверяет переполнение в release-коде; `packetCache` не ограничен по памяти; `WhiteListAdditionalPlayers`
  не используется; `DEFTAG` не применён к `UnitDef`/`FeatureDef`/`MoveDef`.
- `LoadingMT`/`glThreadSupport` — экспериментальные; транспорт не шифруется; античита нет; mid-game join
  ограничен spectator-догоном.
- Сборка/тесты/бенчмарки при подготовке не запускались; выводы о производительности не измерялись.

## 5. Типичные ошибки

| Ошибка | Последствие | Как избежать |
|---|---|---|
| Точечно добавить снапшот/репликацию состояния | Затрагивает `CGameSetup`, `CGameServer`, `CGame::Load`, демо, Lua-сериализацию и безопасность | Не пытайтесь без пересмотра архитектуры сети/реплеев; см. [modifying-simulation.md](modifying-simulation.md) |
| Оптимизировать, нарушая модель «один main-поток + гомогенный `for_mt`» | Гонки/десинк/сложность синхронизации | Сверяйтесь с `coding-agents/ENGINE_PERFORMANCE.md` и [../multithreading/index.md](../multithreading/index.md) |
| Полагаться на `fullRead`/LOS как на защиту | В RTS lockstep все клиенты знают состояние; maphack возможен | См. [../multiplayer/security.md](../multiplayer/security.md) |
| Считать `SYNCCHECK` полной проверкой всех synced-данных | Проверяются только присваивания обёрнутых `SyncedPrimitive`; сырые поля могут не попадать в checksum | Проверяйте новые synced-поля и используйте обёртки/тесты, см. [../networking/desync.md](../networking/desync.md) |
| Менять `DEFTAG`/`UnitDef` без учёта состояния | `DEFTAG` внедрён только для `WeaponDef`; `UnitDef`/`FeatureDef`/`MoveDef` читают `LuaTable` вручную | См. [adding-definition-tag.md](adding-definition-tag.md) |
| Забыть про `StaticMemPool`/`packetCache` | Переполнение/рост памяти в длинных матчах | Учитывайте лимиты пулов и `packetCache` (`VERIFIED_SOURCE`/`DOCUMENTED`) |

## 6. Связанные материалы

- [../introduction/architecture-overview.md](../introduction/architecture-overview.md) — вводный обзор архитектуры.
- [../engine-internals/index.md](../engine-internals/index.md) и [../engine-internals/subsystem-interactions.md](../engine-internals/subsystem-interactions.md) — карта подсистем и их взаимодействие.
- [modifying-simulation.md](modifying-simulation.md), [modifying-rendering.md](modifying-rendering.md), [modifying-pathfinding.md](modifying-pathfinding.md) — практические ограничения по подсистемам.
- [backward-compatibility.md](backward-compatibility.md) — следствия для версионирования и совместимости.
- [../networking/desync.md](../networking/desync.md), [../multiplayer/security.md](../multiplayer/security.md), [../multiplayer/architecture.md](../multiplayer/architecture.md).
- [../multithreading/index.md](../multithreading/index.md), [../memory-management/index.md](../memory-management/index.md).

## Следующий шаг

[Изучить структуру исходников и цели сборки →](source-organization.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Game/Game.cpp`, `rts/Net/**`, `rts/System/Net/**`, `doc/site/content/articles/netcode-overview.markdown`, `rts/System/Sync/SyncChecker.*`, `rts/Lua/LuaHandle*`, `rts/Lua/LuaGarbageCollectCtrl.h`, `rts/System/Threading/ThreadPool.*`, `rts/System/MemPoolTypes.h`, `rts/Sim/**`, `rts/System/FileSystem/**`, `rts/System/LoadSave/**`, `rts/Game/PreGame.cpp`, `rts/System/SpringApp.cpp`.

    Ключевые ссылки: [GameServer.cpp:1239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1239), [NetCommands.cpp:607](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L607), [dedicated/main.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L111), [GameServer.cpp:1067](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1067), [LocalConnection.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LocalConnection.h#L18), [SpringApp.cpp:884](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L884), [Game.cpp:2074](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2074), [GlobalConstants.h:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114), [UDPConnection.cpp:524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L524), [VFSHandler.cpp:132](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L132), [PreGame.cpp:485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L485), [IActionExecutor.h:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IActionExecutor.h#L35), [IGameCommands.h:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IGameCommands.h#L16), [CommandAI.h:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.h#L19), [WeaponDef.cpp:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L22), [UnitDef.cpp:274](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L274), [MemoryOverride.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp#L125), [LuaMemPool.h:53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.h#L53), [SyncChecker.h:20](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncChecker.h#L20), [LuaHandleSynced.cpp:444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L444), [GameServer.cpp:617](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L617), [LuaHandleSynced.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L18), [LuaHandle.cpp:147](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L147), [LuaHandle.cpp:4442](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4442), [GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662), [NetCommands.cpp:161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L161), [ThreadPool.h:770](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L770), [WeaponMemPool.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponMemPool.h#L15), [GameServer.cpp:303](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L303), [LoadSaveHandler.cpp:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LoadSaveHandler.cpp#L13), [SpringApp.cpp:704](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L704), [AutohostInterface.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/AutohostInterface.cpp#L24), [ArchiveScanner.h:130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.h#L130).

    Статус: архитектурные решения и ссылки — `VERIFIED_SOURCE`; обзорные материалы (`netcode-overview`, `ENGINE_PERFORMANCE`, `BACKWARDS_COMPATIBILITY`) — `DOCUMENTED`; сборка/тесты/бенчмарки не запускались.
