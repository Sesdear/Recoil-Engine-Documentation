<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 26-minimal-rts — минимальная RTS с двумя фракциями

**Каталог проекта:** [`examples/projects/26-minimal-rts/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/26-minimal-rts/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`rts_gameplay.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/LuaRules/Gadgets/rts_gameplay.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/LuaRules/main.lua), [`rts_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/LuaUI/Widgets/rts_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/README.md), [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/assets.json), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/gamedata/movedefs.lua), [`sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/gamedata/sidedata.lua), [`unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/gamedata/unitdefs.lua), [`weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/gamedata/weapondefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/modinfo.lua), [`rts_air.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_air.s3o), [`rts_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_commander.s3o), [`rts_engineer.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_engineer.s3o), [`rts_factory.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_factory.s3o), [`rts_generator.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_generator.s3o), [`rts_infantry.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_infantry.s3o), [`rts_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_tank.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/tools/generate_assets.py), [`rts_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/unittextures/rts_unit.tga)

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): связный каркас RTS из двух
фракций (**Aurora** и **Ember**) — командир, инженер, пехота, танк, авиация,
генератор и завод; нативная экономика metal/energy, строительство, оружие,
synced-гаджет старта/фракций/поражения/победы и OpenGL HUD.

## Назначение

- Показать полный минимальный комплект игры Recoil в одном проекте:
  - `modinfo.lua`, `gamedata/sidedata.lua` (две стороны), `unitdefs.lua`,
    `weapondefs.lua`, `movedefs.lua`, `modrules.lua`;
  - 14 UnitDef (2 фракции × 7 ролей), 1 общий MoveDef, 7 WeaponDef
    (`noweapon` + 6 боевых), процедурные S3O-модели и TGA;
  - synced-гаджет `rts_gameplay.lua`: определение фракции, стартовый спавн
    командира/ресурсов, учёт потерь, простая победа через `Spring.GameOver`;
  - LuaUI-виджет `rts_hud.lua`: ресурсы, фракция/цвет, выбранный юнит,
    подсказки и баннер победы/поражения.
- Дать учебную основу, которую можно расширять (AI, баланс, анимации,
  дополнительные здания/юниты), не выдавая её за готовую коммерческую игру.

## Требования

- Recoil Engine `2026.11.11`, карта в `maps/` для запуска матча; полное имя
  игры — `Minimal Recoil RTS 0.1.0`.
- Для проверки победы/поражения желательно две команды (два игрока/клиента
  или стартовый скрипт с двумя командами); при одной команде старт, экономика,
  строительство и HUD работают, но условие победы (нужно ≥ 2 команд) не
  срабатывает.
- `bash`, `zip`/`7z`, Python 3 (генерация моделей), `luac` (проверка
  синтаксиса).

## Структура

```text
26-minimal-rts/
├── modinfo.lua                     # name="Minimal Recoil RTS", version="0.1.0", modtype=1
├── assets.json                     # манифест 7 S3O и TGA
├── gamedata/
│   ├── modrules.lua                # constructionDecay = false
│   ├── movedefs.lua                # ground_small (2×2, Tank)
│   ├── sidedata.lua                # Aurora -> aurora_commander, Ember -> ember_commander
│   ├── unitdefs.lua                # 2 фракции × 7 юнитов (генерируется из FACTIONS)
│   └── weapondefs.lua              # noweapon + 6 LaserCannon
├── LuaRules/
│   ├── main.lua                    # synced entry -> luagadgets/gadgets.lua (VFS.BASE)
│   ├── draw.lua                    # unsynced entry
│   └── Gadgets/
│       └── rts_gameplay.lua        # фракции, спавн, ресурсы, победа/поражение
├── LuaUI/
│   ├── main.lua                    # entry -> LuaHandler/handler.lua
│   └── Widgets/
│       └── rts_hud.lua             # HUD: ресурсы, фракция, выбранный юнит, баннер
├── objects3d/                      # rts_commander/engineer/infantry/tank/air/generator/factory.s3o
├── unittextures/
│   └── rts_unit.tga
├── tools/
│   └── generate_assets.py          # генератор S3O + TGA
├── pack.sh                         # .sdz (ZIP) / .sd7 (7z/LZMA)
└── README.md
```

