# Реализация Lua в Recoil Engine

Страница описывает, какая именно версия Lua встроена в Recoil, чем она отличается от стандартного Lua 5.1, какие библиотеки доступны в контекстах и как устроены состояния и слои API. Она полезна Lua-разработчику для понимания ограничений и C++-разработчику для ориентации в исходниках.

## Что это такое

Recoil использует **Lua 5.1.4** с патчем `patch-lua-5.1.4-2.diff` и собственными модификациями. Исходники лежат в `rts/lib/lua/`; версия в `lua.h` — `"Lua 5.1 with Recoil-specific changes"`, `LUA_RELEASE` = `"5.1.5"`, `LUA_VERSION_NUM` = `501`. [VERIFIED_SOURCE]

Встраивание устроено так: каждый `CLuaHandle` создаёт отдельный `lua_State` с собственным аллокатором (`luaContextData`), а C++-модули `rts/Lua/*` регистрируют в нём глобальные таблицы и функции.

## Зачем это нужно

Знание реализации объясняет практические ограничения:

- почему числа — 32-битный `float` и теряют точность после `2^24`;
- почему `require` отсутствует, а `loadstring` не принимает байткод вне dev mode;
- почему `tostring(таблица)` не показывает адрес памяти;
- почему `debug` в synced пустая, а в unsynced полная;
- почему `io`/`os` доступны только в unsynced-контекстах.

## Версия и отличия от стандартного Lua 5.1

| Область | Recoil | Стандартный Lua 5.1 |
|---|---|---|
| Числа | `float` (32 бита), `LUA_NUMBER_SCAN "%f"`, `LUA_INTEGER int` | обычно `double` |
| Форматирование чисел | `spring_lua_ftoa`/`spring_lua_format` (синхронизируемо между платформами) | `sprintf` |
| `tostring` не-чисел | `"<table>"`, `"<function>"`, `"<userdata>"`, `"<thread>"`, `"<none>"` без адресов | `"table: 0x..."` |
| `tostring` NaN/Inf | `"nan"`, `"+inf"`, `"-inf"`, `"weird_number"` | зависит от libc |
| `string.format` float | `spring_lua_format` | libc `sprintf` |
| Математика | `streflop` + `FastMath`, `math.tau`, `math.huge` от streflop | libm |
| `math.random` | unsynced — `lguRNG` (`spring_lua_unsynced_rand`); synced — `gsRNG` | `rand()` |
| `string` hash | `lua_calchash`/`lua_pushhstring` для быстрого создания строк движком | стандартный хеш |
| Байткод | запрещён, если парсер не privileged; privileged включается в dev mode для `LoadStringData` | разрешён `loadstring`/`loadfile` |
| io/os хуки | `lua_set_fopen/system/remove/rename`; `LuaIO::fopen` etc | прямой libc |
| `tostring`/NaN/Inf | проверки NaN/Inf на границе C-API при включённом `REPORT_LUANAN` | нет |
| `newproxy` | в synced удалён | есть |
| `tostring`/`__gc` | `__gc` вызывается только для userdata (`luaC_separateudata`), не для таблиц | — |

[VERIFIED_SOURCE]

`LUA_NUMBER_SCAN "%f"` означает, что `tonumber`/`io.read("*n")` разбирают числа как `float`; точность ограничена примерно 7 значащими десятичными цифрами. [VERIFIED_SOURCE]

### Доступные библиотеки по контекстам

`LuaLibs::OpenSynced` открывает `luaopen_base`, `luaopen_math`, `luaopen_table`, `luaopen_string`. `LuaLibs::OpenUnsynced` дополнительно открывает `luaopen_io`, `luaopen_os`, `luaopen_debug` и настраивает IO-хуки. [VERIFIED_SOURCE]

