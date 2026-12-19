# Сценарий: массовый pathfinding (`mass-pathfinding`)

**Назначение:** оценить пропускную способность и задержки pathfinding при
большом числе одновременных/повторяющихся запросов пути.

**Статус:** шаблон; запусков не было (`PARTIAL`). Все параметры pathfinding
подтверждены по исходникам (`VERIFIED_SOURCE`).

## Что проверяется

- Стоимость HAPFS против QTPFS на большой карте с препятствиями.
- Влияние `PathingThreadCount`, `qtMaxNodesSearched`,
  `qtMaxNodesSearchedRelativeToMapOpenNodes`, `qtRefreshPathMinDist`,
  `pfRepathDelayInFrames`, `pfRepathMaxRateInFrames`, `pfUpdateRateScale`.
- Поведение при массовых запросах из Lua (`Spring.RequestPath`), юнитов и AI.
- Очередь/задержка обработки путей (системы `RequestPathInternalSystem`,
  `RequeuePathsSystem`, `SyncUpdatedPathsSystem` и др.).

## Параметры

| Параметр | Рекомендуемые серии | Комментарий |
|---|---|---|
| Карта | большая карта с препятствиями/водой | размер и рельеф влияют на граф |
| `bench_unit` | мобильный юнит с подходящим `movedef` | через `runner` |
| `bench_count` | 200 / 1000 / 3000 | следите за лимитом юнитов и пакетов приказов |
| `bench_order` | `move` | дальние переходы |
| `bench_retarget` | 300–600 | не перегружайте приказами сверх меры |
| `modrules.system.pathFinderSystem` | `0` (HAPFS) и `1` (QTPFS) | основной фактор |
| `PathingThreadCount` (config) | `0` (auto), `1`, `4` | `0` = логические ядра; safemode = 1 |
| `modrules.system.qtMaxNodesSearched` | 8192 (default), 2048, 16384 | больше — длинные пути, дороже поиск |
| `qtMaxNodesSearchedRelativeToMapOpenNodes` | 0.25 (default), 0.1, 0.5 | доля открытых узлов карты |
| `pfRepathDelayInFrames` / `pfRepathMaxRateInFrames` | 60 / 150 (default) | ограничение частоты перепутий |
| `pfUpdateRateScale` | 1.0 (default), 0.5, 2.0 | масштаб частоты обновлений/QTPFS |

Значения по умолчанию и границы: [`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L125-L148),
[`ModInfo.cpp:392-413`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L392-L413),
[`QTPFS/PathManager.cpp:64`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L64).

## Как запускать

- Через [runner](../runner/README.md) с `--order move` для юнитов.
- Для Lua-запросов добавьте отдельный тестовый гаджет/виджет, который
  периодически вызывает `Spring.RequestPath` (см. справочник Lua API) и
  логирует частоту/результаты; **не подтверждено** конкретным примером здесь,
  поэтому проверяйте сигнатуру в [../../docs/lua-api/index.md](../../docs/lua-api/index.md).
- QTPFS требует включения в `gamedata/modrules.lua` игры
  (`system.pathFinderSystem = 1`) — правьте **копию** тестовой игры.

## Что измерять

| Метрика | Инструмент |
|---|---|
| `Sim::Path::Requests`, `PathManager`/`ECS::*System::Update`, `ThreadPool::RunTask/WaitFor` | `/debug`, `Spring.GetProfilerRecordNames()`, Tracy |
| Sim frame time, пики времени кадра | `benchmark_results.csv`, `/debug` |
| Потребление памяти pathfinding | лог QTPFS при загрузке (`QTPFS` печатает mem-footprint/pfs-checksum) и внешний монитор |
| Доля успешных путей/время до прибытия | собственный Lua-лог (отдельный тест) |

## Как фиксировать

- Карта, стартовые/целевые точки, `modrules`, `PathingThreadCount`,
  `bench_count`, `FixedRNGSeed` — одинаковы внутри серии.
- Не смешивайте серии HAPFS и QTPFS в одной таблице без пометки, что это
  разные правила симуляции.
- Заполняйте [../RESULTS_TEMPLATE.md](../RESULTS_TEMPLATE.md).

## Ограничения

- QTPFS/QTPFS-потоки могут давать разное время выполнения на разном числе ядер;
  фиксируйте `WorkerThreadCount`, `ThreadPinPolicy`, `PathingThreadCount`.
- В 2026.09 исправлена гонка фоновых потоков QTPFS (staging внешних запросов);
  на других версиях поведение может отличаться
  ([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L154-L158)).
- Сценарий не проверяет корректность путей (только производительность);
  корректность проверяйте отдельно (`UnitMoveFailed`, достижение цели).

## Связанные разделы

- [moving-units.md](moving-units.md), [large-map.md](large-map.md)
- [../../docs/performance/level5-engine-source.md](../../docs/performance/level5-engine-source.md)
- [../../docs/configuration/modrules.md](../../docs/configuration/modrules.md)
