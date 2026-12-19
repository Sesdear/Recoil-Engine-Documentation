# Ошибки Lua: диагностика и исправление

Как Recoil Engine 2026.11.11 сообщает об ошибках Lua, где их искать и чем
отличаются synced/unsynced-контексты. См. также
[../performance/level2-lua.md](../performance/level2-lua.md) и
[../lua/modules-errors.md](../lua/modules-errors.md).

## Где искать ошибки

- **`infolog.txt`** (writable data-dir) и stdout — основной канал.
- Секции логов: включите `LogSections` (см. [logging.md](logging.md));
  например, для загрузки файлов полезны `LuaVFS`/`VFS`/`ArchiveScanner`.
- Для Lua-ошибок в callin'ах движок добавляет traceback через встроенный
  `debug.traceback`, сохранённый в registry: `PushTracebackFuncToRegistry`
  открывает `debug`, забирает функцию traceback и выгружает библиотеку
  (`LUA_UNLOAD_LIB`) — в synced-контексте `debug` недоступен, кроме этого
  traceback ([`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L118-L130)).
- `RunCallInTraceback`/`RunCallIn` логируют ошибку с именем callin'а и текстом
  `[Internal Lua error: Call failure]`/traceback; при `LUA_ERRMEM` вызывается
  `CollectGarbage(true)` и `KillActiveHandle` ([`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L426-L470),
  [`LuaHandle.cpp:500-516`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L500-L516)).

## Типовые классы ошибок

| Симптом в логе | Причина | Что проверить |
|---|---|---|
| `[LuaVFS::Include(synced=...)]... file=... status=-1 ... File not seen by VFS (missing or in different VFS mode)` | Файл отсутствует или не виден в выбранном VFS-режиме | Имя/регистр, `VFS.FileExists`, режим (`VFS.GAME`/`MAP`/`BASE`/`RAW`); в synced `VFS.RAW` запрещён; см. [../file-formats/vfs.md](../file-formats/vfs.md) |
| Ошибка `loadbuf`/`pcall` из `VFS.Include` | Синтаксическая ошибка или ошибка при исполнении включаемого файла | Номер строки/файл в тексте; запустите `luac -p` локально; проверьте `return`/глобалы |
| `error`/traceback в callin (`GameFrame`, `Update`, `UnitCreated`, ...) | Runtime-ошибка Lua в обработчике | Текст ошибки и traceback; проверьте `nil`-поля, типы аргументов, удалённые API |
| `attempt to call a nil value` / `attempt to index a nil value` | Неверное имя функции/поля, API недоступен в этом контексте, `UnitDefs[id].customParams` отсутствует | Сравните с [../lua-api/index.md](../lua-api/index.md); проверьте `if x then`; в каком окружении (`Script.GetName()`) выполняется код |
| `bad argument #N to ...` / `Incorrect arguments to ...` | Неверные типы/число аргументов (часто строка из `[MODOPTIONS]` вместо числа) | `tonumber(...)`, сигнатура из справочника/исходника |
| `Incorrect data type for SendToUnsynced(), arg N` | Передан неподдерживаемый тип (функция/userdata и т.п.) | Допустимы `nil/boolean/number/string/table` ([`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035-L2065)) |
| `[LuaHandle::CheckStack] <name> stack-top = ...` | Обработчик оставил значения на стеке Lua | Проверьте функции, вызываемые из C++; для `DEBUG_LUA` включается `ScopedStackChecker` ([`LuaCallInCheck.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaCallInCheck.h)) |
| `[OOM] synced=...` / `not enough memory` | Превышен `system.LuaAllocLimit` (default 1536 MiB) или нехватка памяти | Утечки/кэши, `Spring.GetLuaMemUsage()`, [memory-leaks.md](memory-leaks.md), [../lua/memory-gc.md](../lua/memory-gc.md) |
| `[LuaHandle::LoadCode] error=...` | Синтаксическая ошибка при загрузке `main.lua`/`draw.lua` | Загружаемый файл и строка; при ошибке handle завершается |
| Ошибка при загрузке гаджета `Failed to load: ...` | Ошибка в `LuaRules/Gadgets/*.lua` или `GetInfo` | Секция/имя файла; см. [gadget-not-loaded.md](../troubleshooting/gadget-not-loaded.md) |

## Sandbox и типовые «необъяснимые» nil

- **Synced** (`LuaRules/main.lua`, `LuaGaia/main.lua`): доступны только
  `base`, `math`, `table`, `string`; удалены `dofile`, `loadfile`, `loadlib`,
  `require`, `rawequal/rawget/rawset`, `newproxy`, `gcinfo`, `collectgarbage`;
  `math.random/randomseed` заменены синхронизируемыми; `pairs`/`next` заменены
  `SyncedPairs`/`SyncedNext`. `debug` включается только в devmode; `io`/`os`
  отсутствуют ([`LuaLibs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L18-L32),
  [`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L448-L492)).
