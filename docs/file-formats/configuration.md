# Конфигурационные форматы

Краткая карта файлов конфигурации Recoil Engine `2026.11.11`: где лежит
каждый формат, кто его читает и какие у него особенности. Подробные
руководства с примерами — в [../configuration/index.md](../configuration/index.md),
[../configuration/springsettings.md](../configuration/springsettings.md),
[../configuration/start-scripts.md](../configuration/start-scripts.md),
[../configuration/modinfo.md](../configuration/modinfo.md),
[../configuration/modoptions.md](../configuration/modoptions.md),
[../configuration/modrules.md](../configuration/modrules.md).

## Сводная таблица

| Формат | Где ищется/лежит | Кто читает | Формат | Статус |
|---|---|---|---|---|
| `springsettings.cfg` | writable data-dir (или `--config <file>`); рядом могут быть `springsettings-<version>.cfg`; на Unix также `springrc`/`springrc-<version>` | `ConfigHandler`/`FileConfigSource` | строки `key = value`; `#` — комментарий; пробелы обрезаются | `VERIFIED_SOURCE` |
| Start script | файл, переданный аргументом `spring <script.txt>` или полученный от хоста; хост сохраняет `_script.txt` | `CClientSetup`, `CGameSetup`, `TdfParser` | TDF: секции `[GAME]`, вложенные `[PLAYERn]`, `[AIn]`, `[TEAMn]`, `[ALLYTEAMn]`, `[RESTRICT]`, `[MODOPTIONS]`, `[MAPOPTIONS]` | `VERIFIED_SOURCE` |
| `modinfo.lua` | корень игрового архива (`.sd7/.sdz/.sdd`) | `CArchiveScanner::ScanArchiveLua` | Lua-таблица с `name`, `version`, `modtype`, `depend`, `replace`, ... | `VERIFIED_SOURCE` |
| `mapinfo.lua` | корень архива карты | `MapParser`/`CMapInfo` | Lua-таблица (или TDF-текст для `.smd`) | `VERIFIED_SOURCE` |
| `modrules.lua` / `modrules.tdf` / `sensors.tdf` | `gamedata/modrules.lua` (игровой VFS `MOD_BASE`); basecontent `modrules.lua` может читать legacy TDF | `CModInfo::Init` / basecontent TDF parser | Lua-таблица секций `system`, `movement`, `guard`, ...; TDF | `VERIFIED_SOURCE` |
| `modoptions.lua` / `EngineOptions.lua` / `MapOptions.lua` | корень игры / basecontent / карты; читаются `unitsync` для лобби | `option_parseOptions`/`option_parseMapOptions` | массив описаний опций (`key`, `name`, `desc`, `type`, `def`, ...) | `VERIFIED_SOURCE` |
| `[MODOPTIONS]`/`[MAPOPTIONS]` | внутри start script (подсекции `[GAME]`) | `CGameSetup` → `GetModOptions`/`GetMapOptions` | произвольные `key=value` (строки) | `VERIFIED_SOURCE` |
| `springignore.txt` | корень архива | `CArchiveScanner::CreateIgnoreFilter` | glob-правила исключения файлов из checksum | `VERIFIED_SOURCE` |
| `customParams` | внутри UnitDef/WeaponDef/FeatureDef Lua-таблиц | парсеры дефов | key-value (строки; числа/були приводятся к строкам) | `VERIFIED_SOURCE` |

## `springsettings.cfg`

- Парсер `FileConfigSource::Read`: пустые строки и строки, начинающиеся с
  `#`, — комментарии; строка `key = value`; нераспознанная строка логируется
  как ошибка (`ConfigSource: Error: Can not parse line: ...`)
  ([`ConfigSource.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigSource.cpp#L106-L151)).
- При записи файл перезаписывается с сохранением комментариев по ключам
  (`Write`), значения по умолчанию могут удаляться (`StoreDefaultSettings`
  по умолчанию `false`), deprecated-ключи удаляются (`RemoveDeprecated`)
  ([`ConfigHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L140-L200)).
