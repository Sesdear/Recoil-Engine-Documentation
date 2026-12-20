# Lua GC, `LuaMemPool` и диагностика памяти Lua

Страница описывает, как Recoil Engine `2026.11.11` управляет памятью Lua: когда запускается сборщик мусора, как устроены пулы `LuaMemPool`, какие лимиты действуют и как искать утечки/OOM. Она нужна разработчику модов на Lua и администратору сервера, который видит рост памяти. Утверждения сверены с pinned-коммитом `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`; обзор памяти движка — в [index.md](index.md), память Lua — в [../lua/memory-gc.md](../lua/memory-gc.md).

## 1. Модель GC: GC остановлен вне `CollectGarbage`

В Recoil сборщик мусора Lua **не работает автоматически во время обычных вызовов Lua**:

- В `CLuaHandle` конструкторе создаётся `L = LUA_OPEN(&D)` и отдельный `L_GC = lua_newthread(L)` (coroutine),
  ссылка на `L_GC` хранится в registry (`luaL_ref`). `L_GC` используется для выполнения шагов GC, чтобы не
  смешивать GC-шаги с активным стеком вызовов ([LuaHandle.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L166) — `VERIFIED_SOURCE`).
- В `RunCallInTraceback` (каждый call-in/call-out из движка в Lua) после `lua_pcall` вызывается
  `lua_gc(state, LUA_GCSTOP, 0)`, а до/после — `SetHandleRunning(state, true/false)`. Комментарий в коде:
  «disable GC outside of this scope to prevent sync errors and similar; we collect garbage now in its own callin
  `CollectGarbage`» ([LuaHandle.cpp:354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L354) — `VERIFIED_SOURCE`).
- В synced Lua глобальная функция `collectgarbage` удалена (`lua_pushnil; lua_setglobal("collectgarbage")`),
  `gcinfo` также удалён ([LuaHandleSynced.cpp:444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L444) — `VERIFIED_SOURCE`). Мод не может запустить GC вручную из synced-кода; управление идёт через движок/`Spring.GarbageCollectCtrl`.

## 2. Когда вызывается `CollectGarbage`

| Триггер | Условие/частота | Источник |
|---|---|---|
| `CGame::SimFrame()` | если `luaGCControl == 0` → `eventHandler.CollectGarbage(false)` каждый sim-кадр (но внутри `CLuaHandle::CollectGarbage` есть вероятностный пропуск по памяти, см. ниже) | [Game.cpp:1819](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1819) |
| `JobDispatcher` (`AddTimedJobs`) | частота `GAME_SPEED` (30 Гц): если `luaGCControl == 1` или с последнего сетевого пакета `simFrameDeltaTime > gcForcedDeltaTime` (`5 с / (GAME_SPEED*speedFactor)`), вызывает `eventHandler.CollectGarbage(false)`; также `CInputReceiver::CollectGarbage()` | [Game.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L306) |
| `/luagccontrol` (`LuaGarbageCollectControlExecutor`) | переключает `game->luaGCControl` между `0` (GC каждый sim-кадр, 1/f) и `1` (30 раз в секунду); принимает 0/1 аргументом | [UnsyncedGameCommands.cpp:1823](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1823) |
| `CGame::Load` | `eventHandler.CollectGarbage(true)` после `GamePreload`/загрузки save (форсированный полный проход) | [Game.cpp:466](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L466) |

`eventHandler.CollectGarbage(forced)` вызывает `CollectGarbage(forced)` у всех клиентов
(`CEventHandler.cpp:641`), т.е. у synced и unsynced Lua-хэндлов; порядок — по `order` (LuaRules/LuaGaia/LuaUI...).

## 3. Алгоритм `CLuaHandle::CollectGarbage(bool forced)`

`rts/Lua/LuaHandle.cpp:4442`:

??? note "Внутреннее устройство движка (C++)"

    ```cpp
    void CLuaHandle::CollectGarbage(bool forced) {
        const float gcMemLoadMult = D.gcCtrl.baseMemLoadMult;
        const float gcRunTimeMult = D.gcCtrl.baseRunTimeMult;
        if (!forced && spring_lua_alloc_skip_gc(gcMemLoadMult))
            return;
        LUA_CALL_IN_CHECK_NAMED(L, (GetLuaContextData(L)->synced)? "Lua::CollectGarbage::Synced": "Lua::CollectGarbage::Unsynced");
        lua_lock(L_GC); SetHandleRunning(L_GC, true);
        int gcMemFootPrint = lua_gc(L_GC, LUA_GCCOUNT, 0);
        int gcItersInBatch = 0;
        int& gcStepsPerIter = D.gcCtrl.numStepsPerIter;
        const float gcSpeedFactor = clamp(gs->speedFactor * (1 - gs->PreSimFrame()) * (1 - gs->paused), 1.0f, 50.0f);
        const float gcBaseRunTime = smoothstep(10.0f, 100.0f, gcMemFootPrint / 1024);
        const float gcLoopRunTime = clamp((gcBaseRunTime * gcRunTimeMult) / gcSpeedFactor,
                                          D.gcCtrl.minLoopRunTime, D.gcCtrl.maxLoopRunTime);
        ... while (forced || (gcItersInBatch < D.gcCtrl.itersPerBatch && now < endTime)) {
            gcItersInBatch++;
            if (!lua_gc(L_GC, LUA_GCSTEP, gcStepsPerIter)) continue;
            ... early exit if memory didn't shrink ...
        }
        lua_gc(L_GC, LUA_GCSTOP, 0); SetHandleRunning(L_GC, false); lua_unlock(L_GC);
        ... adapt gcStepsPerIter: +/- based on average iteration time vs gcRunTimeMult*{0.150,0.075} ms,
            clamp [minStepsPerIter, maxStepsPerIter]
        eventHandler.DbgTimingInfo(TIMING_GC, startTime, finishTime);
    }
    ```

Источник: [LuaHandle.cpp:4442](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4442) — `VERIFIED_SOURCE`.

Ключевые особенности:
- **Вероятностный пропуск**: `spring_lua_alloc_skip_gc(gcLoadMult)` возвращает `lguRNG.NextFloat() >
  gcLoadMult * (allocedBytes / MAX_ALLOC_BYTES)`; т.е. при низкой загрузке памяти GC пропускается чаще, при
  приближении к лимиту — почти всегда выполняется. При `forced=true` пропуск не проверяется. `lguRNG` — unsynced
  RNG (GC не влияет на synced RNG) ([LuaUser.cpp:314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L314) — `VERIFIED_SOURCE`).
