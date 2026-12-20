# Профайлинг и диагностика производительности

Краткая шпаргалка по инструментам профилирования Recoil Engine
**2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): встроенный
`CTimeProfiler`, команда `/debug`, Tracy, GDB и `perf`. Подробная методика
измерений и оптимизации — в [../performance/profiling.md](../performance/profiling.md)
и [../performance/index.md](../performance/index.md). Инструменты в этом
окружении не собирались и не запускались (`PARTIAL`).

## Встроенный `CTimeProfiler`

- `/debug` — включает debug-отрисовку (`globalRendering->drawDebug`),
  `ProfileDrawer` и `CTimeProfiler::SetEnabled(true)`.
- `/debug sort <alphabetical|totaltime|currenttime|maxtime|lag>` — сортировка
  списка (алиасы: `abc`, `total`, `curr`/`cur`/`current`, `max`, `lag`).
- `/debug reset` — сброс профайлера/графиков.
- Специальные таймеры (`SCOPED_SPECIAL_TIMER`) пишутся даже при выключенном
  профайлере: `Sim`, `Draw`, `Lua::Callins::Synced`,
  `Lua::Callins::Unsynced`, `Lua::CollectGarbage::Synced`,
  `Lua::CollectGarbage::Unsynced`.
- В `headless`-сборке при `GameEnd` печатается `PrintProfilingInfo()` в лог.
- Чтение из Lua (unsynced): `Spring.GetProfilerRecordNames()`,
  `Spring.GetProfilerTimeRecord(name, frameData?)` — возвращает
  `total, current, max_dt, time_pct, peak_pct[, frameData]`.

```lua
-- Unsynced LuaUI/LuaRules/draw.lua: вывод топ-таймеров после /debug
for _, name in ipairs(Spring.GetProfilerRecordNames()) do
    local total, cur, maxDt, pct, peak = Spring.GetProfilerTimeRecord(name)
    if pct and pct > 0.01 then
        Spring.Echo(string.format("%-34s total=%.1fms cur=%.2fms max=%.2fms %.1f%%",
            name, total, cur, maxDt, pct * 100))
    end
end
```

## Tracy

- Сборка: `-DTRACY_ENABLE=ON` (опция в `rts/lib/CMakeLists.txt`), опционально
  `TRACY_ON_DEMAND=OFF`, `TRACY_PROFILE_MEMORY=ON`,
  `RECOIL_DETAILED_TRACY_ZONING=ON`.
- Запуск: игра + Tracy-клиент (официальный релиз), Connect. Для Docker-сборки
  в документации движка приведено:
  `./build.sh -o -t RELEASE -C -DTRACY_ENABLE=1 -p linux-64`.
- Макросы: `ZoneScoped`, `SCOPED_TIMER`, `SCOPED_SPECIAL_TIMER`,
  `SCOPED_ONCE_TIMER`, `FrameMarkStart/End("SimFrame")`; GPU-зоны —
  `TracyGpu.h` (OpenGL timer queries, OpenGL 3.3 или `ARB_timer_query`).
- Из Lua: `tracy.ZoneBegin/ZoneEnd/ZoneName/ZoneText/Message` и (при
  `TRACY_ENABLE`) `tracy.LuaTracyPlotConfig/LuaTracyPlot`.
- Лог также уходит в Tracy как `TracyMessage` (`TracySink.cpp`).

## GDB и perf

```bash
# Запуск под GDB (сборка DEBUG/RELWITHDEBINFO с -g)
gdb --args ./spring --window --isolation --isolation-dir /path/to/data startscript.txt
# (gdb) set pagination off
# (gdb) run
# (gdb) thread apply all bt full

# Сэмплирование perf (Linux)
perf record -F 99 -g -- ./spring-headless --isolation --isolation-dir /path/to/data startscript.txt
perf report
```

- `CrashHandler` сам печатает stacktrace при SIGSEGV/SIGABRT и т.п. через
  `libunwind` + `addr2line`.
