# `springsettings.cfg` и расположение конфигурации

Как Recoil Engine `2026.11.11` находит файлы конфигурации, какие источники
имеют приоритет, где лежат конфиги на разных ОС и как читать или менять
значения из Lua. Эта страница нужна, когда настройки «не применяются», движок
не находит writable-каталог или требуется автоматизировать изменение
локальных параметров клиента.

## Что это такое

`springsettings.cfg` — основной локальный файл настроек движка в формате
`key = value`. Он хранится в writable data-dir и не синхронизируется между
игроками: разрешение окна, VSync, выбор воды/теней, логирование, потоки и
прочие параметры клиента относятся только к вашей машине. Вместо него или
поверх него могут действовать другие источники: `--config`, `--safemode`,
read-only конфиги в других data-dir'ах, значения сборок
headless/dedicated и встроенные значения по умолчанию.

## Как это работает

### Файлы и расположение

`ConfigLocater::GetDefaultLocations` формирует список файлов
([`ConfigLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigLocater.cpp#L34-L93)):

1. В **writable data-dir**:
   - `springsettings.cfg` — создаётся пустым (`TouchFile`), если отсутствует;
     должен быть доступен для чтения и записи;
   - `springsettings-<version>.cfg` — если существует;
   - на Unix также `springrc-<version>` и `springrc` (ниже приоритетом, чем
     `springsettings.cfg`).
2. Затем в каждом остальном data-dir (read-only) — те же файлы: сначала
   версионные (`springsettings-<version>.cfg`, `springrc-<version>`), затем
   базовые (`springsettings.cfg`, `springrc`), если они существуют.

> Нюанс pinned commit: в `ConfigLocater.cpp` есть ветка для скрытого имени
> `.springrc` (параметр `hidden`), но `GetDefaultLocations` вызывает
> `LoadCfgsInFolder` без него (`hidden = false`), поэтому фактически
> проверяется `springrc`, а не `.springrc`. Первый файл итогового списка
> считается записываемым (`Using writeable configuration source`), остальные
> — read-only.

### Где находится writable data-dir

Порядок выбора (`DataDirLocater::LocateDataDirs`):

1. `--write-dir <dir>` или `SPRING_WRITEDIR` (и `--isolation-dir`/изоляция);
2. Isolation mode: `--isolation`, `SPRING_ISOLATED=<dir>`, файл
   `isolated.txt` рядом с бинарником → используется один каталог данных;
3. Portable mode: бинарник, `libunitsync` и `springsettings.cfg` лежат рядом,
   каталог доступен для записи → используется каталог бинарника (и
   родительский multi-version data-dir, если есть `maps/`, `games/`,
   `engines/`);
4. Home dirs:
   - Linux/BSD: `${XDG_CONFIG_HOME:-~/.config}/spring`, затем `~/.spring`;
   - Windows: `Documents/My Games/Spring`, `Documents/Spring`,
     `ProgramData/Spring`;
   - macOS bundle: `Spring.app/Contents/Resources/share/games/spring`;
5. `/etc/spring/datadir` (Unix, список каталогов), `SPRING_DATADIR`,
   `SpringData` из конфига.

Источник:
[`DataDirLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L251-L560).
Первый подходящий (доступный для записи) каталог становится writable; движок
выполняет `chdir` в него, поэтому `infolog.txt`, `cache/`, `demos/`, `Saves/`,
скриншоты создаются там. Если writable data-dir не найден — фатальная ошибка
`Not a single writable data directory found!`.

В каждом data-dir сканируются корни `base`, `maps`, `games`, `packages`;
`SpringDataRoot` (read-only config) позволяет добавить дополнительные корни
([`DataDirLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L590-L596)).

### `--config` и CLI-флаги

- `--config <file>` — **эксклюзивный** файл конфигурации: `ConfigHandler`
  использует только его (плюс дефолты/safemode/headless/dedicated значения
  стека) и не читает `springsettings.cfg`/`springrc` из data-dir.
- Флаги `--write-dir`, `--isolation`, `--isolation-dir`, `--safemode`,
  `--fullscreen`, `--window`, `--hidden`, `--background-window`,
  `--name`, `--server`, `--only-local`, `--nocolor`, `--sync-version`,
  `--calc-checksum`, `--list-*`, `--test-creg`, `--textureatlas`,
  `--gen-fontconfig` — см. `inventory/runtime/help.txt`
  (`../../inventory/runtime/help.txt`) и
  [`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L128-L165).
- `--name <player>` записывает `name` в конфиг (заменяя пробелы на `_`).
- `--safemode` добавляет `SafemodeConfigSource` (значения `safemodeValue`
  для ключей, где они заданы) — выше файлов, ниже overlay.
- `--version`/`--sync-version` печатают версию (sync-версию) и завершаются
  (`VERIFIED_RUNTIME`: `spring version 2026.11.11`,
  `spring-headless version 2026.11.11 (Headless)`).

### Приоритет источников

`ConfigHandlerImpl` (от высшего к низшему):

1. **overlay** — изменения только в памяти (`useOverlay=true` в `SetConfig*`);
2. **safemode** (`--safemode`);
3. **writableSource** — первый файл (`springsettings.cfg` или `--config`);
4. остальные read-only файлы (`springsettings-<ver>.cfg`, `springrc`,
   конфиги других data-dir);
5. `DedicatedConfigSource` (в `spring-dedicated`) / `HeadlessConfigSource`
   (в `spring-headless`);
6. `DefaultConfigSource` — значения `CONFIG(...).defaultValue(...)`.

Источник:
[`ConfigHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L90-L140).
При чтении строка приводится к типу и зажимается в `minimumValue`/
`maximumValue` по типу объявления
(`ConfigVariable.h`,
[`ConfigVariable.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.h#L120-L140)).

### Что происходит при изменении/записи

- Формат файла: `key = value`, комментарии `#`, пустые строки; нераспознанная
  строка логируется как ошибка. При записи файл перезаписывается
  (read-modify-write под файловой блокировкой), комментарии сохраняются по
  ключам
  ([`ConfigSource.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigSource.cpp#L94-L180)).
- `StoreDefaultSettings` (bool, default `false`): если `false`, значения,
  совпадающие с дефолтом, при записи удаляются из файла; `true` — сохраняются
  явно заданные значения, даже равные дефолту
  ([`ConfigHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L140-L180)).
- `RemoveDeprecated` удаляет из файлов ключи с `deprecated=1`.
- Read-only (`readOnly(true)`) и deprecated ключи нельзя изменить через
  `Spring.SetConfig*` (логируется ошибка)
  ([`LuaUnsyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3330-L3405)).
- Часть ключей применяется на лету (подписчики через
  `ConfigHandler::NotifyOnChange`, PR 3547); для остальных требуется рестарт
  или перезагрузка подсистемы.

## Практическая реализация

### Пример `springsettings.cfg`

```ini
# Локальные настройки (пример; значения — дефолты 2026.11.11)
WorkerThreadCount = -1
ThreadPinPolicy = 1
Fullscreen = 1
VSync = -1
Water = 1
Shadows = 2
GrassDetail = 7
UseShaderCache = 1
LuaGarbageCollectionMemLoadMult = 1.33
LuaGarbageCollectionRunTimeMult = 5
LogSections = VFS:30,ArchiveScanner:30
LogFlushLevel = 50
RotateLogFiles = 0
```

Не используйте в новых конфигах `deprecated`-ключи (`UnitLodDist`, `UseVBO`,
`UsePBO`, `AdvSky`, `AdvUnitShading` и др. — см.
`inventory/runtime/configs.json` (`../../inventory/runtime/configs.json`) и
[../migration/from-spring.md](../migration/from-spring.md)).

### Отдельный конфиг для запуска

```bash
# Использовать только указанный файл конфигурации (без springsettings.cfg из data-dir)
./spring --config /path/to/my.cfg --game "MyTestGame v1.0" --map "MyTestMap"

# Явно задать writable-каталог (там же появятся infolog.txt и кэши)
./spring --write-dir /tmp/recoil-data --isolation --map "MyTestMap" startscript.txt

# Посмотреть все объявленные переменные в формате JSON
./spring --list-config-vars
```

Проверка результата:

- убедитесь, что файл `infolog.txt` появился именно в writable data-dir;
- при включённом `LogSections` ищите нужные секции в логе;
- `Spring.GetConfigInt("WorkerThreadCount", -1)` в unsynced Lua вернёт
  действующее значение.

### Lua API

Только **unsynced** (в synced-контексте `io/os` и этих функций нет):

| Функция | Описание |
|---|---|
| `Spring.GetConfigInt(name, default?)` | int; если `default` опущен/`nil` и ключ не задан — возвращает `nil` (изменение относительно Spring: раньше `nil` трактовался как 0) |
| `Spring.GetConfigFloat(name, default?)` | float; аналогично |
| `Spring.GetConfigString(name, default?)` | string; аналогично |
| `Spring.SetConfigInt(name, value, useOverlay?)` | запись; `useOverlay=true` — только память |
| `Spring.SetConfigFloat(name, value, useOverlay?)` | запись |
| `Spring.SetConfigString(name, value, useOverlay?)` | запись |
| `Spring.GetConfigParams()` | массив метаданных всех `CONFIG(...)` |
| `Spring.GetLogSections()` / `Spring.SetLogSectionFilterLevel(section, level)` | управление фильтрами логов |

Пример:

```lua
-- Unsynced-виджет/гаджет
local threads = Spring.GetConfigInt("WorkerThreadCount", -1)
Spring.Echo("WorkerThreadCount =", threads)

-- Изменение только на текущую сессию (не пишется в springsettings.cfg)
Spring.SetConfigInt("LogFlushLevel", 50, true)

-- Без default: если ключ не задан, вернётся nil
local raw = Spring.GetConfigInt("NoSuchKey")
if raw == nil then
    Spring.Echo("key is not set")
end
```

Источники:
[`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4901-L5050),
[`LuaUnsyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3328-L3405).

Ключ `LuaWritableConfigFile` (bool, default `true` в `GlobalConfig.cpp`)
управляет тем, разрешено ли Lua сохранять изменения в файл; при `false`
запись в файл блокируется (`EnableWriting`). В комментарии `GlobalConfig.h`
указано `false`, но фактическое значение по умолчанию в
[`GlobalConfig.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L67)
— `true` (`VERIFIED_SOURCE`, расхождение комментария и кода).

## Объявление переменных и поиск всех параметров

- Переменные объявляются макросом `CONFIG(type, name).defaultValue(...)`
  с цепочкой `.minimumValue()`, `.maximumValue()`, `.description()`,
  `.readOnly()`, `.deprecated()`, `.safemodeValue()`, `.headlessValue()`,
  `.dedicatedValue()`
  ([`ConfigVariable.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.h#L140-L220)).
- `./spring --list-config-vars` печатает JSON-карту всех переменных
  ([`ConfigVariable.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.cpp#L137-L150));
  снимок 2026.11.11 — `inventory/runtime/configs.json`
  (`../../inventory/runtime/configs.json`) (347 переменных в runtime-снимке;
  всего в сгенерированном справочнике 348 — ещё одна переменная `test`
  объявлена только в исходниках), сгенерированные страницы —
  [engine-config.md](engine-config.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Запуск без прав записи в data-dir → ошибка writable data-dir | Ни один data-dir не доступен для записи | Задайте `--write-dir <dir>` или `SPRING_WRITEDIR` (см. `DataDirLocater::Check`) |
| Ожидание, что `--config` дозагрузит остальные конфиги | `--config` **эксклюзивен** | Перенесите нужные ключи в указанный файл или не используйте `--config` |
| `springsettings.cfg` не найден или правки не применяются | Файл лежит не в writable data-dir (движок делает `chdir` в него), либо перекрыт `--config` | Проверьте путь через `--write-dir`/`SPRING_WRITEDIR` и наличие `--config` |
| `Spring.GetConfigInt(key)` возвращает `nil`, сравнение с числом ломается | Без `default` для незаданного ключа возвращается `nil` | Передайте значение по умолчанию: `Spring.GetConfigInt(key, 0)` |
| `SetConfig*` не меняет ключ, в логе ошибка | Ключ read-only или deprecated | Проверьте `Spring.GetConfigParams()`/`inventory/runtime/configs.json`; выберите другой ключ или меняйте файл вручную |
| Изменение через Lua не сохраняется после перезапуска | Использован `useOverlay=true` или `LuaWritableConfigFile=false` | Используйте `useOverlay=false` и проверьте `LuaWritableConfigFile` |
| Конфиг не влияет на synced-симуляцию | `springsettings.cfg` — локальные настройки клиента, не часть правил матча | Для правил матча используйте [modrules.md](modrules.md) и [start-scripts.md](start-scripts.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    `DataDirLocater` строит список data-dir'ов (первый — writable),
    `ConfigLocater` — список файлов конфигурации. `ConfigHandlerImpl`
    формирует источники в порядке приоритета
    (`OverlayConfigSource`, `SafemodeConfigSource` при необходимости,
    `FileConfigSource` для каждого файла, `Dedicated`/`Headless`,
    `DefaultConfigSource`). `FileConfigSource::Read` разбирает строки
    `key = value`, сохраняет комментарии в `comments`, а `Write` собирает файл
    заново под `ScopedFileLock`; `FinalizeLoad` вызывает `RemoveDefaults`
    (если `StoreDefaultSettings == false`) и `RemoveDeprecated`.

    `ConfigVariableMetaData` хранит default/min/max/description/readOnly/
    deprecated/safemode/headless/dedicated значения; `ConfigHandlerImpl::GetString`
    применяет `meta->Clamp(value)`. `LuaUnsyncedCtrl::SetConfig*` проверяет
    `configHandler->IsReadOnly(key)` (read-only или deprecated) и временно
    включает запись через `EnableWriting(globalConfig.luaWritableConfigFile)`.

??? info "Источники и проверка достоверности"
    - `rts/System/Config/ConfigLocater.cpp`, `ConfigHandler.cpp`,
      `ConfigSource.cpp`, `ConfigVariable.h/.cpp` — `VERIFIED_SOURCE`
    - `rts/System/FileSystem/DataDirLocater.cpp`, `rts/System/SpringApp.cpp`,
      `rts/Lua/LuaUnsyncedRead.cpp`, `rts/Lua/LuaUnsyncedCtrl.cpp`,
      `rts/System/GlobalConfig.cpp` — `VERIFIED_SOURCE`
    - `doc/site/content/docs/guides/migrating-from-spring.md`
    - `spring --version`/`spring-headless --version` — `VERIFIED_RUNTIME`
    - Фактический порядок файлов и отсутствие `.springrc` в
      `GetDefaultLocations` проверены по `ConfigLocater.cpp` pinned commit.

## Связанные материалы

- [engine-config.md](engine-config.md), [commands.md](commands.md)
- [../performance/level3-engine-settings.md](../performance/level3-engine-settings.md)
- [../file-formats/archives.md](../file-formats/archives.md)
- [../debugging/logging.md](../debugging/logging.md)
- [../troubleshooting/engine-wont-start.md](../troubleshooting/engine-wont-start.md)