## Ресурсы и модели

Все 7 моделей (`rts_commander.s3o`, `rts_engineer.s3o`, `rts_infantry.s3o`,
`rts_tank.s3o`, `rts_air.s3o`, `rts_generator.s3o`, `rts_factory.s3o`) и
общая текстура `rts_unit.tga` генерируются процедурно из `assets.json`
скриптом `tools/generate_assets.py`. Формат S3O соответствует
`rts/Rendering/Models/s3o.h`/`S3OParser.cpp` (заголовок 52 байта, piece
52 байта, вершина 8 float32, индексы int32), TGA — несжатый 32-битный BGRA.
Сторонние ассеты не используются. `pack.sh` запускает генератор
автоматически, если `objects3d/` пуст.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/26-minimal-rts.sdz
./pack.sh sd7        # dist/26-minimal-rts.sd7
7z l dist/26-minimal-rts.sdz | head -30
```

Запуск на карте (пример с изолированным data-dir):

```bash
export DATA_DIR=/tmp/recoil-rts-data
mkdir -p "$DATA_DIR/games" "$DATA_DIR/maps"
cp dist/26-minimal-rts.sdz "$DATA_DIR/games/"
cp /path/to/map.sd7 "$DATA_DIR/maps/"

./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-rts-wd \
         --game "Minimal Recoil RTS 0.1.0" --map "<имя карты>"
