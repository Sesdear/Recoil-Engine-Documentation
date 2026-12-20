<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 20-factions — система фракций (Aurora и Ember)

**Каталог проекта:** [`examples/projects/20-factions/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/20-factions/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): две фракции **Aurora** и
**Ember** с `gamedata/sidedata.lua`, отдельными UnitDef/WeaponDef, выбором
фракции в synced-гаджете по `side`/team key/fallback и UI-индикацией.

## Назначение

- Показать корректный формат `gamedata/sidedata.lua`, который реально читает
  движок (`SideParser`, а не файл с именем `sides.lua`).
- Продемонстрировать выбор фракции команды по полю `Side` из start script
  (`Spring.GetTeamInfo`), резервно — по team custom key `faction` и по
  чётности `teamID`.
- Объяснить и показать разницу между `side` (фракция команды), `team`
  (экономика/юниты/цвет/стартовая позиция) и `allyteam` (альянс: общий LOS,
  дипломатия, победа).
- Дать две фракции с разными характеристиками и оружием:
  - Aurora: `fac_aurora_commander`, `fac_aurora_generator` (+6 E/s, +2 M/s),
    `fac_aurora_tank` (`fac_aurora_cannon`, 36 урона);
  - Ember: `fac_ember_commander`, `fac_ember_generator` (+5 E/s, +4 M/s),
    `fac_ember_tank` (`fac_ember_cannon`, 46 урона).
- Показать UI-панель с названием фракции, `side`, `allyteam`, цветом команды,
  числом юнитов/командиров и списком команд с фракциями (из `RulesParams`).

## Требования

- Recoil Engine `2026.11.11`, карта в `maps/`, полное имя игры —
  `Factions Demo 0.1.0`.
- Для проверки двух фракций одновременно нужны две команды (два игрока/клиента
  или стартовый скрипт с двумя командами; при одной команде фракция также
  определяется и отображается).
- `bash`, `zip`/`7z`, Python 3, `luac`.

## Структура

```text
20-factions/
├── modinfo.lua
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua                # ground_small
│   ├── sidedata.lua                # Aurora -> fac_aurora_commander, Ember -> fac_ember_commander
│   ├── unitdefs.lua                # 2 фракции × commander/generator/tank
│   └── weapondefs.lua              # noweapon, fac_aurora_cannon, fac_ember_cannon
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── faction_gadget.lua      # выбор фракции, RulesParams, /faction
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── faction_widget.lua      # панель фракций и цвет команды
├── objects3d/                      # fac_commander/generator/tank.s3o
├── unittextures/fac_unit.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

## Ресурсы и модели

Модели `fac_commander.s3o`, `fac_generator.s3o`, `fac_tank.s3o` (общие для
двух фракций, различаются статы и командный цвет) и текстура `fac_unit.tga`
генерируются процедурно из `assets.json` скриптом
`tools/generate_assets.py`. Сторонние ассеты не используются.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/20-factions.sdz
./pack.sh sd7        # dist/20-factions.sd7 (7z/LZMA)
```

```bash
cp dist/20-factions.sdz "$DATA_DIR/games/"
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         --game "Factions Demo 0.1.0" --map "<имя карты>"
```

Пример назначения фракций в start script:

```ini
[TEAM0] { TeamLeader=0; AllyTeam=0; Side=Aurora; RgbColor=0.25 0.6 1.0; }
[TEAM1] { TeamLeader=0; AllyTeam=1; Side=Ember;  RgbColor=1.0 0.45 0.25; }
```

## Объяснение реализации

### `gamedata/sidedata.lua` и SideParser

`rts/Sim/Misc/SideParser.cpp` загружает именно `gamedata/sidedata.lua`
(`LuaParser parser("gamedata/sidedata.lua", ...)`), читает массив таблиц
`root.SubTable(i)` и поля:

- `name` (обязательно, непустое; хранится в нижнем регистре как `sideName`,
  исходное — `caseName`);
- `startUnit` (обязательно, непустое; приводится к нижнему регистру).

Файл проекта:

```lua
return {
    { name = "Aurora", startUnit = "fac_aurora_commander" },
    { name = "Ember",  startUnit = "fac_ember_commander"  },
}
```

Значения доступны Lua через `Spring.GetSideData()` (массив
`SideSpec { sideName, caseName, startUnit }`),
`Spring.GetSideData(sideName)` и `Spring.GetSideData(sideID)`
(`rts/Lua/LuaSyncedRead.cpp`). Движок не использует `startUnit` для
автоспавна сам по себе (это делает basecontent-гаджет `game_spawn.lua` при
наличии и/или наш `faction_gadget.lua`), но значение важно для
совместимости.

> В исходниках `2026.11.11` нет парсера `gamedata/sides.lua`; историческое
> имя `sides.lua` не читается. Использован реальный путь
> `gamedata/sidedata.lua`.

### `side` vs `team` vs `allyteam`

- **`side`** — строковая метка фракции у команды (из `Side=...` start script,
  хранится `CTeam::sideName`, читается 5-м возвратом
  `Spring.GetTeamInfo(teamID)`). В `UnitDef` поле `side` движком
  `UnitDef::UnitDef` не читается; в проекте фракция юнита продублирована в
  `customParams.faction` как метаданные и в `UnitRulesParams` (`faction`,
  `faction_role`) через гаджет.
- **`team`** (`TeamID`) — владелец юнитов, ресурсов, цвета и стартовой
  позиции; у каждой команды своя фракция.
- **`allyteam`** (`AllyTeamID`) — группа союзных команд: общий LOS/радар,
  дипломатия (команды одного альянса никогда не враждебны) и общие цели
  победы. В `GameStart` гаджет пишет `faction_allyteam` в `TeamRulesParams`.

### Synced-гаджет `faction_gadget.lua`

1. Таблица `FACTIONS` сопоставляет ключи `aurora`/`ember` с названиями,
   `side` и именами UnitDef; `SIDE_ALIASES` — регистронезависимые алиасы
   (`aurora`, `ember`, `emb`).
2. `ResolveFaction(teamID)`:
   - читает `side` из `Spring.GetTeamInfo(teamID, true)`; если это известная
     фракция — возвращает её (`source = "side"`);
   - иначе смотрит `customTeamKeys` (8-й возврат `GetTeamInfo`) поля
     `faction`/`Faction` (`source = "teamkey"`);
   - иначе fallback по чётности `teamID`: чётный → `aurora`, нечётный →
     `ember` (`source = "parity"`).
3. `GameStart`: для каждой не-Gaia команды определяет фракцию, при пустом
   мире спавнит `<faction>_commander` на стартовой позиции
   (`Spring.GetTeamStartPosition`, `Spring.CreateUnit`) и выдаёт 900/900
   metal/energy; в `TeamRulesParams` с `{ public = true }` публикуются
   `faction`, `faction_name`, `faction_side`, `faction_allyteam`,
   `faction_units`, `faction_commanders`.
4. `UnitCreated`/`UnitFinished`/`UnitDestroyed`/`UnitTaken`/`UnitGiven`:
   проставляют юнитам `faction`/`faction_role` (`UnitRulesParams`) и
   пересчитывают состав команды (`PublishTeam`).
5. `GameFrame` раз в 60 кадров обновляет `PublishTeam`, раз в 300 — пишет
   сводку в лог.
6. Чат-команда `/faction` регистрируется через
   `gadgetHandler:AddChatAction("faction", ChatFaction, help)` и
   `Script.AddActionFallback("faction ", help)` (в `AddActionFallback`
   второй аргумент — строка справки, см. `LuaHandleSynced.cpp`;
   `Script.RemoveActionFallback` вызывается в `Shutdown`); в обработчике
   `ChatFaction(cmd, line, words, playerID)` находит команду игрока через
   `Spring.GetPlayerInfo(playerID, false)` (4-й возврат `TeamID`) и печатает
   `side`, фракцию и список юнитов фракции.

### Виджет `faction_widget.lua`

`DrawScreen` для своей команды читает `Spring.GetMyTeamID`,
`Spring.GetTeamRulesParam` (`faction`, `faction_name`, `faction_side`,
`faction_units`, `faction_commanders`), `Spring.GetTeamInfo`,
`Spring.GetTeamColor` и рисует панель: цветовой образец команды, название
фракции и ключ, `side`/`allyteam`, число юнитов и командиров, наличие AI и
`incomeMultiplier`, а также список команд с известными `faction_name`
(до 6 строк, своя команда помечена `*`).

```mermaid
flowchart LR
  SS["start-script Side=Aurora|Ember"] --> TI["Spring.GetTeamInfo<br/>side, allyteam, customTeamKeys"]
  SD["gamedata/sidedata.lua<br/>Aurora / Ember"] --> SP["SideParser"]
  TI --> G["faction_gadget.lua (synced)"]
  SD --> G
  G -->|"CreateUnit faction_commander<br/>SetTeamRulesParam{public}"| RP["TeamRulesParams<br/>faction*"]
  RP --> W["faction_widget.lua (LuaUI)"]
  G -->|"/faction"| CHAT["Чат/лог"]
```

## Ожидаемый результат

- В логе: `[factions] gadget initialized`; для каждой команды строка
  `[factions] team=<id> -> faction=aurora|ember (<Name>), source=side|teamkey|parity`;
  `spawned fac_<faction>_commander ... for team ...`; периодические сводки
  `[factions] tick frame=... team=... faction=... units=... commanders=...`.
- В игре у команды появляется командир выбранной фракции; он строит
  генератор и танк своей фракции (постройки и оружие различаются).
- В левом верхнем углу — панель «Фракции Recoil» с цветом команды,
  названием фракции, `side`, `allyteam`, числом юнитов/командиров и списком
  команд; команда `/faction` в чате выводит сведения о фракции текущей
  команды.
- При `Side=Aurora` у нечётной команды (teamID 1) выбирается Aurora, а не
  fallback Ember; без `Side` — Aurora для чётных и Ember для нечётных.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/20-factions.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1);
- `assets.json` и генератор: созданы 3 S3O и `fac_unit.tga`;
- `./pack.sh sdz` создал `dist/20-factions.sdz` (17 файлов);
- формат `sidedata.lua` сверен с `rts/Sim/Misc/SideParser.cpp` (поля
  `name`, `startUnit`, массив с индекса 1, нижний регистр),
  `cont/base/springcontent/gamedata/sidedata.lua` и
  `LuaSyncedRead::GetSideData`;
- выбор фракции и team keys сверены с `LuaSyncedRead::GetTeamInfo`
  (возвраты `side`, `customTeamKeys`) и `Spring.GetPlayerInfo`;
- чат-действие `/faction` сверено с `LuaGadgets/actions.lua`
  (`func(cmd, line, words, playerID) -> boolean`) и примерами
  `share_control.lua`/`share_levels.lua`;
- отсутствие чтения `side` из UnitDef в `UnitDef::UnitDef` проверено по
  `rts/Sim/Units/UnitDef.cpp`.

Не проверялось: запуск с реальной игровой картой, спавн командиров (в т. ч. отсутствие
дублирования с `game_spawn.lua`), фактическое отображение панели и списка
команд, работа `/faction`, поведение при нескольких командах/союзниках.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/20-factions.sdz | head -40
```

## Ограничения и риски

- Фракция фиксируется в `GameStart`; смена фракции в середине матча не
  поддерживается (юниты уже принадлежат выбранной фракции).
- `Side` в start script не проверяется движком по `sidedata.lua`: при опечатке
  (`Side=Auroa`) гаджет уйдёт на fallback `parity` (и это будет видно в логе
  как `source=parity`). Проверка `sidedata`/`GetSideData` не выполняется.
- `startUnit` в `sidedata.lua` может быть использован basecontent-гаджетом
  `game_spawn.lua`, если он загружен; наш гаджет проверяет наличие юнитов у
  команды и не спавнит повторно, но при нестандартной сборке возможны
  различия в порядке спавна.
- Модели общие для обеих фракций; различия только в цвете команды, статах и
  оружии.

## Источники

- [`rts/Sim/Misc/SideParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp) — загрузка `gamedata/sidedata.lua`, поля `name`/`startUnit` (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/gamedata/sidedata.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/sidedata.lua) — базовый формат sidedata (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `GetTeamInfo`, `GetSideData`, `GetPlayerInfo` (`VERIFIED_SOURCE`).
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp) — парсинг UnitDef (поле `side` не читается) (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/LuaGadgets/actions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua) — чат-действия `AddChatAction` (`VERIFIED_SOURCE`).
- [`doc/site/content/articles/team-terminology.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/team-terminology.markdown) — терминология team/allyteam/side (`DOCUMENTED`).

См. также [CLI движка](../getting-started/cli.md) и шаблон
[rts-starter](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md).

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/faction_gadget.lua`"

    ```lua
    -- Synced-гаджет системы фракций.
    -- Выбор фракции команды:
    --   1) поле Side из start script (Spring.GetTeamInfo -> side, 5-й возврат);
    --   2) team custom key faction (8-й возврат GetTeamInfo, если side пуст);
    --   3) fallback по чётности teamID.
    -- Фракция публикуется в TeamRulesParams (faction/faction_name) для UI.

    function gadget:GetInfo()
        return {
            name = "Faction System",
            desc = "Определяет фракцию команды Aurora/Ember и публикует её в RulesParams.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    if not gadgetHandler:IsSyncedCode() then
        return false
    end

    local LOG_TAG = "[factions]"

    local FACTIONS = {
        aurora = {
            name = "Aurora",
            side = "Aurora",
            commander = "fac_aurora_commander",
            generator = "fac_aurora_generator",
            tank = "fac_aurora_tank",
        },
        ember = {
            name = "Ember",
            side = "Ember",
            commander = "fac_ember_commander",
            generator = "fac_ember_generator",
            tank = "fac_ember_tank",
        },
    }

    -- Соответствие sideName из sidedata -> ключ фракции.
    local SIDE_ALIASES = {
        aurora = "aurora",
        emb = "ember",
        ember = "ember",
    }

    local teamFaction = {}
    local teamState = {}
    local unitInfo = {}

    local function RegisterUnitDef(name, factionKey, role)
        local def = UnitDefNames[name]
        if def then
            unitInfo[def.id] = { faction = factionKey, role = role }
        end
    end

    for key, defs in pairs(FACTIONS) do
        RegisterUnitDef(defs.commander, key, "commander")
        RegisterUnitDef(defs.generator, key, "generator")
        RegisterUnitDef(defs.tank, key, "tank")
    end

    local function ResolveFaction(teamID)
        local _, _, _, _, side, _, _, teamKeys = Spring.GetTeamInfo(teamID, true)
        if type(side) == "string" and side ~= "" then
            local key = SIDE_ALIASES[string.lower(side)]
            if key then
                return key, "side"
            end
        end
        if type(teamKeys) == "table" then
            local custom = teamKeys.faction or teamKeys.Faction
            if type(custom) == "string" then
                local key = SIDE_ALIASES[string.lower(custom)]
                if key then
                    return key, "teamkey"
                end
            end
        end
        local fallback = (teamID % 2 == 0) and "aurora" or "ember"
        return fallback, "parity"
    end

    local function PublishTeam(teamID)
        local key = teamFaction[teamID]
        if not key then
            return
        end
        local faction = FACTIONS[key]
        local _, _, _, _, side, allyTeam = Spring.GetTeamInfo(teamID, false)
        Spring.SetTeamRulesParam(teamID, "faction", key, { public = true })
        Spring.SetTeamRulesParam(teamID, "faction_name", faction.name, { public = true })
        Spring.SetTeamRulesParam(teamID, "faction_side", type(side) == "string" and side or "", { public = true })
        Spring.SetTeamRulesParam(teamID, "faction_allyteam", allyTeam or 0, { public = true })

        local st = teamState[teamID] or { units = 0, commanders = 0 }
        st.units = 0
        st.commanders = 0
        local units = Spring.GetTeamUnits(teamID)
        if units then
            for _, unitID in ipairs(units) do
                local defID = Spring.GetUnitDefID(unitID)
                local info = defID and unitInfo[defID]
                if info and info.faction == key then
                    st.units = st.units + 1
                    if info.role == "commander" then
                        st.commanders = st.commanders + 1
                    end
                end
            end
        end
        teamState[teamID] = st
        Spring.SetTeamRulesParam(teamID, "faction_units", st.units, { public = true })
        Spring.SetTeamRulesParam(teamID, "faction_commanders", st.commanders, { public = true })
    end

    local function Snap(x, z)
        return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
    end

    local function SetStartingResources(teamID)
        Spring.SetTeamResource(teamID, "ms", 900)
        Spring.SetTeamResource(teamID, "m", 0)
        Spring.AddTeamResource(teamID, "m", 900)
        Spring.SetTeamResource(teamID, "es", 900)
        Spring.SetTeamResource(teamID, "e", 0)
        Spring.AddTeamResource(teamID, "e", 900)
    end

    local function ChatFaction(cmd, line, words, playerID)
        local _, _, _, teamID = Spring.GetPlayerInfo(playerID, false)
        if not teamID then
            Spring.Echo(LOG_TAG, "/faction: игрок не управляет командой")
            return true
        end
        local key = teamFaction[teamID] or "?"
        local faction = FACTIONS[key]
        local _, _, _, _, side = Spring.GetTeamInfo(teamID, false)
        Spring.Echo(string.format("%s team=%d side=%s faction=%s (%s)",
            LOG_TAG, teamID, tostring(side), key, faction and faction.name or "?"))
        if faction then
            Spring.Echo(string.format("%s commander=%s generator=%s tank=%s",
                LOG_TAG, faction.commander, faction.generator, faction.tank))
        end
        return true
    end

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "gadget initialized")
    end

    function gadget:GameStart()
        local gaiaTeam = Spring.GetGaiaTeamID()
        local existingUnits = #Spring.GetAllUnits() > 0

        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaiaTeam then
                local key, source = ResolveFaction(teamID)
                teamFaction[teamID] = key
                local faction = FACTIONS[key]
                Spring.Echo(string.format("%s team=%d -> faction=%s (%s), source=%s",
                    LOG_TAG, teamID, key, faction.name, source))

                if not existingUnits then
                    local x, _, z = Spring.GetTeamStartPosition(teamID)
                    if x and z then
                        x, z = Snap(x, z)
                        local y = Spring.GetGroundHeight(x, z)
                        local uid = Spring.CreateUnit(faction.commander, x, y, z, "east", teamID)
                        Spring.Echo(LOG_TAG, "spawned", faction.commander, uid, "for team", teamID)
                    end
                    SetStartingResources(teamID)
                end
                PublishTeam(teamID)
            end
        end

        local help = " — показать фракцию своей команды"
        gadgetHandler:AddChatAction("faction", ChatFaction, help)
        Script.AddActionFallback("faction ", help)
    end

    function gadget:UnitCreated(unitID, unitDefID, unitTeam)
        local info = unitInfo[unitDefID]
        if info then
            Spring.SetUnitRulesParam(unitID, "faction", info.faction, { allied = true })
            Spring.SetUnitRulesParam(unitID, "faction_role", info.role, { allied = true })
        end
    end

    function gadget:UnitFinished(unitID, unitDefID, unitTeam)
        local info = unitInfo[unitDefID]
        if info then
            if not teamFaction[unitTeam] then
                teamFaction[unitTeam] = ResolveFaction(unitTeam)
            end
            PublishTeam(unitTeam)
        end
    end

    function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
        PublishTeam(unitTeam)
    end

    function gadget:UnitTaken(unitID, unitDefID, oldTeam, newTeam)
        PublishTeam(oldTeam)
        PublishTeam(newTeam)
    end

    function gadget:UnitGiven(unitID, unitDefID, newTeam, oldTeam)
        PublishTeam(oldTeam)
        PublishTeam(newTeam)
    end

    function gadget:GameFrame(frame)
        if frame % 60 == 0 then
            for teamID in pairs(teamFaction) do
                PublishTeam(teamID)
            end
        end
        if frame % 300 == 0 then
            for teamID, key in pairs(teamFaction) do
                local st = teamState[teamID] or {}
                Spring.Echo(string.format("%s tick frame=%d team=%d faction=%s units=%d commanders=%d",
                    LOG_TAG, frame, teamID, key, st.units or 0, st.commanders or 0))
            end
        end
    end

    function gadget:Shutdown()
        gadgetHandler:RemoveChatAction("faction", ChatFaction)
        if Script.RemoveActionFallback then
            Script.RemoveActionFallback("faction ")
        end
        Spring.Echo(LOG_TAG, "gadget shutdown")
    end
    ```

??? example "`LuaRules/draw.lua`"

    ```lua
    -- Unsynced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/draw.lua).
    -- Обязательна для инициализации split-обработчика LuaRules.
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaRules/main.lua`"

    ```lua
    -- Synced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/main.lua).
    -- Обработчик гаджетов берём из basecontent (VFS.BASE -> springcontent.sdz).
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaUI/Widgets/faction_widget.lua`"

    ```lua
    -- UI-индикация фракций: своя фракция, цвет команды, состав и список команд.

    function widget:GetInfo()
        return {
            name = "Faction Panel",
            desc = "Показывает фракцию (side), allyteam и состав команды.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 5,
            enabled = true,
        }
    end

    local function GetStr(teamID, key, default)
        local value = Spring.GetTeamRulesParam(teamID, key)
        if type(value) == "string" then
            return value
        end
        return default or ""
    end

    local function GetNum(teamID, key, default)
        local value = Spring.GetTeamRulesParam(teamID, key)
        if type(value) == "number" then
            return value
        end
        return default or 0
    end

    function widget:Initialize()
        Spring.Echo("[factions] UI panel initialized")
    end

    function widget:Shutdown()
        Spring.Echo("[factions] UI panel shutdown")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        if not teamID then
            return
        end

        local factionKey = GetStr(teamID, "faction", "?")
        local factionName = GetStr(teamID, "faction_name", factionKey)
        local side = GetStr(teamID, "faction_side", "?")
        local _, leader, isDead, hasAI, teamSide, allyTeam, income = Spring.GetTeamInfo(teamID, false)
        local r, g, b = Spring.GetTeamColor(teamID)

        local lines = {
            "Фракции Recoil",
            string.format("Команда %d: %s (%s)", teamID, factionName, factionKey),
            string.format("side (start-script) = %s | allyteam = %s",
                tostring(side ~= "" and side or teamSide or "?"), tostring(allyTeam or "?")),
            string.format("Юнитов фракции: %d  Командиров: %d",
                math.floor(GetNum(teamID, "faction_units")),
                math.floor(GetNum(teamID, "faction_commanders"))),
            string.format("AI: %s  income x%.2f  /faction — сведения в чат",
                hasAI and "да" or "нет", tonumber(income) or 1),
        }

        local panelW, panelH = 470, 24 + #lines * 22 + 28
        local x, y = 16, viewSizeY - panelH - 16
        gl.Color(0.04, 0.03, 0.08, 0.78)
        gl.Rect(x, y, x + panelW, y + panelH)
        gl.Color(r or 0.6, g or 0.6, b or 0.9, 0.95)
        gl.Rect(x, y + panelH - 3, x + panelW, y + panelH)

        -- Цветовой образец команды.
        gl.Rect(x + 12, y + 12, x + 52, y + 28)

        for i, line in ipairs(lines) do
            if i == 1 then
                gl.Color(0.82, 0.95, 1.0, 0.98)
            else
                gl.Color(0.92, 0.9, 0.96, 0.94)
            end
            gl.Text(line, x + 64, y + panelH - 22 - (i - 1) * 22, i == 1 and 15 or 13, "so")
        end

        -- Список известных команд с фракциями.
        local listY = y + panelH - 22 - #lines * 22 - 4
        gl.Color(0.65, 0.72, 0.85, 0.9)
        local shown = 0
        for _, tid in ipairs(Spring.GetTeamList()) do
            local name = Spring.GetTeamRulesParam(tid, "faction_name")
            if type(name) == "string" and #name > 0 then
                local key = GetStr(tid, "faction", "?")
                local marker = (tid == teamID) and " *" or ""
                gl.Text(string.format("team %d: %s (%s)%s", tid, name, key, marker),
                    x + 16, listY - shown * 18, 12, "so")
                shown = shown + 1
                if shown >= 6 then
                    break
                end
            end
        end
    end
    ```

??? example "`LuaUI/main.lua`"

    ```lua
    --------------------------------------------------------------------------------
    -- Точка входа LuaUI шаблона RTS Starter.
    -- Адаптировано из RecoilExampleMod и basecontent:
    --   rts/Lua/LuaUI.cpp
    --   cont/base/springcontent/LuaHandler/handler.lua
    -- Виджеты находятся в LuaUI/Widgets/*.lua.
    --------------------------------------------------------------------------------

    LUA_NAME    = Script.GetName()
    LUA_DIRNAME = Script.GetName() .. "/"
    LUA_VERSION = Script.GetName() .. " v1.0"

    _G[("%s_DIRNAME"):format(LUA_NAME:upper())] = LUA_DIRNAME
    _G[("%s_VERSION"):format(LUA_NAME:upper())] = LUA_VERSION

    VFS.DEF_MODE = VFS.RAW_FIRST

    if Spring.SetLogSectionFilterLevel then
        Spring.SetLogSectionFilterLevel(LUA_NAME, "info")
    else
        local origSpringLog = Spring.Log
        Spring.Log = function(name, level, ...)
            if type(level) == "string" and level == "info" then
                Spring.Echo(("[%s]"):format(name), ...)
            else
                origSpringLog(name, level, ...)
            end
        end
    end

    VFS.Include("LuaHandler/Utilities/utils.lua", nil, VFS.DEF_MODE)
    include "LuaHandler/handler.lua"

    Spring.Log(LUA_NAME, "info", LUA_VERSION .. " (" .. _VERSION .. ")")
    ```

??? example "`gamedata/modrules.lua`"

    ```lua
    return {
        construction = {
            constructionDecay = false,
        },
    }
    ```

??? example "`gamedata/movedefs.lua`"

    ```lua
    return {
        {
            name = "ground_small",
            footprintx = 2,
            footprintz = 2,
            maxslope = 30,
            maxwaterdepth = 12,
            speedmodclass = 0,
            crushstrength = 0,
        },
    }
    ```

??? example "`gamedata/sidedata.lua`"

    ```lua
    -- Формат SideParser (rts/Sim/Misc/SideParser.cpp): массив записей с name и
    -- startUnit; движок читает именно gamedata/sidedata.lua (не sides.lua).
    return {
        {
            name = "Aurora",
            startUnit = "fac_aurora_commander",
        },
        {
            name = "Ember",
            startUnit = "fac_ember_commander",
        },
    }
    ```

??? example "`gamedata/unitdefs.lua`"

    ```lua
    -- Две фракции: Aurora (aurora) и Ember (ember), по три юнита.
    -- Поле side в UnitDef не читается движком (сторона задаётся start-script /
    -- sidedata и хранится у команды); фракция юнита передаётся через customParams.
    local unitDefs = {
        fac_aurora_commander = {
            name = "Aurora Commander",
            description = "Командир фракции Aurora: строит генератор и танк.",
            objectname = "fac_commander.s3o",
            script = "none.lua",
            health = 800,
            metalcost = 100,
            energycost = 100,
            buildtime = 100,
            builddistance = 150,
            workertime = 25,
            buildoptions = { "fac_aurora_generator", "fac_aurora_tank" },
            canmove = true,
            speed = 75,
            turnrate = 800,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = false,
            canguard = true,
            canpatrol = true,
            canrepair = true,
            canreclaim = true,
            canassist = true,
            shownanospray = true,
            sightdistance = 430,
            collisionvolumescales = "26 24 32",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = "aurora", role = "commander" },
        },

        fac_aurora_generator = {
            name = "Aurora Generator",
            description = "Генератор Aurora: +6 энергии/с, +2 металла/с.",
            objectname = "fac_generator.s3o",
            script = "none.lua",
            health = 700,
            metalcost = 120,
            energycost = 80,
            buildtime = 160,
            canmove = false,
            builder = false,
            footprintx = 2,
            footprintz = 2,
            yardmap = "oooo",
            metalmake = 2,
            energymake = 6,
            metalstorage = 500,
            energystorage = 500,
            sightdistance = 280,
            collisionvolumescales = "44 34 44",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = "aurora", role = "generator" },
        },

        fac_aurora_tank = {
            name = "Aurora Tank",
            description = "Танк Aurora с Aurora Pulse Cannon.",
            objectname = "fac_tank.s3o",
            script = "none.lua",
            health = 460,
            metalcost = 140,
            energycost = 120,
            buildtime = 160,
            canmove = true,
            speed = 96,
            turnrate = 700,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = { { name = "fac_aurora_cannon" } },
            sightdistance = 460,
            collisionvolumescales = "32 18 40",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = "aurora", role = "tank" },
        },

        fac_ember_commander = {
            name = "Ember Commander",
            description = "Командир фракции Ember: строит генератор и тяжёлый танк.",
            objectname = "fac_commander.s3o",
            script = "none.lua",
            health = 850,
            metalcost = 100,
            energycost = 100,
            buildtime = 100,
            builddistance = 150,
            workertime = 25,
            buildoptions = { "fac_ember_generator", "fac_ember_tank" },
            canmove = true,
            speed = 70,
            turnrate = 750,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = false,
            canguard = true,
            canpatrol = true,
            canrepair = true,
            canreclaim = true,
            canassist = true,
            shownanospray = true,
            sightdistance = 430,
            collisionvolumescales = "26 24 32",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = "ember", role = "commander" },
        },

        fac_ember_generator = {
            name = "Ember Generator",
            description = "Генератор Ember: +5 энергии/с, +3 металла/с.",
            objectname = "fac_generator.s3o",
            script = "none.lua",
            health = 650,
            metalcost = 120,
            energycost = 80,
            buildtime = 160,
            canmove = false,
            builder = false,
            footprintx = 2,
            footprintz = 2,
            yardmap = "oooo",
            metalmake = 3,
            energymake = 5,
            metalstorage = 500,
            energystorage = 500,
            sightdistance = 280,
            collisionvolumescales = "44 34 44",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = "ember", role = "generator" },
        },

        fac_ember_tank = {
            name = "Ember Tank",
            description = "Танк Ember с Ember Plasma Cannon.",
            objectname = "fac_tank.s3o",
            script = "none.lua",
            health = 520,
            metalcost = 150,
            energycost = 130,
            buildtime = 170,
            canmove = true,
            speed = 88,
            turnrate = 680,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = { { name = "fac_ember_cannon" } },
            sightdistance = 440,
            collisionvolumescales = "32 18 40",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = "ember", role = "tank" },
        },
    }

    return unitDefs
    ```

??? example "`gamedata/weapondefs.lua`"

    ```lua
    return {
        noweapon = {
            weapontype = "Cannon",
            name = "No Weapon",
            range = 1,
            reloadtime = 1.0,
            damage = { default = 0 },
            weaponvelocity = 100,
            size = 1,
            rgbcolor = [[0.2 0.2 0.2]],
        },

        fac_aurora_cannon = {
            weapontype = "LaserCannon",
            name = "Aurora Pulse Cannon",
            range = 320,
            reloadtime = 0.9,
            weaponvelocity = 900,
            duration = 0.03,
            damage = { default = 36 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[0.35 0.75 1.0]],
        },

        fac_ember_cannon = {
            weapontype = "LaserCannon",
            name = "Ember Plasma Cannon",
            range = 290,
            reloadtime = 1.1,
            weaponvelocity = 800,
            duration = 0.03,
            damage = { default = 46 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[1.0 0.45 0.2]],
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    local modinfo = {
        name        = "Factions Demo",
        shortname   = "FAC",
        game        = "Factions Demo",
        shortgame   = "FAC",
        description = "Две фракции (Aurora и Ember): sidedata.lua, выбор фракции и UI-индикация.",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/faction_gadget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/LuaRules/Gadgets/faction_gadget.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/LuaRules/main.lua)
    - [`LuaUI/Widgets/faction_widget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/LuaUI/Widgets/faction_widget.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/gamedata/movedefs.lua)
    - [`gamedata/sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/gamedata/sidedata.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/modinfo.lua)
    - [`objects3d/fac_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/objects3d/fac_commander.s3o)
    - [`objects3d/fac_generator.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/objects3d/fac_generator.s3o)
    - [`objects3d/fac_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/objects3d/fac_tank.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/tools/generate_assets.py)
    - [`unittextures/fac_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/unittextures/fac_unit.tga)

<div class="lesson-nav" markdown>

[← 19-custom-command — пользовательская игровая команда](19-custom-command.md){ .md-button }

[Далее: 21-tech-tree — технологическое дерево →](21-tech-tree.md){ .md-button .md-button--primary .lesson-next }

</div>
