<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 08-infantry-unit — пехотный юнит (KBot)

**Каталог проекта:** [`examples/projects/08-infantry-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/08-infantry-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

## Назначение

Пехотный юнит `light_infantry` с MoveDef класса `KBot`
(`speedModClass = 1`), моделью из rigid pieces и Lua Unit Script:

- `StartMoving`/`StopMoving` запускают/останавливают анимацию шага
  (`Turn` ног вокруг X + `WaitForTurn` в потоке с `Signal`/`SetSignalMask`);
- `AimWeapon1`/`FireWeapon1` — стрельба из `Rifle` с отдачей ствола
  (`Move(rifle, z_axis, ...)` + `Sleep`);
- гаджет спавнит пехотинца, даёт `CMD.MOVE` (чтобы включилась анимация шага),
  затем через 4 с — `CMD.ATTACK` по мишени `target_dummy`.

Проект показывает ограничение формата S3O: **скелетной/скиннинговой анимации
нет**; движение конечностей делается поворотами отдельных pieces.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`; минимум две команды (или Gaia) для мишени.
- Python 3 + репозиторий документации (для перегенерации модели).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
08-infantry-unit/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   ├── modrules.lua
│   └── movedefs.lua                  # infantry_bot: speedModClass = 1 (KBot)
├── units/
│   ├── light_infantry.lua            # KBot + weapons = infantry_rifle
│   └── target_dummy.lua
├── weapons/
│   ├── infantry_rifle.lua            # Rifle, hitscan, turret = false
│   └── no_weapon.lua
├── scripts/
│   └── infantry.lua                  # шаг + отдача
├── objects3d/
│   ├── infantry.s3o                  # torso -> leg_left/leg_right/arm_right/rifle
│   └── target_dummy.s3o
├── unittextures/
│   └── infantry.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       ├── unit_script.lua
│       └── infantry_demo.lua         # спавн, MOVE -> ATTACK, /spawntarget
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── infantry_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели/текстура — собственные, генерируются `tools/generate_assets.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/infantry.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/infantry.s3o
  ```

  Pieces: `torso` (root, 12×14×8, центр `y=18`), `leg_left` (pivot `(-3,11,0)`),
  `leg_right` (pivot `(3,11,0)`), `arm_right` (pivot `(7,22,0)`), `rifle`
  (pivot `(6,19,2)`, вытянут вдоль `+Z`). Bounds `(-6,0,-4)..(8.5,25,12)`.

## Запуск и упаковка

```bash
cp -r examples/projects/08-infantry-unit /path/to/engine/games/08-infantry-unit.sdd

cd examples/projects/08-infantry-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Infantry Unit Project 0.1.0" --map "<имя карты>"
```

## Разбор `UnitDef`, MoveDef и скрипта

### Movement: KBot

`gamedata/movedefs.lua`:

```lua
{ name = "infantry_bot", footprintx = 1, footprintz = 1,
  maxslope = 45, maxwaterdepth = 8, speedmodclass = 1, crushstrength = 0 }
```

`UnitDef::RequireMoveDef()` истинно при `canMove && speed > 0 && !canFly`;
`UnitDef.cpp` ищет `movementClass` в `MoveDefHandler` и создаёт
`CGroundMoveType`. `speedModClass = 1` (KBot) определяет скорость по
`kbotSpeed` из типов местности карты и `followGround = true`. `footprintX/Z =
1` даёт маленький footprint 1×1 клетку.

`units/light_infantry.lua`: `canmove = true`, `speed = 55`, `rspeed = 30`,
`maxacc = 0.25`, `maxdec = 0.3`, `turnrate = 2500`, `footprintx/z = 1`,
`movementclass = "infantry_bot"`, `health = 180`, `weapons =
{ { name = "infantry_rifle" } }`, `script = "infantry.lua"`,
`objectname = "infantry.s3o"`.

### Оружие

`weapons/infantry_rifle.lua`: `weapontype = "Rifle"`, `range = 260`,
`reloadtime = 0.8`, `damage = { default = 18 }`, `turret = false`
(оружие стреляет по направлению корпуса; движок разворачивает юнит к цели),
`tolerance = 5000`. `Rifle` — мгновенное попадание (hitscan), без снаряда.

### Скрипт

`scripts/infantry.lua`:

- `WalkLoop()` под `SetSignalMask(SIG_WALK)` попеременно поворачивает
  `leg_left`/`leg_right` вокруг `x_axis` на ±28° со скоростью 2.5 рад/с и
  ждёт завершения `WaitForTurn`.
- `StartMoving()` вызывается движком **не в корутине** (в `thread_wrap` этот
  call-in закомментирован), поэтому он только вызывает `Signal(SIG_WALK)` и
  `StartThread(WalkLoop)`.
- `StopMoving()` также не в корутине: он отменяет поток сигналом и запускает
  `Turn(..., 0, ...)` без `WaitForTurn`, чтобы не было yield вне потока.
- `AimFromWeapon1()`/`QueryWeapon1()` возвращают `rifle`; `AimWeapon1`
  возвращает `true` (framework выставит `aimReady = 1`), `FireWeapon1`
  (framework оборачивает в поток) делает отдачу `Move(rifle, z_axis, -2, ...)`
  → `Sleep(80)` → возврат в 0.
- `Killed` возвращает `-1`.

Ограничения движка: S3O хранит только статическую геометрию pieces, без
skin/skeleton/анимационных клипов; поэтому «шаг» — это вращение rigid pieces
ног. Для сложных скелетных анимаций в Recoil используются другие форматы
(например, glTF/Assimp) или Lua ObjectRendering; см.
[capabilities-and-limitations.md](../introduction/capabilities-and-limitations.md),
[s3o-spec.md](../models/s3o-spec.md).

## Ожидаемый результат

- При старте пехотинец появляется у старта и получает `CMD.MOVE` на 110 элмо
  вперёд — ноги начинают попеременно поворачиваться (`StartMoving`), после
  остановки возвращаются в 0 (`StopMoving`).
- Через 4 с гаджет отдаёт `CMD.ATTACK` по мишени; пехотинец разворачивается и
  стреляет (`Rifle`, 18 урона каждые 0.8 с), ствол дёргается при выстреле.
- В логе — `spawned light_infantry`, `attack order`, статусы с `pos`/`hp`.
- `/spawntarget` создаёт новую мишень.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/08-infantry-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля UnitDef/
  WeaponDef/MoveDef сверены с `UnitDef.cpp`, `WeaponDef.cpp`,
  `MoveDefHandler.cpp`, `LuaUnitScript.cpp`, `unit_script.lua`.
- **Модель проверена**: `generate_assets.py` выполнен, иерархия pieces
  подтверждена `s3o_tool.py`.
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактическая анимация шага, отдача и стрельба
  `Rifle` не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/08-infantry-unit.sdz | head -30
```

## Источники и связанные разделы

- [Пехота (KBot)](../units/unit-types-infantry.md)
- [Движение: основы](../units/movement-basics.md)
- [Lua Unit Scripts](../animations/lua-unit-scripts.md), [корутины](../lua/coroutines.md)
- [S3O — спецификация](../models/s3o-spec.md), [возможности и ограничения](../introduction/capabilities-and-limitations.md)
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp), [`rts/Sim/MoveTypes/MoveDefHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp)

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/infantry_demo.lua`"

    ```lua
    -- Synced-гаджет проекта 08-infantry-unit.
    -- Спавнит пехотинца и мишень, даёт приказ движения (анимация шага),
    -- затем через несколько секунд — приказ атаки.

    function gadget:GetInfo()
        return {
            name    = "Infantry Demo",
            desc    = "Спавнит пехоту и мишень; Move показывает шаг, Attack — выстрел.",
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

    local LOG_TAG = "[08-infantry-unit]"
    local ATTACK_DELAY_FRAMES = 30 * 4
    local infantryID, targetID, ownerTeam, enemyTeam
    local attackOrdered = false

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

    local function SpawnTarget(teamID, x, z)
        local id = Spring.CreateUnit("target_dummy", x, Spring.GetGroundHeight(x, z), z, 0, teamID, false, true)
        if id then
            Spring.Echo(string.format("%s spawned target_dummy unitID=%d team=%d", LOG_TAG, id, teamID))
        end
        return id
    end

    local function OrderAttack()
        if infantryID and targetID and not Spring.GetUnitIsDead(infantryID) and not Spring.GetUnitIsDead(targetID) then
            Spring.GiveOrderToUnit(infantryID, CMD.ATTACK, { targetID }, 0)
            Spring.Echo(string.format("%s attack order: infantry=%d -> target=%d", LOG_TAG, infantryID, targetID))
        end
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
        if infantryID and not Spring.GetUnitIsDead(infantryID) then
            local px, _, pz = Spring.GetUnitPosition(infantryID)
            if px and pz then
                x, z = SnapToGrid(px + 180, pz)
            end
        end
        if not x then
            local sx, _, sz = Spring.GetTeamStartPosition(ownerTeam or targetTeam)
            x, z = SnapToGrid((sx or Game.mapSizeX * 0.5) + 180, sz or Game.mapSizeZ * 0.5)
        end
        targetID = SpawnTarget(targetTeam, x, z)
        OrderAttack()
        return true
    end

    local HELP = " — заспавнить новую мишень target_dummy"

    function gadget:Initialize()
        gadgetHandler:AddChatAction("spawntarget", OnChatSpawnTarget, HELP)
        Script.AddActionFallback("spawntarget ", HELP)
        Spring.Echo(LOG_TAG, "gadget initialized; chat action: /spawntarget")
    end

    function gadget:GameStart()
        PickTeams()
        if not ownerTeam then
            return
        end

        local x, _, z = Spring.GetTeamStartPosition(ownerTeam)
        if not x or not z then
            x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
        end
        local ix, iz = SnapToGrid(x, z)
        local tx, tz = SnapToGrid(x + 220, z)

        infantryID = Spring.CreateUnit("light_infantry", ix, Spring.GetGroundHeight(ix, iz), iz, 1, ownerTeam, false, true)
        if infantryID then
            Spring.Echo(string.format("%s spawned light_infantry unitID=%d team=%d", LOG_TAG, infantryID, ownerTeam))
            -- Движение вперёд на 110 элмо: демонстрирует StartMoving/WalkLoop.
            local mx, mz = SnapToGrid(ix + 110, iz)
            Spring.GiveOrderToUnit(infantryID, CMD.MOVE, { mx, Spring.GetGroundHeight(mx, mz), mz }, 0)
        else
            Spring.Echo(LOG_TAG, "failed to spawn light_infantry")
        end

        if enemyTeam then
            targetID = SpawnTarget(enemyTeam, tx, tz)
        else
            Spring.Echo(LOG_TAG, "WARNING: no second team/gaia for target")
        end
    end

    function gadget:GameFrame(frame)
        if frame == ATTACK_DELAY_FRAMES and not attackOrdered then
            attackOrdered = true
            OrderAttack()
        end

        if frame % 150 ~= 0 then
            return
        end
        if infantryID and not Spring.GetUnitIsDead(infantryID) then
            local hp, maxHp = Spring.GetUnitHealth(infantryID)
            local px, py, pz = Spring.GetUnitPosition(infantryID)
            local targetHp = -1
            if targetID and not Spring.GetUnitIsDead(targetID) then
                targetHp = Spring.GetUnitHealth(targetID) or -1
            end
            Spring.Echo(string.format("%s status: hp=%.0f/%.0f pos=(%.0f,%.0f,%.0f) targetHP=%.0f",
                LOG_TAG, hp or 0, maxHp or 0, px or 0, py or 0, pz or 0, targetHp))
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

??? example "`LuaUI/Widgets/infantry_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 08-infantry-unit.

    function widget:GetInfo()
        return {
            name    = "Infantry HUD",
            desc    = "Подсказка по пехотному юниту KBot.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    function widget:Initialize()
        Spring.Echo("[08-infantry-unit] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal = Spring.GetTeamResources(teamID, "metal") or 0
        local energy = Spring.GetTeamResources(teamID, "energy") or 0
        local seconds = Spring.GetGameSeconds() or 0

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text("Infantry Unit Project  |  t = " .. math.floor(seconds) .. " s",
            viewSizeX * 0.5, 22, 17, "cs")
        gl.Color(0.75, 0.9, 1.0, 0.95)
        gl.Text(string.format("Metal: %d    Energy: %d", math.floor(metal), math.floor(energy)),
            viewSizeX * 0.5, 48, 14, "cs")
        gl.Color(0.85, 0.85, 0.85, 0.9)
        gl.Text("light_infantry (KBot): StartMoving/StopMoving — шаг, FireWeapon1 — отдача. /spawntarget — мишень.",
            viewSizeX * 0.5, 72, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[08-infantry-unit] HUD widget shutdown")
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
    -- MoveDef пехоты (проект 08-infantry-unit).
    -- speedModClass = 1 — KBot (MoveDefHandler.cpp, ParseSpeedModClass).
    return {
        {
            name          = "infantry_bot",
            footprintx    = 1,
            footprintz    = 1,
            maxslope      = 45,
            maxwaterdepth = 8,
            speedmodclass = 1,
            crushstrength = 0,
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    -- Метаданные игры 'Infantry Unit Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "Infantry Unit Project",
        shortname   = "INF08",
        game        = "Infantry Unit Project",
        shortgame   = "INF08",
        description = "Пехотный юнит KBot с анимацией шага и стрельбы.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? example "`scripts/infantry.lua`"

    ```lua
    -- Lua Unit Script пехоты (проект 08-infantry-unit).
    -- Демонстрирует анимацию шага по StartMoving/StopMoving и отдачу в FireWeapon1.
    -- S3O не поддерживает скелетную анимацию: движение конечностей делается
    -- поворотом отдельных rigid pieces (leg_left/leg_right/rifle).

    local torso = piece("torso")
    local legLeft = piece("leg_left")
    local legRight = piece("leg_right")
    local armRight = piece("arm_right")
    local rifle = piece("rifle")

    local SIG_WALK = 1
    local SIG_AIM = 2

    local WALK_TURN_SPEED = 2.5 -- рад/с
    local SWING = math.rad(28)
    local RECOIL_TURN_SPEED = 4.0

    local function WalkLoop()
        SetSignalMask(SIG_WALK)
        while true do
            Turn(legLeft, x_axis, SWING, WALK_TURN_SPEED)
            Turn(legRight, x_axis, -SWING, WALK_TURN_SPEED)
            WaitForTurn(legLeft, x_axis)
            WaitForTurn(legRight, x_axis)

            Turn(legLeft, x_axis, -SWING, WALK_TURN_SPEED)
            Turn(legRight, x_axis, SWING, WALK_TURN_SPEED)
            WaitForTurn(legLeft, x_axis)
            WaitForTurn(legRight, x_axis)
        end
    end

    function script.Create()
    end

    -- StartMoving вызывается движком вне корутины, поэтому сам ждать не может;
    -- запускаем поток, внутри которого WaitForTurn корректен.
    function script.StartMoving()
        Signal(SIG_WALK)
        StartThread(WalkLoop)
    end

    function script.StopMoving()
        Signal(SIG_WALK)
        Turn(legLeft, x_axis, 0, WALK_TURN_SPEED)
        Turn(legRight, x_axis, 0, WALK_TURN_SPEED)
    end

    function script.AimFromWeapon1()
        return rifle
    end

    function script.QueryWeapon1()
        return rifle
    end

    function script.AimWeapon1(heading, pitch)
        -- Rifle имеет turret = false: движок сам поворачивает корпус к цели.
        -- Возврат true -> framework выставит weaponState aimReady = 1.
        Signal(SIG_AIM)
        SetSignalMask(SIG_AIM)
        return true
    end

    function script.FireWeapon1()
        -- FireWeapon обёрнут framework'ом в поток, поэтому Sleep доступен.
        Move(rifle, z_axis, -2.0, RECOIL_TURN_SPEED)
        Sleep(80)
        Move(rifle, z_axis, 0.0, RECOIL_TURN_SPEED)
    end

    function script.Killed(recentDamage, maxHealth)
        return -1
    end
    ```

??? example "`units/light_infantry.lua`"

    ```lua
    -- UnitDef пехоты (проект 08-infantry-unit).
    -- KBot: MoveDef "infantry_bot" со speedModClass = 1 (KBot).
    -- Анимация ходьбы и отдачи — scripts/infantry.lua (Lua Unit Script).
    return {
        light_infantry = {
            name        = "light_infantry",
            humanname   = "Light Infantry",
            description = "Лёгкий пехотинец с винтовкой Rifle.",

            objectname  = "infantry.s3o",
            script      = "infantry.lua",

            health    = 180,
            metalcost = 50,
            energycost = 20,
            buildtime = 8,
            mass      = 50,

            sightdistance = 300,
            footprintx    = 1,
            footprintz    = 1,

            canmove       = true,
            speed         = 55,
            rspeed        = 30,
            maxacc        = 0.25,
            maxdec        = 0.3,
            turnrate      = 2500,
            turninplace   = true,
            movementclass = "infantry_bot",

            canattack = true,
            firestate = 2,

            weapons = {
                { name = "infantry_rifle" },
            },

            collisionvolumetype    = "box",
            collisionvolumescales  = "18 26 18",
            collisionvolumeoffsets = "0 13 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "infantry",
            },
        },
    }
    ```

??? example "`units/target_dummy.lua`"

    ```lua
    -- Мишень для проверки стрельбы пехоты (проект 08-infantry-unit).
    return {
        target_dummy = {
            name        = "target_dummy",
            humanname   = "Target Dummy",
            description = "Неподвижная мишень без оружия.",
            objectname  = "target_dummy.s3o",
            script      = "none.lua",
            health      = 400,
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
            collisionvolumescales  = "18 32 18",
            collisionvolumeoffsets = "0 16 0",
            explodeas      = "noweapon",
            selfdestructas = "noweapon",
        },
    }
    ```

??? example "`weapons/infantry_rifle.lua`"

    ```lua
    -- WeaponDef винтовки пехоты (проект 08-infantry-unit).
    -- Rifle — hitscan-оружие; turret = false, поэтому движок разворачивает
    -- корпус юнита в сторону цели, а скрипт отвечает за анимацию.
    return {
        infantry_rifle = {
            name           = "Infantry Rifle",
            weapontype     = "Rifle",

            range          = 260,
            reloadtime     = 0.8,
            weaponvelocity = 600,

            damage         = { default = 18 },
            areaofeffect   = 0,

            turret         = false,
            tolerance      = 5000,
            avoidfeature   = false,

            rgbcolor       = { 1.0, 0.9, 0.4 },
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

    - [`LuaRules/Gadgets/infantry_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaRules/Gadgets/infantry_demo.lua)
    - [`LuaRules/Gadgets/unit_script.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaRules/Gadgets/unit_script.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaRules/main.lua)
    - [`LuaUI/Widgets/infantry_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaUI/Widgets/infantry_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/gamedata/movedefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/modinfo.lua)
    - [`objects3d/infantry.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/objects3d/infantry.s3o)
    - [`objects3d/target_dummy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/objects3d/target_dummy.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/pack.sh)
    - [`scripts/infantry.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/scripts/infantry.lua)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/tools/generate_assets.py)
    - [`units/light_infantry.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/units/light_infantry.lua)
    - [`units/target_dummy.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/units/target_dummy.lua)
    - [`unittextures/infantry.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/unittextures/infantry.tga)
    - [`weapons/infantry_rifle.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/weapons/infantry_rifle.lua)
    - [`weapons/no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/weapons/no_weapon.lua)

<div class="lesson-nav" markdown>

[← 07-animated-unit — анимированный объект](07-animated-unit.md){ .md-button }

[Далее: 09-air-unit — воздушный юнит (гоншип) →](09-air-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
