# Многопоточность в Recoil Engine

> Источники: `rts/System/Threading/{ThreadPool.h,ThreadPool.cpp,SpringThreading.h,WrappedSync.h,AtomicFirstIndex.hpp}`,
> `rts/System/Platform/Threading.{h,cpp}`, `rts/System/Platform/Linux/Futex.{h,cpp}`, `rts/System/Misc/SpringTime.*`,
> `rts/System/GameLoadThread.*`, `rts/System/LoadLock.h`, `rts/System/Sound/OpenAL/Sound.cpp`,
> `rts/Net/GameServer.cpp`, `rts/Net/Protocol/NetProtocol.cpp`, `rts/Sim/Path/QTPFS/*`,
> `rts/Sim/Units/UnitHandler.cpp`, `rts/Sim/Units/Scripts/UnitScriptEngine.cpp`,
> `rts/System/FileSystem/ArchiveScanner.cpp`, `rts/Sim/Projectiles/ProjectileHandler.cpp`, `rts/Game/Game.cpp`.
> Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Общая модель

Recoil — преимущественно **однопоточно-детерминированный движок**: симуляция (`CGame::SimFrame()`), synced Lua,
обработка сетевых пакетов в клиенте и рендеринг выполняются в главном потоке. Многопоточность используется:
1. для отдельных сервисных потоков (сервер сети, heartbeat загрузки, звук, загрузка игры, VFS-инициализация,
   watchdog);
2. для параллельных `for_mt`-секций внутри симуляции/загрузки/рендера, где вычисления можно безопасно разбить
   по независимым индексам;
3. для фоновых задач QTPFS (`for_mt_background`);
4. для асинхронных загрузок/записей (`ThreadPool::Enqueue`, `AddExtJob`).

