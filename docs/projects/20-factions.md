<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 20-factions — система фракций (Aurora и Ember)

**Каталог проекта:** [`examples/projects/20-factions/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/20-factions/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`faction_gadget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/LuaRules/Gadgets/faction_gadget.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/LuaRules/main.lua), [`faction_widget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/LuaUI/Widgets/faction_widget.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/README.md), [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/assets.json), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/gamedata/movedefs.lua), [`sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/gamedata/sidedata.lua), [`unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/gamedata/unitdefs.lua), [`weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/gamedata/weapondefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/modinfo.lua), [`fac_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/objects3d/fac_commander.s3o), [`fac_generator.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/objects3d/fac_generator.s3o), [`fac_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/objects3d/fac_tank.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/tools/generate_assets.py), [`fac_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/20-factions/unittextures/fac_unit.tga)

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): две фракции **Aurora** и
**Ember** с `gamedata/sidedata.lua`, отдельными UnitDef/WeaponDef, выбором
фракции в synced-гаджете по `side`/team key/fallback и UI-индикацией.

## Назначение

- Показать корректный формат `gamedata/sidedata.lua`, который реально читает
  движок (`SideParser`, а не файл с именем `sides.lua`).
- Продемонстрировать выбор фракции команды по полю `Side` из start script
  (`Spring.GetTeamInfo`), резервно — по team custom key `faction` и по
  чётности `teamID`.
- Объяснить и показать разницу между `side` (фракция команды), `team`
  (экономика/юниты/цвет/стартовая позиция) и `allyteam` (альянс: общий LOS,
  дипломатия, победа).
- Дать две фракции с разными характеристиками и оружием:
  - Aurora: `fac_aurora_commander`, `fac_aurora_generator` (+6 E/s, +2 M/s),
    `fac_aurora_tank` (`fac_aurora_cannon`, 36 урона);
  - Ember: `fac_ember_commander`, `fac_ember_generator` (+5 E/s, +4 M/s),
    `fac_ember_tank` (`fac_ember_cannon`, 46 урона).
- Показать UI-панель с названием фракции, `side`, `allyteam`, цветом команды,
  числом юнитов/командиров и списком команд с фракциями (из `RulesParams`).

## Требования

- Recoil Engine `2026.11.11`, карта в `maps/`, полное имя игры —
  `Factions Demo 0.1.0`.
- Для проверки двух фракций одновременно нужны две команды (два игрока/клиента
  или стартовый скрипт с двумя командами; при одной команде фракция также
  определяется и отображается).
- `bash`, `zip`/`7z`, Python 3, `luac`.

## Структура

```text
20-factions/
├── modinfo.lua
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua                # ground_small
│   ├── sidedata.lua                # Aurora -> fac_aurora_commander, Ember -> fac_ember_commander
│   ├── unitdefs.lua                # 2 фракции × commander/generator/tank
│   └── weapondefs.lua              # noweapon, fac_aurora_cannon, fac_ember_cannon
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── faction_gadget.lua      # выбор фракции, RulesParams, /faction
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── faction_widget.lua      # панель фракций и цвет команды
├── objects3d/                      # fac_commander/generator/tank.s3o
├── unittextures/fac_unit.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

## Ресурсы и модели

Модели `fac_commander.s3o`, `fac_generator.s3o`, `fac_tank.s3o` (общие для
двух фракций, различаются статы и командный цвет) и текстура `fac_unit.tga`
генерируются процедурно из `assets.json` скриптом
`tools/generate_assets.py`. Сторонние ассеты не используются.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/20-factions.sdz
./pack.sh sd7        # dist/20-factions.sd7 (7z/LZMA)
```

```bash
cp dist/20-factions.sdz "$DATA_DIR/games/"
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         --game "Factions Demo 0.1.0" --map "<имя карты>"
```

Пример назначения фракций в start script:

```ini
[TEAM0] { TeamLeader=0; AllyTeam=0; Side=Aurora; RgbColor=0.25 0.6 1.0; }
[TEAM1] { TeamLeader=0; AllyTeam=1; Side=Ember;  RgbColor=1.0 0.45 0.25; }
```

## Объяснение реализации

### `gamedata/sidedata.lua` и SideParser

`rts/Sim/Misc/SideParser.cpp` загружает именно `gamedata/sidedata.lua`
(`LuaParser parser("gamedata/sidedata.lua", ...)`), читает массив таблиц
`root.SubTable(i)` и поля:

- `name` (обязательно, непустое; хранится в нижнем регистре как `sideName`,
  исходное — `caseName`);
- `startUnit` (обязательно, непустое; приводится к нижнему регистру).

