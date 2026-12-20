<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 06-tank-rotating-turret — танк с вращающейся башней

**Каталог проекта:** [`examples/projects/06-tank-rotating-turret/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/06-tank-rotating-turret/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

## Назначение

Первый проект с **Lua Unit Script (LUS)** и иерархией pieces модели:

- модель `tank.s3o`: `base` (корпус/гусеницы) -> `turret` (pivot `(0,10,-2)`)
  -> `barrel` (pivot `(0,4,6)` относительно башни);
- `scripts/tank.lua` реализует `AimFromWeapon1`, `QueryWeapon1`,
  `AimWeapon1`, `FireWeapon1`, `Killed`;
- гаджет-обёртка `LuaRules/Gadgets/unit_script.lua` загружает штатный
  framework `LuaGadgets/Gadgets/unit_script.lua` из basecontent и сканирует
  `scripts/*.lua`;
- `UnitDef` танка содержит `script = "tank.lua"`, `weapon` `tank_cannon`
  (`Cannon`), MoveDef `tank_small` (`speedModClass = 0`, Tank);
- гаджет `tank_demo.lua` спавнит танк и мишень, отдаёт `CMD.ATTACK`,
  логирует здоровье и `aimGood`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`; желательно минимум две команды (иначе мишень не на кого
  повесить — см. предупреждение в гаджете).
- Python 3 + репозиторий документации (для перегенерации модели).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
06-tank-rotating-turret/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   ├── modrules.lua
│   └── movedefs.lua                  # tank_small: speedModClass = 0
├── units/
│   ├── tank.lua                      # script = "tank.lua", weapons = tank_cannon
│   └── target_dummy.lua
├── weapons/
│   ├── tank_cannon.lua               # WeaponDef Cannon, turret = true
│   └── no_weapon.lua
├── scripts/
│   └── tank.lua                      # Lua Unit Script (Turn/WaitForTurn)
├── objects3d/
│   ├── tank.s3o                      # base -> turret -> barrel
│   └── target_dummy.s3o
├── unittextures/
│   └── tank.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       ├── unit_script.lua           # обёртка: VFS.Include framework из basecontent
│       └── tank_demo.lua             # спавн, атака, /spawntarget, лог
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── tank_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели/текстура генерируются `tools/generate_assets.py` (использует
  `tools/s3o/s3o.py` из репозитория документации). В модели 3 pieces с
  локальными смещениями; имена pieces совпадают с `piece("...")` в скрипте.

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/tank.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/tank.s3o
  ```

- Готовый пример Lua Unit Script из RecoilExampleMod: `Scripts/Duronscript.lua`
  (используется как ориентир по `Turn(turret, y_axis, heading)` и
  `Turn(barrel, x_axis, -pitch)`).
- Документация: [Lua Unit Scripts](../animations/lua-unit-scripts.md),
  [`Spring.UnitScript`](../lua-api/namespaces/spring-unitscript.md),
  [Call-in'ы unit script](../lua-api/call-ins/unit-script-callins.md).

## Запуск и упаковка

```bash
cp -r examples/projects/06-tank-rotating-turret /path/to/engine/games/06-tank-rotating-turret.sdd

cd examples/projects/06-tank-rotating-turret
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Tank Turret Project 0.1.0" --map "<имя карты>"
```

## Как подключается Lua Unit Script

1. В `units/tank.lua` задано `script = "tank.lua"`. `UnitDef.cpp` формирует
   `scriptName = "scripts/" + script` → `"scripts/tank.lua"`.
2. `CUnitScriptFactory::CreateScript` загружает COB только для расширения
   `.cob`; для `.lua` он возвращает `NullUnitScript`, а Lua-скрипт
   подключается фреймворком.
3. Гаджет `LuaRules/Gadgets/unit_script.lua`:

   ```lua
   UNITSCRIPT_DIR = "scripts/"
   return VFS.Include("LuaGadgets/Gadgets/unit_script.lua", gadget, VFS.BASE)
   ```

   Штатный фреймворк basecontent (`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`)
   в `Initialize` сканирует `UNITSCRIPT_DIR` и ищет для каждого `UnitDef` файл
   по `scriptName` (точное имя, basename, замена `.cob` → `.lua`). На
   `UnitCreated` он создаёт окружение с `piece()`, `script = {}`, алиасами
   `Turn`/`Spin`/`WaitForTurn`/`Sleep`/`StartThread`/`Signal` и вызывает
   `Spring.UnitScript.CreateScript(unitID, callins)`, затем запускает
   `script.Create()` в потоке.
4. `Wrap_AimWeapon` фреймворка запускает `AimWeapon` в корутине и после
   возврата `true`/`false` вызывает
   `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1/0)`.
   `thread_wrap` оборачивает `FireWeapon` в поток; `Killed` оборачивается с
   обязательным `SetDeathScriptFinished`.

## Разбор скрипта и модели

`scripts/tank.lua`:

- `piece("base")`, `piece("turret")`, `piece("barrel")` — 1-based индексы
  частей из `Spring.GetUnitPieceMap`.
- `AimFromWeapon1()` возвращает `turret` (откуда считается направление
  оружия), `QueryWeapon1()` — `barrel` (точка вылета/флара).
- `AimWeapon1(heading, pitch)`:
  `Signal(SIG_AIM)` отменяет предыдущий поток возврата; `SetSignalMask`
  помечает текущий; `Turn(turret, y_axis, heading, AIM_SPEED)` и
  `Turn(barrel, x_axis, -pitch, AIM_SPEED)`; `WaitForTurn` приостанавливает
  поток до завершения анимации (это безопасно, т.к. `Wrap_AimWeapon` уже в
  корутине). Затем `StartThread(RestoreAfterDelay)` и `return true`.
- `RestoreAfterDelay` через `Sleep(1500)` возвращает башню/ствол в 0; при
  новом прицеливании отменяется сигналом.
- `FireWeapon1()` — пустой обработчик события (можно добавить `EmitSfx`).
- `Killed()` возвращает `-1` (без обломка).

Модель `tank.s3o`: `turret` — дочерняя часть `base` со смещением
`(0, 10, -2)`; её вершины заданы относительно pivot башни, поэтому
`Turn(turret, y_axis, ...)` вращает башню вокруг локальной оси Y в точке
крепления. `barrel` — дочерняя часть `turret` со смещением `(0, 4, 6)`,
вершины вытянуты вдоль `+Z` (ствол смотрит вперёд), поэтому
`Turn(barrel, x_axis, -pitch, ...)` поднимает/опускает ствол.

`units/tank.lua` задаёт `movementclass = "tank_small"` (MoveDef в
`gamedata/movedefs.lua`: `speedmodclass = 0`, `footprintx/z = 2`,
`maxslope = 25`, `maxwaterdepth = 8`). `canMove = true`, `speed = 85`,
`turnRate = 900`. Ключи `weapons` — `{ name = "tank_cannon",
maxangledif = 360, maindir = {0,0,1} }`.

## Ожидаемый результат

- В логе: загрузка `Lua unit script framework`, `Loading unit script:
  scripts/tank.lua`, `spawned tank ...`, `attack order: tank=... -> target=...`.
- Танк поворачивает корпус к цели (MoveType ground), башня/ствол плавно
  наводятся (`AimWeapon1`), при выстреле `Cannon` наносит урон мишени.
- `status: tankHP=... aimGood=... targetHP=...` каждые 5 с.
- `/spawntarget` создаёт новую мишень и приказывает атаковать.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/06-tank-rotating-turret.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4; синтаксис
  Lua 5.1-совместимый), API/поля сверены с `UnitDef.cpp`, `WeaponDef.cpp`,
  `MoveDefHandler.cpp`, `LuaUnitScript.cpp`, `unit_script.lua`,
  `inventory/*.json`.
- **Модель проверена**: `generate_assets.py` выполнен, иерархия pieces
  (`base -> turret -> barrel`, смещения `(0,10,-2)` и `(0,4,6)`)
  подтверждена `s3o_tool.py`.
- **Упаковка проверена** (`./pack.sh sdz`, листинг архива); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактический поворот башни, наведение
  `Cannon` и стрельба не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
python3 ../../../tools/s3o/s3o_tool.py info objects3d/tank.s3o
./pack.sh sdz
7z l dist/06-tank-rotating-turret.sdz | head -30
```

## Источники и связанные разделы

- [Lua Unit Scripts](../animations/lua-unit-scripts.md), [анимации и unit scripts](../animations/index.md)
- [`Spring.UnitScript`](../lua-api/namespaces/spring-unitscript.md), [call-in'ы unit script](../lua-api/call-ins/unit-script-callins.md)
- [Танки](../units/unit-types-tanks.md), [движение](../units/movement-basics.md)
- [MoveDefs](../definitions/movedefs/reference.md), [UnitDefs](../definitions/unitdefs/reference.md)
- [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua), [`rts/Sim/Units/Scripts/LuaUnitScript.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp)

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/tank_demo.lua`"

    ```lua
    -- Synced-гаджет проекта 06-tank-rotating-turret.
    -- Спавнит танк и мишень, отдаёт приказ атаки и логирует состояние.

    function gadget:GetInfo()
        return {
            name    = "Tank Demo",
            desc    = "Спавнит танк с Lua-скриптом башни и мишень, приказывает атаковать.",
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

    local LOG_TAG = "[06-tank-rotating-turret]"
    local tankID, targetID, ownerTeam, enemyTeam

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

    local function PickTeams()
        local gaia = Spring.GetGaiaTeamID()
        local teams = {}
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaia then
                teams[#teams + 1] = teamID
            end
        end
        ownerTeam = teams[1]
        enemyTeam = nil
        for _, teamID in ipairs(teams) do
            if teamID ~= ownerTeam then
                enemyTeam = teamID
                break
            end
        end
        if not enemyTeam and gaia and gaia ~= ownerTeam then
            enemyTeam = gaia
        end
    end

    local function OrderAttack()
        if tankID and targetID and not Spring.GetUnitIsDead(tankID) and not Spring.GetUnitIsDead(targetID) then
            Spring.GiveOrderToUnit(tankID, CMD.ATTACK, { targetID }, 0)
            Spring.Echo(string.format("%s attack order: tank=%d -> target=%d", LOG_TAG, tankID, targetID))
        end
    end

    local function SpawnTarget(teamID, x, z)
        local id = Spring.CreateUnit("target_dummy", x, Spring.GetGroundHeight(x, z), z, 0, teamID, false, true)
        if id then
            Spring.Echo(string.format("%s spawned target_dummy unitID=%d team=%d", LOG_TAG, id, teamID))
        end
        return id
    end

    local function OnChatSpawnTarget(cmd, line, words, playerID)
        local myTeam = FindTeamOfPlayer(playerID)
        local targetTeam = enemyTeam
        if myTeam and myTeam == enemyTeam then
            targetTeam = ownerTeam
        end
        if not targetTeam then
            targetTeam = Spring.GetGaiaTeamID() or ownerTeam
        end
        if not targetTeam then
            Spring.SendMessageToPlayer(playerID, "Нет команды для мишени")
            return true
        end
        local x, z
        if tankID and not Spring.GetUnitIsDead(tankID) then
            local px, _, pz = Spring.GetUnitPosition(tankID)
            if px and pz then
                x, z = SnapToGrid(px + 220, pz)
            end
        end
        if not x then
            local sx, _, sz = Spring.GetTeamStartPosition(ownerTeam or targetTeam)
            x, z = SnapToGrid((sx or Game.mapSizeX * 0.5) + 220, sz or Game.mapSizeZ * 0.5)
        end
        targetID = SpawnTarget(targetTeam, x, z)
        OrderAttack()
        return true
    end

    local HELP = " — заспавнить новую мишень target_dummy и атаковать её"

    function gadget:Initialize()
        gadgetHandler:AddChatAction("spawntarget", OnChatSpawnTarget, HELP)
        Script.AddActionFallback("spawntarget ", HELP)
        Spring.Echo(LOG_TAG, "gadget initialized; chat action: /spawntarget")
    end

    function gadget:GameStart()
        PickTeams()
        if not ownerTeam then
            Spring.Echo(LOG_TAG, "no teams found")
            return
        end

        local x, _, z = Spring.GetTeamStartPosition(ownerTeam)
        if not x or not z then
            x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
        end
        local tx, tz = SnapToGrid(x - 64, z)
        local ex, ez = SnapToGrid(x + 240, z)

        tankID = Spring.CreateUnit("tank", tx, Spring.GetGroundHeight(tx, tz), tz, 0, ownerTeam, false, true)
        if tankID then
            Spring.Echo(string.format("%s spawned tank unitID=%d team=%d", LOG_TAG, tankID, ownerTeam))
        end
        if enemyTeam then
            targetID = SpawnTarget(enemyTeam, ex, ez)
            OrderAttack()
        else
            Spring.Echo(LOG_TAG, "WARNING: no second team/gaia for target")
        end
    end

    function gadget:GameFrame(frame)
        if frame % 150 ~= 0 then
            return
        end
        if tankID and not Spring.GetUnitIsDead(tankID) then
            local hp, maxHp = Spring.GetUnitHealth(tankID)
            local aimGood = Spring.GetUnitWeaponState(tankID, 1)
            local targetHp = -1
            if targetID and not Spring.GetUnitIsDead(targetID) then
                targetHp = Spring.GetUnitHealth(targetID) or -1
            end
            Spring.Echo(string.format("%s status: tankHP=%.0f/%.0f aimGood=%s targetHP=%.0f",
                LOG_TAG, hp or 0, maxHp or 0, tostring(aimGood), targetHp))
        end
    end

    function gadget:Shutdown()
        gadgetHandler:RemoveChatAction("spawntarget")
        Script.RemoveActionFallback("spawntarget ")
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

??? example "`LuaUI/Widgets/tank_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 06-tank-rotating-turret.

    function widget:GetInfo()
        return {
            name    = "Tank HUD",
            desc    = "Подсказка по танку с вращающейся башней.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    function widget:Initialize()
        Spring.Echo("[06-tank-rotating-turret] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal = Spring.GetTeamResources(teamID, "metal") or 0
        local energy = Spring.GetTeamResources(teamID, "energy") or 0
        local seconds = Spring.GetGameSeconds() or 0

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text("Tank Turret Project  |  t = " .. math.floor(seconds) .. " s", viewSizeX * 0.5, 22, 17, "cs")
        gl.Color(0.75, 0.9, 1.0, 0.95)
        gl.Text(string.format("Metal: %d    Energy: %d", math.floor(metal), math.floor(energy)),
            viewSizeX * 0.5, 48, 14, "cs")
        gl.Color(0.85, 0.85, 0.85, 0.9)
        gl.Text("tank.lua: AimWeapon1 вращает turret/barrel; /spawntarget — новая мишень.",
            viewSizeX * 0.5, 72, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[06-tank-rotating-turret] HUD widget shutdown")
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
    -- MoveDef проекта 06-tank-rotating-turret.
    -- gamedata/defs.lua читает gamedata/movedefs.lua и ожидает массив таблиц.
    -- Ключи читаются MoveDefHandler.cpp (без учёта регистра).
    -- speedModClass: 0 = Tank, 1 = KBot, 2 = Hover, 3 = Ship.
    return {
        {
            name          = "tank_small",
            footprintx    = 2,
            footprintz    = 2,
            maxslope      = 25,
            maxwaterdepth = 8,
            speedmodclass = 0,
            crushstrength = 20,
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    -- Метаданные игры 'Tank Turret Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "Tank Turret Project",
        shortname   = "TANK06",
        game        = "Tank Turret Project",
        shortgame   = "TANK06",
        description = "Танк с вращающейся башней и Lua Unit Script.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? example "`scripts/tank.lua`"

    ```lua
    -- Lua Unit Script танка (проект 06-tank-rotating-turret).
    -- Загружается framework'ом unit_script.lua из scripts/tank.lua.
    -- В окружении уже доступны алиасы: unitID, unitDefID, unitDef, piece(),
    -- Turn/Move/Spin/WaitForTurn/Sleep/StartThread/Signal/SetSignalMask,
    -- x_axis=1, y_axis=2, z_axis=3, script = {}.

    local base = piece("base")
    local turret = piece("turret")
    local barrel = piece("barrel")

    local SIG_AIM = 2
    local AIM_SPEED = 4.0 -- rad/s

    local function RestoreAfterDelay()
        Sleep(1500)
        Turn(turret, y_axis, 0, AIM_SPEED)
        Turn(barrel, x_axis, 0, AIM_SPEED)
        WaitForTurn(turret, y_axis)
        WaitForTurn(barrel, x_axis)
    end

    function script.Create()
        -- Начальная ориентация уже задана моделью; отдельных анимаций нет.
    end

    function script.AimFromWeapon1()
        return turret
    end

    function script.QueryWeapon1()
        return barrel
    end

    function script.AimWeapon1(heading, pitch)
        Signal(SIG_AIM)
        SetSignalMask(SIG_AIM)

        -- heading — вокруг Y, pitch — вокруг X; знак как в RecoilExampleMod.
        Turn(turret, y_axis, heading, AIM_SPEED)
        Turn(barrel, x_axis, -pitch, AIM_SPEED)
        WaitForTurn(turret, y_axis)
        WaitForTurn(barrel, x_axis)

        -- Возврат к исходному положению, если оружие не стреляет.
        StartThread(RestoreAfterDelay)
        return true
    end

    function script.FireWeapon1()
        -- Framework передаёт выстрел в поток; визуальный эффект можно добавить
        -- через EmitSfx(barrel, SFX.CEG), но для примера достаточно события.
    end

    function script.Killed(recentDamage, maxHealth)
        -- -1: без обломка; framework сам вызовет Spring.UnitScript.SetDeathScriptFinished(-1).
        return -1
    end
    ```

??? example "`units/tank.lua`"

    ```lua
    -- UnitDef танка проекта 06-tank-rotating-turret.
    -- Движение: MoveDef "tank_small" (gamedata/movedefs.lua, speedModClass = 0 Tank).
    -- Скрипт: scripts/tank.lua загружается гаджетом-обёрткой unit_script.lua.
    return {
        tank = {
            name        = "tank",
            humanname   = "Tutorial Tank",
            description = "Танк с вращающейся башней (Lua Unit Script) и пушкой Cannon.",

            objectname  = "tank.s3o",
            script      = "tank.lua",

            health    = 900,
            metalcost = 180,
            energycost = 120,
            buildtime = 18,
            mass      = 900,

            sightdistance = 420,
            footprintx    = 2,
            footprintz    = 2,

            canmove     = true,
            speed       = 85,
            rspeed      = 35,
            maxacc      = 0.2,
            maxdec      = 0.25,
            turnrate    = 900,
            turninplace = true,
            movementclass = "tank_small",

            canattack = true,
            firestate = 2,

            weapons = {
                { name = "tank_cannon", maxangledif = 360, maindir = { 0, 0, 1 } },
            },

            collisionvolumetype    = "box",
            collisionvolumescales  = "34 18 40",
            collisionvolumeoffsets = "0 9 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "tank",
            },
        },
    }
    ```

??? example "`units/target_dummy.lua`"

    ```lua
    -- Мишень для проверки стрельбы танка (проект 06-tank-rotating-turret).
    return {
        target_dummy = {
            name        = "target_dummy",
            humanname   = "Target Dummy",
            description = "Неподвижная мишень без оружия.",
            objectname  = "target_dummy.s3o",
            script      = "none.lua",
            health      = 600,
            metalcost   = 10,
            energycost  = 0,
            buildtime   = 2,
            mass        = 80,
            sightdistance = 100,
            footprintx    = 1,
            footprintz    = 1,
            canmove     = false,
            canattack   = false,
            canguard    = false,
            canpatrol   = false,
            canrepeat   = false,
            reclaimable = false,
            repairable  = false,
            capturable  = false,
            collisionvolumetype    = "box",
            collisionvolumescales  = "20 32 20",
            collisionvolumeoffsets = "0 16 0",
            explodeas      = "noweapon",
            selfdestructas = "noweapon",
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

??? example "`weapons/tank_cannon.lua`"

    ```lua
    -- WeaponDef пушки танка (проект 06-tank-rotating-turret).
    return {
        tank_cannon = {
            name            = "Tank Cannon",
            weapontype      = "Cannon",
            turret          = true,

            range           = 380,
            reloadtime      = 1.8,
            weaponvelocity  = 420,

            damage          = { default = 70 },
            areaofeffect    = 16,
            edgeeffectiveness = 0.4,

            accuracy        = 80,
            sprayangle      = 60,
            targetmoveerror = 0.1,
            avoidfeature    = false,
            avoidground    = false,

            rgbcolor        = { 0.9, 0.6, 0.25 },
        },
    }
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/tank_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaRules/Gadgets/tank_demo.lua)
    - [`LuaRules/Gadgets/unit_script.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaRules/Gadgets/unit_script.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaRules/main.lua)
    - [`LuaUI/Widgets/tank_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaUI/Widgets/tank_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/gamedata/movedefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/modinfo.lua)
    - [`objects3d/tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/objects3d/tank.s3o)
    - [`objects3d/target_dummy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/objects3d/target_dummy.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/pack.sh)
    - [`scripts/tank.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/scripts/tank.lua)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/tools/generate_assets.py)
    - [`units/tank.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/units/tank.lua)
    - [`units/target_dummy.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/units/target_dummy.lua)
    - [`unittextures/tank.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/unittextures/tank.tga)
    - [`weapons/no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/weapons/no_weapon.lua)
    - [`weapons/tank_cannon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/weapons/tank_cannon.lua)

<div class="lesson-nav" markdown>

[← 05-first-weapon-unit — первый юнит с оружием](05-first-weapon-unit.md){ .md-button }

[Далее: 07-animated-unit — анимированный объект →](07-animated-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
