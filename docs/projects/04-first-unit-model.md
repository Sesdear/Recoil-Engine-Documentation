<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 04-first-unit-model — юнит с процедурной S3O-моделью

**Каталог проекта:** [`examples/projects/04-first-unit-model/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/04-first-unit-model/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

## Назначение

Подробный пример юнита с собственной S3O-моделью из двух pieces, TGA-текстурой
и `collisionVolume`. Демонстрирует:

- бинарный формат S3O: заголовок (`radius`, `height`, `midpos`, `texture1`),
  дерево pieces (`base` -> `top` со смещением), вершины с позицией/нормалью/UV,
  индексы треугольников;
- UV-развёртку и семантику текстур S3O: `texture1` RGB = диффузный цвет,
  альфа = маска team color; `texture2` не задана (движок создаёт непрозрачную
  dummy-текстуру);
- проверку геометрии через `tools/s3o/s3o_tool.py`;
- `UnitDef` с `objectname`, `script`, `collisionVolume*` и getter'ами
  `UnitDefs[id].radius` / `.height` (они вычисляются по модели, а не задаются
  ключами `UnitDef`);
- логирование списка pieces через `Spring.GetUnitPieceMap` и размеров через
  `Spring.GetUnitRadius` / `Spring.GetUnitHeight`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`.
- Python 3 и репозиторий документации (для перегенерации ассетов; готовые
  файлы уже в проекте).
- `zip` или `7z` для `pack.sh`.

## Структура

```text
04-first-unit-model/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── units/
│   └── model_unit.lua                # UnitDef с objectname/script/collisionVolume
├── weapons/
│   └── no_weapon.lua                 # noweapon-заглушка
├── objects3d/
│   └── model_unit.s3o                # 2 pieces: base + top
├── unittextures/
│   └── model_unit.tga                # 64x64, RGB + alpha-маска team color
├── tools/
│   └── generate_assets.py            # генерация и валидация S3O/TGA
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── model_unit_spawn.lua      # спавн + лог pieces/radius/height
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── model_unit_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модель/текстура — собственные, генерируются скриптом
  `tools/generate_assets.py` (сторонние ассеты не используются).
- Генератор использует библиотеку `tools/s3o/s3o.py` из корня репозитория
  документации (writer/reader/validator формата Recoil 2026.11.11):

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/model_unit.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/model_unit.s3o
  ```

  Ожидаемая структура: pieces `base` (24 вершины, 36 индексов, offset 0) и
  `top` (48 вершин, 72 индекса, offset `(0, 10, 0)`), bounds
  `(-13, 0, -17)..(13, 26, 17)`, radius ≈ 25.04, height 26.0.
- Описание формата и ограничений S3O: [s3o-spec.md](../models/s3o-spec.md),
  [s3o-tools.md](../models/s3o-tools.md).

## Запуск и упаковка

```bash
cp -r examples/projects/04-first-unit-model /path/to/engine/games/04-first-unit-model.sdd

cd examples/projects/04-first-unit-model
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "First Unit Model Project 0.1.0" --map "<имя карты>"
```

Чат-команда `/modelunit` спавнит дополнительный `model_unit` возле старта.

## Как устроена модель

`tools/generate_assets.py` строит `S3OModel` через `tools/s3o/s3o.py`:

- `base` — коробка 26×10×34 элмо с центром на высоте 5 (низ на `y = 0`,
  origin модели на земле);
- `top` — дочерняя часть с локальными вершинами 14×14×18 (центр `y = 7`),
  смещение относительно родителя `(0, 10, 0)`, плюс маленькая антенна;
- в заголовке `radius = calc_draw_radius()`, `height = calc_draw_height()`,
  `midpos` — центр bounds; текстура `model_unit.tga` ищется движком в VFS или
  в `unittextures/` (`S3OTextureHandler.cpp`);
- нормали граней направлены наружу, индексы задают по два треугольника на
  грань (primitiveType 0 — triangles); UV каждой грани — весь диапазон
  `[0..1]`, поэтому на текстуре виден шахматный рисунок и полоса team color.

Альфа-канал `texture1` в Recoil — это **маска team color**, а не прозрачность:
шейдер смешивает `texColor1.rgb` с цветом команды по `texColor1.a`. Поэтому в
TGA альфа равна 255 только на полосе-акценте, а на остальной поверхности 0.
Вторая текстура (`texture2`) отвечает за self-illumination/reflectivity/opacity;
при её отсутствии движок подставляет чёрный dummy с альфой 1 (непрозрачный),
поэтому валидатор выдаёт информационное предупреждение `no_texture2`.

## Разбор `UnitDef`

`units/model_unit.lua`:

| Поле | Значение | Примечание |
|---|---|---|
| `objectname` | `model_unit.s3o` | путь относительно `objects3d/` |
| `script` | `none.lua` | без Lua Unit Script framework используется `NullUnitScript` |
| `health` | `420` | максимум здоровья; legacy-fallback — `maxDamage` |
| `collisionvolumetype` | `box` | тип объёма (`SolidObjectDef::ParseCollisionVolume`) |
| `collisionvolumescales` | `30 26 36` | размеры box в элмо |
| `collisionvolumeoffsets` | `0 13 0` | смещение центра box |
| `footprintx`/`footprintz` | `2`/`2` | footprint; `xsize = 4` |
| `explodeas`/`selfdestructas` | `noweapon` | заглушка оружия |

Важно: ключей `radius`/`height` в raw `UnitDef` **нет** — `UnitDefs[id].radius`
и `UnitDefs[id].height` в Lua являются getter'ами (`ModelRadius` /
`ModelHeight` в `LuaUnitDefs.cpp`), читающими загруженную модель. Размеры
модели задаются заголовком S3O (`radius`, `height`, `midpos`); если они
`<= 0.01`, `CS3OParser` вычисляет их по bounds. Также можно использовать
вложенную таблицу `collisionVolume = { type = "box", scales = ..., offsets = ... }`
(см. `SolidObjectDef.cpp`), но в проекте показан эквивалентный плоский вариант
`collisionVolumeType`/`Scales`/`Offsets`.

