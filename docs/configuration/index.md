# Конфигурация Recoil Engine

Настройка может относиться к игре, конкретному матчу или вашему клиенту. Прежде чем менять файл, решите, должны ли это изменение увидеть все игроки или только вы. Ниже разобрано, куда класть каждый вид настроек.

В этом разделе разобрано, из каких файлов складывается конфигурация игры и
движка в Recoil Engine `2026.11.11` (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`), кто читает каждый файл и в каком
порядке применяются значения. После знакомства с разделом вы сможете осознанно
менять локальные настройки клиента, параметры матча, правила игры и метаданные
архива, не путая их между собой.

## Что это такое

У Recoil нет одного «главного конфига». Конфигурация разделена на несколько
независимых уровней, у каждого свой владелец и своя область действия:

- **Локальные настройки движка** — `springsettings.cfg` (или `--config`),
  CLI-флаги и переменные окружения. Они действуют только на данном клиенте:
  разрешение, графика, логирование, сеть, пути к данным.
- **Настройки матча** — start script в формате TDF: карта, игра, игроки,
  команды, альянсы, AI, ограничения и пары `[MODOPTIONS]`/`[MAPOPTIONS]`.
  Они синхронизируются между участниками матча и сохраняются в реплее.
- **Метаданные архивов** — `modinfo.lua` (и `mapinfo.lua` для карт). Это
  описание архива для движка, лобби и `unitsync`, а не правила игры.
- **Правила игры для движка** — `gamedata/modrules.lua`: жёстко заданный
  набор ключей (pathfinding, коллизии, сенсоры, ремонт и т.п.), который читает
  `CModInfo`.
- **Опции матча для лобби** — `modoptions.lua`/`EngineOptions.lua` и
  `MapOptions.lua` описывают поля для интерфейса лобби; фактические значения
  в движок приходят из start script.
- **Произвольные данные определений** — `customParams` в `UnitDef`,
  `WeaponDef`, `FeatureDef`; движок их не интерпретирует, они предназначены
  для Lua-кода игры. Динамические параметры во время матча — это уже
  RulesParams (`Spring.SetGameRulesParam`, `SetTeamRulesParam`,
  `SetUnitRulesParam` и др.).

## Зачем это нужно

Представьте матч 2×2 на карте `MyTestMap` в игре `MyTestGame v1.0`, где нужно:

- у всех игроков включён одинаковый набор правил движения и сенсоров;
- лобби показывает опцию «Game mode» и «Starting metal»;
- у одного из клиентов пишутся подробные логи VFS и `ArchiveScanner`, а
  разрешение и графика остаются личными;
- в архиве игры корректно отображаются название и версия.

Для этого понадобятся сразу несколько файлов: `modinfo.lua` и
`gamedata/modrules.lua` в архиве игры, `modoptions.lua` для лобби,
`[MODOPTIONS]` в start script и локальный `springsettings.cfg` на клиенте.
Если перепутать уровни, изменения либо не подействуют (например, правка
`modoptions.lua` в рантайме), либо сломают совместимость с реплеями и другими
игроками.

## Как это работает

Упрощённая схема источников и потребителей конфигурации:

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

### Порядок применения

1. **Библиотеки и данные** (`DataDirLocater`): выбираются data-dir'ы и
   writable-каталог (`--write-dir`, `SPRING_WRITEDIR`, isolation, portable/home).
2. **Конфиг движка** (`ConfigHandler`): overlay → safemode (если `--safemode`)
   → writable `springsettings.cfg` (или `--config`) → read-only файлы →
   headless/dedicated значения → defaults; значения ограничиваются min/max из
   `CONFIG(...)`.
3. **Архивы и VFS** (`ArchiveScanner`/`VFSHandler`): сканирование `games/`,
   `maps/`, `base/`, `packages/`, чтение `modinfo.lua`/`mapinfo.lua`, загрузка
   карты, mutators и игры ([архивы](../file-formats/archives.md),
   [VFS](../file-formats/vfs.md)).
4. **Start script** (`CGameSetup`): поля `[GAME]`, игроки/команды/альянсы/AI,
   ограничения, `[MODOPTIONS]`/`[MAPOPTIONS]`; скрипт может быть передан
   аргументом, получен от хоста (тогда хост сохраняет `_script.txt`) или взят
   из реплея/сохранения.
5. **Парсинг игры**: `gamedata/defs.lua` (`UnitDefs`, `WeaponDefs`,
   `FeatureDefs`, `MoveDefs`, `ArmorDefs`), `gamedata/modrules.lua`
   (`CModInfo::Init`), `mapinfo.lua` (`CMapInfo`), Lua-окружения
   (`LuaRules`, `LuaGaia`, `LuaUI`).
6. **Во время игры**: `Spring.GetConfig*`/`Spring.SetConfig*` (unsynced), `Spring.GetModOptions`/
   `GetMapOptions`, RulesParams, live config changes для специально
   поддержанных ключей.

### Важные разграничения

- **`springsettings.cfg`** — локальные настройки движка. Они не
  синхронизируются между игроками автоматически; меняют поведение
  клиента/рендера/сети, но не должны менять synced-симуляцию.
- **Start script и `modrules`** — часть матча. Для мультиплеера и реплеев они
  должны быть одинаковыми (проверяются checksums архивов и sync-версия).
- **`modoptions.lua`/`EngineOptions.lua`/`MapOptions.lua`** — метаданные для
  лобби (`unitsync`). Движок в рантайме читает значения из `[MODOPTIONS]` /
  `[MAPOPTIONS]` start script, а не сами эти файлы ([ModOptions и
  MapOptions](modoptions.md)).
- **`modinfo.lua`** — метаданные архива, а не правила движка (несмотря на
  историческое имя `CModInfo`, который на самом деле хранит `modrules` — см.
  [`modrules-and-others.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/modrules-and-others.markdown)).

