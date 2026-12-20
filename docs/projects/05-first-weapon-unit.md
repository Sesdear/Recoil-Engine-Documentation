<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 05-first-weapon-unit — первый юнит с оружием

**Каталог проекта:** [`examples/projects/05-first-weapon-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/05-first-weapon-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

## Назначение

Пример `UnitDef` + `WeaponDef` и проверки стрельбы:

- `weapons/pulse_cannon.lua` — `LaserCannon` с `range`, `reloadtime`,
  `weaponvelocity`, `damage`, `duration`, `turret`, `tolerance`;
- `units/gun_turret.lua` — статичная турель, подключающая оружие через
  `weapons = { { name = "pulse_cannon" } }`;
- `units/target_dummy.lua` — мишень на другой команде;
- гаджет спавнит турель и мишень, отдаёт приказ
  `Spring.GiveOrderToUnit(turretID, CMD.ATTACK, { targetID }, 0)` и логирует
  здоровье/состояние перезарядки; чат-команда `/spawntarget` создаёт новую
  мишень.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`.
- **Минимум две команды** (или Gaia-команда), чтобы у турели была вражеская
  цель. Если в матче только одна не-Gaia команда и Gaia отсутствует, гаджет
  выведет предупреждение и не создаст мишень.
- Python 3 + репозиторий документации — только для перегенерации ассетов.
- `zip`/`7z` для `pack.sh`.

## Структура

```text
05-first-weapon-unit/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── units/
│   ├── gun_turret.lua                # турель с weapons = pulse_cannon
│   └── target_dummy.lua              # мишень без оружия
├── weapons/
│   ├── pulse_cannon.lua              # LaserCannon
│   └── no_weapon.lua                 # noweapon-заглушка
├── objects3d/
│   ├── gun_turret.s3o
│   └── target_dummy.s3o
├── unittextures/
│   └── gun_turret.tga                # общая текстура для обеих моделей
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── weapon_demo.lua           # спавн, CMD.ATTACK, /spawntarget, лог
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── weapon_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели `gun_turret.s3o` (24×22×26 с пушкой) и `target_dummy.s3o` (18×30×18)
  и текстура `gun_turret.tga` — собственные, генерируются
  `tools/generate_assets.py` через `tools/s3o/s3o.py`.

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/gun_turret.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/target_dummy.s3o
  ```

- Справочники: [WeaponDef reference](../definitions/weapondefs/reference.md),
  [гайд по WeaponDef](../weapons/weapon-definition-guide.md),
  [типы оружия](../weapons/weapon-types.md).

## Запуск и упаковка

```bash
cp -r examples/projects/05-first-weapon-unit /path/to/engine/games/05-first-weapon-unit.sdd

cd examples/projects/05-first-weapon-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "First Weapon Unit Project 0.1.0" --map "<имя карты>"
```

Для проверки в матче с одной командой можно использовать `/give` или
подключить второго игрока/AI; также работает чат-команда `/spawntarget`.

## Разбор `WeaponDef`

`weapons/pulse_cannon.lua` (ключи приводятся `LuaParser` к нижнему регистру;
значение `weapontype` регистрозависимо и должно совпадать с
`WeaponLoader.cpp` — `"LaserCannon"`):

| Поле | Значение | Что делает |
|---|---|---|
| `weapontype` | `LaserCannon` | создаёт `CLaserCannon` (небаллистический снаряд-лазер) |
| `range` | `360` | максимальная дальность наведения (элмо) |
| `reloadtime` | `1.0` | секунд между выстрелами (начинает отсчёт с первого выстрела очереди) |
| `weaponvelocity` | `700` | скорость снаряда, элмо/с; внутренний тег `projectilespeed` (`weaponVelocity` — внешнее имя) |
| `duration` | `0.04` | визуальная длина луча LaserCannon (доля от `speed`, только визуал) |
| `damage` | `{ default = 30 }` | таблица урона по классам брони; `default` — для остальных |
| `areaofeffect` | `0` | диаметр области урона (в `WeaponDef` масштабируется на 0.5 в `DynDamageArray`) |
| `turret` | `true` | оружие наводится независимо от корпуса (`onlyForward = false`) |
| `tolerance` | `5000` | внешнее имя `maxAngle` (16-битные угловые единицы); применяется при `turret=false` |
| `targetmoveerror` | `0.1` | ошибка упреждения по движущейся цели |
| `avoidfeature` | `false` | не избегать фич (иначе снаряд может взорваться о камень) |
| `rgbcolor` | `{0.35, 0.75, 1.0}` | цвет снаряда (таблица `float3` или строка `"r g b"`) |

`units/gun_turret.lua` подключает оружие:

```lua
weapons = {
    { name = "pulse_cannon" }, -- имя WeaponDef; можно добавить maxAngleDif, mainDir и др.
},
```

`turret = true` задаётся именно в `WeaponDef`, а не в элементе `UnitDef.weapons`
(в элементе `weapons` читаются `name`, `slaveTo`, `maxAngleDif`, `mainDir`,
`badTargetCategory`, `onlyTargetCategory`, `fastAutoRetargeting` и др. —
см. `UnitDefWeapon` в `UnitDef.cpp`).

Гаджет `weapon_demo.lua`:

- выбирает владельца (первая не-Gaia команда) и врага (следующая не-Gaia
  команда, иначе Gaia);
- спавнит `gun_turret` и `target_dummy` на расстоянии 256 элмо;
- отдаёт приказ `Spring.GiveOrderToUnit(turretID, CMD.ATTACK, { targetID }, 0)`
  (для команды по объекту параметр — ID юнита; см. `CMD.ATTACK`);
- каждые 5 с логирует `Spring.GetUnitHealth` и
  `Spring.GetUnitWeaponState(turretID, 1, "reloadTime")`; если мишень
  уничтожена, спавнит новую;
- `/spawntarget` — новая мишень и повторный приказ атаки.

## Ожидаемый результат

- В логе: `spawned gun_turret ...`, `spawned target_dummy ...`,
  `GiveOrderToUnit(turret=..., CMD.ATTACK, {...}) -> true`, далее
  `GiveOrderToUnit`/`status` строки с уменьшающимся `targetHP`.
- Турель стреляет синими импульсами (`LaserCannon`) по мишени; без
  Lua-скрипта сама модель башни не вращается (см. проект 06), но движок
  наводит оружие логически и производит выстрелы.
- Мишень теряет здоровье; после смерти гаджет создаёт новую мишень.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/05-first-weapon-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля
  `WeaponDef` сверены с `rts/Sim/Weapons/WeaponDef.cpp`,
  `WeaponLoader.cpp`, `inventory/weapondefs.json`; API приказа/чтения —
  с `inventory/lua-api.json`.
- **Ассеты проверены**: `generate_assets.py` выполнен, обе модели
  провалидированы `tools/s3o/s3o.py` (0 ошибок, ожидаемое предупреждение
  `no_texture2`).
- **Упаковка проверена** (`./pack.sh sdz`, листинг архива); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: попадание/урон, наведение `LaserCannon` и
  поведение при отсутствии врага не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/05-first-weapon-unit.sdz | head -30
```

## Источники и связанные разделы

- [Как составить `WeaponDef`](../weapons/weapon-definition-guide.md)
- [Примеры оружия](../weapons/examples.md), [типы оружия](../weapons/weapon-types.md)
- [Наведение и стрельба](../weapons/targeting-and-aiming.md), [урон и броня](../weapons/damage-and-armor.md)
- [Справочник `WeaponDefs`](../definitions/weapondefs/reference.md)
- [Юниты: команды](../units/commands.md)

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/weapon_demo.lua`"

    ```lua
    -- Synced-гаджет проекта 05-first-weapon-unit.
    -- Спавнит турель gun_turret и мишень target_dummy на другой команде,
    -- отдаёт приказ CMD.ATTACK и периодически логирует здоровье/перезарядку.

    function gadget:GetInfo()
        return {
            name    = "Weapon Demo",
            desc    = "Спавнит турель и мишень, отдаёт приказ атаки и логирует стрельбу.",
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

    local LOG_TAG = "[05-first-weapon-unit]"
    local OWNER_TEAM_INDEX = 1
    local turretID = nil
    local targetID = nil
    local ownerTeam = nil
    local enemyTeam = nil
    local lastStatusFrame = -1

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
        ownerTeam = teams[OWNER_TEAM_INDEX] or teams[1]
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
        return ownerTeam, enemyTeam
    end

    local function SpawnTarget(teamID, x, z)
        local y = Spring.GetGroundHeight(x, z)
        local id = Spring.CreateUnit("target_dummy", x, y, z, 0, teamID, false, true)
        if id then
            Spring.Echo(string.format("%s spawned target_dummy unitID=%d team=%d at (%.0f,%.0f,%.0f)",
                LOG_TAG, id, teamID, x, y, z))
        end
        return id
    end

    local function OrderAttack()
        if not turretID or not targetID then
            return
        end
        if Spring.GetUnitIsDead(turretID) or Spring.GetUnitIsDead(targetID) then
            return
        end
        local ok = Spring.GiveOrderToUnit(turretID, CMD.ATTACK, { targetID }, 0)
        Spring.Echo(string.format("%s GiveOrderToUnit(turret=%d, CMD.ATTACK, {%d}) -> %s",
            LOG_TAG, turretID, targetID, tostring(ok)))
    end

    local function RespawnDemo(teamID)
        local oTeam, eTeam = PickTeams()
        if not oTeam then
            Spring.Echo(LOG_TAG, "no teams to spawn demo")
            return
        end
        ownerTeam, enemyTeam = oTeam, eTeam

        local x, _, z = Spring.GetTeamStartPosition(ownerTeam)
        if not x or not z then
            x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
        end
        local tx, tz = SnapToGrid(x - 96, z)
        local ex, ez = SnapToGrid(x + 160, z)

        turretID = Spring.CreateUnit("gun_turret", tx, Spring.GetGroundHeight(tx, tz), tz, 0, ownerTeam, false, true)
        if turretID then
            Spring.Echo(string.format("%s spawned gun_turret unitID=%d team=%d at (%.0f,%.0f,%.0f)",
                LOG_TAG, turretID, ownerTeam, tx, Spring.GetGroundHeight(tx, tz), tz))
        end

        if enemyTeam then
            targetID = SpawnTarget(enemyTeam, ex, ez)
        else
            Spring.Echo(LOG_TAG, "WARNING: no second team/gaia for enemy target; spawn skipped")
            targetID = nil
        end

        if turretID and targetID then
            OrderAttack()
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
            Spring.SendMessageToPlayer(playerID, "Нет команды для спавна мишени")
            return true
        end

        local tx, tz
        if turretID and not Spring.GetUnitIsDead(turretID) then
            local px, _, pz = Spring.GetUnitPosition(turretID)
            if px and pz then
                tx, tz = SnapToGrid(px + 200, pz)
            end
        end
        if not tx then
            local x, _, z = Spring.GetTeamStartPosition(ownerTeam or targetTeam)
            tx, tz = SnapToGrid((x or Game.mapSizeX * 0.5) + 200, z or Game.mapSizeZ * 0.5)
        end
        targetID = SpawnTarget(targetTeam, tx, tz)
        OrderAttack()
        return true
    end

    local HELP = " — заспавнить новую мишень target_dummy и приказать турели атаковать"

    function gadget:Initialize()
        gadgetHandler:AddChatAction("spawntarget", OnChatSpawnTarget, HELP)
        Script.AddActionFallback("spawntarget ", HELP)
        Spring.Echo(LOG_TAG, "gadget initialized; chat action: /spawntarget")
    end

    function gadget:GameStart()
        RespawnDemo()
    end

    function gadget:GameFrame(frame)
        if frame % 150 ~= 0 then -- каждые 5 секунд
            return
        end
        if frame == lastStatusFrame then
            return
        end
        lastStatusFrame = frame

        if not turretID or Spring.GetUnitIsDead(turretID) then
            Spring.Echo(LOG_TAG, "turret is dead or missing")
            return
        end

        local reload = Spring.GetUnitWeaponState(turretID, 1, "reloadTime") or -1
        local health, maxHealth = Spring.GetUnitHealth(turretID)
        local targetAlive = targetID and not Spring.GetUnitIsDead(targetID)
        local targetText = "none"
        if targetAlive then
            local th, thMax = Spring.GetUnitHealth(targetID)
            targetText = string.format("%.0f/%.0f", th or 0, thMax or 0)
        end
        Spring.Echo(string.format("%s status: turretHP=%.0f/%.0f reloadTime=%.2f targetHP=%s",
            LOG_TAG, health or 0, maxHealth or 0, reload, targetText))

        if not targetAlive then
            if enemyTeam then
                local px, _, pz = Spring.GetUnitPosition(turretID)
                local ex, ez = SnapToGrid((px or Game.mapSizeX * 0.5) + 200, pz or Game.mapSizeZ * 0.5)
                targetID = SpawnTarget(enemyTeam, ex, ez)
                OrderAttack()
            end
        end
    end

    function gadget:Shutdown()
        gadgetHandler:RemoveChatAction("spawntarget")
        Script.RemoveActionFallback("spawntarget ")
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

??? example "`LuaUI/Widgets/weapon_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 05-first-weapon-unit.

    function widget:GetInfo()
        return {
            name    = "Weapon Unit HUD",
            desc    = "Подсказка по турели/оружию и ресурсы команды.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    function widget:Initialize()
        Spring.Echo("[05-first-weapon-unit] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal = Spring.GetTeamResources(teamID, "metal") or 0
        local energy = Spring.GetTeamResources(teamID, "energy") or 0
        local seconds = Spring.GetGameSeconds() or 0

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text("First Weapon Unit Project  |  t = " .. math.floor(seconds) .. " s",
            viewSizeX * 0.5, 22, 17, "cs")

        gl.Color(0.75, 0.9, 1.0, 0.95)
        gl.Text(string.format("Metal: %d    Energy: %d", math.floor(metal), math.floor(energy)),
            viewSizeX * 0.5, 48, 14, "cs")

        gl.Color(0.85, 0.85, 0.85, 0.9)
        gl.Text("gun_turret стреляет pulse_cannon (LaserCannon) по target_dummy. /spawntarget — новая мишень.",
            viewSizeX * 0.5, 72, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[05-first-weapon-unit] HUD widget shutdown")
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
    -- Метаданные игры 'First Weapon Unit Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "First Weapon Unit Project",
        shortname   = "WPN05",
        game        = "First Weapon Unit Project",
        shortgame   = "WPN05",
        description = "Первый юнит с WeaponDef и проверкой стрельбы.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? example "`units/gun_turret.lua`"

    ```lua
    -- UnitDef проекта 05-first-weapon-unit: статичная турель с оружием.
    -- Оружие описано в weapons/pulse_cannon.lua и подключено через weapons.
    return {
        gun_turret = {
            name        = "gun_turret",
            humanname   = "Pulse Gun Turret",
            description = "Статичная турель с импульсной лазерной пушкой.",

            objectname  = "gun_turret.s3o",
            script      = "none.lua",

            health      = 500,
            metalcost   = 90,
            energycost  = 40,
            buildtime   = 10,
            mass        = 90,

            sightdistance = 520,
            footprintx    = 2,
            footprintz    = 2,

            canmove   = false,
            canattack = true,
            firestate = 2, -- FIREATWILL (см. CMD.FIRE_STATE)

            weapons = {
                { name = "pulse_cannon" },
            },

            collisionvolumetype    = "box",
            collisionvolumescales  = "26 22 28",
            collisionvolumeoffsets = "0 11 0",

            explodeas      = "noweapon",
            selfdestructas = "noweapon",

            customparams = {
                role = "weapon_turret",
            },
        },
    }
    ```

??? example "`units/target_dummy.lua`"

    ```lua
    -- Мишень для демонстрации стрельбы проекта 05-first-weapon-unit.
    return {
        target_dummy = {
            name        = "target_dummy",
            humanname   = "Target Dummy",
            description = "Неподвижная мишень без оружия.",

            objectname  = "target_dummy.s3o",
            script      = "none.lua",

            health      = 450,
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

??? example "`weapons/pulse_cannon.lua`"

    ```lua
    -- WeaponDef проекта 05-first-weapon-unit.
    -- Загружается basecontent gamedata/weapondefs.lua из weapons/*.lua.
    -- Ключи читаются без учёта регистра (LuaParser.SetLowerKeys); значения
    -- weapontype регистрозависимы (WeaponLoader.cpp).
    return {
        pulse_cannon = {
            name           = "Pulse Cannon",
            weapontype     = "LaserCannon",

            range          = 360,
            reloadtime     = 1.0,
            weaponvelocity = 700,
            duration       = 0.04,

            damage         = { default = 30 },
            areaofeffect   = 0,

            turret         = true,
            tolerance      = 5000,
            targetmoveerror = 0.1,
            avoidfeature   = false,

            rgbcolor       = { 0.35, 0.75, 1.0 },
        },
    }
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/weapon_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/LuaRules/Gadgets/weapon_demo.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/LuaRules/main.lua)
    - [`LuaUI/Widgets/weapon_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/LuaUI/Widgets/weapon_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/gamedata/modrules.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/modinfo.lua)
    - [`objects3d/gun_turret.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/objects3d/gun_turret.s3o)
    - [`objects3d/target_dummy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/objects3d/target_dummy.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/tools/generate_assets.py)
    - [`units/gun_turret.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/units/gun_turret.lua)
    - [`units/target_dummy.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/units/target_dummy.lua)
    - [`unittextures/gun_turret.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/unittextures/gun_turret.tga)
    - [`weapons/no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/weapons/no_weapon.lua)
    - [`weapons/pulse_cannon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/weapons/pulse_cannon.lua)

<div class="lesson-nav" markdown>

[← 04-first-unit-model — юнит с процедурной S3O-моделью](04-first-unit-model.md){ .md-button }

[Далее: 06-tank-rotating-turret — танк с вращающейся башней →](06-tank-rotating-turret.md){ .md-button .md-button--primary .lesson-next }

</div>
