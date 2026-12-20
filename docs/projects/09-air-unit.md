<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 09-air-unit — воздушный юнит (гоншип)

**Каталог проекта:** [`examples/projects/09-air-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/09-air-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

## Назначение

Воздушный юнит `sky_gunship` (вертолёт-гоншип) с `canFly = true` и
`hoverAttack = true`. Проект демонстрирует:

- воздушные поля `UnitDef` и выбор типа движения (`CHoverAirMoveType` вместо
  `CStrafeAirMoveType`);
- отсутствие необходимости в `movementClass`/MoveDef для воздушного юнита
  (`RequireMoveDef()` требует `!canFly`);
- модель `gunship.s3o` с вращающимся ротором и наводящейся пушкой
  (`scripts/gunship.lua`);
- спавн в воздухе (`Spring.CreateUnit(..., groundY + cruiseAltitude, ...)`),
  приказ атаки по наземной мишени, логирование `Spring.GetUnitMoveTypeData`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`; желательно две команды (или Gaia) для мишени.
- Python 3 + репозиторий документации (для перегенерации модели).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
09-air-unit/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── units/
│   ├── sky_gunship.lua               # canFly=true, hoverAttack=true
│   └── target_dummy.lua
├── weapons/
│   ├── gunship_cannon.lua            # LaserCannon
│   └── no_weapon.lua
├── scripts/
│   └── gunship.lua                   # Spin ротора + AimWeapon1
├── objects3d/
│   ├── gunship.s3o                   # body -> rotor, gun
│   └── target_dummy.s3o
├── unittextures/
│   └── gunship.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       ├── unit_script.lua
│       └── air_demo.lua              # спавн в воздухе, атака, /spawntarget
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── air_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модель/текстура генерируются `tools/generate_assets.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/gunship.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/gunship.s3o
  ```

  Pieces: `body` (корпус 16×10×34), `rotor` (смещение `(0,12,0)`, две
  перекладины), `gun` (смещение `(0,2,14)`, ствол вдоль `+Z`).

## Запуск и упаковка

```bash
cp -r examples/projects/09-air-unit /path/to/engine/games/09-air-unit.sdd

cd examples/projects/09-air-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Air Unit Project 0.1.0" --map "<имя карты>"
```

## Воздушные поля `UnitDef`

Проверено по `rts/Sim/Units/UnitDef.cpp`, `UnitDef.h`, `MoveTypeFactory.cpp`:

| Поле | Значение в проекте | Смысл |
|---|---|---|
| `canfly` | `true` | `IsAirUnit() = pathType == -1 && canfly`; MoveDef не требуется |
| `hoverattack` | `true` | `IsHoveringAirUnit() = IsAirUnit() && (IsBuilderUnit() || IsTransportUnit() || hoverAttack)` → `CHoverAirMoveType` и `CMobileCAI` (висение, стрельба в движении) |
| `airstrafe` | `true` | боковое смещение/поведение при развороте в `CHoverAirMoveType` |
| `bankingallowed` | `true` | визуальный крен |
| `cruisealtitude` | `110` | `wantedHeight` — желаемая высота над землёй (в `CHoverAirMoveType` добавляется джиттер 0..5) |
| `airhoverfactor` | `-1` | `dlHoverFactor < 0` → `DontLand()` ложно, посадка разрешена |
| `speed`/`maxacc`/`maxdec`/`turnrate` | `120`/`0.35`/`0.35`/`2000` | скорость/ускорение/торможение/скорость поворота |
| `canmove` | `true` | разрешает приказы движения; `RequireMoveDef()` всё равно `false`, т.к. `canFly = true` |

Отличия от самолёта (`CStrafeAirMoveType`): у самолёта `canFly = true` и
`hoverAttack = false` (и он не строитель/не транспорт) — он не может висеть,
летает по инерции, использует `CAirCAI`, часто требует `canLoopbackAttack`,
`turnRadius`, `wingDrag` и т. п. Если бы мы хотели самолёт-истребитель, то
задали бы `hoverattack = false`, `airStrafe = true`, `canloopbackattack =
true` и оружейный `Turret = false`/`onlyForward`.

Про `canSubmerge`: в `UnitDef.cpp` `canSubmerge = GetBool("canSubmerge", false)
&& canfly` — это флаг **авиации** (ныряние под воду), а не подлодок. У
подлодок используется `MoveDef::subMarine` (см. проект 10).

## Скрипт и гаджет

- `scripts/gunship.lua`: в `Create` вызывает
  `Spin(rotor, y_axis, math.rad(720))` (ротор вращается постоянно);
  `AimWeapon1` поворачивает `gun` вокруг `y_axis` на `heading`, ждёт
  `WaitForTurn` и возвращает `true`; `RestoreAfterDelay` через `Sleep(1500)`
  возвращает пушку в 0 (отменяется `Signal(SIG_AIM)` при новом прицеливании).
  `AimFromWeapon1`/`QueryWeapon1` возвращают `gun`.
- `LuaRules/Gadgets/air_demo.lua` спавнит `sky_gunship` в точке
  `groundY + 110` (с `flattenGround = false`), мишень `target_dummy` на земле
  в 284 элмо, отдаёт `CMD.ATTACK { targetID }`. Каждые 5 с логирует
  позицию/здоровье и `Spring.GetUnitMoveTypeData(gunshipID).name` (должно быть
  `"gunship"`). `/spawntarget` создаёт новую мишень.

## Ожидаемый результат

- В логе: `spawned sky_gunship ... pos=(..., ..., ...)`, `spawned target_dummy`,
  `attack order`, статусы вида `moveType=gunship hp=600/600 ...`.
- В мире: гоншип висит/летает на высоте ~110 элмо, вращает ротор, наводит
  пушку и стреляет по мишени; `Cannon`/`LaserCannon` наносит урон.
- `/spawntarget` — новая мишень.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/09-air-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля
  `UnitDef` сверены с `UnitDef.cpp`, `UnitDef.h`, `MoveTypeFactory.cpp`,
  `HoverAirMoveType.cpp` (по документации исходников), API — с
  `inventory/lua-api.json`.
- **Модель проверена**: `generate_assets.py` + `s3o_tool.py` (0 ошибок,
  ожидаемое `no_texture2`).
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактический полёт, висение, наведение и
  стрельба не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/09-air-unit.sdz | head -30
```

## Источники и связанные разделы

- [Самолёты (Strafe Air)](../units/unit-types-aircraft.md)
- [Гоншипы и вертолёты (Hover Air)](../units/unit-types-gunships-helicopters.md)
- [Движение: основы](../units/movement-basics.md)
- [Lua Unit Scripts](../animations/lua-unit-scripts.md)
- [`rts/Sim/Units/UnitDef.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h), [`rts/Sim/MoveTypes/MoveTypeFactory.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp), [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp)

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/air_demo.lua`"

    ```lua
    -- Synced-гаджет проекта 09-air-unit.
    -- Спавнит гоншип в воздухе (ground + cruiseAltitude) и мишень на земле,
    -- отдаёт приказ атаки и логирует MoveType.

    function gadget:GetInfo()
        return {
            name    = "Air Demo",
            desc    = "Спавнит sky_gunship и target_dummy, приказывает атаковать.",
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

    local LOG_TAG = "[09-air-unit]"
    local gunshipID, targetID, ownerTeam, enemyTeam
    local CRUISE_ALTITUDE = 110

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
        if gunshipID and targetID and not Spring.GetUnitIsDead(gunshipID) and not Spring.GetUnitIsDead(targetID) then
            Spring.GiveOrderToUnit(gunshipID, CMD.ATTACK, { targetID }, 0)
            Spring.Echo(string.format("%s attack order: gunship=%d -> target=%d", LOG_TAG, gunshipID, targetID))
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
        if gunshipID and not Spring.GetUnitIsDead(gunshipID) then
            local px, _, pz = Spring.GetUnitPosition(gunshipID)
            if px and pz then
                x, z = SnapToGrid(px + 200, pz)
            end
        end
        if not x then
            local sx, _, sz = Spring.GetTeamStartPosition(ownerTeam or targetTeam)
            x, z = SnapToGrid((sx or Game.mapSizeX * 0.5) + 200, sz or Game.mapSizeZ * 0.5)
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
        local gx, gz = SnapToGrid(x - 64, z)
        local gy = Spring.GetGroundHeight(gx, gz) + CRUISE_ALTITUDE
        local tx, tz = SnapToGrid(x + 220, z)

        gunshipID = Spring.CreateUnit("sky_gunship", gx, gy, gz, 0, ownerTeam, false, false)
        if gunshipID then
            Spring.Echo(string.format("%s spawned sky_gunship unitID=%d team=%d pos=(%.0f,%.0f,%.0f)",
                LOG_TAG, gunshipID, ownerTeam, gx, gy, gz))
        else
            Spring.Echo(LOG_TAG, "failed to spawn sky_gunship")
        end

        if enemyTeam then
            targetID = SpawnTarget(enemyTeam, tx, tz)
            OrderAttack()
        else
            Spring.Echo(LOG_TAG, "WARNING: no second team/gaia for target")
        end
    end

    function gadget:GameFrame(frame)
        if frame % 150 ~= 0 then
            return
        end
        if gunshipID and not Spring.GetUnitIsDead(gunshipID) then
            local px, py, pz = Spring.GetUnitPosition(gunshipID)
            local hp, maxHp = Spring.GetUnitHealth(gunshipID)
            local mtd = Spring.GetUnitMoveTypeData(gunshipID)
            local moveTypeName = (type(mtd) == "table" and mtd.name) or "?"
            local targetHp = -1
            if targetID and not Spring.GetUnitIsDead(targetID) then
                targetHp = Spring.GetUnitHealth(targetID) or -1
            end
            Spring.Echo(string.format("%s status: moveType=%s hp=%.0f/%.0f pos=(%.0f,%.0f,%.0f) targetHP=%.0f",
                LOG_TAG, tostring(moveTypeName), hp or 0, maxHp or 0, px or 0, py or 0, pz or 0, targetHp))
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

??? example "`LuaUI/Widgets/air_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 09-air-unit.

    function widget:GetInfo()
        return {
            name    = "Air Unit HUD",
            desc    = "Подсказка по воздушному юниту (гоншип).",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    function widget:Initialize()
        Spring.Echo("[09-air-unit] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal = Spring.GetTeamResources(teamID, "metal") or 0
        local energy = Spring.GetTeamResources(teamID, "energy") or 0
        local seconds = Spring.GetGameSeconds() or 0

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text("Air Unit Project  |  t = " .. math.floor(seconds) .. " s", viewSizeX * 0.5, 22, 17, "cs")
        gl.Color(0.75, 0.9, 1.0, 0.95)
        gl.Text(string.format("Metal: %d    Energy: %d", math.floor(metal), math.floor(energy)),
            viewSizeX * 0.5, 48, 14, "cs")
        gl.Color(0.85, 0.85, 0.85, 0.9)
        gl.Text("sky_gunship: canFly=true, hoverAttack=true (CHoverAirMoveType), cruiseAltitude=110. /spawntarget — мишень.",
            viewSizeX * 0.5, 72, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[09-air-unit] HUD widget shutdown")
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
    -- Метаданные игры 'Air Unit Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "Air Unit Project",
        shortname   = "AIR09",
        game        = "Air Unit Project",
        shortgame   = "AIR09",
        description = "Воздушный юнит (гоншип) с MoveType Hover Air.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? example "`scripts/gunship.lua`"

    ```lua
    -- Lua Unit Script гоншипа (проект 09-air-unit).
    -- Create: Spin ротора; AimWeapon1: поворот пушки вокруг Y.

    local body = piece("body")
    local rotor = piece("rotor")
    local gun = piece("gun")

    local SIG_AIM = 2
    local AIM_SPEED = 5.0

    local function RestoreAfterDelay()
        Sleep(1500)
        Turn(gun, y_axis, 0, AIM_SPEED)
        WaitForTurn(gun, y_axis)
    end

    function script.Create()
        Spin(rotor, y_axis, math.rad(720))
    end

    function script.AimFromWeapon1()
        return gun
    end

    function script.QueryWeapon1()
        return gun
    end

    function script.AimWeapon1(heading, pitch)
        Signal(SIG_AIM)
        SetSignalMask(SIG_AIM)
        Turn(gun, y_axis, heading, AIM_SPEED)
        WaitForTurn(gun, y_axis)
        StartThread(RestoreAfterDelay)
        return true
    end

    function script.FireWeapon1()
    end

    function script.Killed(recentDamage, maxHealth)
        return -1
    end
    ```

??? example "`units/sky_gunship.lua`"

    ```lua
    -- UnitDef воздушного юнита (проект 09-air-unit).
    -- canFly = true, hoverAttack = true => IsAirUnit() и IsHoveringAirUnit()
    -- (MoveTypeFactory создаёт CHoverAirMoveType; MoveDef не требуется).
    return {
        sky_gunship = {
            name        = "sky_gunship",
            humanname   = "Sky Gunship",
            description = "Вертолёт-гоншип с вращающимся ротором и пушкой.",

            objectname  = "gunship.s3o",
            script      = "gunship.lua",

            health    = 600,
            metalcost = 220,
            energycost = 120,
            buildtime = 14,
            mass      = 300,

            sightdistance = 480,
            footprintx    = 2,
            footprintz    = 2,

            canmove       = true,
            speed         = 120,
            maxacc        = 0.35,
            maxdec        = 0.35,
            turnrate      = 2000,

            -- Воздушные поля UnitDef (см. UnitDef.cpp):
            canfly          = true,
            hoverattack     = true, -- CHoverAirMoveType + CMobileCAI (висение, стрельба в движении)
            airstrafe       = true,
            bankingallowed  = true,
            cruisealtitude  = 110,
            airhoverfactor  = -1, -- dlHoverFactor < 0: посадка разрешена

            canattack = true,
            firestate = 2,

            weapons = {
                { name = "gunship_cannon", maxangledif = 360, maindir = { 0, 0, 1 } },
            },

            collisionvolumetype    = "box",
            collisionvolumescales  = "30 16 38",
            collisionvolumeoffsets = "0 8 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "gunship",
            },
        },
    }
    ```

??? example "`units/target_dummy.lua`"

    ```lua
    -- Мишень для проверки стрельбы гоншипа (проект 09-air-unit).
    return {
        target_dummy = {
            name        = "target_dummy",
            humanname   = "Target Dummy",
            description = "Неподвижная мишень без оружия.",
            objectname  = "target_dummy.s3o",
            script      = "none.lua",
            health      = 500,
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

??? example "`weapons/gunship_cannon.lua`"

    ```lua
    -- WeaponDef пушки гоншипа (проект 09-air-unit).
    return {
        gunship_cannon = {
            name           = "Gunship Cannon",
            weapontype     = "LaserCannon",
            turret         = true,

            range          = 320,
            reloadtime     = 0.9,
            weaponvelocity = 800,
            duration       = 0.04,

            damage         = { default = 22 },
            areaofeffect   = 0,

            tolerance      = 5000,
            targetmoveerror = 0.1,
            avoidfeature   = false,

            rgbcolor       = { 0.8, 0.45, 0.2 },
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

    - [`LuaRules/Gadgets/air_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaRules/Gadgets/air_demo.lua)
    - [`LuaRules/Gadgets/unit_script.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaRules/Gadgets/unit_script.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaRules/main.lua)
    - [`LuaUI/Widgets/air_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaUI/Widgets/air_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/gamedata/modrules.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/modinfo.lua)
    - [`objects3d/gunship.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/objects3d/gunship.s3o)
    - [`objects3d/target_dummy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/objects3d/target_dummy.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/pack.sh)
    - [`scripts/gunship.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/scripts/gunship.lua)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/tools/generate_assets.py)
    - [`units/sky_gunship.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/units/sky_gunship.lua)
    - [`units/target_dummy.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/units/target_dummy.lua)
    - [`unittextures/gunship.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/unittextures/gunship.tga)
    - [`weapons/gunship_cannon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/weapons/gunship_cannon.lua)
    - [`weapons/no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/weapons/no_weapon.lua)

<div class="lesson-nav" markdown>

[← 08-infantry-unit — пехотный юнит (KBot)](08-infantry-unit.md){ .md-button }

[Далее: 10-naval-unit — морской юнит (корабль и подлодка) →](10-naval-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
