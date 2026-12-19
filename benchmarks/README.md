# Бенчмарки Recoil Engine

Набор методик, сценариев и шаблонов для воспроизводимого тестирования
производительности Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).

> **ВАЖНО: реальные результаты не получены.**
> На момент подготовки этого набора в окружении был только официальный
> бинарник движка 2026.11.11 и базовый контент (`base/`); игровые архивы и
> карты отсутствуют. Ни один сценарий не запускался в движке, никакие значения
> FPS, времени кадра, RAM/VRAM или Lua-метрик не измерялись. Всё, что есть в
> `benchmarks/`, — это методика, шаблоны и заготовки скриптов/гаджета.
> Скрипты проверены статически (`bash -n`, `luac -p`), но не проверены
> сквозным запуском с реальной игрой и картой.

## Требования к запуску

- Официальный бинарник 2026.11.11 (`spring`, `spring-headless` или
  `spring-dedicated`) и одинаковый движок на всех сравниваемых запусках.
- Игровой архив (`.sd7`/`.sdz`/`.sdd`) с:
  - корректным `modinfo.lua`;
  - `LuaRules/main.lua` (обычно загрузчик basecontent `LuaGadgets/gadgets.lua`);
  - хотя бы одним `UnitDef`, имя которого передаётся в `bench_unit`
    (см. [`runner/gadgets/benchmark_gadget.lua`](runner/gadgets/benchmark_gadget.lua)).
- Карта (`.sd7`/`.sdz`) с корректным `mapinfo.lua` и достаточным местом для
  расстановки юнитов.
- Для `spring-headless`: рендера нет, измеряется только симуляция и Lua;
  интерактивное меню недоступно — нужен start script, save или demo
  ([`headless-and-dedicated.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/headless-and-dedicated.md)).
- Для `spring-dedicated`: dedicated **не симулирует игру** и только
  пересылает сетевые пакеты; он не подходит для замера sim-производительности
  (см. ту же статью).
- Для unattended-запуска с рендерингом используйте `--background-window`
  (окно без фокуса, не сворачивается/не разворачивается, не уходит в
  fullscreen; проверяется через `Spring.IsBackgroundWindow()`,
  [`changelog-2026-07.markdown` / PR 3708](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/pr-changelogs/3708.md)).
- Для Tracy-профилей — сборка с `TRACY_ENABLE=ON` (см.
  [../docs/performance/profiling.md](../docs/performance/profiling.md)).

## Структура

```text
benchmarks/
├── README.md                 — эта страница
├── RESULTS_TEMPLATE.md       — шаблон протокола измерений
├── scenarios/                — описания сценариев и параметров
│   ├── static-units.md
│   ├── moving-units.md
│   ├── mass-pathfinding.md
│   ├── collisions.md
│   ├── projectiles.md
│   ├── lua-events.md
│   ├── large-map.md
│   ├── complex-models.md
│   ├── heavy-ui.md
│   └── multiplayer.md
└── runner/
    ├── README.md             — как адаптировать и запустить
    ├── run_benchmark.sh      — шаблон запуска (headless)
    ├── start_script_template.txt
    └── gadgets/benchmark_gadget.lua
```

## Как адаптировать runner к своей игре

1. Сделайте **копию** тестового игрового архива или `.sdd`-директории (оригинал
   не изменяйте).
2. Добавьте файл `runner/gadgets/benchmark_gadget.lua` в архив как
   `LuaRules/Gadgets/benchmark_gadget.lua` (если игра использует стандартный
   `LuaGadgets/gadgets.lua`, он сам загрузит все `*.lua` из `LuaRules/Gadgets/`
   — см. [`gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145-L185)).
   Если игра использует собственный загрузчик `LuaRules/main.lua`, подключите
   файл из него или используйте минимальный тестовый мод.
3. Убедитесь, что в игре есть подходящий юнит (например, простой юнит без
   оружия для `static-units`); его имя передаётся в `bench_unit`.
