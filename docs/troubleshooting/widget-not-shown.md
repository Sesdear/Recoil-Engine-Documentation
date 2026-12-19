# Виджет не отображается или не загружается

Симптомы: виджет отсутствует в списке/не работает, в логе нет его загрузки,
ошибки `Failed to load` или `Script.Kill`.

## Как загружается LuaUI

- `CLuaUI` выбирает режим: `SPRING_VFS_MOD` в обычном режиме или
  `SPRING_VFS_RAW_FIRST` при devmode (`CLuaHandle::GetDevMode()`). Файл входа:
  `luaui.lua`, если он есть в VFS, иначе `LuaUI/main.lua`; в лог пишется
  `LuaUI Entry Point: "<file>"`. Если код пуст — `KillLua()`, LuaUI не
  запускается ([`LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L65-L120)).
- `LuaSocketEnabled` (readOnly config, default true) включает LuaSocket.
- Загрузка виджетов обычно выполняется обработчиком `LuaHandler`/`widgets.lua`
  (basecontent или игра). В `rts/Lua` `CLuaUI` предоставляет API и callin'ы;
  конкретный загрузчик виджетов ищет `.lua` в каталогах widgets, проверяет
  `widget:GetInfo()` и вызывает `Initialize` (см. `cont/LuaUI` и basecontent
  `LuaHandler`; ссылка: [../widgets/index.md](../widgets/index.md), если
  страница присутствует).
- `luaui.lua` из установленного движка загружает `LuaUI/main.lua` в режиме
  `VFS.RAW_ONLY` (локальный UI пользователя); если файла нет —
  `Script.Kill('Failed to load LuaUI/main.lua')`.

## Проверенные причины проблем

1. **Нет `luaui.lua`/`LuaUI/main.lua` в доступном VFS-режиме.** В обычном
   режиме `CLuaUI` смотрит `SPRING_VFS_MOD` (игра/зависимости), а не loose
   `LuaUI/` в каталоге движка; локальный `LuaUI/main.lua` виден через
   `VFS.RAW_ONLY` только если загружен `luaui.lua` и файл существует. Если
   игра не поставляет LuaUI-файлы, `LuaUI Entry Point`/ошибка загрузки укажут
   на отсутствие.
2. **Ошибка в `GetInfo()`:** обработчик пишет
   `Failed to load: <file> (no GetInfo() call)` или ошибку в `GetInfo`;
   `GetInfo()` должен возвращать таблицу (`name`, `desc`, `author`, `date`,
   `license`, `layer`, `enabled`). Пустой `enabled=false`/`fromZip`-условия
   означают, что виджет не активируется автоматически (см. `LuaUI/widgets.lua`
   в `cont/LuaUI`: проверка `no GetInfo() call`, `duplicate name`, `enabled`).
3. **Ошибка при загрузке/инициализации:** `Failed to load: <basename> (<err>)`;
   с включённым `SAFEWRAP` ошибка в callin удаляет виджет с записью
   `Removed gadget/...` (в `LuaGadgets`/`LuaUI` handler — см. соответствующий
   `gadgets.lua`/`widgets.lua`).
4. **Виджет отключён пользователем/конфигом:** `/luaui disable` или
   пользовательские настройки/`LuaUI/Config` могут отключать виджеты; проверьте
   `/luaui list`/консольные команды ([../configuration/commands-unsynced.md](../configuration/commands-unsynced.md)).
5. **Ошибка в `Initialize`/`Draw`/`Update`:** смотрите traceback Lua в
   `infolog.txt`; часто это неверный API (например, synced-only функции) или
   nil-обращение.
6. **Неверный путь/архив:** `LuaUI`-файлы игры должны быть в её архиве
   (`LuaUI/main.lua` или `luaui.lua`); для разработки включите devmode
   (`LuaDevMode=1` в start script) или используйте локальный `LuaUI` через
   `luaui.lua` (`VFS.RAW_ONLY`), но помните, что это unsynced/локально.

## Диагностика

```ini
# springsettings.cfg
LogSections = LuaVFS:20,VFS:30
LogFlushLevel = 40
```

- Ищите в `infolog.txt`: `LuaUI Entry Point:`, `LuaUI v...`, `Loaded widget`,
  `Failed to load:`, `LuaUI: loaded unsafe gadget` (если применимо), `disabled`.
- Проверьте, что `CLuaUI` создан: в логе присутствует `LuaUI Entry Point`.
- Выведите `Script.GetName()` и `Spring.GetModOptions()` из подозрительного
  виджета через `Spring.Echo`.
- Для проверки загрузки без игры используйте `spring-headless`? Нет —
  визуальные виджеты в headless не рисуются, но загрузка LuaUI может
  происходить; для UI-проверки нужен обычный `spring` (или
  `--background-window`).

## Ограничения

- Логика загрузки виджетов в значительной степени находится в
  `cont/LuaUI`/игровых Lua-файлах, а не в C++; называние точных полей
  `GetInfo`/конфига может отличаться в конкретной версии игры. Проверяйте
  `infolog.txt` и файлы игры в первую очередь (`PARTIAL`).
- В этом окружении виджеты не запускались (`PARTIAL`).

## Связанные разделы

- [../debugging/lua-errors.md](../debugging/lua-errors.md),
  [../debugging/logging.md](../debugging/logging.md)
- [lua-script-errors.md](lua-script-errors.md), [gadget-not-loaded.md](gadget-not-loaded.md)
- [../performance/level2-lua.md](../performance/level2-lua.md)
- [../user-interface/rmlui.md](../user-interface/rmlui.md) (если используется RmlUi)

## Источники

`rts/Lua/LuaUI.cpp`, `rts/Lua/LuaHandle.cpp`, `rts/Lua/LuaLibs.cpp`,
`cont/LuaUI/widgets.lua`, `cont/LuaUI/main.lua`, `cont/luaui.lua`,
`doc/site/content/changelogs/changelog-2025-01-6.markdown`.
