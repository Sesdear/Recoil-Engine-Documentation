<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 13-custom-economy — пользовательская экономика (Research Points)

**Каталог проекта:** [`examples/projects/13-custom-economy/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/13-custom-economy/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

## Назначение

Пример дополнительного ресурса **Research Points (RP)**, реализованного
целиком в Lua поверх нативных `metal`/`energy`:

- synced-гаджет `LuaRules/Gadgets/custom_economy.lua` хранит на команду
  `rp`, `rp_rate`, `research_level` через `Spring.SetTeamRulesParam(...,
  { public = true })` и читает обратно `Spring.GetTeamRulesParam`;
- глобальные параметры `rp_cost` и `rp_base_rate` публикуются через
  `Spring.SetGameRulesParam` (все GameRulesParam доступны для чтения);
- каждый 30-й кадр (1 с симуляции) гаджет начисляет
  `rp_rate = 2 + floor(max(0, energyIncome) / 100)`;
- чат-команда `/research` тратит 100 RP и увеличивает `research_level`;
- unsynced HUD-виджет `custom_economy_hud.lua` показывает RP, скорость,
  уровень, цену и нативные ресурсы.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/` (для GameStart/GameFrame и ресурсов команды).
- Никаких моделей/звуков не требуется; ассеты отсутствуют.
- `zip`/`7z` для `pack.sh`.

## Структура

```text
13-custom-economy/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── LuaRules/
│   ├── main.lua                      # synced entry
│   ├── draw.lua                      # unsynced entry
│   └── Gadgets/
│       └── custom_economy.lua        # RP в TeamRulesParam/GameRulesParam, /research
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── custom_economy_hud.lua    # HUD: RP/level/rate + metal/energy
└── README.md
```

## Необходимые исходники и ресурсы

Собственных ассетов нет. Используются только исходники движка и
документация:

- `rts/Lua/LuaSyncedCtrl.cpp` — `SetTeamRulesParam`, `SetGameRulesParam`
  (`SetRulesParam`, losAccess);
- `rts/Lua/LuaSyncedRead.cpp` — `GetTeamRulesParam`, `GetGameRulesParam`,
  `GetTeamResources`;
- `rts/Lua/LuaRulesParams.h` — маски `RULESPARAMLOS_*` (public/allied/...);
- `rts/Sim/Misc/Resource.h` — `SResourcePack` только с `metal`/`energy`
  (нативных дополнительных ресурсов нет).

## Запуск и упаковка

```bash
cp -r examples/projects/13-custom-economy /path/to/engine/games/13-custom-economy.sdd

cd examples/projects/13-custom-economy
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Custom Economy Project 0.1.0" --map "<имя карты>"
```

В матче откройте чат и введите `/research` (кнопкой/командой чата; нужны
100 накопленных RP). `/research` зарегистрирован через
`gadgetHandler:AddChatAction("research", ...)` и
`Script.AddActionFallback("research ", ...)` — без второго вызова движок не
передаст команду в synced-гаджет.

## Что нативно в движке, а что в Lua

- **Нативно**: ровно два ресурса — `metal` и `energy` (`SResourcePack`,
  `MAX_RESOURCES = 2`). Хранилище, доход (`energyMake`, `extractsMetal`,
  `windGenerator`, `tidalGenerator`), расход (`upkeep`, стоимости) и Lua API
  `Spring.GetTeamResources` / `Spring.SetTeamResource` /
  `Spring.AddTeamResource` работают только с ними. Полей под «третий ресурс»
  в `UnitDef`/`CTeam` нет (а `Spring.GetUnitFuel`/`SetUnitFuel` — заглушки).
- **В Lua (этот проект)**:
  - RP хранится как число в `TeamRulesParam` каждой команды:
    `rp`, `rp_rate`, `research_level`;
  - цена и базовая скорость — в `GameRulesParam`: `rp_cost`,
    `rp_base_rate`;
  - losAccess `{ public = true }` у TeamRulesParam обязателен, чтобы
    unsynced `LuaUI` мог читать значения своей/чужой команды
    (`SetRulesParam` в `LuaSyncedCtrl.cpp` принимает таблицу с ключами
    `public`, `allied`, `inlos`, `inradar`, `typed`);
  - начисление идёт в `GameFrame` раз в 30 кадров (1 с) с учётом дохода
    энергии команды (`Spring.GetTeamResources(teamID, "energy")`, 4-й
    возврат — `income`);
  - трата и изменение уровня — в обработчике чат-команды `/research`
    (synced): проверка `rp >= rp_cost`, списание, `SetTeamRulesParam`.
- Гаджет синхронизирован: все изменения выполняются в `LuaRules` synced;
  HUD читает только `RulesParam` и `GetTeamResources` (доступно в `LuaUI`).

## Ожидаемый результат

- В логе: `[13-custom-economy] gadget initialized; chat action: /research`,
  `rules params initialized: rp_cost=100 rp_base_rate=2`.
- В HUD: `Research Points: X / 100 (+2/s) research_level: Y` и нативные
  metal/energy; счётчик RP растёт на ~2 в секунду (плюс бонус от дохода
  энергии).
- Ввод `/research` при `RP >= 100` уменьшает RP на 100, увеличивает
  `research_level` и печатает подтверждение в чат; иначе — сообщение о
  нехватке RP.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/13-custom-economy.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), API и
  losAccess сверены с `inventory/lua-api.json`, `rts/Lua/LuaSyncedCtrl.cpp`,
  `rts/Lua/LuaSyncedRead.cpp`, `rts/Lua/LuaRulesParams.h`,
  `cont/base/springcontent/LuaGadgets/actions.lua`, `gadgets.lua`.
