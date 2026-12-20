<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 23-simple-game-ai — простой игровой AI (Lua AI)

**Каталог проекта:** [`examples/projects/23-simple-game-ai/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/23-simple-game-ai/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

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

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaAI.lua`"

    ```lua
    -- Список Lua AI игры (читается rts/ExternalAI/LuaAIImplHandler.cpp:
    -- LuaParser("LuaAI.lua")).
    -- Формат: массив строк или таблиц { name, desc, version }.
    -- shortName должен совпадать с ShortName в start script ([AI0]) и с
    -- проверкой Spring.GetTeamLuaAI(teamID) в synced-гаджете.
    return {
        {
            name = "SimpleBot",
            desc = "Простой детерминированный Lua-бот: экономика, завод, танки, атака.",
            version = "0.1.0",
        },
    }
    ```

??? example "`LuaRules/Gadgets/simple_bot_gadget.lua`"

    ```lua
    -- Synced-гаджет простого Lua AI «SimpleBot».
    -- Lua AI в Recoil не исполняет отдельный C++-код: игра объявляет имя в
    -- LuaAI.lua, start-script назначает [AI0] ShortName=SimpleBot (или LuaAI=
    -- в команде), а синхронизированный гаджет определяет такие команды через
    -- Spring.GetTeamLuaAI(teamID). Spring.SetTeamLuaAI в API 2026.11.11
    -- отсутствует — назначение делается только в start script.
    --
    -- Конечный автомат (решение раз в 30 кадров, 1 с):
    --   ECO    — строит Solar (до 3) и Factory, затем помогает заводу (Guard);
    --   BUILD  — ожидание/стройка завода и обучение танков;
    --   ATTACK — при наличии >= 2 танков отправляет их CMD.FIGHT к старту врага.

    function gadget:GetInfo()
        return {
            name = "Simple Lua AI",
            desc = "Бот SimpleBot: экономика, строительство, производство танков и атака.",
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

    local LOG_TAG = "[simple-bot]"
    local BOT_NAME = "SimpleBot"
    local DECISION_FRAMES = 30
    local ATTACK_COOLDOWN_FRAMES = 150
    local MAX_SOLARS = 3
    local MAX_TANKS = 6

    local DEF_BUILDER = UnitDefNames["ai_builder"] and UnitDefNames["ai_builder"].id
    local DEF_SOLAR = UnitDefNames["ai_solar"] and UnitDefNames["ai_solar"].id
    local DEF_FACTORY = UnitDefNames["ai_factory"] and UnitDefNames["ai_factory"].id
    local DEF_TANK = UnitDefNames["ai_tank"] and UnitDefNames["ai_tank"].id

    local bots = {}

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

    local function PublishBotState(teamID, st, stats)
        Spring.SetTeamRulesParam(teamID, "bot_active", 1, { public = true })
        Spring.SetTeamRulesParam(teamID, "bot_name", BOT_NAME, { public = true })
        Spring.SetTeamRulesParam(teamID, "bot_state", st.state, { public = true })
        Spring.SetTeamRulesParam(teamID, "bot_builders", stats.builders or 0, { public = true })
        Spring.SetTeamRulesParam(teamID, "bot_solars", stats.solars or 0, { public = true })
        Spring.SetTeamRulesParam(teamID, "bot_factories", stats.factories or 0, { public = true })
        Spring.SetTeamRulesParam(teamID, "bot_tanks", stats.tanks or 0, { public = true })
        Spring.SetTeamRulesParam(teamID, "bot_factory_queue", stats.factoryQueue or 0, { public = true })
    end

    local function CollectStats(teamID, st)
        local stats = {
            builders = {},
            solars = {},
            factories = {},
            tanks = {},
            factoryQueue = 0,
        }
        local units = Spring.GetTeamUnits(teamID)
        if not units then
            return stats, false
        end
        for _, unitID in ipairs(units) do
            local defID = Spring.GetUnitDefID(unitID)
            if defID == DEF_BUILDER then
                stats.builders[#stats.builders + 1] = unitID
            elseif defID == DEF_SOLAR then
                stats.solars[#stats.solars + 1] = unitID
            elseif defID == DEF_FACTORY then
                stats.factories[#stats.factories + 1] = unitID
                stats.factoryQueue = stats.factoryQueue + (Spring.GetFactoryCommandCount(unitID) or 0)
            elseif defID == DEF_TANK then
                stats.tanks[#stats.tanks + 1] = unitID
            end
        end
        local counts = {
            builders = #stats.builders,
            solars = #stats.solars,
            factories = #stats.factories,
            tanks = #stats.tanks,
            factoryQueue = stats.factoryQueue,
        }
        return stats, counts
    end

    local function FindBuildPos(teamID, unitDefID, x, y, z, radius)
        if not unitDefID then
            return nil
        end
        local bx, by, bz = Spring.ClosestBuildPos(teamID, unitDefID, x, y, z, radius or 380, 60, 0)
        if bx and bz and bx > -1e5 and bz > -1e5 then
            return bx, by, bz
        end
        return nil
    end

    local function FindEnemyTarget(teamID)
        local targetX, targetZ = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
        for _, otherTeam in ipairs(Spring.GetTeamList()) do
            if otherTeam ~= teamID and not Spring.AreTeamsAllied(teamID, otherTeam) then
                local ex, _, ez = Spring.GetTeamStartPosition(otherTeam)
                if ex and ez then
                    return ex, ez, otherTeam
                end
            end
        end
        return targetX, targetZ, nil
    end

    local function Think(frame, teamID, st)
        local stats, counts = CollectStats(teamID, st)
        if not counts then
            st.state = "IDLE"
            PublishBotState(teamID, st, {})
            return
        end

        local metal = Spring.GetTeamResources(teamID, "metal") or 0
        local energy = Spring.GetTeamResources(teamID, "energy") or 0

        local builder = stats.builders[1]
        local builderBusy = false
        if builder then
            builderBusy = (Spring.GetUnitCommandCount(builder) or 0) > 0
                or Spring.GetUnitIsBuilding(builder) ~= nil
        end

        -- 1) Экономика и завод.
        if builder and not builderBusy then
            local bx, by, bz = Spring.GetUnitPosition(builder)
            if counts.solars < MAX_SOLARS and metal >= 80 and energy >= 60 then
                local x, y, z = FindBuildPos(teamID, DEF_SOLAR, bx, by, bz, 360)
                if x then
                    Spring.GiveOrderToUnit(builder, -DEF_SOLAR, { x, y, z, 0 }, {})
                    st.state = "ECO"
                    Spring.Echo(string.format("%s team=%d ECO build solar at (%.0f,%.0f,%.0f)",
                        LOG_TAG, teamID, x, y, z))
                    PublishBotState(teamID, st, counts)
                    return
                end
            end

            if counts.factories == 0 and metal >= 250 and energy >= 200 then
                local x, y, z = FindBuildPos(teamID, DEF_FACTORY, bx, by, bz, 500)
                if x then
                    Spring.GiveOrderToUnit(builder, -DEF_FACTORY, { x, y, z, 0 }, {})
                    st.state = "BUILD"
                    Spring.Echo(string.format("%s team=%d BUILD factory at (%.0f,%.0f,%.0f)",
                        LOG_TAG, teamID, x, y, z))
                    PublishBotState(teamID, st, counts)
                    return
                end
            end

            if counts.factories > 0 and counts.solars >= MAX_SOLARS then
                local factoryID = stats.factories[1]
                local current = Spring.GetUnitCurrentCommand(builder)
                if current ~= CMD.GUARD then
                    Spring.GiveOrderToUnit(builder, CMD.GUARD, { factoryID }, {})
                    Spring.Echo(string.format("%s team=%d builder guards factory %d",
                        LOG_TAG, teamID, factoryID))
                end
            end
        end

        -- 2) Производство танков на заводе.
        local factory = stats.factories[1]
        if factory and counts.tanks < MAX_TANKS and counts.factoryQueue == 0 and metal >= 130 and energy >= 120 then
            Spring.GiveOrderToUnit(factory, -DEF_TANK, {}, {})
            st.state = "BUILD"
            Spring.Echo(string.format("%s team=%d BUILD train tank (queue=%d)",
                LOG_TAG, teamID, counts.factoryQueue + 1))
        end

        -- 3) Атака группой танков (обновление приказа не чаще раза в 5 с).
        if #stats.tanks >= 2 and (frame - (st.lastAttackFrame or -10000)) >= ATTACK_COOLDOWN_FRAMES then
            local ex, ez, enemyTeam = FindEnemyTarget(teamID)
            local ey = Spring.GetGroundHeight(ex, ez) or 0
            local ordered = 0
            for _, tankID in ipairs(stats.tanks) do
                if (Spring.GetUnitCommandCount(tankID) or 0) == 0 then
                    if Spring.GiveOrderToUnit(tankID, CMD.FIGHT, { ex, ey, ez }, {}) then
                        ordered = ordered + 1
                    end
                end
            end
            if ordered > 0 then
                st.lastAttackFrame = frame
                st.state = "ATTACK"
                Spring.Echo(string.format("%s team=%d ATTACK %d tanks -> enemyTeam=%s (%.0f,%.0f)",
                    LOG_TAG, teamID, ordered, tostring(enemyTeam), ex, ez))
            end
        elseif #stats.tanks >= 2 then
            st.state = "ATTACK"
        elseif counts.factories > 0 then
            st.state = "BUILD"
        else
            st.state = "ECO"
        end

        PublishBotState(teamID, st, counts)
    end

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "gadget initialized")
    end

    function gadget:GameStart()
        local gaiaTeam = Spring.GetGaiaTeamID()
        local found = 0
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaiaTeam then
                local luaAIName = Spring.GetTeamLuaAI(teamID)
                if luaAIName and luaAIName == BOT_NAME then
                    found = found + 1
                    local st = {
                        state = "ECO",
                        lastAttackFrame = -10000,
                    }
                    bots[teamID] = st

                    local units = Spring.GetTeamUnits(teamID)
                    if not units or #units == 0 then
                        local x, _, z = Spring.GetTeamStartPosition(teamID)
                        if x and z then
                            x, z = Snap(x, z)
                            local y = Spring.GetGroundHeight(x, z)
                            local uid = Spring.CreateUnit("ai_builder", x, y, z, "east", teamID)
                            Spring.Echo(LOG_TAG, "fallback spawned ai_builder", uid, "for bot team", teamID)
                        end
                        SetStartingResources(teamID, 800, 800)
                    end
                    PublishBotState(teamID, st, {})
                    Spring.Echo(string.format("%s controlling team %d via LuaAI=%s", LOG_TAG, teamID, luaAIName))
                end
            end
        end
        if found == 0 then
            Spring.Echo(LOG_TAG, "no teams with LuaAI=SimpleBot; используйте start-script.txt из проекта")
        else
            Spring.Echo(LOG_TAG, "active bot teams:", found)
        end
    end

    function gadget:GameFrame(frame)
        if frame % DECISION_FRAMES ~= 0 then
            return
        end
        for teamID, st in pairs(bots) do
            Think(frame, teamID, st)
        end
        if frame % 300 == 0 and next(bots) ~= nil then
            for teamID, st in pairs(bots) do
                local stats, counts = CollectStats(teamID, st)
                if counts then
                    Spring.Echo(string.format("%s tick frame=%d team=%d state=%s builders=%d solars=%d factories=%d tanks=%d queue=%d",
                        LOG_TAG, frame, teamID, st.state, counts.builders, counts.solars,
                        counts.factories, counts.tanks, counts.factoryQueue))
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

??? example "`LuaUI/Widgets/bot_hud.lua`"

    ```lua
    -- Виджет наблюдения за Lua AI: показывает публичные TeamRulesParams bot_*
    -- для команд, которыми управляет SimpleBot (видно в том числе зрителям).

    function widget:GetInfo()
        return {
            name = "Bot HUD",
            desc = "Состояние Lua AI SimpleBot по командам (RulesParams).",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 5,
            enabled = true,
        }
    end

    local function GetStr(teamID, key, default)
        local value = Spring.GetTeamRulesParam(teamID, key)
        if type(value) == "string" then
            return value
        end
        return default or ""
    end

    local function GetNum(teamID, key, default)
        local value = Spring.GetTeamRulesParam(teamID, key)
        if type(value) == "number" then
            return value
        end
        return default or 0
    end

    function widget:Initialize()
        Spring.Echo("[simple-bot] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local lines = {}
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if GetNum(teamID, "bot_active", 0) > 0.5 then
                lines[#lines + 1] = string.format(
                    "Team %d (%s): %s | builder %d, solar %d, factory %d, tank %d, queue %d",
                    teamID, GetStr(teamID, "bot_name", "?"),
                    GetStr(teamID, "bot_state", "?"),
                    math.floor(GetNum(teamID, "bot_builders")),
                    math.floor(GetNum(teamID, "bot_solars")),
                    math.floor(GetNum(teamID, "bot_factories")),
                    math.floor(GetNum(teamID, "bot_tanks")),
                    math.floor(GetNum(teamID, "bot_factory_queue")))
            end
        end

        if #lines == 0 then
            lines[1] = "Lua AI SimpleBot не активен (нужен start-script с [AI0] ShortName=SimpleBot)."
        else
            table.insert(lines, 1, "Lua AI SimpleBot")
        end

        local panelW, panelH = 640, 16 + #lines * 20
        local x, y = 16, viewSizeY - panelH - 16
        gl.Color(0.05, 0.045, 0.02, 0.78)
        gl.Rect(x, y, x + panelW, y + panelH)
        gl.Color(0.95, 0.82, 0.35, 0.9)
        gl.Rect(x, y + panelH - 2, x + panelW, y + panelH)
        for i, line in ipairs(lines) do
            gl.Color(i == 1 and 1.0 or 0.94, i == 1 and 0.92 or 0.92, i == 1 and 0.65 or 0.85, 0.95)
            gl.Text(line, x + 12, y + panelH - 18 - (i - 1) * 20, i == 1 and 15 or 12, "so")
        end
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
            name = "BotDemo",
            startUnit = "ai_builder",
        },
    }
    ```

??? example "`gamedata/unitdefs.lua`"

    ```lua
    local unitDefs = {
        ai_builder = {
            name = "Bot Builder",
            description = "Мобильный строитель бота: Solar и Factory.",
            objectname = "ai_builder.s3o",
            script = "none.lua",
            health = 600,
            metalcost = 100,
            energycost = 100,
            buildtime = 100,
            builddistance = 160,
            workertime = 25,
            buildoptions = { "ai_solar", "ai_factory" },
            canmove = true,
            speed = 80,
            turnrate = 850,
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
            sightdistance = 420,
            collisionvolumescales = "26 24 32",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { botRole = "builder" },
        },

        ai_solar = {
            name = "Bot Solar",
            description = "Генератор 2x2: +8 энергии/с, +2 металла/с.",
            objectname = "ai_solar.s3o",
            script = "none.lua",
            health = 600,
            metalcost = 80,
            energycost = 60,
            buildtime = 120,
            canmove = false,
            builder = false,
            footprintx = 2,
            footprintz = 2,
            yardmap = "oooo",
            metalmake = 2,
            energymake = 8,
            metalstorage = 400,
            energystorage = 400,
            sightdistance = 280,
            collisionvolumescales = "44 34 44",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { botRole = "solar" },
        },

        ai_factory = {
            name = "Bot Factory",
            description = "Завод 4x4: производит Bot Tank.",
            objectname = "ai_factory.s3o",
            script = "none.lua",
            health = 1400,
            metalcost = 250,
            energycost = 200,
            buildtime = 320,
            canmove = false,
            builder = true,
            workertime = 30,
            builddistance = 200,
            footprintx = 4,
            footprintz = 4,
            yardmap = "oooo oooo oooo oooo",
            buildoptions = { "ai_tank" },
            canattack = false,
            sightdistance = 360,
            shownanospray = true,
            collisionvolumescales = "96 48 120",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { botRole = "factory" },
        },

        ai_tank = {
            name = "Bot Tank",
            description = "Танк бота с ai_cannon.",
            objectname = "ai_tank.s3o",
            script = "none.lua",
            health = 480,
            metalcost = 130,
            energycost = 120,
            buildtime = 150,
            canmove = true,
            speed = 95,
            turnrate = 750,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = { { name = "ai_cannon" } },
            sightdistance = 450,
            collisionvolumescales = "32 18 40",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
            customParams = { botRole = "tank" },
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

        ai_cannon = {
            weapontype = "LaserCannon",
            name = "Bot Tank Cannon",
            range = 310,
            reloadtime = 1.05,
            weaponvelocity = 850,
            duration = 0.03,
            damage = { default = 40 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[1.0 0.85 0.35]],
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    local modinfo = {
        name        = "Simple Lua AI Demo",
        shortname   = "BOTDEMO",
        game        = "Simple Lua AI Demo",
        shortgame   = "BOTDEMO",
        description = "Простой Lua AI: LuaAI.lua + synced-гаджет с конечным автоматом (экономика/стройка/атака).",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaAI.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaAI.lua)
    - [`LuaRules/Gadgets/simple_bot_gadget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaRules/Gadgets/simple_bot_gadget.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaRules/main.lua)
    - [`LuaUI/Widgets/bot_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaUI/Widgets/bot_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/gamedata/movedefs.lua)
    - [`gamedata/sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/gamedata/sidedata.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/modinfo.lua)
    - [`objects3d/ai_builder.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/objects3d/ai_builder.s3o)
    - [`objects3d/ai_factory.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/objects3d/ai_factory.s3o)
    - [`objects3d/ai_solar.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/objects3d/ai_solar.s3o)
    - [`objects3d/ai_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/objects3d/ai_tank.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/pack.sh)
    - [`start-script.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/start-script.txt)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/tools/generate_assets.py)
    - [`unittextures/ai_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/unittextures/ai_unit.tga)

<div class="lesson-nav" markdown>

[← 22-custom-shader — пользовательский GLSL-шейдер в LuaUI](22-custom-shader.md){ .md-button }

[Далее: 24-multiplayer-match — многопользовательский матч и проверка детерминизма →](24-multiplayer-match.md){ .md-button .md-button--primary .lesson-next }

</div>