## Практическая реализация

Ниже — минимальный сценарий настройки игры `minimal-game.sdd` из
[урока 01](../tutorials/01-first-game.md). Каждый шаг ссылается на подробную
статью раздела.

### 1. Опишите игру в `modinfo.lua`

В корне архива игры (рядом с `gamedata/`, `LuaRules/`, `LuaUI/`) создайте
`modinfo.lua`. Для обычной игры обязательны `name` и `modtype = 1`:

```lua
return {
    name = "My Test Game",
    version = "v1.0",
    modtype = 1,
    depend = {},
    replace = {},
}
```

Имя в лобби и в `--game` складывается из `name` и `version`:
`My Test Game v1.0`. Подробнее о полях, зависимостях и валидации —
[`modinfo.lua`](modinfo.md).

### 2. Задайте правила движка для игры (при необходимости)

Если игра должна изменить поведение движка (например, включить QTPFS),
создайте `gamedata/modrules.lua`, возвращающий таблицу секций. Доступ к
опциям матча внутри файла даёт `Spring.GetModOptions()`:

```lua
local opts = Spring.GetModOptions()

return {
    system = {
        pathFinderSystem = (tonumber(opts.QTPFS or "0") == 1) and 1 or 0,
    },
}
```

Значения по умолчанию и полный список ключей — в [Mod rules](modrules.md).

### 3. Объявите опции матча для лобби и передайте их в start script

В корне игры объявите `modoptions.lua`:

```lua
return {
    {
        key  = "QTPFS",
        name = "Use QTPFS",
        desc = "0/1 flag",
        type = "bool",
        def  = false,
    },
}
```

В start script в секции `[MODOPTIONS]` (вложенной в `[GAME]`) передайте
фактическое значение:

```ini
[GAME]
{
    MapName=MyTestMap;
    GameType=MyTestGame v1.0;
    IsHost=1;
    MyPlayerName=Host;

    [MODOPTIONS]
    {
        QTPFS=1;
    }
}
```

