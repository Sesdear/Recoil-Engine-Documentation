# ModOptions и MapOptions

Опции матча в Recoil Engine `2026.11.11` — это произвольные пары «ключ →
значение», которые игра и карта получают из start script. Эта страница
объясняет, чем они отличаются от `modrules` и RulesParams, где объявляются
для лобби, где движок читает фактические значения и как получить их из Lua.

## Что это такое

В документации движка (`modrules-and-others.markdown`) различаются четыре
понятия:

| Понятие | Что это | Где живёт |
|---|---|---|
| **Mod info** (`modinfo.lua`) | Метаданные архива: имя, версия, зависимости | Корень игрового архива; читает `ArchiveScanner` |
| **Mod rules** (`gamedata/modrules.lua`) | Глобальные жёстко заданные настройки движка (pathfinding, коллизии, сенсоры и т.п.) | Игровой VFS; читает `CModInfo` |
| **Mod options** | Произвольные key-value опции матча, интерпретируемые игрой/картой | Start script `[MODOPTIONS]` (+ описание `modoptions.lua`/`EngineOptions.lua` для лобби); `MapOptions` — `[MAPOPTIONS]` + `MapOptions.lua` |
| **Rules params** | Динамические key-value для юнитов/команд/игры во время матча | `Spring.SetGameRulesParam`, `SetTeamRulesParam`, `SetUnitRulesParam` и др. |