```

Для двух фракций в одном матче используйте start script с двумя командами и
разными `Side` (например, `Side=Aurora` для team 0 и `Side=Ember` для
team 1; `GameType=Minimal Recoil RTS 0.1.0`). Без `Side` гаджет выбирает
фракцию по чётности `teamID` (чётные — Aurora, нечётные — Ember), что удобно
для быстрого одиночного теста. Для headless-проверки используйте
`spring-headless` с start script (`IsHost=1`, `OnlyLocal=1` или
хост+клиент).

## Объяснение реализации

### Фракции и `sidedata.lua`

`gamedata/sidedata.lua` возвращает массив сторон в формате
`rts/Sim/Misc/SideParser.cpp`:

```lua
return {
    { name = "Aurora", startUnit = "aurora_commander" },
    { name = "Ember",  startUnit = "ember_commander"  },
}
```

`SideParser` читает `gamedata/sidedata.lua` (не `sides.lua`), поля `name` и
`startUnit`; `Spring.GetSideData` отдаёт `sideName`/`caseName`/`startUnit`.
В `rts_gameplay.lua` `ResolveFaction(teamID)` определяет фракцию команды так:

1. `side` из `Spring.GetTeamInfo(teamID, true)` (5-й возврат) — если
   `aurora`/`ember` (регистр не важен), источник `side`;
2. иначе team custom keys `faction`/`Faction` (8-й возврат `GetTeamInfo`) —
   источник `teamkey`;
3. иначе fallback по чётности `teamID` — `aurora` для чётных, `ember` для
   нечётных (`parity`).

У каждой фракции свой командир: `aurora_commander` / `ember_commander`.
В `UnitDef` поле `side` движком не читается; принадлежность юнита фракции
задана в `customParams.faction`/`role` (и в имени UnitDef) и дублируется в
`UnitRulesParams` (`rts_role`, `rts_faction`) гаджетом.

### Юниты (14 UnitDef)

`gamedata/unitdefs.lua` строит таблицу из массива `FACTIONS` (две записи:
`aurora` с `hpMul = 1.0`, `ember` с `hpMul = 1.2`), создавая для каждой
префиксные имена `<key>_<role>`:

| Роль (суффикс) | Описание | Ключевые поля |
|---|---|---|
| `commander` | мобильный командир-строитель | `builder=true`, `workerTime=30`, `buildDistance=165`, `buildOptions={key_generator, key_factory}`, `speed=70`, `health=2200×mul`, `sightDistance=480` |
| `generator` | здание 2×2 | `yardMap="oooo oooo"`, `metalMake=2`, `energyMake=8`, `metalStorage=800`, `energyStorage=800`, стоимость 100/80 |
| `factory` | завод 4×4 | `builder=true`, `workerTime=40`, `buildDistance=200`, `yardMap` 4×4, `buildOptions={engineer, infantry, tank, air}`, стоимость 350/300 |
| `engineer` | мобильный инженер | `builder=true`, `workerTime=20`, `buildDistance=140`, `buildOptions={key_generator}`, `canRepair/canReclaim/canAssist`, стоимость 70/50 |
| `infantry` | пехота | `weapons={{name=key_rifle}}`, `speed=95`, `health=190×mul`, стоимость 55/35 |
| `tank` | танк | `weapons={{name=key_tank_cannon}}`, `speed=90`, `health=560×mul`, стоимость 160/130 |
| `air` | авиация | `canMove=true`, `canFly=true`, `cruiseAltitude=200`, `speed=190`, `turnRate=320`, `maxAcc=0.1`, `turnRadius=420`, без `movementClass` (для `canFly=true` `UnitDef::RequireMoveDef()` возвращает false, `pathType=-1` → `IsAirUnit() == true`), `weapons={{name=key_air_gun}}`, стоимость 130/110 |

Общие для наземных мобильных юнитов: `movementclass = "ground_small"`,
`footprintX/Z = 2`, `canMove = true`; у всех `script = "none.lua"`
(`NullUnitScript`, без анимаций) и `explodeAs/selfDestructAs = "noweapon"`.

> Примечание: `customParams` в `UnitDef` позволяет хранить только строки
> (ключи и значения); в проекте используются строковые значения
> (`faction`, `role`).

### Оружие (`gamedata/weapondefs.lua`)

Все боевые орудия имеют `weapontype = "LaserCannon"` (тип, использованный в
проверенном шаблоне `rts-starter`), различаются `range`, `reloadtime`,
`weaponvelocity`, `duration`, `damage`, `rgbcolor`:

| WeaponDef | Урон | Range | Reload | Скорость |
|---|---:|---:|---:|---:|
| `aurora_rifle` / `ember_rifle` | 14 / 17 | 250 / 230 | 0.55 / 0.62 | 780 / 760 |
| `aurora_tank_cannon` / `ember_tank_cannon` | 62 / 82 | 360 / 330 | 1.15 / 1.35 | 900 / 880 |
| `aurora_air_gun` / `ember_air_gun` | 40 / 52 | 310 / 290 | 0.80 / 0.95 | 950 / 920 |

`noweapon` (`Cannon`, `damage = {default = 0}`) используется как
`explodeAs`/`selfDestructAs`, чтобы движок не ругался на отсутствующий
`NOWEAPON`.

### Экономика и строительство

- Нативная экономика: `generator` даёт `metalMake = 2` и
  `energyMake = 8`; `metalStorage`/`energyStorage` = 800; расходы на
  постройку задаются `metalCost`/`energyCost`/`buildTime` юнитов.
- Командир (`builder=true`, `workerTime=30`) строит `generator` и
  `factory`; завод (`yardMap` 4×4) производит `engineer`, `infantry`, `tank`,
  `air`; инженер может строить дополнительные `generator` и чинить/помогать
  (`canRepair`, `canAssist`).
- Отдельной Lua-экономики/бонусов нет: все доходы и расходы — стандартные
  поля UnitDef, обрабатываемые движком. Lua-гаджет только выдаёт стартовые
  ресурсы и публикует состояние.

### Synced-гаджет `LuaRules/Gadgets/rts_gameplay.lua`

- При загрузке проверяет `gadgetHandler:IsSyncedCode()` (в unsynced
  возвращает `false`).
- `Initialize`: строит `unitMeta` по `UnitDefNames` (`aurora_*` → faction
  `aurora`, роль = суффикс; `ember_*` → `ember`).
- `GameStart`:
  - для каждой не-Gaia команды определяет фракцию (`ResolveFaction`);
  - если у команды нет юнитов, спавнит `<faction>_commander` на стартовой
    позиции (`Spring.GetTeamStartPosition`, снап на сетку 16,
    `Spring.GetGroundHeight`, `Spring.CreateUnit`); если движок/basecontent
    уже создал стартового юнита по `sidedata.lua`, дубликат не создаётся;
  - выдаёт стартовые 1200 metal/1200 energy
    (`SetTeamResource`/`AddTeamResource`), публикует
    `rts_faction`, `rts_faction_name`, `rts_units_live`, `rts_commanders`,
    `rts_factories`, `rts_defeated` в `TeamRulesParams` (`{ public = true }`);
  - пишет в `GameRulesParams`: `rts_start_frame`, `rts_started = 1`,
    `rts_game_over = 0`, `rts_winner = -1`, `rts_alive_teams`.
- `UnitCreated` пишет `rts_role`, `rts_faction` в `UnitRulesParams`
  (`{ allied = true }`); `UnitFinished` — `rts_ready = 1` и обновляет
  `PublishTeam`; `UnitDestroyed`/`UnitTaken`/`UnitGiven` пересчитывают
  состояние.
- `GameFrame(frame)` каждые `CHECK_INTERVAL = 30` кадров (после
  `startFrame + 30`, чтобы не сработало на пустом старте):
  - пересчитывает `PublishTeam` (число юнитов через
    `Spring.GetTeamUnitCount`, число командиров/заводов через
    `Spring.GetTeamUnits`/`GetUnitDefID`);
  - если у команды `units == 0` и она ещё не помечена defeated — ставит
    `rts_defeated = 1`, пишет в лог `team <id> (<faction>) defeated: no
    units`;
  - `CheckVictory`: если `initialTeams >= 2`, живая не-Gaia команда ровно
    одна и хотя бы одна команда побеждена — фиксирует
    `rts_game_over = 1`, `rts_winner = winnerTeam`, получает
    `AllyTeamID` победителя (6-й возврат `Spring.GetTeamInfo(winnerTeam,
    false)`) и вызывает `Spring.GameOver({ allyTeam })`.
  - раз в 300 кадров печатает сводку по командам.
- `Shutdown` пишет сообщение в лог.

### Unsynced HUD `LuaUI/Widgets/rts_hud.lua`

`DrawScreen(viewSizeX, viewSizeY)`:

- читает `Spring.GetMyTeamID`, `Spring.GetTeamRulesParam` (`rts_faction`,
  `rts_faction_name`, `rts_defeated`, `rts_units_live`,
  `rts_commanders`, `rts_factories`), `Spring.GetGameRulesParam`
  (`rts_game_over`, `rts_winner`), `Spring.GetTeamResources`,
  `Spring.GetTeamColor`, `Spring.GetGameSeconds`;
- рисует панель: название фракции/ключ и время, Metal/Energy
  (`current/storage`, `income/s`), число юнитов/командиров/заводов, две
  полосы заполнения storage, блок выбранного юнита
  (`Spring.GetSelectedUnits`, `Spring.GetUnitDefID`, `UnitDefs`,
  `Spring.GetUnitHealth`, `Spring.GetUnitRulesParam("rts_role")`) с
  подсказкой роли (`ROLE_HINTS`), цветовую полосу команды;
- при `rts_defeated = 1` затемняет панель и показывает «ПОРАЖЕНИЕ…»;
- при `rts_game_over = 1` рисует баннер «ПОБЕДА! Фракция …» для победителя
  или «ПОБЕДА команды N (…)» для остальных.

```mermaid
flowchart TB
  SD["gamedata/sidedata.lua<br/>Aurora / Ember"] --> SP["SideParser"]
  UD["gamedata/unitdefs.lua<br/>14 UnitDef (2 factions × 7)"] --> ENG["Движок Recoil<br/>экономика, стройка, бой"]
  WD["gamedata/weapondefs.lua<br/>7 WeaponDef"] --> ENG
  MD["gamedata/movedefs.lua<br/>ground_small"] --> ENG
  SP --> G["rts_gameplay.lua (synced)"]
  G -->|"ResolveFaction + CreateUnit commander<br/>SetTeamRulesParam rts_*"| ENG
  G -->|"TeamRulesParams / GameRulesParams"| W["rts_hud.lua (LuaUI)"]
  ENG -->|"GetTeamResources / GetSelectedUnits"| W
  W --> HUD["HUD: ресурсы, фракция, юнит,<br/>баннер победы/поражения"]
