# Сценарий: статичные юниты (`static-units`)

**Назначение:** базовый сценарий с большим числом неподвижных юнитов для
измерения стоимости симуляции (SlowUpdate, Update, оружие/коллизии в покое),
рендера моделей и UI. Не является результатом измерения.

**Статус:** шаблон; запусков не было. Параметры/API сверены по исходникам
2026.11.11 (`VERIFIED_SOURCE`), ожидания по нагрузке — `PARTIAL`.

## Что проверяется

- Масштабирование sim frame time и draw frame time от числа юнитов.
- Стоимость отрисовки моделей/иконок/миникарты при статичной сцене.
- Базовая стоимость Lua-гаджетов и GC без постоянных событий.

## Параметры

| Параметр | Рекомендуемое значение | Зачем |
|---|---|---|
| `bench_unit` | юнит без оружия/движения (например, статичная постройка или специальный тестовый юнит) | исключить оружие и pathfinding |
| `bench_count` | серия: например 100 / 500 / 1000 / 5000 | кривая масштабирования |
| `bench_order` | `none` | юниты не двигаются |
| `bench_warmup` | 90–120 кадров | прогрев GC, кэшей, отрисовки |
| `bench_frames` | 300–600 кадров | окно измерения |
| Карта | небольшая/средняя, ровная | исключить влияние рельефа/травы |
| Камера | фиксированная, обзор всех юнитов (для рендера) | сопоставимость draw-нагрузки |
| `LuaGaia` | 0 или 1 (одинаково во всех прогонах) | уменьшить шум, если карта не требует |
| `NoHelperAIs` | 1 | исключить фоновые AI-вычисления |

Для рендер-прогонов отключите/зафиксируйте: `VSync` (или наоборот, укажите
значение), разрешение, `Shadows`, `Water`, `GrassDetail`, `MSAALevel`,
`MaxParticles`, `AllowDeferred*` — одинаково для всех серий. См.
[../../docs/performance/level3-engine-settings.md](../../docs/performance/level3-engine-settings.md).

## Start script / запуск

Используйте [runner](../runner/README.md):

```bash
benchmarks/runner/run_benchmark.sh \
  --engine /path/to/spring-headless \
  --data-dir /path/to/bench-data \
  --game "MyTestGame v1.0" --map "MyTestMap" \
  --unit "my_static_unit" --count 1000 \
  --warmup 120 --frames 300 --order none \
  --out-dir /tmp/opencode/bench-static-1000
```

Для headless-серии повторяйте для разных `--count`. Для серии с рендером
запускайте `spring` с `--background-window` (адаптируйте команду runner).

## Что измерять

| Метрика | Инструмент / источник |
|---|---|
| Sim frame time (avg/max/p95), sim FPS | `benchmark_results.csv`, `/debug` `Sim`, `Spring.GetProfilerTimeRecord("Sim")` |
| Дочерние sim-таймеры (`Sim::Unit::Update`, `SlowUpdate`, `Sim::GameFrame`, Lua) | `Spring.GetProfilerRecordNames()`, Tracy |
| Draw frame time/FPS, GPU-зоны | `Update(dt)`/внешний монитор, Tracy GPU zones |
| Lua memory и GC | `Spring.GetLuaMemUsage()`, `Lua::CollectGarbage::*` |
| RAM/VRAM | внешний монитор, Tracy memory plots (`VRAM:*`) |
| Ошибки загрузки/рендера | `infolog.txt` (`LogSections=Model,Texture,VFS`) |

## Как фиксировать

- Один и тот же start script, карта, игра, checksum, `FixedRNGSeed`.
- 3–5 прогонов на каждое `bench_count`; фиксируйте медиану и разброс.
- Заполняйте [../RESULTS_TEMPLATE.md](../RESULTS_TEMPLATE.md).
- Разделяйте headless и окно с рендером: это разные метрики.

## Ограничения

- Юниты без оружия могут быть недоступны в конкретной игре — тогда используйте
  юнит с оружием и явно отметьте, что стрельба/таргетинг также влияет на
  результат (`PARTIAL`).
- Статичная сцена не выявляет проблемы pathfinding/коллизий/снарядов; см.
  [moving-units.md](moving-units.md), [collisions.md](collisions.md),
  [projectiles.md](projectiles.md).
- Игра может иметь собственные фоновые гаджеты/виджеты, влияющие на результат;
  фиксируйте набор гаджетов/виджетов и по возможности отключайте лишние.

## Связанные разделы

- [moving-units.md](moving-units.md), [complex-models.md](complex-models.md),
  [heavy-ui.md](heavy-ui.md)
- [../../docs/performance/bottlenecks.md](../../docs/performance/bottlenecks.md)
- [../../docs/performance/level1-content.md](../../docs/performance/level1-content.md)