Ключевой факт: **движок в рантайме не читает `modoptions.lua`** — это
соглашение для лобби и `unitsync`; значения в матч приходят из start script.
Источник: [`modrules-and-others.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/modrules-and-others.markdown)
(`DOCUMENTED`).

## Зачем это нужно

В RTS-игре лобби должно позволить игрокам выбрать режим (`MyMode`), число
юнитов (`MyCount`), флаг (`MyFlag`) и стартовый металл (`StartMetal`), а
затем передать выбранные значения в матч. Схема такая:

1. Игра объявляет поля опций в `modoptions.lua` (а движок — встроенные опции
   в `EngineOptions.lua`).
2. Лобби через `unitsync` читает эти объявления и показывает элементы
   управления.
3. Лобби/хост записывает выбранные значения в `[MODOPTIONS]` start script.
4. Движок при старте матча читает `[MODOPTIONS]` и отдаёт значения Lua через
   `Spring.GetModOptions()`/`Spring.GetModOption(key)`.

Аналогично работают опции карты: `MapOptions.lua` описывает их для лобби,
`[MAPOPTIONS]` передаёт значения, а Lua читает их через `Spring.GetMapOptions()`.

## Где объявляются опции

### `EngineOptions.lua` и `modoptions.lua` (unitsync/лобби)

`unitsync::GetModOptionCount()` парсит:

1. `EngineOptions.lua` из `SPRING_VFS_MOD_BASE` (basecontent, `modType=4`);
2. `ModOptions.lua` из `SPRING_VFS_MOD` (игра).

Оба файла опциональны. `EngineOptions.lua` читается первым, чтобы мод не мог
«переопределить» встроенную опцию с тем же `key`: дубликат приводит к ошибке
парсинга и пропуску опции с warning (смотри
[`unitsync.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync.cpp#L1299-L1332),
[`Option.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Option.cpp#L39-L130)).

Файл должен вернуть массив таблиц-опций (индексы `1..N`); парсер обходит
`root.SubTable(index)`, пока `root.KeyExists(index)`. Поля читаются
`option_parseOption`
([`Option.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Option.cpp#L45-L135)):

| Поле | Тип | По умолчанию | Назначение / ограничения | Пример |
|---|---|---|---|---|
| `key` | string | — (обязателен) | Имя ключа в `[MODOPTIONS]`; приводится к нижнему регистру; не должно содержать ` =;\r\n\t`; уникально | `"MyMode"` → ключ `mymode` |
| `name` | string | `key` | Отображаемое имя; пустое значение не допускается | `"Game mode"` |
| `desc` | string | `name` | Описание (подсказка в лобби) | `"Select test mode"` |
| `type` | string | — (обязателен) | `bool`, `number`, `string`, `list`, `section` (нижний регистр) | `"list"` |
| `def` | зависит от типа | `bool`: `false`; `number`: `0.0`; `string`: `""`; `list`: `items[0].name`; `section`: не используется | Значение по умолчанию | `def = 50` |
| `min`, `max` | number | `-1e30` / `+1e30` | Для `number` | `min = 1, max = 1000` |
| `step` | number | `0.0` | Для `number`; `step <= 0` означает отсутствие квантования | `1` |
| `maxlen` | int | `0` (значение из парсера) | Для `string`: максимальная длина строки | `64` |
| `items` | table | — (обязателен для `list`) | Для `list`: массив строк или таблиц `{key,name,desc}`; список не может быть пустым | `{"normal", {key="stress", name="Stress mode"}}` |
| `section` | string | `""` | Группа (например, `LimitSpeed`); для `section` задаёт заголовок группы | `"LimitSpeed"` |
| `scope` | string | `"scope"` | Область действия; приводится к нижнему регистру, не должен содержать запрещённые символы; в basecontent `setupopts.lua` для карт помечено «not supported yet» | `"global"` |
| `style` | string | `""` | Дополнительный стиль опции, читается парсером | — |

Типы `OptionType`: `opt_bool=1`, `opt_list=2`, `opt_number=3`, `opt_string=4`,
`opt_section=5`
([`Option.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Option.h#L17-L30)).

`GetMapOptionCount(mapName)` парсит `MapOptions.lua` из VFS карты
(`SPRING_VFS_MAP`) через `option_parseMapOptions`: в окружение парсера
добавляется таблица `Map` с `name`, `fileName`, `fullName`, `configFile`
([`Option.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Option.cpp#L220-L277),
[`unitsync.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync.cpp#L1252-L1260)).

`GetCustomOptionCount(fileName)` читает произвольный файл в `SPRING_VFS_ZIP`
(для AI/лобби)
([`unitsync.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync.cpp#L1334-L1355)).

### Что есть в basecontent `EngineOptions.lua`

[`cont/base/springcontent/EngineOptions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/EngineOptions.lua)
объявляет встроенные опции движка:

| Опция | Тип | Default | Минимум / максимум | Примечание |
|---|---|---|---|---|
| `MaxUnits` | number | `500` | `1` / `10000` | Максимум юнитов на команду |
| `GhostedBuildings` | bool | `true` | — | Deprecated в 2025.06 |
| `FixedAllies` | bool | `false` | — | В `CGameSetup::Init` при отсутствии ключа в `[MODOPTIONS]` действует `true` (см. ниже) |
| `LimitSpeed` | section | — | — | Группа для `MaxSpeed`/`MinSpeed` |
| `MaxSpeed` | number | `3` | `0.1` / `100` | `step = 0.1` |
| `MinSpeed` | number | `0.3` | `0.1` / `100` | `step = 0.1` |
| `DisableMapDamage` | bool | `false` | — | Запрет деформации карты |

`LimitDgun` удалён из `EngineOptions.lua` в 2026.07 — добавляйте его в
modoptions, если использовали
([`changelog-2026-07.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-07.markdown#L15-L17)).
`NoHelperAIs` закомментирован в basecontent.

> **Важное расхождение дефолтов.** В `EngineOptions.lua` у `FixedAllies`
> значение по умолчанию `false`, а в `CGameSetup::Init` при отсутствии ключа
> в `[MODOPTIONS]` берётся `true`
> ([`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L644)).
> Лобби обычно присылает значение из `EngineOptions.lua`, но при ручном start
> script без ключа действует дефолт движка.

### `MapOptions.lua`

- Базовый `cont/base/maphelper/MapOptions.lua` подключает
  `maphelper/mapinfo.lua`; если `mapInfo.defaultoptions` не задан — возвращает
  `{}`; иначе `maphelper/setupopts.lua` формирует список опций (например,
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
   В start script это вложенные в `[GAME]` секции `[MODOPTIONS]` и
   `[MAPOPTIONS]`.
2. Движок сам использует из `ModOptions` следующие ключи (значения по
   умолчанию в скобках):

   | Ключ | Default | Назначение |
   |---|---|---|
   | `LuaGaia` | `1` | Включение `LuaGaia` |
   | `LuaDevMode` | `0` | Режим разработки Lua |
   | `NoHelperAIs` | `0` | Запрет helper-AI |
   | `MaxUnits` | `32000` | Лимит юнитов на команду (ограничивается `MAX_UNITS` и числом команд) |
   | `DisableMapDamage` | `0` | Запрет деформации карты |
   | `GhostedBuildings` | `1` | Призраки зданий |
   | `MaxSpeed` | `20` | Максимальная скорость игры |
   | `MinSpeed` | `0.1` | Минимальная скорость игры |
   | `FixedAllies` | `1` | Запрет смены альянсов в матче |

   Источник:
   [`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L630-L645).
   Остальные ключи движок не интерпретирует — они доступны Lua.
3. Lua API (доступно в synced и unsynced контекстах, где подключается
   `LuaSyncedRead`; в `LuaUI` также):

   | Функция | Возврат |
   |---|---|
   | `Spring.GetModOptions()` | `table<string, string>` (все пары) |
   | `Spring.GetModOption(key)` | `string` или `nil` |
   | `Spring.GetMapOptions()` | `table<string, string>` |
   | `Spring.GetMapOption(key)` | `string` или `nil` |

   Источник:
   [`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1290-L1380).

   Дополнительно `Spring.GetModOptions` инжектится в парсер `modrules.lua`
   ([`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L177-L183)),
   в `defs.lua`
   ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L580-L590))
   и `sounds.lua`
   ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L643-L647));
   `MapParser` добавляет `Spring.GetMapOptions` для `mapinfo.lua` (кроме
   `UNITSYNC`/`DEDICATED`)
   ([`MapParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L34-L50)).

### Важно: значения — строки, булевы опции

В исходнике `LuaSyncedRead.cpp` перед `PushAllOptions` есть предупреждение:
boolean-значения не переносятся из C в Lua корректно; сравнивайте через число
или строку
([`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1294-L1318)).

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

## Практическая реализация

### Пример `modoptions.lua` (для лобби/unitsync)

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

### Передача значений в start script

В start script эти же ключи записываются в `[MODOPTIONS]` внутри `[GAME]`
(подробнее — [start-scripts.md](start-scripts.md)):

```ini
[GAME]
{
    MapName=MyTestMap;
    GameType=MyTestGame v1.0;
    IsHost=1;
    MyPlayerName=Host;

    [MODOPTIONS]
    {
        MyMode=stress;
        MyCount=250;
        MyFlag=1;
        StartMetal=5000;
    }
}
```

### Чтение в Lua

```lua
-- Unsynced-гаджет или виджет: проверка значений
local opts = Spring.GetModOptions()
local count = tonumber(opts.MyCount) or 50
local mode  = opts.MyMode or "normal"
local startMetal = tonumber(opts.StartMetal) or 1000
local flagOn = tonumber(opts.MyFlag) == 1
Spring.Echo("mode=", mode, "count=", count, "metal=", startMetal, "flag=", flagOn)
```

Как проверить:

- создайте `modoptions.lua` в корне игры и убедитесь, что лобби/`unitsync`
  показывает объявленные опции;
- передайте значения через `[MODOPTIONS]` и выведите `Spring.GetModOptions()`
  через `Spring.Echo` в `infolog.txt`;
- помните, что `key` в `modoptions.lua` приводится к нижнему регистру, а
  значения в Lua приходят строками.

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

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Опция есть в лобби, но в Lua `nil` | Ключ не передан в `[MODOPTIONS]`/`[MAPOPTIONS]` start script | Добавьте ключ в start script; проверьте точное имя (нижний регистр) |
| `if opts.Flag then` всегда истинно | В Lua приходят строки, `"0"` истинно | Используйте `tonumber(opts.Flag) == 1` |
| Лобби не показывает опцию | Ошибка парсинга (пустой `key`/`type`, недопустимые символы, дубликат `key`, пустой `items` у `list`) | Смотрите warning `Failed parsing option ...`; исправьте `modoptions.lua` |
| Опция из `modoptions.lua` дублирует `EngineOptions.lua` и пропала | Дубликат `key` запрещён; `EngineOptions.lua` читается первым | Переименуйте ключ в моде |
| Значение `def` у `list` выглядит как отображаемое имя | Для списка дефолт по умолчанию берётся из `items[0].name` | Явно задайте `def = "normal"` и проверьте элементы списка |
| Карта не может добавить опцию с тем же ключом | `optionsSet` общий в рамках парсинга; дубликат отклоняется | Используйте уникальные ключи для map options |
| Изменение `[MODOPTIONS]` не синхронизируется в бою | Это часть start script, а не изменяемый в рантайме конфиг | Для динамики используйте RulesParams |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - За парсинг отвечает `Option.cpp`: `option_parseOptions` создаёт
      `LuaParser`, обходит корневую таблицу от `index = 1` и при ошибке
      отдельной опции логирует `Failed parsing option %d from %s: %s`,
      продолжая разбор остальных. `option_parseMapOptions` дополнительно
      добавляет в окружение таблицу `Map` (`name`, `fileName`, `fullName`,
      `configFile`).
    - `Option` хранит `scope`, `style`, `numberDef`, `stringMaxLen` и др.
      (см. `rts/System/Option.h`). У `maxlen` значение по умолчанию,
      записываемое парсером, — `0` (конструктор `Option` инициализирует
      `INT_MAX`, но `option_parseOption` перезаписывает его `GetInt("maxlen", 0)`).
    - `CGameSetup::Init` читает значения из `GAME\MapOptions` и
      `GAME\ModOptions` через `GetAllValues` и сохраняет их как строки.
      `Spring.GetModOptions()`/`GetMapOptions()` отдают их в synced и
      unsynced-контексты.

??? info "Источники и проверка достоверности"
    - `doc/site/content/articles/modrules-and-others.markdown` (`DOCUMENTED`)
    - `rts/Game/GameSetup.cpp`, `rts/Lua/LuaSyncedRead.cpp`,
      `rts/System/Option.cpp/.h`, `tools/unitsync/unitsync.cpp`,
      `cont/base/springcontent/EngineOptions.lua`,
      `cont/base/maphelper/MapOptions.lua`,
      `cont/base/maphelper/maphelper/setupopts.lua`,
      `rts/Map/MapParser.cpp`, `rts/Sim/Misc/ModInfo.cpp`,
      `rts/Game/Game.cpp` — `VERIFIED_SOURCE`.
    - Формат полей и дефолты проверены по исходникам pinned commit;
      примеры Lua/start script в этом аудите отдельно не запускались
      (`PARTIAL` для примеров).

## Связанные материалы

- [start-scripts.md](start-scripts.md), [modrules.md](modrules.md),
  [modinfo.md](modinfo.md), [customparams.md](customparams.md)
- [../file-formats/configuration.md](../file-formats/configuration.md)
- [../lua/index.md](../lua/index.md), [../lua-api/index.md](../lua-api/index.md)
