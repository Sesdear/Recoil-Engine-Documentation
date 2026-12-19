<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 25-benchmark-project — воспроизводимый нагрузочный тест

**Каталог проекта:** [`examples/projects/25-benchmark-project/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/25-benchmark-project/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`benchmark_synced.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/LuaRules/Gadgets/benchmark_synced.lua), [`benchmark_unsynced.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/LuaRules/Gadgets/benchmark_unsynced.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/LuaRules/main.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/README.md), [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/assets.json), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/gamedata/movedefs.lua), [`unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/gamedata/unitdefs.lua), [`weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/gamedata/weapondefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/modinfo.lua), [`bench_unit.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/objects3d/bench_unit.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/pack.sh), [`start-script.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/start-script.txt), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/tools/generate_assets.py), [`bench_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/25-benchmark-project/unittextures/bench_unit.tga)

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

<div class="lesson-nav" markdown>

[← 24-multiplayer-match — многопользовательский матч и проверка детерминизма](24-multiplayer-match.md){ .md-button }

[Далее: 26-minimal-rts — минимальная RTS с двумя фракциями →](26-minimal-rts.md){ .md-button .md-button--primary .lesson-next }

</div>
