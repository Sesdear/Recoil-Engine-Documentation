# Логирование: `infolog.txt`, секции и уровни

Движок пишет основную диагностику в `infolog.txt` и в stdout. Страница
объясняет, где искать лог, как включить подробности по нужной подсистеме
(`LogSections`), какие бывают уровни и как писать собственные сообщения из Lua.
Все значения и сообщения сверены с pinned-исходниками Recoil Engine 2026.11.11
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`); практические примеры в этом
окружении не запускались (`PARTIAL`).

## Куда пишутся логи

- **`infolog.txt`** — основной файл лога. `CLogOutput` создаёт путь
  `FileSystem::GetCwd() + "infolog.txt"`; движок к моменту инициализации лога
  уже сделал `chdir` в writable data-dir
  ([`LogOutput.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L120-L180)).
  Поэтому ищите его в `--write-dir`, `SPRING_WRITEDIR`, `~/.spring` или
  portable/install каталоге.
- **Консоль/stdout:** `ConsoleSink` пишет все сообщения в `stdout` (с цветом
  при TTY; `--nocolor` или `SPRING_NOCOLOR` отключают цвет). С 2026.06 логи
  всегда выводятся в stdout. `stderr` используется для отдельных системных
  ошибок/сообщений запуска.
- **`RotateLogFiles`** (bool, default `0`): при старте старый `infolog.txt`
  переносится в `log/<дата-модификации>_infolog.txt`
  ([`LogOutput.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L150-L179)).
- **Tracy-сборка:** `TracySink.cpp` дополнительно отправляет записи лога в
  Tracy как `TracyMessage`
  ([`TracySink.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Log/TracySink.cpp)).

## Уровни

`LOG.LEVEL` (константы из `Level.h`):

| Уровень | Число | Смысл |
|---|---:|---|
| `DEBUG` | 20 | Детальная отладочная информация |
| `INFO` | 30 | Информация (в non-default секциях подавляется в release) |
| `NOTICE` | 35 | Уровень по умолчанию |
| `DEPRECATED` | 37 | Предупреждения об устаревшем API (добавлен в 2025.01) |
| `WARNING` | 40 | Потенциально опасные ситуации |
| `ERROR` | 50 | Ошибка, выполнение может продолжаться |
| `FATAL` | 60 | Критическая ошибка, приложение завершается |
| `ALL` | 0 | Все уровни (для фильтров/файла) |

