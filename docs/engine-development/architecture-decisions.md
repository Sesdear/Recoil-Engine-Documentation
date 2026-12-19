# Ключевые архитектурные решения и компромиссы

> Источники: `rts/Game/Game.cpp`, `rts/Net/**`, `rts/System/Net/**`, `doc/site/content/articles/netcode-overview.markdown`,
> `rts/System/Sync/SyncChecker.*`, `rts/Lua/LuaHandle*`, `rts/Lua/LuaGarbageCollectCtrl.h`,
> `rts/System/Threading/ThreadPool.*`, `rts/System/MemPoolTypes.h`, `rts/Sim/**`,
> `rts/System/FileSystem/**`, `rts/System/LoadSave/**`, `rts/Game/PreGame.cpp`, `rts/System/SpringApp.cpp`.
> Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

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
