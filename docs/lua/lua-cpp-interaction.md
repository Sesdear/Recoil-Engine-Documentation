# Взаимодействие Lua и C++ в Recoil

## Общая схема

```mermaid
flowchart TB
    Cpp["C++ (rts/Lua, rts/Sim, rts/Rml)"]
    API["Lua C API (lua_State*, lua_push*, lua_rawset, lua_pcall)"]
    Tables["Глобальные таблицы Lua:\nSpring, Script, VFS, gl, RmlUi, ..."]
    Engine["Регистрация: PushEntries / REGISTER_LUA_CFUNC / LuaPushNamedCFunc"]
    Callins["Call-ins: C++ ищет глобальную функцию\nи вызывает RunCallIn/RunCallInTraceback"]
    Cpp --> API --> Engine --> Tables
    Cpp --> Callins
    Tables --> Lua["Lua-код (гаджеты, виджеты, unit scripts, меню)"]
    Lua -->|"вызовы C-функций"| API
    Lua -->|"возврат/ошибки"| Cpp
```

## Создание `lua_State` и `luaContextData`

1. `CLuaHandle` владеет `luaContextData D`, `lua_State* L` и `lua_State* L_GC`. [VERIFIED_SOURCE] ([LuaHandle.h:371-373](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L371))
2. `LUA_OPEN(&D)` вызывает `lua_newstate(spring_lua_alloc, &D)`: контекст передаётся как `ud` аллокатора. [VERIFIED_SOURCE] ([LuaInclude.h:220-222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaInclude.h#L220))
3. `GetLuaContextData(L)` восстанавливает `luaContextData*` из `G(L)->ud`; код C++ получает владельца (`owner`), права, `synced`, `memPool` и т.д. [VERIFIED_SOURCE] ([LuaInclude.h:210-218](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaInclude.h#L210), [LuaHandle.h:77-83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L77))
4. `lua_atpanic(handlepanic)` заменяет аварийный выход Lua на C++-исключение `content_error`. [VERIFIED_SOURCE] ([LuaHandle.cpp:140-143](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L140), [LuaHandle.cpp:175-176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L175))
5. `KillLua`: удаление из `eventHandler`, вызов Lua `Shutdown` (если `inFreeHandler`), `RmlGui::RemoveLua()` если есть, `LUA_CLOSE(&L)` (`lua_close`). [VERIFIED_SOURCE] ([LuaHandle.cpp:205-226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L205))

## Регистрация C-функций и таблиц

- `AddEntriesToTable(L, "Spring", func)` находит/создаёт таблицу `Spring` в глобалах и передаёт её в `func(L)`; все `REGISTER_LUA_CFUNC`/`LuaPushNamedCFunc` пишут в таблицу на вершине стека. [VERIFIED_SOURCE] ([LuaHandle.cpp:258-282](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L258))
- Макрос `REGISTER_LUA_CFUNC(func)` = `LuaPushRawNamedCFunc(L, #func, func)`: кладёт строку `#func`, C-функцию и делает `lua_rawset(L, -3)`. [VERIFIED_SOURCE] ([LuaUtils.h:354-374](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.h#L354))
- `LuaHandle::AddBasicCalls` создаёт таблицу `Script` и добавляет общие call-out'ы (`GetSynced`, `DelayByFrames`, `GetCallInList`, ...), `NO_ACCESS_TEAM`, `ALL_ACCESS_TEAM` и `table.new`; `AddCommonModules` добавляет `Encoding` и `math.*`. [VERIFIED_SOURCE] ([LuaHandle.cpp:4514-4557](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4514))
- `CSyncedLuaHandle::Init`/`CUnsyncedLuaHandle::Init` собирают таблицы `Spring`, `VFS`, `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `Script`, `gl`, `GL`, `Engine`, `Platform`, `Game`, `CMD`, `CMDTYPE`, `LOG`, `COB`, `SFX`. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:117-146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L117), [LuaHandleSynced.cpp:498-521](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L498))
- `CLuaMenu`/`CLuaIntro` не вызывают полные `PushEntries` `LuaUnsyncedCtrl`/`LuaSyncedRead`, а регистрируют отобранные функции через `REGISTER_SCOPED_LUA_CFUNC` — поэтому их API уже. [VERIFIED_SOURCE] ([LuaMenu.cpp:169-278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L169), [LuaIntro.cpp:157-285](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L157))

## Вызовы из C++ в Lua (call-in'ы)

- Движок ищет глобальную функцию по имени через `LuaHashString::GetGlobalFunc(L)` (быстрый хешированный поиск), затем пушит аргументы и вызывает `RunCallIn`/`RunCallInTraceback` (`lua_pcall`). [VERIFIED_SOURCE] ([LuaHandle.cpp:354-469](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L354), [LuaHashString.h:32-47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHashString.h#L32))
- `HasCallIn(L, name)` проверяет, что `_G[name]` — функция; `UpdateCallIn` добавляет/удаляет клиента из `eventHandler`. [VERIFIED_SOURCE] ([LuaHandle.cpp:686-718](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L686))
- `CLuaHandle::LoadCode` компилирует entry-файл (`luaL_loadbuffer`) и сразу вызывает глобальную `Initialize` через `RunCallInTraceback`. [VERIFIED_SOURCE] ([LuaHandle.cpp:535-553](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535))
- `RunCallInTraceback`:
  - отключает FPU-исключения на время Lua-вызова (`ScopedDisableFpuExceptions`);
  - увеличивает `running`, сохраняет/восстанавливает GL-матрицы при рисовании;
  - после `lua_pcall` вызывает `lua_gc(..., LUA_GCSTOP, 0)`;
  - логирует ошибки и добавляет synced `LUA_ERRRUN` в клиентский netlog;
  - при `LUA_ERRMEM` вызывает `CollectGarbage(true)` и `KillActiveHandle`. [VERIFIED_SOURCE] ([LuaHandle.cpp:354-515](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L354))
- `CUnitScript` call-in'ы (Lua unit scripts) используют `CLuaUnitScript::RawRunCallIn` → `CLuaHandle::RunCallInLUS` с активным `unit`/`script`; при ошибке call-in удаляется. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:975-1000](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L975))

## Userdata и метатаблицы

C++-объекты, доступные из Lua, обычно оборачиваются в userdata с метатаблицей в registry:

- `LuaScream` — userdata `"Scream"` с `__gc`, `__index`, `__newindex`; хранит ref на Lua-функцию/строку в registry. [VERIFIED_SOURCE] ([LuaScream.cpp:17-45](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaScream.cpp#L17))
- `LuaFBOs` — userdata с `__index`/`__newindex`/`__gc` для FBO; `LuaFonts` — для шрифтов; `LuaZipFileReader`/`Writer` — zip-файлы. [VERIFIED_SOURCE] ([LuaFBOs.cpp:64-78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFBOs.cpp#L64), [LuaFonts.cpp:44-60](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L44), [LuaZip.cpp:90-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L90))
- `LuaInterCall` использует userdata с `__index` (возвращает C-замыкание `HandleXCall`) и `__call` (проверяет наличие/активность target handle); `__metatable = "can't touch this"`. [VERIFIED_SOURCE] ([LuaInterCall.cpp:105-127](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L105))
- `RmlUi` использует Sol2: C++ типы (`Rml::Context`, `Rml::Element`, `Rml::Document`, `Rml::Event`, `Colour`, `Vector2f`, ...) автоматически оборачиваются Sol2 в userdata с метатаблицами; реестр `RmlUi` создаётся через `state->create_named_table("RmlUi")`. [VERIFIED_SOURCE] ([RmlSolLua.cpp:40-74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/RmlSolLua.cpp#L40), [RmlUi_Backend.cpp:177-193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L177))

При копировании таблиц между состояниями (`SYNCED`, `SendToUnsynced`, `Script.LuaXYZ`) userdata/функции **не копируются**; `CopyData` заменяет их на `nil` (или предварительно отклоняет в `SendToUnsynced` на верхнем уровне). [VERIFIED_SOURCE] ([LuaUtils.cpp:51-94](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L51), [LuaHandleSynced.cpp:2043-2056](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2043))

## Межконтекстные вызовы (`LuaInterCall`)

`LuaInterCall::PushCallHandler` создаёт в таблице `Script` поля `LuaRules`, `LuaGaia`, `LuaUI` (в зависимости от контекста):

- `HandleXCall` получает `CLuaHandle*` по адресу-идентификатору и вызывает `lh->XCall(L, funcName)`; [VERIFIED_SOURCE] ([LuaInterCall.cpp:58-70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L58))
- `GetLuaHandle` для `LuaRules`/`LuaGaia` выбирает synced или unsynced половину по `GetHandleSynced(L)`; для `LuaUI` возвращает `luaUI`; если handle не активен (`luaRules == nullptr` и т.п.), возвращает `nullptr` — вызов молча ничего не делает. [VERIFIED_SOURCE] ([LuaInterCall.cpp:21-51](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L21))
- `CallHook` (`Script.LuaRules("func")`) возвращает `boolean`: активен ли handle и существует ли указанная функция. [VERIFIED_SOURCE] ([LuaInterCall.cpp:85-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L85))
- `XCall`: если вызывающий и целевой `lua_State` совпадают, функция вызывается напрямую; иначе аргументы копируются `CopyData` в целевое состояние, функция вызывается, возвраты копируются обратно. [VERIFIED_SOURCE] ([LuaHandle.cpp:302-348](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L302))
- Наборы: `PushEntriesSynced` → `LuaGaia`, `LuaRules`; `PushEntriesUnsynced` → `LuaGaia`, `LuaRules`, `LuaUI`; `PushEntriesLuaUI` → только `LuaUI`. [VERIFIED_SOURCE] ([LuaInterCall.cpp:131-150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L131))

```lua
-- В LuaRules unsynced (draw.lua): вызвать глобальную функцию LuaUI
if Script.LuaUI("OnMyEvent") then
  Script.LuaUI.OnMyEvent(42, "data")
end

-- В LuaUI: вызвать глобальную функцию в LuaRules unsynced (laundering)
if Script.LuaRules("HandleUIRequest") then
  Script.LuaRules.HandleUIRequest("hello")
end
```

> В `LuaRules` synced `Script.LuaRules` указывает на **synced** handle (`GetHandleSynced(L)` == true), а не на unsynced. `LuaRules` synced и unsynced не могут вызвать друг друга через `Script.LuaRules`; для этого используются `SendToUnsynced`/`RecvFromSynced` или сетевые сообщения. [VERIFIED_SOURCE] ([LuaInterCall.cpp:33-38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L33), [LuaInterCall.cpp:131-145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L131))

## Причины различий API по контекстам

| Контекст | Почему такой API |
|---|---|
| `LuaRules`/`LuaGaia` synced | полный доступ к симуляции (`LuaSyncedCtrl` + `LuaSyncedRead`), `SendToUnsynced`, `CallAsTeam`, `COB`/`SFX`; нет `io/os/debug` (кроме dev), нет `RAW` VFS, удалены небезопасные функции. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:439-521](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L439)) |
| `LuaRules`/`LuaGaia` unsynced | read-only `LuaSyncedRead` + `LuaUnsyncedCtrl/Read`, `SYNCED`, `io/os/debug`, `gl/GL`, `Script` с `LuaUI`; нет `LuaSyncedCtrl` и `SendToUnsynced`. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:90-146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L90)) |
| `LuaUI` | пользовательский интерфейс: `LuaSyncedRead` с правами игрока, `LuaUnsyncedCtrl/Read`, `gl/GL`, `RmlUi`, `LuaSocket`, `UnitDefs`; нет `LuaSyncedCtrl`; `userMode=true` блокирует `Save` и меняет права. [VERIFIED_SOURCE] ([LuaUI.cpp:73-170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73), [LuaHandle.cpp:2572-2577](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2572)) |
| `LuaMenu` | экран меню до/вне игры: вручную отобранные функции (`Echo/Log`, звук, конфиг, окно/ввод, `GetViewGeometry`, `SendLuaUIMsg`), `VFS`, `gl/GL`; нет `UnitDefs`, `RmlUi`, `LuaSynced*`, `LuaInterCall`. [VERIFIED_SOURCE] ([LuaMenu.cpp:70-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L70)) |
| `LuaIntro` | загрузочный экран: минимум control/read + ограниченный synced read (опции/команды/игроки), `gl/GL`, `VFS`, `LuaScream`; нет `UnitDefs`, `RmlUi`, `LuaInterCall`, `LuaSocket`. [VERIFIED_SOURCE] ([LuaIntro.cpp:76-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76)) |

## RmlUi/Sol2: интеграция

- `RmlGui::InitializeLua(lua_State* L)` создаёт `sol::state_view lua(L)` и `Rml::SolLua::Initialise(&lua, "rmlDocumentId")`, затем `RmlSolLua::RegisterLua` создаёт глобальную таблицу `RmlUi` и регистрирует в ней C++-функции и типы (`bind_color`, `bind_context`, `bind_datamodel`, `bind_element*`, `bind_document`, `bind_event`, `bind_global`, `bind_vector`, `bind_convert`, `bind_stylesheet`). [VERIFIED_SOURCE] ([RmlUi_Backend.cpp:177-193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L177), [RmlSolLua.cpp:42-74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/RmlSolLua.cpp#L42))
- `SolLuaPlugin` создаёт для каждого документа отдельное Lua-окружение через `sol::environment(state, sol::create, state.globals())`; `rmlDocumentId` используется для связи событий с документом. [VERIFIED_SOURCE] ([SolLuaDocument.cpp:58-64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/plugin/SolLuaDocument.cpp#L58))
- При выгрузке LuaUI вызывается `RmlGui::RemoveLua()` (удаление Lua-элементов/плагина) до `LUA_CLOSE`. [VERIFIED_SOURCE] ([LuaHandle.cpp:205-213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L205))

## Ограничения доступа и безопасности

- `luaL_loadbuffer` не разрешает bytecode, кроме `lua_load_privileged` (используется `LoadStringData` только в dev mode). [VERIFIED_SOURCE] ([ldo.cpp:492-520](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ldo.cpp#L492), [LuaHandle.cpp:579-605](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L579))
- `lua_atpanic` не даёт Lua вызвать `exit()` напрямую через panic. [VERIFIED_SOURCE] ([LuaHandle.cpp:140-143](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L140), [LuaHandle.cpp:175-176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L175))
- `luaContextData` права проверяются в C++ API (`LuaSyncedRead`/`LuaSyncedCtrl`/`LuaUtils`) на каждом вызове, а не только в Lua-обёртках. [VERIFIED_SOURCE] ([LuaUtils.h:490-498](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.h#L490), [LuaSyncedRead.cpp:2443-2461](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2443))
- Подробный разбор песочницы — в [sandboxing-security.md](sandboxing-security.md).

## См. также

- [implementation.md](implementation.md)
- [synced-vs-unsynced.md](synced-vs-unsynced.md)
- [unit-scripts.md](unit-scripts.md)
- [luaui.md](luaui.md) (RmlUi)