```

## Ожидаемый результат

- В `infolog.txt`/stdout:
  - `[minimal-rts] gadget initialized`;
  - для каждой не-Gaia команды
    `[minimal-rts] team=<id> faction=aurora|ember (<Name>), source=side|teamkey|parity`
    и `spawned <faction>_commander <id> for team <id>`;
  - `[minimal-rts] GameStart, teams: <N> units: <M>`;
  - периодические сводки `[minimal-rts] tick frame=... team=... faction=...
    units=... commanders=... factories=... defeated=... winner=...`;
  - при потере всех юнитов командой — `team <id> (<faction>) defeated: no
    units`; при одной оставшейся команде — `GAME OVER: winning team=<id>
    faction=<faction>`.
- В интерфейсе — панель HUD с фракцией/цветом команды, ресурсами и
  скоростью дохода, числом юнитов/командиров/заводов, полосами storage,
  информацией о выбранном юните и подсказкой по роли; при завершении матча —
  баннер победы/поражения.
- Геймплейно: командир строит Generator и Factory; Factory производит
  Engineer, Infantry, Tank, Air; юниты воюют оружием фракции; потеря всех
  юнитов команды ведёт к поражению, а при двух+ командах и одной живой —
  к победе.

**Полный матч с реальной картой не проверялся**: headless runtime smoke
подтверждает загрузку и инициализацию Lua, но не игровой процесс, рендер и
баланс (см. «Статус тестирования»).

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/26-minimal-rts.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полной игры). Полный матч с реальной картой не проверялся.**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1);
- `assets.json` — корректный JSON; `tools/generate_assets.py` создал 7
  S3O-моделей и `rts_unit.tga`; модели проверялись валидатором
  `tools/s3o/s3o_tool.py` (S3O-структура соответствует
  `s3o.h`/`S3OParser.cpp`; для всех кубов `errors=0`, предупреждение
  `no_texture2`);
- `./pack.sh sdz` создал `dist/26-minimal-rts.sdz` (21 файлов, включая
  `modinfo.lua`, `gamedata/`, `LuaRules/`, `LuaUI/`, `objects3d/`,
  `unittextures/`; `tools/` и `pack.sh` исключены);
- схема загрузки `gamedata/unitdefs.lua`, `weapondefs.lua`,
  `movedefs.lua`, `sidedata.lua`, `modrules.lua` сверена с
  `cont/base/springcontent/gamedata/defs.lua`, `unitdefs.lua`,
  `SideParser.cpp`, `UnitDef.cpp`, `WeaponDef.cpp`,
  `MoveDefHandler.cpp`;
- API сверен с `LuaSyncedCtrl.cpp` (`CreateUnit`, `SetTeamResource`,
  `AddTeamResource`, `SetTeamRulesParam`, `SetGameRulesParam`,
  `GameOver`), `LuaSyncedRead.cpp` (`GetTeamInfo`, `GetTeamList`,
  `GetTeamUnits`, `GetTeamUnitCount`, `GetTeamStartPosition`,
  `GetGroundHeight`, `GetTeamResources`, `GetUnitHealth`,
  `GetUnitDefID`, `GetUnitRulesParam`), `LuaHandleSynced.cpp`
  (`IsSyncedCode`), `LuaHandle.cpp` call-in'ы, `LuaOpenGL.cpp`
  (`gl.Rect`, `gl.Text`, `gl.Color`), `ArchiveScanner.cpp` (`modinfo`).

Не проверялось: запуск с реальной игровой картой, загрузка всех 14 UnitDef и 7
WeaponDef без ошибок парсера/валидации, спавн командиров (взаимодействие с
`game_spawn.lua`), работа постройки/производства/авиации (`canFly`,
`cruiseAltitude`), бой и баланс, победа/поражение (`Spring.GameOver`),
отображение HUD и кириллицы в `gl.Text`, совместимость с двумя клиентами.
**Проект не является проверенной готовой игрой** — это связный учебный
каркас; при запуске возможны ошибки контента/баланса, требующие отладки.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
python3 tools/generate_assets.py
for f in objects3d/*.s3o; do
  python3 ../../../tools/s3o/s3o_tool.py validate "$f" || exit 1
done
./pack.sh sdz
7z l dist/26-minimal-rts.sdz | head -50
```

