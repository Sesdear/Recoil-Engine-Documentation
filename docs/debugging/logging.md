# Логирование: `infolog.txt`, секции и уровни

## Куда пишутся логи

- **`infolog.txt`** — основной файл лога. `CLogOutput` создаёт путь
  `FileSystem::GetCwd() + "infolog.txt"`; движок к моменту инициализации лога
  уже сделал `chdir` в writable data-dir
  ([`LogOutput.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L120-L180)).
  Поэтому ищите его в `--write-dir`, `SPRING_WRITEDIR`, `~/.spring` или
  portable/install каталоге.
- **Консоль/stdout:** `ConsoleSink` пишет все сообщения в `stdout` (с
  цветом при TTY; `--nocolor` или `SPRING_NOCOLOR` отключают цвет). С 2026.06
  логи всегда выводятся в stdout (см. changelog). stderr используется для
  отдельных системных ошибок/сообщений запуска.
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

Источник: [`Level.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Log/Level.h#L14-L35),
[`ILog.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Log/ILog.h#L10-L30).
Для Lua те же значения доступны в таблице `LOG` (`LOG.DEBUG`, `LOG.INFO`,
`LOG.NOTICE`, `LOG.DEPRECATED`, `LOG.WARNING`, `LOG.ERROR`, `LOG.FATAL`) и как
строки `"debug"`, `"info"`, `"notice"`, `"warning"`, `"deprecated"`, `"error"`,
`"fatal"` ([`LuaUtils.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1415-L1500)).

## Секции и фильтрация

- В C++ секция задаётся через `LOG_REGISTER_SECTION_GLOBAL("Name")` +
  `#define LOG_SECTION_CURRENT "Name"` или `LOG_SECTION_CURRENT`; пример —
  `LOG_SECTION_VFS` в `VFSHandler.cpp`, `LOG_SECTION_MODEL`/`LOG_SECTION_PIECE`
  в `3DModelLog.h` ([`VFSHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L18-L29),
  [`3DModelLog.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelLog.h)).
- `LogSections` (string, default `""`) — список через запятую:
  `SectionName` или `SectionName:level` (уровень числом, например `VFS:30`).
  Регистр имён секций не важен (приводится к нижнему).
- Переменная окружения `SPRING_LOG_SECTIONS` объединяется с `LogSections`;
  значение `none` отключает секции по умолчанию
  ([`LogOutput.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L55-L106)).
- Секции, включённые по умолчанию в release: `Sound:35,VFS:30` (в
  `DedicatedServer` для dedicated-сборки); в debug-сборке уровень по умолчанию
  для секций — DEBUG.
- При старте в `infolog.txt` печатается блок `<Log Sections ([A]vailable,
  [E]nabled)>` со списком доступных секций — используйте его для точных имён
  ([`LogOutput.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L184-L246)).
- Из Lua: `Spring.GetLogSections()` возвращает таблицу
  `{section = level}`, `Spring.SetLogSectionFilterLevel(section, level)`
  меняет уровень для синхронизированного? — только в unsynced-контексте, где
  доступен `LuaUnsyncedCtrl`.

### `LogFlushLevel` и `LogRepeatLimit`

- `LogFlushLevel` (int, default `50` = `LOG_LEVEL_ERROR`): файл сбрасывается на
  диск при записи сообщения с уровнем `>=` значения; warning (40) по
  умолчанию не вызывает немедленный flush. Если процесс упал, последние
  незафлоренные строки могут потеряться — для отладки падений можно уменьшить
  значение (например, до 40).
- `LogRepeatLimit` (int, default `0`): максимум **подряд идущих** одинаковых
  сообщений; `0` — без ограничения (с 2025.06; ранее default был 10).
  Сравнение регистронезависимое, ведутся счётчики повторов в backend
  ([`LogOutput.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L35-L45),
  [`Backend.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Log/Backend.cpp#L118-L145)).

## Логирование из Lua

- `Spring.Log(section, logLevel, ...)` — пишет в лог/infolog с указанной
  секцией и уровнем; `logLevel` может быть числом `LOG.*` или строкой
  (`"info"`, `"warning"`, ...). Пример:

```lua
Spring.Log("MyGadget", LOG.INFO, "loaded options:", tostring(Spring.GetModOptions().MyMode))
Spring.Log("MyGadget", LOG.WARNING, "something looks wrong")
```

- `Spring.Echo(...)` — печатает в консоль/infolog без секции (уровень по
  умолчанию); `print(...)` в Lua пишет в stdout (примечание в
  `LuaUtils.cpp`). Для отладочных значений удобнее передавать аргументы через
  запятую: `Spring.Echo("foo", value)` — не падает на `nil`/таблицах
  ([`wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md#L85-L96)).
- `Spring.Log` и `Spring.Echo` доступны в контекстах, где есть `LuaUtils`
  (`LuaRules`/`LuaGaia`/`LuaUI`/`LuaMenu`/`LuaIntro`).
- В synced Lua нельзя использовать `io` для записи собственного лога
  (sandbox); для диагностики используйте `Spring.Log`/`SendToUnsynced`, а запись
  файлов делайте в unsynced-части.

## Что движок пишет при старте

`CLogOutput::LogSectionInfo`, `LogConfigInfo`, `LogSystemInfo` выводят:
доступные/включённые секции, список не-дефолтных пользовательских настроек
(только `CONFIG(...)` ключи) и системную информацию (версия, компилятор, ОС,
железо, ядра CPU, clock) ([`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L220-L230),
[`LogOutput.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L249-L284)).
Это полезно прикладывать к отчётам об ошибках (не публикуйте персональные
данные/пути, если они чувствительны).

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

## Связанные разделы

- [index.md](index.md), [lua-errors.md](lua-errors.md), [cpp-crash.md](cpp-crash.md)
- [../performance/profiling.md](../performance/profiling.md)
- [../configuration/springsettings.md](../configuration/springsettings.md)
- [../troubleshooting/index.md](../troubleshooting/index.md)

## Источники

`rts/System/LogOutput.cpp/.h`, `rts/System/Log/*`, `rts/Lua/LuaUtils.cpp`,
`rts/System/SpringApp.cpp`, `doc/site/content/docs/guides/wupget.md`,
`doc/site/content/changelogs/changelog-2025-06.markdown`.