В Lua значение читается строкой:

```lua
local opts = Spring.GetModOptions()
if tonumber(opts.QTPFS) == 1 then
    Spring.Echo("QTPFS enabled")
end
```

Подробнее — [ModOptions и MapOptions](modoptions.md) и [Start script
(TDF)](start-scripts.md).

### 4. Настройте локальный клиент

Локальные параметры (графика, логи, потоки) храните в writable
`springsettings.cfg`. Например, чтобы получить подробные логи сканера
архивов и VFS:

```ini
LogSections = VFS:30,ArchiveScanner:30
Fullscreen = 1
VSync = -1
```

Файл должен находиться в writable data-dir. Если нужен отдельный
эксклюзивный конфиг, запускайте движок с `--config <file>`; путь к
записываемому каталогу можно задать через `--write-dir <dir>` или
`SPRING_WRITEDIR`. Подробнее — [`springsettings.cfg`](springsettings.md).

### 5. Запустите и проверьте

```bash
# Обычный запуск по имени игры и карты
./spring --game "My Test Game v1.0" --map "MyTestMap"

# Или запуск по готовому start script
./spring /path/to/startscript.txt

# Список всех переменных конфигурации движка
./spring --list-config-vars
```

Что проверить:

- в `infolog.txt` (создаётся в writable data-dir) при
  `LogSections = ArchiveScanner:30,VFS:30` появляются строки сканирования и
  `Found new game: ...`;
- в Lua-гаджете `Spring.GetModOptions().QTPFS` возвращает `"1"`;
- ошибки `modrules.lua` с версии 2026.07 показываются ошибкой/попапом, а не
  игнорируются молча;
- `./spring --list-config-vars` печатает JSON-карту всех объявленных
  `CONFIG(...)`-переменных.

## Таблица файлов и механизмов

| Вопрос / задача | Где настраивается | Кто читает | Когда применяется | Подробнее |
|---|---|---|---|---|
| Разрешение, графика, сеть, логи | `springsettings.cfg` / `--config` / CLI-флаги | `ConfigHandler` | До старта матча, локально | [springsettings.md](springsettings.md), [engine-config.md](engine-config.md) |
| Список всех переменных движка | `spring --list-config-vars`, `Spring.GetConfigParams()` | `ConfigVariable` | Справочно | [engine-config.md](engine-config.md), `inventory/runtime/configs.json` |
| Карта, игра, игроки, команды, старт-позиции | Start script (`[GAME]`, `[PLAYERn]`, ...) | `CClientSetup`, `CGameSetup`, `TdfParser` | При запуске/подключении к матчу | [start-scripts.md](start-scripts.md) |
| Метаданные игрового архива (название, версия, зависимости) | `modinfo.lua` в корне архива | `CArchiveScanner::ScanArchiveLua` | При сканировании архивов | [modinfo.md](modinfo.md) |
| Опции матча и их значения | `modoptions.lua` (лобби/unitsync) + `[MODOPTIONS]`; для карт — `MapOptions.lua` + `[MAPOPTIONS]` | `unitsync` / `CGameSetup` → Lua | При сканировании лобби и старте матча | [modoptions.md](modoptions.md) |
| Правила движка для игры (pathfinding, коллизии, сенсоры, ремонт и т.п.) | `gamedata/modrules.lua` | `CModInfo::Init` | При загрузке игры | [modrules.md](modrules.md) |
| Произвольные данные в defs | `customParams` в `UnitDef`/`WeaponDef`/`FeatureDef` | Парсеры дефов → Lua | При загрузке определений | [customparams.md](customparams.md) |
| Динамические параметры юнитов/команд/игры | RulesParams (`Spring.SetGameRulesParam`, `SetTeamRulesParam`, `SetUnitRulesParam` и др.) | Lua synced-API | Во время матча | [../lua-api/index.md](../lua-api/index.md) |
| Консольные и synced/unsynced-команды | `/...` команды | Движок и Lua | Во время матча | [commands.md](commands.md) (генерируется) |

