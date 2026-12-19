# Ошибки Lua: диагностика и исправление

Страница объясняет, как Recoil Engine **2026.11.11** сообщает об ошибках Lua,
где искать traceback и чем отличаются synced/unsynced-контексты. Материал
опирается на pinned-исходники (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`);
реальные запуски проблемных скриптов не выполнялись (`PARTIAL`). См. также
[../performance/level2-lua.md](../performance/level2-lua.md) и
[../lua/modules-errors.md](../lua/modules-errors.md).

## Где искать ошибки

- **`infolog.txt`** (writable data-dir) и stdout — основной канал.
- **Секции логов:** включите `LogSections` (см. [logging.md](logging.md));
  например, для загрузки файлов полезны `LuaVFS`/`VFS`/`ArchiveScanner`.
- **Traceback в callin'ах:** движок добавляет traceback через встроенный
  `debug.traceback`, сохранённый в registry: `PushTracebackFuncToRegistry`
  открывает `debug`, забирает функцию traceback и выгружает библиотеку
  (`LUA_UNLOAD_LIB`). В synced-контексте `debug` недоступен, кроме этого
  traceback.
- **Сообщения при ошибках:** `RunCallInTraceback`/`RunCallIn` логируют ошибку с
  именем callin'а и текстом `[Internal Lua error: Call failure]`/traceback; при
  `LUA_ERRMEM` вызывается `CollectGarbage(true)` и `KillActiveHandle`.

## Типичные ошибки

| Симптом в логе | Причина | Что проверить |
|---|---|---|
| `[LuaVFS::Include(synced=...)]... file=... status=-1 ... File not seen by VFS (missing or in different VFS mode)` | Файл отсутствует или не виден в выбранном VFS-режиме | Имя/регистр, `VFS.FileExists`, режим (`VFS.GAME`/`MAP`/`BASE`/`RAW`); в synced `VFS.RAW` запрещён; см. [../file-formats/vfs.md](../file-formats/vfs.md) |
| Ошибка `loadbuf`/`pcall` из `VFS.Include` | Синтаксическая ошибка или ошибка при исполнении включаемого файла | Номер строки/файл в тексте; запустите `luac -p` локально; проверьте `return`/глобалы |
| `error`/traceback в callin (`GameFrame`, `Update`, `UnitCreated`, ...) | Runtime-ошибка Lua в обработчике | Текст ошибки и traceback; проверьте `nil`-поля, типы аргументов, удалённые API |
| `attempt to call a nil value` / `attempt to index a nil value` | Неверное имя функции/поля, API недоступен в этом контексте, `UnitDefs[id].customParams` отсутствует | Сравните с [../lua-api/index.md](../lua-api/index.md); проверьте `if x then`; в каком окружении (`Script.GetName()`) выполняется код |
| `bad argument #N to ...` / `Incorrect arguments to ...` | Неверные типы/число аргументов (часто строка из `[MODOPTIONS]` вместо числа) | `tonumber(...)`, сигнатура из справочника/исходника |
| `Incorrect data type for SendToUnsynced(), arg N` | Передан неподдерживаемый тип (функция/userdata и т.п.) | Допустимы `nil/boolean/number/string/table` |
| `[LuaHandle::CheckStack] <name> stack-top = ...` | Обработчик оставил значения на стеке Lua | Проверьте функции, вызываемые из C++; для `DEBUG_LUA` включается `ScopedStackChecker` ([`LuaCallInCheck.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaCallInCheck.h)) |
| `[OOM] synced=...` / `not enough memory` | Превышен `system.LuaAllocLimit` (default 1536 MiB) или нехватка памяти | Утечки/кэши, `Spring.GetLuaMemUsage()`, [memory-leaks.md](memory-leaks.md), [../lua/memory-gc.md](../lua/memory-gc.md) |
| `[LuaHandle::LoadCode] error=...` | Синтаксическая ошибка при загрузке `main.lua`/`draw.lua` | Загружаемый файл и строка; при ошибке handle завершается |
| Ошибка при загрузке гаджета `Failed to load: ...` | Ошибка в `LuaRules/Gadgets/*.lua` или `GetInfo` | Секция/имя файла; см. [gadget-not-loaded.md](../troubleshooting/gadget-not-loaded.md) |

## Sandbox и типовые «необъяснимые» nil

### Synced (`LuaRules/main.lua`, `LuaGaia/main.lua`)

- Доступны только `base`, `math`, `table`, `string`.
- Удалены/недоступны: `dofile`, `loadfile`, `loadlib`, `require`,
  `rawequal`/`rawget`/`rawset`, `newproxy`, `gcinfo`, `collectgarbage`.
- `math.random`/`math.randomseed` заменены синхронизируемыми версиями;
  `pairs`/`next` заменены `SyncedPairs`/`SyncedNext`.
- `debug` включается только в devmode; `io`/`os` отсутствуют.

### Unsynced (`LuaRules/draw.lua`, `LuaUI` и др.)

- Открыты `io`, `os`, `debug`, но `io.popen`,
  `os.exit/execute/tmpname/getenv` удалены; `LuaIO` ограничивает пути.

### Контекст и доступные API

- `Spring.CreateUnit` — функция synced-control API: она доступна в synced-коде
  (`LuaRules`/`LuaGaia`), но отсутствует в `LuaUI` (у виджета нет synced
  control). Ошибка `attempt to call a nil value` для `Spring.CreateUnit` или
  других synced-функций в виджете — признак неверного контекста.
- Проверяйте контекст через `Script.GetName()`; в split-обработчиках
  (`LuaRules`/`LuaGaia`) synced-часть может отправлять данные в unsynced через
  `SendToUnsynced`, а unsynced-часть читает их в `RecvFromSynced` и видит
  `SYNCED` proxy.
- `loadstring` в Lua больше не принимает байткод по умолчанию (2025.04, для
  безопасности; работает в devmode) — ошибка загрузки байткода ожидаема.

## Отладка гаджетов и виджетов

1. **Определите, кто именно упал.** В логе ищите `LuaRules Entry Point`,
   `LuaUI Entry Point`, `Loaded SYNCED gadget`, `Loaded UNSYNCED gadget`,
   `disabled ...`. В самом скрипте можно вывести `Spring.Echo(Script.GetName())`.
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

3. **Оборачивайте необязательные операции в `pcall`/`xpcall`** (особенно при
   работе с `UnitDefs`/`VFS`/`loadstring`). Для traceback в unsynced можно
   использовать `debug.traceback`; в synced доступен только движковый traceback.
4. **Уменьшайте область поиска:** отключайте виджеты/гаджеты по одному (в
   тестовой копии игры), включайте `LogSections` для нужных подсистем,
   проверяйте `infolog.txt` после чистой перезагрузки (`/luarules reload`,
   `/luaui reload` — см. [../configuration/commands-unsynced.md](../configuration/commands-unsynced.md)).
5. **Временные файлы/лог из unsynced:** `io.open("debug.log", "a")` пишет в
   writable data-dir; для synced используйте `SendToUnsynced` + запись из
   unsynced.

## Ошибки, связанные с синхронизацией

- Вызов `Spring.Set*`/изменение synced-состояния из unsynced-кода недопустимо;
  такие ошибки часто выглядят как «нет эффекта» или desync.
- Использование `os.clock`, `os.time`, `io`, `math.random` (в synced заменён),
  обход `pairs` в synced-таблицах с непредсказуемым порядком, зависимость от
  порядка вызовов вне движка может дать desync. См.
  [desync-debugging.md](desync-debugging.md).
- Диагностика desync не ограничивается Lua-ошибками: проверяйте
  `Spring.GetPrevFrameSyncChecksum()` и `/DumpState`.

## Типичные ошибки диагностики

| Ошибка | Почему это мешает | Как правильно |
|---|---|---|
| Ловить ошибку через `pcall` и молча продолжать | Исключение не попадает в лог, симптом теряется | Логируйте `err` и контекст (`Script.GetName()`) |
| Искать synced-ошибку в `LuaUI`-логе или наоборот | Контексты имеют разные sandbox и API | Проверяйте, какой handle пишет в лог, и `Script.GetName()` |
| Запускать только release-сборку с `Log.DEBUG` | Часть `LOG.DEBUG`/`LOG.INFO` подавлена секциями | Явно включайте `LogSections` и нужный уровень |
| Полагаться на порядок `pairs` в synced-коде | Порядок недетерминирован и может ломать sync | Сортируйте ключи или используйте массивы/`SyncedPairs` |
| Считать ошибкой отсутствие `io`/`os` в synced | Это by design sandbox | Переносите файловые операции в unsynced |

??? note "Внутреннее устройство движка (C++)"
    - `PushTracebackFuncToRegistry` открывает `debug`, сохраняет `debug.traceback`
      в registry и выгружает библиотеку (`LUA_UNLOAD_LIB`): в synced-контексте
      `debug` недоступен, кроме этого traceback
      ([`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L118-L130)).
    - `RunCallInTraceback`/`RunCallIn` логируют `[Internal Lua error: Call failure]`
      и traceback; при `LUA_ERRMEM` вызывают `CollectGarbage(true)` и
      `KillActiveHandle`
      ([`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L426-L470),
      [`LuaHandle.cpp:500-516`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L500-L516)).
    - Sandbox synced-библиотек: [`LuaLibs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L18-L32),
      [`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L448-L492).
    - Состав API контекстов: `CUnsyncedLuaHandle::Init` подключает
      `LuaSyncedRead`, `LuaUnsyncedCtrl`, `LuaUnsyncedRead`; `CSyncedLuaHandle::Init`
      дополнительно подключает `LuaSyncedCtrl`
      ([`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L129-L134),
      [`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L508-L511)).
    - Тип ошибки `Incorrect data type for SendToUnsynced()` проверяется в
      `CSyncedLuaHandle::SendToUnsynced`
      ([`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035-L2065)).
    - `loadstring` с байткодом вне devmode отклоняется с 2025.04
      ([`changelog-2025-04.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-04.markdown#L28)).
    - `Script.GetName()` определён в Lua-интерфейсе C++ (см.
      [`LuaHandle.cpp:4555-4570`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4555-L4570)).

## Ограничения

- Traceback Lua указывает на Lua-функции; ошибки C++ (например, `content_error`
  при загрузке модели) ищутся в `infolog.txt` и [cpp-crash.md](cpp-crash.md).
- В release-сборке часть `LOG.DEBUG` сообщений может фильтроваться настройками
  секций/уровней; включайте нужные секции явно.
- В этом окружении проблемные Lua-скрипты не запускались (`PARTIAL`).

## Связанные разделы

- [logging.md](logging.md), [cpp-crash.md](cpp-crash.md),
  [desync-debugging.md](desync-debugging.md)
- [../troubleshooting/lua-script-errors.md](../troubleshooting/lua-script-errors.md),
  [../troubleshooting/widget-not-shown.md](../troubleshooting/widget-not-shown.md),
  [../troubleshooting/gadget-not-loaded.md](../troubleshooting/gadget-not-loaded.md)
- [../lua/index.md](../lua/index.md), [../lua/modules-errors.md](../lua/modules-errors.md), [../lua/sandboxing-security.md](../lua/sandboxing-security.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaHandle.cpp`, `LuaHandleSynced.cpp`, `LuaVFS.cpp`, `LuaLibs.cpp`,
      `LuaIO.cpp`, `LuaCallInCheck.h`, `rts/System/Log/*`,
      `doc/site/content/docs/guides/wupget.md`.
    - Поведение sandbox и сообщения об ошибках подтверждены по pinned-исходникам
      (`VERIFIED_SOURCE`); практические запуски не выполнялись (`PARTIAL`).

## Следующий шаг

Если ошибка Lua перерастает в падение процесса или зависание, смотрите
[cpp-crash.md](cpp-crash.md).