- **Unsynced** (`LuaRules/draw.lua` и др.): открыты `io`, `os`, `debug`, но
  `io.popen`, `os.exit/execute/tmpname/getenv` удалены; `LuaIO` ограничивает
  пути (см. [../file-formats/vfs.md](../file-formats/vfs.md)).
- В synced-коде **нельзя** вызывать `Spring.CreateUnit`? — можно (это
  `LuaSyncedCtrl`), а в `LuaUI` — нельзя (нет synced ctrl); ошибки
  «attempt to call a nil value» для `Spring.CreateUnit`/synced-функций в
  виджете — признак неверного контекста. Проверяйте контекст через
  `Script.GetName()` и `Spring.GetModOptions`/наличие `SendToUnsynced` для
  split-гаджетов ([`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4555-L4570)).
- `loadstring` в Lua больше не принимает байткод по умолчанию (2025.04,
  для безопасности; работает в devmode) — ошибка загрузки байткода ожидаема
  ([`changelog-2025-04.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-04.markdown#L28)).

## Отладка гаджетов и виджетов

1. **Определите, кто именно упал.** В логе ищите `LuaRules Entry Point`,
   `LuaUI Entry Point`, `Loaded SYNCED gadget`, `Loaded UNSYNCED gadget`,
   `disabled ...`. В самом скрипте можно вывести
   `Spring.Echo(Script.GetName())`.
2. **Логируйте с секцией и уровнем:**

```lua
local function debugLog(...)
    Spring.Log("MyWidget", LOG.INFO, table.concat({...}, " "))
end

local ok, err = pcall(function()
    -- подозрительный код
end)
if not ok then
    debugLog("error:", err)
end
```

3. **Проверяйте `pcall`/`xpcall` вокруг необязательных операций** (особенно
   при работе с `UnitDefs`/`VFS`/`loadstring`); для traceback в unsynced можно
   использовать `debug.traceback` (в synced — только движковый traceback).
4. **Уменьшайте область поиска:** отключайте виджеты/гаджеты по одному
   (в тестовой копии игры), включайте `LogSections` для нужных подсистем,
   проверяйте `infolog.txt` после чистой перезагрузки (`/luarules reload`,
   `/luaui reload` — см. [../configuration/commands-unsynced.md](../configuration/commands-unsynced.md)).
5. **Временные файлы/лог из unsynced:** `io.open("debug.log", "a")` пишет в
   writable data-dir; для synced используйте `SendToUnsynced` + запись из
   unsynced.

## Ошибки, связанные с синхронизацией

- Вызов `Spring.Set*`/изменение synced-состояния из unsynced-кода недопустимо;
  такие ошибки часто выглядят как «нет эффекта» или desync.
- Использование `os.clock`, `os.time`, `io`, `math.random` (в synced
  заменён), обход `pairs` в synced-таблицах с непредсказуемым порядком,
  зависимость от порядка вызовов вне движка может дать desync. См.
  [desync-debugging.md](desync-debugging.md).
- Диагностика desync не ограничивается Lua-ошибками: проверяйте
  `Spring.GetPrevFrameSyncChecksum()` и `/DumpState`.

## Ограничения

- Traceback Lua указывает на Lua-функции; ошибки C++ (например, `content_error`
  при загрузке модели) ищутся в `infolog.txt` и [cpp-crash.md](cpp-crash.md).
- В release-сборке часть `LOG.DEBUG` сообщений может фильтроваться настройками
  секций/уровней; включайте нужные секции явно.
- Поведение `pairs` в synced-таблицах и порядок обхода зависят от реализации
  Lua VM; не используйте его для детерминированной логики.

## Связанные разделы

- [logging.md](logging.md), [cpp-crash.md](cpp-crash.md),
  [desync-debugging.md](desync-debugging.md)
- [../troubleshooting/lua-script-errors.md](../troubleshooting/lua-script-errors.md),
  [../troubleshooting/widget-not-shown.md](../troubleshooting/widget-not-shown.md),
  [../troubleshooting/gadget-not-loaded.md](../troubleshooting/gadget-not-loaded.md)
- [../lua/index.md](../lua/index.md), [../lua/modules-errors.md](../lua/modules-errors.md)

## Источники

`rts/Lua/LuaHandle.cpp`, `LuaHandleSynced.cpp`, `LuaVFS.cpp`, `LuaLibs.cpp`,
`LuaIO.cpp`, `LuaCallInCheck.h`, `rts/System/Log/*`,
`doc/site/content/docs/guides/wupget.md`.