| Библиотека | Synced (`LuaRules`/`LuaGaia`) | Unsynced (`draw.lua`, `LuaUI`, `LuaMenu`, `LuaIntro`) | Примечания |
|---|---|---|---|
| `base` (включая `coroutine`) | да | да | добавлены `getfenv`/`setfenv` |
| `math`, `table`, `string` | да | да | + расширения `math.*`/`table.new` из `AddCommonModules`/`AddBasicCalls` |
| `io`, `os` | **нет** (nil в runtime) | да | `io.popen`, `os.execute/exit/tmpname/getenv` удалены. [VERIFIED_SOURCE] [VERIFIED_RUNTIME] |
| `debug` | таблица есть, но пустая по умолчанию; полная в dev mode | полная (stdlib) | в Rules/Gaia unsynced и LuaUI добавляются `debug.emulate*` |
| `package` / `require` | нет | нет | `package` не открывается; `require` удалён/не задан [VERIFIED_SOURCE] [VERIFIED_RUNTIME] |
| LuaSocket | нет | `LuaUI`, `LuaMenu` при `LuaSocketEnabled` | `InitLuaSocket` грузит `luaopen_socket_core` + `LuaSocket/socket.lua`; [VERIFIED_SOURCE] |

### Почему `debug` в synced выглядит пустым

При создании `CLuaHandle::PushTracebackFuncToRegistry` временно открывает `luaopen_debug`, сохраняет `traceback` в registry и выгружает библиотеку (`LUA_UNLOAD_LIB`). `CSyncedLuaHandle::EnactDevMode()` затем при выключенном dev mode создаёт пустую таблицу `debug` (`SwapEnableModule`), а при включённом — открывает библиотеку заново. [VERIFIED_SOURCE]

В рантайме в synced `debug.traceback == nil`; `debug` остаётся таблицей. [VERIFIED_RUNTIME]

### LuaSocket

- Config `LuaSocketEnabled` — `bool`, default `true`, `readOnly`; включает LuaSocket только в `LuaUI` и `LuaMenu` (не в `LuaIntro`/`LuaRules`/`LuaGaia`). [VERIFIED_SOURCE]
- Сетевые соединения ограничены правилами `TCPAllowConnect`, `TCPAllowListen`, `UDPAllowConnect` (default `""` — запрещено), `UDPAllowListen`, читаемыми из конфигурации при старте; правила реализованы в `CLuaSocketRestrictions` (`rts/lib/luasocket/src/restrictions.cpp`). [VERIFIED_SOURCE]
- `InitLuaSocket` читает `LuaSocket/socket.lua` из `VFS.BASE`. [VERIFIED_SOURCE]

## Как устроены состояния и слои API

```mermaid
flowchart LR
    H[CLuaHandle] -->|"owns"| D[luaContextData D]
    H -->|"L = LUA_OPEN(&D)"| L[lua_State* L]
    H -->|"L_GC = lua_newthread(L)"| GC[lua_State* L_GC]
    D -->|"owner"| H
    D -->|"memPool"| MP[LuaMemPool]
    D -->|"allocState"| AS[SLuaAllocState]
    D -->|"gcCtrl"| CG[SLuaGarbageCollectCtrl]
    D -->|"synced, permissions, running, drawingEnabled"| Flags
    L -->|"G(L)->ud -> D"| D
```

```mermaid
flowchart TB
    Core["rts/lib/lua (Lua 5.1.4 + Recoil patches)"]
    Handle["LuaHandle / LuaHandleSynced (lua_State, call-ins, GC, traceback)"]
    Libs["LuaLibs (base/math/table/string; +io/os/debug)"]
    Ctl["LuaSyncedCtrl / LuaSyncedRead / LuaUnsyncedCtrl / LuaUnsyncedRead"]
    Extra["LuaOpenGL, LuaVFS, LuaArchive, LuaUnitScript, LuaEncoding, LuaMathExtra, LuaTableExtra, LuaDebugExtra"]
    Glue["LuaHandle.cpp / LuaHandleSynced.cpp (PushEntries, регистрация ошибок, права)"]
    Core --> Handle
    Handle --> Libs
    Libs --> Ctl
    Libs --> Extra
    Handle --> Glue
```

Коротко:

- `GetLuaContextData(L)` возвращает единый контекст `luaContextData` с владельцем, правами, настройками GC и пулом памяти.
- `CLuaHandle::AddBasicCalls` создаёт таблицу `Script` и добавляет `table.new`; `AddCommonModules` добавляет `Encoding` и `math`-расширения. [VERIFIED_SOURCE]
- `CSyncedLuaHandle::Init` добавляет synced-набор API, `CUnsyncedLuaHandle::Init` — unsynced-набор; `LuaUI`/`LuaMenu`/`LuaIntro` собирают набор вручную. [VERIFIED_SOURCE]
- `LuaParser` (парсер `gamedata/*.lua`) тоже создаёт `lua_State` через `LUA_OPEN(&D)` и открывает `LuaLibs::OpenSynced(L, false)`, но это не игровой handle и у него нет полного API движка. [VERIFIED_SOURCE]

