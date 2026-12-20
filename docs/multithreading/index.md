# Многопоточность в Recoil Engine

Этот раздел объясняет модель потоков Recoil Engine `2026.11.11`: какая работа вынесена в отдельные потоки, где используется параллельный `for_mt`, а где многопоточности нет вовсе. Вы получите практические правила для C++ и Lua, разберёте примитивы синхронизации и планировщик задач, а также узнаете, какие ошибки чаще всего приводят к дедлокам и desync. Все ссылки на исходники ведут на pinned-коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Что это такое

Recoil — преимущественно **однопоточно-детерминированный движок**: симуляция (`CGame::SimFrame()`), synced Lua, обработка сетевых пакетов в клиенте и рендеринг выполняются в главном потоке. Многопоточность используется точечно:

1. для отдельных сервисных потоков (сервер сети, heartbeat загрузки, звук, загрузка игры, VFS-инициализация, watchdog);
2. для параллельных `for_mt`-секций внутри симуляции/загрузки/рендера, где вычисления можно безопасно разбить по независимым индексам;
3. для фоновых задач QTPFS (`for_mt_background`);
4. для асинхронных загрузок/записей (`ThreadPool::Enqueue`, `AddExtJob`).

## Зачем это нужно

В RTS на карте одновременно живут тысячи юнитов, снарядов и фич; каждый кадр нужно обновить движение, оружие, скрипты и отрисовку. Распараллеливание независимых частей ускоряет кадр, но в lockstep-мультиплеере малейшее изменение **результата** или **порядка** вычислений приводит к desync.

Поэтому разработчику важно понимать:

- что можно параллелить без изменения результата (`UpdateState`, `UpdateWeaponVectors`, сортировка, загрузка);
- что синхронизировать (пулы, VFS, звук, сеть) и в каком порядке брать блокировки;
- почему Lua и OpenGL нельзя вызывать из рабочих потоков.

## Как это работает