- **Бюджет времени**: `gcBaseRunTime = smoothstep(10,100, footprintMB)` (0..1), умножается на
  `baseRunTimeMult` (config `LuaGarbageCollectionRunTimeMult`, default 5.0 мс) и делится на `gcSpeedFactor`
  (учитывает `gs->speedFactor`, паузу и pre-simframe), clamp в `[minLoopRunTime, maxLoopRunTime]` (по умолчанию
  0..100 мс) ([LuaGarbageCollectCtrl.h:8](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGarbageCollectCtrl.h#L8), [LuaHandle.cpp:75](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L75) — `VERIFIED_SOURCE`).
- **Шаги GC**: `numStepsPerIter` (default 10) адаптивно меняется: если среднее время итерации >
  `gcRunTimeMult*0.150` мс — уменьшается, если < `gcRunTimeMult*0.075` мс — увеличивается, clamp
  `minStepsPerIter=1..maxStepsPerIter=10000`. `itersPerBatch` по умолчанию `INT_MAX` (ограничивается временем).
- **Ранний выход**: если после завершённого цикла GC (`lua_gc(...LUA_GCSTEP) != 0`) footprint не уменьшился,
  цикл прерывается.
- **API для Lua**: `Spring.GarbageCollectCtrl(itersPerBatch?, numStepsPerIter?, minStepsPerIter?, maxStepsPerIter?,
  minLoopRunTime?, maxLoopRunTime?, baseRunTimeMult?, baseMemLoadMult?)` — изменяет `SLuaGarbageCollectCtrl`
  текущего контекста; значения clamp'ятся к `>= 0` ([LuaUnsyncedCtrl.cpp:4485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4485) — `VERIFIED_SOURCE`).
- **Синхронизация**: `CollectGarbage` для synced-хэндла выполняется в контексте `luaContextData` с
  `LUA_CALL_IN_CHECK_NAMED(...::Synced)` и в synced-секции `SimFrame`; сам GC двигает состояние Lua, но
  использует unsynced `lguRNG` только для решения о пропуске (не влияет на `gsRNG`). Несмотря на это, изменения в
  памяти Lua-контекста могут влиять на слабые ссылки/финализаторы (`__gc` запрещён в synced через
  `newproxy`/`collectgarbage`); см. [../networking/desync.md](../networking/desync.md).

## 4. `LuaMemPool` и лимит памяти

- В `SpringApp::Init`: `LuaMemPool::InitStatic(configHandler->GetBool("UseLuaMemPools"))` (default `true`);
  при выполнении `InitStatic` создаётся shared pool и включается `LuaMemPool::enabled` ([SpringApp.cpp:113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L113), [LuaMemPool.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L73) — `VERIFIED_SOURCE`).
- `luaContextData` в конструкторе вызывает `LuaMemPool::AcquirePtr(sharedPool, stateOwned)`:
  - `CLuaHandle` передаёт `D(_name != "LuaIntro" && name != "LuaMenu", true)`: `sharedPool=true` для всех хэндлов,
    кроме `LuaIntro` и `LuaMenu` (им выдаётся отдельный пул из `gPools`), `stateOwned=true` — для всех `CLuaHandle`;
    контексты `LuaParser` могут создаваться без владельца/`stateOwned`;
  - для `sharedPool=false` берётся отдельный `LuaMemPool` из пула `gPools` под `gMutex`; `LuaMemPool::ReleasePtr`
    возвращает его индекс в `gIndcs` (кроме shared), а `gCount` отслеживает активные state-owned пулы.
  ([LuaHandle.cpp:147](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L147), [LuaMemPool.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L34), [LuaMemPool.h:44](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.h#L44) — `VERIFIED_SOURCE`).
- Реализация пула: `PassThroughPool<32, 4 * 1024 * 1024>` (32 бакета × 16 байт шаг; `BUCKET_STEP=16`,
  `INTERNAL_ALLOC_SIZE=512` байт) поверх `smmalloc`; при `UseLuaMemPools=false` `Alloc/Realloc/Free` идут через
  `::operator new`/`delete` (глобальный mimalloc/allocator) ([LuaMemPool.h:53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.h#L53), [LuaMemPool.cpp:102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L102) — `VERIFIED_SOURCE`).
- Аллокатор Lua (`spring_lua_alloc` в `rts/lib/lua/include/LuaUser.cpp:255`):
  - ведёт глобальные и per-context `SLuaAllocState` (`allocedBytes`, `numLuaAllocs`, `luaAllocTime`, `numLuaStates`);
  - при `nsize > osize` и `gLuaAllocState.allocedBytes > SLuaAllocLimit::MAX_ALLOC_BYTES` вызывает
    `spring_lua_alloc_log_error(lcd)` и возвращает `nullptr` → Lua выбрасывает OOM (`luaD_throw`), сообщение
    `[OOM] synced=%d {alloced,maximum}={...}bytes` буферизуется до `spring_lua_alloc_get_error`;
  - `CGame::Update` разбирает ошибки OOM, логирует `L_FATAL`, отправляет `CLIENT_NETLOG(..., LOG_LEVEL_FATAL, ...)`
    и при `[OOM] synced=1` выставляет `gu->globalQuit=true` (лучше перезапуск, чем продолжение desync)
    ([LuaUser.cpp:255](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L255), [LuaUser.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L272), [Game.cpp:1217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1217) — `VERIFIED_SOURCE`).
- `SLuaAllocLimit::MAX_ALLOC_BYTES_DEFAULT = 1536 MiB`; `CModInfo::Init` читает `system.LuaAllocLimit` из
  `gamedata/modrules.lua` (в MB) и умножает на `1<<20` ([LuaAllocState.h:8](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAllocState.h#L8), [ModInfo.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L212) — `VERIFIED_SOURCE`).
- Статистика `LuaMemPool::LogStats` вызывается в `~luaContextData`, если `owner != nullptr`; печатает
  `int+/int-/ext` аллокации, размеры, среднее/суммарное время аллокаций и сбрасывает `allocStats`. `spring_lua_alloc_update_stats`
  раз в `GAME_SPEED` кадров сбрасывает счётчики `numLuaAllocs`/`luaAllocTime` (`clearStatsFrame`), чтобы
  `GetLuaMemUsage` показывал свежие значения ([LuaContextData.h:49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L49), [LuaUser.cpp:335](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L335), [Game.cpp:1785](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1785) — `VERIFIED_SOURCE`).

## 5. Тюнинг и диагностика утечек

| Задача | Что делать | Основание |
|---|---|---|
| Снизить пики GC в synced-матче | Уменьшить `LuaGarbageCollectionRunTimeMult` (меньше мс на цикл) или использовать `/luagccontrol 0` (GC каждый кадр) / `1` (30 Гц) в зависимости от нагрузки; контролировать `luaGCControl` | `LuaHandle.cpp:75`, `UnsyncedGameCommands.cpp:1823` — `VERIFIED_SOURCE` |
| Ускорить GC при высокой памяти | Увеличить `LuaGarbageCollectionMemLoadMult` (сильнее зависит от загрузки; default 1.33) или уменьшить `LuaGarbageCollectionRunTimeMult` (короче, но чаще) | `LuaHandle.cpp:75` — `VERIFIED_SOURCE` |
| Настроить конкретный хэндл | `Spring.GarbageCollectCtrl(...)` из Lua (меняет `gcCtrl` только текущего `luaContextData`) | `LuaUnsyncedCtrl.cpp:4485` — `VERIFIED_SOURCE` |
| Найти утечку Lua | `Spring.GetLuaMemUsage()` (8 значений: handle/global/synced/unsynced KB и allocations), `LogStats` в логе при разрушении хэндла/`KillLua`, `ProfileDrawer` | `LuaUnsyncedRead.cpp:687`, `LuaMemPool.cpp:210` — `VERIFIED_SOURCE` |
| Понять OOM | Искать `[OOM]` в infolog; `MAX_ALLOC_BYTES` (1536 MiB default) и `LuaAllocLimit` в `modrules.lua`; для synced OOM движок завершает игру | `LuaUser.cpp:239`, `Game.cpp:1217` — `VERIFIED_SOURCE` |
| Отключить пулы Lua | `UseLuaMemPools=0` (диагностика; аллокации пойдут через глобальный allocator) | `SpringApp.cpp:113`, `LuaMemPool.cpp:102` — `VERIFIED_SOURCE` |
| Локализовать время GC | Tracy-зона `Lua::CollectGarbage::Synced/Unsynced`, `SCOPED`/`DbgTimingInfo(TIMING_GC,...)`, профилировщик `/debug` | `LuaHandle.cpp:4442` — `VERIFIED_SOURCE` |

**Типичные ошибки:**
- Вызов `collectgarbage()` в synced-гаджете — функция удалена, будет `attempt to call a nil value`.
- Ожидание, что GC выполнится во время долгого Lua-вызова — GC остановлен после каждого call-in; долгий
  callin накапливает мусор до следующего `CollectGarbage`.
- Хранение больших таблиц в `_G`/замыканиях без очистки ссылок — GC не освободит их; используйте
  `Spring.GetLuaMemUsage`/`LogStats`, обнуляйте ссылки.
- Слишком агрессивный `maxLoopRunTime`/`RunTimeMult` может увеличить время кадра и вызвать лаг/desync по времени
  (тайминги), хотя сам GC синхронизирован; проверяйте `synctest`/логи.

**Ограничения:**
- В `UseLuaMemPools=true` внутренние аллокации до 512 байт идут из `smmalloc`-пула, крупные — во внешний
  allocator (`::operator new`/mimalloc); фрагментация/удержание памяти пулом возможны до `Clear()`/уничтожения
  контекста; `LuaMemPool::Clear()` при shared pool вызывается при первом захвате (`sharedCount <= 1`) и может
  влиять на другие состояния, но `shared pool` не должен использоваться разными потоками одновременно
  ([LuaMemPool.cpp:57](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L57) — `VERIFIED_SOURCE`).
- Сборка/замеры производительности GC не выполнялись; все оценки времени — из кода/комментариев (`PARTIAL` для
  практических рекомендаций).

## Связанные материалы

- [Управление памятью: обзор](index.md)
- [Пулы и аллокаторы](pools-and-allocators.md)
- [Лимиты памяти](limits.md)
- [Lua: память и GC](../lua/memory-gc.md)
- [Производительность: оптимизация Lua](../performance/level2-lua.md)
- [Профилирование](../performance/profiling.md)

## Следующий шаг

Разберите, из каких пулов состоит `LuaMemPool` и как устроены остальные аллокаторы: [Пулы и аллокаторы](pools-and-allocators.md).

??? info "Источники и проверка достоверности"

    Исходники: `rts/Lua/LuaHandle.{h,cpp}`, `LuaHandleSynced.{h,cpp}`, `LuaContextData.h`, `LuaMemPool.{h,cpp}`,
    `LuaAllocState.h`, `LuaGarbageCollectCtrl.h`, `rts/lib/lua/include/LuaUser.{h,cpp}`, `rts/Game/Game.cpp`,
    `rts/Game/GameJobDispatcher.h`, `rts/Game/UnsyncedGameCommands.cpp`,
    `rts/Lua/LuaUnsyncedCtrl.cpp`, `rts/Lua/LuaUnsyncedRead.cpp`, `rts/Sim/Misc/ModInfo.cpp`,
    `rts/System/SpringApp.cpp`, `rts/System/Config/ConfigHandler.cpp`. Pinned commit
    `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    Утверждения о классах/константах — `VERIFIED_SOURCE`; практические рекомендации по тюнингу производительности
    не измерялись (`PARTIAL`).
