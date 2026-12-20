# Производительность Gadgets

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для механики вызовов и ограничений; численные замеры не проводились (`UNVERIFIED`).

Гаджеты работают в synced-симуляции, поэтому их стоимость влияет не только на FPS, но и на детерминизм и скорость симуляции у всех игроков. Страница помогает понять, какие call-in'ы вызываются часто, что кэшировать и как измерить нагрузку.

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
2. **Кэшируйте `UnitDefs` и списки.** `UnitDefs[id]` — прокси-таблица с `__index`; частое обращение в `UnitDamaged` дороже, чем локальная таблица предвычисленных свойств.
3. **Не создавайте таблицы в горячем цикле.** Возвращаемые `Spring.GetAllUnits()`, `Spring.GetUnitsInCylinder()` и т. п. создают новые таблицы; при необходимости переиспользуйте буферы/счётчики.
4. **Осторожно с `SendToUnsynced` каждый кадр.** Копирование больших таблиц и вызов unsynced Lua стоит дорого; отправляйте только дельты/изменения (например, при `UnitCreated`/`UnitDamaged`) и используйте RulesParams для чтения по запросу.
5. **`SYNCED` — не для горячих циклов.** Каждое чтение `SYNCED.x` копирует значение; кэшируйте результат и обновляйте по событиям.
6. **`Draw*` только в unsynced.** Не пытайтесь рисовать из synced-гаджета: `gl` там отсутствует. Тяжёлый рендер выносите в `draw.lua` и кэшируйте display list/VBO.
7. **Ошибки в synced опасны.** В базовом `gadgets.lua` `SAFEWRAP=0`, поэтому ошибка Lua в synced-гаджете не перехватывается и может привести к рассинхронизации/остановке обработчика. Тестируйте на `/luarules reload` и проверяйте `infolog.txt`.
8. **Синхронизация:** одинаковый порядок операций и вызовов у всех клиентов; не используйте локальные `os.time`/`os.clock` и недетерминированные итерации в synced-части.

## Профилирование

- `Spring.GetGameFrame()`, `Spring.GetGameSeconds()`, `Spring.GetGameSpeed()`, `Spring.GetFPS()` (в unsynced), `Spring.GetLuaMemUsage()`.
- Tracy-профилирование движка (см. раздел [производительности](../performance/index.md)) и встроенные таймеры `Spring.GetTimer`/`DiffTimers` и логирование `Spring.Log` для замеров участков Lua-кода.
- `/luarules reloadunsynced` позволяет быстро перезагрузить только unsynced-рендер без пересоздания synced-состояния.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Лаги симуляции/NPC в массовом бою | Тяжёлая логика в `GameFrame` или `UnitDamaged` без раннего выхода | Профилируйте `Spring.GetTimer`/`DiffTimers`; фильтруйте события по типу юнита и возвращайтесь раньше |
| Расход памяти растёт | Создание новых таблиц в каждом кадре/событии | Уберите временные таблицы из горячего пути; переиспользуйте таблицы или кэшируйте результаты |
| Ошибка в synced-гаджете роняет/десинхронизирует игру | В `gadgets.lua` нет safe-wrap (`SAFEWRAP=0`) | Тестируйте под `--isolation`; проверяйте `infolog.txt` и ловите ошибки до сетевой игры |
| После `/luarules reloadunsynced` пропал рендер | Перезагружено только unsynced-состояние, `draw.lua`/гаджет не переинициализировал ресурсы | Пересоздайте шрифты/списки в `Initialize`/`ViewResize`; при необходимости используйте полный `/luarules reload` с cheat |
| `Spring.GetFPS`/`GetLuaMemUsage` недоступен в synced | Эти функции зарегистрированы только в unsynced | Перенесите замеры в `draw.lua` или LuaUI; в synced используйте `GetTimer`/`DiffTimers` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `GameFrame` вызывается `CLuaHandle::GameFrame` через `RunCallInTraceback` на каждом симуляционном кадре у клиентов, обрабатывающих synced-гаджеты; `GameFramePost` — в конце кадра ([`LuaHandle.cpp#L874`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L874), [`LuaHandle.cpp#L908`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L908)).
    - `gadgets.lua` хранит `SAFEWRAP = 0`: ошибки в call-in'ах synced-гаджетов не перехватываются; любые изменения состояния происходят у всех клиентов по одним правилам ([`gadgets.lua#L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L18)).
    - `SyncedNext` в `LuaHandleSynced.cpp` проверяет тип ключа на каждой итерации `pairs` и пишет предупреждение с traceback для недопустимых типов ([`LuaHandleSynced.cpp#L1960`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1960)).
    - `SendToUnsynced` копирует аргументы через `LuaUtils::CopyData`; таблицы копируются рекурсивно, поэтому большие таблицы дороги ([`LuaHandleSynced.cpp#L2022`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022)).
    - `Spring.GetLuaMemUsage` возвращает статистику аллокаций Lua в килобайтах/тысячах аллокаций; `Spring.GetDrawSeconds` — время в секундах ([`LuaUnsyncedRead.cpp#L676`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L676), [`LuaUnsyncedRead.cpp#L3663`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3663)).
    - `/luarules reloadunsynced` вызывает `CSplitLuaHandle::ReloadUnsynced()` (`FreeUnsynced` + `LoadUnsynced`) без пересоздания synced-состояния ([`SyncedGameCommands.cpp#L383`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L383), [`LuaHandleSynced.h#L219`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L219)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: механика вызовов, синхронизация и ограничения проверены по исходникам на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `UNVERIFIED`: конкретные численные замеры производительности не проводились; выводы о частоте вызовов следуют из кода движка.

## Связанные материалы

- [Жизненный цикл гаджета](lifecycle.md) · [Synced и unsynced](synced-vs-unsynced.md) · [Gadget API](gadget-api.md)
- [Производительность виджетов](../widgets/performance.md)
- [Производительность движка](../performance/index.md) · [Профилирование](../performance/profiling.md)
- [Урок 10. Оптимизация](../tutorials/10-optimization.md)

## Следующий шаг

Проверьте свои знания на [примерах гаджетов](examples.md) и переходите к [справочнику Lua API](../lua-api/index.md).

<div class="lesson-nav" markdown>

[← Примеры гаджетов](examples.md){ .md-button }

[Далее: Рендеринг →](../rendering/index.md){ .md-button .md-button--primary .lesson-next }

</div>