- На Unix в коде предусмотрены `springrc`/`springrc-<version>` (ветка
  `.springrc` существует только при `hidden=true`, но `GetDefaultLocations`
  её не использует). Подробнее о порядке загрузки — в
  [../configuration/springsettings.md](../configuration/springsettings.md).
- Полный список ключей — [../configuration/engine-config.md](../configuration/engine-config.md),
  `inventory/runtime/configs.json` (`../../inventory/runtime/configs.json`).

## Start script

TDF-файл; ключи и имена секций регистронезависимы. Подсекции
`[PLAYERn]`, `[TEAMn]`, `[ALLYTEAMn]`, `[AIn]`, `[RESTRICT]`,
`[MODOPTIONS]`, `[MAPOPTIONS]` должны находиться внутри `[GAME]`. Примеры и
поля: [../configuration/start-scripts.md](../configuration/start-scripts.md) и
[`start-script-format.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md).
Для бенчмарков есть шаблон
`benchmarks/runner/start_script_template.txt`
(`../../benchmarks/runner/start_script_template.txt`).

## `modinfo.lua`, `mapinfo.lua`, `modoptions.lua`

- `modinfo.lua` — метаданные архива; `name`/`modtype` проверяются
  `ArchiveData::IsValid`, зависимости — `depend`, замены — `replace`; см.
  [../configuration/modinfo.md](../configuration/modinfo.md). Ошибка Lua или
  невалидная таблица в pinned commit не помечают архив как broken: `ScanArchive`
  не проверяет результат `ScanArchiveLua`, просто используются пустые
  `ArchiveData` (`modtype=0 hidden`, без `name`).
- `mapinfo.lua` — параметры карты; см. [maps.md](maps.md) и
  [../maps/mapinfo.md](../maps/mapinfo.md).
- `modoptions.lua` и `EngineOptions.lua` не читаются движком как значения по
  умолчанию (кроме парсинга `unitsync` для лобби); фактические значения
  приходят в `[MODOPTIONS]` start script и доступны через
  `Spring.GetModOptions()`/`Spring.GetModOption()`. См.
  [../configuration/modoptions.md](../configuration/modoptions.md).

## `modrules.lua`

Читается `CModInfo::Init` из `gamedata/modrules.lua` (`LuaParser` с доступом к
`Spring.GetModOptions`). Basecontent-версия `gamedata/modrules.lua` умеет
загружать legacy `modrules.tdf`/`sensors.tdf` через `parse_tdf.lua` и
возвращает `{}` при их отсутствии; игры обычно поставляют свой Lua-файл.
Полный перечень секций/ключей и ограничений — в
[../configuration/modrules.md](../configuration/modrules.md).

## Практическая реализация

Минимальный набор конфигурационных файлов для игры в `.sdd`:

```text
MyGame.sdd/
├── modinfo.lua              -- имя, версия, modtype = 1
├── modoptions.lua           -- описание опций для лобби
└── gamedata/
    └── modrules.lua         -- правила движка на матч (опционально)
```

1. `modinfo.lua` положите в корень архива; без него игра не будет найдена
   сканером.
2. `modoptions.lua` нужен только для лобби/`unitsync`; фактические значения
   передайте в `[MODOPTIONS]` внутри `[GAME]` start script.
3. `gamedata/modrules.lua` создавайте, только если нужно изменить поведение
   движка; иначе работает basecontent-версия.
4. Локальные параметры клиента (`springsettings.cfg`) держите отдельно от
   архива игры — они не синхронизируются с матчем.

Проверка: включите `LogSections = ArchiveScanner:30,VFS:30` в
`springsettings.cfg`, запустите игру по start script или `--game/--map` и
проверьте `infolog.txt`; значения `[MODOPTIONS]` выведите из Lua через
`Spring.Echo(Spring.GetModOptions().MyKey)`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Игра не найдена лобби | `modinfo.lua` лежит не в корне или без `name`/`modtype` | Проверьте путь и `modinfo.lua` ([../configuration/modinfo.md](../configuration/modinfo.md)) |
| Правила игры не работают | Правила положили в `modinfo.lua` вместо `gamedata/modrules.lua` | Перенесите правила в `modrules.lua` |
| Опции из `modoptions.lua` не видны в Lua | Движок читает значения из `[MODOPTIONS]` start script, а не из файла | Передайте `[MODOPTIONS]` в start script |
| `[MODOPTIONS]`/`[MAPOPTIONS]` пусты | Секции вынесены за пределы `[GAME]` | Вложите их в блок `[GAME]` |
| `springsettings.cfg` не применяется | Файл не в writable data-dir или запущен `--config` | Проверьте data-dir и флаги ([../configuration/springsettings.md](../configuration/springsettings.md)) |
| `SetConfig*` из Lua не меняет ключ | Ключ read-only/deprecated | Сверьтесь с `Spring.GetConfigParams()` и `inventory/runtime/configs.json` ([`LuaUnsyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3330-L3405)) |