| Поток | Как создаётся | Имя | Что делает | Где смотреть |
|---|---|---|---|---|
| Главный | ОС → `main()` | `recoil-main` (`Threading::SetThreadName("recoil-main")`) | `SpringApp::Run/Update/Init`, `activeController->Update/Draw`, `ClientReadNet/SimFrame`, рендер | [SpringApp.cpp:271](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L271), [Main.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Main.cpp#L28) |
| Workers ThreadPool | `ThreadPool::SetThreadCount()` в `SpringApp::InitFileSystem`/`SetMaximumThreadCount`/`SetDefaultThreadCount` | `worker%i` (tid ≥ 1) | выполнение `ITaskGroup` (`for_mt`, `for_mt_chunk`, `for_mt_background`, `parallel`, `AsyncTask`) | [ThreadPool.cpp:239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L239), [SpringApp.cpp:392](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L392) |
| `netcode` (CGameServer) | `CGameServer::Initialize()`: `spring::thread(&CGameServer::UpdateLoop)` | `netcode`; `Threading::SetAffinity(~0)` | `UDPListener::Update`, `ServerReadNet`, `Update`, рассылка кадров | [GameServer.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L277), [GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798) |
| `heartbeat` (клиент, загрузка) | `CLoadScreen::Init()`: `spring::thread(CNetProtocol::UpdateLoop)` | `heartbeat`; `Update()` каждые 100 мс | поддержание соединения во время загрузки, `CNetProtocol::Update()` под `serverConnMutex` | [LoadScreen.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L111), [NetProtocol.cpp:155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L155) |
| `pregame` | `CPreGame::AsyncExecute()` (`std::async(std::launch::async, ...)`) | `pregame` | `LoadSetupScript`/`LoadDemoFile`/`LoadSaveFile`/`GameDataReceived` (один асинхронный таск) | [PreGame.cpp:172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L172) |
| `gameload` | `CGameLoadThread` при `LoadingMT > 0`; внутри `CGame::Load` `SetGameLoadThread()` | `gameload` | `CGame::Load` (GL-контекст offscreen/CLoadLock) | [GameLoadThread.cpp:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GameLoadThread.cpp#L31), [LoadScreen.cpp:126](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L126) |
| `vfsi` | `SpringApp::InitFileSystem()`: `spring::thread(FileSystemInitializer::InitializeThr)` | `vfsi` | инициализация `DataDirLocater`/`CArchiveScanner`/`CVFSHandler` | [SpringApp.cpp:392](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L392), [FileSystemInitializer.cpp:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileSystemInitializer.cpp#L17) |
| `openal`/`audio` | `CSound::Init()`: `Threading::CreateNewThread(UpdateThread, ...)` | `openal` → `audio` (после `InitThread`) | обновление звука ~30 Гц (`sleep 1000/GAME_SPEED`), `Update()` под `soundMutex` | [Sound.cpp:122](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L122), [Sound.cpp:826](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L826) |
| `watchdog` | `Watchdog::Install()` | `watchdog` | мониторинг зависаний `WDT_MAIN/WDT_LOAD/WDT_AUDIO/WDT_VFSI` | [Watchdog.cpp:124](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L124) |
| Внешние/фоновые | `ThreadPool::AddExtJob` (демо-запись, `std::async` на Windows) | — | дописывание демо-файла; `ClearExtJobs()` в `SpringApp::Kill` | [DemoRecorder.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L83), [SpringApp.cpp:1096](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L1096) |

### Настройка пула потоков

- `ThreadPool` включается макросом `THREADPOOL` (`option(THREADPOOL ... TRUE)` в `CMakeLists.txt:397`). В `DEDICATED`-сборке (`rts/builds/dedicated/CMakeLists.txt:5`) `-DTHREADPOOL` удалён → используется заглушка из `ThreadPool.h` (`for_mt` — обычный цикл, `GetNumThreads()=1`, `Enqueue` — `std::async(deferred)`). В тестах `test/CMakeLists.txt` по умолчанию `remove_definitions(-DTHREADPOOL)`, кроме специальных тестов с `-DTHREADPOOL` (например, `testThreadPool`/`testUnitSync`) ([CMakeLists.txt:397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L397), [dedicated/CMakeLists.txt:5](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/CMakeLists.txt#L5) — `VERIFIED_SOURCE`).
- `WorkerThreadCount` (`default=-1`, `safemodeValue=0`, min `-1`) задаёт число воркеров **включая главный поток** (`GetNumThreads() = workerThreads.size() + 1`); при `<0` используется `Threading::GetOptimalThreadCount()`: число производительных ядер (без SMT/HT и efficiency-ядер) в пределах L3/cache-групп (порог 6 для x86-64, 4 для ARM64), fallback — `GetPerformanceCpuCores()`. Максимум — `min(MAX_THREADS=32, logicalCpuCores)` ([ThreadPool.cpp:44](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L44), [ThreadPool.cpp:104](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L104), [Threading.cpp:221](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Threading.cpp#L221) — `VERIFIED_SOURCE`).
- Привязка к ядрам: `ThreadPinPolicy` (0=Off, 1=System Default, 2=Exclusive Performance Core, 3=Shared Performance Cores, default `SystemDefault`) и `SetCoreAffinity` (битовая маска, default 0; `safemodeValue=1`). `ThreadPool::SetDefaultThreadCount()` считает маску доступных ядер, при `THREAD_PIN_POLICY_PER_PERF_CORE` распределяет воркеров по ядрам (`SetAffinityHelper("Worker %d", ...)`), главный поток — на предпочтительное производительное ядро/L3-группу; `netcode` снимает affinity (`~0`). ([Threading.cpp:39](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Threading.cpp#L39), [ThreadPool.cpp:632](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L632), [GameServer.cpp:2800](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2800) — `VERIFIED_SOURCE`).

## Практические правила

### Для Lua-разработчика

- **Lua не потокобезопасен.** `lua_State` (особенно synced) используется в главном потоке; не вызывайте Lua из `for_mt`/рабочих потоков без внешней блокировки и контекста.
- **Synced-код должен быть детерминированным.** Не полагайтесь на `for_mt`/порядок завершения задач, время, `pairs` без сортировки, несинхронизированные данные; см. [../networking/desync.md](../networking/desync.md).
- **GL — только главный поток** (кроме offscreen-контекста загрузки под `CLoadLock`); не вызывайте `gl.*`/рисование из фоновых задач; см. [../engine-internals/rendering-loop.md](../engine-internals/rendering-loop.md).
- Для тяжёлых вычислений в synced Lua используйте события, порции по кадрам и кэши ([../performance/level2-lua.md](../performance/level2-lua.md)), а не попытки создать свои потоки.

### Для C++-разработчика

- **`for_mt` — только для независимых вычислений.** Результат должен быть одинаковым независимо от планировщика; записи synced-переменных идут в детерминированном порядке после параллельной секции (как в `CUnitHandler::UpdateUnits`/`UnitScriptEngine::Tick`).
- **Блокировки:** используйте `CLoadLock`, `CModelsLock`, `gameServerMutex`, `soundMutex`, `vfsMutex` и т.д. по назначению; вложенные блокировки требуют единого порядка (см. [synchronization.md](synchronization.md)).
- **`DEDICATED` без ThreadPool:** `for_mt` компилируется в последовательный цикл; серверный поток `netcode` всё равно работает. Код не должен зависеть от параллельности.
- **Экспериментальные пути:** `LoadingMT=1`, `glThreadSupport` — не гарантируется стабильность; описаны как экспериментальные в исходниках.
- **Дедлоки/гонки:** не бросайте исключения из `for_mt`, не берите внешнюю блокировку, ожидая завершения задачи, и не вызывайте Lua/GL под спинлоками.

## Что реально параллелится (`for_mt` / `parallel`)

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

- `CGame::SimFrame()` в целом, Lua synced call-in'ы, обработка команд, `CWorldDrawer::Draw()` (GL — только главный поток), `CGameServer` (один поток `netcode`), `CNetProtocol` (heartbeat + главный через мьютекс), `CGame::Draw`.
- QTPFS `for_mt_background` — исключение для поиска путей; результат синхронизируется в `SyncUpdatedPathsSystem::Update()`/`Shutdown()` через `wait_for_mt_background(comp.backgroundTask)` ([SyncUpdatedPathsSystem.cpp:32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Systems/SyncUpdatedPathsSystem.cpp#L32) — `VERIFIED_SOURCE`).

## Типичные ошибки

| Симптом / ошибка | Причина | Что делать |
|---|---|---|
| Вызов `Spring.*`/Lua из `for_mt`/`ThreadPool::Enqueue` | `lua_State` не потокобезопасен | Выполняйте Lua только в главном потоке; в C++ возвращайте результат в главный поток |
| Исключение внутри `for_mt` завершает процесс | `ForTaskGroup` не перехватывает исключения (в отличие от `AsyncTask`) | Не бросайте исключения из тела `for_mt`; используйте `Enqueue` и обрабатывайте `future` |
| Случайный/плавающий результат `for_mt` в synced-коде | Порядок выполнения или суммирование float зависит от планировщика | Пишите результаты по индексам, агрегируйте последовательно, проверяйте `synctest` |
| Дедлок на внешнем мьютексе | `WaitForFinished`/вложенный `for_mt` помогает исполнять задачи и может ждать мьютекс, удерживаемый другим потоком | Не держите мьютекс, ожидая завершения параллельной задачи; соблюдайте порядок блокировок |
| Вызов `gl.*`/рендера из фоновой задачи | OpenGL-контекст привязан к главному потоку | Рисуйте только в главном потоке (или в загрузочном под `CLoadLock`) |
| Ожидание ускорения в `spring-dedicated` | В `DEDICATED`-сборке `THREADPOOL` отключён | Не опирайтесь на параллельность; тестируйте на `spring`/`spring-headless` |
| Падение/зависание при `LoadingMT=1` | Экспериментальный путь с offscreen-контекстом | Для продакшена оставляйте `LoadingMT=0`; см. [../performance/level3-engine-settings.md](../performance/level3-engine-settings.md) |

## Страницы раздела

- [synchronization.md](synchronization.md) — примитивы синхронизации, реальные блокировки, memory orders, deadlock-профилактика.
- [task-scheduling.md](task-scheduling.md) — API `ThreadPool`, `for_mt*`, `parallel*`, `Enqueue`, очереди и пробуждение воркеров.
- [../engine-development/modifying-simulation.md](../engine-development/modifying-simulation.md) — как менять симуляцию без нарушения детерминизма.

??? info "Источники и проверка достоверности"

    Утверждения о потоках, пуле задач и ограничениях проверены по pinned-коммиту
    `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`).

    Исходники: `rts/System/Threading/{ThreadPool.h,ThreadPool.cpp,SpringThreading.h,WrappedSync.h,AtomicFirstIndex.hpp}`,
    `rts/System/Platform/Threading.{h,cpp}`, `rts/System/Platform/Linux/Futex.{h,cpp}`, `rts/System/Misc/SpringTime.*`,
    `rts/System/GameLoadThread.*`, `rts/System/LoadLock.h`, `rts/System/Sound/OpenAL/Sound.cpp`,
    `rts/Net/GameServer.cpp`, `rts/Net/Protocol/NetProtocol.cpp`, `rts/Sim/Path/QTPFS/*`,
    `rts/Sim/Units/UnitHandler.cpp`, `rts/Sim/Units/Scripts/UnitScriptEngine.cpp`,
    `rts/System/FileSystem/ArchiveScanner.cpp`, `rts/Sim/Projectiles/ProjectileHandler.cpp`, `rts/Game/Game.cpp`.

## Связанные материалы

- [Сеть и синхронизация](../networking/index.md)
- [Детерминизм и отладка desync](../networking/desync.md)
- [Управление памятью](../memory-management/index.md)
- [Производительность: уровни 4–5](../performance/index.md)
- [Инженерная разработка: изменение симуляции](../engine-development/modifying-simulation.md)

## Следующий шаг

Разберитесь, как устроены аллокаторы, пулы и сборка мусора Lua: [Управление памятью](../memory-management/index.md).

<div class="lesson-nav" markdown>

[← Сеть и синхронизация](../networking/index.md){ .md-button }

[Далее: Управление памятью →](../memory-management/index.md){ .md-button .md-button--primary .lesson-next }

</div>