## Dev mode (`LuaDevMode`)

- `gameSetup->luaDevMode` читается из modoption `GAME\ModOptions\LuaDevMode` (default 0); `CGame::LoadLua` устанавливает `CLuaHandle::SetDevMode(...)`. [VERIFIED_SOURCE]
- Dev mode:
  - добавляет `VFS.RAW` в начало режимов загрузки entry-файлов split-handle (`LoadFile`: `SPRING_VFS_RAW + modes`) и разрешает `RAW`/`MENU` в `VFS::GetModes` (иначе synced отфильтровывает RAW/MENU); [VERIFIED_SOURCE]
  - включает полную `debug`-библиотеку в synced; [VERIFIED_SOURCE]
  - разрешает bytecode в `loadstring` (`luaL_loadbuffer_privileged(..., handle->GetDevMode())`); [VERIFIED_SOURCE]
  - открывает `Script.GetGlobal()` и `Script.GetRegistry()` (возвращают таблицу/registry, иначе ничего); [VERIFIED_SOURCE]
  - переключает `LuaUI` на `RAW_FIRST` для выбора entry-файла; [VERIFIED_SOURCE]
  - через `Spring.IsDevLuaEnabled()` влияет на `VFSMODE` в базовых `gadgets.lua`/`unit_script.lua` (переключение с `ZIP_ONLY` на `RAW_ONLY`). [VERIFIED_SOURCE]

## RmlUi и Sol2 (LuaUI)