## Ограничения и риски

- **Нет AI**: в одиночном матче вторая команда (если она есть в start
  script) не управляется игроком/AI; для полноценного боя нужны два
  игрока/клиента, AI-гаджет (см. проект 23) или ручной `/give`/второй
  игрок. Без второй команды победа не наступает (условие `initialTeams >= 2`).
- **Нет анимаций/скриптов**: `script = "none.lua"` → `NullUnitScript`; модели
  — простые кубы, общие для двух фракций; `buildPic` не заданы (иконки
  могут отсутствовать/быть пустыми).
- **Авиация** (`canFly=true`, без `movementClass`) не проверялась в
  рантайме; параметры `speed`/`turnRate`/`cruiseAltitude`/`maxAcc` взяты по
  общим полям `UnitDef`, но поведение `AirMoveType` в матче не верифицировано.
  Завод производит авиацию с земли; при необходимости выделите авиазавод
  или проверьте взлёт на конкретной карте.
- **Экономика/баланс** не тестировались: стоимость, доход, здоровье и урон
  подобраны учебно; возможны дисбаланс и долгие бои.
- **Победа/поражение** — простая: команда помечается defeated при
  `GetTeamUnitCount == 0`; при наличии строящихся нанофреймов счётчик юнитов
  движка включает их, поэтому поражение не сработает, пока есть каркас.
  `Spring.GameOver({allyTeam})` вызывается один раз; ничья (0 команд) не
  завершает матч.