> **Сколько переменных конфигурации?** В сгенерированном справочнике —
> **348** переменных: **347** подтверждены runtime-командой
> `spring --list-config-vars`, **348** объявлений `CONFIG(...)` найдено в
> исходниках (`test` встречается только в исходниках). Источник:
> `inventory/engine-config.json` (`../../inventory/engine-config.json`),
> [engine-config.md](engine-config.md).

## Описание параметров

Ключевые параметры разных уровней конфигурации (полные списки — в
профильных страницах):

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `modtype` (`modinfo.lua`) | integer | `0` (`hidden`), если ключ отсутствует | Тип архива: `0` hidden, `1` primary, `3` map, `4` base, `5` menu | `modtype = 1` |
| `LogSections` (`springsettings.cfg`) | string | `""` | Список секций логирования с уровнями | `LogSections = VFS:30,ArchiveScanner:30` |
| `pathFinderSystem` (`gamedata/modrules.lua`, `system`) | int | `0` (HAPFS) | `-1` NOP, `0` HAPFS, `1` QTPFS | `pathFinderSystem = 1` |
| `HostPort` (start script `[GAME]`) | int | `8452` (`HostPortDefault`) | Порт сервера | `HostPort=8452` |
| `MaxUnits` (`[MODOPTIONS]`) | string/int | `32000` (движок); `500` в `EngineOptions.lua` | Лимит юнитов на команду | `MaxUnits=500` |
| `<любой ключ>` (`[MODOPTIONS]`) | string | — | Произвольная опция игры/карты, читается через `Spring.GetModOptions()` | `QTPFS=1` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Изменили `modoptions.lua`, но в матче другое значение | Движок в рантайме не читает `modoptions.lua`: это описание для лобби/unitsync | Передайте значение в `[MODOPTIONS]` start script и проверьте `Spring.GetModOptions()` ([modoptions.md](modoptions.md)) |
| Правила игры не применяются после правки `modinfo.lua` | `modinfo.lua` — метаданные архива, а не правила движка | Перенесите правила в `gamedata/modrules.lua` ([modrules.md](modrules.md)) |
| Игра не видна в списке primary-игр | В `modinfo.lua` нет `name` или `modtype = 1`, либо файл лежит не в корне архива | Проверьте `ArchiveData::IsValid` и путь `modinfo.lua`; включите `LogSections=ArchiveScanner:30,VFS:30` ([modinfo.md](modinfo.md)) |
| `if opts.MyFlag then` всегда истинно | Значения `[MODOPTIONS]` приходят в Lua строками, `"0"` тоже истинно | Сравнивайте `tonumber(opts.MyFlag) == 1` или строку ([modoptions.md](modoptions.md)) |
| Значения локального конфига «потерялись» или конфликтуют с другими | `--config <file>` эксклюзивен и не дозагружает `springsettings.cfg` из data-dir | Уберите `--config` или перенесите нужные ключи в указанный файл ([springsettings.md](springsettings.md)) |
| Не найден `infolog.txt` / ошибка writable data-dir | Нет доступного для записи каталога данных | Задайте `--write-dir` или `SPRING_WRITEDIR`; помните, что движок делает `chdir` в writable data-dir ([springsettings.md](springsettings.md)) |
| После обновления игры появился попап ошибки `modrules.lua` | С версии 2026.07 ошибки загрузки `modrules` больше не подавляются | Исправьте Lua-файл; при необходимости оберните необязательные части в `pcall` ([modrules.md](modrules.md)) |
| `Spring.GetConfigInt("Key")` возвращает `nil`, а код ждёт число | Без второго аргумента для незаданного ключа возвращается `nil` (в отличие от старого Spring) | Передайте default: `Spring.GetConfigInt("Key", 0)` ([springsettings.md](springsettings.md)) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    За выбор data-dir'ов отвечает `DataDirLocater`, за список файлов
    конфигурации — `ConfigLocater::GetDefaultLocations`, за цепочку
    источников и ограничение значений — `ConfigHandlerImpl`
    (`ConfigHandler.cpp`). Writable data-dir становится текущим каталогом
    процесса (`chdir`), поэтому `infolog.txt`, `cache/`, `demos/`, `Saves/` и
    скриншоты создаются там.

    Жизненный цикл матча: `SpringApp` разбирает CLI-флаги, `ClientSetup`
    читает клиентские поля start script (`CClientSetup::LoadFromStartScript`),
    `CGameSetup::Init` — игровые поля и опции. `CModInfo::Init` читает
    `gamedata/modrules.lua` и переносит значения в глобальный `modInfo`.
    `ArchiveScanner` отвечает за `modinfo.lua`/`mapinfo.lua` и кэш
    `ArchiveCache22.lua`; `CVFSHandler` — за секции `Mod`/`Map`/`Base`/`Menu`.

    Подробный разбор классов и приоритетов — в
    [файловых форматах](../file-formats/configuration.md),
    [архивах](../file-formats/archives.md) и [VFS](../file-formats/vfs.md).

