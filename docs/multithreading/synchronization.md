# Синхронизация и потокобезопасность

Страница описывает примитивы синхронизации Recoil Engine `2026.11.11`, реальные блокировки движка и правила безопасной работы из C++ и Lua. Она нужна разработчику движка или мода, который добавляет фоновую задачу, трогает VFS/сеть/звук или хочет понять, почему возникает дедлок. Утверждения сверены с pinned-коммитом `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Базовые примитивы (`spring::*`)

`rts/System/Threading/SpringThreading.h` определяет платформенные псевдонимы:

| Псевдоним | Linux | Windows | macOS/иные |
|---|---|---|---|
| `spring::mutex` | `spring_futex` (futex-мьютекс, `rts/System/Platform/Linux/Futex.*`) | `CriticalSection` (Win) | `std::mutex` |
| `spring::recursive_mutex` | `std::recursive_mutex` | `CriticalSection` | `std::recursive_mutex` |
| `spring::signal` | `linux_signal` (futex + atomic `sleepers`/`gen`) | `win_signal` | `mac_signal` |
| `spring::condition_variable` | `std::condition_variable_any` (Linux) / `std::condition_variable` | `std::condition_variable_any` | `std::condition_variable` |
| `spring::thread` | `std::thread` | `std::thread` | `std::thread` |
| `spring::spinlock` | TTAS spinlock: `exchange(acquire)` + `load(relaxed)` + `_mm_pause()`, `unlock` — `store(false, release)` | то же | то же |
| `spring::barrier` | мьютекс + condition_variable_any, decrement `_count`, `notify_all` при 0 | — | — |

([SpringThreading.h:32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/SpringThreading.h#L32), [SpringThreading.h:108](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/SpringThreading.h#L108), [SpringThreading.h:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/SpringThreading.h#L141) — `VERIFIED_SOURCE`.)

- `spring::WrappedSync<Mutex>` (`WrappedSync.h`) — «переключаемая» блокировка: содержит два мьютекса
  (`spring::noop_mutex` и заданный `Mutex`), выбор по `needThreadSafety`; даёт `GetScopedLock()`/`GetUniqueLock()`.
  Используется для `CLoadLock` и `CModelsLock`, чтобы отключать блокировку в однопоточном режиме
  ([WrappedSync.h:8](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/WrappedSync.h#L8) — `VERIFIED_SOURCE`).
- `Recoil::AtomicFirstIndex<T>` (`AtomicFirstIndex.hpp`) — битовая маска занятых слотов с CAS
  (`compare_exchange_weak(acq_rel/relaxed)`) и `ScopedResource`; может использоваться для захвата индекса потока
  без блокировки; RAII-освобождение через `fetch_and(release)` ([AtomicFirstIndex.hpp:8](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/AtomicFirstIndex.hpp#L8) — `VERIFIED_SOURCE`).
- `linux_signal::notify_all(const int min_sleepers = 1)` — пробуждение спящих потоков; в `ThreadPool`
  `NotifyWorkerThreads(force, async)` вызывает
  `newTasksSignal[async].notify_all((GetNumThreads() - 1) * (1 - force))`: при `force=false` уведомление
  происходит только если число спящих достигает `GetNumThreads()-1` (оптимизация, чтобы не делать syscall
  пробуждения при каждом добавлении задачи) ([ThreadPool.cpp:365](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L365), [Futex.h:68](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Linux/Futex.h#L68) — `VERIFIED_SOURCE`).
- `std::atomic` применяется для счётчиков/флагов: например, `ITaskGroup` (`remainingTasks`, `wantedThread`,
  `taskPoolMask`, `inTaskQueue`, `execLoopDone`), `CGameServer` (`gameHasStarted`, `generatedGameID`,
  `reloadingServer`, `quitServer`), `CNetProtocol::keepUpdating`, `FileSystemInitializer::initSuccess/initFailure`,
  `ThreadPool` очереди/`CTaskGroup::curtask/ctr`, `CLocalConnection` статические экземпляры. Порядки памяти:
  `relaxed` для счётчиков/`ctr`, `acquire`/`release` для публикации/ожидания (`compare_exchange` в
  `AtomicFirstIndex`, `exchange(acquire)` в spinlock), `fetch_add/sub` с `memory_order_release` в task group
  ([ThreadPool.h:360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L360), [ThreadPool.h:424](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L424) — `VERIFIED_SOURCE`).
- Очереди ThreadPool: по умолчанию `moodycamel::ConcurrentQueue` (`rts/System/ConcurrentQueue.h`), при
  `#define USE_BOOST_LOCKFREE_QUEUE` — `boost::lockfree::queue` (закомментировано в `ThreadPool.cpp`);
  индексы `taskQueues[2][MAX_THREADS]` (`[async]`), дополнительный `taskQueuesSyncBackground[2][MAX_THREADS]`
  ([ThreadPool.cpp:36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L36) — `VERIFIED_SOURCE`).

