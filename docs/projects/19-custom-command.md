<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 19-custom-command — пользовательская игровая команда

**Каталог проекта:** [`examples/projects/19-custom-command/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/19-custom-command/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): две пользовательские команды
— «Построить маяк» (`CMD_BEACON = 34000`) для командира и «Щит Warden»
(`CMD_SHIELD = 34001`) для боевого юнита — с полным циклом
`InsertUnitCmdDesc`/`EditUnitCmdDesc`/`RemoveUnitCmdDesc`,
`AllowCommand`/`UnitCommand`/`CommandFallback`, `UnitPreDamaged` и
UI-панелью/горячими клавишами/`CommandNotify`.

## Назначение

- Показать, как добавить собственную команду юниту:
  `Spring.InsertUnitCmdDesc(unitID, desc)` с `queueing = false` и
  `CMDTYPE.ICON` / `CMDTYPE.ICON_MODE`.
- Продемонстрировать серверную валидацию в `AllowCommand`, наблюдение в
  `UnitCommand`, немедленное выполнение в `CommandFallback` (через
  `nonQueingCommands`), изменение описания команды в `EditUnitCmdDesc`
  (`params`, `tooltip`) и удаление в `RemoveUnitCmdDesc`.
- Показать выдачу команд из LuaUI через `Spring.GiveOrderToUnit` по кнопкам
  панели и горячим клавишам `B`/`H`, а также `widget:CommandNotify`.
- Реализовать игровые эффекты:
  - маяк `cmd_beacon` создаётся рядом с командиром за 50 metal + 50 energy с
    перезарядкой 5 с (проверка позиции `TestBuildOrder`/`ClosestBuildPos`);
  - щит Warden поглощает 65% урона (`UnitPreDamaged` возвращает `damage *
    0.35`, `impulseMult = 1.0`) и расходует 1 энергию каждые 15 кадров
    (2 энергии/с при 30 fps); при нехватке энергии автоматически отключается.

## Требования

- Recoil Engine `2026.11.11`, карта в `maps/`, полное имя игры —
  `Custom Command Demo 0.1.0`.
- `bash`, `zip`/`7z`, Python 3, `luac`.

## Структура

```text
19-custom-command/
├── modinfo.lua
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua
│   ├── sidedata.lua                # CommandDemo, startUnit cmd_commander
│   ├── unitdefs.lua                # commander, pylon, beacon, warden
│   └── weapondefs.lua              # noweapon, cmd_laser
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── custom_command_gadget.lua  # synced: команды, маяк, щит
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── command_widget.lua      # панель, B/H, кнопки, CommandNotify
├── objects3d/                      # cmd_*.s3o
├── unittextures/cmd_unit.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

## Ресурсы и модели

Четыре S3O-модели (`cmd_commander`, `cmd_pylon`, `cmd_beacon`, `cmd_warden`)
и `cmd_unit.tga` создаются из `assets.json` скриптом
`tools/generate_assets.py` (S3O по `s3o.h`/`S3OParser.cpp`, TGA 32-bit).
Сторонние ассеты не используются.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/19-custom-command.sdz
./pack.sh sd7        # dist/19-custom-command.sd7
```

```bash
cp dist/19-custom-command.sdz "$DATA_DIR/games/"
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         --game "Custom Command Demo 0.1.0" --map "<имя карты>"
```

## Объяснение реализации

### Synced-гаджет `custom_command_gadget.lua`

- В `Initialize` регистрирует пользовательские ID через
  `gadgetHandler:RegisterCMDID(CMD_BEACON)` и
  `gadgetHandler:RegisterCMDID(CMD_SHIELD)` (обработчик `gadgets.lua`
  запрещает ID ≤ 1000 и дубликаты).
- `GameStart`: если мир пуст, создаёт `cmd_commander` на стартовой позиции
  каждой не-Gaia команды, выдаёт 800/800 metal/energy.
- `UnitCreated` и `UnitFinished`: `InsertCustomDescs(unitID, unitDefID)`
  - для `cmd_commander` вставляет описание `CMD_BEACON`
    (`type = CMDTYPE.ICON`, `queueing = false`, `name = "Build Beacon"`,
    `action = "cmd_build_beacon"`, `tooltip` со стоимостью и перезарядкой);
  - для `cmd_warden` — описание `CMD_SHIELD`
    (`type = CMDTYPE.ICON_MODE`, `params = {"0", "Щит: выкл", "Щит: вкл"}`,
    `queueing = false`);
  - проверка `Spring.FindUnitCmdDesc` предотвращает дублирование при вызове
    из `UnitCreated` и `UnitFinished`.
- `AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions,
  cmdTag, playerID, fromSynced, fromLua)` (фактическая сигнатура движка
  включает `playerID`, `fromSynced`, `fromLua`; см. `LuaHandleSynced.cpp`):
  - `CMD_BEACON`: проверяет тип юнита (`cmd_commander`), перезарядку
    (`BEACON_COOLDOWN_FRAMES = 150` кадров = 5 с) и наличие 50 metal/50
    energy; при отказе пишет `cmd_denied_reason` (`wrong_unit`/`cooldown`/
    `resources`) в `UnitRulesParams` и возвращает `false`;
  - `CMD_SHIELD`: проверяет, что юнит — `cmd_warden`.
- `UnitCommand`: для обеих команд пишет `cmd_last_id`, `cmd_last_frame` и
  строку в лог `[custom-command] UnitCommand ...`.
- `CommandFallback(unitID, unitDefID, unitTeam, cmdID, ...)`:
  - для `CMD_BEACON`: находит позицию (`FindBeaconPosition`: точка в 110
    элмо по направлению `Spring.GetUnitDirection` со снапом на сетку 16,
    проверка `Spring.TestBuildOrder(...) >= 2`; иначе
    `Spring.ClosestBuildPos(teamID, defID, x, y, z, 260, 40, 0)`); списывает
    ресурсы `Spring.UseTeamResource(team, "metal"/"energy", 50)` (при сбое
    возвращает металл), создаёт `cmd_beacon` через `Spring.CreateUnit`,
    обновляет счётчик `cmd_beacons` и `cmd_beacon_owner`;
  - для `CMD_SHIELD`: инвертирует `shieldActive[unitID]`, пишет
    `shield_active` в `UnitRulesParams`, обновляет описание команды через
    `Spring.EditUnitCmdDesc(unitID, idx, { params = {"0"/"1", ...},
    tooltip = ... })`, где `idx = Spring.FindUnitCmdDesc(unitID, CMD_SHIELD)`
    (индексация 1-based);
  - возвращает `true, true` — соглашение `gadgetHandler:CommandFallback`
    (`used, remove`; `CommandAI.cpp` вызывает fallback немедленно для команд
    из `nonQueingCommands`, т. к. `queueing = false`).
- `UnitPreDamaged`: при активном щите возвращает `damage * 0.35, 1.0`;
  иначе — исходный урон и `1.0`.
- `GameFrame`: каждые 15 кадров для активных щитов вызывает
  `Spring.UseTeamResource(teamID, "energy", 1)`; при нехватке энергии
  деактивирует щит и обновляет описание. Раз в 300 кадров — сводка в лог.
- `Shutdown`: проходит по `Spring.GetAllUnits()`, находит описания
  `CMD_BEACON`/`CMD_SHIELD` через `FindUnitCmdDesc` и удаляет их
  `Spring.RemoveUnitCmdDesc(unitID, idx)`.

> `Spring.InsertUnitCmdDesc`, `EditUnitCmdDesc`, `RemoveUnitCmdDesc` требуют
> `FullCtrl` (synced LuaRules). `CommandNotify` — это UI-callin, он не
> заменяет `AllowCommand`.

### Unsynced-виджет `command_widget.lua`

- `Initialize` получает коды клавиш `Spring.GetKeyCode("b")` и
  `Spring.GetKeyCode("h")`.
- `KeyPress` по `B`/`H` находит среди `Spring.GetSelectedUnits()` юнита с
  ролью `commander`/`warden` (`UnitDefs[defID].customParams.cmdRole`) и
  вызывает `Spring.GiveOrderToUnit(unitID, CMD_BEACON/CMD_SHIELD, {}, {})`.
- `DrawScreen` рисует панель с двумя кнопками (`B: Build Beacon`,
  `H: Warden Shield`) и счётчиком маяков из `TeamRulesParams`;
  `MousePress` по ЛКМ внутри прямоугольника кнопки выдаёт ту же команду;
  `IsAbove`/`GetTooltip` дают подсказки.
- `CommandNotify(cmdID, cmdParams, options)` логирует выдачу `CMD_BEACON`/
  `CMD_SHIELD` и возвращает `false`, чтобы команда не удалялась и дошла до
  движка/гаджета.

```mermaid
sequenceDiagram
  participant UI as command_widget.lua (LuaUI)
  participant ENG as Движок (CommandAI)
  participant GH as custom_command_gadget.lua (synced)
  UI->>ENG: GiveOrderToUnit(unit, CMD_BEACON) / клик по кнопке
  Note over UI: CommandNotify(id, params, opts) -> false
  ENG->>GH: AllowCommand(...)
  GH-->>ENG: true/false (проверка роли, cooldown, ресурсов)
  ENG->>GH: UnitCommand(...)
  GH->>GH: лог + cmd_last_id
  ENG->>GH: CommandFallback(...) (queueing=false)
  GH->>ENG: UseTeamResource + CreateUnit(cmd_beacon)
  GH-->>ENG: true, true (команда выполнена и удалена)
