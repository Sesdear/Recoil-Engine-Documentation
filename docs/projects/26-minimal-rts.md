<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 26-minimal-rts — минимальная RTS с двумя фракциями

**Каталог проекта:** [`examples/projects/26-minimal-rts/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/26-minimal-rts/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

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

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/rts_gameplay.lua`"

    ```lua
    -- Synced-гаджет «Minimal Recoil RTS».
    -- * Определяет фракцию команды по TeamInfo.side (sidedata.lua) / team key /
    --   чётности teamID и публикует rts_faction* в TeamRulesParams.
    -- * На GameStart спавнит командира (если движок/basecontent не сделал этого),
    --   выдаёт стартовые ресурсы и инициализирует состояние партии.
    -- * Отслеживает потери (нет юнитов -> rts_defeated=1) и простую победу:
    --   при двух и более командах и одной живой команде вызывает Spring.GameOver.

    function gadget:GetInfo()
        return {
            name = "Minimal RTS Gameplay",
            desc = "Старт, фракции, ресурсы, простая система победы/поражения.",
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

    local LOG_TAG = "[minimal-rts]"
    local START_METAL = 1200
    local START_ENERGY = 1200
    local CHECK_INTERVAL = 30
    local STATUS_INTERVAL = 300

    local FACTIONS = {
        aurora = "Aurora",
        ember = "Ember",
    }

    local teamFaction = {}
    local teamState = {}
    local unitMeta = {}
    local gameState = {
        startFrame = 0,
        initialTeams = 0,
        gameOver = false,
        winner = nil,
    }

    local function BuildUnitMeta()
        for unitName, def in pairs(UnitDefNames) do
            local role = nil
            local faction = nil
            if unitName:sub(1, 7) == "aurora_" then
                faction = "aurora"
                role = unitName:sub(8)
            elseif unitName:sub(1, 6) == "ember_" then
                faction = "ember"
                role = unitName:sub(7)
            end
            if faction and role and def and def.id then
                unitMeta[def.id] = { faction = faction, role = role }
            end
        end
    end

    local function Snap(x, z)
        return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
    end

    local function ResolveFaction(teamID)
        local _, _, _, _, side, _, _, teamKeys = Spring.GetTeamInfo(teamID, true)
        if type(side) == "string" and side ~= "" then
            local lower = string.lower(side)
            if FACTIONS[lower] then
                return lower, "side"
            end
        end
        if type(teamKeys) == "table" then
            local key = teamKeys.faction or teamKeys.Faction
            if type(key) == "string" then
                local lower = string.lower(key)
                if FACTIONS[lower] then
                    return lower, "teamkey"
                end
            end
        end
        if teamID % 2 == 0 then
            return "aurora", "parity"
        end
        return "ember", "parity"
    end

    local function SetStartingResources(teamID, metal, energy)
        Spring.SetTeamResource(teamID, "ms", metal)
        Spring.SetTeamResource(teamID, "m", 0)
        Spring.AddTeamResource(teamID, "m", metal)
        Spring.SetTeamResource(teamID, "es", energy)
        Spring.SetTeamResource(teamID, "e", 0)
        Spring.AddTeamResource(teamID, "e", energy)
    end

    local function GetTeamState(teamID)
        local st = teamState[teamID]
        if not st then
            st = {
                units = 0,
                commanderCount = 0,
                factoryCount = 0,
                defeated = false,
            }
            teamState[teamID] = st
        end
        return st
    end

    local function CountRole(teamID, role)
        local count = 0
        local units = Spring.GetTeamUnits(teamID)
        if units then
            for _, unitID in ipairs(units) do
                local defID = Spring.GetUnitDefID(unitID)
                local meta = defID and unitMeta[defID]
                if meta and meta.role == role then
                    count = count + 1
                end
            end
        end
        return count
    end

    local function PublishTeam(teamID)
        local st = GetTeamState(teamID)
        local key = teamFaction[teamID]
        if not key then
            return st
        end
        local count = Spring.GetTeamUnitCount(teamID) or 0
        st.units = count
        st.commanderCount = CountRole(teamID, "commander")
        st.factoryCount = CountRole(teamID, "factory")

        Spring.SetTeamRulesParam(teamID, "rts_faction", key, { public = true })
        Spring.SetTeamRulesParam(teamID, "rts_faction_name", FACTIONS[key] or key, { public = true })
        Spring.SetTeamRulesParam(teamID, "rts_units_live", st.units, { public = true })
        Spring.SetTeamRulesParam(teamID, "rts_commanders", st.commanderCount, { public = true })
        Spring.SetTeamRulesParam(teamID, "rts_factories", st.factoryCount, { public = true })
        Spring.SetTeamRulesParam(teamID, "rts_defeated", st.defeated and 1 or 0, { public = true })
        return st
    end

    local function CheckVictory()
        if gameState.gameOver then
            return
        end
        local aliveTeams = {}
        local defeatedTeams = {}
        local gaiaTeam = Spring.GetGaiaTeamID()
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaiaTeam and teamFaction[teamID] then
                local st = GetTeamState(teamID)
                if st.defeated then
                    defeatedTeams[#defeatedTeams + 1] = teamID
                else
                    aliveTeams[#aliveTeams + 1] = teamID
                end
            end
        end
        Spring.SetGameRulesParam("rts_alive_teams", #aliveTeams)
        if #aliveTeams == 1 and gameState.initialTeams >= 2 and #defeatedTeams >= 1 then
            local winnerTeam = aliveTeams[1]
            local _, _, _, _, _, allyTeam = Spring.GetTeamInfo(winnerTeam, false)
            gameState.gameOver = true
            gameState.winner = winnerTeam
            Spring.SetGameRulesParam("rts_game_over", 1)
            Spring.SetGameRulesParam("rts_winner", winnerTeam)
            Spring.Echo(string.format("%s GAME OVER: winning team=%d faction=%s",
                LOG_TAG, winnerTeam, tostring(teamFaction[winnerTeam])))
            if allyTeam then
                Spring.GameOver({ allyTeam })
            end
        end
    end

    function gadget:Initialize()
        BuildUnitMeta()
        Spring.Echo(LOG_TAG, "gadget initialized")
    end

    function gadget:GameStart()
        local frame = Spring.GetGameFrame() or 0
        gameState.startFrame = frame
        local gaiaTeam = Spring.GetGaiaTeamID()
        local initialTeams = 0

        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaiaTeam then
                local key, source = ResolveFaction(teamID)
                teamFaction[teamID] = key
                initialTeams = initialTeams + 1

                local units = Spring.GetTeamUnits(teamID)
                if not units or #units == 0 then
                    local x, _, z = Spring.GetTeamStartPosition(teamID)
                    if x and z then
                        x, z = Snap(x, z)
                        local y = Spring.GetGroundHeight(x, z)
                        local uid = Spring.CreateUnit(key .. "_commander", x, y, z, "east", teamID)
                        Spring.Echo(LOG_TAG, "spawned", key .. "_commander", uid, "for team", teamID)
                    end
                end
                SetStartingResources(teamID, START_METAL, START_ENERGY)
                Spring.Echo(string.format("%s team=%d faction=%s (%s), source=%s",
                    LOG_TAG, teamID, key, FACTIONS[key] or key, source))
                PublishTeam(teamID)
            end
        end

        gameState.initialTeams = initialTeams
        gameState.gameOver = false
        gameState.winner = nil
        Spring.SetGameRulesParam("rts_start_frame", frame)
        Spring.SetGameRulesParam("rts_started", 1)
        Spring.SetGameRulesParam("rts_game_over", 0)
        Spring.SetGameRulesParam("rts_winner", -1)
        Spring.SetGameRulesParam("rts_alive_teams", initialTeams)
        Spring.Echo(LOG_TAG, "GameStart, teams:", initialTeams, "units:", #Spring.GetAllUnits())
    end

    function gadget:UnitCreated(unitID, unitDefID, unitTeam)
        local meta = unitMeta[unitDefID]
        if meta then
            Spring.SetUnitRulesParam(unitID, "rts_role", meta.role, { allied = true })
            Spring.SetUnitRulesParam(unitID, "rts_faction", meta.faction, { allied = true })
        end
    end

    function gadget:UnitFinished(unitID, unitDefID, unitTeam)
        local meta = unitMeta[unitDefID]
        if meta then
            Spring.SetUnitRulesParam(unitID, "rts_ready", 1, { allied = true })
        end
        if teamFaction[unitTeam] then
            PublishTeam(unitTeam)
        end
    end

    function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
        if teamFaction[unitTeam] then
            PublishTeam(unitTeam)
        end
    end

    function gadget:UnitTaken(unitID, unitDefID, oldTeam, newTeam)
        if teamFaction[oldTeam] then
            PublishTeam(oldTeam)
        end
        if teamFaction[newTeam] then
            PublishTeam(newTeam)
        end
    end

    function gadget:UnitGiven(unitID, unitDefID, newTeam, oldTeam)
        if teamFaction[oldTeam] then
            PublishTeam(oldTeam)
        end
        if teamFaction[newTeam] then
            PublishTeam(newTeam)
        end
    end

    function gadget:GameFrame(frame)
        if frame % CHECK_INTERVAL ~= 0 then
            return
        end

        if frame > gameState.startFrame + CHECK_INTERVAL then
            local gaiaTeam = Spring.GetGaiaTeamID()
            for _, teamID in ipairs(Spring.GetTeamList()) do
                if teamID ~= gaiaTeam and teamFaction[teamID] then
                    local st = PublishTeam(teamID)
                    if not st.defeated and st.units == 0 then
                        st.defeated = true
                        Spring.SetTeamRulesParam(teamID, "rts_defeated", 1, { public = true })
                        Spring.Echo(string.format("%s team %d (%s) defeated: no units",
                            LOG_TAG, teamID, tostring(teamFaction[teamID])))
                    end
                end
            end
            CheckVictory()
        end

        if frame % STATUS_INTERVAL == 0 then
            for _, teamID in ipairs(Spring.GetTeamList()) do
                if teamFaction[teamID] then
                    local st = teamState[teamID] or {}
                    Spring.Echo(string.format(
                        "%s tick frame=%d team=%d faction=%s units=%d commanders=%d factories=%d defeated=%s winner=%s",
                        LOG_TAG, frame, teamID, tostring(teamFaction[teamID]),
                        st.units or 0, st.commanderCount or 0, st.factoryCount or 0,
                        tostring(st.defeated), tostring(gameState.winner)))
                end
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

??? example "`LuaUI/Widgets/rts_hud.lua`"

    ```lua
    -- Unsynced HUD «Minimal Recoil RTS» на OpenGL (gl.Rect/gl.Text).
    -- Панель ресурсов, фракции, выбранного юнита, подсказок и баннер победы/поражения.
    -- Данные фракции/победы читаются из публичных RulesParams synced-гаджета.

    function widget:GetInfo()
        return {
            name = "Minimal RTS HUD",
            desc = "Ресурсы, фракция, выбранный юнит, подсказки и баннер победы/поражения.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    local ROLE_HINTS = {
        commander = "Командир: постройте Generator, затем Factory.",
        engineer = "Инженер: строит/ремонтирует Generator.",
        infantry = "Пехота: приказы Move/Attack; дешёвый юнит.",
        tank = "Танк: основная ударная сила, Fight к врагу.",
        air = "Авиация: быстрый юнит, летает над картой.",
        factory = "Factory: производит Engineer, Infantry, Tank, Air.",
        generator = "Generator: +8 энергии/с и +2 металла/с.",
    }

    local function GetNum(teamID, key, default)
        local value = Spring.GetTeamRulesParam(teamID, key)
        if type(value) == "number" then
            return value
        end
        return default or 0
    end

    local function GetStr(teamID, key, default)
        local value = Spring.GetTeamRulesParam(teamID, key)
        if type(value) == "string" then
            return value
        end
        return default or ""
    end

    local function FormatTime(seconds)
        seconds = math.floor(seconds or 0)
        return string.format("%d:%02d", math.floor(seconds / 60), seconds % 60)
    end

    local function DrawBar(x, y, w, h, fraction, color)
        gl.Color(0.12, 0.15, 0.2, 0.9)
        gl.Rect(x, y, x + w, y + h)
        local f = math.max(0, math.min(1, fraction or 0))
        if f > 0 then
            gl.Color(color[1], color[2], color[3], 0.95)
            gl.Rect(x, y, x + w * f, y + h)
        end
    end

    local function DrawBanner(viewSizeX, viewSizeY)
        if (Spring.GetGameRulesParam("rts_game_over") or 0) < 0.5 then
            return
        end
        local myTeam = Spring.GetMyTeamID()
        local winner = Spring.GetGameRulesParam("rts_winner") or -1
        local text
        if type(winner) == "number" and winner >= 0 then
            local name = GetStr(winner, "rts_faction_name", "?")
            if myTeam and myTeam == winner then
                text = string.format("ПОБЕДА! Фракция %s", name)
            else
                text = string.format("ПОБЕДА команды %d (%s)", winner, name)
            end
        else
            text = "Матч завершён"
        end
        local w, h = 620, 74
        local x = (viewSizeX - w) * 0.5
        local y = viewSizeY * 0.72
        gl.Color(0.05, 0.03, 0.02, 0.85)
        gl.Rect(x, y, x + w, y + h)
        gl.Color(1.0, 0.85, 0.35, 0.95)
        gl.Rect(x, y + h - 3, x + w, y + h)
        gl.Color(1.0, 0.95, 0.8, 0.98)
        gl.Text(text, viewSizeX * 0.5, y + 28, 24, "cso")
    end

    function widget:Initialize()
        Spring.Echo("[minimal-rts] HUD initialized")
    end

    function widget:Shutdown()
        Spring.Echo("[minimal-rts] HUD shutdown")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        if not teamID then
            DrawBanner(viewSizeX, viewSizeY)
            return
        end

        local factionKey = GetStr(teamID, "rts_faction", "?")
        local factionName = GetStr(teamID, "rts_faction_name", factionKey)
        local defeated = GetNum(teamID, "rts_defeated", 0) > 0.5
        local winner = Spring.GetGameRulesParam("rts_winner") or -1
        local metal, mStore, _, mIncome = Spring.GetTeamResources(teamID, "metal")
        local energy, eStore, _, eIncome = Spring.GetTeamResources(teamID, "energy")
        local seconds = Spring.GetGameSeconds() or 0

        local panelW, panelH = 640, 196
        local x, y = 16, viewSizeY - panelH - 16
        gl.Color(0.02, 0.04, 0.08, 0.78)
        gl.Rect(x, y, x + panelW, y + panelH)

        local r, g, b = Spring.GetTeamColor(teamID)
        gl.Color(r or 0.5, g or 0.7, b or 1.0, 0.95)
        gl.Rect(x, y + panelH - 3, x + panelW, y + panelH)
        gl.Rect(x + 12, y + 12, x + 52, y + 28)

        local lines = {
            string.format("Minimal Recoil RTS — %s (%s)   t=%s", factionName, factionKey, FormatTime(seconds)),
            string.format("Metal: %.0f / %.0f  (%+.1f/s)     Energy: %.0f / %.0f  (%+.1f/s)",
                metal or 0, mStore or 0, mIncome or 0, energy or 0, eStore or 0, eIncome or 0),
            string.format("Живых юнитов: %d  Командиров: %d  Заводов: %d",
                math.floor(GetNum(teamID, "rts_units_live")),
                math.floor(GetNum(teamID, "rts_commanders")),
                math.floor(GetNum(teamID, "rts_factories"))),
        }

        local selected = Spring.GetSelectedUnits()
        if selected and #selected > 0 then
            local unitID = selected[1]
            local defID = Spring.GetUnitDefID(unitID)
            local ud = defID and UnitDefs[defID] or nil
            local name = ud and (ud.humanName or ud.name) or ("#" .. tostring(unitID))
            local health, maxHealth = Spring.GetUnitHealth(unitID)
            local role = Spring.GetUnitRulesParam(unitID, "rts_role") or "?"
            local hint = ROLE_HINTS[role] or "Выберите юнита или отдайте приказ."
            lines[#lines + 1] = string.format("Выбран: %s [%s]  HP %.0f/%.0f",
                name, tostring(role), health or 0, maxHealth or 0)
            lines[#lines + 1] = hint
        else
            lines[#lines + 1] = "Выберите командира и постройте Generator / Factory."
            lines[#lines + 1] = "Factory строит Engineer, Infantry, Tank и Air; победа — уничтожить врага."
        end

        for i, line in ipairs(lines) do
            if i == 1 then
                gl.Color(0.78, 0.93, 1.0, 0.98)
            elseif i == 3 then
                gl.Color(0.85, 0.95, 0.9, 0.95)
            elseif i == 5 then
                gl.Color(1.0, 0.92, 0.65, 0.95)
            else
                gl.Color(0.92, 0.95, 0.98, 0.94)
            end
            gl.Text(line, x + 64, y + panelH - 22 - (i - 1) * 22, i == 1 and 15 or 13, "so")
        end

        DrawBar(x + 16, y + 26, 280, 10, (mStore and mStore > 0) and (metal / mStore) or 0, { 0.35, 0.75, 1.0 })
        DrawBar(x + 316, y + 26, 280, 10, (eStore and eStore > 0) and (energy / eStore) or 0, { 0.95, 0.8, 0.3 })
        gl.Color(0.8, 0.88, 0.95, 0.9)
        gl.Text("Metal", x + 16, y + 8, 11, "so")
        gl.Text("Energy", x + 316, y + 8, 11, "so")

        if defeated then
            gl.Color(0.02, 0.02, 0.02, 0.72)
            gl.Rect(x, y, x + panelW, y + panelH)
            gl.Color(1.0, 0.35, 0.35, 0.98)
            gl.Text("ПОРАЖЕНИЕ: ваша команда потеряла все юниты", x + panelW * 0.5, y + panelH * 0.5, 18, "cso")
        end

        if type(winner) == "number" and winner >= 0 and winner == teamID then
            gl.Color(0.55, 1.0, 0.65, 0.96)
            gl.Text("Победа!", x + panelW - 16, y + panelH - 22, 15, "rso")
        end

        DrawBanner(viewSizeX, viewSizeY)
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
            speedmodclass = 0, -- Tank
            crushstrength = 0,
        },
    }
    ```

??? example "`gamedata/sidedata.lua`"

    ```lua
    -- Формат SideParser (rts/Sim/Misc/SideParser.cpp).
    return {
        {
            name = "Aurora",
            startUnit = "aurora_commander",
        },
        {
            name = "Ember",
            startUnit = "ember_commander",
        },
    }
    ```

??? example "`gamedata/unitdefs.lua`"

    ```lua
    -- UnitDef-таблица «Minimal Recoil RTS».
    -- Две фракции: Aurora (key="aurora") и Ember (key="ember").
    -- У каждой: commander, engineer, infantry, tank, air, generator, factory.
    -- Поля читаются UnitDef::UnitDef (rts/Sim/Units/UnitDef.cpp); имена полей
    -- регистронезависимы. Фракция юнита хранится в customParams.faction.
    local FACTIONS = {
        {
            key = "aurora",
            title = "Aurora",
            commanderName = "Aurora Commander",
            engineerName = "Aurora Engineer",
            infantryName = "Aurora Infantry",
            tankName = "Aurora Tank",
            airName = "Aurora Interceptor",
            generatorName = "Aurora Generator",
            factoryName = "Aurora Factory",
            rifle = "aurora_rifle",
            tankCannon = "aurora_tank_cannon",
            airGun = "aurora_air_gun",
            hpMul = 1.0,
        },
        {
            key = "ember",
            title = "Ember",
            commanderName = "Ember Commander",
            engineerName = "Ember Engineer",
            infantryName = "Ember Infantry",
            tankName = "Ember Tank",
            airName = "Ember Gunship",
            generatorName = "Ember Generator",
            factoryName = "Ember Factory",
            rifle = "ember_rifle",
            tankCannon = "ember_tank_cannon",
            airGun = "ember_air_gun",
            hpMul = 1.2,
        },
    }

    local unitDefs = {}

    local function Scale(value, mul)
        return math.floor(value * (mul or 1) + 0.5)
    end

    for _, f in ipairs(FACTIONS) do
        local key = f.key
        local mul = f.hpMul

        unitDefs[key .. "_commander"] = {
            name = f.commanderName,
            description = "Мобильный командир-строитель " .. f.title .. ": Generator и Factory.",
            objectname = "rts_commander.s3o",
            script = "none.lua",
            health = Scale(2200, mul),
            metalcost = 200,
            energycost = 200,
            buildtime = 200,
            builddistance = 165,
            workertime = 30,
            buildoptions = { key .. "_generator", key .. "_factory" },
            canmove = true,
            speed = 70,
            turnrate = 750,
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
            sightdistance = 480,
            collisionvolumescales = "28 26 34",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = key, role = "commander" },
        }

        unitDefs[key .. "_engineer"] = {
            name = f.engineerName,
            description = "Инженер " .. f.title .. ": строит и чинит Generator.",
            objectname = "rts_engineer.s3o",
            script = "none.lua",
            health = Scale(320, mul),
            metalcost = 70,
            energycost = 50,
            buildtime = 90,
            builddistance = 140,
            workertime = 20,
            buildoptions = { key .. "_generator" },
            canmove = true,
            speed = 85,
            turnrate = 900,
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
            sightdistance = 360,
            collisionvolumescales = "24 20 28",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = key, role = "engineer" },
        }

        unitDefs[key .. "_infantry"] = {
            name = f.infantryName,
            description = "Пехота " .. f.title .. " с " .. f.rifle .. ".",
            objectname = "rts_infantry.s3o",
            script = "none.lua",
            health = Scale(190, mul),
            metalcost = 55,
            energycost = 35,
            buildtime = 70,
            canmove = true,
            speed = 95,
            turnrate = 1000,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = { { name = f.rifle } },
            sightdistance = 380,
            collisionvolumescales = "18 22 20",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = key, role = "infantry" },
        }

        unitDefs[key .. "_tank"] = {
            name = f.tankName,
            description = "Танк " .. f.title .. " с " .. f.tankCannon .. ".",
            objectname = "rts_tank.s3o",
            script = "none.lua",
            health = Scale(560, mul),
            metalcost = 160,
            energycost = 130,
            buildtime = 180,
            canmove = true,
            speed = 90,
            turnrate = 700,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = { { name = f.tankCannon } },
            sightdistance = 450,
            collisionvolumescales = "34 18 42",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = key, role = "tank" },
        }

        unitDefs[key .. "_air"] = {
            name = f.airName,
            description = "Воздушный юнит " .. f.title .. " (" .. f.airGun .. "); canFly, без MoveDef.",
            objectname = "rts_air.s3o",
            script = "none.lua",
            health = Scale(280, mul),
            metalcost = 130,
            energycost = 110,
            buildtime = 140,
            canmove = true,
            canfly = true,
            speed = 190,
            turnrate = 320,
            cruisealtitude = 200,
            maxacc = 0.1,
            turnradius = 420,
            footprintx = 2,
            footprintz = 2,
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = { { name = f.airGun } },
            sightdistance = 520,
            collisionvolumescales = "30 10 36",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = key, role = "air" },
        }

        unitDefs[key .. "_generator"] = {
            name = f.generatorName,
            description = "Генератор " .. f.title .. " 2x2: +8 энергии/с, +2 металла/с, +800 storage.",
            objectname = "rts_generator.s3o",
            script = "none.lua",
            health = Scale(800, mul),
            metalcost = 100,
            energycost = 80,
            buildtime = 130,
            canmove = false,
            builder = false,
            footprintx = 2,
            footprintz = 2,
            yardmap = "oooo",
            metalmake = 2,
            energymake = 8,
            metalstorage = 800,
            energystorage = 800,
            sightdistance = 300,
            collisionvolumescales = "44 34 44",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = key, role = "generator" },
        }

        unitDefs[key .. "_factory"] = {
            name = f.factoryName,
            description = "Завод " .. f.title .. " 4x4: Engineer, Infantry, Tank, Air.",
            objectname = "rts_factory.s3o",
            script = "none.lua",
            health = Scale(1600, mul),
            metalcost = 350,
            energycost = 300,
            buildtime = 400,
            canmove = false,
            builder = true,
            workertime = 40,
            builddistance = 200,
            footprintx = 4,
            footprintz = 4,
            yardmap = "oooo oooo oooo oooo",
            buildoptions = {
                key .. "_engineer",
                key .. "_infantry",
                key .. "_tank",
                key .. "_air",
            },
            canattack = false,
            sightdistance = 380,
            shownanospray = true,
            collisionvolumescales = "96 48 120",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { faction = key, role = "factory" },
        }
    end

    return unitDefs
    ```

??? example "`gamedata/weapondefs.lua`"

    ```lua
    -- WeaponDef-таблица: noweapon + по три оружия на фракцию.
    -- Все боевые орудия — LaserCannon (проверенный тип из шаблона rts-starter).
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

        aurora_rifle = {
            weapontype = "LaserCannon",
            name = "Aurora Pulse Rifle",
            range = 250,
            reloadtime = 0.55,
            weaponvelocity = 780,
            duration = 0.025,
            damage = { default = 14 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.12,
            avoidfeature = false,
            rgbcolor = [[0.35 0.75 1.0]],
        },

        ember_rifle = {
            weapontype = "LaserCannon",
            name = "Ember Burst Rifle",
            range = 230,
            reloadtime = 0.62,
            weaponvelocity = 760,
            duration = 0.025,
            damage = { default = 17 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.12,
            avoidfeature = false,
            rgbcolor = [[1.0 0.45 0.2]],
        },

        aurora_tank_cannon = {
            weapontype = "LaserCannon",
            name = "Aurora Tank Cannon",
            range = 360,
            reloadtime = 1.15,
            weaponvelocity = 900,
            duration = 0.04,
            damage = { default = 62 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.08,
            avoidfeature = false,
            rgbcolor = [[0.4 0.85 1.0]],
        },

        ember_tank_cannon = {
            weapontype = "LaserCannon",
            name = "Ember Tank Cannon",
            range = 330,
            reloadtime = 1.35,
            weaponvelocity = 880,
            duration = 0.04,
            damage = { default = 82 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.08,
            avoidfeature = false,
            rgbcolor = [[1.0 0.5 0.2]],
        },

        aurora_air_gun = {
            weapontype = "LaserCannon",
            name = "Aurora Interceptor Gun",
            range = 310,
            reloadtime = 0.8,
            weaponvelocity = 950,
            duration = 0.03,
            damage = { default = 40 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[0.55 0.9 1.0]],
        },

        ember_air_gun = {
            weapontype = "LaserCannon",
            name = "Ember Gunship Gun",
            range = 290,
            reloadtime = 0.95,
            weaponvelocity = 920,
            duration = 0.03,
            damage = { default = 52 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[1.0 0.6 0.25]],
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    -- Метаданные учебной RTS «Minimal Recoil RTS» (движок 2026.11.11).
    local modinfo = {
        name        = "Minimal Recoil RTS",
        shortname   = "MRRTS",
        game        = "Minimal Recoil RTS",
        shortgame   = "MRRTS",
        description = "Минимальная RTS: две фракции, командир/инженер/пехота/танк/воздух, экономика, завод, HUD и победа.",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/rts_gameplay.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/LuaRules/Gadgets/rts_gameplay.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/LuaRules/main.lua)
    - [`LuaUI/Widgets/rts_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/LuaUI/Widgets/rts_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/gamedata/movedefs.lua)
    - [`gamedata/sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/gamedata/sidedata.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/modinfo.lua)
    - [`objects3d/rts_air.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_air.s3o)
    - [`objects3d/rts_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_commander.s3o)
    - [`objects3d/rts_engineer.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_engineer.s3o)
    - [`objects3d/rts_factory.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_factory.s3o)
    - [`objects3d/rts_generator.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_generator.s3o)
    - [`objects3d/rts_infantry.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_infantry.s3o)
    - [`objects3d/rts_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/objects3d/rts_tank.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/tools/generate_assets.py)
    - [`unittextures/rts_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/26-minimal-rts/unittextures/rts_unit.tga)

<div class="lesson-nav" markdown>

[← 25-benchmark-project — воспроизводимый нагрузочный тест](25-benchmark-project.md){ .md-button }

[Далее: Cookbook: типовые рецепты →](../cookbook/index.md){ .md-button .md-button--primary .lesson-next }

</div>
