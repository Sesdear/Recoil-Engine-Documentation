# Планирование задач и ThreadPool

Страница описывает пул потоков `ThreadPool` Recoil Engine `2026.11.11`: как включается `THREADPOOL`, какие функции предоставляют `for_mt`, `for_mt_chunk`, `for_mt_background`, `parallel` и `Enqueue`, как работают очереди и пробуждение воркеров. Она нужна C++-разработчику, который пишет параллельный цикл или фоновую задачу, и Lua-разработчику, которому важно понимать границы применимости `for_mt`. Ссылки на исходники ведут на pinned-коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Включение и конфигурация

- `THREADPOOL` — CMake-опция (default `ON`, `CMakeLists.txt:397`), добавляет `-DTHREADPOOL`. В `DEDICATED` сборке
  (`rts/builds/dedicated/CMakeLists.txt:5`) и по умолчанию в тестах (`test/CMakeLists.txt:35`) макрос удалён —
  используется stub-реализация из первой половины `ThreadPool.h`:
  - `for_mt*` — обычные последовательные циклы;
  - в заглушке есть свободные функции `for_mt`, `for_mt_chunk` (сигнатура `(int b, int e, F&& f, int chunkSize = 0)`),
    `for_mt_background`, `wait_for_mt_background`, `parallel`, `parallel_reduce`; пространства имён `Parallel::` в коде
    **нет** (классы `TParallelTaskGroup`/`ParallelTaskGroup`/`Parallel2TaskGroup` существуют только в ветке с
    `THREADPOOL`);
  - `parallel(f)` и `parallel_reduce(f, g)` в заглушке просто вызывают `f()`;
  - `ThreadPool::Enqueue` — `std::async(std::launch::deferred, ...)`;
  - `GetNumThreads()=1`, `GetMaxThreads()=1`, `HasThreads()=false`, `SetThreadCount`/`SetMaximumThreadCount`/`SetDefaultThreadCount` — no-op;
  - `AddExtJob` выполняет/джойнит переданный `thread`/`future` сразу, `ClearExtJobs` — no-op.
  ([ThreadPool.h:7](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L7) — `VERIFIED_SOURCE`).
- Конфиг `WorkerThreadCount` (`default=-1`, `safemodeValue=0`, min `-1`) — «Number of workers (including the main
  thread!) used by ThreadPool». `GetDefaultNumWorkers()` при `<0` вызывает `Threading::GetOptimalThreadCount()`;
  если `> GetMaxThreads()` — warning и clamp; `GetMaxThreads() = min(MAX_THREADS=32, Threading::GetLogicalCpuCores())`
  ([ThreadPool.cpp:44](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L44), [ThreadPool.cpp:104](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L104) — `VERIFIED_SOURCE`).
- `SpringApp::InitFileSystem()` вызывает `ThreadPool::SetMaximumThreadCount()` после инициализации ФС (резервирует
  векторы воркеров) и `ThreadPool::SetDefaultThreadCount()` после `InitFileSystem` (запускает воркеры и
  выставляет affinity) ([SpringApp.cpp:392](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L392), [SpringApp.cpp:418](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L418) — `VERIFIED_SOURCE`).
- При `SpringApp::Kill` вызывается `SetThreadCount(0)` (останавливает воркеров с join) и `SetDefaultThreadCount()`
  для пересоздания/переинициализации пула ([SpringApp.cpp:1010](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L1010) — `VERIFIED_SOURCE`).
- `ThreadPool::MAX_THREADS = 32`; `GetNumThreads()` включает главный поток (`workerThreads.size() + 1`),
  `workerThreads[0]` — не отдельный поток, а индекс для главного/вызывающего потока ([ThreadPool.cpp:129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L129) — `VERIFIED_SOURCE`).

## 2. Публичный API

### 2.1 `for_mt` / `for_mt_chunk`

??? note "Внутреннее устройство движка (C++)"

    ```cpp
    template <typename F>
    static inline void for_mt(int start, int end, int step, F&& f);
    template <typename F>
    static inline void for_mt(int start, int end, F&& f); // step=1

    template <typename F>
    static inline void for_mt_chunk(int b, int e, F&& f,
                                    int minChunkSize = 1,
                                    int maxChunkSize = std::numeric_limits<int>::max());
    ```

