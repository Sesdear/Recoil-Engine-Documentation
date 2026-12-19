# Сценарий: коллизии и скученность (`collisions`)

**Назначение:** измерить стоимость коллизий, avoidance, `QuadField` и
обработки столкновений при большом числе близко расположенных юнитов.

**Статус:** шаблон; запусков не было (`PARTIAL`).

## Что проверяется

- Нагрузка в dense-толпе: `GroundMoveType::HandleUnitCollisions`,
  `HandleStaticObjectCollision`, `UpdateCollisionDetections`,
  `UnitTrapCheckSystem`.
- Влияние `movement.unitQuadPositionUpdateRate`,
  `groundUnitCollisionAvoidanceUpdateRate`, `quadFieldQuadSizeInElmos`.
- Влияние `allowUnitCollisionOverlap`, `allowPushingEnemyUnits`,
  `allowSepAxisCollisionTest` и `maxCollisionPushMultiplier` (меняют и
  симуляцию, и нагрузку).

## Параметры

| Параметр | Рекомендуемые серии | Комментарий |
|---|---|---|
| `bench_unit` | юнит с заметным footprint и обычным movedef | коллизии зависят от размеров |
| `bench_count` | 100 / 300 / 800 | плотность на ограниченной площади |
| `bench_order` | `move` или `none` | для скученности можно создать издалека и свести в точку |
| `bench_spacing` | 8–16 эльмов | высокая плотность; риск мгновенного переполнения |
| `movement.unitQuadPositionUpdateRate` | 3 (default), 1, 6 | clamp 1–15 |
| `movement.groundUnitCollisionAvoidanceUpdateRate` | 3 (default), 1, 6 | clamp 1–15 |
| `system.quadFieldQuadSizeInElmos` | 128 (default), 64, 256 | степень двойки, clamp 8–1024 |
| `movement.allowUnitCollisionOverlap` | true/false | меняет физику и нагрузку |
| Карта | узкий проход/мост или открытая площадка | два разных профиля |

Значения по умолчанию/границы: [`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L392-L413).

## Как запускать

- Стандартный runner с `--order move` и маленьким `--spacing` даёт скученность
  при движении; для чистой толпы можно выдать один общий MOVE в центр/узкий
  проход через адаптированный гаджет.
- Проверьте, что юниты действительно сталкиваются (логируйте среднюю скорость /
  число столкновений через доступные Lua-API, например
  `Spring.GetUnitVelocity`/`Spring.GetUnitMoveTypeData`; сверяйте сигнатуры в
  [../../docs/lua-api/index.md](../../docs/lua-api/index.md)).

## Что измерять

| Метрика | Инструмент |
|---|---|
| Sim frame time и пики | `benchmark_results.csv`, `/debug` `Sim` |
| `Sim::Unit::Update`, `ECS::UnitTrapCheckSystem::Update`, `GroundMoveType` | `/debug`, Tracy |
| Число активных юнитов/столкновений (если логируется) | Lua-лог |
| RAM/CPU | внешний монитор |

## Как фиксировать

- Одинаковая геометрия карты и стартовые позиции; `FixedRNGSeed`.
- Изменения `modrules.movement.*` — отдельные конфигурации; они меняют
  симуляцию/реплеи.
- Заполняйте [../RESULTS_TEMPLATE.md](../RESULTS_TEMPLATE.md).

## Ограничения

- Сильная зависимость от формы юнитов, `movedef`, yardmap, рельефа и ширины
  прохода; результаты не универсальны.
- Слишком большое `bench_count` при малом `spacing` может привести к
  переполнению/отказу создания или сильному застреванию — это не обязательно
  проблема движка, а следствие сценария.

## Связанные разделы

- [moving-units.md](moving-units.md), [mass-pathfinding.md](mass-pathfinding.md)
- [../../docs/performance/level5-engine-source.md](../../docs/performance/level5-engine-source.md)
- [../../docs/performance/level3-engine-settings.md](../../docs/performance/level3-engine-settings.md)
