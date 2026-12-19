# Память, сборка мусора и лимиты

## Где живёт память Lua

Каждый `CLuaHandle` (`LuaRules` synced/unsynced, `LuaGaia` synced/unsynced, `LuaUI`, `LuaMenu`, `LuaIntro`) создаёт:

- `lua_State* L` — основной поток Lua;
- `lua_State* L_GC` — отдельный поток (`lua_newthread(L)`) для выполнения шагов GC движком;
- `luaContextData D` — контекст с аллокатором, правами, статистикой и настройками GC;
- `luaContextData.owner` указывает на handle, `synced` — synced/unsynced. [VERIFIED_SOURCE] ([LuaHandle.cpp:147-176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L147), [LuaContextData.h:28-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L28))

`LUA_OPEN` создаёт состояние через `lua_newstate(spring_lua_alloc, lcd)` — собственный аллокатор получает `luaContextData` как пользовательские данные. [VERIFIED_SOURCE] ([LuaInclude.h:220-222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaInclude.h#L220), [LuaHandle.cpp:165-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L165))

`luaContextData` содержит:

| Поле | Назначение |
|---|---|
| `owner`, `memPool`, `parser` | владелец-`CLuaHandle`, пул памяти, парсер (для `LuaParser`) |
| `luamutex` | мьютекс для блокировок Lua (в сборке `ENABLE_USERSTATE_LOCKS 0`, см. `luaconf.h`) |
| `synced`, `drawingEnabled`, `running` | флаги контекста/отрисовки/выполнения call-in |
| `fullCtrl`, `fullRead`, `ctrlTeam`, `readTeam`, `readAllyTeam`, `selectTeam` | права доступа |
| `allocState` | счётчики аллокаций этого состояния (`allocedBytes`, `numLuaAllocs`, `luaAllocTime`, `numLuaStates`) |
| `gcCtrl` | настройки шагов сборки мусора |

[VERIFIED_SOURCE] ([LuaContextData.h:78-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L78), [LuaAllocState.h:8-18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAllocState.h#L8), [LuaGarbageCollectCtrl.h:8-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGarbageCollectCtrl.h#L8))

## `LuaMemPool` и аллокатор

- Глобальный переключатель `UseLuaMemPools` (config var, default `true`) инициализирует `LuaMemPool::InitStatic(...)`; при выключении аллокатор использует обычные `operator new/delete`. [VERIFIED_SOURCE] ([SpringApp.cpp:113-113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L113), [SpringApp.cpp:243-246](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L243), [LuaMemPool.cpp:108-175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L108))
- Пул использует `PassThroughPool<32, 4 MiB>` (32 бакета шагом 16 байт, внутренний лимит 4 MiB на бакет/пул согласно `System/MemPoolTypes.h`); крупные аллокации уходят во внешний аллокатор. [VERIFIED_SOURCE] ([LuaMemPool.h:61-65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.h#L61), [MemPoolTypes.h:25-63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L25))
- `CLuaHandle` создаёт `luaContextData` с `sharedPool = (_name != "LuaIntro" && name != "LuaMenu")`: `LuaRules`/`LuaGaia` (их synced и unsynced handle) и `LuaUI` используют общий пул, а `LuaIntro`/`LuaMenu` — отдельные (комментарий: защита от `LoadingMT=1` и больших блоков от других состояний). [VERIFIED_SOURCE] ([LuaHandle.cpp:151-155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L151), [LuaMemPool.cpp:30-58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L30))
- `spring_lua_alloc` обновляет глобальную статистику `gLuaAllocState` и локальную `lcd->allocState`, делегирует выделение в `lcd->memPool->Realloc`, при освобождении вызывает `Free`. [VERIFIED_SOURCE] ([LuaUser.cpp:255-299](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L255))
- `LuaMemPool::LogStats` печатает статистику при удалении контекста (`~luaContextData`) в формате `[LuaMemPool::LogStats][handle=... (synced|unsynced)] ...` (в `luaHandle` destructor логируется при закрытии состояния). [VERIFIED_SOURCE] ([LuaContextData.h:52-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L52), [LuaMemPool.cpp:217-247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L217))

## Глобальный лимит памяти и OOM

- По умолчанию `SLuaAllocLimit::MAX_ALLOC_BYTES_DEFAULT = 1536 MiB` — **общий** лимит на суммарные аллокации всех Lua-состояний (`gLuaAllocState.allocedBytes`). [VERIFIED_SOURCE] ([LuaAllocState.h:8-18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAllocState.h#L8), [LuaUser.cpp:236-277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L236))
- Лимит можно переопределить в `gamedata/modrules.lua` в таблице `system.LuaAllocLimit` (в мегабайтах; `CModInfo::Init` умножает на `1 << 20`). [VERIFIED_SOURCE] ([ModInfo.cpp:211-212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L211))
- При попытке увеличить аллокацию сверх лимита `spring_lua_alloc` пишет диагностику `[OOM] synced=... {alloced,maximum}=...` в буфер и возвращает `nullptr`; `luaM_realloc_` вызывает `luaD_throw(L, LUA_ERRMEM)`. [VERIFIED_SOURCE] ([LuaUser.cpp:272-277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L272), [lmem.cpp:74-86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lmem.cpp#L74))
- Если ошибка происходит вне защищённого вызова и нет `errorJmp`, `luaD_throw` вызывает panic-функцию (в handle установлен `handlepanic`, выбрасывающий `content_error`) и в крайнем случае `exit(EXIT_FAILURE)`. [VERIFIED_SOURCE] ([ldo.cpp:94-107](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ldo.cpp#L94), [LuaHandle.cpp:140-143](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L140), [LuaHandle.cpp:175-176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L175))
- `CGame::Update` читает накопленный `SLuaAllocError`: сообщения логируются как `FATAL` и отправляются в сетевой лог; если в сообщении есть `[OOM] synced=1`, выставляется `gu->globalQuit` (принудительный перезапуск, чтобы не продолжать рассинхронизированную игру). [VERIFIED_SOURCE] ([Game.cpp:1214-1229](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1214))
- Если `LUA_ERRMEM` пойман в call-in'е, `RunCallInTraceback` вызывает `CollectGarbage(true)` и `KillActiveHandle(L)`, чтобы освободить память и удалить проблемный handle. [VERIFIED_SOURCE] ([LuaHandle.cpp:504-515](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L504))

> Практический вывод: один общий лимит на все состояния означает, что утечка в LuaUI может исчерпать бюджет и для synced-состояний; OOM в synced — критическая ситуация, ведущая к завершению игры/перезапуску.

## Сборка мусора (GC)

### Когда выполняется GC

- Движок **останавливает GC** (`lua_gc(state, LUA_GCSTOP, 0)`) после каждого `lua_pcall` в `RunCallInTraceback`: сборка не должна идти вне контролируемого окна. [VERIFIED_SOURCE] ([LuaHandle.cpp:398-405](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L398))
- GC выполняется в `CLuaHandle::CollectGarbage(bool forced)` через отдельный поток `L_GC`; `EventHandler::CollectGarbage` обходит все event-клиенты. [VERIFIED_SOURCE] ([LuaHandle.cpp:4442-4509](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4442), [EventHandler.cpp:641-645](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.cpp#L641))
- В обычном игровом цикле:
  - при `luaGCControl == 0` (по умолчанию) `eventHandler.CollectGarbage(false)` вызывается раз за sim-кадр (`CGame::Update`); [VERIFIED_SOURCE] ([Game.cpp:1817-1822](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1817))
  - timed job `EventHandler::CollectGarbage` на частоте `GAME_SPEED` (30 Гц) вызывает GC, если `luaGCControl == 1` или истёк `gcForcedDeltaTime`; это покрывает паузу/ускорение/отсутствие sim-кадров; [VERIFIED_SOURCE] ([Game.cpp:314-338](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L314))
  - во время загрузки/после `GamePreload` выполняется принудительный `eventHandler.CollectGarbage(true)`. [VERIFIED_SOURCE] ([Game.cpp:477-486](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L477))
- Команда `LuaGCControl [0|1]` переключает режим `0 = 1/f` и `1 = 30/s` (по описанию executor'а). [VERIFIED_SOURCE] ([UnsyncedGameCommands.cpp:1822-1843](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1822))
- `collectgarbage`/`gcinfo` **удалены в synced**; в unsynced стандартные функции доступны, но обычный GC уже управляется движком — не рассчитывайте на ручной `collectgarbage` как кросс-контекстный механизм. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:457-458](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L457))

### Пропуск и бюджет цикла

`CollectGarbage(forced)`:

1. Если `!forced`, вызывает `spring_lua_alloc_skip_gc(baseMemLoadMult)`: вероятность выполнения пропорциональна `baseMemLoadMult * allocedBytes / MAX_ALLOC_BYTES`; при низкой загрузке памяти GC может пропускаться. [VERIFIED_SOURCE] ([LuaHandle.cpp:4448-4449](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4448), [LuaUser.cpp:314-320](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L314))
2. Вычисляет допустимое время цикла `gcLoopRunTime` по `smoothstep(10,100, memoryMB) * baseRunTimeMult / gcSpeedFactor`, с ограничениями `minLoopRunTime`/`maxLoopRunTime`; `gcSpeedFactor` зависит от `gs->speedFactor`, `PreSimFrame`, `paused` (1..50). [VERIFIED_SOURCE] ([LuaHandle.cpp:4461-4474](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4461))
3. Делает `lua_gc(L_GC, LUA_GCSTEP, gcStepsPerIter)` в цикле до завершения шага, исчерпания `itersPerBatch` или времени; при завершении полного цикла и отсутствии освобождения памяти выходит. [VERIFIED_SOURCE] ([LuaHandle.cpp:4474-4489](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4474))
4. Адаптирует `numStepsPerIter` в пределах `minStepsPerIter..maxStepsPerIter`. [VERIFIED_SOURCE] ([LuaHandle.cpp:4499-4506](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4499))

### Настройки GC

`SLuaGarbageCollectCtrl` (значения по умолчанию): `itersPerBatch = INT_MAX`, `numStepsPerIter = 10`, `minStepsPerIter = 1`, `maxStepsPerIter = 10000`, `minLoopRunTime = 0`, `maxLoopRunTime = 100 ms`, `baseRunTimeMult = 0`, `baseMemLoadMult = 0`; при создании handle `baseMemLoadMult`/`baseRunTimeMult` берутся из config var'ов `LuaGarbageCollectionMemLoadMult` (default 1.33) и `LuaGarbageCollectionRunTimeMult` (default 5.0). [VERIFIED_SOURCE] ([LuaGarbageCollectCtrl.h:8-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGarbageCollectCtrl.h#L8), [LuaHandle.cpp:75-76](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L75), [LuaHandle.cpp:160-161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L160))

Функция `Spring.GarbageCollectCtrl(itersPerBatch, numStepsPerIter, minStepsPerIter, maxStepsPerIter, minLoopRunTime, maxLoopRunTime, baseRunTimeMult, baseMemLoadMult)` меняет настройки для **текущего** `luaContextData`; отсутствующие аргументы сохраняют прежние значения, отрицательные обнуляются. Доступна в контекстах с `LuaUnsyncedCtrl` (Rules/Gaia/UI), в отличие от Menu/Intro. [VERIFIED_SOURCE] ([LuaUnsyncedCtrl.cpp:4473-4502](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4473))

```lua
-- Пример: реже собирать мусор в LuaUI, ограничив цикл 20 мс
Spring.GarbageCollectCtrl(nil, nil, nil, nil, 0, 20, 5.0, 1.5)
```

## Диагностика памяти

- `Spring.GetLuaMemUsage()` возвращает 8 значений: `(handle KB, handle kilo-allocs, global KB, global kilo-allocs, unsyncedGlobal KB, unsyncedGlobal kilo-allocs, syncedGlobal KB, syncedGlobal kilo-allocs)`. [VERIFIED_SOURCE] ([LuaUnsyncedRead.cpp:674-722](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L674))
- `Spring.GetSyncedGCInfo(collectGC?)` возвращает footprint synced GC-потока в KB; при `true` выполняет `LUA_GCCOLLECT` (mark/sweep) и снова останавливает GC. Доступна в `LuaRules`/`LuaGaia` unsynced и `LuaUI`. [VERIFIED_SOURCE] ([LuaUnsyncedRead.cpp:5502-5527](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5502))
- Строки `[LuaMemPool::LogStats]` в логе содержат число аллокаций/байт по внутренним/внешним бакетам и время; полезны для поиска проблемного handle. [VERIFIED_SOURCE] ([LuaMemPool.cpp:217-247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L217))

## Типичные источники утечек и роста памяти

1. **Глобальные таблицы без очистки.** `GG`/`WG` и глобалы аддонов живут, пока живёт контекст; таблицы, куда добавляются записи каждый кадр (история, кэши без ограничения), растут бесконечно. [VERIFIED_SOURCE] ([gadgets.lua:61-84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L61), [widgets.lua:66-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L66))
2. **Замыкания и upvalues.** Функция-обработчик, сохранённая в глобальной таблице/очереди, удерживает все захваченные таблицы; удаляйте обработчики и таймеры при `Shutdown`/`RemoveWidget`/`RemoveGadget`.
3. **Отложенные вызовы.** `Script.DelayByFrames` держит функцию и аргументы в registry до кадра выполнения; массовое планирование больших замыканий на тысячи кадров удерживает память. [VERIFIED_SOURCE] ([LuaHandle.cpp:4696-4705](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4696))
4. **Корутины unit-скриптов.** Завершённые потоки удаляются из слабой таблицы `threads`, но ожидающие/спящие потоки удерживаются в `waitingFor*`/`sleepers` до возобновления; `Destroy` очищает их, а ошибки в потоках обрабатываются `WakeUp`. [VERIFIED_SOURCE] ([unit_script.lua:154-176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L154), [unit_script.lua:227-239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L227))
5. **Widgets с `GetConfigData`/`SetConfigData`.** Конфиг сохраняется в `LuaUI/Config/<modShortName>.lua`; большие данные конфигурации читаются/пишутся, но не являются утечкой; утечка — забытые таблицы виджета после `RemoveWidget`. [VERIFIED_SOURCE] ([widgets.lua:279-323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L279))
6. **`SYNCED` / `SendToUnsynced`.** Каждое обращение к `SYNCED` делает глубокую копию (до глубины 16), а частая отправка больших таблиц в unsynced создаёт нагрузку и временные аллокации; передавайте компактные данные. [VERIFIED_SOURCE] ([LuaSyncedTable.cpp:31-52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L31), [LuaUtils.cpp:109-123](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L109))
7. **Строки.** Lua интернирует строки; бесконечная генерация уникальных строк (логи, ключи с id) увеличивает таблицу строк до сборки. [VERIFIED_SOURCE] ([lstring.cpp:20-84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstring.cpp#L20))

## См. также

- [implementation.md](implementation.md) — устройство состояний и библиотек.
- [limitations.md](limitations.md) — лимиты стека/памяти и следствия float.
- [lua-cpp-interaction.md](lua-cpp-interaction.md) — как C++ создаёт и закрывает `lua_State`.