Файл проекта:

```lua
return {
    { name = "Aurora", startUnit = "fac_aurora_commander" },
    { name = "Ember",  startUnit = "fac_ember_commander"  },
}
```

Значения доступны Lua через `Spring.GetSideData()` (массив
`SideSpec { sideName, caseName, startUnit }`),
`Spring.GetSideData(sideName)` и `Spring.GetSideData(sideID)`
(`rts/Lua/LuaSyncedRead.cpp`). Движок не использует `startUnit` для
автоспавна сам по себе (это делает basecontent-гаджет `game_spawn.lua` при
наличии и/или наш `faction_gadget.lua`), но значение важно для
совместимости.

> В исходниках `2026.11.11` нет парсера `gamedata/sides.lua`; историческое
> имя `sides.lua` не читается. Использован реальный путь
> `gamedata/sidedata.lua`.

### `side` vs `team` vs `allyteam`

- **`side`** — строковая метка фракции у команды (из `Side=...` start script,
  хранится `CTeam::sideName`, читается 5-м возвратом
  `Spring.GetTeamInfo(teamID)`). В `UnitDef` поле `side` движком
  `UnitDef::UnitDef` не читается; в проекте фракция юнита продублирована в
  `customParams.faction` как метаданные и в `UnitRulesParams` (`faction`,
  `faction_role`) через гаджет.
- **`team`** (`TeamID`) — владелец юнитов, ресурсов, цвета и стартовой
  позиции; у каждой команды своя фракция.
- **`allyteam`** (`AllyTeamID`) — группа союзных команд: общий LOS/радар,
  дипломатия (команды одного альянса никогда не враждебны) и общие цели
  победы. В `GameStart` гаджет пишет `faction_allyteam` в `TeamRulesParams`.

### Synced-гаджет `faction_gadget.lua`

1. Таблица `FACTIONS` сопоставляет ключи `aurora`/`ember` с названиями,
   `side` и именами UnitDef; `SIDE_ALIASES` — регистронезависимые алиасы
   (`aurora`, `ember`, `emb`).
2. `ResolveFaction(teamID)`:
   - читает `side` из `Spring.GetTeamInfo(teamID, true)`; если это известная
     фракция — возвращает её (`source = "side"`);
   - иначе смотрит `customTeamKeys` (8-й возврат `GetTeamInfo`) поля
     `faction`/`Faction` (`source = "teamkey"`);
   - иначе fallback по чётности `teamID`: чётный → `aurora`, нечётный →
     `ember` (`source = "parity"`).
3. `GameStart`: для каждой не-Gaia команды определяет фракцию, при пустом
   мире спавнит `<faction>_commander` на стартовой позиции
   (`Spring.GetTeamStartPosition`, `Spring.CreateUnit`) и выдаёт 900/900
   metal/energy; в `TeamRulesParams` с `{ public = true }` публикуются
   `faction`, `faction_name`, `faction_side`, `faction_allyteam`,
   `faction_units`, `faction_commanders`.
4. `UnitCreated`/`UnitFinished`/`UnitDestroyed`/`UnitTaken`/`UnitGiven`:
   проставляют юнитам `faction`/`faction_role` (`UnitRulesParams`) и
   пересчитывают состав команды (`PublishTeam`).
5. `GameFrame` раз в 60 кадров обновляет `PublishTeam`, раз в 300 — пишет
   сводку в лог.
6. Чат-команда `/faction` регистрируется через
   `gadgetHandler:AddChatAction("faction", ChatFaction, help)` и
   `Script.AddActionFallback("faction ", help)` (в `AddActionFallback`
   второй аргумент — строка справки, см. `LuaHandleSynced.cpp`;
   `Script.RemoveActionFallback` вызывается в `Shutdown`); в обработчике
   `ChatFaction(cmd, line, words, playerID)` находит команду игрока через
   `Spring.GetPlayerInfo(playerID, false)` (4-й возврат `TeamID`) и печатает
   `side`, фракцию и список юнитов фракции.

### Виджет `faction_widget.lua`

`DrawScreen` для своей команды читает `Spring.GetMyTeamID`,
`Spring.GetTeamRulesParam` (`faction`, `faction_name`, `faction_side`,
`faction_units`, `faction_commanders`), `Spring.GetTeamInfo`,
`Spring.GetTeamColor` и рисует панель: цветовой образец команды, название
фракции и ключ, `side`/`allyteam`, число юнитов и командиров, наличие AI и
`incomeMultiplier`, а также список команд с известными `faction_name`
(до 6 строк, своя команда помечена `*`).

