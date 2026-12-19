# Виджет не отображается или не загружается

Симптомы: виджет отсутствует в списке/не работает, в логе нет его загрузки,
ошибки `Failed to load` или `Script.Kill`. Страница разбирает загрузку LuaUI и
типичные причины в Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Факты сверены с pinned-
исходниками (`VERIFIED_SOURCE`); виджеты в этом окружении не запускались
(`PARTIAL`).

## Как загружается LuaUI

- **`CLuaUI` выбирает режим:** `SPRING_VFS_MOD` в обычном режиме или
  `SPRING_VFS_RAW_FIRST` при devmode (`CLuaHandle::GetDevMode()`).
- **Файл входа:** `luaui.lua`, если он есть в VFS, иначе `LuaUI/main.lua`; в
  лог пишется `LuaUI Entry Point: "<file>"`. Если код пуст — `KillLua()`,
  LuaUI не запускается.
- **`LuaSocketEnabled`** (readOnly config, default true) включает LuaSocket.
- **Загрузчик виджетов** обычно находится в `LuaHandler`/`widgets.lua`
  (basecontent или игра). В `rts/Lua` `CLuaUI` предоставляет API и callin'ы;
  конкретный загрузчик виджетов ищет `.lua` в каталогах widgets, проверяет
  `widget:GetInfo()` и вызывает `Initialize` (см. `cont/LuaUI` и basecontent
  `LuaHandler`; ссылка: [../widgets/index.md](../widgets/index.md)).
- **`luaui.lua` из установленного движка** загружает `LuaUI/main.lua` в режиме
  `VFS.RAW_ONLY` (локальный UI пользователя); если файла нет —
  `Script.Kill('Failed to load LuaUI/main.lua')`.

## Проверенные причины

| Симптом/сообщение | Причина | Что проверить / решение |
|---|---|---|
| Нет `LuaUI Entry Point` в логе | Нет `luaui.lua`/`LuaUI/main.lua` в доступном VFS-режиме | В обычном режиме `CLuaUI` смотрит `SPRING_VFS_MOD` (игра/зависимости), а не loose `LuaUI/` в каталоге движка; локальный `LuaUI/main.lua` виден через `VFS.RAW_ONLY` только если загружен `luaui.lua` и файл существует. Если игра не поставляет LuaUI-файлы, ошибка укажет на отсутствие |
| `Failed to load: <file> (no GetInfo() call)` или ошибка в `GetInfo` | Ошибка в `GetInfo()`/обработчике | `GetInfo()` должен возвращать таблицу (`name`, `desc`, `author`, `date`, `license`, `layer`, `enabled`). Пустой `enabled=false`/`fromZip`-условия означают, что виджет не активируется автоматически (см. `LuaUI/widgets.lua` в `cont/LuaUI`: `no GetInfo() call`, `duplicate name`, `enabled`) |
| `Failed to load: <basename> (<err>)` | Ошибка при загрузке/инициализации | Смотрите traceback Lua в `infolog.txt`; часто неверный API (например, synced-only функции) или nil-обращение |
| Виджет удалён после ошибки в callin | Включён `SAFEWRAP`: ошибка в callin удаляет виджет с записью `Removed gadget/...` | Исправьте ошибку в `Initialize`/`Draw`/`Update`; проверьте API и типы аргументов |
| Виджет есть, но отключён | `/luaui disable` или пользовательские настройки/`LuaUI/Config` | Проверьте `/luaui list` и консольные команды ([../configuration/commands-unsynced.md](../configuration/commands-unsynced.md)) |
| Виджет не находится в архиве/не виден | Неверный путь/архив | `LuaUI`-файлы игры должны быть в её архиве (`LuaUI/main.lua` или `luaui.lua`); для разработки включите devmode (`LuaDevMode=1` в start script) или используйте локальный `LuaUI` через `luaui.lua` (`VFS.RAW_ONLY`), помня, что это unsynced/локально |

## Диагностика

```ini
# springsettings.cfg
LogSections = LuaVFS:20,VFS:30
LogFlushLevel = 40
```

- Ищите в `infolog.txt`: `LuaUI Entry Point:`, `LuaUI v...`, `Loaded widget`,
  `Failed to load:`, `LuaUI: loaded unsafe gadget` (если применимо),
  `disabled`.
- Проверьте, что `CLuaUI` создан: в логе присутствует `LuaUI Entry Point`.
- Выведите `Script.GetName()` и `Spring.GetModOptions()` из подозрительного
  виджета через `Spring.Echo`.
- В `spring-headless` визуальные виджеты не рисуются, но загрузка LuaUI и
  ошибки могут быть видны в логе; для проверки отрисовки и UI используйте
  обычный `spring` (или `--background-window`).

## Типичные ошибки

| Ошибка | Причина | Решение |
|---|---|---|
| Виджет не виден в `spring-headless` | Headless не рендерит UI | Проверяйте отрисовку в обычном `spring`/`--background-window` |
| Виджет не загрузился после переименования файла | `luaui.lua`/`LuaUI/main.lua` не найден в нужном VFS-режиме | Проверьте `LuaUI Entry Point` и путь в архиве; регистр имён |
| `no GetInfo() call` | Загрузчик не нашёл `widget:GetInfo()` | Реализуйте `GetInfo()` с обязательными полями и возвращайте таблицу |
| Виджет пропал после ошибки в `Draw`/`Update` | Ошибка Lua в callin + `SAFEWRAP` | Исправьте traceback; не вызывайте synced-only API из LuaUI |
| `enabled = false` в `GetInfo` | Виджет отключён своим же `GetInfo`/настройками | Верните `enabled = true` или включите в `/luaui` |
| `attempt to call a nil value` для `Spring.CreateUnit` в виджете | Synced-control API недоступен в LuaUI | Отправьте запрос в synced-гаджет (`Spring.SendLuaRulesMsg`) |
| Локальный виджет не грузится в обычной игре | Нет `luaui.lua`/devmode для RAW_ONLY | Включите devmode/запустите с локальным `luaui.lua`; помните про unsynced |

??? note "Внутреннее устройство движка (C++)"
    - Выбор файла входа и `KillLua()`:
      [`LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L65-L120).
    - Режимы VFS/контексты:
      [`LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp),
      `rts/Lua/LuaHandle.cpp`, `rts/Lua/LuaLibs.cpp`.
    - Загрузчик виджетов (Lua): `cont/LuaUI/widgets.lua`, `cont/LuaUI/main.lua`,
      `cont/luaui.lua`.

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
- [../user-interface/rmlui.md](../user-interface/rmlui.md)
- [../widgets/index.md](../widgets/index.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaUI.cpp`, `rts/Lua/LuaHandle.cpp`, `rts/Lua/LuaLibs.cpp`,
      `cont/LuaUI/widgets.lua`, `cont/LuaUI/main.lua`, `cont/luaui.lua`,
      `doc/site/content/changelogs/changelog-2025-01-6.markdown`.
    - Сообщения и режимы загрузки подтверждены по pinned-исходникам
      (`VERIFIED_SOURCE`); запуски виджетов не выполнялись (`PARTIAL`).

## Следующий шаг

Если проблема в игровом скрипте, а не в UI, переходите к
[gadget-not-loaded.md](gadget-not-loaded.md).
