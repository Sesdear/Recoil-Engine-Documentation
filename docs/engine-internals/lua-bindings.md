# Lua-биндинги и контексты

Страница описывает контексты Lua в Recoil Engine (`LuaRules`, `LuaGaia`, `LuaUI`, `LuaMenu`, `LuaIntro`), классы `CLuaHandle`/`CSplitLuaHandle`/`CUnsyncedLuaHandle`/`CSyncedLuaHandle`, регистрацию API через `PushEntries`/`REGISTER_LUA_CFUNC` и ограничения synced-состояния. Она нужна C++-разработчику, который добавляет Lua API или разбирается с правами/контекстом/ошибками Lua-вызова.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Практическое добавление функции — в [../engine-development/adding-lua-api.md](../engine-development/adding-lua-api.md), память/GC — в [../memory-management/lua-gc.md](../memory-management/lua-gc.md).

## 1. Контексты (хэндлы) Lua

| Хэндл | Класс | Файлы | Order | Synced | Права/особенности | Источник |
|---|---|---|---:|---|---|---|
| LuaRules | `CLuaRules : CSplitLuaHandle` | `LuaRules/main.lua` (synced), `LuaRules/draw.lua` (unsynced), VFS `MOD BASE` | 100 / unsynced 1100 | да + unsynced | `fullCtrl/fullRead=true`, selectTeam=`AllAccessTeam`, `Script.PermitHelperAIs` | [LuaRules.cpp:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L38), [LuaHandle.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L18) |
| LuaGaia | `CLuaGaia : CSplitLuaHandle` | `LuaGaia/main.lua`, `LuaGaia/draw.lua`, VFS `MOD MAP_BASE` | 300 / 1300 | да + unsynced | Загружается только при `gs->useLuaGaia` и наличии файлов в Map; selectTeam=`teamHandler.GaiaTeamID()` | [LuaGaia.cpp:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18), [LuaGaia.cpp:58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L58) |
| LuaUI | `CLuaUI : CLuaHandle` | `luaui.lua` если есть, иначе `LuaUI/main.lua` (VFS `MOD`, в devMode `RAW_FIRST`) | 2000 | нет | `userMode=true`, «widget»-call-in'ы, `LuaSocketEnabled`; получает права через `UpdateTeams`/`CallAsTeam` | [LuaUI.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73) |
| LuaMenu | `CLuaMenu : CLuaHandle` | `LuaMenu/main.lua` | 4000 | нет | `userMode=true`, `LoadUnsyncedCtrlFunctions`/`LoadUnsyncedReadFunctions` (урезанный набор), `LuaSocketEnabled`, доступ к `Spring.Restart`/`Reload`/`Quit`/`Start` | [LuaMenu.cpp:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L55) |
| LuaIntro | `CLuaIntro : CLuaHandle` | `LuaIntro/main.lua` | 3000 | нет | `userMode=true`, вызывается во время загрузки в главном потоке с secondary GL-контекстом; `RemoveSomeOpenGLFunctions` | [LuaIntro.cpp:53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L53), [LuaIntro.cpp:101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L101), [LoadScreen.cpp:138](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L138) |

### 1.1 Как устроены `CSplitLuaHandle` и общие контексты

- `CSplitLuaHandle` создаёт два `CLuaHandle`: `syncedLuaHandle` (order) и `unsyncedLuaHandle` (order+1), связывает их через `base`; оба регистрируются в `eventHandler` (synced/unsynced).
- Исходные файлы загружаются в `InitSynced`/`InitUnsynced` через `LoadFile(file, GetInitFileModes())`; оба `Init` включают `LuaLibs::OpenSynced`/`OpenUnsynced` и набор модулей (`LuaContextData`, `LuaSyncedCtrl`, `LuaUnsyncedCtrl`, `LuaSyncedRead`, `LuaUnsyncedRead`, `LuaUnitDefs`, `LuaWeaponDefs`, `LuaFeatureDefs`, `LuaVFS`, `LuaOpenGL` (unsynced), `LuaConst*`, `LuaInterCall`, и т.д.).
- `LuaRules::AddSyncedCode`/`AddUnsyncedCode` добавляют специфичные функции (`Script.PermitHelperAIs`, `Spring.UnitRendering`/`FeatureRendering` в unsynced) ([LuaRules.cpp:81](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L81) — `VERIFIED_SOURCE`).

## 2. Диаграмма классов