Для Lua те же значения доступны в таблице `LOG` (`LOG.DEBUG`, `LOG.INFO`,
`LOG.NOTICE`, `LOG.DEPRECATED`, `LOG.WARNING`, `LOG.ERROR`, `LOG.FATAL`) и как
строки `"debug"`, `"info"`, `"notice"`, `"warning"`, `"deprecated"`, `"error"`,
`"fatal"`. Источники значений — [`Level.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Log/Level.h#L14-L35),
[`ILog.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Log/ILog.h#L10-L30) и
[`LuaUtils.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1415-L1500).

## Секции и фильтрация

- **`LogSections`** (string, default `""`) — список через запятую:
  `SectionName` или `SectionName:level` (уровень числом, например `VFS:30`).
  Регистр имён секций не важен (приводится к нижнему).
- **Переменная окружения `SPRING_LOG_SECTIONS`** объединяется с `LogSections`;
  значение `none` отключает секции по умолчанию.
- **Секции по умолчанию в release:** `Sound:35,VFS:30` (в `DedicatedServer` —
  для dedicated-сборки); в debug-сборке уровень по умолчанию для секций —
  `DEBUG`.
- **Блок `<Log Sections ([A]vailable, [E]nabled)>`** печатается в начале
  `infolog.txt` и содержит список доступных/включённых секций — используйте его
  для точных имён.
- **Из Lua:**
  - `Spring.GetLogSections()` возвращает таблицу `{section = level}`
    (доступна в unsynced-контекстах через `LuaUnsyncedRead`);
  - `Spring.SetLogSectionFilterLevel(section, level)` меняет минимальный
    уровень указанной секции (зарегистрирована в `LuaUnsyncedCtrl`; доступна в
    контекстах, где этот API подключён, включая `LuaUI` и Lua-обработчики).

### `LogFlushLevel` и `LogRepeatLimit`

- **`LogFlushLevel`** (int, default `50` = `LOG_LEVEL_ERROR`): файл сбрасывается
  на диск при записи сообщения с уровнем `>=` значения; warning (40) по
  умолчанию не вызывает немедленный flush. Если процесс упал, последние
  незафлоренные строки могут потеряться — для отладки падений можно уменьшить
  значение (например, до 40).
- **`LogRepeatLimit`** (int, default `0`): максимум **подряд идущих** одинаковых
  сообщений; `0` — без ограничения (с 2025.06; ранее default был 10).
  Сравнение регистронезависимое, счётчики повторов ведутся в backend.

## Логирование из Lua

- **`Spring.Log(section, logLevel, ...)`** — пишет в лог/infolog с указанной
  секцией и уровнем; `logLevel` может быть числом `LOG.*` или строкой
  (`"info"`, `"warning"`, ...). Пример:

  ```lua
  Spring.Log("MyGadget", LOG.INFO, "loaded options:", tostring(Spring.GetModOptions().MyMode))
  Spring.Log("MyGadget", LOG.WARNING, "something looks wrong")
  ```

- **`Spring.Echo(...)`** — печатает в консоль/infolog без секции (уровень по
  умолчанию). `print(...)` в Lua пишет в stdout. Для отладочных значений
  удобнее передавать аргументы через запятую: `Spring.Echo("foo", value)` — не
  падает на `nil`/таблицах
  ([`wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md#L85-L96)).
- `Spring.Log` и `Spring.Echo` доступны в контекстах, где подключён
  `LuaUtils` (`LuaRules`/`LuaGaia`/`LuaUI`/`LuaMenu`/`LuaIntro`).
- В synced Lua нельзя использовать `io` для записи собственного лога
  (sandbox); для диагностики используйте `Spring.Log`/`SendToUnsynced`, а
  запись файлов делайте в unsynced-части.

## Что движок пишет при старте

`CLogOutput::LogSectionInfo`, `LogConfigInfo`, `LogSystemInfo` выводят:

- доступные/включённые секции;
- список не-дефолтных пользовательских настроек (только `CONFIG(...)` ключи);
- системную информацию (версия, компилятор, ОС, железо, ядра CPU, clock).

Это полезно прикладывать к отчётам об ошибках — но не публикуйте персональные
данные и чувствительные пути.

## Диагностические рецепты

```ini
# springsettings.cfg
LogSections = VFS:30,ArchiveScanner:30,Model:30,Piece:30,Texture:30,Shader:30,Sound:40,LuaVFS:20
LogFlushLevel = 40
RotateLogFiles = 1
```

Или на один запуск:

```bash
SPRING_LOG_SECTIONS="VFS:30,ArchiveScanner:30,Model:30" ./spring --nocolor startscript.txt
```

Проверьте наличие секции в блоке `<Log Sections>`; если имя не совпало,
сообщения не появятся. Для точных имён секций Lua-логгеров ищите строки
`LOG_REGISTER_SECTION_GLOBAL`/`LOG_SECTION_*` в исходниках.

??? note "Внутреннее устройство движка (C++)"
    - В C++ секция задаётся через `LOG_REGISTER_SECTION_GLOBAL("Name")` +
      `#define LOG_SECTION_CURRENT "Name"` или `LOG_SECTION_CURRENT`; примеры —
      `LOG_SECTION_VFS` в `VFSHandler.cpp`, `LOG_SECTION_MODEL`/`LOG_SECTION_PIECE`
      в `3DModelLog.h` ([`VFSHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L18-L29),
      [`3DModelLog.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelLog.h)).
    - `SPRING_LOG_SECTIONS` объединяется с `LogSections`; `none` отключает
      секции по умолчанию ([`LogOutput.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L55-L106)).
    - При старте печатается блок `<Log Sections ([A]vailable, [E]nabled)>`
      ([`LogOutput.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L184-L246)).
    - `LogRepeatLimit` сравнивает сообщения регистронезависимо, счётчики
      повторов хранятся в backend ([`LogOutput.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L35-L45),
      [`Backend.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Log/Backend.cpp#L118-L145)).
    - `LogConfigInfo`/`LogSystemInfo` вызываются из `SpringApp` ([`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L220-L230),
      [`LogOutput.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L249-L284)).

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Не нахожу `infolog.txt` | Лог лежит в writable data-dir, а не в каталоге запуска | Проверьте `--write-dir`/`SPRING_WRITEDIR`/`~/.spring`; запускайте с явным `--write-dir` |
| После включения `LogSections` сообщений нет | Опечатка в имени секции; имя не зарегистрировано | Сверьтесь с `<Log Sections>` в начале лога; имена регистронезависимы, но должны существовать |
| Лог обрывается при падении | `LogFlushLevel=50`: warning и ниже не сбрасываются сразу | Установите `LogFlushLevel=40` (или меньше) на время отладки |
| Одни и те же строки исчезают | `LogRepeatLimit` (в старых конфигах/сборках default 10) ограничивает подряд идущие повторы | В 2025.06+ default `0`; проверьте значение в `springsettings.cfg` |
| `Incorrect arguments to Spring.Log` | Не хватает аргументов (`section`, `level`, сообщение) или неверный уровень | Передавайте минимум 3 аргумента: `Spring.Log("MyGadget", LOG.INFO, "msg")` |
| Ошибка Lua не попадает в лог из `pcall` | `pcall` перехватил исключение, а вы не залогировали `err` | Логируйте `err` и `Script.GetName()`; см. [lua-errors.md](lua-errors.md) |
| В synced-гаджете не работает `io.open` для лога | Synced sandbox не содержит `io`/`os` | Пишите через `Spring.Log` или отправляйте данные в unsynced через `SendToUnsynced` |
| Странные «лишние» записи в логе | Секции `Sound:35,VFS:30` включены по умолчанию в release | Отключите лишние секции через `SPRING_LOG_SECTIONS=none` или настройте уровни |

## Ограничения

- Реальные запуски диагностических команд в этом окружении не выполнялись
  (`PARTIAL`); значения по умолчанию и сообщения подтверждены по исходникам
  pinned commit.
- В release-сборке часть `LOG.DEBUG`/`LOG.INFO` сообщений фильтруется
  секциями/уровнями; включайте нужные секции явно.
- Не публикуйте `infolog.txt` без проверки: блок системной информации и пути
  могут содержать персональные данные.

## Связанные разделы

- [index.md](index.md), [lua-errors.md](lua-errors.md), [cpp-crash.md](cpp-crash.md)
- [../performance/profiling.md](../performance/profiling.md)
- [../configuration/springsettings.md](../configuration/springsettings.md)
- [../troubleshooting/index.md](../troubleshooting/index.md)

??? info "Источники и проверка достоверности"
    - `rts/System/LogOutput.cpp/.h`, `rts/System/Log/*`,
      `rts/Lua/LuaUtils.cpp`, `rts/System/SpringApp.cpp`,
      `doc/site/content/docs/guides/wupget.md`,
      `doc/site/content/changelogs/changelog-2025-06.markdown`.
    - Поведение секций/уровней и параметры `LogSections`, `LogFlushLevel`,
      `LogRepeatLimit`, `RotateLogFiles` подтверждены по исходникам
      (`VERIFIED_SOURCE`); примеры конфигурации и вызовы в runtime не
      проверялись (`PARTIAL`).

## Следующий шаг

Если в логе виден traceback Lua или ошибка загрузки скрипта, переходите к
разбору [lua-errors.md](lua-errors.md).
