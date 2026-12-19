<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 23-simple-game-ai — простой игровой AI (Lua AI)

**Каталог проекта:** [`examples/projects/23-simple-game-ai/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/23-simple-game-ai/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`LuaAI.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaAI.lua), [`simple_bot_gadget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaRules/Gadgets/simple_bot_gadget.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaRules/main.lua), [`bot_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaUI/Widgets/bot_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/README.md), [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/assets.json), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/gamedata/movedefs.lua), [`sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/gamedata/sidedata.lua), [`unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/gamedata/unitdefs.lua), [`weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/gamedata/weapondefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/modinfo.lua), [`ai_builder.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/objects3d/ai_builder.s3o), [`ai_factory.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/objects3d/ai_factory.s3o), [`ai_solar.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/objects3d/ai_solar.s3o), [`ai_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/objects3d/ai_tank.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/pack.sh), [`start-script.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/start-script.txt), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/tools/generate_assets.py), [`ai_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/unittextures/ai_unit.tga)

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): простой детерминированный
Lua-бот `SimpleBot`, который объявляется в `LuaAI.lua`, назначается команде
через start script (`[AI0] ShortName=SimpleBot`) и реализуется
synced-гаджетом `simple_bot_gadget.lua` с конечным автоматом
`ECO → BUILD → ATTACK`.

## Назначение

- Показать реальный способ поддержки Lua AI в Recoil:
  - `LuaAI.lua` в корне игры — список Lua AI (читается
    `CLuaAIImplHandler::LoadInfoItems`);
  - `[AI0] { ShortName=SimpleBot; Host=0; Team=1; }` в start script —
    Skirmish AI с именем из `LuaAI.lua` получает `isLuaAI = true`;
  - synced-гаджет определяет команды бота через
    `Spring.GetTeamLuaAI(teamID) == "SimpleBot"` и управляет ими.
- Продемонстрировать управление экономикой и армией через реальные приказы
  `Spring.GiveOrderToUnit`:
  - строительство зданий отрицательным `cmdID = -unitDefID` с параметрами
    `{x, y, z, facing}` и поиском места `Spring.ClosestBuildPos`;
  - производство юнитов на заводе `Spring.GiveOrderToUnit(factoryID,
    -tankDefID, {}, {})`;
  - помощь заводу `CMD.GUARD`, атака `CMD.FIGHT` с координатами цели.
- Показать телеметрию бота в `TeamRulesParams` (`bot_*`) и простой
  HUD-виджет `bot_hud.lua`.
- Дать минимальный набор юнитов для стенда: `ai_builder`, `ai_solar`,
  `ai_factory`, `ai_tank`.

> **Об `Spring.SetTeamLuaAI`:** в API `2026.11.11` такого вызова нет;
> существует только `Spring.GetTeamLuaAI(teamID)`. Назначение Lua AI
> выполняется в start script (через `[AI0]`/`ShortName`), а не из Lua.
> Возможность назначить Lua AI через `/aicontrol` в середине матча в
> `UnsyncedGameCommands.cpp` явно отклоняется («currently not supported to
> initialize Lua AIs mid-game»).

## Требования

- Recoil Engine `2026.11.11`, карта в `maps/`.
- Для активации бота нужен start script (в проекте `start-script.txt`):
  замените `<MAP_NAME>` на имя карты из data-dir.
- `bash`, `zip`/`7z`, Python 3, `luac`.

## Структура

```text
23-simple-game-ai/
├── modinfo.lua
├── LuaAI.lua                       # объявление Lua AI SimpleBot
├── start-script.txt                # шаблон: игрок (team 0) vs SimpleBot (team 1)
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua                # ground_small
│   ├── sidedata.lua                # BotDemo, startUnit ai_builder
│   ├── unitdefs.lua                # ai_builder, ai_solar, ai_factory, ai_tank
│   └── weapondefs.lua              # noweapon, ai_cannon
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── simple_bot_gadget.lua   # synced: конечный автомат бота
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── bot_hud.lua             # панель состояния бота по TeamsRulesParams
├── objects3d/                      # ai_*.s3o
├── unittextures/ai_unit.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

## Ресурсы и модели

`ai_builder.s3o`, `ai_solar.s3o`, `ai_factory.s3o`, `ai_tank.s3o` и
`ai_unit.tga` генерируются из `assets.json` скриптом
`tools/generate_assets.py` (S3O по `s3o.h`/`S3OParser.cpp`, TGA 32-bit BGRA).
Сторонние файлы не используются.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/23-simple-game-ai.sdz
./pack.sh sd7        # dist/23-simple-game-ai.sd7
```

Подготовьте data-dir `$DATA_DIR` так, чтобы в нём были игра и карта:

```bash
mkdir -p "$DATA_DIR/games" "$DATA_DIR/maps"
cp dist/23-simple-game-ai.sdz "$DATA_DIR/games/"
cp /path/to/map.sd7 "$DATA_DIR/maps/"
# замените <MAP_NAME> на имя карты (например, "Some Map 1.0")
sed -i 's/<MAP_NAME>/Some Map 1.0/' start-script.txt

# обычный запуск (хост-игрок + бот)
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         "$PWD/start-script.txt"

# headless-прогон (абсолютный путь к script.txt)
./spring-headless --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         "$PWD/start-script.txt"
```

`start-script.txt` задаёт `GameType=Simple Lua AI Demo 0.1.0`, `IsHost=1`,
игрока `Player` (team 0) и `[AI0] ShortName=SimpleBot` (team 1,
`Host=0`), `StartPosType=1`, `FixedRNGSeed=12345`, `GameStartDelay=2`.
Альтернативно можно запустить игру через `--game`/`--map` и назначить
Lua AI только через start script (без него бот не активируется и напишет
`no teams with LuaAI=SimpleBot`).

## Объяснение реализации

### Формат `LuaAI.lua` и назначение AI

`rts/ExternalAI/LuaAIImplHandler.cpp` читает `LuaAI.lua` через `LuaParser`:
корневая таблица — массив, элементы могут быть строками (только короткое
имя) или таблицами с полями `name` (обязательно), `desc`, `version`.
Проект использует табличный формат:

```lua
return {
    {
        name = "SimpleBot",
        desc = "Простой детерминированный Lua-бот: экономика, завод, танки, атака.",
        version = "0.1.0",
    },
}
```

При загрузке игры `CSkirmishAIHandler::LoadPreGame` собирает
`luaAIShortNames` из `LuaAI.lua`; для каждого AI-инстанса с совпадающим
`ShortName` выставляется `isLuaAI = true`
(`SkirmishAIHandler::IsLuaAI`/`CompleteSkirmishAI`). `CEngineOutHandler`
для Lua AI не создаёт C++-объект AI — вся логика должна быть в игре.

В `simple_bot_gadget.lua` (synced) `GameStart` перебирает команды
(`Spring.GetTeamList()`, исключая Gaia) и проверяет
`Spring.GetTeamLuaAI(teamID) == "SimpleBot"` (функция
`LuaSyncedRead::GetTeamLuaAI` ищет в `skirmishAIHandler` AI с `isLuaAI`).
Для найденных команд создаётся состояние бота; если у команды нет юнитов и
`game_spawn.lua` не сработал, спавнится `ai_builder` на стартовой позиции и
выдаётся 800/800 metal/energy.

### Конечный автомат `simple_bot_gadget.lua`

Решение принимается раз в `DECISION_FRAMES = 30` кадров (1 с при 30 fps) в
`GameFrame(frame)`. Состояние бота (`ECO`, `BUILD`, `ATTACK`, `IDLE`)
хранится в таблице `bots[teamID]`, публикуется в `TeamRulesParams`
(`bot_active`, `bot_name`, `bot_state`, `bot_builders`, `bot_solars`,
`bot_factories`, `bot_tanks`, `bot_factory_queue` с `{ public = true }`) и
рисуется виджетом `bot_hud.lua`.

`Think(frame, teamID, st)`:

1. `CollectStats(teamID)` обходит `Spring.GetTeamUnits` и группирует юниты по
   `Spring.GetUnitDefID` (`ai_builder`, `ai_solar`, `ai_factory`, `ai_tank`);
   для каждого завода читает `Spring.GetFactoryCommandCount`.
2. Экономика/строительство (если есть свободный строитель:
   `Spring.GetUnitCommandCount(builder) == 0` и
   `Spring.GetUnitIsBuilding(builder) == nil`):
   - при `solars < MAX_SOLARS (3)` и ресурсах ≥ 80 metal/60 energy ищет
     место `Spring.ClosestBuildPos(teamID, DEF_SOLAR, bx, by, bz, 360, 60,
     0)` и выдаёт `GiveOrderToUnit(builder, -DEF_SOLAR, {x, y, z, 0}, {})`,
     состояние `ECO`;
   - при отсутствии завода и ресурсах ≥ 250/200 строит `ai_factory`
     (`-DEF_FACTORY`, поиск в радиусе 500), состояние `BUILD`;
   - когда завод и 3 солнца есть — разово отправляет строителя в
     `CMD.GUARD` с целью `{factoryID}`, чтобы он помогал заводу.
3. Производство: если есть завод, `tanks < MAX_TANKS (6)`, очередь завода
   пуста (`Spring.GetFactoryCommandCount(factory) == 0`) и ресурсов ≥ 130/120
   — `GiveOrderToUnit(factory, -DEF_TANK, {}, {})`.
4. Атака: если танков ≥ 2 и с прошлого приказа прошло не менее
   `ATTACK_COOLDOWN_FRAMES = 150` кадров (5 с), ищет стартовую позицию
   вражеской команды (`Spring.GetTeamList`,
   `not Spring.AreTeamsAllied(teamID, otherTeam)`,
   `Spring.GetTeamStartPosition`; если врагов нет — центр карты). Для каждого
   танка без активных команд (`GetUnitCommandCount(tankID) == 0`) выдаёт
   `Spring.GiveOrderToUnit(tankID, CMD.FIGHT, {ex, ey, ez}, {})` (move-attack
   к точке; `MobileCAI::ExecuteFight` требует ≥ 3 параметров позиции).
   Состояние `ATTACK`.
5. Иначе состояние `BUILD`/`ECO` по наличию завода/танков; `PublishBotState`
   обновляет `TeamRulesParams`.

Раз в 300 кадров гаджет пишет сводку по каждому боту в лог.

```mermaid
stateDiagram-v2
  [*] --> ECO: GameStart (бот найден по GetTeamLuaAI)
  ECO --> ECO: строит ai_solar (< 3)
  ECO --> BUILD: ресурсы >= 250/200 -> приказ -ai_factory
  BUILD --> BUILD: завод производит ai_tank
  BUILD --> ATTACK: танков >= 2 -> CMD.FIGHT к старту врага
  ATTACK --> BUILD: очередь/пополнение танков
  ATTACK --> ECO: нужны солнца/ремонт экономики
```

### Виджет `LuaUI/Widgets/bot_hud.lua`

Для всех команд, у которых `bot_active > 0.5`, читает публичные
`TeamRulesParams` и рисует строки `Team N (SimpleBot): <state> | builder ...,
solar ..., factory ..., tank ..., queue ...`; если активных ботов нет,
показывает подсказку про start script.

### Производительность и ограничения модели

- Гаджет работает только в synced LuaRules раз в 30 кадров и обходит юниты
  своей команды; нет циклов по всем юнитам каждый кадр и нет Lua-поиска
  пути (пути считает движок).
- Все решения детерминированы: не используются `os.time`, `io`,
  `math.random`, несинхронизированные данные; порядок `Spring.GetTeamList`
  не влияет на состояние каждой команды независимо.
- Бот не читерит ресурсами сверх стартовых; при нехватке ресурсов ждёт.
- Ограничения интеллекта: один тип завода и юнита, нет обороны, разведки,
  ремонта, микроконтроля, строительства второго завода; лимит танков 6;
  при уничтожении всех юнитов бот не восстанавливается (кроме fallback на
  `GameStart`).

## Ожидаемый результат

- В логе: `[simple-bot] gadget initialized`, строка
  `[simple-bot] controlling team 1 via LuaAI=SimpleBot`, затем периодические
  `tick frame=... team=1 state=... builders=... solars=... factories=...
  tanks=... queue=...` и сообщения о приказах `ECO build solar ...`,
  `BUILD factory ...`, `BUILD train tank ...`, `builder guards factory ...`,
  `ATTACK N tanks -> enemyTeam=...`.
- В игре команда team 1 (SimpleBot) строит 1–3 `ai_solar`, затем
  `ai_factory`, производит до 6 `ai_tank` и отправляет их в атаку к старту
  team 0; в HUD видна панель `Lua AI SimpleBot` с состоянием и счётчиками.
- Если start script не содержит `[AI0]` с `ShortName=SimpleBot`, бот не
  активируется, в логе — `no teams with LuaAI=SimpleBot; используйте
  start-script.txt из проекта`.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/23-simple-game-ai.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1);
- `assets.json` и генератор: созданы 4 S3O и `ai_unit.tga`;
- `./pack.sh sdz` создал `dist/23-simple-game-ai.sdz` (включая `LuaAI.lua`,
  `start-script.txt`, `gamedata/`, `LuaRules/`, `LuaUI/`, `objects3d/`,
  `unittextures/`; 20 файлов);
- формат `LuaAI.lua` сверен с `rts/ExternalAI/LuaAIImplHandler.cpp`;
  назначение Lua AI через `AI0 ShortName` и `GetTeamLuaAI` — с
  `rts/ExternalAI/SkirmishAIHandler.cpp`,
  `rts/Lua/LuaSyncedRead.cpp`, `doc/site/content/articles/start-script-format.md`,
  `rts/Game/UnsyncedGameCommands.cpp`;
- команды `Spring.GiveOrderToUnit` (отрицательный build-ID, `CMD.FIGHT`,
  `CMD.GUARD`), `Spring.ClosestBuildPos`, `GetFactoryCommandCount`,
  `GetUnitCommandCount`, `GetTeamStartPosition`, `AreTeamsAllied` сверены с
  `rts/Lua/LuaSyncedCtrl.cpp`, `rts/Lua/LuaSyncedRead.cpp` и тестами
  `test/validation/factory_*` (там используется
  `GiveOrderToUnit(factory, -UnitDefNames.<name>.id, {}, 0)`).

Не проверялось: загрузка `LuaAI.lua` движком, распознавание `AI0
ShortName=SimpleBot` как Lua AI в рантайме, реальный запуск матча, работа
`ClosestBuildPos`/строительства/атаки, отображение HUD, поведение с картой
`<MAP_NAME>`.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/23-simple-game-ai.sdz | head -40
```

## Ограничения и риски

- `start-script.txt` содержит placeholder `<MAP_NAME>`; без его замены
  движок не найдёт карту. Скрипт не проверялся парсером `CGameSetup` в
  рантайме (формат сверен с `start-script-format.md`).
- Поведение `[AI0]` для Lua AI зависит от того, что движок распознаёт
  `ShortName` из `LuaAI.lua` как Lua AI (`isLuaAI = true`). Если в вашей
  сборке Lua AI назначается иначе (например, полем `LuaAI=` команды в
  лобби), проверьте `Spring.GetTeamLuaAI(teamID)` в логе.
- Бот не имеет полноценного планирования, не строит оборону и не
  перестраивает завод; при больших картах путь до врага может занимать
  долго.
- `ClosestBuildPos` может вернуть невалидную позицию (очень отрицательные
  координаты) — код отбрасывает такие значения (`bx > -1e5`), но при
  заставленной базе бот может долго ждать свободного места.
- Все счётчики и состояние бота не сохраняются в save/load (нет
  `Save`/`Load`).

## Источники

- [`rts/ExternalAI/LuaAIImplHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/LuaAIImplHandler.cpp) — чтение `LuaAI.lua` (`VERIFIED_SOURCE`).
- [`rts/ExternalAI/SkirmishAIHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp) — `luaAIShortNames`, `isLuaAI`, `CompleteSkirmishAI` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `GetTeamLuaAI`, `ClosestBuildPos`, `GetFactoryCommandCount`, `GetUnitCommandCount`, `GetTeamStartPosition` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp) — `GiveOrderToUnit`, `CreateUnit`, `SetTeamRulesParam` (`VERIFIED_SOURCE`).
- [`rts/Game/UnsyncedGameCommands.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp) — отказ `/aicontrol` для Lua AI в середине матча (`VERIFIED_SOURCE`).
- [`doc/site/content/articles/start-script-format.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md) — поля `[AI0]`, `[TEAMn]`, `LuaAI` (`DOCUMENTED`).
- [`inventory/runtime/skirmish-ais.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/inventory/runtime/skirmish-ais.txt) — список встроенных Skirmish AI проверочного бинарника (`VERIFIED_RUNTIME`).

См. также [CLI движка](../getting-started/cli.md) и шаблон
[rts-starter](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md).

<div class="lesson-nav" markdown>

[← 22-custom-shader — пользовательский GLSL-шейдер в LuaUI](22-custom-shader.md){ .md-button }

[Далее: 24-multiplayer-match — многопользовательский матч и проверка детерминизма →](24-multiplayer-match.md){ .md-button .md-button--primary .lesson-next }

</div>
