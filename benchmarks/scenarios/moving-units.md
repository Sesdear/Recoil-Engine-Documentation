# Сценарий: движущиеся юниты (`moving-units`)

**Назначение:** измерить стоимость движения, коллизий, pathfinding и
обновления позиций при массовом перемещении юнитов.

**Статус:** шаблон; запусков не было (`PARTIAL`).

## Что проверяется

- Стоимость `CGroundMoveType`/`AMoveType`, `QuadField`, обновления
  физических состояний и путей при движении большой группы.
- Влияние `unitQuadPositionUpdateRate`, `groundUnitCollisionAvoidanceUpdateRate`,
  `quadFieldQuadSizeInElmos` и выбора pathfinder (`HAPFS`/`QTPFS`).
- Нагрузка на Lua при обработке `UnitMoved`/своих проверок (если включены).

## Параметры

| Параметр | Рекомендуемое значение | Зачем |
|---|---|---|
| `bench_unit` | мобильный ground-юнит с разумным `movedef` | движение/коллизии |
| `bench_count` | 100 / 300 / 1000 | масштабирование |
| `bench_order` | `move` | постоянные MOVE-приказы |
| `bench_retarget` | 150–300 кадров | возвратно-поступательное движение между краями |
| `bench_spacing` | 32–64 эльма | избежать мгновенного переполнения коллизий |
| Карта | открытая, без узких бутылочных горлышек (для базовой линии) | стабильные маршруты |
| `modrules.system.pathFinderSystem` | 0 и 1 (отдельные серии) | сравнить HAPFS/QTPFS |
| `modrules.movement.*` | дефолт или документированные изменения | влияние частоты коллизий |
| `PathingThreadCount` | отдельные серии (0 / N) | влияние потоков QTPFS |
| `LuaGaia` | фиксировано (обычно 0 для чистоты) | шум |

## Как запускать

```bash
benchmarks/runner/run_benchmark.sh \
  --engine /path/to/spring-headless \
  --data-dir /path/to/bench-data \
  --game "MyTestGame v1.0" --map "OpenTestMap" \
  --unit "my_tank" --count 300 \
  --warmup 120 --frames 600 --order move --retarget 180 \
  --out-dir /tmp/opencode/bench-moving-300
```

Гаджет выдаёт `Spring.GiveOrderToUnitArray(unitIDs, CMD.MOVE, ...)` каждые
`bench_retarget` кадров; при слишком большом пакете (> 8192 байт, PR 3769)
приказ вернёт `false` — проверьте `infolog.txt` и при необходимости разбейте
выборку/уменьшите `bench_count`.

## Что измерять

| Метрика | Инструмент |
|---|---|
| Sim frame time avg/max/p95 | `benchmark_results.csv`, `/debug` `Sim` |
| `Sim::Unit::Update`, `Sim::Unit::SlowUpdate`, `ECS::UnitTrapCheckSystem::Update` | `Spring.GetProfilerRecordNames()`, Tracy |
| `Sim::Path::*`, `ECS::*Path*System::Update`, `ThreadPool::*` | `/debug`, Tracy |
| Скорость/достижение целей | Lua-лог или `Spring.GetUnitPosition` (отдельный тест) |
| RAM/CPU, Lua GC | внешний монитор, `Spring.GetLuaMemUsage` |

## Как фиксировать

- Одинаковая карта, точки старта/цели, `FixedRNGSeed`, `modrules`, настройки.
- Серии с `pathFinderSystem=0` и `=1` — отдельными конфигурациями; помните, что
  смена pathfinder меняет симуляцию и воспроизводимость реплеев (это правило
  матча).
- Проверьте, что юниты действительно движутся (логируйте суммарное смещение
  или число достигших цели); иначе сценарий вырождается в `static-units`.
- Заполняйте [../RESULTS_TEMPLATE.md](../RESULTS_TEMPLATE.md).

## Ограничения

- Точка назначения и рельеф сильно влияют на pathfinding; результаты не
  переносятся автоматически на другие карты.
- Синтетические MOVE-приказы каждые N кадров могут создавать пики команд;
  фиксируйте `bench_retarget` и размер пакета.
- Headless-прогон не измеряет стоимость отрисовки движущихся моделей; для
  рендера используйте `--background-window`.

## Связанные разделы

- [mass-pathfinding.md](mass-pathfinding.md), [collisions.md](collisions.md),
  [static-units.md](static-units.md)
- [../../docs/performance/level3-engine-settings.md](../../docs/performance/level3-engine-settings.md)
- [../../docs/performance/level5-engine-source.md](../../docs/performance/level5-engine-source.md)