## 2. Реальные блокировки в движке

| Блокировка | Тип | Защищает | Где берётся | Источник |
|---|---|---|---|---|
| `CLoadLock` | `WrappedSync` + `CLoadLockMtx` (recursive mutex, счётчик для загрузочного потока) | смену текущего GL-контекста (`MakeCurrentContext(false/true)`) и multisampling | `SpringApp::Update` вокруг `Draw`, `CGame` load/render, `CCompile`/загрузчики моделей | [LoadLock.h:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadLock.h#L10), [SpringApp.cpp:904](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L904) |
| `CModelsLock` | `WrappedSyncRecursiveMutex` | загрузку/подготовку моделей при MT/загрузке | `CWorldDrawer::InitPost` (`SetThreadSafety(true)`), `ModelsMemStorage` | [ModelsLock.h:5](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelsLock.h#L5), [WorldDrawer.cpp:81](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L81) |
| `CGameServer::gameServerMutex` | `spring::recursive_mutex` (mutable) | состояние сервера (`players`, `serverFrameNum`, `packetCache`, `BindConnection`, `CreateNewFrame` при вызове не из серверного потока) | `CGameServer::UpdateLoop`, `PostLoad`, `AddLocalClient`, `CreateNewFrame(!fromServerThread)`, `BindConnection`-окружение | [GameServer.h:260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L260), [GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798), [GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662) |
| `CNetProtocol::serverConnMutex` | `spring::spinlock` | `serverConnPtr` (`Send`, `GetData`, `Peek` — без lock в комментарии, `DeleteBufferPacketAt`, `Update`, `Close`) | `CNetProtocol` методы; heartbeat-поток во время загрузки | [NetProtocol.h:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.h#L86), [NetProtocol.cpp:129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L129) |
| `CLocalConnection::mutexes[2]` | `spring::mutex` | статические очереди пакетов локального соединения | `SendData`/`GetData`/`Peek`/`DeleteBufferPacketAt`/`GetPacketQueueSize`/`Close` | [LocalConnection.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/LocalConnection.cpp#L16) |
| `vfsMutex` | `spring::recursive_mutex` | `CVFSHandler` (`files`, `archives`, `GetGlobalInstance`, `AddArchive`, `HasArchive`, `GetFileData`, ...) | все публичные методы VFSHandler (кроме внутренних вызовов под уже взятой блокировкой) | [VFSHandler.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L34) |
| `scannerMutex` | `spring::recursive_mutex` | `CArchiveScanner` | `ArchiveScanner.cpp:387` (методы сканера) | [ArchiveScanner.cpp:387](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L387) |
| `ZipArchive::archiveLock`, `SevenZipArchive::archiveLock` | `spring::mutex` (inline static) | операции конкретного архива | `rts/System/FileSystem/Archives/ZipArchive.h:70`, `SevenZipArchive.h:69` | `VERIFIED_SOURCE` |
| `BufferedArchive::mutex` | `spring::spinlock` | буфер архива | `BufferedArchive.h:34` | `VERIFIED_SOURCE` |
| `soundMutex` | `spring::recursive_mutex` (глобальная) | OpenAL-объекты/списки `CSound`, `AudioChannel` | почти все методы `CSound`/`AudioChannel`; звуковой поток `Update` | [Sound.cpp:49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L49), [Sound.cpp:876](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L876) |
| `demoMutex` | `spring::mutex` | статические `demoStreams[2]` | `CDemoRecorder` ctor/WriteDemoFile | [DemoRecorder.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L34) |
| `observerMutex` | `spring::mutex` | `ConfigHandlerImpl` callbacks/changedValues | `ConfigHandler.cpp:349`, `:355` | `VERIFIED_SOURCE` |
| `HAPFS`: `cacheAccessLock`, `pathMapUpdate` | `std::mutex` | кэш `PathingState`, обновление path map | `HAPFS/PathingState.h:156`, `HAPFS/PathManager.h:270` | `VERIFIED_SOURCE` |
| `QTPFS::loadMessageMutex`, `std::atomic<bool> loading`, `std::atomic<bool> settingsDirty` | `spring::mutex`/atomics | сообщения загрузки QTPFS, флаг загрузки, флаг перечитывания настроек SceneTarget | `QTPFS/PathManager.cpp:121`, `SceneTarget.h` | `VERIFIED_SOURCE` |
| `GroundMoveType::geometryLock` | `spring::spinlock` | геометрия `GroundMoveType` | `GroundMoveType.cpp:57` | `VERIFIED_SOURCE` |
| `CProjectile::mut` | `spring::mutex` (inline static) | общий мьютекс в `ExplosionGenerator` (взят с `defer_lock` в отдельных местах) | `Projectile.h:137`, `ExplosionGenerator.cpp:474` | `VERIFIED_SOURCE` |
| `Watchdog::wdmutex` | `spring::mutex` | реестр потоков watchdog | `Watchdog.cpp:31` | `VERIFIED_SOURCE` |
| `TimeProfiler` mutex | `spring::mutex` | профилировщик | `TimeProfiler.cpp:17` | `VERIFIED_SOURCE` |
| `std::atomic`/`locking` в `CGameServer` | атомарные флаги `gameHasStarted`, `generatedGameID`, `reloadingServer`, `quitServer` | межпоточное чтение `HasStarted/HasGameID/HasFinished` | `GameServer.h:263` | `VERIFIED_SOURCE` |
| `CFileHandler` | без блокировки VFS на каждое чтение | потокобезопасен для чтения, пока архивы не меняются | `FileHandler.h:19` | `VERIFIED_SOURCE` |

> `CLoadLock` — важный частный случай: его `lock()` берёт `std::recursive_mutex mtx`, ведёт счётчик захватов
> для текущего потока (`IsGameLoadThread()`), при первом захвате вызывает `globalRendering->MakeCurrentContext(false)`
> и `ToggleMultisampling()`, при последнем — `MakeCurrentContext(true)`. Поэтому вложенный захват в одном потоке
> корректен, а в разных потоках сериализуется ([LoadLock.h:14](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadLock.h#L14) — `VERIFIED_SOURCE`).

## 3. Deadlock-профилактика и порядок блокировок

В коде нет формальной документации порядка блокировок, но фактическая дисциплина такова:

1. **Не удерживайте `gameServerMutex` при вызове клиентского/рендерного кода.** Серверный поток держит его
   только вокруг `ServerReadNet()`/`Update()`; `CreateNewFrame` из главного потока берёт его отдельно (и не
   вызывает обратно в серверный поток). `Broadcast()`/`SendData()` работают с неблокирующими очередями
   `CConnection` (`UDPConnection::SendData` лишь кладёт `RawPacket` в `outgoingData`, без мьютекса — вызовы
   должны идти из одного потока или под внешней синхронизацией; для `CLocalConnection` есть свой mutex).
2. **`CLoadLock` вокруг GL-операций** — не вызывайте `CGame::Load`/`Draw` в обход `CLoadLock` при `LoadingMT`;
   не пытайтесь брать другие блокировки, удерживая `CLoadLock`, дольше необходимого (в `LoadScreen` под ним
   создаётся `LuaIntro`, в `Game::LoadLua` — загрузка LuaUI).
3. **`CModelsLock`** берётся внутри загрузки моделей/`ModelsMemStorage`; код, который уже держит `CLoadLock`,
   может брать `CModelsLock` (порядок `CLoadLock → CModelsLock`), обратный порядок не используется.
4. **`serverConnMutex` (spinlock)** — короткая критическая секция вокруг операций с `CConnection`; внутри неё
   нельзя делать долгие операции/блокировки (спинлок не спит). `CNetProtocol::UpdateLoop` и главный поток
   используют один и тот же мьютекс.
5. **`vfsMutex`/`scannerMutex`** — рекурсивные, но не вкладывайте в них загрузку/рендер; `CFileHandler` использует
   VFS-архивы без захвата `vfsMutex` (комментарий в `VFSHandler.cpp`: VFS не должен меняться во время чтения).
6. **`soundMutex`** — рекурсивная; звуковой поток каждые 33 мс берёт её в `Update()`, главный поток — в
   `NewFrame`/`PlaySound`/`UpdateListener`/`PitchAdjust`; не вызывайте из-под неё Lua/рендер.
7. **ThreadPool**: `WaitForFinished` может выполняться из рабочего потока (вложенный `for_mt`), при этом он
   помогает исполнять другие задачи (`DoTask`) — это допустимо, но нельзя блокироваться на внешнем мьютексе,
   который держит поток, ожидающий завершения вашей задачи. В `AsyncTask` `WaitForFinished` не используется;
   результат получают через `std::shared_future`.
8. **Правило для C++**: не используйте `spring::mutex`/`std::mutex` в signal handler; не берите блокировки в
   порядке, отличном от существующего; для новых общих структур документируйте, кто держит блокировку и в каком
   потоке она создаётся/уничтожается.

## 4. Thread-safety для модов и C++-разработчиков

### Lua и симуляция

- **Lua (synced/unsynced)** — не потокобезопасен: все `lua_State` вызываются в главном потоке (или в потоке
  загрузки для `LuaIntro`/загрузочных call-in; в `LuaRules`/`LuaGaia` синхронизация обеспечивается движком).
  Никогда не вызывайте `Spring.*`/`Script.*` из `for_mt`/рабочих потоков.
- **Симуляция**: `for_mt` внутри `SimFrame` должен работать только с независимыми элементами и не менять
  разделяемые synced-поля без последующей детерминированной сборки; избегайте гонок при записи в `std::vector`
  (только чтение/запись по индексу, без `push_back`), не используйте `std::unordered_map` для synced-итерации.
  В debug-сборке `DEBUG_SYNC_MT_CHECK` ассертит, что `CSyncChecker::Sync()` вызывается только в потоке 0
  ([SyncChecker.cpp:25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncChecker.cpp#L25) — `VERIFIED_SOURCE`).

### Рендер, сеть, VFS и атомики

- **GL/рендер**: только главный поток (или `CLoadLock`-контекст загрузки); не вызывайте `LuaOpenGL`/`gl*` из
  `ThreadPool::Enqueue`/`for_mt`.
- **Сеть**: серверный поток `netcode` и главный клиентский поток общаются через очереди `CConnection` и мьютексы;
  не читайте/не меняйте `CGameServer`/`CNetProtocol` напрямую из сторонних потоков.
- **VFS**: после `PreGame` архивы не должны добавляться/удаляться, пока другие потоки читают через
  `CFileHandler`; для новых фоновых загрузчиков используйте `CLoadLock`/VFS API с блокировкой.
- **`std::atomic` memory orders**: для флагов «готово/записано» используйте `release` при записи и `acquire` при
  чтении; для статистических счётчиков допустим `relaxed`; не смешивайте `volatile` и атомики.

## 5. Типичные ошибки

| Ошибка | Причина | Как избежать |
|---|---|---|
| Вызов `Spring.*`/Lua из рабочего потока или `for_mt` | `lua_State` не потокобезопасен | Lua — только главный поток; результат вычислений возвращайте через данные |
| Повторный вход в `serverConnMutex` | Это `spinlock`, а не рекурсивный мьютекс | Не вызывайте методы `CNetProtocol` повторно под тем же локом |
| Долгая работа под `serverConnMutex`/`CLoadLock` | Спинлок не спит, а загрузочный лок сериализует GL-потоки | Держите критические секции короткими |
| Взятие `CModelsLock` до `CLoadLock` | Нарушение фактического порядка `CLoadLock → CModelsLock` | Соблюдайте порядок; не берите новые блокировки под чужими |
| Чтение VFS во время замены архивов | `CFileHandler` не берёт `vfsMutex` на каждое чтение | Не меняйте VFS после `PreGame`; синхронизируйте загрузчики |
| `push_back`/`std::unordered_map` в `for_mt` | Гонки и недетерминированный порядок | Пишите по индексам в отдельный массив, агрегируйте последовательно |
| Надежда на `Watchdog` как на исправление deadlock | Watchdog только логирует stacktrace при `HangTimeout` (default 60 с) | Устраняйте причину блокировки; см. [task-scheduling.md](task-scheduling.md) |

## 6. Известные ограничения

- `spring::spinlock` в `CNetProtocol::serverConnMutex` — не рекурсивный; повторный вход из того же потока
  приведёт к зависанию. `CGameServer::gameServerMutex` — рекурсивный.
- Некоторые поля читаются без атомиков/блокировок по дизайну (например, `CGame::playerTraffic` заполняется в
  главном потоке; `CNetProtocol::Peek/DeleteBufferPacketAt` прокомментированы как «not called while client is
  loading», поэтому без lock). Не полагайтесь на это в новом коде без анализа.
- `Watchdog` может прервать/залогировать зависание, но не устраняет deadlock; при `HangTimeout` (default 60 с)
  выводится stacktrace ([Watchdog.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L24) — `VERIFIED_SOURCE`).
- `LoadingMT` и `glThreadSupport` — `EXPERIMENTAL`, возможны deadlock/glitches по комментариям в коде.

## Связанные материалы

- [Многопоточность: обзор](index.md)
- [Планирование задач и ThreadPool](task-scheduling.md)
- [Детерминизм и отладка desync](../networking/desync.md)
- [Управление памятью](../memory-management/index.md)
- [Изменение симуляции без нарушения детерминизма](../engine-development/modifying-simulation.md)

## Следующий шаг

Разберите устройство очередей и планировщика задач: [Планирование задач и ThreadPool](task-scheduling.md).

??? info "Источники и проверка достоверности"

    Утверждения проверены по pinned-коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`).

    Источники: `rts/System/Threading/{SpringThreading.h,WrappedSync.h,AtomicFirstIndex.hpp,ThreadPool.*}`,
    `rts/System/Platform/Linux/Futex.{h,cpp}`, `rts/System/Platform/Win/CriticalSection.h`,
    `rts/System/LoadLock.h`, `rts/Rendering/Models/ModelsLock.h`, `rts/System/FileSystem/VFSHandler.cpp`,
    `rts/System/FileSystem/ArchiveScanner.cpp`, `rts/System/FileSystem/Archives/*`,
    `rts/System/Config/ConfigHandler.cpp`, `rts/System/LoadSave/DemoRecorder.cpp`,
    `rts/System/Sound/OpenAL/Sound.cpp`, `rts/Sim/Path/**`, `rts/Net/GameServer.cpp`,
    `rts/Net/Protocol/NetProtocol.cpp`, `rts/System/Net/LocalConnection.cpp`, `rts/Net/GameParticipant.cpp`.