```mermaid
classDiagram
  CEventClient <|-- CLuaHandle
  CLuaHandle : lua_State* L
  CLuaHandle : lua_State* L_GC
  CLuaHandle : luaContextData& D
  CLuaHandle : lua_State* GetLuaState()
  CLuaHandle : bool RunCallInTraceback(...)
  CLuaHandle : bool HasCallIn(L, name)
  CLuaHandle : CollectGarbage(bool)
  CLuaHandle <|-- CUnsyncedLuaHandle
  CLuaHandle <|-- CSyncedLuaHandle
  CSplitLuaHandle *-- CSyncedLuaHandle
  CSplitLuaHandle *-- CUnsyncedLuaHandle
  CSplitLuaHandle <|-- CLuaRules
  CSplitLuaHandle <|-- CLuaGaia
  CLuaHandle <|-- CLuaUI
  CLuaHandle <|-- CLuaMenu
  CLuaHandle <|-- CLuaIntro
```

- `luaContextData` (в `CLuaHandle::D`) содержит `owner`, `luamutex`, `memPool`, `parser`, `synced`,
  `drawingEnabled`, `running`, права (`fullCtrl`, `fullRead`, `ctrlTeam`, `readTeam`, `readAllyTeam`, `selectTeam`),
  `allocState`, `gcCtrl` и (в графических сборках) объекты `LuaShaders`, `LuaTextures`, `LuaAtlasTextures`, `LuaFBOs`,
  `LuaRBOs`, `LuaVBOs`, `LuaVAOs`, `CLuaDisplayLists`, `GLMatrixStateTracker` ([LuaContextData.h:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L31) — `VERIFIED_SOURCE`).
- В конструкторе `CLuaHandle`:
  `D.owner=this; D.synced=_synced; D.gcCtrl.base* = config...; L = LUA_OPEN(&D); L_GC = lua_newthread(L);`
  (отдельный coroutine/поток для GC), ссылка на `L_GC` хранится в registry (`luaL_ref`), регистрируется
  `debug.traceback` как error handler, `lua_atpanic(L, handlepanic)`, Tracy Lua при `TRACY_ENABLE`
  ([LuaHandle.cpp:147](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L147) — `VERIFIED_SOURCE`).
- `LuaMemPool` выбирается в `luaContextData`: общий пул (`sharedPool=true`) для большинства хэндлов, кроме
  `LuaIntro`/`LuaMenu`; `LuaRules`/`LuaGaia`/`LuaUI` имеют state-owned пул (`stateOwned=true`). Подробности —
  [../memory-management/lua-gc.md](../memory-management/lua-gc.md).

## 3. Регистрация API (bindings)

Общая схема модуля биндингов (например `LuaUnsyncedRead`, `LuaSyncedCtrl`, `LuaConstEngine`):

```cpp
// .h
class LuaUnsyncedRead {
public:
    static bool PushEntries(lua_State* L);
    static int GetReplayFilePath(lua_State* L);
    // ...
};

// .cpp
bool LuaUnsyncedRead::PushEntries(lua_State* L) {
    REGISTER_LUA_CFUNC(GetReplayFilePath); // = LuaPushRawNamedCFunc(L, "GetReplayFilePath", func)
    // ...
    return true;
}

int LuaUnsyncedRead::GetReplayFilePath(lua_State* L) {
    // luaL_check* / lua_push*; вернуть количество значений на стеке
}
```

