# Уровень 2: оптимизация Lua

Практические приёмы ускорения Lua-кода в Recoil Engine 2026.11.11 с учётом
главного ограничения — **детерминированности synced-симуляции**. Примеры
иллюстративны; замеры не выполнялись (`PARTIAL`), синтаксис/API сверены с
исходниками pinned commit (`VERIFIED_SOURCE`).

## Контексты выполнения

| Контекст | Файлы входа | Synced | Доступ к `io/os` | Назначение |
|---|---|---|---|---|
| `LuaRules` synced | `LuaRules/main.lua` | да | нет | Игровая логика, приказы, правила |
| `LuaRules` unsynced | `LuaRules/draw.lua` | нет | да (с ограничениями `LuaIO`, 2026.07) | Визуализация, приём `RecvFromSynced`, запись логов/файлов |
| `LuaGaia` synced/unsynced | `LuaGaia/main.lua`, `draw.lua` | mixed | synced — нет, unsynced — да | Нейтральная логика карты |
| `LuaUI` | `luaui.lua` или `LuaUI/main.lua` | нет | да | Виджеты, HUD, ввод |
| `LuaMenu` | меню (lobby) | нет | да | Меню/лобби |
| `LuaIntro` | `LuaIntro/main.lua` | нет | да | Экран загрузки |

Источники: [`LuaRules.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22-L69),
[`LuaGaia.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18-L69),
[`LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L75-L90),
[`LuaLibs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L18-L55),
[`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L436-L540).
Подробнее об окружениях — [../lua/index.md](../lua/index.md).

## Синхронизация: что нельзя нарушать

- **Synced-код должен быть детерминированным.** В synced-контексте недоступны
  `io`, `os`, `debug` (кроме встроенного traceback; `debug` включается только в
  devmode), нет `dofile/loadfile/require`, `collectgarbage`/`gcinfo` удалены,
  `math.random/randomseed` заменены синхронизируемыми реализациями
  ([`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L436-L493)).