4. Создайте каталог данных с `games/`, `maps/`, `base/` (как в
   `--isolation-dir`) или используйте штатные data-dir'ы. Не смешивайте
   посторонние архивы: движок сканирует `games/`, `maps/`, `packages/`, `base/`
   в каждом data-dir ([`DataDirLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L590-L596)).
5. Запустите `runner/run_benchmark.sh` (см. `runner/README.md`).

## Методика воспроизводимого тестирования

1. **Версия и сборка.** Зафиксируйте `spring --sync-version` (или `--version`),
   commit, тип сборки, наличие Tracy/ASan, флаги компилятора. Не сравнивайте
   разные сборки как одинаковые.
2. **Оборудование и ОС.** Модель CPU, число ядер/потоков, RAM, GPU, VRAM,
   драйвер, версия ОС/ядра, разрешение и частота дисплея, режим питания/охлаждения.
3. **Настройки.** Сохраните `springsettings.cfg` (или diff относительно
   дефолтов), `modrules.lua`, `[MODOPTIONS]`, `[MAPOPTIONS]`, start script.
   Используйте один и тот же `FixedRNGSeed` в `[GAME]` и отключите запись
   демо (`RecordDemo=0`) для снижения шума диска.
4. **Изоляция.** Запускайте с `--isolation --isolation-dir <data>` и
   `--write-dir <out>` (см. [../docs/configuration/springsettings.md](../docs/configuration/springsettings.md)),
   чтобы отделить данные и результаты.
5. **Прогрев.** Дайте игре загрузиться и прогреться; измеряйте окно после
   `bench_warmup` sim frames.
6. **Несколько прогонов.** Минимум 3–5 запусков на конфигурацию; фиксируйте
   медиану, min/max или p95. Не отбрасывайте «неудобные» прогоны без причины.
7. **Не смешивайте метрики.**
   - Симуляция: время `SimFrame` (CPU), `Sim`/`Sim::*` таймеры, sim FPS.
   - Рендер: draw frame time/FPS, GPU-зоны, `Draw` таймеры.
   - Lua: `Lua::Callins::Synced/Unsynced`, `Lua::CollectGarbage::*`,
     `Spring.GetLuaMemUsage()`.
   - Ресурсы: RAM/VRAM, нагрузка CPU/GPU (внешние инструменты).
   - Сеть: пропускная способность/задержка/догон (для multiplayer-сценария).
8. **Сырые данные.** Сохраняйте `infolog.txt`, `stdout.log`,
   `benchmark_results.csv`, при необходимости Tracy-трассу и вывод внешних
   мониторов. Заполняйте [RESULTS_TEMPLATE.md](RESULTS_TEMPLATE.md).

## Запуск через runner (статус: шаблон)

```bash
# Сначала проверьте, что без --dry-run ничего не запустится, если нет данных:
./runner/run_benchmark.sh \
  --engine /path/to/spring-headless \
  --data-dir /path/to/data-with-games-maps-base \
  --game "MyTestGame v1.0" \
  --map "MyTestMap" \
  --unit "my_light_tank" \
  --count 100 \
  --warmup 90 \
  --frames 300 \
  --order move \
  --out-dir /tmp/recoil-bench-out
```

Скрипт генерирует `startscript.txt` из шаблона, запускает движок и складывает
логи/CSV в `--out-dir`. Подробности и ограничения — в
[`runner/README.md`](runner/README.md).

## Что уже подтверждено, а что нет

| Пункт | Статус |
|---|---|
| Флаги `spring`/`spring-headless`/`spring-dedicated` | `VERIFIED_RUNTIME` (снимок `inventory/runtime/help.txt`) |
| Отсутствие флагов `--benchmark`/`--benchmarkstart` в 2026.11.11 | `VERIFIED_RUNTIME` (`--help`) |
| Синтаксис Lua-гаджета и shell-скрипта | проверяется статически (`luac -p`, `bash -n`) в рамках поставки; в движке не запускалось |
| Заявление «работает на игре X» | `UNVERIFIED` — требует вашей игры/карты |
| Числа производительности | отсутствуют (не измерялись) |
| `--list-ceg-classes` в 2026.11.11 | `VERIFIED_RUNTIME`: segfault (дефект; не использовать) |

## Связанные разделы

- [../docs/performance/index.md](../docs/performance/index.md)
- [../docs/performance/profiling.md](../docs/performance/profiling.md)
- [../docs/file-formats/archives.md](../docs/file-formats/archives.md)
- [../docs/configuration/start-scripts.md](../docs/configuration/start-scripts.md)
