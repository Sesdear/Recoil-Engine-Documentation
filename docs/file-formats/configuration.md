# Конфигурационные форматы

Краткая карта файлов конфигурации Recoil Engine 2026.11.11. Подробные
руководства — в [../configuration/index.md](../configuration/index.md),
[../configuration/springsettings.md](../configuration/springsettings.md),
[../configuration/start-scripts.md](../configuration/start-scripts.md),
[../configuration/modinfo.md](../configuration/modinfo.md),
[../configuration/modoptions.md](../configuration/modoptions.md),
[../configuration/modrules.md](../configuration/modrules.md).

| Формат | Где ищется/лежит | Кто читает | Формат | Статус |
|---|---|---|---|---|
| `springsettings.cfg` | writable data-dir (или `--config <file>`); рядом могут быть `springsettings-<version>.cfg`; на Unix также `springrc`/`.springrc` | `ConfigHandler`/`FileConfigSource` | строки `key = value`; `#` — комментарий; пробелы обрезаются | `VERIFIED_SOURCE` |
| Start script | файл, переданный аргументом `spring <script.txt>` или полученный от хоста; хост сохраняет `_script.txt` | `CClientSetup`, `CGameSetup`, `TdfParser` | TDF: секции `[GAME]`, `[PLAYERn]`, `[AIn]`, `[TEAMn]`, `[ALLYTEAMn]`, `[RESTRICT]`, `[MODOPTIONS]`, `[MAPOPTIONS]` | `VERIFIED_SOURCE` |
| `modinfo.lua` | корень игрового архива (`.sd7/.sdz/.sdd`) | `CArchiveScanner::ScanArchiveLua` | Lua-таблица с `name`, `version`, `modtype`, `depend`, `replace`, ... | `VERIFIED_SOURCE` |
| `mapinfo.lua` | корень архива карты | `MapParser`/`CMapInfo` | Lua-таблица (или TDF-текст для `.smd`) | `VERIFIED_SOURCE` |
| `modrules.lua` / `modrules.tdf` / `sensors.tdf` | `gamedata/modrules.lua` (игровой VFS `MOD_BASE`); basecontent `modrules.lua` может читать legacy TDF | `CModInfo::Init` / basecontent TDF parser | Lua-таблица секций `system`, `movement`, `guard`, ...; TDF | `VERIFIED_SOURCE` |
| `modoptions.lua` / `EngineOptions.lua` / `MapOptions.lua` | корень игры / basecontent / карты; читаются `unitsync` для лобби | `option_parseOptions`/`option_parseMapOptions` | массив описаний опций (`key`, `name`, `desc`, `type`, `def`, ...) | `VERIFIED_SOURCE` |
| `[MODOPTIONS]`/`[MAPOPTIONS]` | внутри start script | `CGameSetup` → `GetModOptions`/`GetMapOptions` | произвольные `key=value` (строки) | `VERIFIED_SOURCE` |
| `springignore.txt` | корень архива | `CArchiveScanner::CreateIgnoreFilter` | glob-правила исключения файлов из checksum | `VERIFIED_SOURCE` |
| `customParams` | внутри UnitDef/WeaponDef/FeatureDef Lua-таблиц | парсеры дефов | key-value (строки; числа/були приводятся к строкам) | `VERIFIED_SOURCE` |

## `springsettings.cfg`

- Парсер `FileConfigSource::Read`: пустые строки и строки, начинающиеся с `#`,
  — комментарии; строка `key = value`; нераспознанная строка логируется как
  ошибка (`ConfigSource: Error: Can not parse line: ...`)
  ([`ConfigSource.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigSource.cpp#L106-L151)).
- При записи файл перезаписывается с сохранением комментариев по ключам
  (`Write`), значения по умолчанию могут удаляться (`StoreDefaultSettings=false`
  по умолчанию), deprecated-ключи удаляются (`RemoveDeprecated`)
  ([`ConfigHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L140-L200)).
- Полный список ключей — [../configuration/engine-config.md](../configuration/engine-config.md),
  `inventory/runtime/configs.json` (`../../inventory/runtime/configs.json`).

## Start script

TDF-файл, ключи регистронезависимы. Примеры и поля:
[../configuration/start-scripts.md](../configuration/start-scripts.md) и
[`start-script-format.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md).
Для бенчмарков есть шаблон
`benchmarks/runner/start_script_template.txt` (`../../benchmarks/runner/start_script_template.txt`).

## `modinfo.lua`, `mapinfo.lua`, `modoptions.lua`

- `modinfo.lua` — метаданные архива; `name`/`modtype` проверяются
  `ArchiveData::IsValid`, зависимости — `depend`, замены — `replace`; см.
  [../configuration/modinfo.md](../configuration/modinfo.md).
- `mapinfo.lua` — параметры карты; см. [maps.md](maps.md) и
  [../maps/mapinfo.md](../maps/mapinfo.md).
- `modoptions.lua` и `EngineOptions.lua` не читаются движком как значения по
  умолчанию (кроме парсинга `unitsync` для лобби); фактические значения
  приходят в `[MODOPTIONS]` start script и доступны через
  `Spring.GetModOptions()`/`Spring.GetModOption()`. См.
  [../configuration/modoptions.md](../configuration/modoptions.md).

## `modrules.lua`

Читается `CModInfo::Init` из `gamedata/modrules.lua` (LuaParser с доступом к
`Spring.GetModOptions`). Basecontent-версия `gamedata/modrules.lua` умеет
загружать legacy `modrules.tdf`/`sensors.tdf` через `parse_tdf.lua` и
возвращает `{}` при их отсутствии; игры обычно поставляют свой Lua-файл.
Полный перечень секций/ключей и ограничений — в
[../configuration/modrules.md](../configuration/modrules.md).

## Ограничения

- `modinfo.lua`/`mapinfo.lua` лежат в корне архива; `modinfo.lua` без
  `modtype` не проходит `ArchiveData::IsValid` (но `GetModType()` вернёт `0`
  hidden) — для primary-игры указывайте `modtype = 1` (см.
  [../configuration/modinfo.md](../configuration/modinfo.md)).
- `[MODOPTIONS]`/`[MAPOPTIONS]` передаются в Lua строками; булевы значения
  требуют `tonumber(...)` или сравнения со строкой — см.
  [../configuration/modoptions.md](../configuration/modoptions.md).
- Некоторые ключи `springsettings.cfg` read-only/deprecated; `SetConfig*` из
  Lua их не изменит ([`LuaUnsyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3330-L3405)).

## Связанные разделы

- [../configuration/index.md](../configuration/index.md)
- [../configuration/springsettings.md](../configuration/springsettings.md)
- [../configuration/start-scripts.md](../configuration/start-scripts.md)
- [../configuration/modinfo.md](../configuration/modinfo.md),
  [../configuration/modoptions.md](../configuration/modoptions.md),
  [../configuration/modrules.md](../configuration/modrules.md),
  [../configuration/customparams.md](../configuration/customparams.md)

## Источники

`rts/System/Config/*`, `rts/Game/GameSetup.cpp`, `ClientSetup.cpp`,
`rts/System/FileSystem/ArchiveScanner.cpp`, `rts/Map/MapParser.cpp`,
`rts/Sim/Misc/ModInfo.cpp`, `tools/unitsync/unitsync.cpp`.