```

## Ожидаемый результат

- В логе: `[custom-command] gadget initialized; commands: 34000 34001`,
  `spawned cmd_commander ...`, при постройке Warden — его появление с
  описанием команды-переключателя; при нажатии `B`/клике — `UnitCommand
  unit=... id=34000`, `[custom-command] beacon spawned id=... team=...
  pos=(...)`; при повторном заказе раньше 5 с или нехватке ресурсов заказ
  отклоняется (`AllowCommand` возвращает `false`), в `UnitRulesParams`
  пишется причина.
- Кнопка `H`/клик по `Warden Shield` переключает `shield_active`, меняет
  параметр `params` описания команды (`0`/`1`) и tooltip; в логе —
  `warden <id> shield=true/false`, при активном щите раз в 15 кадров
  списывается 1 энергия; при нуле энергии — `shield deactivated (no
  energy)`.
- В панели UI видны кнопки с подсветкой при выборе подходящего юнита и
  счётчик маяков; в логе `CommandNotify cmdID=34000/34001`.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/19-custom-command.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1);
- `assets.json` и генератор: созданы 4 S3O и `cmd_unit.tga`;
- `./pack.sh sdz` создал `dist/19-custom-command.sdz` (18 файлов);
- сигнатуры и семантика API сверены с `LuaSyncedCtrl.cpp`
  (`InsertUnitCmdDesc`, `EditUnitCmdDesc`, `RemoveUnitCmdDesc`,
  `UseTeamResource`, `CreateUnit`), `LuaSyncedRead.cpp`
  (`GetUnitCmdDescs`, `FindUnitCmdDesc`, `TestBuildOrder`, `ClosestBuildPos`),
  `LuaHandleSynced.cpp` (`AllowCommand`, `CommandFallback`), `LuaHandle.cpp`
  (`UnitCommand`, `CommandNotify`), `CommandAI.cpp`
  (`nonQueingCommands` → немедленный `CommandFallback`),
  `CommandDescription.h` (поля `SCommandDescription`), `gadgets.lua`
  (`RegisterCMDID`, `CommandFallback` `used, remove`).

Не проверялось: запуск с реальной игровой картой, реальное выполнение команд и отображение
кнопок в стандартной панели команд, клики по координатам панели, работа
`UnitPreDamaged`/`EditUnitCmdDesc` в рантайме, совместность с другими
гаджетами.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/19-custom-command.sdz | head -40
```

