<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 18-detection-system — система обнаружения

**Каталог проекта:** [`examples/projects/18-detection-system/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/18-detection-system/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): сочетание нативных механизмов
обнаружения (`sightDistance`/LOS, `radarDistance`, `sonarDistance`,
`stealth`, `sonarStealth`, `canCloak`) с Lua-надстройкой (автоматическая
маскировка Ghost, сенсорный пинг через `GetUnitsInCylinder`/`SetUnitCloak`,
ближние контакты через `GetUnitsInSphere`, чтение `GetUnitLosState` и
UI-индикация).

## Назначение

- Показать, какие свойства обнаружения задаются в UnitDef нативно, а какие
  добавляет Lua:
  - `det_sensor` — здание 2×2 с `radarDistance = 1500`,
    `sonarDistance = 1200`, `sightDistance = 650` и Lua-пингом радиусом 500;
  - `det_ghost` — мобильный юнит с `stealth = true`,
    `sonarStealth = true`, `canCloak = true`, `cloakCost = 1`,
    `cloakCostMoving = 2`, `minCloakDistance = 70`,
    `decloakOnFire = false`;
  - `det_builder` — строитель; `det_tank` — обычный боевой юнит (`det_laser`).
- Продемонстрировать корректные API `2026.11.11`: `Spring.SetUnitCloak`
  (не `SetUnitCloaked` — такого вызова в API нет), `Spring.SetUnitStealth`,
  `Spring.SetUnitSonarStealth`, `Spring.GetUnitIsCloaked`,
  `Spring.GetUnitLosState`, `Spring.GetUnitsInCylinder`,
  `Spring.GetUnitsInSphere`.
- Показать передачу телеметрии в UI через `TeamRulesParams`/`UnitRulesParams`
  и оверлей с F7, кольцами сенсора и статусом выбранного Ghost.

## Требования

- Recoil Engine `2026.11.11`, карта в `maps/`, полное имя игры —
  `Detection Demo 0.1.0`.
- Для демонстрации сенсорного пинга по вражескому Ghost желательно две
  команды (два игрока/клиента или стартовый скрипт с двумя командами и
  тестовым спавном); при одной команде логика и HUD также работают, но
  контактов с врагом не будет.
- `bash`, `zip`/`7z`, Python 3, `luac`.

## Структура

```text
18-detection-system/
├── modinfo.lua
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua
│   ├── sidedata.lua                # DetectDemo, startUnit det_builder
│   ├── unitdefs.lua                # builder, sensor, ghost, tank
│   └── weapondefs.lua              # noweapon, det_laser
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── detection_gadget.lua    # synced: cloak/stealth, скан, RulesParams
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── detection_widget.lua    # панель, LOS-биты, кольца (F7)
├── objects3d/                      # det_*.s3o
├── unittextures/det_unit.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

## Ресурсы и модели

Четыре S3O-модели (`det_builder.s3o`, `det_sensor.s3o`, `det_ghost.s3o`,
`det_tank.s3o`) и `det_unit.tga` генерируются процедурно из `assets.json`
скриптом `tools/generate_assets.py` (формат S3O и 32-bit TGA; сторонних
ассетов нет).

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/18-detection-system.sdz
./pack.sh sd7        # dist/18-detection-system.sd7
```

```bash
cp dist/18-detection-system.sdz "$DATA_DIR/games/"
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         --game "Detection Demo 0.1.0" --map "<имя карты>"
```

## Объяснение реализации

### Нативные механизмы Recoil

| Механизм | Где задаётся | Поведение |
|---|---|---|
| LOS (прямая видимость) | `sightDistance` в `unitDefs.lua` | Юнит виден в пределах радиуса обзора; бит `LosMask.INLOS` (`1`). |
| Радар | `radarDistance` у `det_sensor` (1500) | Даёт контакты без типа на радаре; `stealth = true` у Ghost предотвращает обнаружение радаром. |
| Сонар | `sonarDistance` у `det_sensor` (1200) | Подводное обнаружение; `sonarStealth = true` предотвращает обнаружение сонаром. |
| Маскировка (cloak) | `canCloak`, `cloakCost`, `cloakCostMoving`, `decloakOnFire` | Скрывает юнит; расходует энергию; `minCloakDistance = 70` задаёт дистанцию, ближе которой враг вызывает деклоак. |
| Биты LOS | `LosMask`: `INLOS=1`, `INRADAR=2`, `PREVLOS=4`, `CONTRADAR=8` | Читаются `Spring.GetUnitLosState(unitID, allyTeam, true)` (raw bitmask) или таблицей при `raw=false`; `Spring.SetUnitLosMask` может отключить обновление битов движком для команды, `Spring.SetUnitLosState` — выставить вручную. |

`UnitDef::UnitDef` (`rts/Sim/Units/UnitDef.cpp`) читает `radarDistance`,
`sonarDistance`, `stealth`, `sonarStealth`, `canCloak`, `cloakCost`,
`cloakCostMoving`, `decloakOnFire`; `Spring.SetUnitCloak` (документированные
режимы: `true`/`false` или число 1 — обычная маскировка, 2 — бесплатная,
3 — бесплатная без деклоака, 4 — «ультимативная»; третий аргумент меняет
`minCloakDistance`) вызывает изменение на следующем `SlowUpdate`.

### Lua-надстройка `LuaRules/Gadgets/detection_gadget.lua` (synced)

- `Initialize`: логирует запуск; `GameStart`: если мир пуст, спавнит
  `det_builder` на стартовой позиции каждой не-Gaia команды и выдаёт 900
  металла/энергии.
- `UnitFinished`: для `det_ghost` вызывает `Spring.SetUnitStealth(unitID, true)`,
  `Spring.SetUnitSonarStealth(unitID, true)`, `Spring.SetUnitCloak(unitID, true)`
  и пишет `det_role`, `det_cloaked`, `det_stealth`, `det_sonar_stealth` в
  `UnitRulesParams`; для `det_sensor` — `det_role = "sensor"` и
  `det_ping_radius = 500`.
- `UnitCloaked`/`UnitDecloaked`: обновляют `det_cloaked` (0/1).
- `GameFrame` каждые `SCAN_FRAMES = 30` кадров вызывает `ScanTeams(frame)`:
  1. Для каждого живого `det_sensor` берёт позицию
     `Spring.GetUnitPosition(sensorID)` и запрашивает
     `Spring.GetUnitsInCylinder(sx, sz, 500)` (2D-круг в плоскости XZ). Для
     каждого враждебного юнита:
     - если это Ghost (`ghostUnits[unitID]`), увеличивает
       `det_contacts` команды сенсора; если Ghost замаскирован
       (`Spring.GetUnitIsCloaked`), вызывает `Spring.SetUnitCloak(unitID, false)`
       («пинг» раскрывает маскировку). Владельцу Ghost увеличивается
       `det_ping_events`, в `UnitRulesParams` Ghost пишутся
       `det_pinged_frame`, `det_pinged_by`, `det_cloaked = 0`;
     - читает `Spring.GetUnitLosState(unitID, sensorAlly, true)` и, если
       установлен `INLOS` или `INRADAR` (проверка битов арифметикой
       `HasBit`, без оператора `&`, т. к. Lua 5.1 его не имеет), увеличивает
       `det_los_contacts`.
  2. Запрашивает `Spring.GetUnitsInSphere(sx, sy, sz, 220)` (3D-сфера) и
     считает вражеских Ghost в радиусе 220 — `det_close_contacts`.
  3. Для каждого Ghost читает `Spring.GetUnitLosState(ghostID, allyTeam, true)`
     по всем чужим allyteam, формирует строку `det_los_masks` вида
     `"allyTeam:mask,..."` и обновляет `det_cloaked`.
  4. Публикует в `TeamRulesParams` (`{ allied = true }`) поля `det_sensors`,
     `det_ghosts`, `det_cloaked`, `det_pinged`, `det_contacts`,
     `det_close_contacts`, `det_los_contacts`, `det_scan_frame`,
     `det_ping_events`; раз в 300 кадров пишет сводку в лог.

> Важно: в API `2026.11.11` нет `Spring.SetUnitCloaked` — используется
> `Spring.SetUnitCloak` (`LuaSyncedCtrl::SetUnitCloak`,
> `rts/Lua/LuaSyncedCtrl.cpp`).

### Виджет `LuaUI/Widgets/detection_widget.lua` (unsynced)

- `KeyPress` по `F7` (`Spring.GetKeyCode("f7")`) скрывает/показывает оверлей;
  состояние хранится в `Spring.SetConfigInt("detection_overlay_visible", ...)`.
- `Update` каждый кадр обновляет `cachedSelected`: имя, роль, позиция,
  `Spring.GetUnitIsCloaked`, `Spring.GetUnitLosState(unitID, allyTeam, true)`,
  `Spring.IsUnitInLos`, `Spring.IsUnitInRadar`, `det_pinged_frame`,
  `det_los_masks`, `UnitDefs[defID].radarDistance`.
- `DrawScreen` рисует панель (`gl.Rect`/`gl.Text`) со счётчиками команды и
  расшифровкой битов LOS/radar (`LOS+RADAR`, `PREVLOS`, `CONTRADAR`) через
  арифметический `HasBit`.
- `DrawWorld` (`gl.BeginEnd(GL.LINE_LOOP)`, `gl.LineWidth(2)`,
  `gl.DepthTest(false)`) рисует:
  - для выбранного `det_sensor` — голубое кольцо радиуса 500 (Lua-пинг) и
    жёлтое кольцо `UnitDefs[defID].radarDistance` (нативный радар);
  - для выбранного Ghost — малое кольцо (зелёное, если замаскирован,
    красное, если деклоакирован).

```mermaid
flowchart TB
  subgraph Native["Нативно (движок)"]
    UD["UnitDef: sightDistance, radarDistance,<br/>sonarDistance, stealth, sonarStealth, canCloak"] --> ENG["LOS / radar / sonar / cloak"]
    ENG --> L["LosMask: INLOS, INRADAR,<br/>PREVLOS, CONTRADAR"]
  end
  subgraph Lua["Lua-надстройка"]
    G["detection_gadget.lua (synced)"] -->|"SetUnitStealth/SonarStealth/Cloak"| ENG
    G -->|"GetUnitsInCylinder(500)<br/>GetUnitsInSphere(220)"| Q["Поиск контактов"]
    G -->|"GetUnitLosState(raw=true)"| L
    G -->|"TeamRulesParams / UnitRulesParams: det_*"| W["detection_widget.lua (LuaUI)"]
  end
  Q -->|"SetUnitCloak(false) при пине"| G
```

## Ожидаемый результат

- В логе: `[detection] gadget initialized`, `spawned det_builder ...`,
  `ghost configured (stealth + sonarStealth + cloak): <unitID>` после
  постройки Ghost, периодические сводки `[detection] team=... sensors=...
  ghosts=... cloaked=... contacts=... close=... los=...`.
- HUD (F7) показывает число сенсоров/Ghost/замаскированных, контакты пина,
  ближние контакты, LOS/радар-контакты, число событий пинга по Ghost и кадр
  скана; для выбранного юнита — Cloak/LOS/Radar и расшифровку
  `GetUnitLosState`, а для Ghost — строку масок по allyteam.
- В мире вокруг выбранного сенсора видны кольца 500 и `radarDistance`; вокруг
  Ghost — зелёное/красное кольцо. При приближении вражеского Ghost к сенсору
  в радиусе 500 Lua-пинг снимает маскировку (Ghost деклоакирован, у его
  команды растёт `det_ping_events`).

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/18-detection-system.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1 — битовые операции заменены арифметическим `HasBit`);
- `assets.json` и генератор: созданы 4 S3O и `det_unit.tga`;
- `./pack.sh sdz` создал `dist/18-detection-system.sdz` (18 файлов);
- сигнатуры и семантика API сверены с `LuaSyncedCtrl.cpp`
  (`SetUnitCloak`, `SetUnitStealth`, `SetUnitSonarStealth`),
  `LuaSyncedRead.cpp` (`GetUnitLosState`, `GetUnitsInCylinder`,
  `GetUnitsInSphere`, `GetUnitIsCloaked`), `LuaSyncedCtrl.cpp` (`@enum LosMask`)/inventory
  `LosMask`, `UnitDef.cpp` (`radarDistance`, `sonarDistance`, `stealth`,
  `sonarStealth`, `canCloak`, `cloakCost`).

Не проверялось: запуск с реальной игровой картой, реальная видимость/радар/сонар и деклоак в
рантайме, поведение `SetUnitCloak` на следующем `SlowUpdate`, отображение
колец на рельефе (кольца рисуются на постоянной высоте `y+3` и могут
пересекаться с землёй на склонах), работа с двумя клиентами.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/18-detection-system.sdz | head -40
```

## Ограничения и риски

- Кольца в `DrawWorld` плоские (на высоте юнита), без выборки рельефа по
  окружности; на неровной карте визуально могут «уходить» под землю.
- Сенсорный пинг — искусственное игровое правило поверх нативных
  LOS/radar/sonar; он принудительно вызывает `SetUnitCloak(false)` для
  Ghost в радиусе 500, но не отменяет `stealth`/`sonarStealth` (это разные
  свойства).
- `GetUnitLosState` в UI ограничен LOS-доступом игрока; для вражеских юнитов
  вне видимости данные могут быть неполными.
- Сканы идут раз в 30 кадров и обходят юниты в цилиндре/сфере; при большом
  числе юнитов это дополнительная нагрузка на synced-поток (для демо мала).
- `AllowUnitCloak`/`AllowUnitDecloak` не переопределяются; управление
  маскировкой выполняет движок и Lua-пинг.

## Источники

- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp) — `SetUnitCloak`, `SetUnitStealth`, `SetUnitSonarStealth`, `SetUnitLosMask`, `SetUnitLosState` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `GetUnitLosState`, `GetUnitsInCylinder`, `GetUnitsInSphere`, `GetUnitIsCloaked` (`VERIFIED_SOURCE`).
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp) — `radarDistance`, `sonarDistance`, `stealth`, `sonarStealth`, `canCloak`, `cloakCost`, `minCloakDistance`, `decloakOnFire` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2918-L2924) — биты `LosMask` (`@enum LosMask`, `VERIFIED_SOURCE`).
- [`rts/Lua/LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp) — call-in `UnitCloaked`/`UnitDecloaked` и др. (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua) — вызовы call-in гаджетов (`VERIFIED_SOURCE`).
- [`docs/lua-api/constants/losmask.md`](../lua-api/constants/losmask.md) — таблица `LosMask` в локальной документации.

См. также [CLI движка](../getting-started/cli.md) и шаблон
[rts-starter](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md).

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/detection_gadget.lua`"

    ```lua
    -- Synced-гаджет системы обнаружения.
    -- Нативные механизмы (LOS, radar, sonar, stealth, cloak) задаются в unitDefs;
    -- гаджет добавляет Lua-логику: автоматическую маскировку Ghost, периодический
    -- сенсорный "пинг" (GetUnitsInCylinder + SetUnitCloak), подсчёт ближних
    -- контактов (GetUnitsInSphere), чтение LOS/radar-битов (GetUnitLosState) и
    -- публикацию состояния команды в RulesParams для виджета.
    --
    -- Важно: в 2026.11.11 используется Spring.SetUnitCloak (не SetUnitCloaked).

    function gadget:GetInfo()
        return {
            name = "Detection System",
            desc = "Lua-сканер, маскировка Ghost и телеметрия обнаружения.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    if not gadgetHandler:IsSyncedCode() then
        return false
    end

    local LOG_TAG = "[detection]"
    local SCAN_FRAMES = 30
    local PING_RADIUS = 500
    local CLOSE_RADIUS = 220
    local SUMMARY_FRAMES = 300

    local LOS_INLOS = (LosMask and LosMask.INLOS) or 1
    local LOS_INRADAR = (LosMask and LosMask.INRADAR) or 2

    local function HasBit(value, bit)
        return math.floor((tonumber(value) or 0) / bit) % 2 >= 1
    end

    local DEF_SENSOR = UnitDefNames["det_sensor"] and UnitDefNames["det_sensor"].id
    local DEF_GHOST = UnitDefNames["det_ghost"] and UnitDefNames["det_ghost"].id

    local ROLE_BY_DEF = {}
    for name, role in pairs({
        det_builder = "builder",
        det_sensor = "sensor",
        det_ghost = "ghost",
        det_tank = "tank",
    }) do
        local def = UnitDefNames[name]
        if def then
            ROLE_BY_DEF[def.id] = role
        end
    end

    local teamState = {}
    local ghostUnits = {}
    local sensorUnits = {}

    local function GetTeamState(teamID)
        local st = teamState[teamID]
        if not st then
            st = {
                sensors = 0,
                ghosts = 0,
                cloaked = 0,
                pinged = 0,
                contacts = 0,
                closeContacts = 0,
                losContacts = 0,
                scanFrame = 0,
                pingEvents = 0,
            }
            teamState[teamID] = st
        end
        return st
    end

    local function PublishTeamState(teamID, st)
        local params = {
            det_sensors = st.sensors,
            det_ghosts = st.ghosts,
            det_cloaked = st.cloaked,
            det_pinged = st.pinged,
            det_contacts = st.contacts,
            det_close_contacts = st.closeContacts,
            det_los_contacts = st.losContacts,
            det_scan_frame = st.scanFrame,
            det_ping_events = st.pingEvents,
        }
        for key, value in pairs(params) do
            Spring.SetTeamRulesParam(teamID, key, value, { allied = true })
        end
    end

    local function Snap(x, z)
        return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
    end

    local function SetStartingResources(teamID)
        Spring.SetTeamResource(teamID, "ms", 900)
        Spring.SetTeamResource(teamID, "m", 0)
        Spring.AddTeamResource(teamID, "m", 900)
        Spring.SetTeamResource(teamID, "es", 900)
        Spring.SetTeamResource(teamID, "e", 0)
        Spring.AddTeamResource(teamID, "e", 900)
    end

    local function ConfigureUnit(unitID, unitDefID, unitTeam)
        local role = ROLE_BY_DEF[unitDefID]
        if not role then
            return
        end
        Spring.SetUnitRulesParam(unitID, "det_role", role, { allied = true })

        if role == "ghost" then
            -- Явно включаем скрытность/антисонар и маскировку через Lua API.
            Spring.SetUnitStealth(unitID, true)
            Spring.SetUnitSonarStealth(unitID, true)
            Spring.SetUnitCloak(unitID, true)
            ghostUnits[unitID] = unitTeam
            Spring.SetUnitRulesParam(unitID, "det_cloaked", 1, { allied = true })
            Spring.SetUnitRulesParam(unitID, "det_stealth", 1, { allied = true })
            Spring.SetUnitRulesParam(unitID, "det_sonar_stealth", 1, { allied = true })
            Spring.Echo(LOG_TAG, "ghost configured (stealth + sonarStealth + cloak):", unitID)
        elseif role == "sensor" then
            sensorUnits[unitID] = unitTeam
            Spring.SetUnitRulesParam(unitID, "det_ping_radius", PING_RADIUS, { allied = true })
        end
        local st = GetTeamState(unitTeam)
        PublishTeamState(unitTeam, st)
    end

    local function RefreshCounts()
        for teamID, st in pairs(teamState) do
            st.sensors = 0
            st.ghosts = 0
            st.cloaked = 0
        end
        for unitID, teamID in pairs(sensorUnits) do
            if Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
                local st = GetTeamState(teamID)
                st.sensors = st.sensors + 1
            else
                sensorUnits[unitID] = nil
            end
        end
        for unitID, teamID in pairs(ghostUnits) do
            if Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
                local st = GetTeamState(teamID)
                st.ghosts = st.ghosts + 1
                if Spring.GetUnitIsCloaked(unitID) then
                    st.cloaked = st.cloaked + 1
                end
            else
                ghostUnits[unitID] = nil
            end
        end
    end

    local function ScanTeams(frame)
        RefreshCounts()
        local allyTeams = Spring.GetAllyTeamList()

        for teamID, st in pairs(teamState) do
            st.contacts = 0
            st.closeContacts = 0
            st.losContacts = 0
            st.pinged = 0
            st.scanFrame = frame
        end

        for sensorID, sensorTeam in pairs(sensorUnits) do
            if Spring.ValidUnitID(sensorID) and not Spring.GetUnitIsDead(sensorID) then
                local sx, sy, sz = Spring.GetUnitPosition(sensorID)
                local sensorAlly = Spring.GetUnitAllyTeam(sensorID)
                if sx and sy and sz and sensorAlly then
                    local st = GetTeamState(sensorTeam)
                    local inCylinder = Spring.GetUnitsInCylinder(sx, sz, PING_RADIUS)
                    local inSphere = Spring.GetUnitsInSphere(sx, sy, sz, CLOSE_RADIUS)

                    -- 1) Сенсорный пинг: обнаруживает и деактивирует маскировку
                    --    вражеских Ghost в радиусе 500 (2D-цилиндр).
                    if inCylinder then
                        for _, unitID in ipairs(inCylinder) do
                            local unitTeam = Spring.GetUnitTeam(unitID)
                            if unitTeam and not Spring.AreTeamsAllied(sensorTeam, unitTeam) then
                                if ghostUnits[unitID] then
                                    st.contacts = st.contacts + 1
                                    if Spring.GetUnitIsCloaked(unitID) then
                                        Spring.SetUnitCloak(unitID, false)
                                        local gst = GetTeamState(unitTeam)
                                        gst.pingEvents = gst.pingEvents + 1
                                        Spring.SetUnitRulesParam(unitID, "det_pinged_frame", frame)
                                        Spring.SetUnitRulesParam(unitID, "det_pinged_by", sensorID)
                                        Spring.SetUnitRulesParam(unitID, "det_cloaked", 0, { allied = true })
                                    end
                                end

                                -- Нативное состояние LOS/radar этого юнита для команды сенсора.
                                local losMask = Spring.GetUnitLosState(unitID, sensorAlly, true) or 0
                                if HasBit(losMask, LOS_INLOS) or HasBit(losMask, LOS_INRADAR) then
                                    st.losContacts = st.losContacts + 1
                                end
                            end
                        end
                    end

                    -- 2) Ближний сферический контакт (3D): считаем вражеские Ghost
                    --    в радиусе 220 от вышки.
                    if inSphere then
                        for _, unitID in ipairs(inSphere) do
                            local unitTeam = Spring.GetUnitTeam(unitID)
                            if unitTeam and not Spring.AreTeamsAllied(sensorTeam, unitTeam) and ghostUnits[unitID] then
                                st.closeContacts = st.closeContacts + 1
                            end
                        end
                    end
                end
            end
        end

        -- 3) Сводка по маскировке и LOS-битам для каждой команды.
        for teamID, st in pairs(teamState) do
            -- Проверяем, как native LOS/radar видит наши Ghost с точки зрения
            -- каждой вражеской allyteam (только чтение, без изменения состояния).
            local ownCloaked = 0
            for unitID, gteam in pairs(ghostUnits) do
                if gteam == teamID and Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
                    local cloaked = Spring.GetUnitIsCloaked(unitID)
                    if cloaked then
                        ownCloaked = ownCloaked + 1
                    end
                    Spring.SetUnitRulesParam(unitID, "det_cloaked", cloaked and 1 or 0, { allied = true })
                    local masks = {}
                    for _, allyTeam in ipairs(allyTeams) do
                        if allyTeam ~= Spring.GetUnitAllyTeam(unitID) then
                            local mask = Spring.GetUnitLosState(unitID, allyTeam, true) or 0
                            masks[#masks + 1] = string.format("%d:%d", allyTeam, mask)
                        end
                    end
                    if #masks > 0 then
                        Spring.SetUnitRulesParam(unitID, "det_los_masks", table.concat(masks, ","), { public = true })
                    end
                end
            end
            st.cloaked = ownCloaked
            PublishTeamState(teamID, st)
        end
    end

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "gadget initialized")
    end

    function gadget:GameStart()
        if #Spring.GetAllUnits() == 0 then
            local gaiaTeam = Spring.GetGaiaTeamID()
            for _, teamID in ipairs(Spring.GetTeamList()) do
                if teamID ~= gaiaTeam then
                    local x, _, z = Spring.GetTeamStartPosition(teamID)
                    if x and z then
                        x, z = Snap(x, z)
                        local y = Spring.GetGroundHeight(x, z)
                        local uid = Spring.CreateUnit("det_builder", x, y, z, "east", teamID)
                        Spring.Echo(LOG_TAG, "spawned det_builder", uid, "for team", teamID)
                    end
                    SetStartingResources(teamID)
                    GetTeamState(teamID)
                end
            end
        end
        Spring.Echo(LOG_TAG, "GameStart, units:", #Spring.GetAllUnits())
    end

    function gadget:UnitCreated(unitID, unitDefID, unitTeam)
        if ROLE_BY_DEF[unitDefID] then
            Spring.SetUnitRulesParam(unitID, "det_role", ROLE_BY_DEF[unitDefID], { allied = true })
        end
    end

    function gadget:UnitFinished(unitID, unitDefID, unitTeam)
        ConfigureUnit(unitID, unitDefID, unitTeam)
    end

    function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
        ghostUnits[unitID] = nil
        sensorUnits[unitID] = nil
        GetTeamState(unitTeam)
    end

    function gadget:UnitTaken(unitID, unitDefID, unitTeam, newTeam)
        if ghostUnits[unitID] then
            ghostUnits[unitID] = newTeam
        elseif sensorUnits[unitID] then
            sensorUnits[unitID] = newTeam
        end
    end

    function gadget:UnitGiven(unitID, unitDefID, unitTeam, oldTeam)
        if ghostUnits[unitID] then
            ghostUnits[unitID] = unitTeam
        elseif sensorUnits[unitID] then
            sensorUnits[unitID] = unitTeam
        end
    end

    function gadget:UnitCloaked(unitID, unitDefID, unitTeam)
        if ghostUnits[unitID] then
            Spring.SetUnitRulesParam(unitID, "det_cloaked", 1, { allied = true })
        end
    end

    function gadget:UnitDecloaked(unitID, unitDefID, unitTeam)
        if ghostUnits[unitID] then
            Spring.SetUnitRulesParam(unitID, "det_cloaked", 0, { allied = true })
        end
    end

    function gadget:GameFrame(frame)
        if frame % SCAN_FRAMES == 0 then
            ScanTeams(frame)
        end
        if frame % SUMMARY_FRAMES == 0 then
            for teamID, st in pairs(teamState) do
                Spring.Echo(string.format(
                    "%s team=%d sensors=%d ghosts=%d cloaked=%d contacts=%d close=%d los=%d",
                    LOG_TAG, teamID, st.sensors, st.ghosts, st.cloaked,
                    st.contacts, st.closeContacts, st.losContacts))
            end
        end
    end

    function gadget:Shutdown()
        Spring.Echo(LOG_TAG, "gadget shutdown")
    end
    ```

??? example "`LuaRules/draw.lua`"

    ```lua
    -- Unsynced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/draw.lua).
    -- Обязательна для инициализации split-обработчика LuaRules.
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaRules/main.lua`"

    ```lua
    -- Synced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/main.lua).
    -- Обработчик гаджетов берём из basecontent (VFS.BASE -> springcontent.sdz).
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaUI/Widgets/detection_widget.lua`"

    ```lua
    -- Виджет системы обнаружения: панель телеметрии (RulesParams), состояние
    -- выбранного юнита (cloak/LOS/radar) и мировые кольца радиуса сенсора/ghost.
    -- F7 скрывает/показывает оверлей (состояние хранится в конфиге).

    function widget:GetInfo()
        return {
            name = "Detection Overlay",
            desc = "Индикация обнаружения, маскировки и радиусов сенсора (F7).",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 5,
            enabled = true,
        }
    end

    local CONFIG_KEY = "detection_overlay_visible"
    local LOS_INLOS = (LosMask and LosMask.INLOS) or 1
    local LOS_INRADAR = (LosMask and LosMask.INRADAR) or 2
    local LOS_PREVLOS = (LosMask and LosMask.PREVLOS) or 4
    local LOS_CONTRADAR = (LosMask and LosMask.CONTRADAR) or 8

    local visible = true
    local toggleKey = nil
    local cachedSelected = nil

    local function GetNum(teamID, name, default)
        local value = Spring.GetTeamRulesParam(teamID, name)
        if type(value) == "number" then
            return value
        end
        return default or 0
    end

    local function HasBit(value, bit)
        return math.floor((tonumber(value) or 0) / bit) % 2 >= 1
    end

    local function DecodeLos(mask)
        mask = tonumber(mask) or 0
        local parts = {}
        if HasBit(mask, LOS_INLOS) then parts[#parts + 1] = "LOS" end
        if HasBit(mask, LOS_INRADAR) then parts[#parts + 1] = "RADAR" end
        if HasBit(mask, LOS_PREVLOS) then parts[#parts + 1] = "PREVLOS" end
        if HasBit(mask, LOS_CONTRADAR) then parts[#parts + 1] = "CONTRADAR" end
        if #parts == 0 then parts[1] = "нет" end
        return table.concat(parts, "+")
    end

    local function DrawGroundCircle(x, y, z, radius, segments)
        if radius <= 0 then
            return
        end
        segments = segments or 48
        gl.BeginEnd(GL.LINE_LOOP, function()
            for i = 0, segments - 1 do
                local a = (i / segments) * math.pi * 2
                gl.Vertex(x + math.cos(a) * radius, y, z + math.sin(a) * radius)
            end
        end)
    end

    function widget:Initialize()
        visible = Spring.GetConfigInt(CONFIG_KEY, 1) ~= 0
        toggleKey = Spring.GetKeyCode("f7")
        Spring.Echo("[detection] overlay widget initialized (F7 toggles)")
    end

    function widget:Shutdown()
        Spring.Echo("[detection] overlay widget shutdown")
    end

    function widget:KeyPress(key, mods, isRepeat)
        if key == toggleKey and not isRepeat then
            visible = not visible
            Spring.SetConfigInt(CONFIG_KEY, visible and 1 or 0)
            return true
        end
        return false
    end

    local function RefreshSelected()
        local selected = Spring.GetSelectedUnits()
        if not selected or #selected == 0 then
            cachedSelected = nil
            return
        end
        local unitID = selected[1]
        local defID = Spring.GetUnitDefID(unitID)
        local ud = defID and UnitDefs[defID] or nil
        local x, y, z = Spring.GetUnitPosition(unitID)
        local allyTeam = Spring.GetMyAllyTeamID()
        local losMask = Spring.GetUnitLosState(unitID, allyTeam, true) or 0
        local cloaked = Spring.GetUnitIsCloaked(unitID)
        local name = ud and (ud.humanName or ud.name) or ("#" .. tostring(unitID))
        local role = Spring.GetUnitRulesParam(unitID, "det_role")
        cachedSelected = {
            unitID = unitID,
            name = name,
            role = role or (ud and ud.customParams and ud.customParams.detectRole) or "?",
            x = x or 0, y = y or 0, z = z or 0,
            cloaked = cloaked and true or false,
            losMask = losMask,
            inLos = Spring.IsUnitInLos(unitID, allyTeam) and true or false,
            inRadar = Spring.IsUnitInRadar(unitID, allyTeam) and true or false,
            defID = defID,
            isSensor = (role == "sensor") or (ud and ud.customParams and ud.customParams.detectRole == "sensor") or false,
            defRadar = ud and ud.radarDistance or 0,
            pingedFrame = Spring.GetUnitRulesParam(unitID, "det_pinged_frame"),
            losMasks = Spring.GetUnitRulesParam(unitID, "det_los_masks"),
        }
    end

    function widget:Update(dt)
        if not visible then
            return
        end
        RefreshSelected()
    end

    function widget:DrawWorld()
        if not visible or not cachedSelected then
            return
        end
        local sel = cachedSelected
        local y = sel.y + 3

        gl.LineWidth(2.0)
        gl.DepthTest(false)

        if sel.isSensor then
            gl.Color(0.25, 0.95, 1.0, 0.85)
            DrawGroundCircle(sel.x, y, sel.z, 500)
            if sel.defRadar and sel.defRadar > 0 then
                gl.Color(1.0, 0.85, 0.25, 0.65)
                DrawGroundCircle(sel.x, y, sel.z, sel.defRadar, 64)
            end
        elseif sel.role == "ghost" then
            if sel.cloaked then
                gl.Color(0.35, 1.0, 0.55, 0.95)
            else
                gl.Color(1.0, 0.35, 0.35, 0.95)
            end
            DrawGroundCircle(sel.x, y, sel.z, 34, 32)
        end

        gl.LineWidth(1.0)
        gl.Color(1, 1, 1, 1)
        gl.DepthTest(false)
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        if not visible then
            return
        end
        local teamID = Spring.GetMyTeamID()
        if not teamID then
            return
        end

        local lines = {
            "Обнаружение (F7)",
            string.format("Сенсоры: %d  Ghost: %d  В маскировке: %d",
                math.floor(GetNum(teamID, "det_sensors")),
                math.floor(GetNum(teamID, "det_ghosts")),
                math.floor(GetNum(teamID, "det_cloaked"))),
            string.format("Контакты пина: %d  Ближние: %d  LOS/радар: %d",
                math.floor(GetNum(teamID, "det_contacts")),
                math.floor(GetNum(teamID, "det_close_contacts")),
                math.floor(GetNum(teamID, "det_los_contacts"))),
            string.format("Событий пинга по нашим Ghost: %d  кадр скана: %d",
                math.floor(GetNum(teamID, "det_ping_events")),
                math.floor(GetNum(teamID, "det_scan_frame"))),
        }

        if cachedSelected then
            local sel = cachedSelected
            lines[#lines + 1] = string.format("Выбран: %s [%s]", sel.name, tostring(sel.role))
            lines[#lines + 1] = string.format("Cloak: %s   LOS: %s   Radar: %s",
                sel.cloaked and "да" or "нет",
                sel.inLos and "да" or "нет",
                sel.inRadar and "да" or "нет")
            lines[#lines + 1] = string.format("GetUnitLosState: %s", DecodeLos(sel.losMask))
            if sel.role == "ghost" and sel.losMasks then
                lines[#lines + 1] = "Маски по allyteam: " .. tostring(sel.losMasks)
            end
            if sel.role == "sensor" then
                lines[#lines + 1] = string.format("Радиусы: Lua-пинг 500, radar %d",
                    math.floor(sel.defRadar or 0))
            end
        else
            lines[#lines + 1] = "Выберите Ghost или Sensor для деталей."
        end

        local panelW, panelH = 520, 18 + #lines * 21
        local x, y = 16, viewSizeY - panelH - 16
        gl.Color(0.02, 0.07, 0.08, 0.78)
        gl.Rect(x, y, x + panelW, y + panelH)
        gl.Color(0.25, 0.8, 0.75, 0.9)
        gl.Rect(x, y + panelH - 2, x + panelW, y + panelH)
        for i, line in ipairs(lines) do
            if i == 1 then
                gl.Color(0.65, 1.0, 0.92, 0.98)
            elseif string.find(line, "Выбран", 1, true) then
                gl.Color(1.0, 0.95, 0.7, 0.95)
            else
                gl.Color(0.9, 0.97, 0.96, 0.94)
            end
            gl.Text(line, x + 12, y + panelH - 20 - (i - 1) * 21, i == 1 and 15 or 13, "so")
        end
    end
    ```

??? example "`LuaUI/main.lua`"

    ```lua
    --------------------------------------------------------------------------------
    -- Точка входа LuaUI шаблона RTS Starter.
    -- Адаптировано из RecoilExampleMod и basecontent:
    --   rts/Lua/LuaUI.cpp
    --   cont/base/springcontent/LuaHandler/handler.lua
    -- Виджеты находятся в LuaUI/Widgets/*.lua.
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

    VFS.Include("LuaHandler/Utilities/utils.lua", nil, VFS.DEF_MODE)
    include "LuaHandler/handler.lua"

    Spring.Log(LUA_NAME, "info", LUA_VERSION .. " (" .. _VERSION .. ")")
    ```

??? example "`gamedata/modrules.lua`"

    ```lua
    return {
        construction = {
            constructionDecay = false,
        },
    }
    ```

??? example "`gamedata/movedefs.lua`"

    ```lua
    return {
        {
            name = "ground_small",
            footprintx = 2,
            footprintz = 2,
            maxslope = 30,
            maxwaterdepth = 12,
            speedmodclass = 0,
            crushstrength = 0,
        },
    }
    ```

??? example "`gamedata/sidedata.lua`"

    ```lua
    return {
        {
            name = "DetectDemo",
            startUnit = "det_builder",
        },
    }
    ```

??? example "`gamedata/unitdefs.lua`"

    ```lua
    -- Юниты демо обнаружения:
    --   det_builder — строитель;
    --   det_sensor  — вышка с нативными radardistance/sonardistance;
    --   det_ghost   — скрытный юнит (stealth, sonarStealth, canCloak);
    --   det_tank    — обычный боевой юнит.
    local unitDefs = {
        det_builder = {
            name = "Detection Builder",
            description = "Строитель: Sensor, Ghost, Tank.",
            objectname = "det_builder.s3o",
            script = "none.lua",
            health = 700,
            metalcost = 100,
            energycost = 100,
            buildtime = 100,
            builddistance = 150,
            workertime = 25,
            buildoptions = { "det_sensor", "det_ghost", "det_tank" },
            canmove = true,
            speed = 75,
            turnrate = 800,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = false,
            canguard = true,
            canpatrol = true,
            canrepair = true,
            canreclaim = true,
            canassist = true,
            shownanospray = true,
            sightdistance = 420,
            collisionvolumescales = "26 24 32",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                detectRole = "builder",
            },
        },

        det_sensor = {
            name = "Detection Sensor",
            description = "Вышка 2x2: нативные radar 1500 и sonar 1200, плюс Lua-пинг 500.",
            objectname = "det_sensor.s3o",
            script = "none.lua",
            health = 900,
            metalcost = 160,
            energycost = 120,
            buildtime = 200,
            canmove = false,
            builder = false,
            footprintx = 2,
            footprintz = 2,
            yardmap = "oooo",
            sightdistance = 650,
            radardistance = 1500,
            sonardistance = 1200,
            energystorage = 300,
            metalstorage = 300,
            collisionvolumescales = "44 40 44",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                detectRole = "sensor",
                pingRadius = "500",
            },
        },

        det_ghost = {
            name = "Detection Ghost",
            description = "Скрытный разведчик: stealth, sonarStealth, canCloak (cloakCost 1, minCloakDistance 70).",
            objectname = "det_ghost.s3o",
            script = "none.lua",
            health = 220,
            metalcost = 90,
            energycost = 90,
            buildtime = 100,
            canmove = true,
            speed = 95,
            turnrate = 900,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = false,
            canguard = true,
            canpatrol = true,
            stealth = true,
            sonarstealth = true,
            cancloak = true,
            cloakcost = 1,
            cloakcostmoving = 2,
            decloakonfire = false,
            mincloakdistance = 70,
            sightdistance = 350,
            collisionvolumescales = "24 16 30",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                detectRole = "ghost",
            },
        },

        det_tank = {
            name = "Detection Tank",
            description = "Обычный танк с det_laser; полезен как второй тип контакта.",
            objectname = "det_tank.s3o",
            script = "none.lua",
            health = 480,
            metalcost = 140,
            energycost = 120,
            buildtime = 160,
            canmove = true,
            speed = 90,
            turnrate = 700,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = {
                { name = "det_laser" },
            },
            sightdistance = 460,
            radardistance = 0,
            collisionvolumescales = "32 18 40",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                detectRole = "tank",
            },
        },
    }

    return unitDefs
    ```

??? example "`gamedata/weapondefs.lua`"

    ```lua
    return {
        noweapon = {
            weapontype = "Cannon",
            name = "No Weapon",
            range = 1,
            reloadtime = 1.0,
            damage = { default = 0 },
            weaponvelocity = 100,
            size = 1,
            rgbcolor = [[0.2 0.2 0.2]],
        },

        det_laser = {
            weapontype = "LaserCannon",
            name = "Detection Demo Laser",
            range = 310,
            reloadtime = 1.1,
            weaponvelocity = 820,
            duration = 0.03,
            damage = { default = 42 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[0.4 0.95 0.8]],
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    local modinfo = {
        name        = "Detection Demo",
        shortname   = "DETECT",
        game        = "Detection Demo",
        shortgame   = "DETECT",
        description = "Система обнаружения: скрытность, маскировка, радар/сонар и Lua-сканер.",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/detection_gadget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/LuaRules/Gadgets/detection_gadget.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/LuaRules/main.lua)
    - [`LuaUI/Widgets/detection_widget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/LuaUI/Widgets/detection_widget.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/gamedata/movedefs.lua)
    - [`gamedata/sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/gamedata/sidedata.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/modinfo.lua)
    - [`objects3d/det_builder.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/objects3d/det_builder.s3o)
    - [`objects3d/det_ghost.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/objects3d/det_ghost.s3o)
    - [`objects3d/det_sensor.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/objects3d/det_sensor.s3o)
    - [`objects3d/det_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/objects3d/det_tank.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/tools/generate_assets.py)
    - [`unittextures/det_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/unittextures/det_unit.tga)

<div class="lesson-nav" markdown>

[← 17-custom-gadget — пользовательский Gadget и синхронизация состояния в UI](17-custom-gadget.md){ .md-button }

[Далее: 19-custom-command — пользовательская игровая команда →](19-custom-command.md){ .md-button .md-button--primary .lesson-next }

</div>