- RmlUi инициализируется глобально (`RmlGui::Initialize`) и для LuaUI вызывает `CLuaHandle::InitializeRmlUi()` → `RmlGui::InitializeLua(L)`. [VERIFIED_SOURCE]
- `Rml::SolLua::Initialise` создаёт `sol::state_view` поверх **того же** `lua_State*` LuaUI и регистрирует глобальную таблицу `RmlUi` с биндингами (`Color`, `Context`, `DataModel`, `Document`, `Element`, `Event`, `Global`, `Vector`, `Convert`, `StyleSheet`). [VERIFIED_SOURCE]
- `RmlUi` доступен только в `LuaUI`; в `LuaIntro`/`LuaMenu` его нет (по исходникам). [VERIFIED_SOURCE]
- Документы RmlUi загружаются через `VFSFileInterface` с режимом `SPRING_VFS_RAW_FIRST` (raw файлы имеют приоритет над архивами). [VERIFIED_SOURCE]
- Подробности API `RmlUi` — в [luaui.md](luaui.md) и исходниках `rts/Rml/SolLua/bind/`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `math.random` ведёт себя по-разному в synced/unsynced | В synced используется `gsRNG`, в unsynced — `lguRNG`. | В synced не полагайтесь на совпадение с локальным RNG; seed должен быть согласован. |
| `tonumber` теряет точность больших чисел | `LUA_NUMBER = float`, точность ~7 значащих цифр. | Не используйте большие целые как точные ключи. |
| `loadstring` не принимает `string.dump` | Байткод запрещён вне dev mode. | Передавайте исходный текст. |
| `debug.traceback == nil` в synced | `EnactDevMode` создаёт пустую `debug` при выключенном dev mode. | Проверяйте наличие `debug.traceback`; dev mode только локально. |
| `require`/`package` отсутствуют | Библиотека `package` не открывается. | Используйте `VFS.Include`. |
| `LuaSocket` недоступен в `LuaRules`/`LuaIntro` | Подключается только в `LuaUI`/`LuaMenu` при `LuaSocketEnabled`. | Используйте доступный контекст или отключите зависимость. |
| `RmlUi` отсутствует в `LuaMenu`/`LuaIntro` | RmlUi инициализируется только для `LuaUI`. | Не используйте RmlUi вне LuaUI. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Изменения из `README_SPRING`:**

    1. применён патч `patch-lua-5.1.4-2.diff`;
    2. заголовки перенесены в `include/`, добавлен `include/LuaInclude.h`;
    3. в `luaconf.h` отключён `double`: `LUA_NUMBER` = `float`, `LUA_NUMBER_SCAN` = `"%f"`;
    4. `.c` переименованы в `.cpp` для C++-компиляции;
    5. `<math.h>` заменён на `streflop_cond.h` (детерминированная математика);
    6. удалены `Makefile`, `doc/*`, `etc/*`, `test/*`, `src/lua.c`, `src/luac.c`;
    7. `lua_toboolean` возвращает `bool`;
    8. `tostring`/`luaV_tostring` изменены для sync-safe вывода;
    9. отключены `LUA_COMPAT_VARARG`, `LUA_COMPAT_MOD`, `LUA_COMPAT_LSTR`, `LUA_COMPAT_GFIND`, `LUA_COMPAT_OPENLIB`;
    10. добавлены `lua_set_fopen`, `lua_set_popen`, `lua_set_system`, `lua_set_remove`, `lua_set_rename`, `lua_calchash`, `lua_pushhstring`;
    11. `luaL_checknumber`/`lua_tofloat` могут ассертить NaN/Inf;
    12. в `ldo.cpp` запрещён `luaU_undump` (bytecode) без privileged-флага.

    **`luaContextData` и потоки.**

    - `GetLuaContextData(L)` получает `luaContextData*` из `G(L)->ud` через userdata-указатель, переданный в `lua_newstate(spring_lua_alloc, lcd)`.
    - `luaContextData` — единая точка для `GetLuaContextData(L)`: владелец, права, `synced`, `memPool`, `allocState`, `gcCtrl` и (в не-headless сборке) рендер-ресурсы `LuaShaders`, `LuaTextures`, `LuaFBOs`, `LuaVBOs`, `LuaVAOs`, `CLuaDisplayLists`.
    - В `luaconf.h` определён `ENABLE_USERSTATE_LOCKS 0`; `luai_userstateopen`/`close`/`thread` вызывают `LuaCreateMutex`/`LuaDestroyMutex`/`LuaLinkMutex`, но поскольку `ENABLE_USERSTATE_LOCKS == 0`, соответствующие реализации — no-op (кроме заглушек). Комментарий в `luaconf.h` отмечает, что внутренняя блокировка каждого C++ вызова к Lua не включена.
    - `LuaParser` создаёт `lua_State` через `LUA_OPEN(&D)` и открывает `LuaLibs::OpenSynced(L, false)`, но это не игровой handle; у него свой `luaContextData` с `parser`, и полного API движка нет.

    **Слои C++ → API → контексты.**

    - `CLuaHandle::AddBasicCalls` создаёт таблицу `Script` и добавляет `table.new`; `AddCommonModules` добавляет `Encoding` и `math`-расширения.
    - `CSyncedLuaHandle::Init` добавляет в `Spring`: `LuaUnsyncedCtrl`, `LuaSyncedCtrl`, `LuaSyncedRead`, `LuaUICommand`, плюс `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `Script`, `VFS`, константы `Engine`, `Game`, `CMD`, `CMDTYPE`, `COB`, `SFX`, `LOG`.
    - `CUnsyncedLuaHandle::Init` добавляет `LuaSyncedRead`, `LuaUnsyncedCtrl`, `LuaUnsyncedRead`, `LuaUICommand`, `SYNCED`, `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `Script` (InterCall unsynced + Scream), `debug` extra, `gl`/`GL`, константы; не добавляет `LuaSyncedCtrl`.
    - Подробнее о регистрации C-функций, userdata и `lua_State` — в [lua-cpp-interaction.md](lua-cpp-interaction.md).

    **RmlUi/Sol2.** `CLuaUI::InitializeRmlUi()` → `CLuaHandle::InitializeRmlUi()` → `RmlGui::InitializeLua(L)` → `Rml::SolLua::Initialise` + `RmlSolLua::RegisterLua`. `RmlSolLua.cpp` создаёт `sol::state_view` на существующем `lua_State`, не создавая новый. Документы читаются `RmlUi_VFSFileInterface` в режиме `SPRING_VFS_RAW_FIRST`.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Версия и `README_SPRING`: [lua.h:19-21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L19), [README_SPRING:1-63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/README_SPRING#L1), [README_SPRING:26-26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/README_SPRING#L26).
    - Отличия и форматирование: [luaconf.h:143-144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L143), [luaconf.h:511-531](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L511), [luaconf.h:524-531](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L524), [luaconf.h:532-538](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L532), [LuaUser.cpp:488-605](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L488), [lbaselib.cpp:408-441](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L408), [lvm.cpp:51-79](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lvm.cpp#L51), [lstrlib.cpp:786-793](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstrlib.cpp#L786), [lmathlib.cpp:270-290](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lmathlib.cpp#L270), [lmathlib.cpp:270-295](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lmathlib.cpp#L270), [LuaUser.cpp:30-70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L30), [LuaHandleSynced.cpp:1905-1960](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1905), [lstring.cpp:75-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstring.cpp#L75), [lua.h:266-269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L266), [ldo.cpp:485-520](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ldo.cpp#L485), [lua_privileges.cpp:7-18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lua_privileges.cpp#L7), [LuaLibs.cpp:45-48](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L45), [LuaIO.cpp:94-162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L94), [LuaInclude.h:83-92](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaInclude.h#L83), [LuaHandleSynced.cpp:456](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L456), [lgc.cpp:128-160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lgc.cpp#L128), [LuaMathExtra.cpp:110-118](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L110).
    - Библиотеки: [LuaLibs.cpp:23-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L23), [LuaLibs.cpp:38-58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L38), [lbaselib.cpp:672-676](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L672), [LuaUI.cpp:47-51](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L47), [LuaHandle.cpp:557-576](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L557), [LuaMenu.cpp:58-73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L58), [restrictions.cpp:25-49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/luasocket/src/restrictions.cpp#L25), [LuaLibs.cpp:38-43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L38).
    - `debug`: [LuaHandle.cpp:120-130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L120), [LuaHandle.cpp:2480-2513](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2480), [LuaHandleSynced.cpp:541-545](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L541).
    - Состояния и слои: [LuaInclude.h:216-222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaInclude.h#L216), [LuaInclude.h:220-222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaInclude.h#L220), [lstate.h:94-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstate.h#L94), [LuaContextData.h:28-115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L28), [LuaContextData.h:28-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaContextData.h#L28), [luaconf.h:736-755](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L736), [LuaUser.cpp:84-188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L84), [LuaParser.cpp:115-135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaParser.cpp#L115), [LuaHandle.cpp:4514-4557](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4514), [LuaHandleSynced.cpp:498-521](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L498), [LuaHandleSynced.cpp:117-146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L117).
    - Dev mode: [GameSetup.cpp:634-635](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L634), [Game.cpp:869-871](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L869), [LuaHandleSynced.cpp:2521-2526](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2521), [LuaVFS.cpp:253-260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L253), [LuaHandleSynced.cpp:541-545](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L541), [LuaHandle.cpp:588-588](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L588), [LuaHandle.cpp:4651-4672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4651), [LuaUI.cpp:92-94](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92), [gadgets.lua:31-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L31), [unit_script.lua:130-135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L130).
    - RmlUi/Sol2: [LuaUI.cpp:152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152), [LuaHandle.cpp:4745-4748](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4745), [RmlUi_Backend.cpp:177-193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L177), [RmlSolLua.cpp:42-74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/RmlSolLua.cpp#L42), [RmlUi_VFSFileInterface.cpp:15-24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_VFSFileInterface.cpp#L15), [LuaIntro.cpp:76-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76).

## Связанные материалы

- [limitations.md](limitations.md) — сводка ограничений языка и API.
- [sandboxing-security.md](sandboxing-security.md) — что отключено и почему.
- [lua-cpp-interaction.md](lua-cpp-interaction.md) — внутренняя механика C++ ↔ Lua.
- [memory-gc.md](memory-gc.md) — память, GC и лимиты.
- [contexts-overview.md](contexts-overview.md) — карта контекстов.

## Следующий шаг

Изучите [ограничения Lua-окружения Recoil](limitations.md) или перейдите к [песочнице и безопасности](sandboxing-security.md).
