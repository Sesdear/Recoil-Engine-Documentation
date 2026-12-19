# Профилирование: Tracy, встроенный профайлер, GDB/perf

Практическое руководство по инструментам профилирования Recoil Engine
2026.11.11. Команды ниже не запускались в рамках подготовки документации (нет
игры/карты); статусы: `VERIFIED_SOURCE` — соответствие флагам/коду,
`DOCUMENTED` — из документации движка, `PARTIAL` — общие команды внешних
инструментов.

## 1. Встроенный профайлер (`CTimeProfiler` / `ProfileDrawer`)

### Включение и команды

- `/debug` — переключает debug-режим отрисовки и включает `CTimeProfiler` +
  `ProfileDrawer` ([`UnsyncedGameCommands.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1488-L1592)).
- `/debug sort <mode>` — сортировка списка: `alphabetical` (или `default`,
  `abc`), `totaltime`/`total`, `currenttime`/`curr`/`cur`/`current`,
  `maxtime`/`max`, `lag`.
- `/debug reset` — сбросить состояние профайлера/графиков.
- `/debug 0|1` — выключить/включить debug-режим.
- В `headless`-сборке при завершении игры (`GameEnd`) выводится
  `CTimeProfiler::PrintProfilingInfo()` в лог
  ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1908-L1925),
  [`TimeProfiler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/TimeProfiler.cpp#L428-L440)).

### Как это устроено

- `CTimeProfiler` хранит по 128 кадров (`numFrames = 128`) для каждого таймера;
  `SCOPED_TIMER`/`ZoneScopedNC` регистрируют именованные таймеры, `ScopedTimer`
  накапливает длительность ([`TimeProfiler.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/TimeProfiler.h#L20-L230)).
- При выключенном профайлере (`enabled == false`) обычные таймеры не пишутся;
  специальные (`SCOPED_SPECIAL_TIMER`) продолжают учитываться. Специальные
  таймеры: `Sim`, `Draw`, `Lua::Callins::Synced`, `Lua::Callins::Unsynced`,
  `Lua::CollectGarbage::Synced`, `Lua::CollectGarbage::Unsynced`
  ([`TimeProfiler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/TimeProfiler.cpp#L119-L127),
  [`Game.cpp:1807`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1807),
  [`Game.cpp:1497`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1497)).
- `CTimeProfiler::Update()` вызывается из timed job с частотой 1 Гц
  (`Profiler::Update` в `CGame::AddTimedJobs`), а `GetTimeRecord` доступен из
  Lua unsynced ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L340-L355),
  [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L612-L666)).

### Чтение из Lua (unsynced)

```lua
local names = Spring.GetProfilerRecordNames()
for _, name in ipairs(names) do
    local total, current, maxDt, pct, peak = Spring.GetProfilerTimeRecord(name)
    if total > 0 then
        Spring.Echo(string.format("%-32s total=%.2fms cur=%.2fms max=%.2fms %.1f%%",
            name, total, current, maxDt, pct * 100))
    end
end
```

Для временного ряда вызовите `Spring.GetProfilerTimeRecord(name, true)` —
шестое возвращаемое значение содержит таблицу из 128 значений длительности
([`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L626-L652)).
Таймеры `Spring.GetTimer`/`DiffTimers` также доступны только в unsynced-контексте
([`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L779-L903)).

### Сборка с дополнительными Tracy-зонами

`RECOIL_DETAILED_TRACY_ZONING` включает `RECOIL_DETAILED_TRACY_ZONE` (обычно
no-op) по всему коду; предназначена только для отладки/тестирования
([`TracyDefs.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Misc/TracyDefs.h),
[`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L300-L306)).

## 2. Tracy

### Сборка

CMake-опции (`rts/lib/CMakeLists.txt`):

- `TRACY_ENABLE` (default `OFF`) — включить клиент Tracy;
- `TRACY_ON_DEMAND` (default `ON`) — подключаться к уже работающему процессу;
- `TRACY_PROFILE_MEMORY` (default `OFF`) — профилировать память (дорого;
  некоторые места с raw malloc требуют осторожности);
- `RECOIL_DETAILED_TRACY_ZONING` (default `OFF`);
- при `TRACY_ENABLE=ON` включается `RMLUI_TRACY_PROFILING` (default `ON`).

Источник: [`rts/lib/CMakeLists.txt:182-201`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L182-L201).
Пример из документации движка (Docker-сборка):

```bash
./build.sh -o -t RELEASE -C -DTRACY_ENABLE=1 -p linux-64
```

([`profiling-with-tracy.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/profiling-with-tracy.md)).
Для обычной CMake-сборки эквивалент:

```bash
cmake -B build-tracy -DCMAKE_BUILD_TYPE=RELWITHDEBINFO \
  -DTRACY_ENABLE=ON -DRECOIL_DETAILED_TRACY_ZONING=OFF
cmake --build build-tracy -j
```

(Команда не проверялась в этом окружении; `PARTIAL`.)

### Клиент и подключение

- Официальный клиент Tracy обычно использует ту же версию протокола, что и
  библиотека в движке. В `changelog-2025-04.markdown` указано обновление Tracy
  до v0.11.1, а статья `profiling-with-tracy.md` ссылается на релиз v0.9.1 —
  используйте клиент, соответствующий версии библиотеки из вашей сборки
  ([`changelog-2025-04.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-04.markdown#L23-L25)).
- Запустите игру, запустите Tracy-клиент и нажмите Connect; при ошибке
  инструментации повторите подключение (как описано в официальной статье).
- В Tracy-сборках доступны:
  - CPU-зоны `ZoneScoped`/`SCOPED_TIMER`/`SCOPED_SPECIAL_TIMER`;
  - GPU-зоны через `TracyGpu.h` (OpenGL timer queries; требуют OpenGL 3.3 или
    `ARB_timer_query`) и GPU-зоны из `gl.PushDebugGroup`/`gl.PopDebugGroup`
    ([`TracyGpu.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Misc/TracyGpu.h),
    [`changelog-2025-04.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-04.markdown#L24-L27),
    [`doc/pr-changelogs/3576.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/pr-changelogs/3576.md));
  - графики `PresentedFrameTime`, `PresentedFrameLag`, графики VRAM и памяти
    (в сборках с соответствующей поддержкой);
  - сообщения лога: `TracySink.cpp` отправляет записи ILog в Tracy как
    `TracyMessage` ([`TracySink.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Log/TracySink.cpp)).
- **Память:** при `USE_MIMALLOC=ON` (по умолчанию) учёт аллокаций идёт через
  `MemoryOverride.cpp` + Tracy; `TraceMemory.cpp` подключается только если
  `TRACY_PROFILE_MEMORY` включён **и** mimalloc отключён
  ([`rts/System/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/CMakeLists.txt#L1-L6)).
  Включайте memory profiling осознанно: он замедляет выполнение и требует
  осторожности с кодом, использующим raw `malloc`.

### Tracy из Lua

`tracy::LuaRegister(L)` вызывается при создании каждого Lua-handle
([`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L178-L184)).
В `lua` доступны (мета-описание — `rts/Lua/library/tracy.lua`):

```lua
tracy.ZoneBegin("MyScope")   -- или ZoneBeginN/ZoneBeginS/ZoneBeginNS
-- ... код ...
tracy.ZoneEnd()
tracy.Message("some event")
```

При `TRACY_ENABLE` дополнительно доступны `tracy.LuaTracyPlotConfig(name, type,
stepwise, fill, colorBGR)` и `tracy.LuaTracyPlot(name, value)` для
пользовательских графиков ([`LuaTracyExtra.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTracyExtra.cpp)).
Без `TRACY_ENABLE` макросы Tracy превращаются в no-op, а `LuaTracyExtra` не
регистрируется.

### Что смотреть в Tracy

1. **CPU.** Найдите кадр с пиком и разложите его на `Sim`, `Draw`, `Update`,
   `Lua::Callins::*`, `Sim::*`, `ECS::*`, `ThreadPool::*`.
2. **GPU.** GPU-зоны (если доступны timer queries) показывают стоимость
   отрисовки; `gl.PushDebugGroup` из Lua позволяет подписать свои проходы.
3. **Потоки.** Включите потоки ThreadPool/QTPFS, проверьте баланс и простои.
4. **Память.** Графики VRAM/аллокаций помогают заметить утечки/пики.
5. **До/после.** Сравнивайте одинаковые сценарии и длительности прогрева.

## 3. GDB, perf и другие внешние инструменты

> Команды ниже — стандартные примеры для Linux; в этом окружении они не
> запускались против игры (`PARTIAL`).

- **Сборка с символами:** `CMAKE_BUILD_TYPE=DEBUG` или
  `RELWITHDEBINFO` с `-g` (см. [`building-without-docker.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md)).
  `COMPRESS_DEBUG_SYMBOLS` сжимает debug sections.
- **GDB:**

```bash
gdb --args ./spring --window --isolation --isolation-dir /path/to/data startscript.txt
# (gdb) set pagination off
# (gdb) run
# при падении:
# (gdb) thread apply all bt full
# (gdb) bt
```

  `CrashHandler` в Linux использует `libunwind`/`backtrace` и `addr2line`
  (или `.dbg`-файлы), печатает stacktrace в лог и пишет путь к `infolog.txt`
  ([`Linux/CrashHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Linux/CrashHandler.cpp#L39-L80)).
  `Watchdog` с `HangTimeout` (default 60 с) печатает stacktrace потоков при
  зависании ([`Watchdog.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L15-L60)).
- **perf:**

```bash
perf record -F 99 -g -- ./spring-headless --isolation --isolation-dir /path/to/data startscript.txt
perf report --call-graph graph,0.5,caller
```

  Для символьных имён может понадобиться `perf` с доступами и сборка с `-g`.
- **LD_PRELOAD/valgrind/ASan:** см. [../debugging/memory-leaks.md](../debugging/memory-leaks.md);
  CMake поддерживает `USE_ASAN`, `USE_VALGRIND`, `DEBUG_BOUNDSCHECK`,
  `DEBUG_SIGNAL_NANS`, `SYNC_HISTORY` ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L250-L380)).

## 4. Рекомендуемый рабочий процесс

```mermaid
flowchart TD
    A[Воспроизвести сценарий] --> B[Измерить базовые Sim/Draw через /debug]
    B --> C{Есть подозрение на C++ или рендер?}
    C -->|Lua| D[Таймеры Lua/Tracy Lua zones]
    C -->|C++/GPU| E[Tracy-сборка]
    E --> F[Анализ CPU/GPU зон и памяти]
    D --> G[Оптимизация + повторный замер]
    F --> G
    G --> H[Проверка sync, реплеев, стабильности]
```

## Типичные ошибки

| Ошибка | Почему мешает | Как правильно |
|---|---|---|
| Подключать Tracy после интересного интервала при `TRACY_ON_DEMAND=ON` | События до подключения не попадают в трассу | Подключайтесь заранее или соберите с `TRACY_ON_DEMAND=OFF` |
| Ждать CPU-зоны/Draw в сборке без `TRACY_ENABLE` | Макросы Tracy — no-op, Lua-регистрация отсутствует | Соберите с `TRACY_ENABLE=ON` и проверьте версию клиента Tracy |
| Читать обычные таймеры без `/debug` | При `enabled == false` пишутся только special timers | Включите `/debug` (или используйте special timers/Tracy) |
| Ждать абсолютных чисел от профайлера без фиксации железа/сборки | Значения зависят от железа, драйвера, сборки | Сравнивайте одинаковые сценарии на одной конфигурации |
| Включать `TRACY_PROFILE_MEMORY` с mimalloc и ждать `TraceMemory.cpp` | При `USE_MIMALLOC=ON` учёт идёт через `MemoryOverride.cpp`; `TraceMemory.cpp` подключается только при `TRACY_PROFILE_MEMORY` и отключённом mimalloc | Учитывайте это; memory profiling замедляет выполнение |
| Запускать `--list-ceg-classes` как инструмент профилирования | В бинарнике 2026.11.11 он падает с segfault (найденный дефект) | Не используйте; см. ограничения ниже |

## Ограничения

- Встроенный профайлер и Tracy дают относительную картину; абсолютные значения
  зависят от железа, драйвера и сборки.
- При `TRACY_ON_DEMAND` трасса не содержит событий до подключения клиента;
  подключайтесь до интересующего интервала или отключите on-demand в тестовой
  сборке (`TRACY_ON_DEMAND=OFF`).
- `--list-ceg-classes` в официальном бинарнике 2026.11.11 падает с segfault
  (найденный дефект); это не инструмент профилирования и его вывод
  отсутствует.

## Связанные материалы

- [index.md](index.md), [bottlenecks.md](bottlenecks.md)
- [../debugging/profilers.md](../debugging/profilers.md)
- [../debugging/cpp-crash.md](../debugging/cpp-crash.md)

## Следующий шаг

Перейдите к уровням оптимизации, начиная с контента и Lua: [Уровень 1: контент](level1-content.md) и [Уровень 2: Lua](level2-lua.md).

??? info "Источники и проверка достоверности"

    `rts/System/TimeProfiler.*`, `rts/Game/Game.cpp`, `rts/Game/UnsyncedGameCommands.cpp`,
    `rts/Lua/LuaUnsyncedRead.cpp`, `rts/Lua/LuaTracyExtra.cpp`,
    `rts/System/Misc/TracyDefs.h`, `rts/System/Misc/TracyGpu.h`,
    `rts/lib/CMakeLists.txt`, `doc/site/content/development/profiling-with-tracy.md`,
    `doc/pr-changelogs/3576.md`.

    Команды внешних инструментов (GDB/perf/CMake-сборка Tracy) в этом окружении не
    запускались (`PARTIAL`); соответствие флагам/коду проверено по исходникам (`VERIFIED_SOURCE`).