- `REGISTER_LUA_CFUNC(func)` / `REGISTER_NAMED_LUA_CFUNC(name, func)` / `REGISTER_SCOPED_LUA_CFUNC(scope,
  func)` определены в `rts/Lua/LuaUtils.h:372` и вызывают `LuaPushRawNamedCFunc`/`LuaPushNamedCFunc`; функции
  складываются в текущую таблицу (`Spring`, `Engine`, `Game`, `Script`, ...) через `AddEntriesToTable(L, name,
  PushEntries)` ([LuaUtils.h:340](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.h#L340) — `VERIFIED_SOURCE`).
- Где регистрируется модуль:
  - обычный unsynced `CLuaHandle` (`CUnsyncedLuaHandle::Init`, [LuaHandleSynced.cpp:85](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L85)):
    `LuaSyncedRead`, `LuaUnsyncedCtrl`, `LuaUnsyncedRead`, `LuaUICommand`, `LuaOpenGL`, `LuaConst*`, `LuaVFS`,
    `LuaZipFile*`, `LuaArchive`, `UnitDefs/WeaponDefs/FeatureDefs`, `LuaInterCall::PushEntriesUnsynced`,
    `LuaScream`;
  - synced `CSyncedLuaHandle::Init` ([LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)):
    `LuaUnsyncedCtrl`, `LuaSyncedCtrl`, `LuaSyncedRead`, `LuaInterCall::PushEntriesSynced`, `LuaVFS::PushSynced`,
    и т.д.;
  - `LuaUI` (unsynced) имеет собственный набор (включая `LuaSyncedRead`, `LuaUnsyncedCtrl`, `LuaUnsyncedRead`,
    `LuaUICommand`, `LuaDebugExtra`, `LuaOpenGL`, `LuaVFSDownload`), см. [LuaUI.cpp:117](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L117);
  - `LuaMenu`/`LuaIntro` имеют урезанные ручные списки (`LoadUnsyncedCtrlFunctions`, `LoadUnsyncedReadFunctions`,
    `LoadLuaMenuFunctions`) — нельзя считать, что им доступен весь `Spring.*` ([LuaMenu.cpp:77](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L77) — `VERIFIED_SOURCE`).
- Глобальные таблицы `Engine`, `Platform`, `Game`, `CMD`, `CMDTYPE`, `COB`, `SFX`, `GL`, `gl`, `VFS`, `LOG`
  заполняются соответствующими `LuaConst*`/`LuaVFS`/`LuaOpenGL` модулями; `Engine.FeatureSupport` — словарь
  булевых/числовых флагов для совместимости версий (`LuaConstEngine.cpp:59`), `Engine.version` = sync-версия.

## 4. Безопасность/детерминизм synced-состояния

В `CSyncedLuaHandle::Init`:

- `LuaLibs::OpenSynced(L, true)`; удалены/заменены опасные глобалы: `dofile`, `loadfile`, `loadlib`, `require`,
  `rawequal`, `rawget`, `rawset`, `newproxy`, `gcinfo`, `collectgarbage`; `loadstring` заменён на
  `CLuaHandle::LoadStringData`; `pairs`/`next` заменены на `SyncedPairs`/`SyncedNext`; `math.random`/
  `randomseed` — на `SyncedRandom`/`SyncedRandomSeed` (используют `gsRNG`) ([LuaHandleSynced.cpp:444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L444), [LuaHandleSynced.cpp:468](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L468) — `VERIFIED_SOURCE`).
- `LuaSyncedTable` (`SYNCED` proxy): при чтении из synced-`_G` копирует значения в unsynced-состояние; копирует
  только nil/bool/number/string/table (рекурсивно), запрещает запись/доступ к метатаблице (`Attempt to write to
  SYNCED table`) и не копирует функции; каждое чтение делает копию (медленно) ([LuaSyncedTable.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L16) — `VERIFIED_SOURCE`).
- `SendToUnsynced(...)` из synced Lua проверяет типы аргументов (nil/bool/number/string/table) и вызывает
  unsynced `RecvFromSynced` (таблицы копируются/чистятся от метатаблиц через `LuaUtils::CopyData`); функции,
  потоки, userdata запрещены ([LuaHandleSynced.cpp:2035](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035) — `VERIFIED_SOURCE`).
- `LuaInterCall`: таблицы `Script.LuaRules`, `Script.LuaGaia` (synced/unsynced) и `Script.LuaUI` реализованы
  через userdata с метатаблицей `__index`/`__call`; `Script.LuaRules.Func(args)` вызывает `XCall` на
  соответствующем хэндле (в synced-контексте — synced-сторона, в unsynced — unsynced), `__metatable="can't touch
  this"` ([LuaInterCall.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L52) — `VERIFIED_SOURCE`).
- Глобальная функция `CallAsTeam(teamID|options, func, ...)` (не `Spring.CallAsTeam`) временно выставляет
  `ctrl/read/select`-права, вызывает `lua_pcall` и восстанавливает права; см.
  [../multiplayer/security.md](../multiplayer/security.md) (это не повышение привилегий, а переключение
  видимости/управления).

## 5. Обработка ошибок и call-in

- `CLuaHandle::RunCallInTraceback(L, hs, inArgs, outArgs, errFuncIndex, popErrFunc)`:
  - `ScopedDisableFpuExceptions` — не сигналить FP-исключения в пользовательском Lua;
  - `ScopedLuaCall` увеличивает `running` в `luaContextData`, сохраняет matrix state для `LuaOpenGL`, вызывает
    `lua_pcall(state, nInArgs, nOutArgs, errFuncIdx)` с traceback-функцией из registry, затем **останавливает
    сборщик мусора** `lua_gc(state, LUA_GCSTOP, 0)` (GC выполняется отдельно, см. ниже);
  - при ошибке логирует сообщение и traceback, увеличивает `callinErrors` (для `LUA_ERRRUN`); в synced-контексте
    ошибка не должна менять симуляцию;
  - `CheckStack()` предупреждает, если после вызова на стеке остались значения, и очищает стек.
  ([LuaHandle.cpp:354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L354), [LuaHandle.cpp:288](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L288) — `VERIFIED_SOURCE`).
- `handlepanic` (`LuaHandle.cpp:140`) — panic-handler Lua: бросает `content_error` с текстом сообщения паники
  (`luaL_optsstring(L, 1, "lua paniced")`), а не вызывает `exit()`; регистрируется через
  `lua_atpanic(L, handlepanic)` в конструкторе (`LuaHandle.cpp:176`; комментарий в коде — «prevent lua from
  calling c's exit()») ([LuaHandle.cpp:140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L140), [LuaHandle.cpp:176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L176) — `VERIFIED_SOURCE`).
- `LUA_CALL_IN_CHECK`/`LUA_CALL_IN_CHECK_NAMED` (в `rts/Lua/LuaCallInCheck.h`) проверяют допустимость вызова
  call-in/call-out (например, `CollectGarbage` synced/unsynced, запрет вызовов из неверного контекста);
  `LuaHandleSynced.cpp` использует `LUA_CALL_IN_CHECK_NAMED(L, ...)`.
- Для API-функций используются макросы `luaL_check*`/`luaL_opt*`; ошибки — `luaL_error(L, ...)` (Lua error
  longjmp). Не возвращайте из C-функции без установки корректного числа результатов.

## 6. Сборка мусора Lua

См. выделенную страницу [../memory-management/lua-gc.md](../memory-management/lua-gc.md):
- GC в `CLuaHandle` остановлен вне `CollectGarbage` (`lua_gc(state, LUA_GCSTOP, 0)` после каждого callin);
- `CLuaHandle::CollectGarbage(bool forced)` использует `L_GC` (coroutine), `SLuaGarbageCollectCtrl` (шаги,
  время цикла, `LuaGarbageCollectionMemLoadMult`/`RunTimeMult`), вызывается из `SimFrame`/`JobDispatcher` и через
  eventHandler; `collectgarbage()` в synced Lua недоступен; `SLuaGarbageCollectCtrl` можно менять через
  `Spring.GarbageCollectCtrl(...)`.

## 7. Практические заметки для авторов API

- Объявляйте `static int Function(lua_State* L)` в классе модуля; регистрируйте `REGISTER_LUA_CFUNC(Function)` в
  `PushEntries`; добавляйте doc-комментарий `/*** @function Spring.Name ... */` — его парсит
  `lua-doc-extractor` в CI (`check-lua.yml`, `doc/site/mise.toml`) ([check-lua.yml:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml#L1)).
  Пошаговая инструкция — [../engine-development/adding-lua-api.md](../engine-development/adding-lua-api.md).
- Для synced-функций проверяйте контекст (`LUA_CALL_IN_CHECK`/`GetHandleSynced`) и права (`FullCtrl`), если
  функция должна быть недоступна обычным гаджетам.
- Не используйте unsynced-данные/ввод/время внутри synced-функций; следите за порядком `pairs` и типами таблиц.
- Возвращайте значения через `lua_push*` и возвращайте их количество; исключения C++ через Lua-границу не
  должны проходить (`try/catch`/`luaL_error`).

## 8. Ограничения

- `LuaContextData` в `DEDICATED`/`UNITSYNC` не содержит графических полей (условная компиляция), поэтому
  sizeof/раскладка контекста различается между движком и unitsync — в коде есть предупреждение об этом
  ([LuaContextData.h:104](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L104) — `VERIFIED_SOURCE`).
- Lua call-in'ы не потокобезопасны; не вызывайте Lua-хэндлы из рабочих потоков ThreadPool без внешней
  синхронизации.
- Ошибки в именах call-in'ов молча приводят к отсутствию вызова (см. [event-system.md](event-system.md)).

## 9. Типичные ошибки

| Симптом | Причина | Как проверить/исправить |
|---|---|---|
| Функция `Spring.*` не видна из LuaUI/гаджета | Зарегистрирована в `PushEntries` другого контекста/таблицы или не зарегистрирована | Сверьте `CSyncedLuaHandle`/`CUnsyncedLuaHandle`/`LuaUI`/`LuaMenu`/`LuaIntro` init-наборы и `PushEntries`; см. §3 |
| Ошибка `lua paniced`/panic-handler | Lua panic (необработанная ошибка вне `lua_pcall`) или ошибка в call-in | Смотрите `handlepanic`/`RunCallInTraceback`; исправьте Lua-код и проверьте traceback |
| Стек Lua повреждён/мусор в результатах | C-функция вернула неверное число значений или оставила значения на стеке | Возвращайте точное число результатов; проверяйте `CheckStack()` и предупреждения в логе |
| Synced Lua не видит `dofile`/`loadfile`/`collectgarbage` | Они намеренно удалены/заменены в synced-состоянии | Используйте разрешённые API (`SendToUnsynced`, `Spring.Create*`, `Script.*`), см. §4 и §6 |
| `Attempt to write to SYNCED table` | Попытка записи в synced-таблицу из unsynced-контекста | Используйте `SendToUnsynced`/явные synced-вызовы; см. `LuaSyncedTable` §4 |
| Desync из-за Lua-функции | Функция читает `gu->*`/время/ввод или недетерминированный порядок `pairs` | Проверяйте `GetHandleSynced`/`LUA_CALL_IN_CHECK`, используйте `gsRNG`/synced-API, см. [../networking/desync.md](../networking/desync.md) |
| `sizeof`/раскладка `luaContextData` различаются с unitsync | В `DEDICATED`/`UNITSYNC` нет графических полей | Учитывайте условную компиляцию; не сериализуйте/не смешивайте `LuaContextData` между сборками |

## 10. Связанные материалы

- [../engine-development/adding-lua-api.md](../engine-development/adding-lua-api.md) — пошаговое добавление функции Lua API.
- [event-system.md](event-system.md) — события и call-in'ы.
- [../lua/index.md](../lua/index.md), [../lua-api/index.md](../lua-api/index.md) — руководство и справочник Lua.
- [../memory-management/lua-gc.md](../memory-management/lua-gc.md) — GC, `LuaMemPool`, `LuaGarbageCollectCtrl`.
- [../multiplayer/security.md](../multiplayer/security.md), [../networking/desync.md](../networking/desync.md) — права, `CallAsTeam`, детерминизм.
- [class-hierarchy.md](class-hierarchy.md) — иерархия `CLuaHandle`/`CEventClient`.

## Следующий шаг

[Перейти к виртуальной файловой системе (VFS) →](vfs.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Lua/LuaHandle.{h,cpp}`, `LuaHandleSynced.{h,cpp}`, `LuaRules.*`, `LuaGaia.*`, `LuaUI.*`, `LuaMenu.*`, `LuaIntro.*`, `LuaContextData.h`, `LuaUtils.{h,cpp}`, `LuaDefs.h`, `LuaSyncedTable.*`, `LuaInterCall.*`, `LuaMemPool.*`, `LuaAllocState.h`, `LuaGarbageCollectCtrl.h`, `LuaCallInCheck.h`, `LuaUnsyncedCtrl.cpp`, `LuaSyncedCtrl.cpp`, `LuaUnsyncedRead.cpp`, `LuaSyncedRead.cpp`, `.github/workflows/check-lua.yml`.

    Ключевые ссылки: [LuaRules.cpp:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L38), [LuaRules.cpp:81](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L81), [LuaGaia.cpp:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18), [LuaGaia.cpp:58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L58), [LuaUI.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73), [LuaUI.cpp:117](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L117), [LuaMenu.cpp:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L55), [LuaMenu.cpp:77](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L77), [LuaIntro.cpp:53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L53), [LuaIntro.cpp:101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L101), [LoadScreen.cpp:138](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L138), [LuaHandle.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L18), [LuaHandle.h:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L52), [LuaHandleSynced.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L18), [LuaHandleSynced.cpp:85](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L85), [LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427), [LuaHandleSynced.cpp:444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L444), [LuaHandleSynced.cpp:468](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L468), [LuaHandleSynced.cpp:2035](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035), [LuaHandle.cpp:140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L140), [LuaHandle.cpp:147](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L147), [LuaHandle.cpp:176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L176), [LuaHandle.cpp:288](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L288), [LuaHandle.cpp:354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L354), [LuaContextData.h:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L31), [LuaContextData.h:104](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L104), [LuaUtils.h:340](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.h#L340), [LuaUtils.h:372](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.h#L372), [LuaSyncedTable.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L16), [LuaInterCall.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L52), [LuaConstEngine.cpp:59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L59), [LuaConstEngine.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L71), [check-lua.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml).

    Статус: контексты, порядок, регистрация API, защита synced-состояния, ошибки и GC — `VERIFIED_SOURCE` по pinned commit; сборка/запуск не выполнялись.