## Ограничения и риски

- Щит реализован через `UnitPreDamaged` (множитель урона), а не через
  `shieldWeaponDef`/`SetUnitShieldState`; он не перехватывает снаряды и
  отображается только в логе/панели, без визуального эффекта.
- Маяк создаётся сразу готовым (`Spring.CreateUnit` без `build=true`), без
  анимации строительства и без проверки стоимости в движке — все проверки
  в Lua.
- Перезарядка маяка хранится в памяти гаджета (`lastBeaconFrame`); при
  перезагрузке LuaRules/сохранении не сериализуется.
- `RemoveUnitCmdDesc` вызывается только в `Shutdown`; во время матча
  описания не удаляются.
- ID 34000/34001 могут конфликтовать с командами других гаджетов, если те
  используют те же значения (проверка дубликатов в `RegisterCMDID`).

## Источники

- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp) — `InsertUnitCmdDesc`, `EditUnitCmdDesc`, `RemoveUnitCmdDesc`, `GiveOrderToUnit`, `UseTeamResource`, `CreateUnit` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `GetUnitCmdDescs`, `FindUnitCmdDesc`, `TestBuildOrder`, `ClosestBuildPos` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp) — `AllowCommand`, `CommandFallback` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp) — `UnitCommand`, `CommandNotify`, `UnitPreDamaged` (`VERIFIED_SOURCE`).
- [`rts/Sim/Units/CommandAI/CommandAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp) — `nonQueingCommands` и немедленный `CommandFallback`, `InsertCommandDescription` (`VERIFIED_SOURCE`).
- [`rts/Sim/Units/CommandAI/CommandDescription.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandDescription.h) — структура `SCommandDescription` (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua) — `RegisterCMDID`, обёртка `CommandFallback` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaUnsyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp) — `Spring.GiveOrderToUnit` из LuaUI (`VERIFIED_SOURCE`).

