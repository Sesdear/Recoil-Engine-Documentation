# Падения и ошибки C++

Как устроены исключения, аварийные сообщения, stack traces и отладочные сборки
Recoil Engine 2026.11.11.

## Исключения

Определены в [`Exceptions.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Exceptions.h):

| Исключение | Когда возникает |
|---|---|
| `user_error` | Некорректная конфигурация/установка пользователя (например, дубликат basecontent, отсутствие writable data-dir) |
| `content_error` | Ошибка контента: не найден/битый файл, невалидный `modinfo.lua`/`mapinfo.lua`/`modrules.lua`, ошибка загрузки модели/карты/дефов |
| `opengl_error` | Сбой OpenGL (FBO, контекст и т.п.) |
| `unsupported_error` | Неподдерживаемая система/драйвер (нет обязательных расширений OpenGL/GLSL) |
| `network_error` / `port_in_use_error` | Ошибки сокета/порта |

- `Errorhandler` (`ErrorMessageBox`) для обычной сборки показывает диалог
  (кроме `HEADLESS`/`DEDICATED`), логирует `[ErrorMessageBox] errorMsg="..."
  msgCaption="..."` и завершает процесс; в `DEDICATED` просто логирует и
  завершает, в `HEADLESS` — без диалога
  ([`errorhandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/errorhandler.cpp#L32-L100)).
- `content_error` при загрузке игры собирается в `contentErrors` и в конце
  показывается как `"Recoil: caught content_error(s)"` (или логируется в
  headless/dedicated) ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L530-L545)).
