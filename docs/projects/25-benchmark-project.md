<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 25-benchmark-project — воспроизводимый нагрузочный тест

**Каталог проекта:** [`examples/projects/25-benchmark-project/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/25-benchmark-project/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): synced-гаджет создаёт
настраиваемое число юнитов `bench_unit` через `Spring.CreateUnit`, выдаёт
приказы движения/атаки через `Spring.GiveOrderToUnit`, измеряет кадровые
метрики (`Spring.GetGameFrame`), а unsynced-гаджет замеряет реальное время
(`Spring.GetTimer`/`Spring.DiffTimers`), FPS (`Spring.GetFPS`), пишет лог в
`infolog.txt`/stdout и (при доступном `io`) CSV-строку
`benchmark_results.csv`. В комплект входит шаблон start script для
`spring-headless`.

> **Реальные результаты производительности не снимались:** проект не
> запускался в движке (см. «Статус тестирования»). Все числа в этом README
> — только значения по умолчанию/описание формата, а не результаты замеров.

## Назначение

- Дать воспроизводимую конфигурацию нагрузки: число юнитов (`bench_units`),
  длительность (`bench_duration`), тип юнита (`bench_unit`), режим приказов
  (`bench_action = attack|move`), карта и seed задаются в start script.
- Показать корректное разделение замеров между средами Recoil:
  - synced LuaRules не имеет `Spring.GetTimer`/`Spring.DiffTimers` (они
    зарегистрированы только в `LuaUnsyncedRead`: `gaia.unsynced`, `ui`,
    `rules.unsynced`), поэтому synced-гаджет считает кадры
    `Spring.GetGameFrame()` и отправляет события в unsynced через
    `SendToUnsynced`;
  - unsynced-гаджет принимает `RecvFromSynced`, вызывает
    `Spring.GetTimer()`, `Spring.DiffTimers(...)`, `Spring.GetFPS()`, ведёт
    прогресс/итог в лог и CSV (`io.open` доступен в unsynced-библиотеках
    `LuaLibs::OpenUnsynced`).
- Дать шаблон запуска на `spring-headless` с `--isolation`,
  `--isolation-dir`, `--write-dir` и параметрами в `[MODOPTIONS]`.

## Требования

- Recoil Engine `2026.11.11`: `spring-headless` (основной сценарий),
  опционально `spring`; карта в data-dir (желательно достаточно большая и
  ровная для размещения сетки юнитов).
- В `start-script.txt` используются две команды: team 0 — хост-игрок
  `BenchHost`, team 1 — `[AI0] ShortName=NullAI` (NullAI присутствует в
  проверочном бинарнике: `inventory/runtime/skirmish-ais.txt`:
  `BARb`, `CampaignAI`, `CircuitAI`, `NullAI`). Если в вашей сборке NullAI
  недоступен, замените `[AI0]` на другого AI/второго игрока либо оставьте
  team 1 без управления (важно наличие двух команд для `attack`-режима).
- `bash`, `zip`/`7z`, Python 3, `luac`.

## Структура

```text
25-benchmark-project/
├── modinfo.lua
├── start-script.txt                # шаблон с [MODOPTIONS] и двумя командами
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua                # ground_small
│   ├── unitdefs.lua                # bench_unit (создаётся гаджетом)
│   └── weapondefs.lua              # noweapon, bench_laser
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       ├── benchmark_synced.lua    # спавн, приказы, кадровые метрики
│       └── benchmark_unsynced.lua  # таймеры, FPS, лог и CSV
├── objects3d/bench_unit.s3o
├── unittextures/bench_unit.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

Собственного `gamedata/sidedata.lua` нет: юниты создаёт гаджет
`Spring.CreateUnit` по `bench_units`, а не `game_spawn`/стартовый юнит.

## Ресурсы и модели

`bench_unit.s3o` (26×18×32) и `bench_unit.tga` генерируются из
`assets.json` скриптом `tools/generate_assets.py` (S3O по
`s3o.h`/`S3OParser.cpp`, TGA 32-bit BGRA). Сторонние ассеты не
используются.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/25-benchmark-project.sdz
./pack.sh sd7        # dist/25-benchmark-project.sd7
```

Подготовьте data-dir:

```bash
export DATA_DIR=/tmp/bench-data
mkdir -p "$DATA_DIR/games" "$DATA_DIR/maps"
cp dist/25-benchmark-project.sdz "$DATA_DIR/games/"
cp /path/to/map.sd7 "$DATA_DIR/maps/"

# замените <MAP_NAME> на имя карты
sed -i 's/<MAP_NAME>/Some Map 1.0/' start-script.txt

# запуск на headless (абсолютный путь к script.txt; ограничьте время, если нужно)
timeout 90s ./spring-headless --isolation --isolation-dir "$DATA_DIR" \
    --write-dir /tmp/recoil-bench "$PWD/start-script.txt"
```

Логи: `/tmp/recoil-bench/infolog.txt` и stdout (строки `[benchmark] ...`);
CSV при доступном `io`: `benchmark_results.csv` в рабочем каталоге
(`--write-dir`, т. к. движок делает его текущим каталогом). Для остановки
после завершения теста (строка `summary`) процесс нужно завершить вручную
(`Ctrl+C`, `timeout` или закрытие окна); автоматического `quit` гаджет не
делает.

### Параметры конфигурации (`[MODOPTIONS]`)

| Ключ | Тип | По умолчанию | Допустимые значения / поведение |
|---|---|---|---|
| `bench_units` | integer | `200` | `1..5000` (и не больше `Game.maxUnits - 16`); число создаваемых юнитов. |
| `bench_duration` | integer (сек) | `30` | `1..600`; длительность в кадрах = `bench_duration * 30`. |
| `bench_unit` | string | `bench_unit` | Имя UnitDef из `UnitDefNames`; при отсутствии откатывается на `bench_unit`. |
| `bench_action` | string | `attack` | `attack` → `CMD.FIGHT` с координатами вражеского старта; `move` → `CMD.MOVE` к точке около центра/врага; иное → `attack`. |
| `MapName` | string | `<MAP_NAME>` | Карта из data-dir (задаётся в `[GAME]`, не в `[MODOPTIONS]`). |

## Объяснение реализации

### Synced-гаджет `benchmark_synced.lua`

- `ReadConfig()` читает `Spring.GetModOptions()` (`[MODOPTIONS]` из start
  script), приводит числа через `tonumber`/`math.floor`, ограничивает
  диапазоны, проверяет `UnitDefNames[unitName]`, при необходимости
  ограничивает число юнитов `Game.maxUnits - 16`.
- `GameStart`:
  - логирует конфигурацию (`config units=... duration_s=... unit=...
    action=... map=... teams=...`);
  - отправляет `SendToUnsynced("bench_start", planned, durationSeconds,
    unitName, action, frame)`;
  - выдаёт командам по 100000 metal/energy (`SetTeamResource`/`AddTeamResource`)
    чтобы исключить остановки из-за нехватки ресурсов;
  - `SpawnUnits(teams)`: делит юниты поровну между не-Gaia командами
    (`teams` отсортирован), размещает их сеткой `SPAWN_COLS = 24` с шагом
    `SPAWN_SPACING = 40` вокруг `Spring.GetTeamStartPosition` (с ограничением
    `[64, mapSize-64]`), берёт высоту `Spring.GetGroundHeight`, вызывает
    `Spring.CreateUnit(unitName, x, y, z, 0, teamID)`; считает `spawned` и
    `failed`;
  - отправляет `SendToUnsynced("bench_spawned", spawned, failed, frame)`,
    публикует `bench_*` в `GameRulesParams` (`bench_state = "running"`,
    `bench_units_planned/spawned/failed/alive`, `bench_start_frame`,
    `bench_duration_frames`) и пишет `spawn frame=... spawned=... failed=...
    planned=...`.
- `GameFrame(frame)`:
  - на `frame >= startFrame + 2` (один раз) вызывает `IssueOrders(teams)`:
    для каждого созданного юнита, если `Spring.ValidUnitID` и не мёртв,
    выдаёт `Spring.GiveOrderToUnit(unitID, CMD.FIGHT, {enemyX, y, enemyZ}, {})`
    или `CMD.MOVE` (для `move` — со смещением по индексу); целью `attack`
    служит стартовая позиция второй команды (`teams[2]`), иначе центр
    карты. Отправляет `SendToUnsynced("bench_orders", frame, count)`;
  - каждые `STATUS_FRAMES = 300` кадров считает живых
    (`CountAlive`: `ValidUnitID`/`GetUnitIsDead`), публикует
    `bench_units_alive` и пишет `status frame=... alive=... spawned=...
    failed=...`;
  - на `frame >= startFrame + durationFrames`: фиксирует
    `bench_state = "finished"`, логирует `finished frame=... elapsed_frames=...
    clamped_fps=... alive=... spawned=... failed=...` и отправляет
    `SendToUnsynced("bench_end", alive, elapsedFrames, spawned, failed)`.
  - Синхронный гаджет не использует `Spring.GetTimer`/`DiffTimers` — они
    недоступны в synced-контексте; все его метрики — кадровые.

### Unsynced-гаджет `benchmark_unsynced.lua`

- В synced-окружении возвращает `false`.
- `RecvFromSynced(magic, ...)`:
  - `bench_start`: сохраняет конфиг, `startFrame`, запоминает
    `Spring.GetTimer()` как `startTimer`, пишет `unsynced start ...`.
    `SendToUnsynced` синхронно вызывает `RecvFromSynced` (см.
    `CSyncedLuaHandle::SendToUnsynced` → `ulh->RecvFromSynced`), поэтому
    `bench_spawned` приходит сразу после цикла спавна и позволяет оценить
    `wall_ms` от старта до конца спавна.
  - `bench_spawned`: логирует `spawn_done frame=... spawned=... failed=...
    wall_ms=...`.
  - `bench_orders`: логирует `orders_sent ... wall_ms=...`.
  - `bench_end`: вычисляет `elapsedMs = Spring.DiffTimers(now, startTimer,
    true)` (третий аргумент `returnMs=true` даёт миллисекунды), `simFps =
    elapsedFrames / (elapsedMs / 1000)`, `engineFps = Spring.GetFPS()`;
    пишет сводку `summary planned=... spawned=... failed=... alive=...
    elapsed_frames=... wall_ms=... avg_sim_fps=... engine_fps=...` в
    `Spring.Echo` и `Spring.Log(LOG_TAG, LOG.INFO, summary)`, затем пытается
    дописать строку CSV через `pcall(function() io.open("benchmark_results.csv",
    "a") ... end)`.
- `Update()` (callin unsynced-гаджета; обработчик вызывает `g:Update()`):
  раз в `LOG_INTERVAL_FRAMES = 60` кадров (по изменению
  `Spring.GetGameFrame()`) пишет `progress frame=... elapsed_frames=...
  wall_ms=... engine_fps=... avg_sim_fps=...`.
- CSV-колонки: `timestamp, planned, spawned, failed, alive, elapsed_frames,
  wall_ms, avg_sim_fps, engine_fps, unit, action, map`. Если `io.open`
  недоступен/запись не удалась, выводится сообщение, а итог остаётся в
  `infolog.txt`/stdout.

### Start script

`start-script.txt` содержит `IsHost=1`, `MyPlayerName=BenchHost`,
`StartPosType=1`, `FixedRNGSeed=12345`, `RecordDemo=0`, команды 0 (игрок
`BenchHost`) и 1 (`NullAI`), а также `[MODOPTIONS]` с четырьмя
параметрами стенда. `GameType=Benchmark Suite 0.1.0`.

```mermaid
sequenceDiagram
  participant S as benchmark_synced.lua (synced)
  participant U as benchmark_unsynced.lua (unsynced)
  participant L as infolog/stdout + CSV
  S->>U: SendToUnsynced("bench_start", config, frame)
  U->>U: startTimer = Spring.GetTimer()
  S->>S: SpawnUnits: Spring.CreateUnit × N
  S->>U: SendToUnsynced("bench_spawned", spawned, failed, frame)
  U->>L: spawn_done wall_ms=...
  S->>S: GameFrame(start+2): CMD.FIGHT/CMD.MOVE
  S->>U: SendToUnsynced("bench_orders", frame, count)
  loop каждые 60 кадров
    U->>L: progress frame, wall_ms, FPS
  end
  S->>S: GameFrame(start+duration): CountAlive()
  S->>U: SendToUnsynced("bench_end", alive, elapsedFrames, ...)
  U->>L: summary + CSV benchmark_results.csv
```

## Ожидаемый результат

При запуске `spring-headless` с `start-script.txt` на карте (после замены
`<MAP_NAME>`):

- в `infolog.txt`/stdout:
  - `[benchmark] synced gadget initialized`, `[benchmark] unsynced benchmark
    logger initialized`;
  - `[benchmark] config units=200 duration_s=30 unit=bench_unit action=attack
    map=... teams=2`;
  - `[benchmark] unsynced start frame=... planned=200 duration_s=30 ...`;
  - `[benchmark] spawn frame=... spawned=... failed=... planned=200`
    (и `spawn_done ... wall_ms=...` от unsynced);
  - `[benchmark] orders issued frame=... count=... action=attack` и
    `orders_sent ...`;
  - периодические `[benchmark] progress frame=... elapsed_frames=...
    wall_ms=... engine_fps=... avg_sim_fps=...`, `status frame=... alive=...
    spawned=... failed=...` (synced) и строки
    `summary planned=... spawned=... failed=... alive=...
    elapsed_frames=... wall_ms=... avg_sim_fps=... engine_fps=...`;
  - при доступном `io` — файл `benchmark_results.csv` в рабочем каталоге
    (`--write-dir`) с итоговой строкой.

Ожидаемые значения `wall_ms`/`avg_sim_fps`/`engine_fps` в репозитории не
зафиксированы: **замеры не выполнялись**.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/25-benchmark-project.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча). Реальные результаты производительности не снимались.**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1);
- `assets.json` и генератор: созданы `bench_unit.s3o`, `bench_unit.tga`;
- `./pack.sh sdz` создал `dist/25-benchmark-project.sdz` (15 файлов,
  включая оба гаджета и `start-script.txt`);
- API сверен с исходниками: `Spring.GetModOptions`,
  `Spring.GetGameFrame`, `Spring.GetTeamList`, `Spring.GetTeamStartPosition`,
  `Spring.GetGroundHeight`, `Spring.CreateUnit`, `Spring.GiveOrderToUnit`,
  `Spring.SetGameRulesParam`, `Spring.ValidUnitID`, `Spring.GetUnitIsDead` —
  `LuaSyncedRead.cpp`/`LuaSyncedCtrl.cpp`; отсутствие
  `Spring.GetTimer`/`DiffTimers` в synced-контексте и наличие в unsynced —
  по `LuaUnsyncedRead.cpp`/`inventory/lua-api.json`; `SendToUnsynced`/
  `RecvFromSynced` — по `LuaHandleSynced.cpp`; `io` в unsynced — по
  `rts/Lua/LuaLibs.cpp` (`OpenUnsynced` открывает `io`, `os`, `debug`);
  `Spring.Log(section, LOG.INFO, ...)` — по `LuaUtils.cpp`/inventory;
  формат `[MODOPTIONS]` — по `start-script-format.md`.

Не проверялось: запуск с реальной игровой картой, фактический спавн 200/5000 юнитов,
размещение сетки (коллизии/выход за карту), выполнение приказов
`CMD.FIGHT`/`CMD.MOVE`, работа `SendToUnsynced` из synced в unsynced в
рантайме, запись CSV через `io.open` (LuaIO может ограничивать путь),
корректность `Spring.GetFPS()` в headless, парсинг `start-script.txt` с
`NullAI` и `<MAP_NAME>`, любые измерения времени/FPS.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/25-benchmark-project.sdz | head -40
```

## Ограничения и риски

- Все юниты создаются в одном `GameStart`-цикле; при больших `bench_units`
  возможен заметный стартовый хитч (это часть нагрузки, но искажает
  измерение `spawn_done`).
- Сетка спавна ограничена `SPAWN_COLS = 24` и шагом 40; на маленькой карте
  часть юнитов может оказаться у границы/друг на друге или `CreateUnit`
  вернёт `nil` (`failed`). Для чистых замеров используйте большую ровную
  карту и умеренные значения.
- При `bench_action = attack` юниты воюют (`bench_laser`, 20 урона), поэтому
  `alive` уменьшается, а нагрузка включает бой/снаряды; для теста только
  движения используйте `bench_action = move`.
- `spring-headless` не имеет окна и рендера; результаты не отражают
  графическую нагрузку `spring`. `Spring.GetFPS()` в headless может быть
  нерепрезентативным; `avg_sim_fps` считается как `elapsed_frames / wall_s`.
- Запись `benchmark_results.csv` зависит от `io.open` в unsynced Lua
  (`LuaLibs::OpenUnsynced`); если файл не создаётся, используйте
  `infolog.txt`/stdout.
- `NullAI` может отсутствовать в нестандартной сборке; замените `[AI0]` на
  доступного AI или второго игрока. `start-script.txt` не проверялся
  движком, placeholder `<MAP_NAME>` нужно заменить вручную.
- Процесс не завершается автоматически; для автоматизации используйте
  `timeout`/парсинг строки `summary`.
- Нет усреднения по нескольким прогонам, прогрева, настройки `MaxSpeed`/
  `LagProtection` и фиксации CPU-частот; для воспроизводимых сравнений
  запускайте несколько раз и фиксируйте окружение.

## Источники

- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `GetModOptions`, `GetGameFrame`, `GetTeamList`, `GetTeamStartPosition`, `GetGroundHeight`, `ValidUnitID`, `GetUnitIsDead` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp) — `CreateUnit`, `GiveOrderToUnit`, `SetGameRulesParam`, `SetTeamResource`, `AddTeamResource` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp) — `GetTimer`, `DiffTimers`, `GetFPS` (доступны только в unsynced-контекстах) (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp) — `SendToUnsynced`/`RecvFromSynced` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaLibs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp) — `io`/`os` в unsynced Lua (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaUtils.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp) — `Spring.Log` (`VERIFIED_SOURCE`).
- [`doc/site/content/articles/start-script-format.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md) — `[MODOPTIONS]`, секции `[AI0]`/`[TEAMn]` (`DOCUMENTED`).
- [`doc/site/content/docs/guides/getting-started/headless-and-dedicated.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/headless-and-dedicated.md) — возможности `spring-headless` (`DOCUMENTED`).
- Локальная документация: [`docs/getting-started/cli.md`](../getting-started/cli.md), [`inventory/runtime/skirmish-ais.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/inventory/runtime/skirmish-ais.txt).

См. также [CLI движка](../getting-started/cli.md) и шаблоны
[minimal-game](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/README.md),
[rts-starter](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md).

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/benchmark_synced.lua`"

    ```lua
    -- Synced-гаджет нагрузочного теста.
    -- Параметры берутся из [MODOPTIONS] start script (Spring.GetModOptions):
    --   bench_units    — число юнитов (по умолчанию 200, 1..5000);
    --   bench_duration — длительность в секундах (по умолчанию 30, 1..600);
    --   bench_unit     — имя UnitDef (по умолчанию bench_unit);
    --   bench_action   — "attack" (CMD.FIGHT, по умолчанию) или "move" (CMD.MOVE).
    --
    -- Важно: Spring.GetTimer/DiffTimers недоступны в synced LuaRules, поэтому
    -- синхронный гаджет измеряет кадры (Spring.GetGameFrame) и шлёт события в
    -- unsynced через SendToUnsynced; wall-clock/FPS/CSV пишет benchmark_unsynced.

    function gadget:GetInfo()
        return {
            name = "Benchmark (Synced)",
            desc = "Спавн N юнитов, выдача приказов и кадровые метрики.",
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

    local LOG_TAG = "[benchmark]"
    local SPAWN_SPACING = 40
    local SPAWN_COLS = 24
    local STATUS_FRAMES = 300

    local config = nil
    local spawnedUnits = {}
    local stats = {
        planned = 0,
        spawned = 0,
        failed = 0,
        startFrame = 0,
        durationFrames = 0,
        ordersFrame = nil,
        finished = false,
    }

    local function ToInt(value, default, minValue, maxValue)
        local n = tonumber(value)
        if not n then
            n = default
        end
        n = math.floor(n)
        if n < minValue then
            n = minValue
        end
        if maxValue and n > maxValue then
            n = maxValue
        end
        return n
    end

    local function ReadConfig()
        local opts = Spring.GetModOptions() or {}
        local planned = ToInt(opts.bench_units, 200, 1, 5000)
        local duration = ToInt(opts.bench_duration, 30, 1, 600)
        local unitName = type(opts.bench_unit) == "string" and opts.bench_unit ~= "" and opts.bench_unit or "bench_unit"
        if not UnitDefNames[unitName] then
            unitName = "bench_unit"
        end
        local action = type(opts.bench_action) == "string" and string.lower(opts.bench_action) or "attack"
        if action ~= "move" and action ~= "attack" then
            action = "attack"
        end
        if Game.maxUnits and planned > Game.maxUnits - 16 then
            planned = math.max(1, Game.maxUnits - 16)
        end
        return {
            planned = planned,
            durationFrames = duration * 30,
            unitName = unitName,
            action = action,
        }
    end

    local function GetTeams()
        local teams = {}
        local gaiaTeam = Spring.GetGaiaTeamID()
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaiaTeam then
                teams[#teams + 1] = teamID
            end
        end
        table.sort(teams)
        return teams
    end

    local function GiveResources(teams)
        for _, teamID in ipairs(teams) do
            Spring.SetTeamResource(teamID, "ms", 100000)
            Spring.SetTeamResource(teamID, "m", 0)
            Spring.AddTeamResource(teamID, "m", 100000)
            Spring.SetTeamResource(teamID, "es", 100000)
            Spring.SetTeamResource(teamID, "e", 0)
            Spring.AddTeamResource(teamID, "e", 100000)
        end
    end

    local function SpawnUnits(teams)
        local unitName = config.unitName
        local mapW, mapZ = Game.mapSizeX, Game.mapSizeZ
        local perTeam = {}
        for i = 1, #teams do
            perTeam[i] = 0
        end

        for i = 0, config.planned - 1 do
            local teamIndex = (i % #teams) + 1
            local teamID = teams[teamIndex]
            local k = perTeam[teamIndex]
            perTeam[teamIndex] = k + 1
            local sx, _, sz = Spring.GetTeamStartPosition(teamID)
            if not sx or not sz then
                sx, sz = mapW * 0.5, mapZ * 0.5
            end
            local col = k % SPAWN_COLS
            local row = math.floor(k / SPAWN_COLS)
            local x = sx + (col - SPAWN_COLS * 0.5) * SPAWN_SPACING
            local z = sz + (row - 4) * SPAWN_SPACING
            x = math.max(64, math.min(mapW - 64, x))
            z = math.max(64, math.min(mapZ - 64, z))
            local y = Spring.GetGroundHeight(x, z) or 0

            local uid = Spring.CreateUnit(unitName, x, y, z, 0, teamID)
            if uid then
                spawnedUnits[#spawnedUnits + 1] = uid
                stats.spawned = stats.spawned + 1
            else
                stats.failed = stats.failed + 1
            end
        end
    end

    local function IssueOrders(teams)
        local action = config.action
        local enemyX, enemyZ = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
        if #teams >= 2 then
            local ex, _, ez = Spring.GetTeamStartPosition(teams[2])
            if ex and ez then
                enemyX, enemyZ = ex, ez
            end
        end

        for i, unitID in ipairs(spawnedUnits) do
            if Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
                if action == "attack" then
                    local ty = Spring.GetGroundHeight(enemyX, enemyZ) or 0
                    Spring.GiveOrderToUnit(unitID, CMD.FIGHT, { enemyX, ty, enemyZ }, {})
                else
                    local tx = math.max(64, math.min(Game.mapSizeX - 64, enemyX + ((i % 8) - 4) * 48))
                    local tz = math.max(64, math.min(Game.mapSizeZ - 64, enemyZ + ((i % 5) - 2) * 48))
                    local ty = Spring.GetGroundHeight(tx, tz) or 0
                    Spring.GiveOrderToUnit(unitID, CMD.MOVE, { tx, ty, tz }, {})
                end
            end
        end
    end

    local function CountAlive()
        local alive = 0
        for _, unitID in ipairs(spawnedUnits) do
            if Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
                alive = alive + 1
            end
        end
        return alive
    end

    local function PublishState(state, alive)
        Spring.SetGameRulesParam("bench_state", state)
        Spring.SetGameRulesParam("bench_units_planned", stats.planned)
        Spring.SetGameRulesParam("bench_units_spawned", stats.spawned)
        Spring.SetGameRulesParam("bench_units_failed", stats.failed)
        Spring.SetGameRulesParam("bench_units_alive", alive or 0)
        Spring.SetGameRulesParam("bench_start_frame", stats.startFrame)
        Spring.SetGameRulesParam("bench_duration_frames", stats.durationFrames)
    end

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "synced gadget initialized")
    end

    function gadget:GameStart()
        config = ReadConfig()
        local frame = Spring.GetGameFrame() or 0
        stats = {
            planned = config.planned,
            spawned = 0,
            failed = 0,
            startFrame = frame,
            durationFrames = config.durationFrames,
            ordersFrame = nil,
            finished = false,
        }
        spawnedUnits = {}

        local teams = GetTeams()
        if #teams == 0 then
            Spring.Echo(LOG_TAG, "no teams to benchmark")
            return
        end

        Spring.Echo(string.format(
            "%s config units=%d duration_s=%d unit=%s action=%s map=%s teams=%d",
            LOG_TAG, config.planned, config.durationFrames / 30, config.unitName,
            config.action, tostring(Game.mapName), #teams))

        GiveResources(teams)
        SendToUnsynced("bench_start", config.planned, config.durationFrames / 30,
            config.unitName, config.action, frame)

        SpawnUnits(teams)
        SendToUnsynced("bench_spawned", stats.spawned, stats.failed, frame)
        PublishState("running", stats.spawned)

        Spring.Echo(string.format("%s spawn frame=%d spawned=%d failed=%d planned=%d",
            LOG_TAG, frame, stats.spawned, stats.failed, stats.planned))
    end

    function gadget:GameFrame(frame)
        if not config or stats.finished then
            return
        end

        if stats.ordersFrame == nil and frame >= stats.startFrame + 2 then
            stats.ordersFrame = frame
            IssueOrders(GetTeams())
            SendToUnsynced("bench_orders", frame, #spawnedUnits)
            Spring.Echo(string.format("%s orders issued frame=%d count=%d action=%s",
                LOG_TAG, frame, #spawnedUnits, config.action))
        end

        if frame % STATUS_FRAMES == 0 then
            local alive = CountAlive()
            PublishState("running", alive)
            Spring.Echo(string.format("%s status frame=%d alive=%d spawned=%d failed=%d",
                LOG_TAG, frame, alive, stats.spawned, stats.failed))
        end

        if frame >= stats.startFrame + stats.durationFrames then
            local alive = CountAlive()
            local elapsed = frame - stats.startFrame
            stats.finished = true
            PublishState("finished", alive)
            Spring.Echo(string.format(
                "%s finished frame=%d elapsed_frames=%d clamped_fps=%.1f alive=%d spawned=%d failed=%d",
                LOG_TAG, frame, elapsed, elapsed / (config.durationFrames / 30),
                alive, stats.spawned, stats.failed))
            SendToUnsynced("bench_end", alive, elapsed, stats.spawned, stats.failed)
        end
    end

    function gadget:Shutdown()
        Spring.Echo(LOG_TAG, "synced gadget shutdown")
    end
    ```

??? example "`LuaRules/Gadgets/benchmark_unsynced.lua`"

    ```lua
    -- Unsynced-гаджет нагрузочного теста.
    -- Принимает события synced-гаджета через RecvFromSynced, измеряет реальное
    -- время через Spring.GetTimer/Spring.DiffTimers, логирует FPS/кадры в
    -- infolog/stdout и (при доступности io) дописывает CSV-строку в
    -- benchmark_results.csv в write-dir/рабочем каталоге.
    -- Функции Spring.GetTimer/DiffTimers недоступны в synced LuaRules, поэтому
    -- замеры реального времени вынесены сюда.

    function gadget:GetInfo()
        return {
            name = "Benchmark (Unsynced)",
            desc = "Wall-clock таймеры, FPS-лог и CSV для нагрузочного теста.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    if gadgetHandler:IsSyncedCode() then
        return false
    end

    local LOG_TAG = "[benchmark]"
    local LOG_INTERVAL_FRAMES = 60
    local CSV_FILE = "benchmark_results.csv"

    local run = {
        active = false,
        finished = false,
        startTimer = nil,
        spawnTimer = nil,
        startFrame = 0,
        lastLogFrame = -1,
        config = {},
        spawned = 0,
        failed = 0,
    }

    local function AppendCsv(line)
        local ok, result = pcall(function()
            local f = io.open(CSV_FILE, "a")
            if not f then
                return false
            end
            f:write(line .. "\n")
            f:close()
            return true
        end)
        return ok and result
    end

    local function ElapsedMs(startTimer)
        if not startTimer then
            return 0
        end
        local now = Spring.GetTimer()
        if not now then
            return 0
        end
        return Spring.DiffTimers(now, startTimer, true) or 0
    end

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "unsynced benchmark logger initialized")
    end

    function gadget:RecvFromSynced(magic, ...)
        if magic == "bench_start" then
            local planned, duration, unitName, action, frame = ...
            run.active = true
            run.finished = false
            run.startFrame = tonumber(frame) or (Spring.GetGameFrame() or 0)
            run.startTimer = Spring.GetTimer()
            run.spawnTimer = nil
            run.spawned = 0
            run.failed = 0
            run.lastLogFrame = run.startFrame
            run.config = {
                planned = tonumber(planned) or 0,
                duration = tonumber(duration) or 0,
                unitName = tostring(unitName or "?"),
                action = tostring(action or "?"),
            }
            Spring.Echo(string.format(
                "%s unsynced start frame=%d planned=%d duration_s=%.0f unit=%s action=%s",
                LOG_TAG, run.startFrame, run.config.planned, run.config.duration,
                run.config.unitName, run.config.action))
            return true
        elseif magic == "bench_spawned" then
            local spawned, failed, frame = ...
            run.spawned = tonumber(spawned) or 0
            run.failed = tonumber(failed) or 0
            local spawnMs = ElapsedMs(run.startTimer)
            Spring.Echo(string.format(
                "%s spawn_done frame=%s spawned=%d failed=%d wall_ms=%.1f",
                LOG_TAG, tostring(frame), run.spawned, run.failed, spawnMs))
            return true
        elseif magic == "bench_orders" then
            local frame, count = ...
            Spring.Echo(string.format("%s orders_sent frame=%s count=%s wall_ms=%.1f",
                LOG_TAG, tostring(frame), tostring(count), ElapsedMs(run.startTimer)))
            return true
        elseif magic == "bench_end" then
            local alive, elapsedFrames, spawned, failed = ...
            local elapsedMs = ElapsedMs(run.startTimer)
            local wallSeconds = math.max(0.001, elapsedMs / 1000)
            local simFps = (tonumber(elapsedFrames) or 0) / wallSeconds
            local engineFps = Spring.GetFPS() or 0
            run.active = false
            run.finished = true

            local summary = string.format(
                "%s summary planned=%d spawned=%d failed=%d alive=%d elapsed_frames=%d wall_ms=%.1f avg_sim_fps=%.1f engine_fps=%d",
                LOG_TAG, run.config.planned or 0, tonumber(spawned) or run.spawned,
                tonumber(failed) or run.failed, tonumber(alive) or 0,
                tonumber(elapsedFrames) or 0, elapsedMs, simFps, engineFps)
            Spring.Echo(summary)
            Spring.Log(LOG_TAG, LOG.INFO, summary)

            local csvLine = string.format(
                "%.3f,%d,%d,%d,%d,%d,%.1f,%.2f,%d,%s,%s,%s",
                os.time(), run.config.planned or 0, tonumber(spawned) or 0,
                tonumber(failed) or 0, tonumber(alive) or 0,
                tonumber(elapsedFrames) or 0, elapsedMs, simFps, engineFps,
                run.config.unitName or "?", run.config.action or "?",
                tostring(Game and Game.mapName or "?"))
            local wrote = AppendCsv(csvLine)
            if wrote then
                Spring.Echo(LOG_TAG, "CSV строка добавлена в", CSV_FILE)
            else
                Spring.Echo(LOG_TAG, "CSV не записан (io недоступен); итог есть в infolog/stdout")
            end
            return true
        end
        return false
    end

    function gadget:Update()
        if not run.active or run.finished then
            return
        end
        local frame = Spring.GetGameFrame() or 0
        if frame == run.lastLogFrame or frame % LOG_INTERVAL_FRAMES ~= 0 then
            return
        end
        run.lastLogFrame = frame
        local elapsedMs = ElapsedMs(run.startTimer)
        local wallSeconds = math.max(0.001, elapsedMs / 1000)
        local fps = Spring.GetFPS() or 0
        local elapsedFrames = frame - run.startFrame
        Spring.Echo(string.format(
            "%s progress frame=%d elapsed_frames=%d wall_ms=%.1f engine_fps=%d avg_sim_fps=%.1f",
            LOG_TAG, frame, elapsedFrames, elapsedMs, fps, elapsedFrames / wallSeconds))
    end

    function gadget:Shutdown()
        Spring.Echo(LOG_TAG, "unsynced benchmark logger shutdown")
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

??? example "`gamedata/unitdefs.lua`"

    ```lua
    -- Тестовый юнит нагрузочного стенда. Бенчмарк-гаджет создаёт его сам через
    -- Spring.CreateUnit, поэтому sidedata/startUnit для него не используется.
    local unitDefs = {
        bench_unit = {
            name = "Benchmark Unit",
            description = "Мобильный юнит с лёгким лазером для нагрузочного теста.",
            objectname = "bench_unit.s3o",
            script = "none.lua",
            health = 500,
            metalcost = 50,
            energycost = 50,
            buildtime = 60,
            canmove = true,
            speed = 90,
            turnrate = 850,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = { { name = "bench_laser" } },
            sightdistance = 420,
            collisionvolumescales = "26 18 32",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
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

        bench_laser = {
            weapontype = "LaserCannon",
            name = "Benchmark Laser",
            range = 320,
            reloadtime = 1.2,
            weaponvelocity = 850,
            duration = 0.03,
            damage = { default = 20 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[1.0 0.35 0.25]],
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    local modinfo = {
        name        = "Benchmark Suite",
        shortname   = "BENCH",
        game        = "Benchmark Suite",
        shortgame   = "BENCH",
        description = "Воспроизводимый нагрузочный тест: спавн N юнитов, приказы, замер frame/FPS/времени и лог.",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/benchmark_synced.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/LuaRules/Gadgets/benchmark_synced.lua)
    - [`LuaRules/Gadgets/benchmark_unsynced.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/LuaRules/Gadgets/benchmark_unsynced.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/LuaRules/main.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/gamedata/movedefs.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/modinfo.lua)
    - [`objects3d/bench_unit.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/objects3d/bench_unit.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/pack.sh)
    - [`start-script.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/start-script.txt)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/tools/generate_assets.py)
    - [`unittextures/bench_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/unittextures/bench_unit.tga)

<div class="lesson-nav" markdown>

[← 24-multiplayer-match — многопользовательский матч и проверка детерминизма](24-multiplayer-match.md){ .md-button }

[Далее: 26-minimal-rts — минимальная RTS с двумя фракциями →](26-minimal-rts.md){ .md-button .md-button--primary .lesson-next }

</div>