??? info "Сгенерированные справочники и машинные снимки"
    - [engine-config.md](engine-config.md) и страницы `engine-config-01.md` …
      `engine-config-06.md` — все переменные `CONFIG(...)` (генерируются
      `scripts/generate_docs.py`; не редактируйте вручную).
    - [commands.md](commands.md), [commands-synced.md](commands-synced.md),
      [commands-unsynced.md](commands-unsynced.md) — команды движка
      (генерируются).
    - `inventory/runtime/configs.json`, `inventory/commands.json`,
      `inventory/engine-config.json` — машинные снимки runtime и исходников
      2026.11.11.

??? info "Источники и проверка достоверности"
    - [`doc/site/content/articles/modrules-and-others.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/modrules-and-others.markdown) — `DOCUMENTED`.
    - Исходники pinned commit: `rts/System/Config/*`, `rts/System/FileSystem/*`,
      `rts/System/SpringApp.cpp`, `rts/Game/GameSetup.cpp`,
      `rts/Game/ClientSetup.cpp`, `rts/Sim/Misc/ModInfo.cpp`,
      `rts/Sim/Misc/TeamHandler.cpp`, `rts/Lua/LuaUnsyncedRead.cpp`,
      `rts/Lua/LuaUnsyncedCtrl.cpp` — `VERIFIED_SOURCE`.
    - Количество переменных и runtime-флаги подтверждены по
      `inventory/engine-config.json`, `inventory/runtime/configs.json` и
      сгенерированному `docs/configuration/engine-config.md`.

## Связанные материалы

- [springsettings.cfg и расположение конфигурации](springsettings.md)
- [modinfo.lua](modinfo.md), [modrules.lua](modrules.md),
  [modoptions.lua и MapOptions](modoptions.md), [customParams](customparams.md)
- [Start script (TDF)](start-scripts.md)
- [Конфигурационные форматы](../file-formats/configuration.md)
- [Настройки движка (уровень 3)](../performance/level3-engine-settings.md)
- [Логирование](../debugging/logging.md)
- [Движок не запускается](../troubleshooting/engine-wont-start.md)

## Следующий шаг

Переходите к [обзору файловых форматов и VFS](../file-formats/index.md), чтобы
понять, как движок находит архивы, конфиги и ресурсы внутри них.

<div class="lesson-nav" markdown>

[← Предыдущий раздел: бенчмарки](../benchmarks/index.md){ .md-button }

[Далее: файловые форматы и VFS →](../file-formats/index.md){ .md-button .md-button--primary .lesson-next }

</div>
