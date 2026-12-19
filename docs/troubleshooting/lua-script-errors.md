# Ошибки Lua-скриптов

Краткий troubleshooting по ошибкам Lua в Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): где смотреть traceback, какие
сообщения типичны и как быстро локализовать проблему. Подробная теория и
sandbox — в [../debugging/lua-errors.md](../debugging/lua-errors.md),
[../lua/modules-errors.md](../lua/modules-errors.md) и
[../performance/level2-lua.md](../performance/level2-lua.md). Реальные запуски
скриптов в этом окружении не выполнялись (`PARTIAL`).

## Где смотреть

- `infolog.txt` в writable data-dir.
- Секции: `LogSections = LuaVFS:20,VFS:30` и др.; список доступных секций
  печатается в `<Log Sections>` в начале `infolog.txt`.
- Traceback для ошибок callin'ов движок формирует через `debug.traceback`;
  ищите `[Internal Lua error: Call failure]`, `stack traceback:`.
- Имя Lua-контекста возвращает `Script.GetName()` (`LuaRules`, `LuaGaia`,
  `LuaUI`, `LuaMenu`, `LuaIntro`)
  ([`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4555-L4570)).

## Типичные ошибки

| Ошибка | Вероятная причина | Решение |
|---|---|---|
| `File not seen by VFS (missing or in different VFS mode)` из `VFS.Include`/`LoadFile` | Неверный путь/регистр или VFS-режим; synced не видит `RAW`/`MENU` | Проверьте `VFS.FileExists(path, VFS.GAME/MAP/BASE)`, используйте нижний регистр; см. [../file-formats/vfs.md](../file-formats/vfs.md) |
| `loadbuf`/`pcall` error во `VFS.Include` | Синтаксис/ошибка включаемого файла | Смотрите имя файла и строку; проверьте `luac -p`; файл должен возвращать значение, если используется как модуль |
| `Failed to load: <file>` у виджета/гаджета | Синтаксическая ошибка или ошибка в `GetInfo`/загрузке | См. [widget-not-shown.md](widget-not-shown.md), [gadget-not-loaded.md](gadget-not-loaded.md) |
| `attempt to call a nil value` для `Spring.CreateUnit` в виджете | Функция synced-only/недоступна в LuaUI | Вызывайте synced-API из synced-гаджета; для UI используйте `Spring.SendLuaRulesMsg`/приказы |
| `attempt to index a nil value` | Нет поля (например, `UnitDefs[id]` = nil, `customParams` отсутствует) | Проверяйте `if ud and ud.customParams then`; проверьте `UnitID` (`Spring.ValidUnitID`) |
| `bad argument #N` / `Incorrect arguments` | Значения из `[MODOPTIONS]` — строки; неверный тип/число аргументов | `tonumber(...)`, сверьте сигнатуру в [../lua-api/index.md](../lua-api/index.md) |
| `Incorrect data type for SendToUnsynced()` | Передан неподдерживаемый тип | Разрешены `nil/boolean/number/string/table` |
| `Incorrect arguments to Spring.Log` | Меньше 3 аргументов или неверный уровень | `Spring.Log(section, LOG.INFO, ...)`; см. [../debugging/logging.md](../debugging/logging.md) |
| `[LuaHandle::CheckStack] ... stack-top = N` | Обработчик оставил значения на стеке | Проверьте возвращаемые значения callin'а (движок ожидает определённое число) |
| `[OOM] synced=...` / `not enough memory` | Превышен `LuaAllocLimit` (по умолчанию 1536 MiB) | Утечки/кэши, `GetLuaMemUsage`; см. [../debugging/memory-leaks.md](../debugging/memory-leaks.md) |
| `collectgarbage`/`io`/`os` — nil в synced | Sandbox synced-Lua | Недоступно by design; для записи используйте unsynced часть + `SendToUnsynced` |
| Lua-ошибка только в мультиплеере/после обновления | Изменения API/удалённые функции (2025–2026) | Проверьте [../migration/from-spring.md](../migration/from-spring.md), `LOG.DEPRECATED` сообщения в логе |

## Практическая диагностика

```lua
-- В unsynced части (LuaUI/LuaRules draw) можно писать свой лог
local function dbg(...)
    local parts = {}
    for i = 1, select("#", ...) do parts[i] = tostring(select(i, ...)) end
    Spring.Log("MyScript", LOG.INFO, table.concat(parts, " "))
end

local ok, err = pcall(function()
    -- подозрительный код
end)
if not ok then dbg("caught:", err) end
```

- Локализуйте скрипт: отключайте виджеты/гаджеты по одному в копии игры или
  используйте `Enabled`/`GetInfo().enabled`; перезагружайте `/luarules reload`
  / `/luaui reload` (см. [../configuration/commands-unsynced.md](../configuration/commands-unsynced.md)).
- Для synced-гаджетов помните, что `pairs`/`next` заменены на синхронизируемые
  версии, а `math.random` — на synced RNG; ошибки, зависящие от порядка
  обхода, могут не проявляться в одиночной игре, но ломать sync.
- Сообщения об устаревшем API имеют уровень `LOG.DEPRECATED` (37): включите
  `LogSections`/уровень, чтобы увидеть их.
- Проверяйте `Script.GetName()`: контексты различаются по доступным API
  (`LuaUI` не имеет synced-control, synced-часть не имеет `io`/`os`).

## Типичные ошибки диагностики

| Ошибка | Почему мешает | Как правильно |
|---|---|---|
| `pcall` без логирования ошибки | Симптом «ничего не работает» без причины | Логируйте `err` и `Script.GetName()` |
| Искать synced-ошибку в виджете | В `LuaUI` другой набор API | Проверяйте, какой обработчик и контекст выполняет код |
| Путать `nil`-поле с ошибкой API | `UnitDefs[id].customParams` может отсутствовать | Проверяйте `if` перед обращением, используйте `ValidUnitID` |
| Ждать `io` в synced-коде | Это запрещено sandbox | Используйте `Spring.Log` и unsynced-часть |
| Считать предупреждение `DEPRECATED` безвредным | API может быть удалено в следующей версии | Исправляйте вызовы по [../migration/from-spring.md](../migration/from-spring.md) |

## Ограничения

- Без запуска конкретной игры/скрипта точную причину указать нельзя
  (`PARTIAL`); таблица покрывает проверенные по исходникам классы ошибок.
- Ошибки C++ (например, `content_error`, падение) не являются Lua-ошибками —
  см. [../debugging/cpp-crash.md](../debugging/cpp-crash.md).

## Связанные разделы

- [../debugging/lua-errors.md](../debugging/lua-errors.md),
  [../debugging/logging.md](../debugging/logging.md)
- [widget-not-shown.md](widget-not-shown.md), [gadget-not-loaded.md](gadget-not-loaded.md)
- [../lua/index.md](../lua/index.md), [../lua-api/index.md](../lua-api/index.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaHandle.cpp`, `LuaHandleSynced.cpp`, `LuaVFS.cpp`, `LuaIO.cpp`,
      `LuaLibs.cpp`, `rts/System/Log/*`.
    - Текст ошибок и sandbox-поведение подтверждены по pinned-исходникам
      (`VERIFIED_SOURCE`); запуски не выполнялись (`PARTIAL`).

## Следующий шаг

Если ошибок Lua нет, но интерфейс не появляется, переходите к
[widget-not-shown.md](widget-not-shown.md).