- Исключения в `SpringApp::RunScript`/`StartScript` оборачиваются в
  `content_error("Invalid script file\n...")` / сообщения о недоступности
  скрипта ([`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L610-L665)).

## `CrashHandler` и stack trace (Linux)

- `rts/System/Platform/Linux/CrashHandler.cpp` устанавливает обработчики
  сигналов; при падении разворачивает стек через `libunwind` (до 100 кадров),
  переводит адреса через `addr2line` (или `atos` на macOS) и пишет
  `Halted Stacktrace for Spring <version> (<signal>) using libunwind:` в лог.
  Для работы с именами функций нужны debug-символы: ищутся
  `<binary>.dbg`, `/usr/lib/debug/<path>/<binary>`, либо сам бинарник с `-g`
  ([`Linux/CrashHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Linux/CrashHandler.cpp#L39-L180),
  [`Linux/CrashHandler.cpp:780-940`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Linux/CrashHandler.cpp#L780-L940)).
- В сообщении об аварии указывается путь к `infolog.txt`; текст стектрейса
  также попадает в лог.

## Watchdog (зависания)

- `Watchdog` (`HangTimeout` int, default `60`, min `-1`, max `600`; `-1` —
  отключить) следит за потоками main/load/audio/vfsi; если поток не обновлял
  таймер дольше `HangTimeout`, логирует `[Watchdog] Hang detection triggered...`
  и печатает stack traces всех активных потоков (`PrepareStacktrace`/
  `SuspendedStacktrace`) ([`Watchdog.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L15-L175)).
- Зависание может быть не бесконечным циклом, а ожиданием загрузки/дедлоком;
  стектрейс Watchdog помогает понять, какой поток заблокирован.

## Отладочные сборки и CMake-опции

См. [`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt):

| Опция | Default | Назначение |
|---|---|---|
| `CMAKE_BUILD_TYPE` | `RELWITHDEBINFO` | `DEBUG` (assert'ы, `-DDEBUG -D_DEBUG -DNO_CATCH_EXCEPTIONS`, без `NDEBUG`), `RELWITHDEBINFO`, `RELEASE`, `PROFILE` |
| `USE_ASAN` | `OFF` | AddressSanitizer (`-fsanitize=address -fPIC -fno-omit-frame-pointer -O2`) |
| `USE_VALGRIND` | `OFF` | Поддержка Valgrind (ищет Valgrind; включает `MI_TRACK_VALGRIND` для mimalloc) |
| `DEBUG_BOUNDSCHECK` | `OFF` | Проверка границ массивов/указателей |
| `DEBUG_SIGNAL_NANS` | `${DEBUG_BUILD}` | Сигнализация NaN (GCC) |
| `SYNC_HISTORY` | принудительно `ON` в текущем CMake | История sync-чекера для desync (см. `DumpHistory`) |
| `COMPRESS_DEBUG_SYMBOLS` | `OFF` | Сжатие debug-секций (`ld.gold`) |
| `SYNCCHECK` | `ON` | Sync-чексуммы (обязательно для онлайн-игры) |
| `RECOIL_DETAILED_TRACY_ZONING` | `OFF` | Доп. Tracy-зоны (только отладка/тесты) |

Отдельных CMake-опций для UBSan/TSan в pinned `CMakeLists.txt` **не найдено**
(можно добавить вручную через `CUSTOM_COMPILER_DEFINITIONS`/`CMAKE_CXX_FLAGS`,
но это может нарушить sync — CMake предупреждает о кастомных флагах).

- `--test-creg` запускает `creg::RuntimeTest()` (проверка полноты CREG-классов)
  и завершает процесс ([`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L515-L520)).
- `--safemode` отключает часть «проблемных» настроек (safemodeValue, например
  `Shadows=-1`, `Water=0`, `PathingThreadCount=1`, `WorkerThreadCount=0`).
- `LoadingMT` — экспериментальная загрузка игры в отдельном потоке; описание
  в исходнике предупреждает о возможных visual glitches/crashes/deadlocks
  ([`LoadScreen.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L46)).

## GDB / LLDB

```bash
# Сборка с символами (пример конфигурации):
cmake -B build-dbg -DCMAKE_BUILD_TYPE=DEBUG -G Ninja
cmake --build build-dbg

# GDB
gdb --args ./build-dbg/spring --window --write-dir /tmp/opencode/dbg-out startscript.txt
# (gdb) set pagination off
# (gdb) run
# (gdb) thread apply all bt full
# (gdb) frame N; info locals; info args
```

- Для `content_error`/`user_error` удобно поставить breakpoint на
  `ErrorMessageBox` или `__cxa_throw` (если ловите конкретное исключение).
- Для зависаний можно подключиться к живому процессу (`gdb -p <pid>`), если
  это разрешено системой; Watchdog уже печатает stack traces автоматически.
- `LLDB` использует те же принципы (`lldb -- ./spring ...`, `bt all`).

## Известные дефекты и подводные камни

- **`--list-ceg-classes` в 2026.11.11 падает с SIGSEGV** (код 139; stdout
  пуст). Это дефект официального бинарника (`VERIFIED_RUNTIME`); не
  используйте эту команду и её вывод.
- `--list-*` (`--list-config-vars`, `--list-def-tags`,
  `--list-synced-commands`, `--list-unsynced-commands`, `--list-ai-interfaces`,
  `--list-skirmish-ais`) работают и печатают JSON/текст в stdout; см.
  `inventory/runtime/` (`../../inventory/runtime/`).
- Ассерты (`assert`) активны в DEBUG-сборках и могут отсутствовать в RELEASE;
  падение в release без stack trace может быть UB/повреждением памяти —
  проверяйте ASan/Valgrind-сборкой ([memory-leaks.md](memory-leaks.md)).
- Если `infolog.txt` обрывается на середине строки — уменьшите
  `LogFlushLevel` (например, до 40), чтобы чаще сбрасывать файл на диск.

## Связанные разделы

- [index.md](index.md), [logging.md](logging.md), [memory-leaks.md](memory-leaks.md)
- [../performance/profiling.md](../performance/profiling.md)
- [../troubleshooting/freezes-and-crashes.md](../troubleshooting/freezes-and-crashes.md)
- [../performance/level5-engine-source.md](../performance/level5-engine-source.md)

## Источники

`rts/System/Exceptions.h`, `rts/System/Platform/errorhandler.cpp`,
`rts/System/Platform/Linux/CrashHandler.cpp`, `rts/System/Platform/Watchdog.cpp`,
`CMakeLists.txt`, `rts/System/SpringApp.cpp`, `rts/Game/Game.cpp`.
