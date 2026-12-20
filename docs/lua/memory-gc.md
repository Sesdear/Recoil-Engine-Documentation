# Память, сборка мусора и лимиты

Страница объясняет, как Recoil управляет памятью Lua: где хранятся данные, когда запускается сборщик мусора, какой общий лимит действует на все контексты и что делать при росте памяти. Она полезна, если гаджет или виджет со временем начинает «съедать» память или игра падает с ошибкой памяти.

## Что это такое

Каждый Lua-контекст (`LuaRules` synced/unsynced, `LuaGaia` synced/unsynced, `LuaUI`, `LuaMenu`, `LuaIntro`) — это отдельное состояние Lua со своим аллокатором и настройками сборки мусора (GC). При этом **лимит памяти общий** для всех состояний процесса.

**Сборщик мусора** (garbage collector, GC) освобождает таблицы, строки, замыкания и другие объекты Lua, на которые больше нет ссылок. В Recoil GC не работает в произвольный момент: движок останавливает его после каждого call-in и запускает шагами в контролируемом окне.

## Зачем это нужно

В RTS одновременно существуют тысячи юнитов и объектов, а Lua-код работает каждый кадр. Если виджет каждый кадр добавляет запись в таблицу истории, через час память закончится. Из-за общего лимита утечка в `LuaUI` может исчерпать бюджет и для synced-состояний; OOM в synced — критическая ситуация, ведущая к завершению игры/перезапуску.

## Как устроена память

### Где живёт память Lua

Каждый `CLuaHandle` (`LuaRules` synced/unsynced, `LuaGaia` synced/unsynced, `LuaUI`, `LuaMenu`, `LuaIntro`) создаёт:

- `lua_State* L` — основной поток Lua;
- `lua_State* L_GC` — отдельный поток (`lua_newthread(L)`) для выполнения шагов GC движком;
- `luaContextData D` — контекст с аллокатором, правами, статистикой и настройками GC;
- `luaContextData.owner` указывает на handle, `synced` — synced/unsynced. [VERIFIED_SOURCE]

`LUA_OPEN` создаёт состояние через `lua_newstate(spring_lua_alloc, lcd)` — собственный аллокатор получает `luaContextData` как пользовательские данные. [VERIFIED_SOURCE]

`luaContextData` хранит:

| Поле | Назначение |
|---|---|
| `owner`, `memPool`, `parser` | владелец-`CLuaHandle`, пул памяти, парсер (для `LuaParser`) |
| `luamutex` | мьютекс для блокировок Lua (в сборке `ENABLE_USERSTATE_LOCKS 0`, см. `luaconf.h`) |
| `synced`, `drawingEnabled`, `running` | флаги контекста/отрисовки/выполнения call-in |
| `fullCtrl`, `fullRead`, `ctrlTeam`, `readTeam`, `readAllyTeam`, `selectTeam` | права доступа |
| `allocState` | счётчики аллокаций этого состояния (`allocedBytes`, `numLuaAllocs`, `luaAllocTime`, `numLuaStates`) |
| `gcCtrl` | настройки шагов сборки мусора |

[VERIFIED_SOURCE]

### Глобальный лимит памяти и OOM

- По умолчанию `SLuaAllocLimit::MAX_ALLOC_BYTES_DEFAULT = 1536 MiB` — **общий** лимит на суммарные аллокации всех Lua-состояний (`gLuaAllocState.allocedBytes`). [VERIFIED_SOURCE]
- Лимит можно переопределить в `gamedata/modrules.lua` в таблице `system.LuaAllocLimit` (в мегабайтах; `CModInfo::Init` умножает на `1 << 20`). [VERIFIED_SOURCE]
- При попытке увеличить аллокацию сверх лимита `spring_lua_alloc` пишет диагностику `[OOM] synced=... {alloced,maximum}=...` в буфер и возвращает `nullptr`; `luaM_realloc_` вызывает `luaD_throw(L, LUA_ERRMEM)`. [VERIFIED_SOURCE]
- Если ошибка происходит вне защищённого вызова и нет `errorJmp`, `luaD_throw` вызывает panic-функцию (в handle установлен `handlepanic`, выбрасывающий `content_error`) и в крайнем случае `exit(EXIT_FAILURE)`. [VERIFIED_SOURCE]
- `CGame::Update` читает накопленный `SLuaAllocError`: сообщения логируются как `FATAL` и отправляются в сетевой лог; если в сообщении есть `[OOM] synced=1`, выставляется `gu->globalQuit` (принудительный перезапуск, чтобы не продолжать рассинхронизированную игру). [VERIFIED_SOURCE]
- Если `LUA_ERRMEM` пойман в call-in'е, `RunCallInTraceback` вызывает `CollectGarbage(true)` и `KillActiveHandle(L)`, чтобы освободить память и удалить проблемный handle. [VERIFIED_SOURCE]

