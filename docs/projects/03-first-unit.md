<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 03-first-unit — первый юнит

**Каталог проекта:** [`examples/projects/03-first-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/03-first-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

## Назначение

Знакомит с минимальным `UnitDef` и спавном юнита из synced-гаджета.
Демонстрирует:

- размещение raw `UnitDef` в `units/*.lua` (загружается basecontent
  `gamedata/unitdefs.lua` через `VFS.DirList('units/', '*.lua')`);
- обязательность поля `objectname` и файла модели в `objects3d/` — без них
  basecontent удаляет определение юнита;
- процедурную S3O-модель из одного куба и TGA-текстуру;
- спавн через `Spring.CreateUnit`, чтение `Spring.GetUnitDefID`,
  `Spring.GetUnitHealth`, `Spring.GetUnitRadius`, `Spring.GetUnitHeight`;
- чат-команду `/firstunit`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`.
- Python 3 (только для перегенерации ассетов; готовые `.s3o`/`.tga` уже лежат
  в проекте). Для перегенерации нужен репозиторий документации с
  `tools/s3o/s3o.py`.
- `zip` или `7z` для `pack.sh`.

## Структура

```text
03-first-unit/
├── modinfo.lua                       # имя игры и modtype = 1
├── pack.sh                           # упаковка .sdz/.sd7 (генератор — если моделей нет)
├── gamedata/
│   └── modrules.lua
├── units/
│   └── first_unit.lua                # return { first_unit = { ... } }
├── weapons/
│   └── no_weapon.lua                 # заглушка noweapon для explodeAs/selfDestructAs
├── objects3d/
│   └── first_unit.s3o                # сгенерированная модель (1 piece, куб 16x24x16)
├── unittextures/
│   └── first_unit.tga                # 64x64 TGA (RGB + маска team color в A)
├── tools/
│   └── generate_assets.py            # процедурный генератор S3O/TGA через tools/s3o/s3o.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── first_unit_spawn.lua      # спавн при GameStart + чат-команда /firstunit
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── first_unit_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модель и текстура — собственные, генерируются `tools/generate_assets.py`
  (лицензия проекта — GPL-3.0-or-later; сторонние ассеты не используются).
  Формат S3O соответствует `rts/Rendering/Models/s3o.h` и
  `S3OParser.cpp`; TGA — несжатый 32-битный BGRA с origin сверху-слева.
- Перегенерация (из каталога проекта):

  ```bash
  python3 tools/generate_assets.py
  ```

  Скрипт импортирует `tools/s3o/s3o.py` из корня репозитория документации,
  записывает `objects3d/first_unit.s3o`, `unittextures/first_unit.tga` и
  валидирует модель (`s3o.validate_s3o`).
- Проверка геометрии/модели:

  ```bash
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/first_unit.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/first_unit.s3o
  ```

  Ожидается 1 piece `base`, 24 вершины, 36 индексов, bounds
  `(-8, 0, -8)..(8, 24, 8)`, radius ≈ 16.49, height 24. Предупреждение
  `no_texture2` ожидаемо: вторая текстура не задана, движок подставит
  непрозрачную dummy-текстуру.

## Запуск и упаковка

```bash
cp -r examples/projects/03-first-unit /path/to/engine/games/03-first-unit.sdd

cd examples/projects/03-first-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "First Unit Project 0.1.0" --map "<имя карты>"
```

В игре: юнит `First Unit` появится возле стартовой позиции; `/firstunit`
спавнит ещё один для вашей команды.

## Разбор `UnitDef` и реализации

`units/first_unit.lua` возвращает таблицу `{ first_unit = unitDef }`.
Ключи читаются `LuaParser` без учёта регистра (все ключи вложенных таблиц
приводятся к нижнему регистру), значения `weapontype` — регистрозависимы.
Основные поля (сверено с `rts/Sim/Units/UnitDef.cpp`):

| Поле | Значение | Комментарий |
|---|---|---|
| `name` | `first_unit` | внутреннее имя; ключ таблицы `UnitDefNames` |
| `humanname` | `First Unit` | отображаемое имя |
| `objectname` | `first_unit.s3o` | файл в `objects3d/`; **обязателен** в basecontent `unitdefs.lua` |
| `script` | `none.lua` | `UnitDef::scriptName = "scripts/none.lua"`; без Lua-фреймворка и `.cob` используется `NullUnitScript` |
| `health` | `300` | современное имя; legacy-fallback — `maxDamage` |
| `metalcost` / `energycost` | `40` / `0` | современные имена (`buildCostMetal`/`buildCostEnergy` — fallback) |
| `buildtime` | `5` | должно быть `> 0` |
| `sightdistance` | `320` | радиус обзора (`losRadius`) |
| `footprintx`/`footprintz` | `1`/`1` | footprint здания/юнита (внутри `xsize = footprint * 2`) |
| `canmove` | `false` | `RequireMoveDef()` = `canMove && speed > 0 && !canFly`; MoveDef не нужен |
| `canattack` | `false` | юнит без оружия |
| `collisionvolumetype` | `box` | объём коллизии/выделения |
| `collisionvolumescales` | `18 26 18` | размеры box в элмо |
| `collisionvolumeoffsets` | `0 13 0` | центр box по высоте |
| `explodeas`/`selfdestructas` | `noweapon` | заглушка из `weapons/no_weapon.lua`, чтобы не было ошибки об отсутствии `NOWEAPON` |

Почему нужна модель: `cont/base/springcontent/gamedata/unitdefs.lua` после
загрузки `units/*.lua` проверяет `objectname` и наличие файла
`objects3d/<objectname>` (`.s3o`/`.3do`); без модели def удаляется с ошибкой
в лог. Поэтому «юнит без модели» в стандартной схеме невозможен — в проекте
используется минимальный процедурный куб.

Гаджет `LuaRules/Gadgets/first_unit_spawn.lua`:

- в `Initialize` регистрирует `gadgetHandler:AddChatAction("firstunit", ...)`
  и `Script.AddActionFallback("firstunit ", ...)` (нужен, чтобы движок
  передавал команду `/firstunit` в synced-обработчик);
- в `GameStart` для каждой не-Gaia команды берёт `Spring.GetTeamStartPosition`
  (fallback — центр карты), привязывает к сетке 16 элмо, вычисляет
  `Spring.GetGroundHeight` и вызывает
  `Spring.CreateUnit("first_unit", x, y, z, 0, teamID, false, false)`;
- логирует `unitID`, `defID`, здоровье, радиус и высоту.

HUD `first_unit_hud.lua` показывает время, ресурсы и подсказку.

## Ожидаемый результат

- В логе: `[03-first-unit] gadget initialized; chat action: /firstunit`,
  `spawned first_unit unitID=... health=300/300 radius=... height=24.0`,
  `GameStart: spawned N unit(s)`.
- В мире: неподвижные пилоны `First Unit` цвета команды; выбор юнита
  показывает его имя/здоровье стандартным UI движка (если есть).
- `/firstunit` добавляет ещё один юнит рядом со стартом.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/03-first-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4; код совместим
  с Lua 5.1), поля `UnitDef` — с `rts/Sim/Units/UnitDef.cpp` и
  `inventory/unitdefs.json`, API гаджета — с `inventory/lua-api.json`.
- **Ассеты проверены**: `tools/generate_assets.py` выполнен, модель
  провалидирована `tools/s3o/s3o.py` (`errors=0`, одно ожидаемое
  предупреждение `no_texture2`).
- **Упаковка проверена** (`./pack.sh sdz`, листинг архива); тестовый архив
  удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактический спавн и отображение не проверены
  (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
python3 ../../../tools/s3o/s3o_tool.py validate objects3d/first_unit.s3o
./pack.sh sdz
7z l dist/03-first-unit.sdz | head -30
```

## Источники и связанные разделы

- [Unit Types Basics (движок)](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/unit-types-basics.md)
- [Справочник `UnitDefs`](../definitions/unitdefs/reference.md)
- [Что такое юнит](../units/what-is-unit.md), [жизненный цикл](../units/lifecycle.md)
- [S3O — спецификация](../models/s3o-spec.md), [S3O-инструменты](../models/s3o-tools.md)
- [Структура каталогов](../project-structure/directory-layout.md)
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp), [`cont/base/springcontent/gamedata/unitdefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua)

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/first_unit_spawn.lua`"

    ```lua
    -- Synced-гаджет проекта 03-first-unit.
    -- Спавнит first_unit возле стартовой позиции каждой не-Gaia команды
    -- и регистрирует чат-команду /firstunit для дополнительного спавна.

    function gadget:GetInfo()
        return {
            name    = "First Unit Spawner",
            desc    = "Спавнит first_unit у стартовых позиций и по команде /firstunit.",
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

    local LOG_TAG = "[03-first-unit]"
    local UNIT_NAME = "first_unit"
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
        local health, maxHealth = Spring.GetUnitHealth(unitID)
        local radius = Spring.GetUnitRadius(unitID)
        local height = Spring.GetUnitHeight(unitID)
        Spring.Echo(string.format(
            "%s spawned %s unitID=%d defID=%s team=%d pos=(%.0f,%.0f,%.0f) health=%.0f/%.0f radius=%.1f height=%.1f",
            LOG_TAG, UNIT_NAME, unitID, tostring(defID), teamID, x, y, z,
            health or 0, maxHealth or 0, radius or 0, height or 0
        ))
        return unitID
    end

    local function OnChatSpawn(cmd, line, words, playerID)
        local teamID = FindTeamOfPlayer(playerID)
        if not teamID then
            Spring.SendMessageToPlayer(playerID, "Не найдена ваша команда для спавна " .. UNIT_NAME)
            return true
        end
        spawnCounter = spawnCounter + 1
        SpawnUnit(teamID, 64 + (spawnCounter % 5) * 32)
        return true
    end

    local HELP = " — заспавнить ещё один first_unit возле стартовой позиции"

    function gadget:Initialize()
        gadgetHandler:AddChatAction("firstunit", OnChatSpawn, HELP)
        Script.AddActionFallback("firstunit ", HELP)
        Spring.Echo(LOG_TAG, "gadget initialized; chat action: /firstunit")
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
        gadgetHandler:RemoveChatAction("firstunit")
        Script.RemoveActionFallback("firstunit ")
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

??? example "`LuaUI/Widgets/first_unit_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 03-first-unit.

    function widget:GetInfo()
        return {
            name    = "First Unit HUD",
            desc    = "Подсказка по первому юниту и ресурсы команды.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    function widget:Initialize()
        Spring.Echo("[03-first-unit] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal = Spring.GetTeamResources(teamID, "metal") or 0
        local energy = Spring.GetTeamResources(teamID, "energy") or 0
        local seconds = Spring.GetGameSeconds() or 0

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text("First Unit Project  |  t = " .. math.floor(seconds) .. " s", viewSizeX * 0.5, 22, 17, "cs")

        gl.Color(0.75, 0.9, 1.0, 0.95)
        gl.Text(string.format("Metal: %d    Energy: %d", math.floor(metal), math.floor(energy)),
            viewSizeX * 0.5, 48, 14, "cs")

        gl.Color(0.85, 0.85, 0.85, 0.9)
        gl.Text("Юнит first_unit заспавнен у старта. /firstunit — заспавнить ещё один.",
            viewSizeX * 0.5, 72, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[03-first-unit] HUD widget shutdown")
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
    -- Метаданные игры 'First Unit Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "First Unit Project",
        shortname   = "UNIT03",
        game        = "First Unit Project",
        shortgame   = "UNIT03",
        description = "Первый UnitDef, процедурная S3O-модель и спавн юнита.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? example "`units/first_unit.lua`"

    ```lua
    -- Первый UnitDef проекта 03-first-unit.
    -- Файл загружается basecontent: gamedata/defs.lua -> gamedata/unitdefs.lua
    -- -> VFS.DirList('units/', '*.lua'). Файл обязан вернуть таблицу { [name] = unitDef }.
    -- Модель обязательна: basecontent's unitdefs.lua удаляет def, если objectname
    -- отсутствует или файл objects3d/<objectname> не найден.
    return {
        first_unit = {
            name        = "first_unit",
            humanname   = "First Unit",
            description = "Первый статичный юнит: куб-пилон без движения и оружия.",

            objectname  = "first_unit.s3o",
            script      = "none.lua", -- .lua без Lua Unit Script framework => NullUnitScript

            health      = 300,
            metalcost   = 40,
            energycost  = 0,
            buildtime   = 5,
            mass        = 40,

            sightdistance = 320,
            footprintx    = 1,
            footprintz    = 1,

            canmove    = false,
            canattack  = false,
            canguard   = false,
            canpatrol  = false,
            canrepeat  = false,
            reclaimable = false,
            repairable  = false,
            capturable  = false,

            collisionvolumetype   = "box",
            collisionvolumescales = "18 26 18",
            collisionvolumeoffsets = "0 13 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "tutorial_unit",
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

    - [`LuaRules/Gadgets/first_unit_spawn.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/LuaRules/Gadgets/first_unit_spawn.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/LuaRules/main.lua)
    - [`LuaUI/Widgets/first_unit_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/LuaUI/Widgets/first_unit_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/gamedata/modrules.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/modinfo.lua)
    - [`objects3d/first_unit.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/objects3d/first_unit.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/tools/generate_assets.py)
    - [`units/first_unit.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/units/first_unit.lua)
    - [`unittextures/first_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/unittextures/first_unit.tga)
    - [`weapons/no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/weapons/no_weapon.lua)

<div class="lesson-nav" markdown>

[← 02-minimal-game — минимальный игровой проект](02-minimal-game.md){ .md-button }

[Далее: 04-first-unit-model — юнит с процедурной S3O-моделью →](04-first-unit-model.md){ .md-button .md-button--primary .lesson-next }

</div>