См. также шаблон [minimal-game](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/README.md) и
[CLI движка](../getting-started/cli.md).

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/custom_command_gadget.lua`"

    ```lua
    -- Synced-гаджет пользовательских команд.
    -- Демонстрирует:
    --   * InsertUnitCmdDesc — добавление CMD_BEACON (commander) и CMD_SHIELD (warden);
    --   * EditUnitCmdDesc   — обновление params/tooltip переключателя щита;
    --   * RemoveUnitCmdDesc — удаление описаний при Shutdown;
    --   * AllowCommand      — валидация команды до попадания в очередь;
    --   * UnitCommand       — наблюдение за принятой командой;
    --   * CommandFallback   — выполнение не-нативных команд (queueing=false).

    function gadget:GetInfo()
        return {
            name = "Custom Commands",
            desc = "Маяк и щит Warden через пользовательские команды.",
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

    local LOG_TAG = "[custom-command]"
    local CMD_BEACON = 34000
    local CMD_SHIELD = 34001

    local BEACON_COST_METAL = 50
    local BEACON_COST_ENERGY = 50
    local BEACON_COOLDOWN_FRAMES = 150
    local BEACON_DISTANCE = 110

    local SHIELD_DRAIN_INTERVAL = 15
    local SHIELD_ENERGY_DRAIN = 1
    local SHIELD_DAMAGE_MULT = 0.35

    local DEF_COMMANDER = UnitDefNames["cmd_commander"] and UnitDefNames["cmd_commander"].id
    local DEF_WARDEN = UnitDefNames["cmd_warden"] and UnitDefNames["cmd_warden"].id
    local DEF_BEACON = UnitDefNames["cmd_beacon"] and UnitDefNames["cmd_beacon"].id

    local lastBeaconFrame = {}
    local shieldActive = {}
    local beaconCount = {}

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

    local function UpdateShieldDesc(unitID, active)
        local idx = Spring.FindUnitCmdDesc(unitID, CMD_SHIELD)
        if not idx then
            return
        end
        Spring.EditUnitCmdDesc(unitID, idx, {
            params = { active and "1" or "0", "Щит: выкл", "Щит: вкл" },
            tooltip = active
                and "Щит активен: урон x0.35, расход 2 энергии/с. Нажмите для отключения."
                or "Активировать щит Warden: урон x0.35, расход 2 энергии/с.",
        })
    end

    local function InsertCustomDescs(unitID, unitDefID)
        if unitDefID == DEF_COMMANDER and not Spring.FindUnitCmdDesc(unitID, CMD_BEACON) then
            Spring.InsertUnitCmdDesc(unitID, {
                id = CMD_BEACON,
                type = CMDTYPE.ICON,
                name = "Build Beacon",
                action = "cmd_build_beacon",
                tooltip = string.format(
                    "Построить маяк рядом с командиром (%d metal / %d energy, перезарядка %d с).",
                    BEACON_COST_METAL, BEACON_COST_ENERGY, BEACON_COOLDOWN_FRAMES / 30),
                queueing = false,
                hidden = false,
                disabled = false,
            })
        elseif unitDefID == DEF_WARDEN and not Spring.FindUnitCmdDesc(unitID, CMD_SHIELD) then
            Spring.InsertUnitCmdDesc(unitID, {
                id = CMD_SHIELD,
                type = CMDTYPE.ICON_MODE,
                name = "Warden Shield",
                action = "cmd_warden_shield",
                tooltip = "Переключить щит Warden (урон x0.35, расход 2 энергии/с).",
                params = { "0", "Щит: выкл", "Щит: вкл" },
                queueing = false,
                hidden = false,
                disabled = false,
            })
        end
    end

    local function FindBeaconPosition(unitID, unitTeam)
        local x, y, z = Spring.GetUnitPosition(unitID)
        if not x or not z then
            return nil
        end
        local fx, fy, fz = Spring.GetUnitDirection(unitID)
        local tx = x + (fx or 1) * BEACON_DISTANCE
        local tz = z + (fz or 0) * BEACON_DISTANCE
        local bx, bz = Snap(tx, tz)
        local by = Spring.GetGroundHeight(bx, bz)
        if DEF_BEACON then
            local blocking = Spring.TestBuildOrder(DEF_BEACON, bx, by, bz, 0)
            if blocking and blocking >= 2 then
                return bx, by, bz
            end
            local cx, cy, cz = Spring.ClosestBuildPos(unitTeam, DEF_BEACON, x, y, z, 260, 40, 0)
            if cx and cx > -1e5 and cz > -1e5 then
                return cx, cy, cz
            end
        end
        return nil
    end

    local function UpdateTeamParams(teamID)
        local active = 0
        for unitID, state in pairs(shieldActive) do
            if state then
                local team = Spring.GetUnitTeam(unitID)
                if team == teamID then
                    active = active + 1
                end
            end
        end
        Spring.SetTeamRulesParam(teamID, "cmd_beacons", beaconCount[teamID] or 0, { allied = true })
        Spring.SetTeamRulesParam(teamID, "cmd_shields_active", active, { allied = true })
    end

    function gadget:Initialize()
        gadgetHandler:RegisterCMDID(CMD_BEACON)
        gadgetHandler:RegisterCMDID(CMD_SHIELD)
        Spring.Echo(LOG_TAG, "gadget initialized; commands:", CMD_BEACON, CMD_SHIELD)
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
                        local uid = Spring.CreateUnit("cmd_commander", x, y, z, "east", teamID)
                        Spring.Echo(LOG_TAG, "spawned cmd_commander", uid, "for team", teamID)
                    end
                    SetStartingResources(teamID, 800, 800)
                    UpdateTeamParams(teamID)
                end
            end
        end
    end

    function gadget:UnitCreated(unitID, unitDefID, unitTeam)
        InsertCustomDescs(unitID, unitDefID)
    end

    function gadget:UnitFinished(unitID, unitDefID, unitTeam)
        InsertCustomDescs(unitID, unitDefID)
        if unitDefID == DEF_WARDEN then
            shieldActive[unitID] = false
            Spring.SetUnitRulesParam(unitID, "shield_active", 0, { allied = true })
            UpdateShieldDesc(unitID, false)
        end
    end

    function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
        lastBeaconFrame[unitID] = nil
        shieldActive[unitID] = nil
        if unitDefID == DEF_BEACON then
            beaconCount[unitTeam] = math.max(0, (beaconCount[unitTeam] or 0) - 1)
        end
        UpdateTeamParams(unitTeam)
    end

    function gadget:UnitTaken(unitID, unitDefID, oldTeam, newTeam)
        InsertCustomDescs(unitID, unitDefID)
        if unitDefID == DEF_BEACON then
            beaconCount[oldTeam] = math.max(0, (beaconCount[oldTeam] or 0) - 1)
            beaconCount[newTeam] = (beaconCount[newTeam] or 0) + 1
        end
        UpdateTeamParams(newTeam)
    end

    function gadget:UnitGiven(unitID, unitDefID, newTeam, oldTeam)
        InsertCustomDescs(unitID, unitDefID)
    end

    function gadget:AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua)
        if cmdID == CMD_BEACON then
            if unitDefID ~= DEF_COMMANDER then
                Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "wrong_unit", { allied = true })
                return false
            end
            local frame = Spring.GetGameFrame() or 0
            local last = lastBeaconFrame[unitID]
            if last and (frame - last) < BEACON_COOLDOWN_FRAMES then
                Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "cooldown", { allied = true })
                return false
            end
            local metal = Spring.GetTeamResources(unitTeam, "metal") or 0
            local energy = Spring.GetTeamResources(unitTeam, "energy") or 0
            if metal < BEACON_COST_METAL or energy < BEACON_COST_ENERGY then
                Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "resources", { allied = true })
                return false
            end
            Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "", { allied = true })
            return true
        elseif cmdID == CMD_SHIELD then
            if unitDefID ~= DEF_WARDEN then
                Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "wrong_unit", { allied = true })
                return false
            end
            Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "", { allied = true })
            return true
        end
        return true
    end

    function gadget:UnitCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
        if cmdID == CMD_BEACON or cmdID == CMD_SHIELD then
            Spring.SetUnitRulesParam(unitID, "cmd_last_id", cmdID, { allied = true })
            Spring.SetUnitRulesParam(unitID, "cmd_last_frame", Spring.GetGameFrame(), { allied = true })
            Spring.Echo(string.format("%s UnitCommand unit=%d id=%d", LOG_TAG, unitID, cmdID))
        end
    end

    function gadget:CommandFallback(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
        if cmdID == CMD_BEACON then
            local frame = Spring.GetGameFrame() or 0
            lastBeaconFrame[unitID] = frame

            local bx, by, bz = FindBeaconPosition(unitID, unitTeam)
            if not bx then
                Spring.Echo(LOG_TAG, "no valid build position for beacon near unit", unitID)
                Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "no_position", { allied = true })
                return true, true
            end

            local metalOk = Spring.UseTeamResource(unitTeam, "metal", BEACON_COST_METAL)
            local energyOk = metalOk and Spring.UseTeamResource(unitTeam, "energy", BEACON_COST_ENERGY)
            if not (metalOk and energyOk) then
                if metalOk then
                    Spring.AddTeamResource(unitTeam, "metal", BEACON_COST_METAL)
                end
                Spring.Echo(LOG_TAG, "insufficient resources for beacon")
                return true, true
            end

            local beaconID = Spring.CreateUnit("cmd_beacon", bx, by, bz, 0, unitTeam)
            if beaconID then
                beaconCount[unitTeam] = (beaconCount[unitTeam] or 0) + 1
                Spring.SetUnitRulesParam(beaconID, "cmd_beacon_owner", unitID, { allied = true })
                Spring.Echo(string.format("%s beacon spawned id=%d team=%d pos=(%.0f,%.0f,%.0f)",
                    LOG_TAG, beaconID, unitTeam, bx, by, bz))
            else
                Spring.AddTeamResource(unitTeam, "metal", BEACON_COST_METAL)
                Spring.AddTeamResource(unitTeam, "energy", BEACON_COST_ENERGY)
                Spring.Echo(LOG_TAG, "CreateUnit failed for beacon")
            end
            UpdateTeamParams(unitTeam)
            return true, true
        elseif cmdID == CMD_SHIELD then
            if unitDefID ~= DEF_WARDEN then
                return true, true
            end
            local active = not shieldActive[unitID]
            shieldActive[unitID] = active
            Spring.SetUnitRulesParam(unitID, "shield_active", active and 1 or 0, { allied = true })
            UpdateShieldDesc(unitID, active)
            UpdateTeamParams(unitTeam)
            Spring.Echo(string.format("%s warden %d shield=%s", LOG_TAG, unitID, tostring(active)))
            return true, true
        end
        return false, true
    end

    function gadget:UnitPreDamaged(unitID, unitDefID, unitTeam, damage, paralyzer, weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)
        if shieldActive[unitID] and damage and damage > 0 then
            return damage * SHIELD_DAMAGE_MULT, 1.0
        end
        return damage, 1.0
    end

    function gadget:GameFrame(frame)
        if frame % SHIELD_DRAIN_INTERVAL == 0 then
            for unitID, active in pairs(shieldActive) do
                if active then
                    if Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
                        local teamID = Spring.GetUnitTeam(unitID)
                        if teamID and not Spring.UseTeamResource(teamID, "energy", SHIELD_ENERGY_DRAIN) then
                            shieldActive[unitID] = false
                            Spring.SetUnitRulesParam(unitID, "shield_active", 0, { allied = true })
                            UpdateShieldDesc(unitID, false)
                            Spring.Echo(LOG_TAG, "shield deactivated (no energy), unit", unitID)
                            UpdateTeamParams(teamID)
                        end
                    else
                        shieldActive[unitID] = nil
                    end
                end
            end
        end
        if frame % 300 == 0 then
            Spring.Echo(LOG_TAG, "tick frame", frame, "beacons tracked:", beaconCount[0] or 0)
        end
    end

    function gadget:Shutdown()
        for _, unitID in ipairs(Spring.GetAllUnits()) do
            local idx = Spring.FindUnitCmdDesc(unitID, CMD_BEACON)
            if idx then
                Spring.RemoveUnitCmdDesc(unitID, idx)
            end
            idx = Spring.FindUnitCmdDesc(unitID, CMD_SHIELD)
            if idx then
                Spring.RemoveUnitCmdDesc(unitID, idx)
            end
        end
        Spring.Echo(LOG_TAG, "gadget shutdown (custom cmd descs removed)")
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