- Не читайте unsynced-состояние (мышь, камеру, локальные файлы) в synced-коде.
  Для передачи из synced в unsynced используйте глобальную функцию
  `SendToUnsynced(...)` (в исходнике зарегистрирована как глобальная, несмотря
  на doc-аннотацию `SyncedCallins.SendToUnsynced`), приём — `gadget:RecvFromSynced`
  ([`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022-L2065)).
  Допустимые типы аргументов: `nil`, `boolean`, `number`, `string`, таблицы;
  таблицы копируются через `LuaUtils::CopyData`.
- **Обратный путь** (unsynced → synced): только через `Spring.SendLuaRulesMsg`
  (+ `/luarules`), `Spring.SendLuaUIMsg`, `Spring.SendLuaGaiaMsg` или приказы;
  см. [`wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md).
- **`SYNCED` proxy** в unsynced LuaRules делает глубокую копию при каждом
  обращении (медленно; копируются только базовые типы) — не используйте его как
  канал обмена каждый кадр
  ([`LuaSyncedTable.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L31-L52)).
- Изменение частоты обновлений, перестановка порядка обработки сущностей,
  зависящий от wall-clock таймеров код в synced-части меняют симуляцию и ломают
  реплеи/мультиплеер. Оптимизации synced-кода должны сохранять порядок
  вычислений и не использовать несинхронизированные источники данных.

## Горячие call-in'ы и их частота

- `GameFrame(frame)` — каждый sim frame, 30 раз в секунду при 1×; доступен и
  synced, и unsynced ([`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L869-L901)).
- `GameFramePost(frame)` — конец каждого sim frame.
- `Update(dt)` — каждый draw frame (часто 60+ раз/с; в headless draw-кадров нет,
  но callin может вызываться иначе — проверяйте на своей сборке), `dt` в
  секундах ([`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2620-L2635)).
- `UnitDamaged`, `UnitCreated`, `ProjectileCreated`, `UnitDestroyed` — на
  события; при больших боях именно они становятся горячими.
- Для периодической логики используйте счётчик кадров (`if frame % N ~= 0 then return end`)
  или `GameFrame` synced-планировщик, а не тяжёлые операции каждый кадр.

## Кэширование defs и параметров

`UnitDefs[id]` — не Lua-таблица, а прокси с C++-доступами; каждое обращение к
полю/`customParams` — вызов C++. В частых callin'ах кэшируйте нужные значения.

```lua
-- Было (частый callin, каждый раз дергаем defs):
local function onDamaged(unitID, unitDefID, unitTeam, damage)
    if UnitDefs[unitDefID].health > 123 then
        -- ...
    end
end

-- Стало (кэш строится один раз при загрузке):
local bigHealth = {}
for unitDefID, ud in pairs(UnitDefs) do
    bigHealth[unitDefID] = ud.health > 123
end
local function onDamagedFast(unitID, unitDefID, unitTeam, damage)
    if bigHealth[unitDefID] then
        -- ...
    end
end
```

Пример и рекомендация локализовать `UnitDefs` взяты из
[`wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md#L99-L114).
`customParams` в Lua-таблице `UnitDefs`/`WeaponDefs`/`FeatureDefs` строится при
каждом доступе (функция `CustomParamsTable` в
[`LuaUnitDefs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L289-L301)),
поэтому тем более кэшируйте нужные ключи.

## Пространственные запросы

- `Spring.GetUnitsInRectangle(xmin, zmin, xmax, zmax, allegiance?)`,
  `Spring.GetUnitsInBox`, `Spring.GetUnitsInCylinder(x, z, radius, ...)`,
  `Spring.GetUnitsInSphere(x, y, z, radius)` внутри используют `quadField` —
  пространственную сетку движка, а не перебор всех юнитов
  ([`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2986-L3160)).
  Но результат всё равно создаёт Lua-таблицу и фильтруется в Lua-цикле.
- `Spring.GetUnitNearestEnemy(unitID, range?, useLOS?, sphereDistTest?, checkSightDist?)`
  и `Spring.GetUnitNearestAlly` используют C++-поиск (`CGameHelper`) и не
  создают список ([`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3320-L3420)).
- **Практика:** вызывайте пространственные запросы не каждый кадр, а по таймеру
  `N` кадров или по событию изменения; кэшируйте результат для юнитов, пока
  множество целей не устарело. Для больших количеств сущностей используйте
  собственную сетку в Lua (см. [level4-architecture.md](level4-architecture.md)).
- Не вызывайте `Spring.GetAllUnits()` и не обходите всех юнитов в
  `GameFrame`/`Update` без необходимости.

## Батчевые API вместо циклов по юнитам

- `Spring.GiveOrderToUnitArray(unitIDs, cmdID, params, options?, timeout?)`,
  `Spring.GiveOrderToUnitMap(unitMap, ...)`,
  `Spring.GiveOrderArrayToUnitArray/Ma...` — пакетная выдача приказов
  ([`LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6024-L6180)).
  Помните: слишком большой пакет (> 8192 байт) возвращает `false` в API
  `GiveOrderToUnitMap/Array...` по исправлению PR 3769
  ([`doc/pr-changelogs/3769.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/pr-changelogs/3769.md)).
- Для чтения очереди команд: `Spring.GetUnitCommandCount(unitID)` вместо
  `Spring.GetUnitCommands(unitID, 0)` (последнее deprecated с 2025.01/2025.06);
  `Spring.GetFactoryCommandCount(unitID)` для фабрик.
- `Spring.GetUnitDefID`, `Spring.GetUnitPosition`, `Spring.GetUnitHealth`
  возвращают значения без таблицы; `Spring.GetUnitCommands` и
  `Spring.GetUnitMoveTypeData` создают таблицы — вызывайте реже.
- `Spring.GetProfilerTimeRecord`, `GetTimer`/`DiffTimers` — unsynced only
  (`LuaUnsyncedRead`), используйте для замеров в `LuaUI`/`LuaRules/draw.lua`, а
  не в synced-логике.

## Таблицы, строки, аллокации

- Переиспользуйте таблицы в hot path; не создавайте новые таблицы/замыкания на
  каждый кадр.
- `table.new(arraySlots, hashSlots)` (добавлено в 2025.01) — подсказка
  Lua-аллокатору для больших таблиц с известным размером; не является
  обязательным.
- Локализуйте часто используемые функции: `local floor = math.floor`,
  `local sqrt = math.sqrt`, `local getUnitDefID = Spring.GetUnitDefID`.
- Дешёвые проверки и ранний выход (`if frame % N ~= 0 then return end`) экономят
  больше, чем микроптимизация внутри тяжёлого цикла.
- Строки: не конкатенируйте строки в каждом кадре без нужды; для логов/UI
  обновляйте текст только при изменении состояния. `string.format` создаёт
  строки-мусор; кэшируйте.
- **GC.** Сборка мусора управляется движком: в обычном режиме
  `CollectGarbage(false)` вызывается раз за sim frame, а в synced-контексте
  `collectgarbage` недоступен; тайминг GC не должен быть частью синхронизируемой
  логики. Настройки `LuaGarbageCollectionMemLoadMult` (default 1.33) и
  `LuaGarbageCollectionRunTimeMult` (default 5 ms) задают агрессивность/бюджет
  GC ([`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L75-L76)).
  `Spring.GarbageCollectCtrl(...)` позволяет менять параметры GC текущего
  unsynced-контекста; подробнее — [../lua/memory-gc.md](../lua/memory-gc.md).
- Общий лимит памяти Lua — `system.LuaAllocLimit` (default 1536 MiB на все
  состояния); OOM в synced может завершить игру. См.
  [../lua/memory-gc.md](../lua/memory-gc.md).

## Примеры «до/после»

### 1. Обход всех юнитов каждый кадр → событийный список + периодический запрос

```lua
-- Было: каждый GameFrame перебираем всех юнитов через Spring.GetAllUnits()
local function slowGameFrame(frame)
    for _, unitID in ipairs(Spring.GetAllUnits()) do
        local defID = Spring.GetUnitDefID(unitID)
        if defID == specialDefID then
            doWork(unitID)
        end
    end
end

-- Стало: поддерживаем множество по событиям, обрабатываем порциями
local special = {}
local function UnitCreated(unitID, unitDefID)
    if unitDefID == specialDefID then special[unitID] = true end
end
local function UnitDestroyed(unitID) special[unitID] = nil end
local function fastGameFrame(frame)
    if frame % 15 ~= 0 then return end
    for unitID in pairs(special) do
        if Spring.ValidUnitID(unitID) then doWork(unitID) end
    end
end
```

### 2. Выдача приказов по одному → пакетно

```lua
-- Было:
for _, id in ipairs(movers) do
    Spring.GiveOrderToUnit(id, CMD.MOVE, {tx, ty, tz}, {})
end

-- Стало:
local ok = Spring.GiveOrderToUnitArray(movers, CMD.MOVE, {tx, ty, tz}, {})
if not ok then
    Spring.Log("MyGadget", LOG.WARNING, "order packet too big, split movers")
end
```

### 3. Профилирование Lua-участка (unsynced)

```lua
local start = Spring.GetTimerMicros()
for i = 1, 1000 do
    local _ = Spring.GetUnitPosition(someUnitID)
end
local elapsedMs = Spring.DiffTimers(Spring.GetTimerMicros(), start, true, true)
Spring.Log("Bench", LOG.NOTICE, string.format("1000 calls: %.3f ms", elapsedMs))
```

В Tracy-сборке можно дополнительно обернуть участок:

```lua
tracy.ZoneBeginN("MyWidget::Update")
-- ... код ...
tracy.ZoneEnd()
```

`tracy.ZoneBegin/ZoneBeginN/ZoneText/ZoneName/Message` предоставляются
`TracyLua.hpp`; `tracy.LuaTracyPlotConfig`/`tracy.LuaTracyPlot` доступны при
`TRACY_ENABLE` ([`LuaTracyExtra.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTracyExtra.cpp),
[`rts/Lua/library/tracy.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/library/tracy.lua)).

## Профилирование Lua

1. Включите `/debug` (или `/debug sort currenttime|maxtime|totaltime|lag`) и
   посмотрите таймеры `Lua::Callins::Synced`, `Lua::Callins::Unsynced`,
   `Lua::CollectGarbage::Synced/Unsynced` в overlay/через
   `Spring.GetProfilerRecordNames()` и `Spring.GetProfilerTimeRecord()`.
2. Для unsynced Lua измеряйте `Spring.GetTimerMicros`/`DiffTimers` вокруг
   подозрительных участков (не оставляйте замеры в synced-коде).
3. Для synced-логики используйте счётчики кадров и Tracy-сборку (Tracy-зоны
   вокруг Lua-функций через `tracy.*` или нативные C++-зоны движка).
4. Следите за `Spring.GetLuaMemUsage()` и `[LuaMemPool::LogStats]` при
   длительных прогонах.
5. Сравнивайте только одинаковые сценарии/настройки/архивы; см.
   [profiling.md](profiling.md) и `../../benchmarks/scenarios/lua-events.md`.

## Типичные ошибки

- Использование `os.clock`, `io`, `math.random` без синхронизации в synced-коде
  (часть API просто недоступна, часть даст desync).
- Попытка «оптимизировать» synced-код, изменив порядок обхода `pairs` или
  частоту обновления без анализа детерминизма.
- Пересылка больших таблиц через `SendToUnsynced` каждый кадр.
- Хранение бесконечных кэшей/историй в глобалах и `GG`/`WG` без очистки —
  рост памяти и деградация GC.
- Дублирование логики в нескольких виджетах/гаджетах вместо одного
  обработчика.

## Ограничения

- Все примеры — иллюстративные; фактический выигрыш зависит от игры и
  сценария и не измерялся (`PARTIAL`).
- Набор доступных функций и правила sandbox отличаются между контекстами;
  проверяйте точный список в [../lua-api/index.md](../lua-api/index.md) и
  `inventory/lua-api.json`.

## Связанные материалы

- [../lua/index.md](../lua/index.md), [../lua/memory-gc.md](../lua/memory-gc.md),
  [../lua/modules-errors.md](../lua/modules-errors.md)
- [level4-architecture.md](level4-architecture.md), [profiling.md](profiling.md)
- `../../benchmarks/scenarios/lua-events.md`

## Следующий шаг

Перейдите к настройкам движка и `modrules`: [Уровень 3: настройки движка](level3-engine-settings.md).

??? info "Источники и проверка достоверности"

    Исходники pinned commit: `rts/Lua/LuaHandleSynced.cpp`, `rts/Lua/LuaSyncedRead.cpp`,
    `rts/Lua/LuaSyncedCtrl.cpp`, `rts/Lua/LuaUnsyncedRead.cpp`, `rts/Lua/LuaLibs.cpp`,
    `rts/Lua/LuaTracyExtra.cpp`, `rts/Lua/library/tracy.lua`;
    `doc/site/content/docs/guides/wupget.md`. Примеры иллюстративны, замеры не выполнялись (`PARTIAL`).
