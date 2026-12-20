<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 21-tech-tree — технологическое дерево

**Каталог проекта:** [`examples/projects/21-tech-tree/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/21-tech-tree/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`tech_tree_gadget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/LuaRules/Gadgets/tech_tree_gadget.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/LuaRules/main.lua), [`tech_widget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/LuaUI/Widgets/tech_widget.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/README.md), [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/assets.json), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/gamedata/movedefs.lua), [`sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/gamedata/sidedata.lua), [`unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/gamedata/unitdefs.lua), [`weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/gamedata/weapondefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/modinfo.lua), [`tech_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/objects3d/tech_commander.s3o), [`tech_generator.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/objects3d/tech_generator.s3o), [`tech_heavy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/objects3d/tech_heavy.s3o), [`tech_lab.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/objects3d/tech_lab.s3o), [`tech_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/objects3d/tech_tank.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/tools/generate_assets.py), [`tech_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/21-tech-tree/unittextures/tech_unit.tga)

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

<div class="lesson-nav" markdown>

[← 20-factions — система фракций (Aurora и Ember)](20-factions.md){ .md-button }

[Далее: 22-custom-shader — пользовательский GLSL-шейдер в LuaUI →](22-custom-shader.md){ .md-button .md-button--primary .lesson-next }

</div>