- **Упаковка проверена** (`./pack.sh sdz`, листинг архива); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: начисление RP, чтение TeamRulesParam из
  LuaUI и работа `/research` не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
./pack.sh sdz
7z l dist/13-custom-economy.sdz | head -30
```

## Источники и связанные разделы

- [Экономика](../economy/index.md), [пользовательские ресурсы (custom-resources)](../economy/custom-resources.md)
- [`Spring.SetTeamRulesParam`](../lua-api/synced-control/spring-02.md), [`Spring.GetTeamRulesParam`](../lua-api/synced-read/spring-02.md)
- [LuaRules и Gadgets](../lua/luarules.md), [LuaUI и виджеты](../lua/luaui.md)
- [Synced vs unsynced](../lua/synced-vs-unsynced.md), [LuaRules: действия и чат](../lua/luarules.md)
- [`rts/Lua/LuaRulesParams.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h), [`rts/Sim/Misc/Resource.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h)

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/custom_economy.lua`"

    ```lua
    -- Synced-гаджет проекта 13-custom-economy.
    -- Реализует дополнительный ресурс Research Points (RP) исключительно в Lua:
    --   * хранит rp / rp_rate / research_level в TeamRulesParam (losAccess public);
    --   * хранит rp_cost / rp_base_rate в GameRulesParam;
    --   * каждый 30-й кадр (1 с симуляции) начисляет RP команде;
    --   * чат-команда /research тратит RP_COST_PER_LEVEL и повышает research_level.
    -- Нативные ресурсы движка — только metal и energy (SResourcePack).

    function gadget:GetInfo()
        return {
            name    = "Custom Economy (Research Points)",
            desc    = "Дополнительный ресурс RP через RulesParams и команда /research.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    if not gadgetHandler:IsSyncedCode() then
        return false
    end

    local LOG_TAG = "[13-custom-economy]"
    local RP_COST_PER_LEVEL = 100
    local RP_BASE_RATE = 2            -- RP/с базово
    local ENERGY_INCOME_DIVISOR = 100 -- +1 RP/с за каждые 100 энергии дохода/с
    local PUBLIC = { public = true }

    local function FindTeamOfPlayer(playerID)
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= Spring.GetGaiaTeamID() then
                local players = Spring.GetPlayerList(teamID, true)
                if players then
                    for i = 1, #players do
                        if players[i] == playerID then
                            return teamID
                        end
                    end
                end
            end
        end
        return nil
    end

    local function InitTeam(teamID)
        Spring.SetTeamRulesParam(teamID, "rp", 0, PUBLIC)
        Spring.SetTeamRulesParam(teamID, "rp_rate", RP_BASE_RATE, PUBLIC)
        Spring.SetTeamRulesParam(teamID, "research_level", 0, PUBLIC)
    end

    local function OnResearchCommand(cmd, line, words, playerID)
        local teamID = FindTeamOfPlayer(playerID)
        if not teamID then
            Spring.SendMessageToPlayer(playerID, "Не найдена ваша команда")
            return true
        end

        local rp = Spring.GetTeamRulesParam(teamID, "rp") or 0
        local level = Spring.GetTeamRulesParam(teamID, "research_level") or 0

        if rp < RP_COST_PER_LEVEL then
            Spring.SendMessageToPlayer(playerID, string.format(
                "Недостаточно RP: %.0f / %d", rp, RP_COST_PER_LEVEL))
            return true
        end

        rp = rp - RP_COST_PER_LEVEL
        level = level + 1
        Spring.SetTeamRulesParam(teamID, "rp", rp, PUBLIC)
        Spring.SetTeamRulesParam(teamID, "research_level", level, PUBLIC)

        local msg = string.format("Team %d: research_level=%d, осталось RP=%.0f", teamID, level, rp)
        Spring.Echo(LOG_TAG, msg)
        Spring.SendMessageToPlayer(playerID, msg)
        return true
    end

    local HELP = string.format(" — потратить %d RP и повысить research_level", RP_COST_PER_LEVEL)

    function gadget:Initialize()
        gadgetHandler:AddChatAction("research", OnResearchCommand, HELP)
        Script.AddActionFallback("research ", HELP)
        Spring.Echo(LOG_TAG, "gadget initialized; chat action: /research")
    end

    function gadget:GameStart()
        Spring.SetGameRulesParam("rp_cost", RP_COST_PER_LEVEL, PUBLIC)
        Spring.SetGameRulesParam("rp_base_rate", RP_BASE_RATE, PUBLIC)

        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= Spring.GetGaiaTeamID() then
                InitTeam(teamID)
            end
        end
        Spring.Echo(string.format("%s rules params initialized: rp_cost=%d rp_base_rate=%d",
            LOG_TAG, RP_COST_PER_LEVEL, RP_BASE_RATE))
    end

    function gadget:GameFrame(frame)
        if frame % 30 ~= 0 then
            return -- раз в секунду симуляции (30 кадров/с)
        end

        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= Spring.GetGaiaTeamID() then
                local rp = Spring.GetTeamRulesParam(teamID, "rp") or 0
                local energyIncome = select(4, Spring.GetTeamResources(teamID, "energy")) or 0
                local bonus = math.floor(math.max(0, energyIncome) / ENERGY_INCOME_DIVISOR)
                local rate = RP_BASE_RATE + bonus

                Spring.SetTeamRulesParam(teamID, "rp", rp + rate, PUBLIC)
                Spring.SetTeamRulesParam(teamID, "rp_rate", rate, PUBLIC)
            end
        end
    end

    function gadget:Shutdown()
        gadgetHandler:RemoveChatAction("research")
        Script.RemoveActionFallback("research ")
        Spring.Echo(LOG_TAG, "gadget shutdown")
    end
    ```

??? example "`LuaRules/draw.lua`"

    ```lua
    -- Несинхронизированная точка входа LuaRules (draw.lua).
    -- CSplitLuaHandle требует обе точки входа: без draw.lua LuaRules целиком
    -- не инициализируется (rts/Lua/LuaHandleSynced.cpp).
    -- Гаджеты загружаются тем же обработчиком; для synced-логики используется
    -- gadgetHandler:IsSyncedCode().
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaRules/main.lua`"

    ```lua
    -- Синхронизированная точка входа LuaRules.
    -- Движок загружает этот файл с режимом VFS.GAME .. VFS.BASE (rts/Lua/LuaRules.cpp).
    -- Подключаем стандартный обработчик гаджетов из basecontent
    -- (cont/base/springcontent/LuaGadgets/gadgets.lua).
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaUI/Widgets/custom_economy_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 13-custom-economy.
    -- Читает TeamRulesParam своей команды (losAccess public) и GameRulesParam.
    -- Показывает RP, скорость начисления, уровень исследований и цену уровня.

    function widget:GetInfo()
        return {
            name    = "Custom Economy HUD",
            desc    = "Показывает Research Points, research_level и подсказку /research.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    function widget:Initialize()
        Spring.Echo("[13-custom-economy] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local rp = Spring.GetTeamRulesParam(teamID, "rp")
        local rate = Spring.GetTeamRulesParam(teamID, "rp_rate")
        local level = Spring.GetTeamRulesParam(teamID, "research_level")
        local cost = Spring.GetGameRulesParam("rp_cost") or 100
        local baseRate = Spring.GetGameRulesParam("rp_base_rate") or 2

        local metal, mStorage, _, mIncome = Spring.GetTeamResources(teamID, "metal")
        local energy, eStorage, _, eIncome = Spring.GetTeamResources(teamID, "energy")
        local seconds = Spring.GetGameSeconds() or 0

        local title = string.format("Custom Economy Project  |  t = %d s", math.floor(seconds))
        local rpText
        if rp == nil then
            rpText = string.format("Research Points: ожидание GameStart (cost=%d, base rate=%d/s)",
                cost, baseRate)
        else
            rpText = string.format(
                "Research Points: %.0f / %d   (+%.0f/s)   research_level: %.0f",
                rp, cost, rate or 0, level or 0)
        end

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text(title, viewSizeX * 0.5, 22, 17, "cs")

        gl.Color(0.95, 0.85, 0.45, 0.95)
        gl.Text(rpText, viewSizeX * 0.5, 50, 16, "cs")

        gl.Color(0.75, 0.9, 1.0, 0.9)
        gl.Text(string.format("Metal: %.0f (+%.1f/s)   Energy: %.0f (+%.1f/s)",
            metal or 0, mIncome or 0, energy or 0, eIncome or 0), viewSizeX * 0.5, 76, 13, "cs")

        gl.Color(0.85, 0.85, 0.85, 0.9)
        gl.Text("Нативные metal/energy — движок; RP живёт в TeamRulesParam/GameRulesParam (Lua). /research — потратить RP.",
            viewSizeX * 0.5, 100, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[13-custom-economy] HUD widget shutdown")
    end
    ```

??? example "`LuaUI/main.lua`"

    ```lua
    --------------------------------------------------------------------------------
    -- Точка входа LuaUI для минимального шаблона.
    -- Адаптировано из точки входа RecoilExampleMod и basecontent:
    --   rts/Lua/LuaUI.cpp (загрузка luaui.lua или LuaUI/main.lua)
    --   cont/base/springcontent/LuaHandler/handler.lua (универсальный обработчик)
    -- Движок сам по себе не считает этот файл виджетом: он лишь запускает
    -- окружение LuaUI. Виджеты лежат в LuaUI/Widgets/*.lua.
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

    -- Утилиты и универсальный addon-обработчик из basecontent (springcontent.sdz).
    VFS.Include("LuaHandler/Utilities/utils.lua", nil, VFS.DEF_MODE)
    include "LuaHandler/handler.lua"

    Spring.Log(LUA_NAME, "info", LUA_VERSION .. " (" .. _VERSION .. ")")
    ```

??? example "`gamedata/modrules.lua`"

    ```lua
    -- Минимальный пример собственных mod rules.
    -- Движок читает gamedata/modrules.lua в CModInfo::Init()
    -- (rts/Sim/Misc/ModInfo.cpp). В basecontent есть fallback-версия, которая
    -- разбирает legacy modrules.tdf; этот файл её переопределяет.
    -- Все поля необязательны и читаются через SubTable с значениями по умолчанию.
    return {
        construction = {
            constructionDecay = false,
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    -- Метаданные игры 'Custom Economy Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "Custom Economy Project",
        shortname   = "ECON13",
        game        = "Custom Economy Project",
        shortgame   = "ECON13",
        description = "Дополнительный ресурс Research Points в Lua.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/custom_economy.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/LuaRules/Gadgets/custom_economy.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/LuaRules/main.lua)
    - [`LuaUI/Widgets/custom_economy_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/LuaUI/Widgets/custom_economy_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/gamedata/modrules.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/modinfo.lua)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/pack.sh)

<div class="lesson-nav" markdown>

[← 12-resource-extractor — ресурсодобывающие объекты и генераторы](12-resource-extractor.md){ .md-button }

[Далее: 14-production-chain — производственная цепочка →](14-production-chain.md){ .md-button .md-button--primary .lesson-next }

</div>