```mermaid
flowchart LR
  SS["start-script Side=Aurora|Ember"] --> TI["Spring.GetTeamInfo<br/>side, allyteam, customTeamKeys"]
  SD["gamedata/sidedata.lua<br/>Aurora / Ember"] --> SP["SideParser"]
  TI --> G["faction_gadget.lua (synced)"]
  SD --> G
  G -->|"CreateUnit faction_commander<br/>SetTeamRulesParam{public}"| RP["TeamRulesParams<br/>faction*"]
  RP --> W["faction_widget.lua (LuaUI)"]
  G -->|"/faction"| CHAT["Чат/лог"]
```

## Ожидаемый результат

- В логе: `[factions] gadget initialized`; для каждой команды строка
  `[factions] team=<id> -> faction=aurora|ember (<Name>), source=side|teamkey|parity`;
  `spawned fac_<faction>_commander ... for team ...`; периодические сводки
  `[factions] tick frame=... team=... faction=... units=... commanders=...`.
- В игре у команды появляется командир выбранной фракции; он строит
  генератор и танк своей фракции (постройки и оружие различаются).
- В левом верхнем углу — панель «Фракции Recoil» с цветом команды,
  названием фракции, `side`, `allyteam`, числом юнитов/командиров и списком
  команд; команда `/faction` в чате выводит сведения о фракции текущей
  команды.
- При `Side=Aurora` у нечётной команды (teamID 1) выбирается Aurora, а не
  fallback Ember; без `Side` — Aurora для чётных и Ember для нечётных.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/20-factions.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1);
- `assets.json` и генератор: созданы 3 S3O и `fac_unit.tga`;
- `./pack.sh sdz` создал `dist/20-factions.sdz` (17 файлов);
- формат `sidedata.lua` сверен с `rts/Sim/Misc/SideParser.cpp` (поля
  `name`, `startUnit`, массив с индекса 1, нижний регистр),
  `cont/base/springcontent/gamedata/sidedata.lua` и
  `LuaSyncedRead::GetSideData`;
- выбор фракции и team keys сверены с `LuaSyncedRead::GetTeamInfo`
  (возвраты `side`, `customTeamKeys`) и `Spring.GetPlayerInfo`;
- чат-действие `/faction` сверено с `LuaGadgets/actions.lua`
  (`func(cmd, line, words, playerID) -> boolean`) и примерами
  `share_control.lua`/`share_levels.lua`;
- отсутствие чтения `side` из UnitDef в `UnitDef::UnitDef` проверено по
  `rts/Sim/Units/UnitDef.cpp`.

Не проверялось: запуск с реальной игровой картой, спавн командиров (в т. ч. отсутствие
дублирования с `game_spawn.lua`), фактическое отображение панели и списка
команд, работа `/faction`, поведение при нескольких командах/союзниках.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/20-factions.sdz | head -40
```

## Ограничения и риски

- Фракция фиксируется в `GameStart`; смена фракции в середине матча не
  поддерживается (юниты уже принадлежат выбранной фракции).
- `Side` в start script не проверяется движком по `sidedata.lua`: при опечатке
  (`Side=Auroa`) гаджет уйдёт на fallback `parity` (и это будет видно в логе
  как `source=parity`). Проверка `sidedata`/`GetSideData` не выполняется.
- `startUnit` в `sidedata.lua` может быть использован basecontent-гаджетом
  `game_spawn.lua`, если он загружен; наш гаджет проверяет наличие юнитов у
  команды и не спавнит повторно, но при нестандартной сборке возможны
  различия в порядке спавна.
- Модели общие для обеих фракций; различия только в цвете команды, статах и
  оружии.

## Источники

- [`rts/Sim/Misc/SideParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp) — загрузка `gamedata/sidedata.lua`, поля `name`/`startUnit` (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/gamedata/sidedata.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/sidedata.lua) — базовый формат sidedata (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `GetTeamInfo`, `GetSideData`, `GetPlayerInfo` (`VERIFIED_SOURCE`).
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp) — парсинг UnitDef (поле `side` не читается) (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/LuaGadgets/actions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua) — чат-действия `AddChatAction` (`VERIFIED_SOURCE`).
- [`doc/site/content/articles/team-terminology.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/team-terminology.markdown) — терминология team/allyteam/side (`DOCUMENTED`).

См. также [CLI движка](../getting-started/cli.md) и шаблон
[rts-starter](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md).

<div class="lesson-nav" markdown>

[← 19-custom-command — пользовательская игровая команда](19-custom-command.md){ .md-button }

[Далее: 21-tech-tree — технологическое дерево →](21-tech-tree.md){ .md-button .md-button--primary .lesson-next }

</div>
