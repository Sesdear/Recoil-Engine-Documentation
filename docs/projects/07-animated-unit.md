<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 07-animated-unit — анимированный объект

**Каталог проекта:** [`examples/projects/07-animated-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/07-animated-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

## Назначение

Учебный пример анимации в Lua Unit Script: статичный маяк
`animated_beacon` с вращающимся ротором (`Spin`/`StopSpin`) и качающейся
стрелой (`Move`, `Turn`, `WaitForMove`, `WaitForTurn`, `StartThread`,
`Sleep`). Показывает:

- как связать pieces модели (`base`, `rotor`, `arm`, `tip`) со скриптом;
- как `Create()` запускает фоновый поток и непрерывное вращение;
- почему `WaitForMove`/`WaitForTurn`/`Sleep` можно вызывать только внутри
  потока (framework создаёт поток для `Create` и для `StartThread`);
- события `Create`, `Activate`, `Deactivate`, `Killed`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`.
- Python 3 + репозиторий документации (для перегенерации модели).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
07-animated-unit/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── units/
│   └── animated_beacon.lua           # статичный юнит, script = "animated_beacon.lua"
├── weapons/
│   └── no_weapon.lua
├── scripts/
│   └── animated_beacon.lua           # Spin + цикл Move/Turn/Wait/Sleep
├── objects3d/
│   └── animated_beacon.s3o           # base -> rotor, arm -> tip
├── unittextures/
│   └── animated_beacon.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       ├── unit_script.lua           # обёртка Lua Unit Script framework
│       └── animated_demo.lua         # спавн + /spawnbeacon
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── animated_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модель `animated_beacon.s3o` и текстура генерируются
  `tools/generate_assets.py` через `tools/s3o/s3o.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/animated_beacon.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/animated_beacon.s3o
  ```

  Pieces: `base` (куб 20×8×20), `rotor` (смещение `(0,8,0)`), `arm` (смещение
  `(0,8,0)`, геометрия вдоль `+X` от pivot), `tip` (смещение `(22,0,0)`
  относительно `arm`). Все части — rigid pieces; S3O не хранит скелет/скиннинг.

## Запуск и упаковка

```bash
cp -r examples/projects/07-animated-unit /path/to/engine/games/07-animated-unit.sdd

cd examples/projects/07-animated-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Animated Unit Project 0.1.0" --map "<имя карты>"
```

## Разбор скрипта

`scripts/animated_beacon.lua` (Lua Unit Script framework):

- В начале файла `piece("base")`, `piece("rotor")`, `piece("arm")`,
  `piece("tip")` получают 1-based индексы частей. Отсутствие piece в модели
  вызывает ошибку `piece not found` при `UnitCreated`.
- `script.Create()` вызывается фреймворком в отдельном потоке (движок сам
  `Create` для Lua-скрипта не вызывает). В нём:
  - `Spin(rotor, y_axis, math.rad(90))` — непрерывное вращение ротора
    (скорость в рад/с);
  - `StartThread(AnimateArm)` — запуск корутины с бесконечным циклом.
- `AnimateArm()`:
  1. `Move(arm, y_axis, 5, 1.0)` + `WaitForMove(arm, y_axis)` — подъём стрелы
     на 5 элмо и ожидание завершения;
  2. `Turn(arm, y_axis, math.rad(45), 1.5)` + `WaitForTurn(arm, y_axis)` —
     поворот на 45° вокруг Y;
  3. `Turn(tip, x_axis, math.rad(35), 2.0)` + `WaitForTurn(tip, x_axis)` —
     наклон наконечника вокруг X;
  4. обратные движения в исходное положение и `Sleep(300)`.
- `Activate()` / `Deactivate()` показывают управление вращением
  (`Spin`/`StopSpin`); для юнита без `activatewhenbuilt`/`onoffable` они
  могут не вызываться движком, поэтому основная анимация запускается из
  `Create`.
- `Killed()` возвращает `-1` — framework сам вызывает
  `Spring.UnitScript.SetDeathScriptFinished(-1)`.

События `AimWeapon`/`FireWeapon` (и `QueryWeapon`/`AimFromWeapon`) показаны в
проекте `06-tank-rotating-turret`; полный список call-in'ов — в
[events-callins.md](../animations/events-callins.md) и
[unit-script-callins.md](../lua-api/call-ins/unit-script-callins.md).

Ограничение Lua 5.1/фреймворка: `WaitForMove`, `WaitForTurn`, `Sleep`
используют `coroutine.yield`. Внутри `Create` и потоков `StartThread` это
корректно; если вызывать их напрямую из synced-гаджета или из call-in'а,
который не обёрнут в поток (`StartMoving`, `StopMoving` и т. п.), движок
выдаст ошибку `attempt to yield` / `not in a thread`.

## Ожидаемый результат

- В логе: загрузка framework и `scripts/animated_beacon.lua`, спавн
  `animated_beacon` для каждой не-Gaia команды.
- В мире: ротор непрерывно вращается; стрела периодически поднимается,
  поворачивается на 45°, наконечник наклоняется и возвращается обратно.
- `/spawnbeacon` добавляет ещё один маяк для команды игрока.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/07-animated-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4; синтаксис
  Lua 5.1-совместимый), имена call-in'ов и API `Spring.UnitScript` сверены с
  `LuaScriptNames.cpp`, `LuaUnitScript.cpp`, `unit_script.lua`,
  `unit_script_header.lua`, `inventory/lua-api.json`.