??? example "`LuaUI/Widgets/command_widget.lua`"

    ```lua
    -- Unsynced-виджет пользовательских команд:
    --   * кнопки в панели и горячие клавиши B (beacon), H (щит Warden);
    --   * GiveOrderToUnit из LuaUI;
    --   * CommandNotify — наблюдает выдачу пользовательских команд;
    --   * IsAbove/GetTooltip/MousePress — обработка панели.

    function widget:GetInfo()
        return {
            name = "Custom Command Panel",
            desc = "Панель и горячие клавиши пользовательских команд (B — маяк, H — щит).",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 10,
            enabled = true,
        }
    end

    local CMD_BEACON = 34000
    local CMD_SHIELD = 34001

    local beaconKey = nil
    local shieldKey = nil
    local buttonRects = { beacon = nil, shield = nil }
    local titleRect = nil

    local function GetRole(unitID)
        local defID = Spring.GetUnitDefID(unitID)
        if not defID then
            return nil
        end
        local ud = UnitDefs[defID]
        return ud and ud.customParams and ud.customParams.cmdRole or nil
    end

    local function FindSelectedByRole(role)
        local selected = Spring.GetSelectedUnits()
        if not selected then
            return nil
        end
        for _, unitID in ipairs(selected) do
            if GetRole(unitID) == role then
                return unitID
            end
        end
        return nil
    end

    local function IssueCommand(cmdID, role, label)
        local unitID = FindSelectedByRole(role)
        if not unitID then
            Spring.Echo("[custom-command] выберите юнита с ролью " .. tostring(role))
            return false
        end
        local ok = Spring.GiveOrderToUnit(unitID, cmdID, {}, {})
        Spring.Echo(string.format("[custom-command] %s -> unit %d, ok=%s", label, unitID, tostring(ok)))
        return ok
    end

    local function ComputePanel(viewSizeX, viewSizeY)
        local x = 16
        local w = 430
        local h = 150
        local y = viewSizeY - h - 16
        buttonRects.beacon = { x + 12, y + 18, x + 204, y + 58 }
        buttonRects.shield = { x + 216, y + 18, x + 408, y + 58 }
        titleRect = { x, y, x + w, y + h }
        return x, y, w, h
    end

    local function InRect(px, py, rect)
        return rect and px >= rect[1] and px <= rect[3] and py >= rect[2] and py <= rect[4]
    end

    function widget:Initialize()
        beaconKey = Spring.GetKeyCode("b")
        shieldKey = Spring.GetKeyCode("h")
        Spring.Echo("[custom-command] command widget initialized (B/H)")
    end

    function widget:Shutdown()
        Spring.Echo("[custom-command] command widget shutdown")
    end

    function widget:KeyPress(key, mods, isRepeat)
        if isRepeat then
            return false
        end
        if key == beaconKey then
            return IssueCommand(CMD_BEACON, "commander", "Build Beacon (B)") and true or false
        elseif key == shieldKey then
            return IssueCommand(CMD_SHIELD, "warden", "Warden Shield (H)") and true or false
        end
        return false
    end

    function widget:CommandNotify(cmdID, cmdParams, options)
        if cmdID == CMD_BEACON or cmdID == CMD_SHIELD then
            Spring.Echo(string.format("[custom-command] CommandNotify cmdID=%d", cmdID))
        end
        return false -- не удалять команду
    end

    function widget:IsAbove(x, y)
        local vsx, vsy = Spring.GetViewGeometry()
        ComputePanel(vsx, vsy)
        return InRect(x, y, titleRect)
    end

    function widget:GetTooltip(x, y)
        local vsx, vsy = Spring.GetViewGeometry()
        ComputePanel(vsx, vsy)
        if InRect(x, y, buttonRects.beacon) then
            return "Построить маяк рядом с выбранным командиром (50M/50E)"
        end
        if InRect(x, y, buttonRects.shield) then
            return "Переключить щит выбранного Warden (расход энергии)"
        end
        return "Панель пользовательских команд"
    end

    function widget:MousePress(x, y, button)
        if button ~= 1 then
            return false
        end
        if InRect(x, y, buttonRects.beacon) then
            IssueCommand(CMD_BEACON, "commander", "Build Beacon (клик)")
            return true
        end
        if InRect(x, y, buttonRects.shield) then
            IssueCommand(CMD_SHIELD, "warden", "Warden Shield (клик)")
            return true
        end
        return false
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local x, y, w, h = ComputePanel(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()

        gl.Color(0.08, 0.05, 0.02, 0.78)
        gl.Rect(x, y, x + w, y + h)
        gl.Color(0.95, 0.62, 0.3, 0.9)
        gl.Rect(x, y + h - 2, x + w, y + h)

        gl.Color(0.98, 0.95, 0.9, 0.98)
        gl.Text("Пользовательские команды (B / H)", x + 12, y + h - 20, 15, "so")

        for name, rect in pairs(buttonRects) do
            local selected = (name == "beacon") and FindSelectedByRole("commander") or FindSelectedByRole("warden")
            gl.Color(selected and 0.25 or 0.15, selected and 0.24 or 0.15, selected and 0.18 or 0.14, 0.92)
            gl.Rect(rect[1], rect[2], rect[3], rect[4])
            gl.Color(selected and 0.95 or 0.6, selected and 0.7 or 0.55, selected and 0.35 or 0.45, 0.95)
            gl.Rect(rect[1], rect[4] - 2, rect[3], rect[4])
            local label = (name == "beacon") and "B: Build Beacon" or "H: Warden Shield"
            gl.Color(0.95, 0.95, 0.95, 0.95)
            gl.Text(label, (rect[1] + rect[3]) * 0.5, rect[2] + 16, 14, "cso")
        end

        local beaconCount = teamID and (Spring.GetTeamRulesParam(teamID, "cmd_beacons") or 0) or 0
        local info = string.format("Маяков: %d  |  Выбранных юнитов: %d",
            math.floor(beaconCount), #(Spring.GetSelectedUnits() or {}))
        gl.Color(0.82, 0.78, 0.7, 0.9)
        gl.Text(info, x + 12, y + h - 56, 12, "so")
        gl.Text("Щит: CommandFallback + EditUnitCmdDesc; маяк: CreateUnit (50M/50E).", x + 12, y + 6, 11, "so")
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
            name = "CommandDemo",
            startUnit = "cmd_commander",
        },
    }
    ```

