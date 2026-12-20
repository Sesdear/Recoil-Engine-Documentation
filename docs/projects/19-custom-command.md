<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 19-custom-command — пользовательская игровая команда

**Каталог проекта:** [`examples/projects/19-custom-command/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/19-custom-command/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`custom_command_gadget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/LuaRules/Gadgets/custom_command_gadget.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/LuaRules/main.lua), [`command_widget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/LuaUI/Widgets/command_widget.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/README.md), [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/assets.json), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/gamedata/movedefs.lua), [`sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/gamedata/sidedata.lua), [`unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/gamedata/unitdefs.lua), [`weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/gamedata/weapondefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/modinfo.lua), [`cmd_beacon.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/objects3d/cmd_beacon.s3o), [`cmd_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/objects3d/cmd_commander.s3o), [`cmd_pylon.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/objects3d/cmd_pylon.s3o), [`cmd_warden.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/objects3d/cmd_warden.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/tools/generate_assets.py), [`cmd_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/19-custom-command/unittextures/cmd_unit.tga)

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

<div class="lesson-nav" markdown>

[← 18-detection-system — система обнаружения](18-detection-system.md){ .md-button }

[Далее: 20-factions — система фракций (Aurora и Ember) →](20-factions.md){ .md-button .md-button--primary .lesson-next }

</div>
