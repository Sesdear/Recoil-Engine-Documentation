# ModOptions и MapOptions

Как в Recoil Engine 2026.11.11 устроены опции матча: чем они отличаются от
`modrules` и `rules params`, где объявляются, где движок их читает и как
получить значения из Lua.

## Терминология (из `modrules-and-others.markdown`)

| Понятие | Что это | Где живёт |
|---|---|---|
| **Mod info** (`modinfo.lua`) | Метаданные архива: имя, версия, зависимости | Корень игрового архива; читает `ArchiveScanner` |
| **Mod rules** (`gamedata/modrules.lua`) | Глобальные жёстко заданные настройки движка (pathfinding, коллизии, сенсоры и т.п.) | Игровой VFS; читает `CModInfo` |
| **Mod options** | Произвольные key-value matч-опции, интерпретируемые игрой/картой | Start script `[MODOPTIONS]` (+ описание `modoptions.lua`/`EngineOptions.lua` для лобби); `MapOptions` — `[MAPOPTIONS]` + `MapOptions.lua` |
| **Rules params** | Динамические key-value для юнитов/команд/игры во время матча | `Spring.SetGameRulesParam`, `SetTeamRulesParam`, `SetUnitRulesParam` и др. |

Источник: [`modrules-and-others.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/modrules-and-others.markdown) (`DOCUMENTED`).
Ключевой факт оттуда: **движок в рантайме не читает `modoptions.lua`** — это
соглашение для лобби и `unitsync`; значения в матч приходят из start script.

## Где объявляются опции

### `EngineOptions.lua` и `modoptions.lua` (unitsync/лобби)

- `unitsync::GetModOptionCount()` парсит:
  1. `EngineOptions.lua` из `SPRING_VFS_MOD_BASE` (basecontent, `modType=4`);
  2. `ModOptions.lua` из `SPRING_VFS_MOD` (игра).
  Оба файла опциональны; `EngineOptions.lua` читается первым, чтобы мод не мог
  «переопределить» встроенную опцию с тем же `key` (дубликат приводит к ошибке
  парсинга и пропуску опции с warning) ([`unitsync.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync.cpp#L1299-L1332),
  [`Option.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Option.cpp#L39-L130)).
- Формат: файл возвращает массив таблиц-опций (или одноимённую Lua-таблицу).
  Поля, читаемые `option_parseOption` ([`Option.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Option.cpp#L45-L135)):

  | Поле | Тип | Смысл |
  |---|---|---|
  | `key` | string | Имя ключа в `[MODOPTIONS]`; приводится к нижнему регистру; не должно содержать ` =;\r\n\t`; уникально |
  | `name` | string | Отображаемое имя (default `key`) |
  | `desc` | string | Описание (default `name`) |
  | `type` | string | `bool`, `number`, `string`, `list`, `section` |
  | `def` | зависит от типа | Значение по умолчанию (`bool` false, `number` 0, `string` `""`, `list` первый item) |
  | `min`, `max`, `step` | number | Для `number` (default -1e30/+1e30/0) |
  | `maxlen` | int | Для `string` (default 0 = не ограничено? `stringMaxLen = GetInt("maxlen", 0)`) |
  | `items` | table | Для `list`: массив строк или таблиц `{key,name,desc}` |
  | `section` | string | Группа (например, `LimitSpeed`) |
  | `scope` | string | `scope` (не должен содержать запрещённые символы); в basecontent `setupopts.lua` для карт помечено «not supported yet» |

- `OptionType`: `opt_bool=1`, `opt_list=2`, `opt_number=3`, `opt_string=4`,
  `opt_section=5` ([`Option.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Option.h#L17-L30)).
- `GetMapOptionCount(mapName)` парсит `MapOptions.lua` из VFS карты
  (`SPRING_VFS_MAP`) через `option_parseMapOptions`: в окружение парсера
  добавляется таблица `Map` с `name`, `fileName`, `fullName`, `configFile`
  ([`Option.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Option.cpp#L220-L277),
  [`unitsync.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync.cpp#L1252-L1260)).
- `GetCustomOptionCount(fileName)` — произвольный файл в `SPRING_VFS_ZIP`
  (для AI/лобби) ([`unitsync.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync.cpp#L1334-L1355)).

#### Что есть в basecontent `EngineOptions.lua`

[`cont/base/springcontent/EngineOptions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/EngineOptions.lua):
`MaxUnits` (number, def 500, min 1, max 10000), `GhostedBuildings` (bool, def
true; deprecated в 2025.06), `FixedAllies` (bool, def false), `LimitSpeed`
(section), `MaxSpeed` (number, def 3, min 0.1, max 100, step 0.1),
`MinSpeed` (number, def 0.3, min 0.1, max 100, step 0.1), `DisableMapDamage`
(bool, def false). `LimitDgun` удалён из `EngineOptions.lua` в 2026.07 —
добавляйте его в modoptions, если использовали
([`changelog-2026-07.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-07.markdown#L15-L17)).
`NoHelperAIs` закомментирован в basecontent.

> Заметьте: дефолт `FixedAllies` в `EngineOptions.lua` — `false`, а в
> `CGameSetup::Init` при отсутствии ключа в `[MODOPTIONS]` — `true`
> ([`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L644)).
> Лобби обычно присылает значение из `EngineOptions.lua`, но при ручном
> start script без ключа действует дефолт движка.

### `MapOptions.lua`

- Базовый `cont/base/maphelper/MapOptions.lua` подключает
  `maphelper/mapinfo.lua`; если `mapInfo.defaultoptions` не задан — возвращает
  `{}`; иначе `maphelper/setupopts.lua` формирует список опций (например
  `notdeformable`, `hardness`, `voidwater`, `waterdamage`, `maxmetal`,
  `extractorradius`, `windmin`, `windmax`, `gravity`, `tidalstrength`)
  ([`MapOptions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/MapOptions.lua),
  [`setupopts.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/maphelper/setupopts.lua#L60-L230)).
- Карта может поставлять собственный `MapOptions.lua`; `EngineOptions.lua`
  читается только из base/игры, `MapOptions.lua` — из карты (`SPRING_VFS_MAP`).

## Runtime: `[MODOPTIONS]` и `[MAPOPTIONS]`

1. `CGameSetup::Init` читает `GAME\MapOptions` и `GAME\ModOptions` в
   `spring::unordered_map<std::string, std::string>`
   ([`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L646-L649)).
2. Движок сам использует из `ModOptions`: `LuaGaia` (1), `LuaDevMode` (0),
   `NoHelperAIs` (0), `MaxUnits` (32000), `DisableMapDamage` (0),
   `GhostedBuildings` (1), `MaxSpeed` (20), `MinSpeed` (0.1), `FixedAllies`
   (1) ([`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L630-L645)).
   Остальные ключи движок не интерпретирует — они доступны Lua.
3. Lua API (доступно в synced и unsynced контекстах, где подключается
   `LuaSyncedRead`; в `LuaUI` также):

   | Функция | Возврат |
   |---|---|
   | `Spring.GetModOptions()` | `table<string, string>` (все пары) |
   | `Spring.GetModOption(key)` | `string` или `nil` |
   | `Spring.GetMapOptions()` | `table<string, string>` |
   | `Spring.GetMapOption(key)` | `string` или `nil` |

   Источник: [`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1290-L1380).
   Дополнительно `Spring.GetModOptions` инжектится в парсер `modrules.lua`
   ([`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L177-L183)),
   в `defs.lua` ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L580-L590)) и
   `sounds.lua` ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L643-L647));
   `MapParser` добавляет `Spring.GetMapOptions` для `mapinfo.lua` (кроме
   unitsync/dedicated) ([`MapParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L34-L50)).

### Важно: значения — строки, булевы опции

В исходнике `LuaSyncedRead.cpp` перед `PushAllOptions` есть предупреждение:
boolean-значения не переносятся из C в Lua корректно; сравнивайте через число
или строку ([`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1294-L1318)).

```lua
local opts = Spring.GetModOptions()
-- Неправильно: "0" в Lua истинно!
-- if opts.MyFlag then ... end

-- Правильно:
if tonumber(opts.MyFlag) == 1 then
    -- включено
end
-- или с учётом возможных "true":
local function flag(v)
    return v == "1" or v == "true"
end
if flag(opts.MyFlag) then
    -- ...
end
```

## Пример `modoptions.lua` (для лобби/unitsync)

```lua
-- modoptions.lua в корне игры; движок этот файл не читает!
return {
    {
        key   = "MyMode",
        name  = "Game mode",
        desc  = "Select test mode",
        type  = "list",
        def   = "normal",
        items = {
            "normal",
            { key = "stress", name = "Stress mode", desc = "Many units" },
        },
    },
    {
        key   = "MyCount",
        name  = "Unit count",
        desc  = "How many test units to spawn",
        type  = "number",
        def   = 50,
        min   = 1,
        max   = 1000,
        step  = 1,
    },
    {
        key   = "MyFlag",
        name  = "Enable feature",
        desc  = "0/1 flag",
        type  = "bool",
        def   = false,
    },
    {
        key   = "StartMetal",
        name  = "Starting metal",
        desc  = "Initial metal",
        type  = "number",
        def   = 1000,
        min   = 0,
        max   = 100000,
        step  = 100,
    },
}
```

Значения из `[MODOPTIONS]` (пример в [start-scripts.md](start-scripts.md)):

```lua
local opts = Spring.GetModOptions()
local count = tonumber(opts.MyCount) or 50
local mode  = opts.MyMode or "normal"
local startMetal = tonumber(opts.StartMetal) or 1000
```

## MapOptions: применение

- Значения из `[MAPOPTIONS]` доступны через `Spring.GetMapOptions()`.
- Basecontent `maphelper/mapinfo.lua` при наличии `Spring.GetMapOptions` и
  `mapInfo.defaultoptions` подключает `maphelper/applyopts.lua` и применяет
  опции к `mapInfo` (например, `hardness`, `gravity`, `maxMetal`,
  `extractorRadius`, `windmin/windmax`, `waterdamage`)
  ([`mapinfo.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/maphelper/mapinfo.lua#L94-L97)).
  Игра/карта может также читать `GetMapOptions()` напрямую.

## Ограничения

- Произвольные значения `[MODOPTIONS]`/`[MAPOPTIONS]` не валидируются
  движком (кроме перечисленных `GAME\ModOptions\*`); это ответственность
  игры/карты.
- `modoptions.lua` и `MapOptions.lua` нужны для UI лобби (`unitsync`), но не
  влияют на значения по умолчанию в движке.
- Изменение `modoptions` в середине матча невозможно (они приходят из start
  script); для динамики используйте RulesParams.
- В мультиплеере `[MODOPTIONS]`/`[MAPOPTIONS]` должны быть одинаковыми у всех
  (часть start script).

## Связанные разделы

- [start-scripts.md](start-scripts.md), [modrules.md](modrules.md),
  [modinfo.md](modinfo.md), [customparams.md](customparams.md)
- [../file-formats/configuration.md](../file-formats/configuration.md)
- [../lua/index.md](../lua/index.md)

## Источники

`doc/site/content/articles/modrules-and-others.markdown`,
`rts/Game/GameSetup.cpp`, `rts/Lua/LuaSyncedRead.cpp`, `rts/System/Option.cpp/.h`,
`tools/unitsync/unitsync.cpp`, `cont/base/springcontent/EngineOptions.lua`,
`cont/base/maphelper/MapOptions.lua`, `maphelper/setupopts.lua`.
