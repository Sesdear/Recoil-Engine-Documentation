<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 21-tech-tree — технологическое дерево

**Каталог проекта:** [`examples/projects/21-tech-tree/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/21-tech-tree/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): исследование в
`tech_lab` открывает продвинутого юнита `tech_heavy` — динамически
добавляет команду строительства в меню командира через
`Spring.InsertUnitCmdDesc` с отрицательным `id`, обновляет описание
исследования через `EditUnitCmdDesc`, проверяет условия и стоимость в
`AllowCommand`/`CommandFallback` и показывает прогресс в UI.

## Назначение

- Показать технологическую зависимость от здания: исследование выполняется
  командой на `tech_lab`, прогресс идёт только при наличии хотя бы одной
  живой (достроенной) `tech_lab`; при потере лаборатории исследование
  ставится на паузу (`tech_state = 3`).
- Продемонстрировать открытие `buildOptions` во время матча без правки
  UnitDef: команда с `id = -UnitDefNames["tech_heavy"].id` вставляется
  `Spring.InsertUnitCmdDesc` в `tech_commander`; в `CommandAI.cpp`
  `InsertCommandDescription` вызывает `HandleBuildOptionInsertion(cmdId)`,
  который добавляет отрицательный `id` в `CBuilderCAI::buildOptions`.
- Показать стоимость и прогресс: 150 metal + 150 energy, 20 секунд
  (600 кадров при 30 fps), публикация `tech_progress`, `tech_state`,
  `tech_unlocked`, `tech_labs`, `tech_cost_*` в `TeamRulesParams` и полоса
  прогресса в виджете.
- Показать серверную блокировку заказа `tech_heavy` до исследования через
  `AllowCommand`.

## Требования

- Recoil Engine `2026.11.11`, карта в `maps/`, полное имя игры —
  `Tech Tree Demo 0.1.0`.
- `bash`, `zip`/`7z`, Python 3, `luac`.

## Структура

```text
21-tech-tree/
├── modinfo.lua
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua                # ground_small
│   ├── sidedata.lua                # TechDemo, startUnit tech_commander
│   ├── unitdefs.lua                # commander, generator, lab, tank, heavy
│   └── weapondefs.lua              # noweapon, tech_cannon, tech_heavy_cannon
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── tech_tree_gadget.lua    # исследование, прогресс, открытие buildOptions
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── tech_widget.lua         # панель прогресса Tech Heavy
├── objects3d/                      # tech_*.s3o
├── unittextures/tech_unit.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

## Ресурсы и модели

Пять S3O-моделей (`tech_commander`, `tech_generator`, `tech_lab`,
`tech_tank`, `tech_heavy`) и `tech_unit.tga` генерируются из `assets.json`
скриптом `tools/generate_assets.py` (формат S3O по `s3o.h`/`S3OParser.cpp`,
TGA 32-bit BGRA). Сторонние файлы не используются.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/21-tech-tree.sdz
./pack.sh sd7        # dist/21-tech-tree.sd7
```

```bash
cp dist/21-tech-tree.sdz "$DATA_DIR/games/"
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         --game "Tech Tree Demo 0.1.0" --map "<имя карты>"
```

## Объяснение реализации

### Юниты и оружие

| UnitDef | Роль | Ключевое |
|---|---|---|
| `tech_commander` | строитель | `buildOptions = {tech_generator, tech_lab, tech_tank}`; `tech_heavy` изначально отсутствует |
| `tech_generator` | экономика | 2×2, `metalMake=2`, `energyMake=7`, storage 500 |
| `tech_lab` | лаборатория | 2×2, `customParams.isLab = "1"`; получает команду исследования |
| `tech_tank` | базовый юнит | `tech_cannon` (`LaserCannon`, 36 урона) |
| `tech_heavy` | продвинутый юнит | `tech_heavy_cannon` (95 урона); `customParams.tech = "heavy"` |

### Synced-гаджет `tech_tree_gadget.lua`

- `Initialize`: `gadgetHandler:RegisterCMDID(CMD_RESEARCH)` для
  `CMD_RESEARCH = 34100`.
- `GameStart`: если мир пуст, создаёт `tech_commander` на стартовой позиции
  каждой не-Gaia команды и выдаёт 1000/1000 metal/energy; для уже
  существующих командиров вызывает `EnsureDescs`/`PublishTeam` (совместимость
  с `game_spawn.lua`).
- `EnsureDescs(unitID, unitDefID, unitTeam)`:
  - для `tech_lab` вставляет описание `CMD_RESEARCH`
    (`type = CMDTYPE.ICON`, `queueing = false`, `action =
    "cmd_research_heavy"`, `disabled = false`, tooltip со стоимостью) и
    обновляет его через `UpdateLabDescs` (`Spring.EditUnitCmdDesc(unitID,
    idx, { disabled = ..., tooltip = ... })`, `idx =
    Spring.FindUnitCmdDesc(unitID, CMD_RESEARCH)`);
  - для `tech_commander` при `st.unlocked` вставляет описание
    `tech_heavy` с `id = -DEF_HEAVY`, `type = CMDTYPE.ICON_BUILDING`,
    `name = "tech_heavy"`, `action = "buildunit_tech_heavy"`,
    `queueing = true`. `InsertUnitCmdDesc` синхронизирован с движком
    (`FullCtrl`) и через `CCommandAI::InsertCommandDescription` добавляет
    отрицательный ID в набор `buildOptions` строителя.
- `AllowCommand`:
  - `CMD_RESEARCH`: требует `unitDefID == tech_lab`, отсутствие уже
    идущего/завершённого исследования, наличие хотя бы одной готовой
    лаборатории и 150 metal + 150 energy; иначе возвращает `false` (при
    нехватке ресурсов пишет `tech_denied_reason = "resources"`).
  - `cmdID == -DEF_HEAVY`: проверяет `st.unlocked`; до исследования
    возвращает `false`, пишет `tech_denied_reason = "locked"` и лог
    `order denied: tech_heavy is locked`.
- `UnitCommand`: логирует заказ исследования/`tech_heavy` и пишет
  `tech_last_order` в `UnitRulesParams`.
- `CommandFallback` для `CMD_RESEARCH` (команда `queueing = false`, поэтому
  движок вызывает fallback сразу после принятия):
  - проверяет лабораторию/состояние;
  - списывает `Spring.UseTeamResource(team, "metal", 150)` и
    `Spring.UseTeamResource(team, "energy", 150)` (при отказе по энергии
    возвращает металл через `AddTeamResource`);
  - переводит команду в `researching = true`, `progress = 0`, `state = 1`,
    обновляет описания и публикует состояние.
- `GameFrame(frame)` каждые `PROGRESS_STEP_FRAMES = 15` кадров:
  - пересчитывает число готовых `tech_lab` (`CountTeamUnits`: пропускает
    `Spring.GetUnitIsBeingBuilt`);
  - если исследование идёт и есть лаборатория, увеличивает `progress` на
    `15 / 600 = 0.025` (20 секунд при 30 fps); при `progress >= 1` вызывает
    `UnlockHeavy(teamID)`;
  - если лаборатории нет — ставит `state = 3` (пауза) и один раз пишет в лог
    `research paused: no Tech Lab`; при появлении лаборатории прогресс
    продолжается;
  - `UnlockHeavy` выставляет `unlocked = true`, `progress = 1`, `state = 2`,
    вызывает `InsertHeavyBuildOption` для всех `tech_commander` команды и
    обновляет описания лабораторий (`disabled = true`, tooltip «Исследование
    завершено»);
  - публикует в `TeamRulesParams` (`{ public = true }`): `tech_unlocked`,
    `tech_researching`, `tech_progress` (0..1), `tech_state` (0 — не начато,
    1 — идёт, 2 — открыто, 3 — пауза), `tech_labs`, `tech_commanders`,
    `tech_cost_metal`, `tech_cost_energy`.

### Виджет `tech_widget.lua`

`DrawScreen` читает публичные `GetTeamRulesParam` и рисует панель:
заголовок, текстовое состояние (`STATE_TEXT[state]`), процент и число
лабораторий, стоимость, сообщение о добавлении `Tech Heavy` в меню
командира, строку о выбранном юните (лаборатория/командир/другой),
последнюю причину отказа (`tech_denied_reason`) и полосу прогресса
(`DrawProgressBar` через `gl.Rect`).

```mermaid
stateDiagram-v2
  [*] --> Locked: tech_state = 0
  Locked --> Researching: CommandFallback(CMD_RESEARCH)<br/>-150M/-150E, state = 1
  Researching --> Paused: labs == 0, state = 3
  Paused --> Researching: labs > 0, state = 1
  Researching --> Unlocked: progress >= 1<br/>InsertUnitCmdDesc(-tech_heavy.id), state = 2
  Unlocked --> [*]: AllowCommand(-tech_heavy.id) == true
```

## Ожидаемый результат

- В логе: `[tech-tree] gadget initialized; CMD_RESEARCH= 34100`,
  `spawned tech_commander ...`, `UnitCommand research on lab ...`,
  `team <id> started research at lab ...`, `team <id> unlocked Tech Heavy`,
  `inserted heavy build option for commander ...`, периодические строки
  `UnitCommand build tech_heavy ...` после заказа.
- До постройки `tech_lab` команда исследования недоступна; в панели UI
  состояние «не исследовано (постройте Tech Lab)».
- После постройки лаборатории и запуска `Research Tech Heavy` списываются
  150 metal/150 energy, в UI заполняется полоса прогресса (0→100% за 20 с);
  при разрушении лаборатории прогресс останавливается и статус меняется на
  «пауза: нет живой Tech Lab».
- После завершения в меню строительства командира появляется `tech_heavy`;
  до исследования заказ `tech_heavy` отклоняется (`order denied:
  tech_heavy is locked`), после — принимается. Панель UI показывает
  «исследовано — Tech Heavy открыт».

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/21-tech-tree.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1);
- `assets.json` и генератор: созданы 5 S3O и `tech_unit.tga`;
- `./pack.sh sdz` создал `dist/21-tech-tree.sdz` (19 файлов);
- логика вставки `buildOptions` проверена по исходникам
  `CCommandAI::InsertCommandDescription` →
  `HandleBuildOptionInsertion` (`rts/Sim/Units/CommandAI/CommandAI.cpp`),
  `CBuilderCAI::GiveCommandReal`/`buildOptions`
  (`rts/Sim/Units/CommandAI/BuilderCAI.cpp`), `ParseCommandDescription`
  (`rts/Lua/LuaSyncedCtrl.cpp`), `Spring.EditUnitCmdDesc`/`FindUnitCmdDesc`;
- сигнатуры `UseTeamResource`, `SetTeamRulesParam`, `GiveOrderToUnit`,
  `CommandFallback`, `AllowCommand` сверены с `LuaSyncedCtrl.cpp`,
  `LuaHandleSynced.cpp`, `LuaGadgets/gadgets.lua`.

Не проверялось: запуск с реальной игровой картой, реальное появление кнопки `tech_heavy` в
панели команд, работа `CommandFallback` для `queueing=false` в рантайме,
списание ресурсов, пауза при разрушении лаборатории, отображение панели UI.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/21-tech-tree.sdz | head -40
```

## Ограничения и риски

- Прогресс идёт командно-глобально (одно исследование на команду), а не по
  каждой лаборатории; несколько лабораторий не ускоряют исследование, но
  пауза наступает только при полном отсутствии живых лабораторий.
- Состояние исследования (`teamTech`) хранится в памяти гаджета и не
  сериализуется при сохранении/загрузке (`Save`/`Load` не реализованы).
- После открытия `tech_heavy` команда остаётся в `CBuilderCAI::buildOptions`
  до конца жизни юнита; при перезагрузке LuaRules гаджет заново вставит её
  только в `GameStart`/`UnitFinished` (для уже существующих командиров может
  потребоваться повторный вызов).
- `tech_heavy` не скрыт из `UnitDef.buildOptions` (его там нет), но его
  описание команды появляется только после исследования; если другой гаджет
  попытается выдать заказ раньше, его отклонит `AllowCommand`.
- Нет визуального эффекта/анимации исследования, кроме прогресса в UI и
  подсказок в описании команды.

## Источники

- [`rts/Sim/Units/CommandAI/CommandAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp) — `InsertCommandDescription`, `HandleBuildOptionInsertion`, `nonQueingCommands` (`VERIFIED_SOURCE`).
- [`rts/Sim/Units/CommandAI/BuilderCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp) — проверка `buildOptions` при строительных приказах (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp) — `InsertUnitCmdDesc`, `EditUnitCmdDesc`, `ParseCommandDescription`, `UseTeamResource`, `SetTeamRulesParam` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `FindUnitCmdDesc`, `GetTeamResources`, `GetUnitIsBeingBuilt` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp) — `AllowCommand`, `CommandFallback` (`VERIFIED_SOURCE`).
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp) — поля UnitDef (`customParams`, `buildOptions`) (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua) — `RegisterCMDID`, `CommandFallback` (`VERIFIED_SOURCE`).