> Практический вывод: один общий лимит на все состояния означает, что утечка в LuaUI может исчерпать бюджет и для synced-состояний; OOM в synced — критическая ситуация, ведущая к завершению игры/перезапуску.

### Сборка мусора (GC)

#### Когда выполняется GC

- Движок **останавливает GC** (`lua_gc(state, LUA_GCSTOP, 0)`) после каждого `lua_pcall` в `RunCallInTraceback`: сборка не должна идти вне контролируемого окна. [VERIFIED_SOURCE]
- GC выполняется в `CLuaHandle::CollectGarbage(bool forced)` через отдельный поток `L_GC`; `EventHandler::CollectGarbage` обходит все event-клиенты. [VERIFIED_SOURCE]
- В обычном игровом цикле:
  - при `luaGCControl == 0` (по умолчанию) `eventHandler.CollectGarbage(false)` вызывается раз за sim-кадр (`CGame::Update`); [VERIFIED_SOURCE]
  - timed job `EventHandler::CollectGarbage` на частоте `GAME_SPEED` (30 Гц) вызывает GC, если `luaGCControl == 1` или истёк `gcForcedDeltaTime`; это покрывает паузу/ускорение/отсутствие sim-кадров; [VERIFIED_SOURCE]
  - во время загрузки/после `GamePreload` выполняется принудительный `eventHandler.CollectGarbage(true)`. [VERIFIED_SOURCE]
