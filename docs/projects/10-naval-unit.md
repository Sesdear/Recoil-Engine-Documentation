<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 10-naval-unit — морской юнит (корабль и подлодка)

**Каталог проекта:** [`examples/projects/10-naval-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/10-naval-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

## Назначение

Демонстрирует водные юниты и `MoveDef` класса `Ship`:

- `patrol_boat` — надводный корабль (`movementclass = "ship_small"`,
  `speedmodclass = 3`, `minwaterdepth = 0`, `waterline = 0`), оружие
  `boat_cannon` (`Cannon`);
- `minisub` — подлодка (`movementclass = "sub_small"`, `speedmodclass = 3`,
  `submarine = true`, `minwaterdepth = 8`, `waterline = 14`), оружие
  `torpedo` (`TorpedoLauncher`, `waterweapon = true`, `submissile = false`,
  `firesubmersed = true`);
- гаджет ищет на карте воду достаточной глубины (через
  `Spring.GetGroundHeight`), спавнит юнитов и предупреждает, если воды нет;
- HUD и лог показывают требование карты с водой.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- **Карта с водой**: глубина не менее 8 элмо (для `minisub`); на сухой карте
  гаджет не заспавнит юнитов и напишет предупреждение в лог.
- Python 3 + репозиторий документации (для перегенерации моделей).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
10-naval-unit/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   ├── modrules.lua
│   └── movedefs.lua                  # ship_small (Ship), sub_small (Ship + subMarine)
├── units/
│   ├── patrol_boat.lua
│   └── minisub.lua
├── weapons/
│   ├── boat_cannon.lua               # Cannon
│   ├── torpedo.lua                   # TorpedoLauncher
│   └── no_weapon.lua
├── objects3d/
│   ├── boat.s3o
│   └── sub.s3o
├── unittextures/
│   └── naval.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── naval_demo.lua            # поиск воды, спавн, лог MoveType
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── naval_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели/текстура генерируются `tools/generate_assets.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/boat.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/sub.s3o
  ```

- `gamedata/movedefs.lua` — массив таблиц; `gamedata/defs.lua` вызывает
  `LoadDefs('moveDefs')`, `MoveDefHandler` читает ключи без учёта регистра.

## Запуск и упаковка

```bash
cp -r examples/projects/10-naval-unit /path/to/engine/games/10-naval-unit.sdd

cd examples/projects/10-naval-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Naval Unit Project 0.1.0" --map "<карта с водой>"
```

## Разбор MoveDef и ограничений

`MoveDefHandler.cpp` для `speedModClass = Ship (3)`:

- `depth = minWaterDepth`;
- `isSubmarine = moveDefTable.GetBool("subMarine", false)`;
- `FloatOnWater()` истинно для `Hover` и `Ship`;
- `followGround = false` (в отличие от Tank/KBot);
- `waterline` читается как `int`; для Ship по умолчанию `1`, для подлодки —
  `xsize * SQUARE_SIZE` (если не задано).

`ShipSpeedMod` (`MoveMath/ShipMoveMath.cpp`) возвращает 0 (клетка
непроходима), если `-height < moveDef.depth`; направленный вариант также
блокирует `height >= 0` (сушу) и мелководье при движении вверх по склону.
Таким образом:

- `ship_small`: `minwaterdepth = 0` — проходима любая вода (глубина > 0);
  `waterline = 0` — корабль на уровне воды;
- `sub_small`: `minwaterdepth = 8` — нужна глубина не менее 8 элмо;
  `waterline = 14` — подлодка погружена; `submarine = true` включает
  `isSubmarine` (подводные коллизии, поведение `CMoveMath`).

Важно: `canSubmerge` в `UnitDef` — **не** про подлодки: `UnitDef.cpp` читает
его как `GetBool("canSubmerge", false) && canfly`, то есть это флаг авиации.
Для подлодки используется только `MoveDef.subMarine`.

Оружие:

- `torpedo`: `weapontype = "TorpedoLauncher"`; для такого типа движок
  принудительно выставляет `waterweapon = true`; `firesubmersed = true`
  позволяет стрелять из-под воды; `submissile = false` — торпеда работает
  только под водой. `tracks = true` требует `turnrate > 0` (задано `5000`).
- `boat_cannon`: обычная `Cannon` с `turret = true`, `range = 420`,
  `weaponvelocity = 400`, `damage = { default = 80 }`.

Гаджет `naval_demo.lua`:

- ищет воду сначала рядом со стартовой позицией (смещения до 256 элмо),
  затем сканирует карту с шагом 256 элмо; условие `GetGroundHeight(x,z) <= -8`;
- если вода не найдена: `WARNING: на карте не найдена вода глубиной >= 8 ...`
  и спавн пропускается;
- иначе спавнит `patrol_boat` и `minisub` на двух водных точках и раз в 10 с
  логирует позицию/тип движения.

## Ожидаемый результат

- На карте с водой в логе: `found water: p1=(...) p2=(...)`,
  `spawned patrol_boat ... depth=...`, `spawned minisub ... depth=...`,
  периодический `status: boat pos=(...) moveType=ground` (корабль —
  `CGroundMoveType` с водным MoveMath).
- На карте без воды: одно предупреждение и отсутствие юнитов.
- В HUD — подсказка о необходимости воды и ресурсы команды.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/10-naval-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля
  UnitDef/WeaponDef/MoveDef сверены с `UnitDef.cpp`, `MoveDefHandler.cpp`,
  `ShipMoveMath.cpp`, `TorpedoLauncher.cpp` (по исходникам и документации
  репозитория), `WeaponDef.cpp`.
- **Модели проверены**: `generate_assets.py` + `s3o_tool.py`.
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: плавание, глубины, торпеды и коллизии
  подлодки не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/10-naval-unit.sdz | head -30
```

## Источники и связанные разделы

- [Морские юниты (корабль)](../units/unit-types-naval.md)
- [Подводные лодки](../units/unit-types-submarines.md)
- [MoveDef reference](../definitions/movedefs/reference.md)
- [Движение: основы](../units/movement-basics.md)
- [`rts/Sim/MoveTypes/MoveDefHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp), [`rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp)

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/naval_demo.lua`"

    ```lua
    -- Synced-гаджет проекта 10-naval-unit.
    -- Ищет на карте воду (глубину >= 8 элмо), спавнит корабль и подлодку.
    -- Если вода не найдена — пишет предупреждение и не создаёт юнитов.

    function gadget:GetInfo()
        return {
            name    = "Naval Demo",
            desc    = "Ищет воду на карте, спавнит patrol_boat и minisub.",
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

    local LOG_TAG = "[10-naval-unit]"
    local REQUIRED_DEPTH = 8
    local boatID, subID

    local function SnapToGrid(x, z)
        return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
    end

    local function IsWaterAt(x, z, minDepth)
        local h = Spring.GetGroundHeight(x, z)
        return h ~= nil and h <= -minDepth
    end

    local function FindWaterPointNear(x, z, minDepth)
        if not x or not z then
            return nil
        end
        local offsets = {
            { 0, 0 }, { 128, 0 }, { -128, 0 }, { 0, 128 }, { 0, -128 },
            { 256, 0 }, { -256, 0 }, { 0, 256 }, { 0, -256 },
        }
        for i = 1, #offsets do
            local wx, wz = SnapToGrid(x + offsets[i][1], z + offsets[i][2])
            if IsWaterAt(wx, wz, minDepth) then
                return wx, wz, Spring.GetGroundHeight(wx, wz)
            end
        end
        return nil
    end

    local function FindWaterPointGrid(minDepth)
        local step = 256
        local maxX, maxZ = Game.mapSizeX, Game.mapSizeZ
        local z = 128
        while z < maxZ do
            local x = 128
            while x < maxX do
                local h = Spring.GetGroundHeight(x, z)
                if h and h <= -minDepth then
                    return x, z, h
                end
                x = x + step
            end
            z = z + step
        end
        return nil
    end

    local function FindSpawnPoints()
        local gaia = Spring.GetGaiaTeamID()
        local startX, startZ
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaia then
                startX, _, startZ = Spring.GetTeamStartPosition(teamID)
                if startX and startZ then
                    break
                end
            end
        end

        local x, z, h = FindWaterPointNear(startX, startZ, REQUIRED_DEPTH)
        if not x then
            x, z, h = FindWaterPointGrid(REQUIRED_DEPTH)
        end
        if not x then
            return nil
        end

        local x2, z2
        local deltas = { { 96, 0 }, { -96, 0 }, { 0, 96 }, { 0, -96 }, { 128, 0 }, { -128, 0 } }
        for i = 1, #deltas do
            local cx, cz = SnapToGrid(x + deltas[i][1], z + deltas[i][2])
            if IsWaterAt(cx, cz, REQUIRED_DEPTH) then
                x2, z2 = cx, cz
                break
            end
        end
        if not x2 then
            x2, z2 = x, z
        end
        return x, z, h, x2, z2
    end

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "naval gadget initialized; нужна карта с водой")
    end

    function gadget:GameStart()
        local gaia = Spring.GetGaiaTeamID()
        local ownerTeam
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaia then
                ownerTeam = teamID
                break
            end
        end
        if not ownerTeam then
            Spring.Echo(LOG_TAG, "no teams for spawn")
            return
        end

        local x, z, h, x2, z2 = FindSpawnPoints()
        if not x then
            Spring.Echo(string.format(
                "%s WARNING: на карте не найдена вода глубиной >= %d элмо; корабль и подлодка не заспавнены",
                LOG_TAG, REQUIRED_DEPTH))
            return
        end

        Spring.Echo(string.format("%s found water: p1=(%.0f,%.0f,%.0f height=%.1f) p2=(%.0f,%.0f)",
            LOG_TAG, x, h, z, h, x2, z2))

        boatID = Spring.CreateUnit("patrol_boat", x, h, z, 1, ownerTeam, false, false)
        if boatID then
            Spring.Echo(string.format("%s spawned patrol_boat unitID=%d depth=%.1f", LOG_TAG, boatID, h))
        end
        subID = Spring.CreateUnit("minisub", x2, Spring.GetGroundHeight(x2, z2), z2, 1, ownerTeam, false, false)
        if subID then
            Spring.Echo(string.format("%s spawned minisub unitID=%d depth=%.1f",
                LOG_TAG, subID, Spring.GetGroundHeight(x2, z2)))
        end
    end

    function gadget:GameFrame(frame)
        if frame % 300 ~= 0 then
            return
        end
        if boatID and not Spring.GetUnitIsDead(boatID) then
            local px, py, pz = Spring.GetUnitPosition(boatID)
            local mtd = Spring.GetUnitMoveTypeData(boatID)
            local name = (type(mtd) == "table" and mtd.name) or "?"
            Spring.Echo(string.format("%s status: boat pos=(%.0f,%.0f,%.0f) moveType=%s",
                LOG_TAG, px or 0, py or 0, pz or 0, tostring(name)))
        end
    end

    function gadget:Shutdown()
        Spring.Echo(LOG_TAG, "naval gadget shutdown")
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

??? example "`LuaUI/Widgets/naval_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 10-naval-unit.

    function widget:GetInfo()
        return {
            name    = "Naval HUD",
            desc    = "Подсказка по морским юнитам и требованию воды на карте.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    function widget:Initialize()
        Spring.Echo("[10-naval-unit] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal = Spring.GetTeamResources(teamID, "metal") or 0
        local energy = Spring.GetTeamResources(teamID, "energy") or 0
        local seconds = Spring.GetGameSeconds() or 0

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text("Naval Unit Project  |  t = " .. math.floor(seconds) .. " s", viewSizeX * 0.5, 22, 17, "cs")
        gl.Color(0.75, 0.9, 1.0, 0.95)
        gl.Text(string.format("Metal: %d    Energy: %d", math.floor(metal), math.floor(energy)),
            viewSizeX * 0.5, 48, 14, "cs")
        gl.Color(0.85, 0.85, 0.85, 0.9)
        gl.Text("Нужна карта с водой (глубина >= 8 элмо). patrol_boat — Ship, minisub — Ship + subMarine.",
            viewSizeX * 0.5, 72, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[10-naval-unit] HUD widget shutdown")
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
    -- MoveDef проекта 10-naval-unit.
    -- ShipSpeedMod (ShipMoveMath.cpp): клетка проходима, если -height >= depth,
    -- где depth = minWaterDepth. Поэтому minWaterDepth = 0 — любая вода,
    -- а minWaterDepth = 8 — только вода глубиной не менее 8 элмо.
    -- waterline читается как integer (MoveDefHandler.cpp).
    return {
        {
            name          = "ship_small",
            footprintx    = 2,
            footprintz    = 2,
            speedmodclass = 3,   -- Ship
            minwaterdepth = 0,
            waterline     = 0,
            submarine     = false,
            crushstrength = 0,
        },
        {
            name          = "sub_small",
            footprintx    = 2,
            footprintz    = 2,
            speedmodclass = 3,   -- Ship
            minwaterdepth = 8,
            waterline     = 14,
            submarine     = true,
            crushstrength = 0,
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    -- Метаданные игры 'Naval Unit Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "Naval Unit Project",
        shortname   = "NAVAL10",
        game        = "Naval Unit Project",
        shortgame   = "NAVAL10",
        description = "Морской юнит: корабль и подлодка, MoveDef Ship.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? example "`units/minisub.lua`"

    ```lua
    -- UnitDef подлодки (проект 10-naval-unit).
    -- MoveDef "sub_small": speedModClass = 3, subMarine = true.
    -- canSubmerge здесь НЕ используется: это флаг авиации (UnitDef.cpp: canfly && canSubmerge).
    return {
        minisub = {
            name        = "minisub",
            humanname   = "Mini Submarine",
            description = "Малая подводная лодка с торпедным аппаратом.",

            objectname  = "sub.s3o",
            script      = "none.lua",

            health    = 800,
            metalcost = 260,
            energycost = 180,
            buildtime = 18,
            mass      = 1500,

            sightdistance = 300,
            sonardistance = 650,
            footprintx    = 2,
            footprintz    = 2,

            canmove       = true,
            speed         = 45,
            rspeed        = 15,
            maxacc        = 0.05,
            maxdec        = 0.04,
            turnrate      = 450,
            turninplace   = false,
            movementclass = "sub_small",

            canattack = true,
            firestate = 2,

            weapons = {
                { name = "torpedo", maxangledif = 360, maindir = { 0, 0, 1 } },
            },

            collisionvolumetype    = "box",
            collisionvolumescales  = "14 16 38",
            collisionvolumeoffsets = "0 8 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "submarine",
            },
        },
    }
    ```

??? example "`units/patrol_boat.lua`"

    ```lua
    -- UnitDef корабля (проект 10-naval-unit).
    -- Наземный юнит с MoveDef "ship_small" (speedModClass = 3 Ship).
    -- Требует карту с водой; см. README.
    return {
        patrol_boat = {
            name        = "patrol_boat",
            humanname   = "Patrol Boat",
            description = "Патрульный катер с пушкой; движется только по воде.",

            objectname  = "boat.s3o",
            script      = "none.lua",

            health    = 1200,
            metalcost = 300,
            energycost = 150,
            buildtime = 20,
            mass      = 2000,

            sightdistance = 450,
            sonardistance = 600,
            footprintx    = 2,
            footprintz    = 2,

            canmove       = true,
            speed         = 60,
            rspeed        = 18,
            maxacc        = 0.06,
            maxdec        = 0.05,
            turnrate      = 500,
            turninplace   = false,
            movementclass = "ship_small",

            canattack = true,
            firestate = 2,

            weapons = {
                { name = "boat_cannon", maxangledif = 360, maindir = { 0, 0, 1 } },
            },

            collisionvolumetype    = "box",
            collisionvolumescales  = "20 16 48",
            collisionvolumeoffsets = "0 8 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "ship",
            },
        },
    }
    ```

??? example "`weapons/boat_cannon.lua`"

    ```lua
    -- WeaponDef корабельной пушки (проект 10-naval-unit).
    return {
        boat_cannon = {
            name           = "Boat Cannon",
            weapontype     = "Cannon",
            turret         = true,

            range          = 420,
            reloadtime     = 2.0,
            weaponvelocity = 400,

            damage         = { default = 80 },
            areaofeffect   = 16,
            edgeeffectiveness = 0.4,

            avoidfeature   = false,
            avoidground   = false,
            rgbcolor       = { 0.9, 0.7, 0.3 },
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

??? example "`weapons/torpedo.lua`"

    ```lua
    -- WeaponDef торпеды подлодки (проект 10-naval-unit).
    -- TorpedoLauncher автоматически получает waterweapon = true (WeaponDef.cpp).
    return {
        torpedo = {
            name           = "Mini Torpedo",
            weapontype     = "TorpedoLauncher",
            turret         = true,

            range          = 380,
            reloadtime     = 8.0,
            weaponvelocity = 90,
            startvelocity  = 8,
            weaponacceleration = 2,
            turnrate       = 5000,
            tracks         = true,
            flighttime     = 25,

            burst          = 2,
            burstrate      = 0.5,

            damage         = { default = 220 },
            areaofeffect   = 12,

            submissile     = false,
            waterweapon    = true,
            firesubmersed  = true,

            rgbcolor       = { 0.4, 0.9, 1.0 },
        },
    }
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/naval_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/LuaRules/Gadgets/naval_demo.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/LuaRules/main.lua)
    - [`LuaUI/Widgets/naval_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/LuaUI/Widgets/naval_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/gamedata/movedefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/modinfo.lua)
    - [`objects3d/boat.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/objects3d/boat.s3o)
    - [`objects3d/sub.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/objects3d/sub.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/tools/generate_assets.py)
    - [`units/minisub.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/units/minisub.lua)
    - [`units/patrol_boat.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/units/patrol_boat.lua)
    - [`unittextures/naval.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/unittextures/naval.tga)
    - [`weapons/boat_cannon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/weapons/boat_cannon.lua)
    - [`weapons/no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/weapons/no_weapon.lua)
    - [`weapons/torpedo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/weapons/torpedo.lua)

<div class="lesson-nav" markdown>

[← 09-air-unit — воздушный юнит (гоншип)](09-air-unit.md){ .md-button }

[Далее: 11-factory — производственный завод →](11-factory.md){ .md-button .md-button--primary .lesson-next }

</div>