См. также [CLI движка](../getting-started/cli.md) и шаблон
[rts-starter](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md).

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/tech_tree_gadget.lua`"

    ```lua
    -- Synced-гаджет технологического дерева.
    -- * Tech Lab получает пользовательскую команду исследования CMD_RESEARCH
    --   (InsertUnitCmdDesc / EditUnitCmdDesc).
    -- * Исследование требует 150 metal + 150 energy и 20 секунд наличия живой
    --   лаборатории; прогресс публикуется в TeamRulesParams (tech_progress, tech_state).
    -- * После завершения командирам добавляется build-команда tech_heavy через
    --   InsertUnitCmdDesc с отрицательным id (-UnitDefNames.tech_heavy.id), что
    --   автоматически добавляет опцию в CBuilderCAI::buildOptions.
    -- * AllowCommand не даёт заказать tech_heavy до исследования.

    function gadget:GetInfo()
        return {
            name = "Tech Tree",
            desc = "Исследование Tech Heavy в лаборатории и открытие buildOptions.",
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

    local LOG_TAG = "[tech-tree]"
    local CMD_RESEARCH = 34100
    local RESEARCH_COST_METAL = 150
    local RESEARCH_COST_ENERGY = 150
    local RESEARCH_DURATION_FRAMES = 20 * 30 -- 600 кадров = 20 с при 30 fps
    local PROGRESS_STEP_FRAMES = 15

    local DEF_COMMANDER = UnitDefNames["tech_commander"] and UnitDefNames["tech_commander"].id
    local DEF_LAB = UnitDefNames["tech_lab"] and UnitDefNames["tech_lab"].id
    local DEF_TANK = UnitDefNames["tech_tank"] and UnitDefNames["tech_tank"].id
    local DEF_HEAVY = UnitDefNames["tech_heavy"] and UnitDefNames["tech_heavy"].id

    local ROLE_BY_DEF = {}
    if DEF_COMMANDER then ROLE_BY_DEF[DEF_COMMANDER] = "commander" end
    if DEF_LAB then ROLE_BY_DEF[DEF_LAB] = "lab" end
    if DEF_TANK then ROLE_BY_DEF[DEF_TANK] = "tank" end
    if DEF_HEAVY then ROLE_BY_DEF[DEF_HEAVY] = "heavy" end

    local teamTech = {}
    local lastPublishedState = {}

    local function GetTeamTech(teamID)
        local st = teamTech[teamID]
        if not st then
            st = {
                unlocked = false,
                researching = false,
                progress = 0,
                state = 0, -- 0 locked, 1 researching, 2 unlocked, 3 paused (нет лаборатории)
                labs = 0,
                lastNotified = "",
            }
            teamTech[teamID] = st
        end
        return st
    end

    local function Snap(x, z)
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

    local function CountTeamUnits(teamID)
        local labs, commanders = 0, 0
        local units = Spring.GetTeamUnits(teamID)
        if units then
            for _, unitID in ipairs(units) do
                local defID = Spring.GetUnitDefID(unitID)
                if defID == DEF_LAB and not Spring.GetUnitIsBeingBuilt(unitID) then
                    labs = labs + 1
                elseif defID == DEF_COMMANDER and not Spring.GetUnitIsBeingBuilt(unitID) then
                    commanders = commanders + 1
                end
            end
        end
        return labs, commanders
    end

    local function UpdateLabDescs(teamID)
        local st = GetTeamTech(teamID)
        local units = Spring.GetTeamUnits(teamID)
        if not units then
            return
        end
        for _, unitID in ipairs(units) do
            if Spring.GetUnitDefID(unitID) == DEF_LAB then
                local idx = Spring.FindUnitCmdDesc(unitID, CMD_RESEARCH)
                if idx then
                    local disabled = st.unlocked or st.researching
                    local tooltip
                    if st.unlocked then
                        tooltip = "Исследование завершено: Tech Heavy открыт."
                    elseif st.researching then
                        tooltip = string.format("Идёт исследование: %.0f%% (нужна живая лаборатория).",
                            st.progress * 100)
                    else
                        tooltip = string.format(
                            "Исследовать Tech Heavy: %d metal / %d energy, 20 с.",
                            RESEARCH_COST_METAL, RESEARCH_COST_ENERGY)
                    end
                    Spring.EditUnitCmdDesc(unitID, idx, {
                        disabled = disabled,
                        tooltip = tooltip,
                    })
                end
            end
        end
    end

    local function InsertHeavyBuildOption(unitID)
        if not DEF_HEAVY then
            return false
        end
        if Spring.FindUnitCmdDesc(unitID, -DEF_HEAVY) then
            return false
        end
        Spring.InsertUnitCmdDesc(unitID, {
            id = -DEF_HEAVY,
            type = CMDTYPE.ICON_BUILDING,
            name = "tech_heavy",
            action = "buildunit_tech_heavy",
            tooltip = "Tech Heavy — продвинутый юнит (открыт исследованием).",
            queueing = true,
            hidden = false,
            disabled = false,
        })
        return true
    end

    local function EnsureDescs(unitID, unitDefID, unitTeam)
        local st = GetTeamTech(unitTeam)
        if unitDefID == DEF_COMMANDER then
            if st.unlocked then
                InsertHeavyBuildOption(unitID)
            end
        elseif unitDefID == DEF_LAB then
            if not Spring.FindUnitCmdDesc(unitID, CMD_RESEARCH) then
                Spring.InsertUnitCmdDesc(unitID, {
                    id = CMD_RESEARCH,
                    type = CMDTYPE.ICON,
                    name = "Research Tech Heavy",
                    action = "cmd_research_heavy",
                    tooltip = string.format(
                        "Исследовать Tech Heavy: %d metal / %d energy, 20 с.",
                        RESEARCH_COST_METAL, RESEARCH_COST_ENERGY),
                    queueing = false,
                    hidden = false,
                    disabled = false,
                })
            end
            UpdateLabDescs(unitTeam)
        end
    end

    local function PublishTeam(teamID)
        local st = GetTeamTech(teamID)
        local labs, commanders = CountTeamUnits(teamID)
        st.labs = labs

        local params = {
            tech_unlocked = st.unlocked and 1 or 0,
            tech_researching = st.researching and 1 or 0,
            tech_progress = st.progress,
            tech_state = st.state,
            tech_labs = labs,
            tech_commanders = commanders,
            tech_cost_metal = RESEARCH_COST_METAL,
            tech_cost_energy = RESEARCH_COST_ENERGY,
        }
        for key, value in pairs(params) do
            Spring.SetTeamRulesParam(teamID, key, value, { public = true })
        end
    end

    local function UnlockHeavy(teamID)
        local st = GetTeamTech(teamID)
        if st.unlocked then
            return
        end
        st.unlocked = true
        st.researching = false
        st.progress = 1
        st.state = 2
        Spring.SetGameRulesParam("tech_last_unlock_team", teamID)
        Spring.Echo(LOG_TAG, "team", teamID, "unlocked Tech Heavy")

        local units = Spring.GetTeamUnits(teamID)
        if units then
            for _, unitID in ipairs(units) do
                local defID = Spring.GetUnitDefID(unitID)
                if defID == DEF_COMMANDER then
                    if InsertHeavyBuildOption(unitID) then
                        Spring.SetUnitRulesParam(unitID, "tech_heavy_unlocked", 1, { allied = true })
                        Spring.Echo(LOG_TAG, "inserted heavy build option for commander", unitID)
                    end
                end
            end
        end
        UpdateLabDescs(teamID)
        PublishTeam(teamID)
    end

    function gadget:Initialize()
        gadgetHandler:RegisterCMDID(CMD_RESEARCH)
        Spring.Echo(LOG_TAG, "gadget initialized; CMD_RESEARCH=", CMD_RESEARCH)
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
                        local uid = Spring.CreateUnit("tech_commander", x, y, z, "east", teamID)
                        Spring.Echo(LOG_TAG, "spawned tech_commander", uid, "for team", teamID)
                    end
                    SetStartingResources(teamID, 1000, 1000)
                    GetTeamTech(teamID)
                    PublishTeam(teamID)
                end
            end
        end
        -- Для командиров, созданных движком/basecontent до нашего GameStart.
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= Spring.GetGaiaTeamID() then
                PublishTeam(teamID)
                local units = Spring.GetTeamUnits(teamID)
                if units then
                    for _, unitID in ipairs(units) do
                        EnsureDescs(unitID, Spring.GetUnitDefID(unitID), teamID)
                    end
                end
            end
        end
    end

    function gadget:UnitCreated(unitID, unitDefID, unitTeam)
        local role = ROLE_BY_DEF[unitDefID]
        if role then
            Spring.SetUnitRulesParam(unitID, "tech_role", role, { allied = true })
        end
        EnsureDescs(unitID, unitDefID, unitTeam)
    end

    function gadget:UnitFinished(unitID, unitDefID, unitTeam)
        EnsureDescs(unitID, unitDefID, unitTeam)
        PublishTeam(unitTeam)
    end

    function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
        PublishTeam(unitTeam)
    end

    function gadget:UnitTaken(unitID, unitDefID, unitTeam, newTeam)
        PublishTeam(unitTeam)
        PublishTeam(newTeam)
    end

    function gadget:UnitGiven(unitID, unitDefID, unitTeam, oldTeam)
        PublishTeam(unitTeam)
        PublishTeam(oldTeam)
    end

    function gadget:AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua)
        if cmdID == CMD_RESEARCH then
            local st = GetTeamTech(unitTeam)
            if unitDefID ~= DEF_LAB then
                return false
            end
            if st.unlocked or st.researching then
                return false
            end
            local labs = select(1, CountTeamUnits(unitTeam))
            if labs < 1 then
                return false
            end
            local metal = Spring.GetTeamResources(unitTeam, "metal") or 0
            local energy = Spring.GetTeamResources(unitTeam, "energy") or 0
            if metal < RESEARCH_COST_METAL or energy < RESEARCH_COST_ENERGY then
                Spring.SetTeamRulesParam(unitTeam, "tech_denied_reason", "resources", { public = true })
                return false
            end
            Spring.SetTeamRulesParam(unitTeam, "tech_denied_reason", "", { public = true })
            return true
        elseif DEF_HEAVY and cmdID == -DEF_HEAVY then
            local st = GetTeamTech(unitTeam)
            if not st.unlocked then
                Spring.SetTeamRulesParam(unitTeam, "tech_denied_reason", "locked", { public = true })
                Spring.Echo(LOG_TAG, "order denied: tech_heavy is locked")
                return false
            end
            return true
        end
        return true
    end

    function gadget:UnitCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
        if cmdID == CMD_RESEARCH then
            Spring.SetUnitRulesParam(unitID, "tech_last_order", "research", { allied = true })
            Spring.Echo(LOG_TAG, "UnitCommand research on lab", unitID)
        elseif DEF_HEAVY and cmdID == -DEF_HEAVY then
            Spring.SetUnitRulesParam(unitID, "tech_last_order", "build_heavy", { allied = true })
            Spring.Echo(LOG_TAG, "UnitCommand build tech_heavy on", unitID)
        end
    end

    function gadget:CommandFallback(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
        if cmdID ~= CMD_RESEARCH then
            return false, true
        end
        if unitDefID ~= DEF_LAB then
            return true, true
        end
        local st = GetTeamTech(unitTeam)
        if st.unlocked or st.researching then
            return true, true
        end
        if not Spring.UseTeamResource(unitTeam, "metal", RESEARCH_COST_METAL) then
            return true, true
        end
        if not Spring.UseTeamResource(unitTeam, "energy", RESEARCH_COST_ENERGY) then
            Spring.AddTeamResource(unitTeam, "metal", RESEARCH_COST_METAL)
            return true, true
        end

        st.researching = true
        st.progress = 0
        st.state = 1
        Spring.Echo(LOG_TAG, "team", unitTeam, "started research at lab", unitID)
        UpdateLabDescs(unitTeam)
        PublishTeam(unitTeam)
        return true, true
    end

    function gadget:GameFrame(frame)
        if frame % PROGRESS_STEP_FRAMES ~= 0 then
            return
        end

        for teamID, st in pairs(teamTech) do
            local labs = CountTeamUnits(teamID)
            local changed = false

            if st.researching and not st.unlocked then
                if labs > 0 then
                    st.progress = st.progress + PROGRESS_STEP_FRAMES / RESEARCH_DURATION_FRAMES
                    st.state = 1
                    if st.progress >= 1 then
                        UnlockHeavy(teamID)
                        changed = true
                    end
                else
                    st.state = 3
                    if st.lastNotified ~= "paused" then
                        st.lastNotified = "paused"
                        Spring.Echo(LOG_TAG, "team", teamID, "research paused: no Tech Lab")
                    end
                end
            elseif st.unlocked then
                st.state = 2
            else
                st.state = 0
            end

            if changed or lastPublishedState[teamID] ~= st.state or frame % 150 == 0 then
                lastPublishedState[teamID] = st.state
                PublishTeam(teamID)
                UpdateLabDescs(teamID)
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

??? example "`LuaUI/Widgets/tech_widget.lua`"

    ```lua
    -- Unsynced-виджет технологического дерева: читает публичные TeamRulesParams
    -- (tech_progress, tech_state, tech_unlocked, tech_labs) и рисует панель с
    -- полосой прогресса исследования.

    function widget:GetInfo()
        return {
            name = "Tech Tree Progress",
            desc = "Панель исследования Tech Heavy и подсказки по лаборатории/командиру.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 5,
            enabled = true,
        }
    end

    local STATE_TEXT = {
        [0] = "не исследовано (постройте Tech Lab)",
        [1] = "исследование идёт",
        [2] = "исследовано — Tech Heavy открыт",
        [3] = "пауза: нет живой Tech Lab",
    }

    local function GetNum(teamID, key, default)
        local value = Spring.GetTeamRulesParam(teamID, key)
        if type(value) == "number" then
            return value
        end
        return default or 0
    end

    local function DrawProgressBar(x, y, w, h, progress)
        gl.Color(0.12, 0.15, 0.2, 0.9)
        gl.Rect(x, y, x + w, y + h)
        local clamped = math.max(0, math.min(1, progress or 0))
        if clamped > 0 then
            gl.Color(0.3, 0.75, 1.0, 0.95)
            gl.Rect(x, y, x + w * clamped, y + h)
        end
        gl.Color(0.75, 0.85, 0.95, 0.6)
        gl.Rect(x, y + h - 1, x + w, y + h)
    end

    function widget:Initialize()
        Spring.Echo("[tech-tree] UI widget initialized")
    end

    function widget:Shutdown()
        Spring.Echo("[tech-tree] UI widget shutdown")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        if not teamID then
            return
        end

        local progress = GetNum(teamID, "tech_progress", 0)
        local state = math.floor(GetNum(teamID, "tech_state", 0))
        local unlocked = GetNum(teamID, "tech_unlocked", 0) > 0.5
        local labs = math.floor(GetNum(teamID, "tech_labs", 0))
        local costM = math.floor(GetNum(teamID, "tech_cost_metal", 150))
        local costE = math.floor(GetNum(teamID, "tech_cost_energy", 150))
        local denied = Spring.GetTeamRulesParam(teamID, "tech_denied_reason")

        local lines = {
            "Технологическое дерево",
            "Tech Heavy: " .. (STATE_TEXT[state] or "?"),
            string.format("Прогресс: %.0f%%   Лабораторий: %d", progress * 100, labs),
            string.format("Стоимость: %d metal / %d energy, 20 с", costM, costE),
            unlocked and "Командир: в меню строительства добавлен Tech Heavy."
                or "Командир: Tech Heavy заблокирован до исследования.",
        }

        local selected = Spring.GetSelectedUnits()
        if selected and #selected > 0 then
            local unitID = selected[1]
            local defID = Spring.GetUnitDefID(unitID)
            local ud = defID and UnitDefs[defID] or nil
            local name = ud and (ud.humanName or ud.name) or "юнит"
            if ud and ud.customParams and ud.customParams.isLab then
                lines[#lines + 1] = string.format("Выбрана лаборатория %s: команда Research Tech Heavy.", name)
            elseif ud and ud.customParams and ud.customParams.isCommander then
                lines[#lines + 1] = string.format("Выбран командир %s: стройте Lab и исследуйте Tech Heavy.", name)
            else
                lines[#lines + 1] = "Выбран: " .. name
            end
        end
        if type(denied) == "string" and denied ~= "" then
            lines[#lines + 1] = "Последний отказ: " .. denied
        end

        local panelW = 520
        local panelH = 26 + #lines * 21 + 34
        local x, y = 16, viewSizeY - panelH - 16
        gl.Color(0.02, 0.05, 0.1, 0.8)
        gl.Rect(x, y, x + panelW, y + panelH)
        gl.Color(0.35, 0.68, 1.0, 0.95)
        gl.Rect(x, y + panelH - 2, x + panelW, y + panelH)

        for i, line in ipairs(lines) do
            if i == 1 then
                gl.Color(0.7, 0.9, 1.0, 0.98)
            elseif i == 2 then
                gl.Color(unlocked and 0.55 or 0.92, unlocked and 1.0 or 0.93, unlocked and 0.65 or 0.98, 0.96)
            else
                gl.Color(0.9, 0.95, 1.0, 0.93)
            end
            gl.Text(line, x + 12, y + panelH - 22 - (i - 1) * 21, i == 1 and 15 or 13, "so")
        end

        DrawProgressBar(x + 16, y + 20, panelW - 32, 12, progress)
        gl.Color(0.9, 0.95, 1.0, 0.95)
        gl.Text(string.format("%.0f%%", progress * 100), x + panelW - 16, y + 22, 12, "rso")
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
            name = "TechDemo",
            startUnit = "tech_commander",
        },
    }
    ```

??? example "`gamedata/unitdefs.lua`"

    ```lua
    -- tech_commander: строит generator, lab и tank; tech_heavy отсутствует в его
    -- buildOptions изначально и добавляется гаджетом через InsertUnitCmdDesc
    -- с отрицательным id = -UnitDefNames.tech_heavy.id после исследования.
    local unitDefs = {
        tech_commander = {
            name = "Tech Commander",
            description = "Строитель: Generator, Lab, Tank. Heavy открывается исследованием.",
            objectname = "tech_commander.s3o",
            script = "none.lua",
            health = 800,
            metalcost = 100,
            energycost = 100,
            buildtime = 100,
            builddistance = 160,
            workertime = 25,
            buildoptions = { "tech_generator", "tech_lab", "tech_tank" },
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
            sightdistance = 430,
            collisionvolumescales = "26 24 32",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                isCommander = "1",
                role = "commander",
            },
        },

        tech_generator = {
            name = "Tech Generator",
            description = "Генератор 2x2: +7 энергии/с, +2 металла/с.",
            objectname = "tech_generator.s3o",
            script = "none.lua",
            health = 700,
            metalcost = 120,
            energycost = 80,
            buildtime = 160,
            canmove = false,
            builder = false,
            footprintx = 2,
            footprintz = 2,
            yardmap = "oooo",
            metalmake = 2,
            energymake = 7,
            metalstorage = 500,
            energystorage = 500,
            sightdistance = 280,
            collisionvolumescales = "44 34 44",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { role = "generator" },
        },

        tech_lab = {
            name = "Tech Lab",
            description = "Лаборатория 2x2: выполняет исследование Tech Heavy (150M/150E, 20 с).",
            objectname = "tech_lab.s3o",
            script = "none.lua",
            health = 900,
            metalcost = 150,
            energycost = 120,
            buildtime = 200,
            canmove = false,
            builder = false,
            footprintx = 2,
            footprintz = 2,
            yardmap = "oooo",
            energystorage = 400,
            metalstorage = 400,
            sightdistance = 320,
            collisionvolumescales = "52 42 52",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                isLab = "1",
                role = "lab",
            },
        },

        tech_tank = {
            name = "Tech Tank",
            description = "Базовый танк с tech_cannon (доступен сразу).",
            objectname = "tech_tank.s3o",
            script = "none.lua",
            health = 460,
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
            weapons = { { name = "tech_cannon" } },
            sightdistance = 460,
            collisionvolumescales = "32 18 40",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { role = "tank" },
        },

        tech_heavy = {
            name = "Tech Heavy",
            description = "Продвинутый юнит; строится только после исследования в Tech Lab.",
            objectname = "tech_heavy.s3o",
            script = "none.lua",
            health = 950,
            metalcost = 300,
            energycost = 260,
            buildtime = 340,
            canmove = true,
            speed = 64,
            turnrate = 550,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = { { name = "tech_heavy_cannon" } },
            sightdistance = 520,
            collisionvolumescales = "40 24 50",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                role = "heavy",
                tech = "heavy",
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

        tech_cannon = {
            weapontype = "LaserCannon",
            name = "Tech Basic Cannon",
            range = 300,
            reloadtime = 1.05,
            weaponvelocity = 850,
            duration = 0.03,
            damage = { default = 36 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[0.45 0.8 1.0]],
        },

        tech_heavy_cannon = {
            weapontype = "LaserCannon",
            name = "Tech Heavy Cannon",
            range = 370,
            reloadtime = 1.3,
            weaponvelocity = 900,
            duration = 0.04,
            damage = { default = 95 },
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
    local modinfo = {
        name        = "Tech Tree Demo",
        shortname   = "TECH",
        game        = "Tech Tree Demo",
        shortgame   = "TECH",
        description = "Технологическое дерево: исследование в лаборатории, открытие buildOptions и UI-прогресс.",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/tech_tree_gadget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/LuaRules/Gadgets/tech_tree_gadget.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/LuaRules/main.lua)
    - [`LuaUI/Widgets/tech_widget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/LuaUI/Widgets/tech_widget.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/gamedata/movedefs.lua)
    - [`gamedata/sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/gamedata/sidedata.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/modinfo.lua)
    - [`objects3d/tech_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/objects3d/tech_commander.s3o)
    - [`objects3d/tech_generator.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/objects3d/tech_generator.s3o)
    - [`objects3d/tech_heavy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/objects3d/tech_heavy.s3o)
    - [`objects3d/tech_lab.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/objects3d/tech_lab.s3o)
    - [`objects3d/tech_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/objects3d/tech_tank.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/tools/generate_assets.py)
    - [`unittextures/tech_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/unittextures/tech_unit.tga)

<div class="lesson-nav" markdown>

[← 20-factions — система фракций (Aurora и Ember)](20-factions.md){ .md-button }

[Далее: 22-custom-shader — пользовательский GLSL-шейдер в LuaUI →](22-custom-shader.md){ .md-button .md-button--primary .lesson-next }

</div>