- `Watchdog` (`HangTimeout`, default 60 с) печатает stack traces потоков при
  зависании ([`Watchdog.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L15-L175)).
- Для точных символов используйте debug-сборку или `.dbg`-файлы рядом с
  бинарником (`LocateSymbolFile` в `Linux/CrashHandler.cpp`).

## Прочее

- `Spring.GetTimerMicros()` + `DiffTimers(..., true, true)` — ручной замер
  участков unsynced Lua (таймеры имеют микросекундное разрешение).
- `Spring.GetLuaMemUsage()`, `[LuaMemPool::LogStats]` — память Lua.
- `Platform.*`, `Engine.FeatureSupport.*` — версия/GPU/CPU/настройки
  ([`LuaConstPlatform.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstPlatform.cpp)).
- В `headless` нет рендера — используйте его для отделения sim-нагрузки; для
  unattended-рендера — `--background-window`
  ([`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L133)).

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| `/debug` ничего не рисует | Запущен `spring-headless` (нет рендера) или не открыт overlay | Используйте обычный `spring` и `/debug`; в headless смотрите `PrintProfilingInfo()` в логе |
| `Spring.GetProfilerTimeRecord` возвращает пусто/nil | Профайлер не включён или имя таймера не совпадает | Выполните `/debug`, перечислите имена через `Spring.GetProfilerRecordNames()` |
| Tracy-клиент не подключается | Клиент и библиотека разных версий или сборка без `TRACY_ENABLE` | Соберите движок с `TRACY_ENABLE=ON` и используйте соответствующий клиент |
| Зоны Lua/Tracy отсутствуют | Сборка без `TRACY_ENABLE` или вызовы из synced-контекста | Проверьте флаги сборки и контекст вызова (Tracy API — unsynced) |
| `perf record` не даёт символов | Нет debug-символов или ограничения `perf_event_paranoid` | Используйте DEBUG/RELWITHDEBINFO и настройте права `perf` |
| `--list-ceg-classes` падает | Это не профайлер, а известный дефект бинарника 2026.11.11 | Не используйте команду; для профайлинга — `/debug`/Tracy |

??? note "Внутреннее устройство движка (C++)"
    - `/debug` обрабатывается в `UnsyncedGameCommands.cpp`
      ([`UnsyncedGameCommands.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1488-L1592)).
    - Специальные таймеры перечислены в
      [`TimeProfiler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/TimeProfiler.cpp#L119-L127);
      `PrintProfilingInfo()` при `GameEnd` в headless —
      [`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1908-L1925).
    - Lua API профайлера:
      [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L612-L666).
    - Tracy-опции сборки:
      [`rts/lib/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L182-L201),
      [`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L300-L306).
    - `GetTimerMicros`/`DiffTimers` в
      [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L793-L800),
      [`DiffTimers`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L877-L884).
    - `Platform.*`/`Engine.FeatureSupport.*` — `LuaConstPlatform.cpp`,
      `LuaConstEngine.cpp`.

## Ограничения

- Tracy-сборка и весь инструментарий в этом окружении не собирались/не
  запускались (`PARTIAL`); проверяйте команды на своей машине.
- `--list-ceg-classes` в 2026.11.11 падает с segfault — не инструмент
  профилирования.
- В `spring-headless` нет рендера и GPU-таймеров; снимайте только
  симуляционную/CPU-нагрузку.

## Связанные разделы

- [../performance/profiling.md](../performance/profiling.md)
- [../performance/bottlenecks.md](../performance/bottlenecks.md)
- [cpp-crash.md](cpp-crash.md), [logging.md](logging.md)
- [../troubleshooting/low-fps.md](../troubleshooting/low-fps.md)

??? info "Источники и проверка достоверности"
    - `rts/System/TimeProfiler.*`, `rts/Game/Game.cpp`,
      `rts/Game/UnsyncedGameCommands.cpp`, `rts/Lua/LuaUnsyncedRead.cpp`,
      `rts/Lua/LuaTracyExtra.cpp`, `rts/System/Misc/TracyDefs.h`,
      `rts/System/Misc/TracyGpu.h`, `rts/lib/CMakeLists.txt`,
      `doc/site/content/development/profiling-with-tracy.md`.
    - Команды/API подтверждены по исходникам (`VERIFIED_SOURCE`); запуск
      profiler/Tracy/perf не выполнялся (`PARTIAL`).

## Следующий шаг

Если подозрение на расхождение клиентов, а не на медленный код, переходите к
[desync-debugging.md](desync-debugging.md).
