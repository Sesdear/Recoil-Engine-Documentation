# Конфигурация: общая модель

Что где настраивается в Recoil Engine 2026.11.11 (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`), кто читает каждый файл и в каком
порядке применяются значения.

```mermaid
flowchart TB
    subgraph Engine["Настройки движка (локальные/машинные)"]
        CFG[springsettings.cfg / --config] --> CH[ConfigHandler]
        CLI[CLI флаги spring] --> APP[SpringApp]
        ENV[SPRING_WRITEDIR / SPRING_ISOLATED / SPRING_DATADIR / SPRING_LOG_SECTIONS] --> APP
    end
    subgraph Match["Настройки матча (синхронизируемые)"]
        SS[Start script TDF] --> GS[CGameSetup]
        GS --> MO["[MODOPTIONS] / [MAPOPTIONS]" -> Lua]
        GS --> PL["[PLAYERn] [TEAMn] [ALLYTEAMn] [AIn] [RESTRICT]"]
    end
    subgraph Archives["Метаданные архивов и игровые правила"]
        MI[modinfo.lua] --> AS[CArchiveScanner]
        MAP[mapinfo.lua] --> MP[MapParser/CMapInfo]
        MR[gamedata/modrules.lua] --> MOD[CModInfo]
        DEF[gamedata/defs.lua -> UnitDefs/...] --> DH[Def handlers]
    end
    subgraph Lobby["Определения опций для лобби"]
        EO[EngineOptions.lua / modoptions.lua / MapOptions.lua] --> US[unitsync]
        US --> LB[Lobby/UI]
    end
    CH --> APP
    APP --> GS
    GS --> MOD
```

## Где искать ответ

| Вопрос | Где настраивается | Подробнее |
|---|---|---|
| Разрешение, графика, сеть, логи | `springsettings.cfg` / `--config` / CLI-флаги | [springsettings.md](springsettings.md), [engine-config.md](engine-config.md) |
| Список всех 347 параметров движка | `spring --list-config-vars`, `Spring.GetConfigParams()` | [engine-config.md](engine-config.md), `inventory/runtime/configs.json` (`../../inventory/runtime/configs.json`) |
| Карта, игра, игроки, команды, старт-позиции | Start script (`[GAME]`, `[PLAYERn]`, ...) | [start-scripts.md](start-scripts.md) |
| Метаданные игрового архива (название, версия, зависимости) | `modinfo.lua` в корне архива | [modinfo.md](modinfo.md) |
| Опции матча и их значения | `modoptions.lua` (для лобби/unitsync) + `[MODOPTIONS]` в start script; map options — `MapOptions.lua` + `[MAPOPTIONS]` | [modoptions.md](modoptions.md) |
| Правила движка для игры (pathfinding, коллизии, сенсоры, стоимость ремонта и т.п.) | `gamedata/modrules.lua` | [modrules.md](modrules.md) |
| Произвольные данные в defs | `customParams` в UnitDef/WeaponDef/FeatureDef | [customparams.md](customparams.md) |
| Динамические параметры юнитов/команд | RulesParams (`Spring.SetGameRulesParam`, `SetTeamRulesParam`, `SetUnitRulesParam` и др.) | [../lua-api/index.md](../lua-api/index.md) |
| Консольные и synced/unsynced-команды | `/...` команды | [commands.md](commands.md) (генерируется) |

## Порядок применения

1. **Библиотеки/данные** (`DataDirLocater`): выбираются data-dir'ы и writable
   каталог (`--write-dir`, `SPRING_WRITEDIR`, isolation, portable/home).
2. **Конфиг движка** (`ConfigHandler`): overlay → safemode (если `--safemode`)
   → writable `springsettings.cfg` (или `--config`) → read-only файлы →
   headless/dedicated значения → defaults; значения ограничиваются
   min/max из `CONFIG(...)`.
3. **Архивы и VFS** (`ArchiveScanner`/`VFSHandler`): сканирование `games/`,
   `maps/`, `base/`, `packages/`, `modinfo.lua`/`mapinfo.lua`, загрузка карты,
   mutators и игры ([../file-formats/archives.md](../file-formats/archives.md),
   [../file-formats/vfs.md](../file-formats/vfs.md)).
4. **Start script** (`CGameSetup`): поля `[GAME]`, игроки/команды/альянсы/AI,
   ограничения, `[MODOPTIONS]`/`[MAPOPTIONS]`; скрипт может быть передан
   аргументом, получен от хоста (тогда хост сохраняет `_script.txt`) или взят
   из реплея/сохранения.
5. **Парсинг игры**: `gamedata/defs.lua` (`UnitDefs`, `WeaponDefs`,
   `FeatureDefs`, `MoveDefs`, `ArmorDefs`), `gamedata/modrules.lua`
   (`CModInfo::Init`), `mapinfo.lua` (`CMapInfo`), Lua-окружения
   (`LuaRules`, `LuaGaia`, `LuaUI`).
6. **Во время игры**: `GetConfig`/`SetConfig` (unsynced), `Spring.GetModOptions`/
   `GetMapOptions`, RulesParams, live config changes для специально
   поддержанных ключей.

## Важные разграничения

- **`springsettings.cfg`** — локальные настройки движка (не синхронизируются
  между игроками автоматически; меняют поведение клиента/рендера/сети, но не
  должны менять synced-симуляцию).
- **Start script и `modrules`** — часть матча; для мультиплеера и реплеев
  должны быть одинаковыми (проверяются checksums архивов и sync-версия).
- **`modoptions.lua`/`EngineOptions.lua`/`MapOptions.lua`** — метаданные для
  лобби (`unitsync`); движок в рантайме читает значения из `[MODOPTIONS]` /
  `[MAPOPTIONS]` start script, а не сами файлы.
- **`modinfo.lua`** — метаданные архива, а не правила движка (несмотря на
  историческое имя `CModInfo`, который на самом деле хранит modrules — см.
  [`modrules-and-others.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/modrules-and-others.markdown)).

## Сгенерированные справочники

- [engine-config.md](engine-config.md) и страницы `engine-config-01.md` …
  `engine-config-06.md` — все переменные `CONFIG(...)` (генерируются
  `scripts/generate_docs.py`; не редактируйте вручную).
- [commands.md](commands.md), [commands-synced.md](commands-synced.md),
  [commands-unsynced.md](commands-unsynced.md) — команды движка (генерируются).
- `inventory/runtime/configs.json`, `inventory/commands.json` — машинные
  снимки runtime 2026.11.11.

## Связанные разделы

- [../performance/level3-engine-settings.md](../performance/level3-engine-settings.md)
- [../file-formats/configuration.md](../file-formats/configuration.md)
- [../debugging/logging.md](../debugging/logging.md)
- [../troubleshooting/engine-wont-start.md](../troubleshooting/engine-wont-start.md)