- Если `THREADPOOL` не определён или `!ThreadPool::HasThreads()`/`(end-start)<step` — последовательный цикл.
- Иначе: `MultithreadedSection mtSection` (выставляет `inMultiThreadedSection=true`), `SCOPED_MT_TIMER("ThreadPool::AddTask")`,
  берёт recycled `ForTaskGroup` из `static TaskPool<ForTaskGroup,F>` (массив 256 групп; `pos` атомарно
  инкрементируется по кругу), `Enqueue(start,end,step,f)`, `UpdateId()`, затем пушит одну и ту же группу в
  очереди каждого воркера `i=1..GetNumThreads()-1` с `wantedThread.store(i)` и вызывает
  `ThreadPool::WaitForFinished(taskGroup)` — **вызывающий поток (в т.ч. главный) тоже исполняет задачи**
  ([ThreadPool.h:770](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L770) — `VERIFIED_SOURCE`).
- `ForTaskGroup::ExecuteStep(tid)` атомарно берёт следующий индекс (`ctr.fetch_add(1, relaxed)`) и вызывает
  `func(i)`; пока `i < to` возвращает `true`; счётчик `remainingTasks` уменьшается на каждый элемент. `IsSliceTask()`
  истинно, поэтому `ITaskGroup::ExecuteLoop` корректно обрабатывает несколько потоков, работающих над одной
  группой.
- `for_mt_chunk(b,e,f,minChunkSize,maxChunkSize)` вычисляет `chunkSize = clamp(numElems/maxThreads +
  (numElems % maxThreads != 0), minChunkSize, maxChunkSize)`, `numThreads = ceil(numElems/chunkSize)`; если 1 —
  последовательный цикл, иначе `for_mt(0,numThreads, ...)` с внутренним циклом по chunk'у. Это используется
  в `CUnitHandler::UpdateUnits` (max chunk 64) и других местах для балансировки нагрузки и кэша.
  ([ThreadPool.h:878](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L878) — `VERIFIED_SOURCE`).
- `static TaskPool` кэширует группы; `TaskPool::GetTaskGroup()` ассертит, что группа свободна/не в очереди/не
  используется. **Нельзя** одновременно запускать более 256 вложенных/параллельных однотипных групп (assert
  в `TaskPool::GetTaskGroup`, `tgPool` size 256).
- Исключения из `func` в `for_mt`: `ForTaskGroup` вызывает `func` напрямую без `try/catch`; исключение в
  рабочем потоке приведёт к `std::terminate`/обрыву (в отличие от `AsyncTask`, который оборачивает в
  `packaged_task` и передаёт исключение в `future`). Не бросайте исключения в `for_mt`.

### 2.2 Фоновые задачи (`for_mt_background`)

??? note "Внутреннее устройство движка (C++)"

    ```cpp
    template <typename F>
    static inline auto for_mt_background(int start, int end, int step, F&& f);
    template <typename F>
    static inline auto for_mt_background(int start, int end, F&& f); // step=1
    template <typename F>
    static inline void wait_for_mt_background(F taskGroup);
    ```

- `ForBackgroundTaskGroup` — низкоприоритетная (`IsHighPriority()==false`) группа с `ShouldReschedule()==!IsFinished()`;
  `ExecuteStep(tid)` выполняет один элемент и возвращает `(tid == 0)` (если группа исполняется главным потоком,
  она становится обычной), иначе задача переставляется в `taskQueuesSyncBackground`.
- `for_mt_background` пушит группу всем воркерам и **не ждёт** завершения, возвращая `shared_ptr` группы;
  `wait_for_mt_background` вызывает `ThreadPool::WaitForFinished` (главный/вызывающий поток помогает выполнить
  оставшиеся шаги).