- **Стартовый спавн** зависит от того, загружен ли basecontent-гаджет
  `game_spawn.lua` (он тоже использует `sidedata.lua.startUnit`); наш гаджет
  проверяет отсутствие юнитов у команды, но при нестандартном порядке
  гаджетов возможны отличия (например, ресурсы basecontent 1000 затем наши
  1200).
- **HUD** не проверялся на кириллицу в шрифте движка и на разрешениях;
  spectator-режим и союзные команды не тестировались. `rts_hud.lua` не
  использует RmlUi (см. проект 15 для RmlUi-варианта).
- **Нет** сохранения/загрузки (`Save`/`Load`), сетевой синхронизации
  специальных эффектов, звуков, CEG, `LuaGaia`/`LuaMenu`.
- `modinfo.lua` зависит от `Spring Cursors`; при отсутствии курсоров в
  data-dir движок может использовать fallback (не проверялось).

## Источники

- [`rts/Sim/Misc/SideParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp) — формат `gamedata/sidedata.lua` (`VERIFIED_SOURCE`).
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp) и [`rts/Sim/Units/UnitDef.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h) — поля UnitDef, `RequireMoveDef`, `IsAirUnit`, `IsFactoryUnit` (`VERIFIED_SOURCE`).
- [`rts/Sim/Weapons/WeaponDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp) — теги WeaponDef и `weaponType` (`VERIFIED_SOURCE`).
- [`rts/Sim/MoveTypes/MoveDefHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp) — MoveDefs (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/gamedata/defs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs.lua), [`unitdefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua), [`featuredefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/featuredefs.lua) — схема загрузки `gamedata/*` и проверка моделей (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp) — `CreateUnit`, `SetTeamResource`, `AddTeamResource`, `SetTeamRulesParam`, `SetGameRulesParam`, `GameOver` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `GetTeamInfo`, `GetTeamList`, `GetTeamUnits`, `GetTeamUnitCount`, `GetTeamStartPosition`, `GetGroundHeight`, `GetTeamResources`, `GetUnitHealth`, `GetUnitDefID`, `GetUnitRulesParam` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp) и [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua) — загрузка и вызовы гаджетов (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp) и [`rts/Lua/LuaOpenGL.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp) — call-in'ы и `gl.Rect`/`gl.Text`/`gl.Color` (`VERIFIED_SOURCE`).
- [`rts/System/FileSystem/ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp) — `modinfo.lua` и автоматическая зависимость `springcontent.sdz` (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/gamedata/sidedata.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/sidedata.lua) — пример формата sidedata (`VERIFIED_SOURCE`).

См. также шаблоны [minimal-game](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/README.md) и
[rts-starter](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md), а также
[CLI движка](../getting-started/cli.md).

<div class="lesson-nav" markdown>

[← 25-benchmark-project — воспроизводимый нагрузочный тест](25-benchmark-project.md){ .md-button }

[Далее: Cookbook: типовые рецепты →](../cookbook/index.md){ .md-button .md-button--primary .lesson-next }

</div>
