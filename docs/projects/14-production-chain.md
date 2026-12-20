<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 14-production-chain — производственная цепочка

**Каталог проекта:** [`examples/projects/14-production-chain/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/14-production-chain/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): нативная экономика
`metalMake`/`energyUpkeep` и Lua-гаджет, который отслеживает цепочку
`miner → refinery → factory → heavy`, очереди заводов и блокирует заказ
продвинутого юнита до постройки шахтёра и переработчика.

## Назначение

- Показать несколько UnitDef с ролями (`pc_miner`, `pc_refinery`,
  `pc_factory`, `pc_tank`, `pc_heavy`, `pc_commander`) и нативные поля
  `metalMake`, `energyUpkeep`, `buildOptions`, `yardmap`.
- Продемонстрировать synced-гаджет, который:
  - считает производство/потребление через `Spring.GetTeamResources` и
    `Spring.GetUnitResources`;
  - следит за очередями через `Spring.GetFactoryCommandCount` и
    `Spring.GetFactoryCommands`;
  - публикует состояние в `TeamRulesParams`/`UnitRulesParams`;
  - блокирует заказ `pc_heavy` в `AllowCommand` до выполнения условия цепочки;
  - логирует события `UnitCommand` и периодические сводки.
- Показать LuaUI-виджет, читающий `RulesParams` и отображающий стадию
  цепочки, счётчики, ресурсы и статус блокировки.

## Требования

- Recoil Engine `2026.11.11` (`spring`/`spring-headless`), карта в `maps/`.
- `modinfo.lua` содержит `name = "Production Chain"`, `version = "0.1.0"`,
  `modtype = 1`; полное имя игры для `--game`/`GameType` —
  `Production Chain 0.1.0`.
- Для упаковки: `bash`, `zip` (`.sdz`) или `7z` (`.sd7`).
- Для генерации ассетов: Python 3 (только стандартная библиотека).
- Для проверки синтаксиса: `luac` (в проекте синтаксис совместим с Lua 5.1;
  системный `luac` может быть Lua 5.4).

## Структура

```text
14-production-chain/
├── modinfo.lua
├── assets.json                     # манифест процедурных моделей и TGA
├── gamedata/
│   ├── modrules.lua                # constructionDecay = false
│   ├── movedefs.lua                # ground_small
│   ├── sidedata.lua                # сторона Chain, startUnit pc_commander
│   ├── unitdefs.lua                # 6 UnitDef: commander/miner/refinery/factory/tank/heavy
│   └── weapondefs.lua              # noweapon, pc_tank_cannon, pc_heavy_cannon
├── LuaRules/
│   ├── main.lua                    # synced entry -> luagadgets/gadgets.lua (VFS.BASE)
│   ├── draw.lua                    # unsynced entry -> тот же обработчик
│   └── Gadgets/
│       └── production_chain.lua    # цепочка, RulesParams, AllowCommand, очередь
├── LuaUI/
│   ├── main.lua                    # entry -> LuaHandler/handler.lua
│   └── Widgets/
│       └── chain_hud.lua           # панель цепочки и ресурсов
├── objects3d/                      # pc_*.s3o (генерируются)
├── unittextures/
│   └── pc_unit.tga                 # генерируется
├── tools/
│   └── generate_assets.py          # генератор S3O + TGA
├── pack.sh                         # .sdz (ZIP) / .sd7 (7z/LZMA non-solid)
└── README.md
```

## Ресурсы и модели

Все модели и текстура процедурные, сторонние ассеты не используются.
`assets.json` задаёт размеры кубов (`objectname` в `gamedata/unitdefs.lua`) и
цвет `pc_unit.tga`; `tools/generate_assets.py` пишет S3O по формату
`rts/Rendering/Models/s3o.h`/`S3OParser.cpp` (заголовок 52 байта, piece 52
байта, вершина 8 × float32 с нормалью и UV, индексы int32, имя текстуры в
конце) и несжатый 32-битный TGA. Скрипт идемпотентен:

```bash
python3 tools/generate_assets.py
```

`pack.sh` сам вызывает генератор, если каталог `objects3d/` пуст.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/14-production-chain.sdz
./pack.sh sd7        # dist/14-production-chain.sd7
7z l dist/14-production-chain.sdz
```

Упакованный архив (или каталог как `.sdd`) кладётся в data-dir движка:

```bash
# пример для изолированного data-dir: $DATA_DIR/games/14-production-chain.sdz
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         --game "Production Chain 0.1.0" --map "<имя карты>"
```

Для headless-проверки можно указать `spring-headless` и start script с
`GameType=Production Chain 0.1.0`, `IsHost=1`, `OnlyLocal=1`. Сторона команды
`Chain` задаётся в `Side=Chain` (start-script) и/или берётся из
`gamedata/sidedata.lua`.

## Объяснение реализации

### Данные UnitDef, WeaponDef, MoveDef

| Юнит | Роль | Ключевые поля |
|---|---|---|
| `pc_commander` | `commander` | `builder=true`, `workerTime=25`, `buildOptions={pc_miner, pc_refinery, pc_factory}`, `speed=70` |
| `pc_miner` | `miner` | здание 2×2, `metalMake=4`, `energyUpkeep=1`, `metalStorage=200`, `energyStorage=200` |
| `pc_refinery` | `refinery` | здание 3×3, `metalMake=2`, `energyUpkeep=3`, storage 400 |
| `pc_factory` | `factory` | здание 4×4, `builder=true`, `yardMap` 4×4, `buildOptions={pc_tank, pc_heavy}` |
| `pc_tank` | `tank` | танк с `pc_tank_cannon` (`LaserCannon`), `speed=90` |
| `pc_heavy` | `heavy` | продвинутый танк с `pc_heavy_cannon`; заказ блокируется гаджетом |

Нативные `metalMake`/`energyUpkeep` читаются `UnitDef::UnitDef`
(`rts/Sim/Units/UnitDef.cpp`) и работают без Lua. Lua-надстройка не подменяет
экономику, а измеряет и публикует её, а также управляет технологической
блокировкой.

### Synced-гаджет `LuaRules/Gadgets/production_chain.lua`

1. `Initialize` печатает `[production-chain] gadget initialized`.
2. `GameStart`: если в мире ещё нет юнитов (`#Spring.GetAllUnits() == 0`),
   спавнит `pc_commander` на стартовой позиции каждой не-Gaia команды
   (`Spring.GetTeamStartPosition`, `Spring.CreateUnit`) и выдаёт 800/800
   металла/энергии. Если `basecontent`/`game_spawn.lua` уже создал юнитов по
   `sidedata.lua`, спавн пропускается, чтобы не дублировать командиров.
3. `UnitCreated`/`UnitFinished` пишут в `UnitRulesParams` роль юнита
   (`pc_role`) и признак готовности (`pc_ready`).
4. `GameFrame` раз в 15 кадров вызывает `RefreshTeam(teamID)`:
   - обходит `Spring.GetTeamUnits(teamID)`, считает готовые шахты,
     переработчики, заводы, танки и тяжёлые танки;
   - для каждого завода читает `Spring.GetFactoryCommandCount` и
     `Spring.GetFactoryCommands(unitID, 8)`, определяет число заказов
     `pc_heavy` и пишет `pc_queue_len`, `pc_queue_heavy` в
     `UnitRulesParams` завода;
   - суммирует `Spring.GetUnitResources(unitID)` (metal/energy make/use) и
     читает `Spring.GetTeamResources(teamID, "metal"/"energy")`;
   - вычисляет `stage`: 0 — нет шахтёра, 1 — есть шахтёр, 2 — шахтёр +
     переработчик, 3 — плюс завод; `pc_heavy_unlocked` = есть шахтёр и
     переработчик;
   - публикует `pc_stage`, `pc_miners`, `pc_refineries`, `pc_factories`,
     `pc_tanks`, `pc_heavies`, `pc_queue_total`, `pc_heavy_unlocked`,
     `pc_metal_prod/use`, `pc_energy_prod/use`, `pc_metal_income/expense`,
     `pc_energy_income/expense`, `pc_metal(_storage)`, `pc_energy(_storage)`
     с доступом `{ allied = true }`.
5. `AllowCommand(unitID, unitDefID, unitTeam, cmdID, ...)`: при заказе
   `cmdID == -pc_heavy.id` заново обновляет состояние команды и при
   `not heavyUnlocked` пишет `pc_last_denied` и возвращает `false`.
6. `UnitCommand`: для любых строительных приказов (`cmdID < 0`) записывает
   `pc_last_order_def` и `pc_last_order_frame` в `UnitRulesParams`.
7. `UnitDestroyed`/`UnitTaken`/`UnitGiven` сбрасывают кеш состояния команды;
   `GameFrame` раз в 300 кадров печатает сводку по командам.

Схема потока данных:

```mermaid
flowchart LR
  UD["unitdefs.lua<br/>metalMake / energyUpkeep / buildOptions"] --> ENG["Движок Recoil<br/>экономика, стройка, очереди"]
  ENG -->|"GetTeamResources,<br/>GetUnitResources,<br/>GetFactoryCommands"| G["production_chain.lua<br/>(synced gadget)"]
  G -->|"SetTeamRulesParam /<br/>SetUnitRulesParam"| RP["RulesParams<br/>pc_*"]
  G -->|"AllowCommand<br/>блок pc_heavy"| ENG
  RP -->|"GetTeamRulesParam,<br/>GetTeamResources"| W["chain_hud.lua<br/>(LuaUI widget)"]
```

### Unsynced HUD `LuaUI/Widgets/chain_hud.lua`

`DrawScreen(viewSizeX, viewSizeY)` читает `Spring.GetMyTeamID`,
`Spring.GetTeamRulesParam` и `Spring.GetTeamResources` и рисует панель
`gl.Rect`/`gl.Text`: стадию цепочки, число `miner`/`refinery`/`factory`,
`tank`/`heavy`, суммарную очередь заводов, металл/энергию с доходом/расходом и
статус `pc_heavy` (`РАЗБЛОКИРОВАН` или причина блокировки).

## Ожидаемый результат

При запуске на карте с двумя командами (или одной для одиночной проверки):

- в `infolog.txt`/stdout появляются строки `[production-chain] gadget
  initialized`, `GameStart, units: ...`, `spawned pc_commander ...` и
  периодические сводки `[production-chain] team=... stage=... miners=...
  refineries=... factories=... queue=... heavy_unlocked=...`;
- у каждой команды есть командир и 800 металла/энергии;
- в левом верхнем углу видна панель HUD с ресурсами и стадией цепочки;
- заказ `pc_heavy` на заводе до постройки `pc_miner` и `pc_refinery`
  отклоняется (`order denied: build pc_miner and pc_refinery first`), а после
  постройки обоих — принимается и появляется в очереди завода;
- после постройки завода и запуска очереди счётчики `pc_queue_total` и
  `pc_tanks`/`pc_heavies` обновляются.

Поведение в реальном матче (баланс, размещение зданий 4×4/3×3 на конкретной
карте, фактическая скорость стройки) не проверялось.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/14-production-chain.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` файлов через `luac -p` (Lua 5.4.8; код написан с
  синтаксисом, совместимым с Lua 5.1 `2026.11.11`, без битовых операторов,
  `goto`, `//` и т. п.);
- `assets.json` — корректный JSON; `tools/generate_assets.py` успешно создал
  6 S3O и `pc_unit.tga`; модель `pc_tank.s3o` проверена
  `tools/s3o/s3o_tool.py validate` (`OK: errors=0`, одно предупреждение
  `no_texture2` — движок создаёт dummy-текстуру);
- `./pack.sh sdz` создал `dist/14-production-chain.sdz`; в корне архива лежат
  `modinfo.lua`, `gamedata/`, `LuaRules/`, `LuaUI/`, `objects3d/`,
  `unittextures/` (20 файлов, `tools/` и `pack.sh` исключены);
- имена call-in (`GetInfo`, `Initialize`, `GameStart`, `GameFrame`,
  `UnitCreated`, `UnitFinished`, `UnitDestroyed`, `AllowCommand`,
  `UnitCommand`, `Shutdown`) и сигнатуры API сверены с
  `LuaGadgets/gadgets.lua`, `LuaHandleSynced.cpp`, `LuaSyncedCtrl.cpp`,
  `LuaSyncedRead.cpp` и `inventory/lua-api.json`.

Не проверялось: запуск с реальной игровой картой, фактическая экономика/баланс,
взаимодействие с `game_spawn.lua` из basecontent в рантайме, отображение
моделей/иконок, сохранение/загрузка матча.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
python3 tools/generate_assets.py
python3 ../../../tools/s3o/s3o_tool.py validate objects3d/pc_tank.s3o
./pack.sh sdz
7z l dist/14-production-chain.sdz | head -40
```

## Ограничения и риски

- `script = "none.lua"` не подключает анимации; используется
  `NullUnitScript`, как в шаблоне `rts-starter`.
- `pc_heavy` имеет команду строительства в `buildOptions` завода с самого
  начала; блокировка выполняется в `AllowCommand` (не скрытием кнопки), что
  соответствует цели показать серверную проверку заказа.
- Счётчики обновляются раз в 15 кадров; между тиками возможна задержка
  отображения.
- Нет собственных `LuaGaia`/`LuaMenu`; при необходимости добавьте их отдельно.

## Источники

Все ссылки на исходники указывают на pinned-коммит
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (тег `2026.11.11`).

- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp) — `metalMake`, `energyUpkeep`, `buildOptions`, `yardmap`, `workerTime` (`VERIFIED_SOURCE`).
- [`rts/Sim/Weapons/WeaponDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp) — теги WeaponDef (`VERIFIED_SOURCE`).
- [`rts/Sim/MoveTypes/MoveDefHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp) — формат MoveDefs (`VERIFIED_SOURCE`).
- [`rts/Sim/Misc/SideParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp) — чтение `gamedata/sidedata.lua` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `GetTeamResources`, `GetUnitResources`, `GetFactoryCommandCount`, `GetFactoryCommands` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp) — `CreateUnit`, `SetTeamRulesParam`, `SetUnitRulesParam` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp) — `AllowCommand`, `CommandFallback`, `UnitCommand` (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua) — загрузка гаджетов и поля `GetInfo` (`VERIFIED_SOURCE`).
- [`rts/System/FileSystem/ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp) — формат `modinfo.lua` (`VERIFIED_SOURCE`).

См. также шаблоны [minimal-game](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/README.md) и
[rts-starter](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md), а также
[CLI движка](../getting-started/cli.md).

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/production_chain.lua`"

    ```lua
    -- Synced-гаджет «Производственная цепочка».
    -- Отслеживает нативные производство/потребление через GetUnitResources и
    -- GetTeamResources, публикует состояние команды в RulesParams и блокирует
    -- заказ продвинутого юнита pc_heavy до постройки шахтёра + переработчика.

    function gadget:GetInfo()
        return {
            name = "Production Chain",
            desc = "Учёт цепочки шахтёр -> переработчик -> завод -> продвинутый юнит.",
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

    local LOG_TAG = "[production-chain]"
    local REFRESH_FRAMES = 15
    local SUMMARY_FRAMES = 300

    local ROLE_BY_DEF = {}
    local DEF_BY_ROLE = {}

    local function RegisterDef(role, name)
        local def = UnitDefNames[name]
        if def then
            ROLE_BY_DEF[def.id] = role
            DEF_BY_ROLE[role] = def.id
        end
    end

    RegisterDef("commander", "pc_commander")
    RegisterDef("miner", "pc_miner")
    RegisterDef("refinery", "pc_refinery")
    RegisterDef("factory", "pc_factory")
    RegisterDef("tank", "pc_tank")
    RegisterDef("heavy", "pc_heavy")

    local HEAVY_DEF_ID = DEF_BY_ROLE.heavy
    local teamState = {}

    local function NewTeamState()
        return {
            miners = 0,
            refineries = 0,
            factories = 0,
            tanks = 0,
            heavies = 0,
            queueTotal = 0,
            heavyUnlocked = false,
            stage = 0,
        }
    end

    local function GetTeamState(teamID)
        local st = teamState[teamID]
        if not st then
            st = NewTeamState()
            teamState[teamID] = st
        end
        return st
    end

    local function SnapToBuildGrid(x, z)
        return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
    end

    local function SetStartingResources(teamID, metal, energy)
        Spring.SetTeamResource(teamID, "ms", metal)
        Spring.SetTeamResource(teamID, "m", 0)
        Spring.AddTeamResource(teamID, "m", metal)
        Spring.SetTeamResource(teamID, "es", energy)
        Spring.SetTeamResource(teamID, "e", 0)
        Spring.AddTeamResource(teamID, "e", energy)
    end

    local function SpawnMissingCommanders()
        local gaiaTeam = Spring.GetGaiaTeamID()
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaiaTeam then
                local units = Spring.GetTeamUnits(teamID)
                local hasCommander = false
                if units then
                    for _, unitID in ipairs(units) do
                        if Spring.GetUnitDefID(unitID) == DEF_BY_ROLE.commander then
                            hasCommander = true
                            break
                        end
                    end
                end
                if not hasCommander then
                    local x, _, z = Spring.GetTeamStartPosition(teamID)
                    if x and z then
                        x, z = SnapToBuildGrid(x, z)
                        local y = Spring.GetGroundHeight(x, z)
                        local uid = Spring.CreateUnit("pc_commander", x, y, z, "east", teamID)
                        Spring.Echo(LOG_TAG, "spawned pc_commander", uid, "for team", teamID)
                    end
                end
            end
        end
    end

    local function RefreshTeam(teamID)
        local st = GetTeamState(teamID)
        st.miners = 0
        st.refineries = 0
        st.factories = 0
        st.tanks = 0
        st.heavies = 0
        st.queueTotal = 0

        local metalProd, metalUse, energyProd, energyUse = 0, 0, 0, 0

        local units = Spring.GetTeamUnits(teamID)
        if units then
            for _, unitID in ipairs(units) do
                local defID = Spring.GetUnitDefID(unitID)
                local role = defID and ROLE_BY_DEF[defID]
                if role then
                    local beingBuilt = Spring.GetUnitIsBeingBuilt(unitID)
                    if not beingBuilt then
                        if role == "miner" then
                            st.miners = st.miners + 1
                        elseif role == "refinery" then
                            st.refineries = st.refineries + 1
                        elseif role == "factory" then
                            st.factories = st.factories + 1
                        elseif role == "tank" then
                            st.tanks = st.tanks + 1
                        elseif role == "heavy" then
                            st.heavies = st.heavies + 1
                        end
                    end

                    if role == "factory" then
                        local queueCount = Spring.GetFactoryCommandCount(unitID) or 0
                        st.queueTotal = st.queueTotal + queueCount
                        local heavyQueued = 0
                        if queueCount > 0 and HEAVY_DEF_ID then
                            local cmds = Spring.GetFactoryCommands(unitID, 8)
                            if cmds then
                                for _, cmd in ipairs(cmds) do
                                    if cmd.id == -HEAVY_DEF_ID then
                                        heavyQueued = heavyQueued + 1
                                    end
                                end
                            end
                        end
                        Spring.SetUnitRulesParam(unitID, "pc_queue_len", queueCount, { allied = true })
                        Spring.SetUnitRulesParam(unitID, "pc_queue_heavy", heavyQueued, { allied = true })
                    end
                end

                local mp, mu, ep, eu = Spring.GetUnitResources(unitID)
                if mp then
                    metalProd = metalProd + (mp or 0)
                    metalUse = metalUse + (mu or 0)
                    energyProd = energyProd + (ep or 0)
                    energyUse = energyUse + (eu or 0)
                end
            end
        end

        st.heavyUnlocked = (st.miners >= 1 and st.refineries >= 1)
        if st.factories == 0 then
            if st.refineries > 0 and st.miners > 0 then
                st.stage = 2
            elseif st.miners > 0 then
                st.stage = 1
            else
                st.stage = 0
            end
        else
            st.stage = 3
        end

        local metal, mStorage, mPull, mIncome, mExpense = Spring.GetTeamResources(teamID, "metal")
        local energy, eStorage, ePull, eIncome, eExpense = Spring.GetTeamResources(teamID, "energy")

        local params = {
            pc_stage = st.stage,
            pc_miners = st.miners,
            pc_refineries = st.refineries,
            pc_factories = st.factories,
            pc_tanks = st.tanks,
            pc_heavies = st.heavies,
            pc_queue_total = st.queueTotal,
            pc_heavy_unlocked = st.heavyUnlocked and 1 or 0,
            pc_metal_prod = metalProd,
            pc_metal_use = metalUse,
            pc_energy_prod = energyProd,
            pc_energy_use = energyUse,
            pc_metal_income = mIncome or 0,
            pc_metal_expense = mExpense or 0,
            pc_energy_income = eIncome or 0,
            pc_energy_expense = eExpense or 0,
            pc_metal = metal or 0,
            pc_metal_storage = mStorage or 0,
            pc_energy = energy or 0,
            pc_energy_storage = eStorage or 0,
        }
        for key, value in pairs(params) do
            Spring.SetTeamRulesParam(teamID, key, value, { allied = true })
        end
        return st
    end

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "gadget initialized")
    end

    function gadget:GameStart()
        local spawned = false
        if #Spring.GetAllUnits() == 0 then
            SpawnMissingCommanders()
            spawned = true
        end
        local gaiaTeam = Spring.GetGaiaTeamID()
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaiaTeam then
                if spawned then
                    SetStartingResources(teamID, 800, 800)
                end
                RefreshTeam(teamID)
            end
        end
        Spring.Echo(LOG_TAG, "GameStart, units:", #Spring.GetAllUnits())
    end

    function gadget:GameFrame(frame)
        if frame % REFRESH_FRAMES == 0 then
            local gaiaTeam = Spring.GetGaiaTeamID()
            for _, teamID in ipairs(Spring.GetTeamList()) do
                if teamID ~= gaiaTeam then
                    RefreshTeam(teamID)
                end
            end
        end
        if frame % SUMMARY_FRAMES == 0 then
            for _, teamID in ipairs(Spring.GetTeamList()) do
                local st = teamState[teamID]
                if st then
                    Spring.Echo(string.format(
                        "%s team=%d stage=%d miners=%d refineries=%d factories=%d queue=%d heavy_unlocked=%s",
                        LOG_TAG, teamID, st.stage, st.miners, st.refineries, st.factories,
                        st.queueTotal, tostring(st.heavyUnlocked)))
                end
            end
        end
    end

    function gadget:AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua)
        if HEAVY_DEF_ID and cmdID == -HEAVY_DEF_ID then
            local st = RefreshTeam(unitTeam)
            if not st.heavyUnlocked then
                Spring.SetTeamRulesParam(unitTeam, "pc_last_denied", Spring.GetGameFrame(), { allied = true })
                Spring.Echo(LOG_TAG, "order denied: build pc_miner and pc_refinery first")
                return false
            end
        end
        return true
    end

    function gadget:UnitCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
        if cmdID and cmdID < 0 then
            Spring.SetUnitRulesParam(unitID, "pc_last_order_def", -cmdID, { allied = true })
            Spring.SetUnitRulesParam(unitID, "pc_last_order_frame", Spring.GetGameFrame(), { allied = true })
        end
    end

    function gadget:UnitCreated(unitID, unitDefID, unitTeam)
        local role = ROLE_BY_DEF[unitDefID]
        if role then
            Spring.SetUnitRulesParam(unitID, "pc_role", role, { allied = true })
        end
    end

    function gadget:UnitFinished(unitID, unitDefID, unitTeam)
        local role = ROLE_BY_DEF[unitDefID]
        if role then
            Spring.SetUnitRulesParam(unitID, "pc_role", role, { allied = true })
            Spring.SetUnitRulesParam(unitID, "pc_ready", 1, { allied = true })
        end
        RefreshTeam(unitTeam)
    end

    function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
        teamState[unitTeam] = nil
    end

    function gadget:UnitTaken(unitID, unitDefID, unitTeam, newTeam)
        teamState[unitTeam] = nil
        teamState[newTeam] = nil
    end

    function gadget:UnitGiven(unitID, unitDefID, unitTeam, oldTeam)
        teamState[unitTeam] = nil
        teamState[oldTeam] = nil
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

??? example "`LuaUI/Widgets/chain_hud.lua`"

    ```lua
    -- Unsynced HUD проекта «Производственная цепочка».
    -- Показывает ресурсы, стадию цепочки, счётчики, очереди заводов и статус
    -- блокировки продвинутого юнита (данные из RulesParams synced-гаджета).

    function widget:GetInfo()
        return {
            name = "Chain HUD",
            desc = "Панель производственной цепочки и ресурсов команды.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    local STAGE_NAMES = {
        [0] = "нет шахтёра",
        [1] = "добыча (miner)",
        [2] = "переработка (refinery)",
        [3] = "производство (factory)",
    }

    local function GetNum(teamID, name, default)
        local value = Spring.GetTeamRulesParam(teamID, name)
        if type(value) == "number" then
            return value
        end
        return default or 0
    end

    function widget:Initialize()
        Spring.Echo("[production-chain] HUD initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        if not teamID then
            return
        end

        local stage = math.floor(GetNum(teamID, "pc_stage", 0))
        local unlocked = GetNum(teamID, "pc_heavy_unlocked", 0) > 0.5
        local metal, mStore, mPull, mIncome, mExpense = Spring.GetTeamResources(teamID, "metal")
        local energy, eStore, ePull, eIncome, eExpense = Spring.GetTeamResources(teamID, "energy")

        local lines = {
            string.format("Цепочка: стадия %d — %s", stage, STAGE_NAMES[stage] or "?"),
            string.format("Miner: %d  Refinery: %d  Factory: %d",
                math.floor(GetNum(teamID, "pc_miners", 0)),
                math.floor(GetNum(teamID, "pc_refineries", 0)),
                math.floor(GetNum(teamID, "pc_factories", 0))),
            string.format("Tank: %d  Heavy: %d  Очередь заводов: %d",
                math.floor(GetNum(teamID, "pc_tanks", 0)),
                math.floor(GetNum(teamID, "pc_heavies", 0)),
                math.floor(GetNum(teamID, "pc_queue_total", 0))),
            string.format("Metal: %.0f/%.0f  (+%.1f/s, расход %.1f/s)",
                metal or 0, mStore or 0, mIncome or 0, mExpense or 0),
            string.format("Energy: %.0f/%.0f  (+%.1f/s, расход %.1f/s)",
                energy or 0, eStore or 0, eIncome or 0, eExpense or 0),
            string.format("pc_heavy: %s", unlocked and "РАЗБЛОКИРОВАН" or "заблокирован (нужны miner + refinery)"),
        }

        local panelW, panelH = 560, 24 + #lines * 22
        local x, y = 16, viewSizeY - panelH - 16
        gl.Color(0.03, 0.05, 0.08, 0.72)
        gl.Rect(x, y, x + panelW, y + panelH)
        gl.Color(0.55, 0.85, 1.0, 0.9)
        gl.Rect(x, y + panelH - 2, x + panelW, y + panelH)

        gl.Color(0.95, 0.97, 1.0, 0.95)
        for i, line in ipairs(lines) do
            local color = (i == 6 and unlocked) and { 0.55, 1.0, 0.65, 1.0 } or { 0.92, 0.95, 1.0, 0.95 }
            gl.Color(color)
            gl.Text(line, x + 12, y + panelH - 18 - (i - 1) * 22, 14, "do")
        end
    end

    function widget:Shutdown()
        Spring.Echo("[production-chain] HUD shutdown")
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
    -- Правила матча (CModInfo::Init, rts/Sim/Misc/ModInfo.cpp).
    return {
        construction = {
            constructionDecay = false,
        },
    }
    ```

??? example "`gamedata/movedefs.lua`"

    ```lua
    -- MoveDef-таблица (rts/Sim/MoveTypes/MoveDefHandler.cpp).
    return {
        {
            name = "ground_small",
            footprintx = 2,
            footprintz = 2,
            maxslope = 30,
            maxwaterdepth = 12,
            speedmodclass = 0, -- Tank
            crushstrength = 0,
        },
    }
    ```

??? example "`gamedata/sidedata.lua`"

    ```lua
    -- Сторона читается SideParser (rts/Sim/Misc/SideParser.cpp) из
    -- gamedata/sidedata.lua (не sides.lua). startUnit используется
    -- base-content гаджетом game_spawn.lua и нашим гаджетом как fallback.
    return {
        {
            name = "Chain",
            startUnit = "pc_commander",
        },
    }
    ```

??? example "`gamedata/unitdefs.lua`"

    ```lua
    -- UnitDef-таблица проекта «Производственная цепочка».
    -- Поля читаются UnitDef::UnitDef (rts/Sim/Units/UnitDef.cpp).
    -- Нативные metalMake/energyUpkeep задают базовую экономику; Lua-гаджет
    -- отслеживает цепочку и блокирует продвинутый юнит до постройки refinery.
    local unitDefs = {
        pc_commander = {
            name = "Chain Commander",
            description = "Мобильный командир-строитель. Строит шахтёр, переработчик и завод.",
            objectname = "pc_commander.s3o",
            script = "none.lua",
            health = 900,
            metalcost = 100,
            energycost = 100,
            buildtime = 100,
            builddistance = 160,
            workertime = 25,
            buildoptions = { "pc_miner", "pc_refinery", "pc_factory" },
            canmove = true,
            speed = 70,
            turnrate = 700,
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
            sightdistance = 450,
            collisionvolumescales = "26 24 32",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                chainRole = "commander",
                chainTier = "0",
            },
        },

        pc_miner = {
            name = "Chain Miner",
            description = "Шахта 2x2: +4 металла/с (metalMake), -1 энергии/с (energyUpkeep).",
            objectname = "pc_miner.s3o",
            script = "none.lua",
            health = 500,
            metalcost = 90,
            energycost = 70,
            buildtime = 120,
            canmove = false,
            builder = false,
            footprintx = 2,
            footprintz = 2,
            yardmap = "oooo",
            metalmake = 4,
            energyupkeep = 1,
            metalstorage = 200,
            energystorage = 200,
            sightdistance = 250,
            collisionvolumescales = "44 28 44",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                chainRole = "miner",
                chainTier = "1",
            },
        },

        pc_refinery = {
            name = "Chain Refinery",
            description = "Переработчик 3x3: +2 металла/с (metalMake), -3 энергии/с (energyUpkeep). Открывает продвинутого юнита.",
            objectname = "pc_refinery.s3o",
            script = "none.lua",
            health = 900,
            metalcost = 180,
            energycost = 140,
            buildtime = 220,
            canmove = false,
            builder = false,
            footprintx = 3,
            footprintz = 3,
            yardmap = "ooo ooo ooo",
            metalmake = 2,
            energyupkeep = 3,
            metalstorage = 400,
            energystorage = 400,
            sightdistance = 300,
            collisionvolumescales = "72 40 72",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                chainRole = "refinery",
                chainTier = "2",
            },
        },

        pc_factory = {
            name = "Chain Factory",
            description = "Завод 4x4: производит Chain Tank и (после переработчика) Chain Heavy.",
            objectname = "pc_factory.s3o",
            script = "none.lua",
            health = 1400,
            metalcost = 320,
            energycost = 280,
            buildtime = 380,
            canmove = false,
            builder = true,
            workertime = 25,
            builddistance = 180,
            footprintx = 4,
            footprintz = 4,
            yardmap = "oooo oooo oooo oooo",
            buildoptions = { "pc_tank", "pc_heavy" },
            canattack = false,
            sightdistance = 380,
            shownanospray = true,
            collisionvolumescales = "96 50 120",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                chainRole = "factory",
                chainTier = "2",
            },
        },

        pc_tank = {
            name = "Chain Tank",
            description = "Базовый танк завода, вооружён pc_tank_cannon.",
            objectname = "pc_tank.s3o",
            script = "none.lua",
            health = 420,
            metalcost = 130,
            energycost = 120,
            buildtime = 150,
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
                { name = "pc_tank_cannon" },
            },
            sightdistance = 450,
            collisionvolumescales = "32 18 40",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                chainRole = "tank",
                chainTier = "2",
            },
        },

        pc_heavy = {
            name = "Chain Heavy",
            description = "Продвинутый танк; заказ блокируется до постройки шахтёра и переработчика.",
            objectname = "pc_heavy.s3o",
            script = "none.lua",
            health = 900,
            metalcost = 320,
            energycost = 280,
            buildtime = 360,
            canmove = true,
            speed = 60,
            turnrate = 500,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = {
                { name = "pc_heavy_cannon" },
            },
            sightdistance = 500,
            collisionvolumescales = "40 24 50",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                chainRole = "heavy",
                chainTier = "3",
                requiresChain = "refinery",
            },
        },
    }

    return unitDefs
    ```

??? example "`gamedata/weapondefs.lua`"

    ```lua
    -- WeaponDef-таблица (WeaponDef.cpp; регистр weaponType важен).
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

        pc_tank_cannon = {
            weapontype = "LaserCannon",
            name = "Chain Tank Cannon",
            range = 310,
            reloadtime = 1.0,
            weaponvelocity = 850,
            duration = 0.03,
            damage = { default = 38 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[0.45 0.8 1.0]],
        },

        pc_heavy_cannon = {
            weapontype = "LaserCannon",
            name = "Chain Heavy Cannon",
            range = 360,
            reloadtime = 1.3,
            weaponvelocity = 900,
            duration = 0.04,
            damage = { default = 85 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[1.0 0.55 0.25]],
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    -- Метаданные игры «Производственная цепочка» для Recoil Engine 2026.11.11.
    -- Обязательные поля modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "Production Chain",
        shortname   = "PCHAIN",
        game        = "Production Chain",
        shortgame   = "PCHAIN",
        description = "Производственная цепочка: шахтёр -> переработчик -> завод -> продвинутый юнит.",
        version     = "0.1.0",
        modtype     = 1, -- primary game

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/production_chain.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/LuaRules/Gadgets/production_chain.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/LuaRules/main.lua)
    - [`LuaUI/Widgets/chain_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/LuaUI/Widgets/chain_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/gamedata/movedefs.lua)
    - [`gamedata/sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/gamedata/sidedata.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/modinfo.lua)
    - [`objects3d/pc_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_commander.s3o)
    - [`objects3d/pc_factory.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_factory.s3o)
    - [`objects3d/pc_heavy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_heavy.s3o)
    - [`objects3d/pc_miner.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_miner.s3o)
    - [`objects3d/pc_refinery.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_refinery.s3o)
    - [`objects3d/pc_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_tank.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/tools/generate_assets.py)
    - [`unittextures/pc_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/unittextures/pc_unit.tga)

<div class="lesson-nav" markdown>

[← 13-custom-economy — пользовательская экономика (Research Points)](13-custom-economy.md){ .md-button }

[Далее: 15-game-hud — игровой HUD на RmlUi →](15-game-hud.md){ .md-button .md-button--primary .lesson-next }

</div>