??? example "`gamedata/unitdefs.lua`"

    ```lua
    -- cmd_commander — строитель с пользовательской командой «Построить маяк»;
    -- cmd_warden    — боевой юнит с пользовательской командой «Щит»;
    -- cmd_pylon     — обычная постройка (native buildOptions);
    -- cmd_beacon    — маяк, создаваемый пользовательской командой через CreateUnit.
    local unitDefs = {
        cmd_commander = {
            name = "Custom Commander",
            description = "Строитель: Pylon, Warden; пользовательская команда Build Beacon.",
            objectname = "cmd_commander.s3o",
            script = "none.lua",
            health = 800,
            metalcost = 100,
            energycost = 100,
            buildtime = 100,
            builddistance = 160,
            workertime = 25,
            buildoptions = { "cmd_pylon", "cmd_warden" },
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
                cmdRole = "commander",
            },
        },

        cmd_pylon = {
            name = "Custom Pylon",
            description = "Пилон 2x2: +4 энергии/с, +1 металла/с.",
            objectname = "cmd_pylon.s3o",
            script = "none.lua",
            health = 600,
            metalcost = 90,
            energycost = 70,
            buildtime = 130,
            canmove = false,
            builder = false,
            footprintx = 2,
            footprintz = 2,
            yardmap = "oooo",
            metalmake = 1,
            energymake = 4,
            metalstorage = 300,
            energystorage = 300,
            sightdistance = 280,
            collisionvolumescales = "44 34 44",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                cmdRole = "pylon",
            },
        },

        cmd_beacon = {
            name = "Custom Beacon",
            description = "Маяк 2x2, создаваемый пользовательской командой: radar 900, sight 650.",
            objectname = "cmd_beacon.s3o",
            script = "none.lua",
            health = 400,
            metalcost = 50,
            energycost = 50,
            buildtime = 60,
            canmove = false,
            builder = false,
            footprintx = 2,
            footprintz = 2,
            yardmap = "oooo",
            radardistance = 900,
            sightdistance = 650,
            energymake = 1,
            metalstorage = 200,
            energystorage = 200,
            collisionvolumescales = "28 40 28",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                cmdRole = "beacon",
            },
        },

        cmd_warden = {
            name = "Custom Warden",
            description = "Боевой юнит с cmd_laser и пользовательской командой Warden Shield.",
            objectname = "cmd_warden.s3o",
            script = "none.lua",
            health = 650,
            metalcost = 180,
            energycost = 150,
            buildtime = 210,
            canmove = true,
            speed = 70,
            turnrate = 650,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = {
                { name = "cmd_laser" },
            },
            sightdistance = 460,
            collisionvolumescales = "34 22 42",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = {
                cmdRole = "warden",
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

        cmd_laser = {
            weapontype = "LaserCannon",
            name = "Warden Laser",
            range = 320,
            reloadtime = 1.05,
            weaponvelocity = 850,
            duration = 0.03,
            damage = { default = 48 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[1.0 0.65 0.3]],
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    local modinfo = {
        name        = "Custom Command Demo",
        shortname   = "CCMD",
        game        = "Custom Command Demo",
        shortgame   = "CCMD",
        description = "Пользовательские команды: Insert/Edit/RemoveUnitCmdDesc, AllowCommand, CommandFallback, UnitCommand, CommandNotify.",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/custom_command_gadget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/LuaRules/Gadgets/custom_command_gadget.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/LuaRules/main.lua)
    - [`LuaUI/Widgets/command_widget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/LuaUI/Widgets/command_widget.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/gamedata/movedefs.lua)
    - [`gamedata/sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/gamedata/sidedata.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/modinfo.lua)
    - [`objects3d/cmd_beacon.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/objects3d/cmd_beacon.s3o)
    - [`objects3d/cmd_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/objects3d/cmd_commander.s3o)
    - [`objects3d/cmd_pylon.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/objects3d/cmd_pylon.s3o)
    - [`objects3d/cmd_warden.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/objects3d/cmd_warden.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/tools/generate_assets.py)
    - [`unittextures/cmd_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/unittextures/cmd_unit.tga)

<div class="lesson-nav" markdown>

[← 18-detection-system — система обнаружения](18-detection-system.md){ .md-button }

[Далее: 20-factions — система фракций (Aurora и Ember) →](20-factions.md){ .md-button .md-button--primary .lesson-next }

</div>