- Команда `LuaGCControl [0|1]` переключает режим `0 = 1/f` и `1 = 30/s` (по описанию executor'а). [VERIFIED_SOURCE]
- `collectgarbage`/`gcinfo` **удалены в synced**; в unsynced стандартные функции доступны, но обычный GC уже управляется движком — не рассчитывайте на ручной `collectgarbage` как кросс-контекстный механизм. [VERIFIED_SOURCE]

#### Пропуск и бюджет цикла

`CollectGarbage(forced)`:

1. Если `!forced`, вызывает `spring_lua_alloc_skip_gc(baseMemLoadMult)`: вероятность выполнения пропорциональна `baseMemLoadMult * allocedBytes / MAX_ALLOC_BYTES`; при низкой загрузке памяти GC может пропускаться. [VERIFIED_SOURCE]
2. Вычисляет допустимое время цикла `gcLoopRunTime` по `smoothstep(10,100, memoryMB) * baseRunTimeMult / gcSpeedFactor`, с ограничениями `minLoopRunTime`/`maxLoopRunTime`; `gcSpeedFactor` зависит от `gs->speedFactor`, `PreSimFrame`, `paused` (1..50). [VERIFIED_SOURCE]
3. Делает `lua_gc(L_GC, LUA_GCSTEP, gcStepsPerIter)` в цикле до завершения шага, исчерпания `itersPerBatch` или времени; при завершении полного цикла и отсутствии освобождения памяти выходит. [VERIFIED_SOURCE]
4. Адаптирует `numStepsPerIter` в пределах `minStepsPerIter..maxStepsPerIter`. [VERIFIED_SOURCE]

#### Настройки GC

`SLuaGarbageCollectCtrl` (значения по умолчанию): `itersPerBatch = INT_MAX`, `numStepsPerIter = 10`, `minStepsPerIter = 1`, `maxStepsPerIter = 10000`, `minLoopRunTime = 0`, `maxLoopRunTime = 100 ms`, `baseRunTimeMult = 0`, `baseMemLoadMult = 0`; при создании handle `baseMemLoadMult`/`baseRunTimeMult` берутся из config var'ов `LuaGarbageCollectionMemLoadMult` (default 1.33) и `LuaGarbageCollectionRunTimeMult` (default 5.0). [VERIFIED_SOURCE]

Функция `Spring.GarbageCollectCtrl(itersPerBatch, numStepsPerIter, minStepsPerIter, maxStepsPerIter, minLoopRunTime, maxLoopRunTime, baseRunTimeMult, baseMemLoadMult)` меняет настройки для **текущего** `luaContextData`; отсутствующие аргументы сохраняют прежние значения, отрицательные обнуляются. Доступна в контекстах с `LuaUnsyncedCtrl` (Rules/Gaia/UI), в отличие от Menu/Intro. [VERIFIED_SOURCE]

```lua
-- Пример: реже собирать мусор в LuaUI, ограничив цикл 20 мс
Spring.GarbageCollectCtrl(nil, nil, nil, nil, 0, 20, 5.0, 1.5)
```

### Диагностика памяти

- `Spring.GetLuaMemUsage()` возвращает 8 значений: `(handle KB, handle kilo-allocs, global KB, global kilo-allocs, unsyncedGlobal KB, unsyncedGlobal kilo-allocs, syncedGlobal KB, syncedGlobal kilo-allocs)`. [VERIFIED_SOURCE]
- `Spring.GetSyncedGCInfo(collectGC?)` возвращает footprint synced GC-потока в KB; при `true` выполняет `LUA_GCCOLLECT` (mark/sweep) и снова останавливает GC. Доступна в `LuaRules`/`LuaGaia` unsynced и `LuaUI`. [VERIFIED_SOURCE]
- Строки `[LuaMemPool::LogStats]` в логе содержат число аллокаций/байт по внутренним/внешним бакетам и время; полезны для поиска проблемного handle. [VERIFIED_SOURCE]

## Практические рекомендации

### Типичные источники утечек и роста памяти

1. **Глобальные таблицы без очистки.** `GG`/`WG` и глобалы аддонов живут, пока живёт контекст; таблицы, куда добавляются записи каждый кадр (история, кэши без ограничения), растут бесконечно. [VERIFIED_SOURCE]
2. **Замыкания и upvalues.** Функция-обработчик, сохранённая в глобальной таблице/очереди, удерживает все захваченные таблицы; удаляйте обработчики и таймеры при `Shutdown`/`RemoveWidget`/`RemoveGadget`.
3. **Отложенные вызовы.** `Script.DelayByFrames` держит функцию и аргументы в registry до кадра выполнения; массовое планирование больших замыканий на тысячи кадров удерживает память. [VERIFIED_SOURCE]
4. **Корутины unit-скриптов.** Завершённые потоки удаляются из слабой таблицы `threads`, но ожидающие/спящие потоки удерживаются в `waitingFor*`/`sleepers` до возобновления; `Destroy` очищает их, а ошибки в потоках обрабатываются `WakeUp`. [VERIFIED_SOURCE]
5. **Widgets с `GetConfigData`/`SetConfigData`.** Конфиг сохраняется в `LuaUI/Config/<modShortName>.lua`; большие данные конфигурации читаются/пишутся, но не являются утечкой; утечка — забытые таблицы виджета после `RemoveWidget`. [VERIFIED_SOURCE]
6. **`SYNCED` / `SendToUnsynced`.** Каждое обращение к `SYNCED` делает глубокую копию (до глубины 16), а частая отправка больших таблиц в unsynced создаёт нагрузку и временные аллокации; передавайте компактные данные. [VERIFIED_SOURCE]
7. **Строки.** Lua интернирует строки; бесконечная генерация уникальных строк (логи, ключи с id) увеличивает таблицу строк до сборки. [VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Память процесса растёт весь матч | Таблица истории/кэш пополняется каждый кадр и не очищается. | Ограничьте размер или очищайте при `Shutdown`/`RemoveWidget`; проверяйте `Spring.GetLuaMemUsage()`. |
| `attempt to call global 'collectgarbage' (a nil value)` в synced | `collectgarbage`/`gcinfo` удалены в synced. | Не управляйте GC вручную; используйте `Spring.GarbageCollectCtrl` в доступных контекстах. |
| OOM и закрытие игры | Общий лимит `system.LuaAllocLimit` исчерпан, особенно при `[OOM] synced=1`. | Ищите утечку по `[LuaMemPool::LogStats]`; повышайте лимит только осознанно. |
| GC пропускается, память не освобождается | При низкой загрузке памяти `CollectGarbage(false)` может пропускаться. | Это штатное поведение; при реальной проблеме смотрите утечки, а не ручной `collectgarbage`. |
| `Spring.GarbageCollectCtrl` падает с ошибкой | Функция доступна только в Rules/Gaia/UI (нужен `LuaUnsyncedCtrl`). | Проверяйте `if Spring.GarbageCollectCtrl then ... end`. |
| Виджет после удаления оставляет память | Замыкания/таблицы виджета всё ещё удерживаются глобальной таблицей. | Очищайте ссылки при `Shutdown`; не храните виджет в глобальных таблицах без необходимости. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Пул памяти.** Глобальный переключатель `UseLuaMemPools` (config var, default `true`) вызывает `LuaMemPool::InitStatic(...)`; при выключении аллокатор использует обычные `operator new/delete`. Пул — `PassThroughPool<32, 4 MiB>` (32 бакета шагом 16 байт, внутренний лимит 4 MiB на бакет/пул), крупные аллокации уходят во внешний аллокатор. `CLuaHandle` создаёт `luaContextData` с `sharedPool = (_name != "LuaIntro" && name != "LuaMenu")`: `LuaRules`/`LuaGaia` и `LuaUI` используют общий пул, `LuaIntro`/`LuaMenu` — отдельные (защита от `LoadingMT=1` и больших блоков от других состояний).

    **Аллокатор.** `spring_lua_alloc` обновляет глобальную статистику `gLuaAllocState` и локальную `lcd->allocState`, делегирует выделение в `lcd->memPool->Realloc`, при освобождении вызывает `Free`. `LuaMemPool::LogStats` печатает статистику при удалении контекста (`~luaContextData`) в формате `[LuaMemPool::LogStats][handle=... (synced|unsynced)] ...`.

    **OOM.** При превышении `gLuaAllocState.allocedBytes > maximum` `spring_lua_alloc` пишет `[OOM] synced=... {alloced,maximum}=...` в буфер и возвращает `nullptr`; `luaM_realloc_` вызывает `luaD_throw(L, LUA_ERRMEM)`. Без `errorJmp` срабатывает `handlepanic` (исключение `content_error`) или `exit(EXIT_FAILURE)`. `CGame::Update` читает `SLuaAllocError`, логирует `FATAL` и при `[OOM] synced=1` ставит `gu->globalQuit`.

    **GC.** `RunCallInTraceback` после `lua_pcall` вызывает `lua_gc(L, LUA_GCSTOP, 0)`. `CLuaHandle::CollectGarbage(forced)` работает через `L_GC = lua_newthread(L)`: при `!forced` проверяет `spring_lua_alloc_skip_gc(baseMemLoadMult)`, считает `gcLoopRunTime` (`smoothstep(10,100,memoryMB) * baseRunTimeMult / gcSpeedFactor`), крутит `lua_gc(L_GC, LUA_GCSTEP, gcStepsPerIter)` до лимита времени/итераций и адаптирует `numStepsPerIter`. `EventHandler::CollectGarbage` обходит все event-клиенты; `luaGCControl == 0` — раз в sim-кадр, `1` — timed job 30 Гц.

    **`LUA_OPEN`/`GetLuaContextData`.** `LUA_OPEN(&D)` вызывает `lua_newstate(spring_lua_alloc, &D)`; `GetLuaContextData(L)` достаёт указатель из `G(L)->ud`. `luaContextData` также хранит рендер-ресурсы (`LuaShaders`, `LuaTextures`, `LuaFBOs`, `LuaVBOs`, `LuaVAOs`, `CLuaDisplayLists`). `ENABLE_USERSTATE_LOCKS == 0`, поэтому `luai_userstateopen/close/thread` фактически no-op.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Состояния и `luaContextData`: [LuaHandle.cpp:147-176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L147), [LuaContextData.h:28-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L28), [LuaInclude.h:220-222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaInclude.h#L220), [LuaHandle.cpp:165-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L165), [LuaContextData.h:78-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L78), [LuaAllocState.h:8-18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAllocState.h#L8), [LuaGarbageCollectCtrl.h:8-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGarbageCollectCtrl.h#L8).
    - Пулы и аллокатор: [SpringApp.cpp:113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L113), [SpringApp.cpp:243-246](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L243), [LuaMemPool.cpp:108-175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L108), [LuaMemPool.h:61-65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.h#L61), [MemPoolTypes.h:25-63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L25), [LuaHandle.cpp:151-155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L151), [LuaMemPool.cpp:30-58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L30), [LuaUser.cpp:255-299](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L255), [LuaContextData.h:52-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L52), [LuaMemPool.cpp:217-247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L217).
    - Лимит и OOM: [LuaAllocState.h:8-18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAllocState.h#L8), [LuaUser.cpp:236-277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L236), [ModInfo.cpp:211-212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L211), [LuaUser.cpp:272-277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L272), [lmem.cpp:74-86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lmem.cpp#L74), [ldo.cpp:94-107](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ldo.cpp#L94), [LuaHandle.cpp:140-143](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L140), [LuaHandle.cpp:175-176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L175), [Game.cpp:1214-1229](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1214), [LuaHandle.cpp:504-515](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L504).
    - GC: [LuaHandle.cpp:398-405](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L398), [LuaHandle.cpp:4442-4509](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4442), [EventHandler.cpp:641-645](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.cpp#L641), [Game.cpp:1817-1822](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1817), [Game.cpp:314-338](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L314), [Game.cpp:477-486](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L477), [UnsyncedGameCommands.cpp:1822-1843](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1822), [LuaHandleSynced.cpp:457-458](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L457), [LuaHandle.cpp:4448-4449](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4448), [LuaUser.cpp:314-320](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L314), [LuaHandle.cpp:4461-4474](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4461), [LuaHandle.cpp:4474-4489](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4474), [LuaHandle.cpp:4499-4506](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4499), [LuaGarbageCollectCtrl.h:8-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGarbageCollectCtrl.h#L8), [LuaHandle.cpp:75-76](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L75), [LuaHandle.cpp:160-161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L160), [LuaUnsyncedCtrl.cpp:4473-4502](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4473).
    - Диагностика: [LuaUnsyncedRead.cpp:674-722](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L674), [LuaUnsyncedRead.cpp:5502-5527](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5502), [LuaMemPool.cpp:217-247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L217).
    - Утечки: [gadgets.lua:61-84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L61), [widgets.lua:66-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L66), [LuaHandle.cpp:4696-4705](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4696), [unit_script.lua:154-176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L154), [unit_script.lua:227-239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L227), [widgets.lua:279-323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L279), [LuaSyncedTable.cpp:31-52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L31), [LuaUtils.cpp:109-123](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L109), [lstring.cpp:20-84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstring.cpp#L20).
    - Потоки и мьютексы: [luaconf.h:736-755](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L736), [LuaUser.cpp:84-188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L84), [LuaContextData.h:28-115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L28), [lstate.h:94-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstate.h#L94), [LuaParser.cpp:115-135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaParser.cpp#L115), [LuaInclude.h:216-222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaInclude.h#L216).

## Связанные материалы

- [implementation.md](implementation.md) — устройство состояний и библиотек.
- [limitations.md](limitations.md) — лимиты стека/памяти и следствия float.
- [lua-cpp-interaction.md](lua-cpp-interaction.md) — как C++ создаёт и закрывает `lua_State`.
- [debugging-performance.md](debugging-performance.md) — диагностика памяти и профилирование.

## Следующий шаг

Перейдите к [обзору Lua-контекстов Recoil](contexts-overview.md).

<div class="lesson-nav" markdown>

[← Назад: модули и ошибки](modules-errors.md){ .md-button }

[Далее: обзор контекстов →](contexts-overview.md){ .md-button .md-button--primary .lesson-next }

</div>
