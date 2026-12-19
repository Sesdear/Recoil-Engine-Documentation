# Сценарий: снаряды и эффекты (`projectiles`)

**Назначение:** измерить нагрузку от большого числа снарядов, попаданий,
взрывов, CEG/частиц и декалей — как в симуляции, так и в рендере.

**Статус:** шаблон; запусков не было (`PARTIAL`).

## Что проверяется

- Стоимость `projectileHandler.Update()`, `interceptHandler.Update(false)` и
  самих снарядов в `SimFrame`.
- Ограничение `MaxParticles` (default 10000) и лимит
  `MAX_PROJECTILES = 128000`.
- Стоимость отрисовки частиц/эффектов: `ProjectileDrawThreadedFill` (default
  true) и `ProjectileDrawReuseWaterPasses` (default true).
- Влияние `cegTag`/CEG-классов, `smokePeriod`, `animParams*` на визуальную
  нагрузку.

## Параметры

| Параметр | Рекомендуемые серии | Комментарий |
|---|---|---|
| `bench_unit` | юнит с оружием, стреляющий по цели/по площади | нужны реальные выстрелы |
| Цели/враги | неподвижные юниты или AIM-цель | обеспечить постоянный огонь |
| `bench_count` | 20 / 100 / 500 стрелков | число снарядов зависит от оружия |
| `MaxParticles` | 10000 (default), 1000, 30000 | config, влияет на рендер |
| `ProjectileDrawThreadedFill` | true/false | config (safemode 0) |
| `ProjectileDrawReuseWaterPasses` | true/false | config |
| `Water` / `Shadows` / `GroundDecals` | фиксированные значения | влияние на рендер |
| `DisableMapDamage` | 1 | исключить деформацию карты (или 0 для теста) |

См. [`ProjectileHandler.cpp:49`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L49),
[`GlobalConstants.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L106-L119),
[`ProjectileDrawer.cpp:50-51`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Particles/ProjectileDrawer.cpp#L50-L51).

## Как запускать

- Для сценария с реальным оружием нужен игровой AI/скрипт, отдающий приказы
  `CMD.ATTACK`/`CMD.FIRE_AT`; стандартный `benchmark_gadget.lua` поддерживает
  только создание и `CMD.MOVE`, поэтому адаптируйте гаджет под вашу игру
  (например, создайте две команды юнитов и выдайте `CMD.ATTACK`/`CMD.GUARD`
  через `Spring.GiveOrderToUnitArray`, или используйте встроенный AI).
- Для синтетического «много снарядов» можно спавнить снаряды Lua-API
  (`Spring.SpawnProjectile` — проверьте сигнатуру в
  [../../docs/lua-api/index.md](../../docs/lua-api/index.md)); это меняет
  симуляцию и должно быть одинаковым у всех клиентов, для бенчмарка
  single-player допустимо.
- Отдельно делайте headless-серию (sim) и оконную (render/GPU).

## Что измерять

| Метрика | Инструмент |
|---|---|
| Sim frame time, `Sim::Projectile::*`, `Sim::Weapon::*` | `/debug`, Tracy, `benchmark_results.csv` |
| Draw frame time, GPU-зоны частиц/эффектов | Tracy GPU zones, внешний монитор |
| Число частиц/декалей (если доступно через Lua) | Lua-лог/`Spring.Get*` |
| RAM/VRAM | внешний монитор, Tracy VRAM plots |

## Как фиксировать

- Одинаковые defs оружия, цели, карта, настройки качества и `MaxParticles`.
- Одинаковое окно измерения (после выхода на стабильный темп стрельбы).
- Заполняйте [../RESULTS_TEMPLATE.md](../RESULTS_TEMPLATE.md).

## Ограничения

- Результаты зависят от типа оружия (Cannon/BeamLaser/Missile/CEG) и
  плотности эффектов; указывайте def-ы и `cegTag`.
- `MAX_PROJECTILES` — глобальный лимит; при его достижении новые снаряды могут
  не создаваться, что искажает результат.
- В headless эффекты/частицы не рендерятся, но симуляционная логика снарядов
  выполняется (сверяйте с исходниками/логами).

## Связанные разделы

- [static-units.md](static-units.md), [complex-models.md](complex-models.md)
- [../../docs/performance/level1-content.md](../../docs/performance/level1-content.md)
- [../../docs/performance/level3-engine-settings.md](../../docs/performance/level3-engine-settings.md)
- [../../docs/performance/profiling.md](../../docs/performance/profiling.md)
