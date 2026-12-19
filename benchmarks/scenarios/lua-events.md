# Сценарий: Lua-события и нагрузка (`lua-events`)

**Назначение:** оценить стоимость synced/unsynced Lua-обработчиков, частых
callin'ов, аллокаций и сборки мусора.

**Статус:** шаблон; запусков не было (`PARTIAL`).

## Что проверяется

- Стоимость `GameFrame`/`Update`/`UnitCreated`/`UnitDamaged`/`ProjectileCreated`
  и других частых callin'ов.
- Влияние кэширования defs, аллокаций таблиц/строк, `SendToUnsynced`.
- Поведение GC (`Lua::CollectGarbage::Synced/Unsynced`) и лимита памяти.
- Разница между synced и unsynced нагрузкой (headless против окна).

## Параметры

| Параметр | Рекомендуемые серии | Комментарий |
|---|---|---|
| Игра | тестовая копия с benchmark-гаджетом и/или тестовым гаджетом-нагрузчиком | не меняйте оригинал |
| Нагрузочный Lua | пустой baseline против тестового обработчика | вычитать baseline |
| `bench_count` | 100 / 1000 | число событий пропорционально юнитам |
| `bench_frames` | 300–600 | окно измерения |
| `LuaGarbageCollectionMemLoadMult` | 1.33 (default), 2.0 | config, влияет на GC |
| `LuaGarbageCollectionRunTimeMult` | 5 (default), 10 | config, мс на цикл GC |
| `system.LuaAllocLimit` (modrule) | 1536 (default) | общий лимит Lua |
| `UseLuaMemPools` | 1/0 | config (default 1) |

Значения: [`LuaHandle.cpp:75-76`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L75-L76),
[`LuaAllocState.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAllocState.h#L8-L18).

## Нагрузочные варианты

1. **Baseline:** только `benchmark_gadget.lua` (создание и замер).
2. **GameFrame-нагрузка:** тестовый synced-гаджет, выполняющий в `GameFrame`
   фиксированную работу (например, обход кэшированного массива defs или
   пространственный запрос раз в N кадров). Сравните с baseline.
3. **Событийная нагрузка:** обработчики `UnitCreated`/`UnitDamaged` с
   кэшированными defs против варианта с обращением к `UnitDefs[id]` каждый раз
   (см. примеры в [../../docs/performance/level2-lua.md](../../docs/performance/level2-lua.md)).
4. **SendToUnsynced:** пакетная отправка компактных сообщений раз в N кадров
   против отправки на каждый юнит каждый кадр.

Не добавляйте нагрузочные гаджеты в продакшен-игру; используйте только копию
для теста.

## Что измерять

| Метрика | Инструмент |
|---|---|
| `Lua::Callins::Synced`, `Lua::Callins::Unsynced` | `Spring.GetProfilerTimeRecord` (после `/debug`), Tracy |
| `Lua::CollectGarbage::Synced/Unsynced` | те же |
| Время `SimFrame`/`Update` | `benchmark_results.csv`, `/debug` |
| Луа-память | `Spring.GetLuaMemUsage()`, `[LuaMemPool::LogStats]` в логе |
| GC-паузы, пики кадров | Tracy, `/debug` `lag`/`maxtime` |

## Как фиксировать

- Один и тот же набор гаджетов/виджетов, карта, игра, `modoptions`,
  `FixedRNGSeed`.
- Обязательно снимайте baseline: накладные расходы самого замера и фоновых
  гаджетов игры могут быть значительными.
- Проверяйте, что нагрузочный код не вызывает desync в мультиплеере (для
  synced-нагрузки меняйте только копию для single-player бенчмарка).
- Заполняйте [../RESULTS_TEMPLATE.md](../RESULTS_TEMPLATE.md).

## Ограничения

- Lua-нагрузка чувствительна к версии Lua VM, сборке, GC-настройкам и
  количеству фоновых скриптов игры.
- Замеры из unsynced-кода (`GetTimer`) не равны времени выполнения synced-Lua;
  для synced используйте `/debug`/Tracy/профайлер.
- GC-поведение может зависеть от прогрева; окно измерения должно быть
  достаточно длинным.

## Связанные разделы

- [../../docs/performance/level2-lua.md](../../docs/performance/level2-lua.md)
- [../../docs/lua/memory-gc.md](../../docs/lua/memory-gc.md)
- [../../docs/debugging/memory-leaks.md](../../docs/debugging/memory-leaks.md)
- [../../docs/debugging/lua-errors.md](../../docs/debugging/lua-errors.md)
