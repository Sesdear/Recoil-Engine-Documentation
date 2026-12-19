# Зависания и падения

Симптомы: игра перестаёт реагировать (окно «Not Responding»/зависший процесс),
аварийно завершается, появляется диалог ошибки. Страница помогает отличить
зависание от падения и собрать данные для диагностики Recoil Engine
**2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Проверки
основаны на pinned-исходниках (`VERIFIED_SOURCE`); проблемные запуски в этом
окружении не воспроизводились (`PARTIAL`).

## Зависание или падение

| Симптом | Что происходит | Что смотреть |
|---|---|---|
| **Зависание (hang)** | Процесс жив, но не отвечает | `Watchdog` (`HangTimeout`, default 60 с) пишет `[Watchdog] Hang detection triggered for Spring <version>` и stack traces потоков main/load/audio/vfsi. Можно отключить `HangTimeout=-1` или уменьшить для диагностики |
| **Падение (crash)** | Процесс завершился (SIGSEGV/SIGABRT/исключение) | `CrashHandler` печатает `Halted Stacktrace ...` в лог (Linux: libunwind + `addr2line`), сообщение об аварии указывает путь к `infolog.txt` |
| **Диалог ошибки** | `ErrorMessageBox` для `content_error`/`user_error`/`unsupported_error` показывает сообщение (в обычной сборке) и завершает процесс; в `headless`/`dedicated` — только лог | `infolog.txt`, `[ErrorMessageBox] errorMsg=...` |

## Типичные причины

### Зависания

- Бесконечный цикл/очень тяжёлая операция в Lua-callin (synced или unsynced):
  проверьте `infolog.txt` и последний активный обработчик; `HangTimeout`
  stacktrace укажет поток.
- Дедлоки загрузки/потоков: `LoadingMT=1` — экспериментальная загрузка в
  потоке (описание предупреждает о deadlock/crash) → установите `LoadingMT=0`.
- Ожидание сети/таймаут: `NetworkTimeout`, `InitialNetworkTimeout`, потеря
  соединения (см. [../configuration/springsettings.md](../configuration/springsettings.md));
  `GameEndOnConnectionLoss` (default true) завершает игру при потере
  соединения.
- Зависание при загрузке архива/модели/шейдера: смотрите последнюю строку
  `infolog.txt` и таймеры `Watchdog`; включайте
  `LogSections=ArchiveScanner,VFS,Model,Shader`.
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

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Зависание при загрузке | Включён экспериментальный `LoadingMT=1` | Установите `LoadingMT=0` |
| `infolog.txt` обрывается перед падением | Warning'и не сброшены на диск (`LogFlushLevel=50`) | Установите `LogFlushLevel=40`; сохраняйте stdout/stderr |
| Не удаётся получить stack trace | Нет debug-символов или сборка без отладки | Используйте DEBUG/RELWITHDEBINFO или `.dbg`-файлы рядом с бинарником |
| Игра зависла, лог пустой | Долгая загрузка/сеть/дедлок; Watchdog не сработал/отключён | Проверьте `HangTimeout` (default 60), последнюю строку лога, сетевые таймауты |
| Exit 139 при `--list-ceg-classes` | Известный дефект бинарника 2026.11.11 | Не используйте команду |
| Падение на старом реплее/сохранении | Несовместимая версия/повреждённый файл; в 2026.09 часть исправлена | Проверяйте версию; для реплеев не используйте `DisableDemoVersionCheck` в мультиплеере; обновитесь |
| Ошибка драйвера в stacktrace (`libGL`/`*_dri.so`) | Проблема GPU-драйвера | Обновите/переустановите драйвер, попробуйте `--safemode`/`--window` |
| Процесс упал без сообщения | Возможно повреждение памяти/гонка | Соберите ASan/Valgrind/DEBUG-сборку и воспроизведите |

??? note "Внутреннее устройство движка (C++)"
    - Watchdog:
      [`Watchdog.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L15-L175).
    - CrashHandler:
      [`Linux/CrashHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Linux/CrashHandler.cpp#L780-L1020).
    - Диалог ошибки:
      [`errorhandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/errorhandler.cpp#L85-L99).
    - Проверка версии реплея: `rts/System/LoadSave/DemoReader.cpp`.

## Ограничения

- Точную причину падения/зависания без вашего железа, логов и воспроизведения
  установить нельзя (`PARTIAL`).
- В этом окружении проблемные сценарии не запускались.

## Связанные разделы

- [../debugging/cpp-crash.md](../debugging/cpp-crash.md),
  [../debugging/memory-leaks.md](../debugging/memory-leaks.md),
  [../debugging/logging.md](../debugging/logging.md)
- [engine-wont-start.md](engine-wont-start.md), [game-wont-load.md](game-wont-load.md),
  [low-fps.md](low-fps.md)
- [../performance/profiling.md](../performance/profiling.md)

??? info "Источники и проверка достоверности"
    - `rts/System/Platform/Watchdog.cpp`,
      `rts/System/Platform/Linux/CrashHandler.cpp`,
      `rts/System/Platform/errorhandler.cpp`, `rts/Game/LoadScreen.cpp`,
      `rts/System/LoadSave/DemoReader.cpp`, `rts/System/GlobalConfig.cpp`,
      `doc/site/content/changelogs/changelog-2026-09.markdown`.
    - Сообщения и поведение подтверждены по pinned-исходникам
      (`VERIFIED_SOURCE`); дефект `--list-ceg-classes` — `VERIFIED_RUNTIME`;
      воспроизведение в runtime не выполнялось (`PARTIAL`).

## Следующий шаг

Если проблема проявляется как расхождение между клиентами, а не падение,
переходите к [desync.md](desync.md).
