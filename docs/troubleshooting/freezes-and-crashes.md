# Зависания и падения

Симптомы: игра перестаёт реагировать (окно «Not Responding»/зависший процесс),
аварийно завершается, появляется диалог ошибки.

## Разделите: зависание или падение

- **Зависание (hang):** процесс жив, но не отвечает. `Watchdog` (`HangTimeout`,
  default 60 секунд) печатает в лог
  `[Watchdog] Hang detection triggered for Spring <version>` и stack traces
  потоков main/load/audio/vfsi
  ([`Watchdog.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L15-L175)).
  Установите `HangTimeout=-1`, чтобы отключить, или уменьшите для диагностики.
- **Падение (crash):** процесс завершился (SIGSEGV/SIGABRT/исключение).
  `CrashHandler` печатает `Halted Stacktrace ...` в лог (Linux: libunwind +
  `addr2line`), сообщение об аварии указывает путь к `infolog.txt`
  ([`Linux/CrashHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Linux/CrashHandler.cpp#L780-L1020)).
- **Диалог ошибки:** `ErrorMessageBox` для `content_error`/`user_error`/
  `unsupported_error` показывает сообщение (в обычной сборке) и завершает
  процесс; в `headless`/`dedicated` — только лог
  ([`errorhandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/errorhandler.cpp#L85-L99)).

## Типичные причины

### Зависания

- Бесконечный цикл/очень тяжёлая операция в Lua-callin (synced или unsynced):
  проверьте `infolog.txt` и последний активный обработчик; `HangTimeout` stack
  trace укажет поток.
- Дедлоки загрузки/потоков: `LoadingMT=1` — экспериментальная загрузка в
  потоке (описание предупреждает о deadlock/crash) → установите `LoadingMT=0`.
- Ожидание сети/таймаут: `NetworkTimeout`, `InitialNetworkTimeout`,
  потеря соединения (см. [../configuration/springsettings.md](../configuration/springsettings.md));
  `GameEndOnConnectionLoss` (default true) завершает игру при потере
  соединения.
- Зависание при загрузке архива/модели/шейдера: смотрите последнюю строку
  `infolog.txt` и таймеры `Watchdog`; включайте `LogSections=ArchiveScanner,VFS,Model,Shader`.
- `LoadingMT`/огромные модели/текстуры/карта могут привести к долгой
  загрузке — это не обязательно бесконечный цикл.

### Падения (crash)

- **Известный дефект 2026.11.11:** `./spring --list-ceg-classes` падает с
  SIGSEGV (exit 139, пустой stdout) — `VERIFIED_RUNTIME`. Не используйте эту
  команду.
- **Ошибки контента/моделей/карт:** `content_error` (иногда с последующим
  падением при необработанной ситуации) — см.
  [game-wont-load.md](game-wont-load.md), [model-not-loading.md](model-not-loading.md).
- **Повреждение памяти/гонки:** особенно в C++/render/pathfinding; в 2026.09
  исправлены гонка QTPFS (staging запросов) и падение при загрузке
  сохранения/сбое загрузки; проверяйте, что используете 2026.11.11, и
  собирайте с ASan/Valgrind при воспроизводимости
  ([../debugging/memory-leaks.md](../debugging/memory-leaks.md)).
- **GPU/драйвер:** ошибки OpenGL/падение драйвера; `CrashHandler` помечает
  stacktrace с `libGL`/`*_dri.so`/`libnvidia-glcore.so` как проблему
  драйвера. Попробуйте `--safemode`, обновить/переустановить драйвер,
  `--window`.
- **Lua OOM/ошибки:** `[OOM] synced=...`/`not enough memory`; ошибка в
  callin'е обычно не роняет процесс, но может привести к удалению handle;
  см. [../debugging/memory-leaks.md](../debugging/memory-leaks.md).
- **Повреждённые/несовместимые сохранения:** в 2026.09 исправлено падение
  при загрузке повреждённого save (теперь ошибка/попап); на старых версиях
  возможно падение.
- **Несовместимый реплей:** `DemoReader` без `DisableDemoVersionCheck`
  бросает `runtime_error` при несовпадении версии/заголовка; в debug-сборках
  проверка версии отключена.

## Диагностика

1. Сохраните `infolog.txt`, `stdout/stderr`, `startscript.txt`,
   `springsettings.cfg`; зафиксируйте `--sync-version`.
2. Для зависания дождитесь `Watchdog`-стектрейса (`HangTimeout` ≤ 60 с) или
   подключитесь GDB (`gdb -p <pid>`, `thread apply all bt`).
3. Для падения найдите `Halted Stacktrace`/`[FATAL ERROR]`/последнее
   исключение в `infolog.txt`; при необходимости соберите DEBUG/ASan-сборку
   и воспроизведите под GDB (см. [../debugging/cpp-crash.md](../debugging/cpp-crash.md)).
4. Проверьте свежий data-dir (`--isolation --isolation-dir` + `--write-dir`),
   `--safemode`, отключение пользовательских виджетов/модов.
5. Для ошибок Lua включите `LogSections`/`LogFlushLevel=40`; см.
   [../debugging/lua-errors.md](../debugging/lua-errors.md).

## Связанные разделы

- [../debugging/cpp-crash.md](../debugging/cpp-crash.md),
  [../debugging/memory-leaks.md](../debugging/memory-leaks.md),
  [../debugging/logging.md](../debugging/logging.md)
- [engine-wont-start.md](engine-wont-start.md), [game-wont-load.md](game-wont-load.md),
  [low-fps.md](low-fps.md)
- [../performance/profiling.md](../performance/profiling.md)

## Источники

`rts/System/Platform/Watchdog.cpp`, `rts/System/Platform/Linux/CrashHandler.cpp`,
`rts/System/Platform/errorhandler.cpp`, `rts/Game/LoadScreen.cpp`,
`rts/System/LoadSave/DemoReader.cpp`, `rts/System/GlobalConfig.cpp`,
`doc/site/content/changelogs/changelog-2026-09.markdown`.