| Поток | Как создаётся | Имя | Что делает | Источник | Статус |
|---|---|---|---|---|---|
| Главный | ОС → `main()` | `recoil-main` (`Threading::SetThreadName("recoil-main")`) | `SpringApp::Run/Update/Init`, `activeController->Update/Draw`, `ClientReadNet/SimFrame`, рендер | [SpringApp.cpp:271](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L271), [Main.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Main.cpp#L28) | `VERIFIED_SOURCE` |
| Workers ThreadPool | `ThreadPool::SetThreadCount()` в `SpringApp::InitFileSystem`/`SetMaximumThreadCount`/`SetDefaultThreadCount` | `worker%i` (tid ≥ 1) | выполнение `ITaskGroup` (`for_mt`, `for_mt_chunk`, `for_mt_background`, `parallel`, `AsyncTask`) | [ThreadPool.cpp:239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L239), [SpringApp.cpp:392](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L392) | `VERIFIED_SOURCE` |
| `netcode` (CGameServer) | `CGameServer::Initialize()`: `spring::thread(&CGameServer::UpdateLoop)` | `netcode`; `Threading::SetAffinity(~0)` | `UDPListener::Update`, `ServerReadNet`, `Update`, рассылка кадров | [GameServer.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L277), [GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798) | `VERIFIED_SOURCE` |
| `heartbeat` (клиент, загрузка) | `CLoadScreen::Init()`: `spring::thread(CNetProtocol::UpdateLoop)` | `heartbeat`; `Update()` каждые 100 мс | поддержание соединения во время загрузки, `CNetProtocol::Update()` под `serverConnMutex` | [LoadScreen.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L111), [NetProtocol.cpp:155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L155) | `VERIFIED_SOURCE` |
| `pregame` | `CPreGame::AsyncExecute()` (`std::async(std::launch::async, ...)`) | `pregame` | `LoadSetupScript`/`LoadDemoFile`/`LoadSaveFile`/`GameDataReceived` (один асинхронный таск) | [PreGame.cpp:172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L172) | `VERIFIED_SOURCE` |
| `gameload` | `CGameLoadThread` при `LoadingMT > 0`; внутри `CGame::Load` `SetGameLoadThread()` | `gameload` | `CGame::Load` (GL-контекст offscreen/CLoadLock) | [GameLoadThread.cpp:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GameLoadThread.cpp#L31), [LoadScreen.cpp:126](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L126) | `VERIFIED_SOURCE` |
| `vfsi` | `SpringApp::InitFileSystem()`: `spring::thread(FileSystemInitializer::InitializeThr)` | `vfsi` | инициализация `DataDirLocater`/`CArchiveScanner`/`CVFSHandler` | [SpringApp.cpp:392](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L392), [FileSystemInitializer.cpp:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileSystemInitializer.cpp#L17) | `VERIFIED_SOURCE` |
| `openal`/`audio` | `CSound::Init()`: `Threading::CreateNewThread(UpdateThread, ...)` | `openal` → `audio` (после `InitThread`) | обновление звука ~30 Гц (`sleep 1000/GAME_SPEED`), `Update()` под `soundMutex` | [Sound.cpp:122](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L122), [Sound.cpp:826](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L826) | `VERIFIED_SOURCE` |
| `watchdog` | `Watchdog::Install()` | `watchdog` | мониторинг зависаний `WDT_MAIN/WDT_LOAD/WDT_AUDIO/WDT_VFSI` | [Watchdog.cpp:124](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L124) | `VERIFIED_SOURCE` |
| Внешние/фоновые | `ThreadPool::AddExtJob` (демо-запись, `std::async` на Windows) | — | дописывание демо-файла; `ClearExtJobs()` в `SpringApp::Kill` | [DemoRecorder.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L83), [SpringApp.cpp:1096](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L1096) | `VERIFIED_SOURCE` |

- `ThreadPool` включается макросом `THREADPOOL` (`option(THREADPOOL ... TRUE)` в `CMakeLists.txt:397`).
  В `DEDICATED`-сборке (`rts/builds/dedicated/CMakeLists.txt:5`) `-DTHREADPOOL` удалён → используется
  заглушка из `ThreadPool.h` (`for_mt` — обычный цикл, `GetNumThreads()=1`, `Enqueue` — `std::async(deferred)`).
  В тестах `test/CMakeLists.txt` по умолчанию `remove_definitions(-DTHREADPOOL)`, кроме специальных тестов с
  `-DTHREADPOOL` (например, `testThreadPool`/`testUnitSync`). ([CMakeLists.txt:397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L397), [dedicated/CMakeLists.txt:5](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/CMakeLists.txt#L5) — `VERIFIED_SOURCE`)
- `WorkerThreadCount` (`default=-1`, `safemodeValue=0`, min `-1`) задаёт число воркеров **включая главный поток**
  (`GetNumThreads() = workerThreads.size() + 1`); при `<0` используется `Threading::GetOptimalThreadCount()`:
  число производительных ядер (без SMT/HT и efficiency-ядер) в пределах L3/cache-групп (порог 6 для x86-64, 4 для
  ARM64), fallback — `GetPerformanceCpuCores()`. Максимум — `min(MAX_THREADS=32, logicalCpuCores)`
  ([ThreadPool.cpp:44](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L44), [ThreadPool.cpp:104](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L104), [Threading.cpp:221](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Threading.cpp#L221) — `VERIFIED_SOURCE`).
- Привязка к ядрам: `ThreadPinPolicy` (0=Off, 1=System Default, 2=Exclusive Performance Core, 3=Shared
  Performance Cores, default `SystemDefault`) и `SetCoreAffinity` (битовая маска, default 0; `safemodeValue=1`).
  `ThreadPool::SetDefaultThreadCount()` считает маску доступных ядер, при `THREAD_PIN_POLICY_PER_PERF_CORE`
  распределяет воркеров по ядрам (`SetAffinityHelper("Worker %d", ...)`), главный поток — на предпочтительное
  производительное ядро/L3-группу; `netcode` снимает affinity (`~0`). ([Threading.cpp:39](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Threading.cpp#L39), [ThreadPool.cpp:632](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L632), [GameServer.cpp:2800](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2800) — `VERIFIED_SOURCE`).

## 2. Что реально параллелится (`for_mt` / `parallel`)

| Место | Вызов | Что параллелится | Источник |
|---|---|---|---|
| `CUnitHandler::SlowUpdateUnits` | `for_mt` | `UpdateBoundingVolume()` для юнитов с необходимостью пересчёта границ | [UnitHandler.cpp:377](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L377) |
| `CUnitHandler::UpdateUnits` | `for_mt_chunk(..., 1, 64)` | `UpdateState()` (состояние юнита) + `UpdateWeaponVectors()`; события — потом последовательно | [UnitHandler.cpp:416](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L416) |
| `CProjectileHandler::UpdateProjectilesImpl` (unsynced) | `for_mt_chunk` | `PreUpdate()/Update()` unsynced-снарядов; synced-снаряды — последовательно | [ProjectileHandler.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L166) |
| `CUnitScriptEngine::Tick` | `for_mt` | `TickAllAnims(deltaTime)` для анимируемых скриптов; затем последовательный проход по `animating` и checksum | [UnitScriptEngine.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptEngine.cpp#L141) |
| `CArchiveScanner` | `for_mt` | хэширование файлов архивов (`GetArchiveChecksum`) | [ArchiveScanner.cpp:995](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L995), [ArchiveScanner.cpp:1040](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L1040) |
| `CBitmap` | `for_mt_chunk` | обработка строк изображения (flip/scale/convert) | [Bitmap.cpp:719](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L719) |
| `CFontTexture` | `for_mt` | обновление атласов/блюр (с вложенным `for_mt`) | [CFontTexture.cpp:985](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Fonts/CFontTexture.cpp#L985) |
| `GrassDrawer`, `ProjectileDrawer` | `for_mt` | подготовка/заполнение render-буферов частиц и травы (unsynced, main/draw поток) | `GrassDrawer.cpp:452`, `ProjectileDrawer.cpp:498` |
| `CUnitDrawerData`/`CFeatureDrawerData` | `for_mt_chunk` | сортировка/подготовка объектов для отрисовки | `UnitDrawerData.cpp:244`, `FeatureDrawerData.cpp:94` |
| `CInfoTexture` Path | `for_mt` | обновление текстуры путей | `Rendering/Map/InfoTexture/Modern/Path.cpp:232` |
| QTPFS `PathManager` | `for_mt` / `for_mt_background` | обновление слоёв узлов, фоновый поиск путей (`ExecuteQueuedSearches` → `ThreadUpdate`) | [PathManager.cpp:329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L329), [PathManager.cpp:939](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L939), [PathManager.cpp:1166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1166) |
| HAPFS `PathingState` | `for_mt` | инициализация move defs/обновление блоков/вершин | `HAPFS/PathingState.cpp:149`, `:245`, `:714`, `:735` |
| `ThreadPool::SetDefaultThreadCount` | `parallel_reduce` | распределение affinity воркеров | [ThreadPool.cpp:650](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L650) |

**Где параллелизма нет (по коду):**
- `CGame::SimFrame()` в целом, Lua synced call-in'ы, обработка команд, `CWorldDrawer::Draw()` (GL — только главный
  поток), `CGameServer` (один поток `netcode`), `CNetProtocol` (heartbeat + главный через мьютекс), `CGame::Draw`.
- QTPFS `for_mt_background` — исключение для поиска путей; результат синхронизируется в
  `SyncUpdatedPathsSystem::Update()`/`Shutdown()` через `wait_for_mt_background(comp.backgroundTask)`
  ([SyncUpdatedPathsSystem.cpp:32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Systems/SyncUpdatedPathsSystem.cpp#L32) — `VERIFIED_SOURCE`).

## 3. Ограничения и правила

- **Synced-код должен быть детерминированным**: `for_mt` можно использовать только для независимых вычислений,
  результат которых одинаков независимо от планировщика; записи synced-переменных должны идти в детерминированном
  порядке после параллельной секции (как в `CUnitHandler::UpdateUnits`/`UnitScriptEngine::Tick`). См.
  [../networking/desync.md](../networking/desync.md), [synchronization.md](synchronization.md).
- **Lua не потокобезопасен**: `lua_State` (особенно synced) используется в главном потоке; не вызывайте Lua из
  `for_mt`/рабочих потоков без внешней блокировки и контекста.
- **OpenGL — главный поток** (кроме offscreen-контекста загрузки под `CLoadLock`); см.
  [../engine-internals/rendering-loop.md](../engine-internals/rendering-loop.md).
- **`DEDICATED` без ThreadPool**: `for_mt` компилируется в последовательный цикл; серверный поток `netcode` всё
  равно работает.
- **Экспериментальные пути**: `LoadingMT=1`, `glThreadSupport` — не гарантируется стабильность; описаны как
  экспериментальные в исходниках.
- **Дедлоки/гонки**: используйте `CLoadLock`, `CModelsLock`, `gameServerMutex`, `soundMutex`, `vfsMutex` и т.д.
  согласно их назначению; вложенные блокировки требуют единого порядка (см. [synchronization.md](synchronization.md)).

## 4. Страницы раздела

- [synchronization.md](synchronization.md) — примитивы синхронизации, реальные блокировки, memory orders,
  deadlock-профилактика.
- [task-scheduling.md](task-scheduling.md) — API `ThreadPool`, `for_mt*`, `parallel*`, `Enqueue`, очереди и
  пробуждение воркеров.
- [../engine-development/modifying-simulation.md](../engine-development/modifying-simulation.md) — как менять
  симуляцию без нарушения детерминизма.
