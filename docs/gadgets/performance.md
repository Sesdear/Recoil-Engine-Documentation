# Производительность Gadgets

**Статус:** `VERIFIED_SOURCE` для механики вызовов; численные замеры не проводились (`UNVERIFIED`).

## Стоимость вызовов

| Событие/механизм | Частота | Замечания | Источник |
|---|---|---|---|
| `GameFrame(frameNum)` | каждый sim-кадр (30/с) | Вызывается для каждого гаджета в synced-состоянии; весь код выполняется в синхронизируемом контуре | [`LuaHandle.cpp#L869`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L869) |
| `GameFramePost(frameNum)` | каждый sim-кадр после операций симуляции | | [`LuaHandle.cpp#L903`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L903) |
| `UnitCreated` / `UnitDestroyed` / `UnitDamaged` / `UnitCommand` | на события юнитов | Массовые бои создают много вызовов; фильтруйте по `unitDefID`/категории | [`LuaHandle.cpp#L1121`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1121), [`LuaHandle.cpp#L1427`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1427) |
| `UnitPreDamaged` / `Allow*` | на каждый урон/команду/создание | Вызываются в горячем пути симуляции; возврат значения должен быть быстрым и детерминированным | [`LuaHandleSynced.cpp#L1475`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1475), [`LuaHandleSynced.cpp#L608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L608) |
| `DrawWorld`/`DrawScreen` в `LuaRules/draw.lua` | каждый draw-frame | Только unsynced; не влияет на детерминизм, но влияет на FPS клиента | [`LuaHandle.cpp#L2927`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2927), [`LuaHandle.cpp#L3109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3109) |
| `SyncedPairs`/`SyncedNext` | при `pairs` в synced | Дополнительная проверка типа ключа на каждой итерации | [`LuaHandleSynced.cpp#L1960`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1960) |
| `SendToUnsynced` | при вызове | Копирует аргументы (включая таблицы) и вызывает unsynced-обработчик в том же процессе | [`LuaHandleSynced.cpp#L2035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035) |

## Практические рекомендации

1. **`GameFrame` — только необходимое.** Проверяйте `frame % N == 0` для периодических задач (например, раз в секунду `frame % 30 == 0`), но помните, что изменение состояния симуляции должно происходить детерминированно и у всех клиентов одинаково.
2. **Кэшируйте `UnitDefs` и списки.** `UnitDefs[id]` — прокси-таблица с `__index`; частое обращение в `UnitDamaged` дороже, чем локальная таблица предвычисленных свойств ([`LuaUnitDefs.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L100), [`doc/site/content/docs/guides/getting-started/unit-types-basics.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/unit-types-basics.md)).
3. **Не создавайте таблицы в горячем цикле.** Возвращаемые `Spring.GetAllUnits()`, `Spring.GetUnitsInCylinder()` и т. п. создают новые таблицы; при необходимости переиспользуйте буферы/счётчики.
4. **Осторожно с `SendToUnsynced` каждый кадр.** Копирование больших таблиц и вызов unsynced Lua стоит дорого; отправляйте только дельты/изменения (например, при `UnitCreated`/`UnitDamaged`) и используйте RulesParams для чтения по запросу.
5. **`SYNCED` — не для горячих циклов.** Каждое чтение `SYNCED.x` копирует значение; кэшируйте результат и обновляйте по событиям ([`LuaSyncedTable.cpp#L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L86)).
6. **`Draw*` только в unsynced.** Не пытайтесь рисовать из synced-гаджета: `gl` там отсутствует. Тяжёлый рендер выносите в `draw.lua` и кэшируйте display list/VBO.
7. **Ошибки в synced опасны.** В базовом `gadgets.lua` `SAFEWRAP=0`, поэтому ошибка Lua в synced-гаджете не перехватывается и может привести к рассинхронизации/остановке обработчика ([`gadgets.lua#L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L20)). Тестируйте на `/luarules reload` и проверяйте `infolog.txt`.
8. **Синхронизация:** одинаковый порядок операций и вызовов у всех клиентов; не используйте локальные `os.time`/`os.clock` и недетерминированные итерации в synced-части.

## Профилирование

- `Spring.GetGameFrame()`, `Spring.GetGameSeconds()`, `Spring.GetGameSpeed()`, `Spring.GetFPS()` (в unsynced), `Spring.GetLuaMemUsage()`.
- Tracy-профилирование движка (см. раздел производительности) и встроенные таймеры `Spring.GetTimer`/`DiffTimers` и логирование `Spring.Log` для замеров участков Lua-кода.
- `/luarules reloadunsynced` позволяет быстро перезагрузить только unsynced-рендер без пересоздания synced-состояния ([`SyncedGameCommands.cpp#L383`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L383)).

## Ссылки

- [lifecycle.md](lifecycle.md) · [synced-vs-unsynced.md](synced-vs-unsynced.md)
- [../performance/index.md](../performance/index.md) (если доступно в сборке)
