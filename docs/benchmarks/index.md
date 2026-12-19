# Бенчмарки и масштабирование

Набор методик, сценариев и заготовок для воспроизводимого тестирования
производительности Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Исходные файлы находятся в
каталоге [`benchmarks/`](https://github.com/Sesdear/Recoil-Engine-Documentation-/tree/main/benchmarks).

> **Статус:** реальные числовые результаты **не получены**. В окружении
> подготовки отсутствуют полноценные игровые архивы и карты; сценарии не
> запускались в движке. Предоставлены методика, шаблон протокола, shell-скрипт
> и Lua-гаджет, проверенные статически (`bash -n`, `luac -p`). Не используйте
> этот раздел как источник чисел FPS/RAM/VRAM без собственных измерений.

## Что измерять и как фиксировать условия

1. **Версия и сборка:** `spring --version`, `spring --sync-version`, commit,
   тип сборки, `TRACY_ENABLE`, флаги компилятора.
2. **Оборудование и ОС:** CPU (ядра/потоки/частота), RAM, GPU/VRAM, драйвер,
   ОС/ядро, разрешение, режим питания.
3. **Настройки:** `springsettings.cfg`, `modrules.lua`, `[MODOPTIONS]`,
   `[MAPOPTIONS]`, start script, `FixedRNGSeed`, `RecordDemo=0`.
4. **Изоляция данных:** `--isolation --isolation-dir <data>` и
   `--write-dir <out>`; см. [Конфигурация](../configuration/springsettings.md).
5. **Метрики:** frame time/FPS (рендер), sim frame time (CPU), `Sim::*`/`Draw`
   таймеры, Lua call-in/GC (`Spring.GetLuaMemUsage`, Tracy), pathfinding,
   RAM/VRAM, сетевой трафик. Для `spring-headless` доступна только
   симуляция/Lua; `spring-dedicated` не симулирует игру.
6. **Повторяемость:** прогрев, минимум 3–5 прогонов, медиана/min/max,
   сохранение сырых логов и заполнение протокола.

## Сценарии

| Сценарий | Что варьируется | Файл |
|---|---|---|
| Статичные юниты | число юнитов, тип UnitDef, плотность | [`scenarios/static-units.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/scenarios/static-units.md) |
| Движущиеся юниты | число, приказы `MOVE`, частота перенацеливания | [`scenarios/moving-units.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/scenarios/moving-units.md) |
| Массовый pathfinding | число юнитов, размер карты, препятствия | [`scenarios/mass-pathfinding.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/scenarios/mass-pathfinding.md) |
| Коллизии | плотность, типы юнитов, столкновения | [`scenarios/collisions.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/scenarios/collisions.md) |
| Снаряды | число выстрелов/снарядов, WeaponDef | [`scenarios/projectiles.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/scenarios/projectiles.md) |
| Lua-события | число call-in'ов/виджетов/гаджетов | [`scenarios/lua-events.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/scenarios/lua-events.md) |
| Большие карты | размер карты, рельеф, pathfinding/рендер | [`scenarios/large-map.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/scenarios/large-map.md) |
| Сложные модели | число pieces, вершины, LOD/материалы | [`scenarios/complex-models.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/scenarios/complex-models.md) |
| Тяжёлый UI | число виджетов, RmlUi/OpenGL-отрисовка | [`scenarios/heavy-ui.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/scenarios/heavy-ui.md) |
| Multiplayer | число игроков/команд, трафик, sync | [`scenarios/multiplayer.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/scenarios/multiplayer.md) |

## Runner и протокол

- [`runner/README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/runner/README.md) — как
  подключить гаджет `benchmark_gadget.lua` к тестовой игре и запустить
  `run_benchmark.sh` (шаблон старт-скрипта + headless-запуск).
- [`RESULTS_TEMPLATE.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/benchmarks/RESULTS_TEMPLATE.md) — шаблон
  протокола: идентификация прогона, железо, настройки, сырые файлы, метрики.
- [Практический проект 25: Benchmark-проект](../projects/25-benchmark-project.md) — пример игры с нагрузочным гаджетом.

## Ограничения измерений

- Замеры через Lua-гаджет добавляют накладные расходы на каждом кадре; для
  точной диагностики используйте Tracy (`TRACY_ENABLE=ON`) и встроенные
  профайлеры: [Производительность → Профилирование](../performance/profiling.md).
- `spring-headless` не выполняет рендеринг; для unattended-запуска с
  графикой используйте `spring --background-window`.
- Не сравнивайте разные сборки/версии движка и разные наборы контента как
  эквивалентные условия.
- Результаты без сырых логов, конфигурации и описания железа считаются
  `UNVERIFIED`.

## Связанные разделы

- [Производительность и оптимизация](../performance/index.md)
- [Узкие места](../performance/bottlenecks.md)
- [Уровни оптимизации](../performance/level1-content.md)
- [Профилирование](../performance/profiling.md)
- [Start scripts](../configuration/start-scripts.md)
- [Файловые форматы → архивы](../file-formats/archives.md)