Гаджет `model_unit_spawn.lua` в `GameStart` спавнит юнит для каждой не-Gaia
команды и печатает в лог `Spring.GetUnitPieceMap(unitID)` (имена `base`, `top`
и их индексы), `Spring.GetUnitRadius`, `Spring.GetUnitHeight`.

## Ожидаемый результат

- В логе:
  `spawned model_unit unitID=... radius=25.04 height=26.00 pieces=[base=0, top=1]`.
- В мире: зелёно-серая двухъярусная модель с цветной полосой команды; при
  наведении/выделении используется `collisionVolume` 30×26×36.
- `/modelunit` добавляет ещё один юнит.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/04-first-unit-model.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Статически проверено**: синтаксис Lua (`luac -p`), поля `UnitDef` сверены с
  `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Objects/SolidObjectDef.cpp`,
  `rts/Sim/Units/UnitDef.h`, `rts/Lua/LuaUnitDefs.cpp`.
- **Модель проверена**: `python3 tools/generate_assets.py` выполнен; модель
  прочитана и провалидирована `tools/s3o/s3o.py` (`errors=0`, ожидаемое
  предупреждение `no_texture2`), UV/нормали/иерархия проверены в скрипте.
- **Упаковка проверена** (`./pack.sh sdz`, листинг корня архива); архив
  удалён после проверки.
- **Полный матч с реальной картой и рендерингом не проверялся**: визуальный рендер, ориентация UV и поведение
  collision volume в матче не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