- **Модель проверена**: сгенерирована и провалидирована (`s3o_tool.py`),
  pieces и смещения проверены.
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактическая анимация и синхронизация потоков
  не проверялись (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/07-animated-unit.sdz | head -30
```

## Источники и связанные разделы

- [Lua Unit Scripts](../animations/lua-unit-scripts.md), [корутины](../lua/coroutines.md)
- [`Spring.UnitScript`](../lua-api/namespaces/spring-unitscript.md)
- [S3O — спецификация](../models/s3o-spec.md) (S3O не поддерживает скелетную анимацию)
- [Возможности и ограничения](../introduction/capabilities-and-limitations.md)
- [`cont/base/springcontent/gamedata/unit_script_header.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua), [`rts/Sim/Units/Scripts/LuaScriptNames.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.cpp)

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/animated_demo.lua`"

    ```lua
    -- Synced-гаджет проекта 07-animated-unit.
    -- Спавнит animated_beacon у стартовой позиции каждой команды.

    function gadget:GetInfo()
        return {
            name    = "Animated Beacon Demo",
            desc    = "Спавнит animated_beacon с Lua-анимацией и командой /spawnbeacon.",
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

    local LOG_TAG = "[07-animated-unit]"
    local UNIT_NAME = "animated_beacon"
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

    local function SpawnBeacon(teamID, offsetX)
        local x, _, z = Spring.GetTeamStartPosition(teamID)
        if not x or not z then
            x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
        end
        x, z = SnapToGrid(x + (offsetX or 0), z)
        local y = Spring.GetGroundHeight(x, z)
        local id = Spring.CreateUnit(UNIT_NAME, x, y, z, 0, teamID, false, false)
        if id then
            Spring.Echo(string.format("%s spawned %s unitID=%d team=%d at (%.0f,%.0f,%.0f)",
                LOG_TAG, UNIT_NAME, id, teamID, x, y, z))
        else
            Spring.Echo(LOG_TAG, "failed to spawn", UNIT_NAME, "for team", teamID)
        end
        return id
    end

    local function OnChatSpawn(cmd, line, words, playerID)
        local teamID = FindTeamOfPlayer(playerID)
        if not teamID then
            Spring.SendMessageToPlayer(playerID, "Не найдена ваша команда")
            return true
        end
        spawnCounter = spawnCounter + 1
        SpawnBeacon(teamID, 96 + (spawnCounter % 4) * 64)
        return true
    end

    local HELP = " — заспавнить animated_beacon возле старта"

    function gadget:Initialize()
        gadgetHandler:AddChatAction("spawnbeacon", OnChatSpawn, HELP)
        Script.AddActionFallback("spawnbeacon ", HELP)
        Spring.Echo(LOG_TAG, "gadget initialized; chat action: /spawnbeacon")
    end

    function gadget:GameStart()
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= Spring.GetGaiaTeamID() then
                SpawnBeacon(teamID, 64)
            end
        end
    end

    function gadget:Shutdown()
        gadgetHandler:RemoveChatAction("spawnbeacon")
        Script.RemoveActionFallback("spawnbeacon ")
        Spring.Echo(LOG_TAG, "gadget shutdown")
    end
    ```

??? example "`LuaRules/Gadgets/unit_script.lua`"

    ```lua
    -- Загрузчик штатного Lua Unit Script framework из basecontent.
    -- UNITSCRIPT_DIR — каталог, в котором framework ищет scripts/*.lua.
    -- Эквивалент обёртки из RecoilExampleMod: include("luagadgets/gadgets/unit_script.lua").
    UNITSCRIPT_DIR = "scripts/"
    return VFS.Include("luagadgets/gadgets/unit_script.lua", gadget, VFS.BASE)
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

??? example "`LuaUI/Widgets/animated_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 07-animated-unit.

    function widget:GetInfo()
        return {
            name    = "Animated Unit HUD",
            desc    = "Подсказка по анимации Lua Unit Script.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    function widget:Initialize()
        Spring.Echo("[07-animated-unit] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal = Spring.GetTeamResources(teamID, "metal") or 0
        local energy = Spring.GetTeamResources(teamID, "energy") or 0
        local seconds = Spring.GetGameSeconds() or 0

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text("Animated Unit Project  |  t = " .. math.floor(seconds) .. " s",
            viewSizeX * 0.5, 22, 17, "cs")
        gl.Color(0.75, 0.9, 1.0, 0.95)
        gl.Text(string.format("Metal: %d    Energy: %d", math.floor(metal), math.floor(energy)),
            viewSizeX * 0.5, 48, 14, "cs")
        gl.Color(0.85, 0.85, 0.85, 0.9)
        gl.Text("animated_beacon: Spin(rotor) + цикл Move/Turn/WaitFor*. /spawnbeacon — ещё один.",
            viewSizeX * 0.5, 72, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[07-animated-unit] HUD widget shutdown")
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
    -- Метаданные игры 'Animated Unit Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "Animated Unit Project",
        shortname   = "ANIM07",
        game        = "Animated Unit Project",
        shortgame   = "ANIM07",
        description = "Анимированный объект на Lua Unit Script.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? example "`scripts/animated_beacon.lua`"

    ```lua
    -- Lua Unit Script анимированного маяка (проект 07-animated-unit).
    -- Демонстрирует: piece(), Create(), Spin, StartThread, Move/WaitForMove,
    -- Turn/WaitForTurn, Sleep, x_axis/y_axis.
    -- ВАЖНО: WaitForMove/WaitForTurn/Sleep можно вызывать только внутри потока
    -- (Create() framework уже запускает в потоке; StartThread создаёт новый).

    local base = piece("base")
    local rotor = piece("rotor")
    local arm = piece("arm")
    local tip = piece("tip")

    local ROTOR_SPEED = math.rad(90) -- 90 градусов/с вокруг Y
    local ARM_MOVE_SPEED = 1.0       -- элмо/с
    local ARM_TURN_SPEED = 1.5       -- рад/с
    local TIP_TURN_SPEED = 2.0
    local SWING_ANGLE = math.rad(45)
    local TIP_ANGLE = math.rad(35)
    local ARM_LIFT = 5.0

    local function AnimateArm()
        while true do
            -- Поднять стрелу, повернуть вокруг Y и наклонить наконечник.
            Move(arm, y_axis, ARM_LIFT, ARM_MOVE_SPEED)
            WaitForMove(arm, y_axis)

            Turn(arm, y_axis, SWING_ANGLE, ARM_TURN_SPEED)
            WaitForTurn(arm, y_axis)

            Turn(tip, x_axis, TIP_ANGLE, TIP_TURN_SPEED)
            WaitForTurn(tip, x_axis)

            -- Вернуть всё в исходное положение.
            Move(arm, y_axis, 0, ARM_MOVE_SPEED)
            WaitForMove(arm, y_axis)

            Turn(arm, y_axis, 0, ARM_TURN_SPEED)
            WaitForTurn(arm, y_axis)

            Turn(tip, x_axis, 0, TIP_TURN_SPEED)
            WaitForTurn(tip, x_axis)

            Sleep(300)
        end
    end

    function script.Create()
        -- Непрерывное вращение ротора.
        Spin(rotor, y_axis, ROTOR_SPEED)
        -- Поток с последовательностью Move/Turn/Wait.
        StartThread(AnimateArm)
    end

    function script.Activate()
        Spin(rotor, y_axis, ROTOR_SPEED)
    end

    function script.Deactivate()
        StopSpin(rotor, y_axis, 5.0)
    end

    function script.Killed(recentDamage, maxHealth)
        -- Обязательный для framework возврат уровня обломка; -1 = без обломка.
        return -1
    end
    ```

??? example "`units/animated_beacon.lua`"

    ```lua
    -- UnitDef анимированного объекта (проект 07-animated-unit).
    -- Модель animated_beacon.s3o содержит pieces base/rotor/arm/tip.
    -- Анимацию выполняет scripts/animated_beacon.lua (Lua Unit Script framework).
    return {
        animated_beacon = {
            name        = "animated_beacon",
            humanname   = "Animated Beacon",
            description = "Статичный маяк с вращающимся ротором и качающейся стрелой.",

            objectname  = "animated_beacon.s3o",
            script      = "animated_beacon.lua",

            health    = 600,
            metalcost = 80,
            energycost = 20,
            buildtime = 10,
            mass      = 150,

            sightdistance = 300,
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

            collisionvolumetype    = "box",
            collisionvolumescales  = "28 16 28",
            collisionvolumeoffsets = "0 8 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "animation_demo",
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

    - [`LuaRules/Gadgets/animated_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaRules/Gadgets/animated_demo.lua)
    - [`LuaRules/Gadgets/unit_script.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaRules/Gadgets/unit_script.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaRules/main.lua)
    - [`LuaUI/Widgets/animated_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaUI/Widgets/animated_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/gamedata/modrules.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/modinfo.lua)
    - [`objects3d/animated_beacon.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/objects3d/animated_beacon.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/pack.sh)
    - [`scripts/animated_beacon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/scripts/animated_beacon.lua)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/tools/generate_assets.py)
    - [`units/animated_beacon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/units/animated_beacon.lua)
    - [`unittextures/animated_beacon.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/unittextures/animated_beacon.tga)
    - [`weapons/no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/weapons/no_weapon.lua)

<div class="lesson-nav" markdown>

[← 06-tank-rotating-turret — танк с вращающейся башней](06-tank-rotating-turret.md){ .md-button }

[Далее: 08-infantry-unit — пехотный юнит (KBot) →](08-infantry-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
