<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 14-production-chain — производственная цепочка

**Каталог проекта:** [`examples/projects/14-production-chain/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/14-production-chain/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`production_chain.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/LuaRules/Gadgets/production_chain.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/LuaRules/main.lua), [`chain_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/LuaUI/Widgets/chain_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/README.md), [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/assets.json), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/gamedata/movedefs.lua), [`sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/gamedata/sidedata.lua), [`unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/gamedata/unitdefs.lua), [`weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/gamedata/weapondefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/modinfo.lua), [`pc_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_commander.s3o), [`pc_factory.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_factory.s3o), [`pc_heavy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_heavy.s3o), [`pc_miner.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_miner.s3o), [`pc_refinery.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_refinery.s3o), [`pc_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/objects3d/pc_tank.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/tools/generate_assets.py), [`pc_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/14-production-chain/unittextures/pc_unit.tga)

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

<div class="lesson-nav" markdown>

[← 13-custom-economy — пользовательская экономика (Research Points)](13-custom-economy.md){ .md-button }

[Далее: 15-game-hud — игровой HUD на RmlUi →](15-game-hud.md){ .md-button .md-button--primary .lesson-next }

</div>