## Ограничения

- `modinfo.lua`/`mapinfo.lua` лежат в корне архива; `modinfo.lua` без
  `modtype` не проходит `ArchiveData::IsValid` (но `GetModType()` вернёт `0`
  hidden) — для primary-игры указывайте `modtype = 1` (см.
  [../configuration/modinfo.md](../configuration/modinfo.md)).
- `[MODOPTIONS]`/`[MAPOPTIONS]` передаются в Lua строками; булевы значения
  требуют `tonumber(...)` или сравнения со строкой — см.
  [../configuration/modoptions.md](../configuration/modoptions.md).
- Некоторые ключи `springsettings.cfg` read-only/deprecated; `SetConfig*` из
  Lua их не изменит
  ([`LuaUnsyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3330-L3405)).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `ConfigHandlerImpl` строит цепочку источников: overlay → safemode →
      writable `FileConfigSource` → read-only `FileConfigSource` →
      `DedicatedConfigSource`/`HeadlessConfigSource` →
      `DefaultConfigSource`. `FileConfigSource::Read` разбирает `key = value`
      и хранит комментарии, `Write` перезаписывает файл под файловой
      блокировкой.
    - `TdfParser` парсит start script через `gamedata/parse_tdf.lua` в
      `TdfSection`/`TdfSection::values`; ключи и секции приводятся к нижнему
      регистру.
    - `ScanArchiveLua` возвращает `false` и заполняет `err`, но `ScanArchive`
      в pinned commit не проверяет возврат.
    - `CModInfo::Init` исполняет `gamedata/modrules.lua` с инжектированной
      `Spring.GetModOptions`; ошибка даёт
      `content_error("Failed to load gamedata/modrules.lua: ...")`.
    - `unitsync` (не движок) читает `EngineOptions.lua`, `ModOptions.lua` и
      `MapOptions.lua` для UI лобби.

??? info "Источники и проверка достоверности"
    Исходники pinned commit: `rts/System/Config/*`,
    `rts/Game/GameSetup.cpp`, `ClientSetup.cpp`,
    `rts/System/FileSystem/ArchiveScanner.cpp`, `rts/Map/MapParser.cpp`,
    `rts/Sim/Misc/ModInfo.cpp`, `tools/unitsync/unitsync.cpp`,
    `rts/System/TdfParser.cpp`, `cont/base/springcontent/gamedata/parse_tdf.lua`.
    Статусы форматов — `VERIFIED_SOURCE` (как в `inventory/file-formats.json`).

## Связанные материалы

- [../configuration/index.md](../configuration/index.md)
- [../configuration/springsettings.md](../configuration/springsettings.md)
- [../configuration/start-scripts.md](../configuration/start-scripts.md)
- [../configuration/modinfo.md](../configuration/modinfo.md),
  [../configuration/modoptions.md](../configuration/modoptions.md),
  [../configuration/modrules.md](../configuration/modrules.md),
  [../configuration/customparams.md](../configuration/customparams.md)
- [archives.md](archives.md), [vfs.md](vfs.md)
