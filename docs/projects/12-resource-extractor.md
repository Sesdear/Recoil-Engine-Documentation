<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 12-resource-extractor — ресурсодобывающие объекты и генераторы

**Каталог проекта:** [`examples/projects/12-resource-extractor/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/12-resource-extractor/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

## Назначение

Демонстрирует нативную экономику Recoil на уровне `UnitDef`:

- `mex` — металлоэкстрактор: `extractsMetal = 0.001`, `activateWhenBuilt =
  true`, `energyUse = 3`, здание 2×2 с `yardMap = "oo oo"`;
- `solar` — солнечная панель: `energyMake = 12`, `energyStorage = 100`;
- `tidal` — приливный генератор: `tidalGenerator = 1` (зависит от
  `Game.tidal` карты);
- `wind_turbine` — ветровой генератор: `windGenerator = 10`,
  `energyStorage = 25` (зависит от ветра карты);
- гаджет находит клетку металл-карты с максимумом металла
  (`Spring.GetMetalMapSize`, `Spring.GetMetalAmount`,
  `Game.metalMapSquareSize`), спавнит здания и логирует
  `Spring.GetTeamResources`, `Spring.GetUnitMetalExtraction`;
- HUD показывает `metal`/`energy`: запас, вместимость, `income`, `expense`,
  `pull`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/` (желательно с металл-картой и ненулевыми `tidalStrength` /
  ветром; на карте без металла `mex` будет давать 0).
- Python 3 + репозиторий документации (для перегенерации моделей).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
12-resource-extractor/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── units/
│   ├── mex.lua                       # extractsMetal, energyUse, activateWhenBuilt
│   ├── solar.lua                     # energyMake, energyStorage
│   ├── tidal.lua                     # tidalGenerator
│   └── wind_turbine.lua              # windGenerator
├── weapons/
│   └── no_weapon.lua
├── objects3d/
│   ├── mex.s3o
│   ├── solar.s3o
│   ├── tidal.s3o
│   └── wind_turbine.s3o
├── unittextures/
│   └── economy.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── economy_demo.lua          # поиск металла, спавн, лог экономики
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── economy_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели/текстура генерируются `tools/generate_assets.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/mex.s3o
  ```

- Документация: [ресурсодобывающие здания](../units/unit-types-resource-extractors.md),
  [экономика](../economy/index.md), [ресурсы metal/energy](../economy/resources-metal-energy.md), [карты: mapinfo](../maps/mapinfo.md).

## Запуск и упаковка

```bash
cp -r examples/projects/12-resource-extractor /path/to/engine/games/12-resource-extractor.sdd

cd examples/projects/12-resource-extractor
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Resource Project 0.1.0" --map "<имя карты>"
```

## Как работает экономика

Проверено по `rts/Sim/Units/UnitDef.cpp` и `Unit.cpp` (`CUnit::SlowUpdate`):

| Поле `UnitDef` | Где используется | Формула/поведение |
|---|---|---|
| `energyMake` | `resourceMake.energy` | начисляется **безусловно** каждый slow-update: `resourceMake * 0.5` (slow-update = 15 кадров = 0.5 с при 30 FPS), т. е. фактически `energyMake` энергии/с |
| `metalMake` | `resourceMake.metal` | аналогично для металла |
| `makesMetal` | `makesResources.metal` | условная выработка: только если `activated` и оплачен `upkeep` (в проекте не используется) |
| `extractsMetal` | `CExtractorBuilding` | глубина добычи; `extractRange = mapInfo.extractorRadius * (extractsMetal > 0)` (по умолчанию `extractorRadius = 500` элмо); добыча идёт по клеткам металл-карты в радиусе и делится между перекрывающимися экстракторами |
| `energyUse` / `energyUpkeep` | `upkeep.energy` | условный расход при `activated` (`UseResources(positiveUpkeep * 0.5)`); у `mex` `energyUse = 3` |
| `windGenerator` | `CUnit::SlowUpdate` | `min(GetCurrentWindStrength(), windGenerator) * 0.5` при `activated` |
| `tidalGenerator` | `CUnit::SlowUpdate` | `tidalGenerator * (GetCurrentTidalStrength() * 0.5)` (в коде добавляется без проверки `activated`) |
| `energyStorage` / `metalStorage` | `storage` | прибавляется к хранилищу команды при завершении стройки (`FinishedBuilding`) |

`yardmap` для `footprintX = footprintZ = 2`: `xsize = zsize = 4`, низкое
разрешение — `(4/2) × (4/2) = 2 × 2 = 4` символа; строка `"oo oo"` (пробел
игнорируется) обозначает полностью занятую площадку (`o` = blocked).
`IsImmobileUnit()` требует отсутствия `canMove`/`speed` и `canFly`; пустой
`yardMap` не дал бы `IsBuildingUnit()`.

Особенности экстрактора:

- `UnitDef::IsExtractorUnit()` = `extractsMetal > 0 && extractRange > 0`;
- `CUnitHandler::NewUnit` создаёт `CExtractorBuilding` только для
  `IsBuildingUnit() && IsExtractorUnit()`;
- добыча появляется только если под экстрактором/в радиусе есть металл на
  металл-карте; `Spring.GetUnitMetalExtraction(unitID)` возвращает текущую
  `metalExtract` (обновляется при активации/пересчёте), `Spring.GetMetalAmount(x,z)`
  работает в координатах металл-карты (деленных на
  `Game.metalMapSquareSize`);
- при необходимости добычу можно переопределить через
  `Spring.SetUnitMetalExtraction(unitID, depth, range?)`.

Гаджет `economy_demo.lua`:

- для каждой не-Gaia команды выдаёт 500 metal / 500 energy и спавнит
  `solar`, `tidal`, `wind_turbine` со смещениями от старта;
- для первой команды ищет пик металл-карты: грубый проход с шагом 8 клеток
  через `Spring.GetMetalAmount`, затем уточнение ±8 клеток; мировые
  координаты = `cell * Game.metalMapSquareSize + cell/2`;
- если металла на карте нет — предупреждение и установка `mex` у старта;
- раз в 5 с логирует `metal`/`energy` (значение, storage, income, expense) и
  `mexExtraction`.

## Ожидаемый результат

- В логе: `spawned solar ...`, `spawned tidal ...`, `spawned wind_turbine ...`,
  `metal map peak: world=(...) amount=...`, `spawned mex ...`, затем статусы
  с ростом `energy` (солнце + прилив/ветер) и добычей металла (если `mex`
  стоит на металле).
- В HUD: запас и скорости metal/energy, а также `pull`/`expense`.
- Если карта без металла/приливов, часть дохода будет нулевой — это
  ожидаемо и видно в логе/`mexExtraction`.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/12-resource-extractor.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля
  `UnitDef` и формулы сверены с `UnitDef.cpp`, `Unit.cpp`,
  `ExtractorBuilding.cpp` (по исходникам и документации), API —
  с `inventory/lua-api.json`.
- **Модели проверены**: `generate_assets.py` + `s3o_tool.py`.
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: реальная добыча на металл-карте, влияние
  `Game.tidal`/ветра и размещение зданий не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/12-resource-extractor.sdz | head -30
```

## Источники и связанные разделы

- [Ресурсодобывающие здания и генераторы](../units/unit-types-resource-extractors.md)
- [Экономика](../economy/index.md), [ресурсы metal/energy](../economy/resources-metal-energy.md)
- [Карты: mapinfo (`extractorRadius`, `tidalStrength`, wind)](../maps/mapinfo.md)
- [Справочник `UnitDefs`](../definitions/unitdefs/reference.md)
- [`rts/Sim/Units/Unit.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp), [`rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp)

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/economy_demo.lua`"

    ```lua
    -- Synced-гаджет проекта 12-resource-extractor.
    -- Спавнит solar/tidal/wind_turbine у старта и mex на металл-карте,
    -- логирует добычу/выработку и ресурсы команд.

    function gadget:GetInfo()
        return {
            name    = "Economy Demo",
            desc    = "Спавнит генераторы и металлоэкстрактор, логирует экономику.",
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

    local LOG_TAG = "[12-resource-extractor]"
    local mexID = nil
    local firstTeam = nil

    local function SnapToGrid(x, z)
        return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
    end

    local function SpawnBuilding(unitName, x, z, teamID, offsetX)
        local sx, sz = SnapToGrid(x + (offsetX or 0), z)
        local y = Spring.GetGroundHeight(sx, sz)
        local id = Spring.CreateUnit(unitName, sx, y, sz, 0, teamID, false, true)
        if id then
            Spring.Echo(string.format("%s spawned %s unitID=%d team=%d pos=(%.0f,%.0f,%.0f)",
                LOG_TAG, unitName, id, teamID, sx, y, sz))
        else
            Spring.Echo(LOG_TAG, "failed to spawn", unitName, "team", teamID)
        end
        return id
    end

    -- Поиск клетки металл-карты с максимальным количеством металла.
    -- Координаты metal map дискретные (Game.metalMapSquareSize элмо на клетку).
    local function FindMetalSpot()
        local mx, mz = Spring.GetMetalMapSize()
        if not mx or not mz or mx <= 0 or mz <= 0 then
            return nil
        end
        local cell = Game.metalMapSquareSize or 16
        local step = 8
        local bestX, bestZ, bestAmount = nil, nil, 0

        local z = step
        while z < mz - step do
            local x = step
            while x < mx - step do
                local amount = Spring.GetMetalAmount(x, z) or 0
                if amount > bestAmount then
                    bestAmount = amount
                    bestX, bestZ = x, z
                end
                x = x + step
            end
            z = z + step
        end

        if not bestX or bestAmount <= 0 then
            return nil, nil, 0
        end

        -- Уточняем пик в окрестности найденной клетки.
        local bx, bz = bestX, bestZ
        local z0 = math.max(0, bz - step)
        local z1 = math.min(mz - 1, bz + step)
        local x0 = math.max(0, bx - step)
        local x1 = math.min(mx - 1, bx + step)
        for zz = z0, z1 do
            for xx = x0, x1 do
                local amount = Spring.GetMetalAmount(xx, zz) or 0
                if amount > bestAmount then
                    bestAmount = amount
                    bestX, bestZ = xx, zz
                end
            end
        end

        return bestX * cell + cell * 0.5, bestZ * cell + cell * 0.5, bestAmount
    end

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "economy gadget initialized")
    end

    function gadget:GameStart()
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= Spring.GetGaiaTeamID() then
                Spring.SetTeamResource(teamID, "metal", 500)
                Spring.SetTeamResource(teamID, "energy", 500)

                local x, _, z = Spring.GetTeamStartPosition(teamID)
                if not x or not z then
                    x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
                end

                SpawnBuilding("solar", x, z, teamID, 64)
                SpawnBuilding("tidal", x, z, teamID, 128)
                SpawnBuilding("wind_turbine", x, z, teamID, 192)

                if not firstTeam then
                    firstTeam = teamID
                    local mx, mz, amount = FindMetalSpot()
                    if mx then
                        Spring.Echo(string.format("%s metal map peak: world=(%.0f,%.0f) amount=%.2f",
                            LOG_TAG, mx, mz, amount))
                        mexID = SpawnBuilding("mex", mx, mz, teamID, 0)
                    else
                        Spring.Echo(LOG_TAG, "WARNING: металл-карта пуста, mex ставится у старта (добыча будет 0)")
                        mexID = SpawnBuilding("mex", x, z, teamID, 0)
                    end
                end
            end
        end
    end

    function gadget:GameFrame(frame)
        if frame % 150 ~= 0 then
            return
        end
        if not firstTeam then
            return
        end

        local metal, mStorage, mPull, mIncome, mExpense = Spring.GetTeamResources(firstTeam, "metal")
        local energy, eStorage, ePull, eIncome, eExpense = Spring.GetTeamResources(firstTeam, "energy")
        local extraction = mexID and Spring.GetUnitMetalExtraction(mexID) or 0
        Spring.Echo(string.format(
            "%s team=%d t=%.0fs metal=%.0f/%0.f in=%.1f out=%.1f | energy=%.0f/%0.f in=%.1f out=%.1f | mexExtraction=%.4f",
            LOG_TAG, firstTeam, Spring.GetGameSeconds() or 0,
            metal or 0, mStorage or 0, mIncome or 0, mExpense or 0,
            energy or 0, eStorage or 0, eIncome or 0, eExpense or 0,
            extraction or 0
        ))
    end

    function gadget:Shutdown()
        Spring.Echo(LOG_TAG, "economy gadget shutdown")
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

??? example "`LuaUI/Widgets/economy_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 12-resource-extractor.

    function widget:GetInfo()
        return {
            name    = "Economy HUD",
            desc    = "Показывает metal/energy: запас, доход, расход, вместимость.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    function widget:Initialize()
        Spring.Echo("[12-resource-extractor] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal, mStorage, mPull, mIncome, mExpense = Spring.GetTeamResources(teamID, "metal")
        local energy, eStorage, ePull, eIncome, eExpense = Spring.GetTeamResources(teamID, "energy")
        local seconds = Spring.GetGameSeconds() or 0

        local metalText = string.format("Metal: %.0f/%.0f  income %.1f/s  expense %.1f/s  pull %.1f/s",
            metal or 0, mStorage or 0, mIncome or 0, mExpense or 0, mPull or 0)
        local energyText = string.format("Energy: %.0f/%.0f  income %.1f/s  expense %.1f/s  pull %.1f/s",
            energy or 0, eStorage or 0, eIncome or 0, eExpense or 0, ePull or 0)

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text("Resource Project  |  t = " .. math.floor(seconds) .. " s", viewSizeX * 0.5, 22, 17, "cs")
        gl.Color(0.8, 0.9, 0.75, 0.95)
        gl.Text(metalText, viewSizeX * 0.5, 48, 13, "cs")
        gl.Color(0.75, 0.9, 1.0, 0.95)
        gl.Text(energyText, viewSizeX * 0.5, 68, 13, "cs")
        gl.Color(0.85, 0.85, 0.85, 0.85)
        gl.Text("solar: energyMake; tidal: tidalGenerator*Game.tidal; wind: windGenerator; mex: extractsMetal на металл-карте.",
            viewSizeX * 0.5, 92, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[12-resource-extractor] HUD widget shutdown")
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
    -- Метаданные игры 'Resource Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "Resource Project",
        shortname   = "RES12",
        game        = "Resource Project",
        shortgame   = "RES12",
        description = "Металлоэкстрактор, солнечная, приливная и ветровая генерация.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? example "`units/mex.lua`"

    ```lua
    -- Металлоэкстрактор (проект 12-resource-extractor).
    -- extractsMetal > 0 + непустой yardmap => IsExtractorUnit() и IsBuildingUnit().
    -- Добыча считается по металл-карте в радиусе mapinfo.extractorRadius (500 по умолчанию).
    return {
        mex = {
            name        = "mex",
            humanname   = "Metal Extractor",
            description = "Добывает металл из металл-карты (extractsMetal = 0.001).",

            objectname  = "mex.s3o",
            script      = "none.lua",

            health    = 500,
            metalcost = 60,
            energycost = 20,
            buildtime = 8,
            mass      = 500,

            sightdistance = 300,
            footprintx    = 2,
            footprintz    = 2,
            yardmap       = "oo oo",

            canmove   = false,
            canattack = false,

            extractsmetal    = 0.001,
            energyuse        = 3, -- условный расход энергии при activated
            activatewhenbuilt = true,
            onoffable        = true,

            collisionvolumetype    = "box",
            collisionvolumescales  = "18 22 18",
            collisionvolumeoffsets = "0 11 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "metal_extractor",
            },
        },
    }
    ```

??? example "`units/solar.lua`"

    ```lua
    -- Солнечная электростанция (проект 12-resource-extractor).
    -- energyMake начисляется безусловно в CUnit::SlowUpdate (Unit.cpp).
    return {
        solar = {
            name        = "solar",
            humanname   = "Solar Panel",
            description = "Даёт +12 энергии/с и +100 к хранилищу энергии.",

            objectname  = "solar.s3o",
            script      = "none.lua",

            health    = 400,
            metalcost = 80,
            energycost = 0,
            buildtime = 10,
            mass      = 400,

            sightdistance = 260,
            footprintx    = 2,
            footprintz    = 2,
            yardmap       = "oo oo",

            canmove   = false,
            canattack = false,

            energymake    = 12,
            energystorage = 100,

            collisionvolumetype    = "box",
            collisionvolumescales  = "26 12 26",
            collisionvolumeoffsets = "0 6 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "energy_generator",
            },
        },
    }
    ```

??? example "`units/tidal.lua`"

    ```lua
    -- Приливный генератор (проект 12-resource-extractor).
    -- tidalGenerator умножается на текущую силу приливов карты (Game.tidal):
    -- envResHandler.GetCurrentTidalStrength() * 0.5 за slow-update (Unit.cpp).
    return {
        tidal = {
            name        = "tidal",
            humanname   = "Tidal Generator",
            description = "Выработка энергии зависит от tidalStrength карты.",

            objectname  = "tidal.s3o",
            script      = "none.lua",

            health    = 450,
            metalcost = 70,
            energycost = 30,
            buildtime = 10,
            mass      = 450,

            sightdistance = 260,
            footprintx    = 2,
            footprintz    = 2,
            yardmap       = "oo oo",

            canmove   = false,
            canattack = false,

            tidalgenerator    = 1,
            activatewhenbuilt = true,
            onoffable         = true,

            collisionvolumetype    = "box",
            collisionvolumescales  = "18 18 18",
            collisionvolumeoffsets = "0 9 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "tidal_generator",
            },
        },
    }
    ```

??? example "`units/wind_turbine.lua`"

    ```lua
    -- Ветровой генератор (проект 12-resource-extractor).
    -- windGenerator ограничивает текущую выработку от ветра карты:
    -- min(GetCurrentWindStrength(), windGenerator) * 0.5 за slow-update (Unit.cpp).
    return {
        wind_turbine = {
            name        = "wind_turbine",
            humanname   = "Wind Turbine",
            description = "Выработка энергии зависит от ветра карты (до +10 энергии/с).",

            objectname  = "wind_turbine.s3o",
            script      = "none.lua",

            health    = 350,
            metalcost = 60,
            energycost = 10,
            buildtime = 8,
            mass      = 350,

            sightdistance = 260,
            footprintx    = 2,
            footprintz    = 2,
            yardmap       = "oo oo",

            canmove   = false,
            canattack = false,

            windgenerator     = 10,
            activatewhenbuilt = true,
            onoffable         = true,
            energystorage     = 25,

            collisionvolumetype    = "box",
            collisionvolumescales  = "10 40 10",
            collisionvolumeoffsets = "0 20 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "wind_generator",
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

    - [`LuaRules/Gadgets/economy_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/LuaRules/Gadgets/economy_demo.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/LuaRules/main.lua)
    - [`LuaUI/Widgets/economy_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/LuaUI/Widgets/economy_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/gamedata/modrules.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/modinfo.lua)
    - [`objects3d/mex.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/objects3d/mex.s3o)
    - [`objects3d/solar.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/objects3d/solar.s3o)
    - [`objects3d/tidal.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/objects3d/tidal.s3o)
    - [`objects3d/wind_turbine.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/objects3d/wind_turbine.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/tools/generate_assets.py)
    - [`units/mex.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/units/mex.lua)
    - [`units/solar.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/units/solar.lua)
    - [`units/tidal.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/units/tidal.lua)
    - [`units/wind_turbine.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/units/wind_turbine.lua)
    - [`unittextures/economy.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/unittextures/economy.tga)
    - [`weapons/no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/weapons/no_weapon.lua)

<div class="lesson-nav" markdown>

[← 11-factory — производственный завод](11-factory.md){ .md-button }

[Далее: 13-custom-economy — пользовательская экономика (Research Points) →](13-custom-economy.md){ .md-button .md-button--primary .lesson-next }

</div>