python3 ../../../tools/s3o/s3o_tool.py validate objects3d/model_unit.s3o
./pack.sh sdz
7z l dist/04-first-unit-model.sdz | head -30
```

## Источники и связанные разделы

- [S3O — спецификация](../models/s3o-spec.md), [S3O-инструменты](../models/s3o-tools.md)
- [Справочник `UnitDefs`](../definitions/unitdefs/reference.md)
- [Юнит: что это и из чего состоит](../units/what-is-unit.md)
- [Коллизии и объёмы](../collision/volumes.md)
- [`rts/Rendering/Models/s3o.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/s3o.h), [`rts/Rendering/Models/S3OParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp), [`rts/Rendering/Textures/S3OTextureHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp)

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/model_unit_spawn.lua`"

    ```lua
    -- Synced-гаджет проекта 04-first-unit-model.
    -- Спавнит model_unit и выводит в лог pieces, radius/height из S3O-модели.

    function gadget:GetInfo()
        return {
            name    = "Model Unit Spawner",
            desc    = "Спавнит model_unit и печатает pieces/radius/height модели.",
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

    local LOG_TAG = "[04-first-unit-model]"
    local UNIT_NAME = "model_unit"
    local spawnCounter = 0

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

    local function ListPieces(unitID)
        local map = Spring.GetUnitPieceMap(unitID)
        if not map then
            return "?"
        end
        local names = {}
        for name, index in pairs(map) do
            names[#names + 1] = string.format("%s=%d", tostring(name), index)
        end
        table.sort(names)
        return table.concat(names, ", ")
    end

    local function SpawnUnit(teamID, offsetX)
        local x, _, z = Spring.GetTeamStartPosition(teamID)
        if not x or not z then
            x = Game.mapSizeX * 0.5
            z = Game.mapSizeZ * 0.5
        end
        x, z = SnapToGrid(x + (offsetX or 0), z)
        local y = Spring.GetGroundHeight(x, z)

        local unitID = Spring.CreateUnit(UNIT_NAME, x, y, z, 0, teamID, false, false)
        if not unitID then
            Spring.Echo(LOG_TAG, "failed to spawn", UNIT_NAME, "for team", teamID)
            return nil
        end

        local defID = Spring.GetUnitDefID(unitID)
        local radius = Spring.GetUnitRadius(unitID) or 0
        local height = Spring.GetUnitHeight(unitID) or 0
        Spring.Echo(string.format(
            "%s spawned %s unitID=%d defID=%s team=%d pos=(%.0f,%.0f,%.0f) radius=%.2f height=%.2f pieces=[%s]",
            LOG_TAG, UNIT_NAME, unitID, tostring(defID), teamID, x, y, z,
            radius, height, ListPieces(unitID)
        ))
        return unitID
    end

    local function OnChatSpawn(cmd, line, words, playerID)
        local teamID = FindTeamOfPlayer(playerID)
        if not teamID then
            Spring.SendMessageToPlayer(playerID, "Не найдена ваша команда")
            return true
        end
        spawnCounter = spawnCounter + 1
        SpawnUnit(teamID, 96 + (spawnCounter % 4) * 64)
        return true
    end

    local HELP = " — заспавнить model_unit возле стартовой позиции"

    function gadget:Initialize()
        gadgetHandler:AddChatAction("modelunit", OnChatSpawn, HELP)
        Script.AddActionFallback("modelunit ", HELP)
        Spring.Echo(LOG_TAG, "gadget initialized; chat action: /modelunit")
    end

    function gadget:GameStart()
        local spawned = 0
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= Spring.GetGaiaTeamID() then
                if SpawnUnit(teamID, 48) then
                    spawned = spawned + 1
                end
            end
        end
        Spring.Echo(string.format("%s GameStart: spawned %d unit(s)", LOG_TAG, spawned))
    end

    function gadget:Shutdown()
        gadgetHandler:RemoveChatAction("modelunit")
        Script.RemoveActionFallback("modelunit ")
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

??? example "`LuaUI/Widgets/model_unit_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 04-first-unit-model.

    function widget:GetInfo()
        return {
            name    = "Model Unit HUD",
            desc    = "Подсказка по модельному юниту и ресурсы команды.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    function widget:Initialize()
        Spring.Echo("[04-first-unit-model] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal = Spring.GetTeamResources(teamID, "metal") or 0
        local energy = Spring.GetTeamResources(teamID, "energy") or 0
        local seconds = Spring.GetGameSeconds() or 0

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text("First Unit Model Project  |  t = " .. math.floor(seconds) .. " s",
            viewSizeX * 0.5, 22, 17, "cs")

        gl.Color(0.75, 0.9, 1.0, 0.95)
        gl.Text(string.format("Metal: %d    Energy: %d", math.floor(metal), math.floor(energy)),
            viewSizeX * 0.5, 48, 14, "cs")

        gl.Color(0.85, 0.85, 0.85, 0.9)
        gl.Text("model_unit: S3O из двух pieces (base, top), TGA-текстура, collisionVolume box. /modelunit — ещё один.",
            viewSizeX * 0.5, 72, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[04-first-unit-model] HUD widget shutdown")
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
    -- Метаданные игры 'First Unit Model Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "First Unit Model Project",
        shortname   = "MODEL04",
        game        = "First Unit Model Project",
        shortgame   = "MODEL04",
        description = "UnitDef с процедурной моделью, текстурой и collisionVolume.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? example "`units/model_unit.lua`"

    ```lua
    -- UnitDef проекта 04-first-unit-model.
    -- Демонстрирует модель S3O из двух pieces (base + top), текстуру,
    -- collisionVolume и getter'ы radius/height, которые движок берёт из S3O.
    return {
        model_unit = {
            name        = "model_unit",
            humanname   = "Model Unit",
            description = "Демонстрационный юнит с процедурной S3O-моделью из двух pieces.",

            objectname  = "model_unit.s3o",
            script      = "none.lua",

            health      = 420,
            metalcost   = 70,
            energycost  = 30,
            buildtime   = 8,
            mass        = 70,

            sightdistance = 360,
            footprintx    = 2,
            footprintz    = 2,

            canmove     = false,
            canattack   = false,
            canguard    = false,
            canpatrol   = false,
            canrepeat   = false,
            reclaimable = false,
            repairable  = false,
            capturable  = false,

            -- Объём коллизии/выделения (elmo), центр по Y = 13.
            collisionvolumetype    = "box",
            collisionvolumescales  = "30 26 36",
            collisionvolumeoffsets = "0 13 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "model_demo",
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

    - [`LuaRules/Gadgets/model_unit_spawn.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/LuaRules/Gadgets/model_unit_spawn.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/LuaRules/main.lua)
    - [`LuaUI/Widgets/model_unit_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/LuaUI/Widgets/model_unit_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/gamedata/modrules.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/modinfo.lua)
    - [`objects3d/model_unit.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/objects3d/model_unit.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/tools/generate_assets.py)
    - [`units/model_unit.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/units/model_unit.lua)
    - [`unittextures/model_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/unittextures/model_unit.tga)
    - [`weapons/no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/weapons/no_weapon.lua)

<div class="lesson-nav" markdown>

[← 03-first-unit — первый юнит](03-first-unit.md){ .md-button }

[Далее: 05-first-weapon-unit — первый юнит с оружием →](05-first-weapon-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
