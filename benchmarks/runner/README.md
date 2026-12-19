# Runner бенчмарков: заготовки и адаптация

> **Статус:** шаблоны. `benchmark_gadget.lua` проверяется `luac -p`,
> `run_benchmark.sh` — `bash -n` и `--dry-run`. Сквозной запуск на реальной
> игре/карте **не выполнялся** (в окружении нет игровых архивов и карт).
> Не считайте результаты полученными, пока не выполните запуск и не проверите
> `infolog.txt`/`benchmark_results.csv`.

## Файлы

| Файл | Назначение |
|---|---|
| `start_script_template.txt` | TDF start script с плейсхолдерами `@GAME@`, `@MAP@`, `@UNIT@` и др. |
| `gadgets/benchmark_gadget.lua` | Гаджет: synced-часть создаёт юниты через `Spring.CreateUnit`, отдаёт `CMD.MOVE` пакетно; unsynced-часть меряет `Spring.GetTimerMicros`/`Spring.DiffTimers`, пишет `benchmark_results.csv` через `io.open` и summary в `infolog` через `Spring.Log`. |
| `run_benchmark.sh` | Генерирует start script, запускает `spring-headless` с `--isolation`/`--write-dir`, сохраняет логи. |

## Установка гаджета в тестовую игру

Движок загружает `LuaRules/main.lua`; в большинстве игр это загрузчик
`LuaGadgets/gadgets.lua`, который сканирует `LuaRules/Gadgets/*.lua` в VFS
([`gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L143-L166)).
Сделайте **копию** игры и добавьте гаджет:

```bash
# Пример для распакованной .sdd-директории (не меняйте оригинал):
cp -a /path/to/data/games/MyTestGame.sdd /tmp/opencode/MyTestGame.sdd
mkdir -p /tmp/opencode/MyTestGame.sdd/LuaRules/Gadgets
cp benchmarks/runner/gadgets/benchmark_gadget.lua \
   /tmp/opencode/MyTestGame.sdd/LuaRules/Gadgets/benchmark_gadget.lua
```

Если игра использует собственный `LuaRules/main.lua` без `LuaRules/Gadgets/`,
подключите гаджет вручную или используйте минимальную тестовую игру с
basecontent-загрузчиком. Для `.sd7`/`.sdz` распакуйте архив, добавьте файл и
перепакуйте **не-солидным** 7z/zip (см. [../../docs/tools/game-archives.md](../../docs/tools/game-archives.md)).

## Подготовка данных

`--isolation-dir` ожидает каталог данных, внутри которого движок сканирует
подкаталоги `base`, `maps`, `games`, `packages`
([`DataDirLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L590-L596)).
Можно использовать штатный каталог с установленным движком (где уже есть
`base/`), либо собрать отдельный:

```text
/tmp/opencode/bench-data/
├── base/          # basecontent.sdz, maphelper.sdz, bitmaps.sdz, cursors.sdz
├── games/         # MyTestGame.sdz или MyTestGame.sdd
└── maps/          # MyTestMap.sdz
```

## Запуск

```bash
chmod +x benchmarks/runner/run_benchmark.sh
benchmarks/runner/run_benchmark.sh \
  --engine /path/to/spring-headless \
  --data-dir /tmp/opencode/bench-data \
  --game "MyTestGame v1.0" \
  --map "MyTestMap" \
  --unit "my_light_tank" \
  --count 100 \
  --warmup 90 \
  --frames 300 \
  --order move \
  --out-dir /tmp/opencode/bench-out \
  --timeout 300
```

Сначала можно выполнить `--dry-run` — скрипт только сгенерирует
`startscript.txt` и напечатает команду, не запуская движок.

Для запуска с рендерингом используйте обычный `spring` с
`--background-window` (и добавьте этот флаг в `CMD` скрипта или задайте
обёртку); `--background-window` не входит в текущий список аргументов
`run_benchmark.sh` и добавляется при адаптации.

## Что делает гаджет

Synced-часть (`SendToUnsynced ~= nil`):

- читает modoptions `bench_unit`, `bench_count`, `bench_warmup`, `bench_frames`,
  `bench_order`, `bench_spacing`, `bench_retarget`, `bench_team`, `bench_quit`;
- на 5-м кадре создаёт `bench_count` юнитов сеткой в центре карты:
  `Spring.CreateUnit(unitName, x, y, z, 0, team, false, false)`, где `y` —
  `Spring.GetGroundHeight(x, z)`; `flattenGround=false`, чтобы не менять карту;
- после `bench_warmup` кадров шлёт `SendToUnsynced("bench_start", frame,
  createdCount)`;
- в режиме `bench_order=move` периодически (каждые `bench_retarget` кадров)
  отдаёт `Spring.GiveOrderToUnitArray(unitIDs, CMD.MOVE, {x, y, z}, {})` в
  противоположные края карты; при слишком большом пакете приказ вернёт
  `false` (ограничение 8192 байт, PR 3769), и гаджет залогирует warning;
- по истечении `bench_frames` шлёт `SendToUnsynced("bench_stop", frame)`.

Unsynced-часть (`LuaRules/draw.lua`-окружение, тот же файл под другим
`lua_State`):

- открывает `benchmark_results.csv` в writable data-dir (`io.open` доступен
  unsynced LuaRules с 2026.07; если `io` отсутствует, пишет только в infolog);
- в `gadget:GameFrame` и `gadget:Update(dt)` считает интервалы через
  `Spring.GetTimerMicros()` + `Spring.DiffTimers(now, before, true, true)`;
- по `gadget:RecvFromSynced("bench_start"/"bench_stop")` запускает/останавливает
  замер, пишет CSV (`metric,value` + по-кадровые `sim_delta_ms`,
  `update_delta_ms`) и строку `RESULT ...` в `infolog.txt` через
  `Spring.Log("Benchmark", LOG.NOTICE, ...)`;
- при `bench_quit=1` вызывает `Spring.SendCommands("quitforce")`.

## Ограничения и честные оговорки

- **Не проверено в движке**: невозможно гарантировать, что конкретная игра
  использует `LuaRules/Gadgets/`, что callin `Update`/`GameFrame` вызывается в
  unsynced LuaRules ожидаемым образом и что выбранный `UnitDef` существует и
  помещается на карте. Проверяйте `infolog.txt` (`Loaded SYNCED gadget`,
  `Loaded UNSYNCED gadget`, `[Benchmark] ...`) и `benchmark_results.csv`.
- Замеры в Lua добавляют накладные расходы (таймеры и обработчики на каждом
  кадре); для точных замеров используйте `/debug`/`GetProfilerTimeRecord` и
  Tracy-сборку (см. [../../docs/performance/profiling.md](../../docs/performance/profiling.md)).
- `spring-headless` не измеряет рендер; `spring-dedicated` не симулирует игру.
- Гаджет не меняет и не обещает поведение конкретных игр; это синтетическая
  нагрузка.
- `bench_quit=1` завершает игру командой `/quitforce`; если команда/условия не
  сработают, используйте `--timeout`.

## Связанные разделы

- [../README.md](../README.md), [../RESULTS_TEMPLATE.md](../RESULTS_TEMPLATE.md)
- Сценарии: [../scenarios/static-units.md](../scenarios/static-units.md) и др.
- [../../docs/configuration/start-scripts.md](../../docs/configuration/start-scripts.md)
- [../../docs/performance/level2-lua.md](../../docs/performance/level2-lua.md)
