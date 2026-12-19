# Сценарий: большая карта (`large-map`)

**Назначение:** измерить влияние размера и наполнения карты на загрузку,
память, симуляцию (LOS/pathfinding) и рендер (тайлы, сплаты, трава, вода).

**Статус:** шаблон; запусков не было (`PARTIAL`). Формат и ограничения карт
подтверждены: [../../docs/maps/smf-format.md](../../docs/maps/smf-format.md).

## Что проверяется

- Время сканирования/загрузки карты, RAM на heightmap/map-структуры,
  VRAM на текстуры/тайлы/миникарту.
- Стоимость pathfinding и LOS на больших размерностях.
- Влияние `mapinfo.lua` (сплаты, трава, вода, `smf.*Tex`) и настроек
  `GrassDetail`, `ROAM`, `Water`, `Shadows`, `AllowDeferredMapRendering`.

## Параметры

| Параметр | Рекомендуемые серии | Комментарий |
|---|---|---|
| Карты | малая / средняя / большая (например, разные `mapx × mapy`) | фиксируйте `Game.mapX/mapY`, `Game.mapSizeX/Z` |
| `mapinfo.lua` | минимальный vs с травой/сплатами/водой | выявить вклад контента карты |
| `GrassDetail` | 0 / 7 (default) | config, headless value 0 |
| `ROAM` | 1 (default) / 0 | config |
| `Water` | 0–4 | config |
| `MaxTextureAtlasSizeX/Y` | 4096 (default) | влияет на атласы |
| Юниты | 0 / фиксированное число | отделить карту от юнитов |
| `bench_order` | `none` или `move` | для pathfinding на большой карте |

Формат SMF: `mapx/mapy` рекомендуется кратными 128; жёсткой проверки размера в
`CheckHeader` нет, но HAPFS делает assert `mapx <= 0xFFFF`/`mapy <= 0xFFFF`,
память растёт квадратично ([`docs/maps/smf-format.md`](../../docs/maps/smf-format.md),
[`HAPFS/PathManager.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L82-L85)).

## Как запускать

- Используйте runner с разными картами и одинаковым `bench_unit`/`bench_count`
  (или `bench_count` не нужен, если тестируется только загрузка — тогда
  уменьшите число юнитов/кадров).
- Для чистого теста загрузки/рендера карты создайте отдельный start script без
  активных юнитов и измеряйте время до `GameStart`/стабильного FPS.
- Для pathfinding на большой карте см. также [mass-pathfinding.md](mass-pathfinding.md).

## Что измерять

| Метрика | Инструмент |
|---|---|
| Время загрузки/сканирования | `infolog.txt` (таймеры, `MapGenerator`/`QTPFS` сообщения, `Spring.TimeCheck`) |
| RAM/VRAM после загрузки | внешний монитор, Tracy memory/VRAM plots |
| Sim frame time (LOS/pathfinding) | `benchmark_results.csv`, `/debug` `Sim` |
| Draw FPS/GPU-зоны (террейн/трава/вода) | Tracy GPU zones, внешний монитор |
| Размеры `mapx/mapy`, `Game.mapSizeX/Z` | Lua-лог |

## Как фиксировать

- Указывайте точные карты/архивы и их checksum (`--calc-checksum`), настройки
  качества и разрешение.
- Не сравнивайте карты с разным контентом (трава/сплаты/вода) как «только
  размер»; меняйте один фактор за раз.
- Заполняйте [../RESULTS_TEMPLATE.md](../RESULTS_TEMPLATE.md).

## Ограничения

- Карты могут быть загружены из `.sd7/.sdz/.sdd`; формат `.smt`/миникарты
  влияет на загрузку и память.
- Headless не измеряет GPU-рендер террейна, но измеряет LOS/pathfinding и
  потребление RAM.
- Нет встроенной «эталонной» большой карты; используйте свои тестовые карты и
  описывайте их параметры.

## Связанные разделы

- [../../docs/maps/smf-format.md](../../docs/maps/smf-format.md),
  [../../docs/maps/mapinfo.md](../../docs/maps/mapinfo.md)
- [../../docs/file-formats/maps.md](../../docs/file-formats/maps.md)
- [../../docs/performance/level1-content.md](../../docs/performance/level1-content.md)