- В коде сейчас это используется QTPFS для синхронного фонового поиска путей: `QTPFS::PathManager::ExecuteQueuedSearches`
  → `comp.backgroundTask = for_mt_background(...)` ([PathManager.cpp:1166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1166)), а
  `SyncUpdatedPathsSystem::Update()`/`Shutdown()` вызывают `wait_for_mt_background` перед синхронизацией
  ([SyncUpdatedPathsSystem.cpp:32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Systems/SyncUpdatedPathsSystem.cpp#L32)).
  Комментарий в `ThreadPool.h` говорит, что сейчас только QTPFS удовлетворяет требованиям полной изоляции
  фоновой synced-задачи.
- Конфиг `PathingThreadCount` (QTPFS, default `0`) дополнительно управляет числом потоков QTPFS; при `0`
  используется размер пула/`numThreads` из кода (`PathManager.cpp:130`), а `safemodeValue=1`
  ([PathManager.cpp:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L64) — `VERIFIED_SOURCE`).

### 2.3 `parallel` и `parallel_reduce`

- `parallel(f)` — `Parallel2TaskGroup`: создаёт `GetNumThreads()-1` дочерних `TTaskGroup<F,void>` задач
  (`wantedThread = 1+i%(N-1)`), пушит их и ждёт через `WaitForFinished`; при `!HasThreads()` просто вызывает `f()`.
  Используется в `SetDefaultThreadCount` для `parallel_reduce` (affinity).
  ([ThreadPool.h:915](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L915) — `VERIFIED_SOURCE`).
- `parallel_reduce<TaskType>(f, g)`: выполняет `f` на главном (задача 0), затем пушит по одному `TaskType` на
  каждый воркер, собирает `std::shared_future` результатов и сворачивает `std::accumulate` с функцией `g`.
  Возвращает `std::invoke_result_t<F>` (у `TaskType` есть `GetFuture()`).
  ([ThreadPool.h:930](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L930) — `VERIFIED_SOURCE`).

### 2.4 `ThreadPool::Enqueue`, `AddExtJob`, управление потоками

??? note "Внутреннее устройство движка (C++)"

    ```cpp
    namespace ThreadPool {
      template<class F, class... Args>
      std::shared_future<std::invoke_result_t<F, Args...>> Enqueue(F&& f, Args&&... args);

      void AddExtJob(spring::thread&& t);
      void AddExtJob(std::future<void>&& f);
      void ClearExtJobs();

      void SetMaximumThreadCount();
      void SetDefaultThreadCount();
      void SetThreadCount(int num);

      int GetThreadNum();
      bool HasThreads();
      int GetMaxThreads();
      int GetNumThreads();
      void NotifyWorkerThreads(bool force, bool async);
      bool IsInMultiThreadedSection();
      void SetInMultiThreadedSection(const bool value);
      static constexpr int MAX_THREADS = 32;
    }
    ```

- `Enqueue`: если воркеров нет — выполняет `packaged_task` синхронно и возвращает готовый `shared_future`;
  иначе создаёт `AsyncTask` (self-delete, `std::packaged_task`), назначает `wantedThread = 1 + id %
  (GetNumThreads()-1)` (эвристика «тяжёлого IO» для равномерности), пушит задачу и возвращает `future`.
  ([ThreadPool.h:1010](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L1010) — `VERIFIED_SOURCE`).
- `AddExtJob`: хранит внешние `spring::thread`/`std::future<void>` в `extThreads`/`extFutures` и переиспользует
  завершённые слоты; `ClearExtJobs` джойнит потоки/ждёт futures. Используется `CDemoRecorder::WriteDemoFile`.
- `SetThreadCount(wanted)`: clamp `1..GetMaxThreads()`; `SpawnThreads`/`KillThreads` создают/останавливают
  пары потоков для `async=false` и `async=true` (`workerThreads[2]`); при `KillThreads` выставляет `exitFlags[i]=true`,
  будит воркеров, join'ит и вычищает очереди. `GetNumThreads()` возвращает `workerThreads[false].size()+1`,
  поэтому вызов `SetThreadCount(0)` (как в `SpringApp::Kill`) после clamp'а к `1` приводит к `KillThreads(1, cur)`:
  цикл завершает и join'ит всех воркеров с индексами `cur-1..1`, остаётся только главный поток (индекс 0)
  ([ThreadPool.cpp:491](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L491), [ThreadPool.cpp:409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L409) — `VERIFIED_SOURCE`).
- `SetDefaultThreadCount`: определяет `threadCount=GetDefaultNumWorkers()`, вызывает `SetThreadCount`, затем
  распределяет affinity: `systemCores = GetSystemAffinityMask(threadCount)`, учитывает `SetCoreAffinity` и
  `ThreadPinPolicy`; воркеры получают `workerAvailCores`, главный — `mainAffinity`/предпочтительное ядро
  ([ThreadPool.cpp:626](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L626) — `VERIFIED_SOURCE`).
- `GetThreadNum()` — `_threadlocal int threadnum` (0 для главного/внешнего потока, 1..N для воркеров).
  `MultithreadedSection` (RAII в `ThreadPool.h`) выставляет `inMultiThreadedSection`; в коде движка он
  проверяется `IsInMultiThreadedSection()` (например, в отладочных проверках/некоторых подсистемах).

## 3. Как работают воркеры

```mermaid
flowchart TB
  subgraph Main["Главный/вызывающий поток (tid=0)"]
    For["for_mt / parallel / WaitForFinished"] --> Push["PushTaskGroup(group, queues[async][wantedThread])"]
    Push --> Wait["WaitForFinished: ExecuteLoop(tid) + помогать DoTask пока !finished"]
  end
  subgraph Pool["Workers tid=1..N-1"]
    W["WorkerLoop(tid, async): SetThreadNum, SetInMultiThreadedSection(true)"]
    W --> Do["DoTask: dequeue из глобальной очереди idx=0 и своей idx=tid"]
    Do --> Ex["ITaskGroup::ExecuteStep(tid) until false"]
    Ex --> Re["если low-priority && ShouldReschedule: переотправить в background queue"]
    Do --> Sleep["если задач нет: spin 30us (только tid==1), затем signal.wait_for(1us..30ms *1.25)"]
  end
  Main --> W
```

- `WorkerLoop(tid, async)` ([ThreadPool.cpp:239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L239)):
  - `SetThreadNum(tid)`, `SetInMultiThreadedSection(true)`, имя `worker%i`;
  - `ourSpinTime = 30us * (tid == 1)` — только первый воркер немного крутится перед сном, чтобы вероятнее
    проснуться первым; `maxSleepTime = 30ms`;
  - цикл `while (!DoTask(...))`: если прошло меньше `spinlockEnd` — spin; иначе
    `newTasksSignal[async].wait_for(sleepTime = min(sleepTime * 1.25, maxSleepTime))`.
- `DoTask(tid, async)` ([ThreadPool.cpp:144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L144)):
  - для `idx` в `{0}` (tid=0) или `{0, tid}` (tid>0): пытается взять задачу из глобальной и per-thread
    очередей; порядок проверки зависит от `CSyncChecker::InSyncedCode()`: в synced-секции сначала
    `taskQueues[async][idx]`, затем `taskQueuesSyncBackground`; вне synced — наоборот; в тестовой сборке —
    просто high→background.
  - если задача взята в глобальной очереди (`idx==0`), вызывает `NotifyWorkerThreads(true, async)` — будит
    остальных (стоимость пробуждения перекладывается на воркеров).
  - `reschedule = !IsHighPriority() && !SelfDelete() && ShouldReschedule()`; выполняет `ExecuteLoop(tid,false)`;
    если нужно — переставляет в `queue_background` (или в `taskQueuesSyncBackground` при dequeuing).
  - внутренний цикл `while (tryDequeue)` исполняет подряд все доступные задачи, пока очередь не опустеет.
- `WaitForFinished(taskGroup)` ([ThreadPool.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L270)):
  - вызывающий поток (включая воркер при вложенном `for_mt`) выполняет `ExecuteLoop(tid, true)`;
  - если группа уже завершена, но ещё в очереди — ждёт, помогая `DoTask`, затем сбрасывает состояние;
  - иначе будит воркеров и до завершения помогает `DoTask`; после 500 мс без прогресса повторно будит воркеров;
  - после ожидания гарантирует, что группа удалена из очереди (`while (IsInJobQueue()) DoTask(...)`), затем
    `ResetState(false, IsInTaskPool(), false)`.
- `ITaskGroup` (`ThreadPool.h:143`): хранит `remainingTasks`, `wantedThread`, `taskPoolMask`, `inTaskQueue`,
  `execLoopDone`, `id`, `ts`; `ExecuteLoop` вызывает `ExecuteStep(tid)` до `false`, замеряет время, при
  `SelfDelete()` удаляет себя (только для `AsyncTask`).
- `AsyncTask` (для `Enqueue`) — `IsAsyncTask()==true`, self-delete, результат через `packaged_task`/`shared_future`;
  исключения попадают в future. `SyncTask`/`TTaskGroup`/`TaskGroup` также доступны как шаблоны для `parallel_reduce`.
- `TaskPool` хранит до 256 recycled групп каждого типа; `for_mt` использует `static TaskPool<ForTaskGroup,F>`,
  поэтому тип `F` каждого различного лямбда-выражения инстанцирует свой пул (внимание к числу разных лямбд в
  горячем коде — каждая создаёт свой статический массив из 256 `shared_ptr`).

## 4. Ограничения и рекомендации

| Ограничение/правило | Деталь | Источник |
|---|---|---|
| Максимум потоков | `MAX_THREADS = 32`, `GetMaxThreads() = min(32, logical cores)`; `WorkerThreadCount` включает main | [ThreadPool.h:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L137), [ThreadPool.cpp:135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L135) |
| Вложенность | `for_mt` внутри `for_mt` работает (вызывающий поток исполняет `WaitForFinished`), но 256+ одновременных групп одного типа невозможны (assert); избегайте глубокой вложенности | [ThreadPool.h:744](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L744) |
| Исключения | `for_mt` не перехватывает; `Enqueue`/`AsyncTask` передаёт в `future` | `ThreadPool.h:410`, `ThreadPool.h:1010` |
| Отсутствие пула | В `DEDICATED`/тестовой сборке `for_mt` становится последовательным; код не должен зависеть от параллельности | `ThreadPool.h:7`, `dedicated/CMakeLists.txt:5` |
| Блокировки внутри задач | В `for_mt` нельзя брать `serverConnMutex`/долгие блокировки/вызывать Lua/GL; `for_mt` может исполняться на воркере, который держит вашу внешнюю блокировку (deadlock) | см. [synchronization.md](synchronization.md) |
| `for_mt_background` | Только полностью изолированные synced-задачи; результат обязан быть синхронизирован через `wait_for_mt_background`; в комментарии указано, что сейчас подходит только QTPFS | [ThreadPool.h:814](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L814) |
| Запись synced-данных | Только детерминированно после параллельной секции; см. `CUnitHandler::UpdateUnits`/`UnitScriptEngine::Tick` | [UnitHandler.cpp:416](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L416), [UnitScriptEngine.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptEngine.cpp#L141) |
| `AsyncTask`/`WaitForFinished` | `WaitForFinished` ассертит `!IsAsyncTask()`; для `Enqueue` используйте `future.get()`/`wait()` | [ThreadPool.cpp:274](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L274) |
| Тесты | `test/engine/System/testThreadPool.cpp` проверяет пул; в тестах assertions Catch2 не thread-safe (см. `test/AGENTS.md`) | `VERIFIED_SOURCE` |

## 5. Типичные ошибки

| Ошибка | Последствия | Как правильно |
|---|---|---|
| Бросать исключение в теле `for_mt` | `ForTaskGroup` не перехватывает — `std::terminate` | Не бросайте; для асинхронных задач используйте `Enqueue` и `future` |
| Вызывать `WaitForFinished` на `AsyncTask` | Assert (`WaitForFinished` ожидает `!IsAsyncTask()`) | Для `Enqueue` используйте `future.get()`/`wait()` |
| Запускать больше 256 одновременных/вложенных `for_mt` одного типа | Assert в `TaskPool::GetTaskGroup()` | Ограничивайте вложенность и число параллельных секций |
| Ожидать параллелизма в `DEDICATED`/тестах | `THREADPOOL` отключён, `for_mt` — обычный цикл | Код должен корректно работать и последовательно |
| Передавать в `for_mt` лямбды, захватывающие общие изменяемые данные | Гонки, недетерминированный результат/desync | Запись по индексам в отдельный массив, без `push_back`/общих карт |
| Использовать `for_mt_background` для произвольных задач | Требует полной изоляции; сейчас подходит только QTPFS | Обычный `for_mt`/`Enqueue`; фон — только с `wait_for_mt_background` |
| Много разных лямбда-типов в горячем коде | Каждый тип инстанцирует свой статический `TaskPool` (256 `shared_ptr`) | Выносите тело в функцию/шаблон с общим типом, где разумно |

## Связанные материалы

- [Многопоточность: обзор](index.md)
- [Синхронизация и потокобезопасность](synchronization.md)
- [Детерминизм и отладка desync](../networking/desync.md)
- [Производительность: уровни 4–5](../performance/index.md)
- [Изменение симуляции без нарушения детерминизма](../engine-development/modifying-simulation.md)

## Следующий шаг

Изучите примитивы блокировок и порядок их взятия: [Синхронизация и потокобезопасность](synchronization.md).

??? info "Источники и проверка достоверности"

    Утверждения проверены по pinned-коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`).

    Источники: `rts/System/Threading/ThreadPool.h`, `rts/System/Threading/ThreadPool.cpp`,
    `rts/System/Threading/SpringThreading.h`, `rts/System/Platform/Threading.cpp`,
    `rts/System/Platform/Linux/Futex.{h,cpp}`, `rts/System/ConcurrentQueue.h`.
