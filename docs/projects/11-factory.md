<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 11-factory — производственный завод

**Каталог проекта:** [`examples/projects/11-factory/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/11-factory/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

## Назначение

Учебный пример фабрики и мобильного строителя:

- `factory` — здание 4×4 с `builder = true`, `workertime = 50`,
  `builddistance = 180`, `yardmap = "oocc oocc oocc oocc"`,
  `buildoptions = { "factory_tank" }`; движок автоматически делает его
  фабрикой (`IsFactoryUnit()`);
- `factory_builder` — мобильный строитель, который может построить фабрику
  (`buildoptions = { "factory" }`);
- `factory_tank` — продукт фабрики (мобильный танк без оружия);
- гаджет выдаёт ресурсы, спавнит строителя и фабрику, ставит первый
  `factory_tank` в очередь штатной командой фабрики (отрицательный ID
  `-unitDefID`) и логирует очередь/ресурсы; чат-команда `/queue_tank`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/` (нужно ровное место под фабрику 4×4; `Spring.CreateUnit`
  вызывается с `flattenGround = true`).
- Python 3 + репозиторий документации (для перегенерации моделей).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
11-factory/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   ├── modrules.lua
│   └── movedefs.lua                  # factory_bot (KBot), factory_tank_move (Tank)
├── units/
│   ├── factory.lua                   # 4x4, builder + yardmap => isFactory
│   ├── factory_builder.lua           # мобильный строитель
│   └── factory_tank.lua              # продукт фабрики
├── weapons/
│   └── no_weapon.lua
├── objects3d/
│   ├── factory.s3o
│   ├── builder.s3o
│   └── tank_product.s3o
├── unittextures/
│   └── factory.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── factory_gameplay.lua      # ресурсы, спавн, очередь, /queue_tank
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── factory_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели/текстура генерируются `tools/generate_assets.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/factory.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/builder.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/tank_product.s3o
  ```

- Документация: [здания и фабрики](../units/unit-types-buildings-factories.md),
  [строители и фабрики](../units/builders-and-factories.md),
  [команды](../units/commands.md), [экономика](../economy/index.md).

## Запуск и упаковка

```bash
cp -r examples/projects/11-factory /path/to/engine/games/11-factory.sdd

cd examples/projects/11-factory
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Factory Project 0.1.0" --map "<имя карты>"
```

## Как работает фабрика

### `UnitDef` фабрики

В `units/factory.lua`:

- `canmove` отсутствует/`false`, `speed` не задан → `IsImmobileUnit()`;
- `footprintx = footprintz = 4` → `xsize = zsize = 8` клеток движка
  (`SPRING_FOOTPRINT_SCALE = 2`); низкое разрешение yardmap имеет размер
  `(xsize/2) × (zsize/2) = 4 × 4 = 16` символов (`CreateYardMap`);
- `yardmap = "oocc oocc oocc oocc"` — `o` = заблокировано, `c` = двор
  (buildable + pathable, `YARDMAP_YARD`); пробелы игнорируются;
- `builder = true`, `workertime = 50`, `builddistance = 180` →
  `IsBuilderUnit()`; вместе с `IsBuildingUnit()` это даёт
  `canBeFactory = true`, и `isfactory` устанавливается в `true`
  (`UnitDef.cpp`; в проекте также задано явно);
- `buildoptions = { "factory_tank" }` — `CFactoryCAI` создаёт для каждого
  элемента команду с ID `-unitDefID` (отрицательный ID).

### Очередь и производство

- `factory_builder` (`builder = true`, `workertime = 25`,
  `builddistance = 160`, `buildoptions = { "factory" }`) может построить
  фабрику штатным `CBuilderAI`: приказ `CMD` постройки выдаётся из UI или
  через `Spring.GiveOrderToUnit(builderID, -factoryDefID, {x, y, z}, 0)`.
- Фабрика строит `factory_tank` через `CFactoryCAI`/`CFactory`:
  - гаджет вызывает
    `Spring.GiveOrderToUnit(factoryID, -UnitDefNames["factory_tank"].id, {}, 0)`;
  - команда попадает в очередь фабрики (`Spring.GetFactoryCommands`);
  - `CFactory` тратит `metalCost`/`energyCost` и накапливает
    `buildProgress` с мощностью `unitDef->buildSpeed` (из `workertime`,
    делится на `GAME_SPEED`), затем выпускает готовый юнит через
    `FinishBuild`/`UnitFromFactory` (поиск свободного места и выезд);
  - отмена/повтор идут через `CMD.STOP` и очередь `CFactoryCAI`.
- Гаджет авто-ставит один танк в очередь на 90-м кадре (3 с) и логирует
  `queueLen`, число танков и ресурсы команды; `/queue_tank` добавляет ещё
  один заказ для фабрики игрока.

### Модели

- `factory.s3o` — корпус 96×24×112 + надстройка + ворота; bounds
  `(-48,0,-56)..(48,36,60)`, что соответствует footprint 4×4 (64×64 элмо с
  запасом по модели).
- `builder.s3o` и `tank_product.s3o` — простые модели для строителя и
  продукта.

## Ожидаемый результат

- В логе: `team N: builder=... factory=... resources=2000/2000`,
  через 3 с `queue factory_tank: ... ok=true queueLen=1 ...`, далее
  статусы `factoryQueue=0 tanks=1 ...` (танк построен и выехал).
- В мире: у старта стоят строитель и фабрика; фабрика строит нанокадр и
  выпускает танк, который выезжает из двора.
- `/queue_tank` заказывает дополнительный танк; строитель может построить
  ещё одну фабрику (если хватает ресурсов и места).

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/11-factory.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля
  UnitDef/MoveDef сверены с `UnitDef.cpp`, `UnitDef.h`,
  `MoveDefHandler.cpp`, `Factory.cpp`/`FactoryCAI.cpp` (по исходникам),
  API — с `inventory/lua-api.json`.
- **Модели проверены**: `generate_assets.py` + `s3o_tool.py` (0 ошибок,
  ожидаемое предупреждение `no_texture2`).
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактическое размещение фабрики 4×4, очередь
  `CFactoryCAI`, расход ресурсов и выезд танка не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/11-factory.sdz | head -30
```

## Источники и связанные разделы

- [Здания и фабрики](../units/unit-types-buildings-factories.md)
- [Строители и фабрики](../units/builders-and-factories.md)
- [Команды](../units/commands.md)
- [Экономика](../economy/index.md), [очереди фабрик (production)](../economy/production.md)
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp), [`rts/Sim/Units/CommandAI/FactoryCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp)

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/factory_gameplay.lua`"

    ```lua
    -- Synced-гаджет проекта 11-factory.
    -- Выдаёт ресурсы, спавнит builder и factory, ставит в очередь первый
    -- factory_tank штатной командой фабрики (-unitDefID) и логирует очередь.

    function gadget:GetInfo()
        return {
            name    = "Factory Gameplay",
            desc    = "Спавнит строителя и фабрику, ставит в очередь factory_tank.",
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

    local LOG_TAG = "[11-factory]"
    local START_METAL = 2000
    local START_ENERGY = 2000
    local factoryIDs = {}
    local builderIDs = {}
    local autoQueued = {}
    local tankDefID = nil

    local function SnapToGrid(x, z)
        return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
    end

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

    local function QueueTank(teamID)
        if not tankDefID then
            local udName = UnitDefNames["factory_tank"]
            tankDefID = udName and udName.id or nil
        end
        local factoryID = factoryIDs[teamID]
        if not factoryID or Spring.GetUnitIsDead(factoryID) then
            return false
        end
        if not tankDefID then
            Spring.Echo(LOG_TAG, "UnitDefNames.factory_tank not found")
            return false
        end

        -- CFactoryCAI: команды постройки имеют отрицательный ID = -unitDefID.
        local ok = Spring.GiveOrderToUnit(factoryID, -tankDefID, {}, 0)
        local queue = Spring.GetFactoryCommands(factoryID, 10) or {}
        Spring.Echo(string.format("%s queue factory_tank: factory=%d defID=%d ok=%s queueLen=%d metal=%.0f energy=%.0f",
            LOG_TAG, factoryID, tankDefID, tostring(ok), #queue,
            Spring.GetTeamResources(teamID, "metal") or 0,
            Spring.GetTeamResources(teamID, "energy") or 0))
        return ok
    end

    local function OnChatQueueTank(cmd, line, words, playerID)
        local teamID = FindTeamOfPlayer(playerID)
        if not teamID then
            Spring.SendMessageToPlayer(playerID, "Не найдена ваша команда")
            return true
        end
        if not QueueTank(teamID) then
            Spring.SendMessageToPlayer(playerID, "Фабрика не найдена или недоступна")
        end
        return true
    end

    local HELP = " — поставить factory_tank в очередь своей фабрики"

    function gadget:Initialize()
        gadgetHandler:AddChatAction("queue_tank", OnChatQueueTank, HELP)
        Script.AddActionFallback("queue_tank ", HELP)
        Spring.Echo(LOG_TAG, "gadget initialized; chat action: /queue_tank")
    end

    function gadget:GameStart()
        tankDefID = nil
        factoryIDs = {}
        autoQueued = {}

        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= Spring.GetGaiaTeamID() then
                Spring.SetTeamResource(teamID, "metal", START_METAL)
                Spring.SetTeamResource(teamID, "energy", START_ENERGY)

                local x, _, z = Spring.GetTeamStartPosition(teamID)
                if not x or not z then
                    x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
                end

                local bx, bz = SnapToGrid(x - 64, z)
                local fx, fz = SnapToGrid(x + 96, z)

                builderIDs[teamID] = Spring.CreateUnit("factory_builder", bx, Spring.GetGroundHeight(bx, bz), bz, 0, teamID, false, true)
                factoryIDs[teamID] = Spring.CreateUnit("factory", fx, Spring.GetGroundHeight(fx, fz), fz, 0, teamID, false, true)

                Spring.Echo(string.format("%s team %d: builder=%s factory=%s resources=%d/%d",
                    LOG_TAG, teamID, tostring(builderIDs[teamID]), tostring(factoryIDs[teamID]),
                    START_METAL, START_ENERGY))
            end
        end
    end

    function gadget:GameFrame(frame)
        -- Через 3 секунды после старта ставим первый танк в очередь каждой фабрики.
        if frame == 90 then
            for _, teamID in ipairs(Spring.GetTeamList()) do
                local factoryID = factoryIDs[teamID]
                if not autoQueued[teamID] and factoryID and not Spring.GetUnitIsDead(factoryID) then
                    autoQueued[teamID] = true
                    QueueTank(teamID)
                end
            end
        end

        if frame % 300 ~= 0 then
            return
        end

        for _, teamID in ipairs(Spring.GetTeamList()) do
            local factoryID = factoryIDs[teamID]
            if factoryID and not Spring.GetUnitIsDead(factoryID) then
                local queue = Spring.GetFactoryCommands(factoryID, 10) or {}
                local tankDef = UnitDefNames["factory_tank"]
                local tankDefIDNow = tankDef and tankDef.id or -1
                local tankCount = 0
                for _, unitID in ipairs(Spring.GetAllUnits()) do
                    if Spring.GetUnitTeam(unitID) == teamID and Spring.GetUnitDefID(unitID) == tankDefIDNow then
                        tankCount = tankCount + 1
                    end
                end
                local metal, mStorage, mPull, mIncome, mExpense = Spring.GetTeamResources(teamID, "metal")
                Spring.Echo(string.format("%s status team=%d factoryQueue=%d tanks=%d metal=%.0f/%.0f (+%.1f/s) pull=%.1f exp=%.1f",
                    LOG_TAG, teamID, #queue, tankCount, metal or 0, mStorage or 0,
                    mIncome or 0, mPull or 0, mExpense or 0))
            end
        end
    end

    function gadget:Shutdown()
        gadgetHandler:RemoveChatAction("queue_tank")
        Script.RemoveActionFallback("queue_tank ")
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

??? example "`LuaUI/Widgets/factory_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 11-factory.

    function widget:GetInfo()
        return {
            name    = "Factory HUD",
            desc    = "Подсказка по фабрике и ресурсам.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    local function FormatResource(current, storage, income)
        return string.format("%d/%d (+%.1f/s)", math.floor(current or 0),
            math.floor(storage or 0), income or 0)
    end

    function widget:Initialize()
        Spring.Echo("[11-factory] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal, mStorage, _, mIncome = Spring.GetTeamResources(teamID, "metal")
        local energy, eStorage, _, eIncome = Spring.GetTeamResources(teamID, "energy")
        local seconds = Spring.GetGameSeconds() or 0

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text("Factory Project  |  t = " .. math.floor(seconds) .. " s", viewSizeX * 0.5, 22, 17, "cs")
        gl.Color(0.75, 0.9, 1.0, 0.95)
        gl.Text("Metal: " .. FormatResource(metal, mStorage, mIncome) ..
            "    Energy: " .. FormatResource(energy, eStorage, eIncome),
            viewSizeX * 0.5, 48, 14, "cs")
        gl.Color(0.85, 0.85, 0.85, 0.9)
        gl.Text("factory (4x4) строит factory_tank; builder строит factory. /queue_tank — заказать танк.",
            viewSizeX * 0.5, 72, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[11-factory] HUD widget shutdown")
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

??? example "`gamedata/movedefs.lua`"

    ```lua
    -- MoveDef проекта 11-factory.
    return {
        {
            name          = "factory_bot",
            footprintx    = 1,
            footprintz    = 1,
            maxslope      = 40,
            maxwaterdepth = 8,
            speedmodclass = 1, -- KBot
            crushstrength = 0,
        },
        {
            name          = "factory_tank_move",
            footprintx    = 2,
            footprintz    = 2,
            maxslope      = 25,
            maxwaterdepth = 8,
            speedmodclass = 0, -- Tank
            crushstrength = 20,
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    -- Метаданные игры 'Factory Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "Factory Project",
        shortname   = "FACT11",
        game        = "Factory Project",
        shortgame   = "FACT11",
        description = "Фабрика с очередью производства и мобильным строителем.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? example "`units/factory.lua`"

    ```lua
    -- Фабрика (проект 11-factory).
    -- Здание 4x4: builder=true, workertime>0, builddistance>0, непустой yardmap
    -- => IsBuilderUnit() && IsBuildingUnit() => isFactory = true (UnitDef.cpp).
    -- Низкое разрешение yardmap: (footprintX x footprintZ) = 4x4 символа
    -- (xsize = footprintX * 2, ширина низкого yardmap = xsize / 2).
    return {
        factory = {
            name        = "factory",
            humanname   = "Factory",
            description = "Фабрика 4x4: производит factory_tank.",

            objectname  = "factory.s3o",
            script      = "none.lua",

            health    = 2500,
            metalcost = 400,
            energycost = 300,
            buildtime = 30,
            mass      = 4000,

            sightdistance = 420,
            footprintx    = 4,
            footprintz    = 4,
            yardmap       = "oocc oocc oocc oocc",

            canmove   = false,
            canattack = false,
            canrepeat = false,

            builder       = true,
            isfactory     = true,
            workertime    = 50,
            builddistance = 180,
            shownanospray = true,
            buildoptions  = { "factory_tank" },

            collisionvolumetype    = "box",
            collisionvolumescales  = "92 44 108",
            collisionvolumeoffsets = "0 22 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "factory",
            },
        },
    }
    ```

??? example "`units/factory_builder.lua`"

    ```lua
    -- Мобильный строитель (проект 11-factory).
    -- Строит фабрику factory; MoveDef "factory_bot" (KBot).
    return {
        factory_builder = {
            name        = "factory_builder",
            humanname   = "Factory Builder",
            description = "Мобильный строитель: строит фабрику factory.",

            objectname  = "builder.s3o",
            script      = "none.lua",

            health    = 350,
            metalcost = 70,
            energycost = 40,
            buildtime = 8,
            mass      = 120,

            sightdistance = 350,
            footprintx    = 1,
            footprintz    = 1,

            canmove       = true,
            speed         = 65,
            rspeed        = 30,
            maxacc        = 0.2,
            maxdec        = 0.25,
            turnrate      = 1200,
            turninplace   = true,
            movementclass = "factory_bot",

            canattack  = false,
            canguard   = true,
            canpatrol  = true,
            canrepair  = true,
            canreclaim = true,
            canassist  = true,

            builder       = true,
            workertime    = 25,
            builddistance = 160,
            shownanospray = true,
            buildoptions  = { "factory" },

            collisionvolumetype    = "box",
            collisionvolumescales  = "16 18 16",
            collisionvolumeoffsets = "0 9 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",
        },
    }
    ```

??? example "`units/factory_tank.lua`"

    ```lua
    -- Продукт фабрики (проект 11-factory): простой мобильный танк без оружия.
    -- MoveDef "factory_tank_move" (speedModClass = 0 Tank).
    return {
        factory_tank = {
            name        = "factory_tank",
            humanname   = "Factory Tank",
            description = "Танк, выпускаемый фабрикой factory.",

            objectname  = "tank_product.s3o",
            script      = "none.lua",

            health    = 500,
            metalcost = 120,
            energycost = 80,
            buildtime = 12,
            mass      = 700,

            sightdistance = 360,
            footprintx    = 2,
            footprintz    = 2,

            canmove       = true,
            speed         = 85,
            rspeed        = 30,
            maxacc        = 0.2,
            maxdec        = 0.25,
            turnrate      = 800,
            turninplace   = true,
            movementclass = "factory_tank_move",

            canattack = false,
            canrepeat = false,

            collisionvolumetype    = "box",
            collisionvolumescales  = "28 14 34",
            collisionvolumeoffsets = "0 7 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "factory_product",
            },
        },
    }
    ```

??? example "`weapons/no_weapon.lua`"

    ```lua
    -- Заглушка NOWEAPON: на неё ссылаются explodeas/selfdestructas юнитов,
    -- чтобы UnitDef.cpp не писал ошибку "Couldn't find WeaponDef NOWEAPON".
    -- Файл загружается basecontent gamedata/weapondefs.lua из weapons/*.lua.
    return {
        noweapon = {
            name           = "No Weapon",
            weapontype     = "Cannon",
            range          = 1,
            reloadtime     = 1.0,
            weaponvelocity = 100,
            damage         = { default = 0 },
            size           = 1,
            rgbcolor       = { 0.2, 0.2, 0.2 },
        },
    }
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/factory_gameplay.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/LuaRules/Gadgets/factory_gameplay.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/LuaRules/main.lua)
    - [`LuaUI/Widgets/factory_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/LuaUI/Widgets/factory_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/gamedata/movedefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/modinfo.lua)
    - [`objects3d/builder.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/objects3d/builder.s3o)
    - [`objects3d/factory.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/objects3d/factory.s3o)
    - [`objects3d/tank_product.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/objects3d/tank_product.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/tools/generate_assets.py)
    - [`units/factory.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/units/factory.lua)
    - [`units/factory_builder.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/units/factory_builder.lua)
    - [`units/factory_tank.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/units/factory_tank.lua)
    - [`unittextures/factory.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/unittextures/factory.tga)
    - [`weapons/no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/weapons/no_weapon.lua)

<div class="lesson-nav" markdown>

[← 10-naval-unit — морской юнит (корабль и подлодка)](10-naval-unit.md){ .md-button }

[Далее: 12-resource-extractor — ресурсодобывающие объекты и генераторы →](12-resource-extractor.md){ .md-button .md-button--primary .lesson-next }

</div>
