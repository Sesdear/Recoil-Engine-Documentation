# Примеры Lua для Recoil

Каталог содержит минимальные примеры для разных Lua-контекстов Recoil Engine 2026.11.11 (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Они показывают структуру гаджета, виджета и передачи данных между контекстами; каждый файл можно взять за основу и проверить в своей игре.

## Что это такое

Здесь лежат три небольших `.lua`-файла-примера, а не готовая библиотека. Они демонстрируют обязательные call-in'ы (`GetInfo`, `Initialize`, `DrawScreen`, `GameFrame`, `RecvFromSynced`) и типовые связки API. Используемые функции подтверждены по исходникам pinned commit, а синтаксис проверен статически; внутри движка примеры не запускались.

## Статус проверки

- Все три файла проверены **статически** на синтаксис Lua 5.1 (LuaJIT `loadfile` и `luac -p`); в движке они **не запускались**.
- Используемые API сверены с исходниками pinned commit (ссылки в комментариях и в тематических главах). Runtime-проверка ограничивалась отдельными зондами окружений (см. [../index.md](../index.md)).
- Статус примеров: `VERIFIED_SOURCE` для использованных имён/сигнатур, синтаксис проверен статически; поведение в игре — `UNVERIFIED`.

## Файлы

| Файл | Контекст | Куда положить | Что показывает |
|---|---|---|---|
| `gadget-counter.lua` | `LuaRules` (synced + unsynced) | `LuaRules/Gadgets/gadget-counter.lua` | `gadget:GetInfo()`, `gadgetHandler:IsSyncedCode()`, `UnitCreated`, `SendToUnsynced` → `RecvFromSynced`, `Spring.Log` с `LOG.INFO`. |
| `widget-resource-overlay.lua` | `LuaUI` | `LuaUI/Widgets/widget-resource-overlay.lua` | `widget:GetInfo()`, `Initialize`, `DrawScreen`, `Spring.GetLocalTeamID`, `Spring.GetTeamResources`, `gl.GetViewSizes`, `gl.Color`, `gl.Rect`, `gl.Text`. |
| `calls-between-contexts.lua` | `LuaRules` (synced + unsynced) | `LuaRules/Gadgets/calls-between-contexts.lua` | `SendToUnsynced` с таблицей, `RecvFromSynced`, проверка `Script.LuaUI("OnUnitCount")` и вызов `Script.LuaUI.OnUnitCount`, `Spring.SendLuaUIMsg`. |

## Требования и подключение

- Гаджеты (`gadget-counter.lua`, `calls-between-contexts.lua`) требуют, чтобы `LuaRules/main.lua` и `LuaRules/draw.lua` подключали базовый `LuaGadgets/gadgets.lua` (или совместимый обработчик) и игра предоставляла `LuaRules/main.lua`/`draw.lua`. См. [../luarules.md](../luarules.md).
- `LuaRules/main.lua`/`draw.lua` должны существовать оба; иначе движок уничтожит `LuaRules`. [VERIFIED_SOURCE](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405)
- Виджет требует наличия `LuaUI/main.lua` (штатный `cont/LuaUI/main.lua` подключает `widgets.lua`). См. [../luaui.md](../luaui.md).
- Для `calls-between-contexts.lua` виджет на LuaUI-стороне должен зарегистрировать глобальную функцию `OnUnitCount` (например, через `widget.widgetHandler:RegisterGlobal("OnUnitCount", func)` — обёртка сама подставит владельца-виджет — или как глобальную функцию в окружении виджета до вызова `Initialize`); иначе `Script.LuaUI("OnUnitCount")` вернёт `false` и вызов будет пропущен. [VERIFIED_SOURCE](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1019)
- `calls-between-contexts.lua` не работает как файл LuaUI: он рассчитан на окружение гаджета (`gadget`/`gadgetHandler`).

### Пример LuaUI-обработчика для `calls-between-contexts.lua`

```lua
-- LuaUI/Widgets/count_listener.lua (фрагмент)
function widget:GetInfo()
  return {
    name = "Count Listener",
    desc = "Принимает счётчик юнитов из LuaRules",
    author = "Example",
    date = "2026",
    license = "GPL v2 or later",
    layer = 0,
    enabled = true,
  }
end

function widget:Initialize()
  self.widgetHandler:RegisterGlobal("OnUnitCount", function(count, unitID, unitDefID)
    Spring.Echo("UI got count:", count, "unit:", tostring(unitID), "def:", tostring(unitDefID))
  end)
end
```

Проверьте, что `OnUnitCount` не конфликтует с существующей глобальной функцией или call-in'ом: `RegisterGlobal` вернёт `false`, если имя уже занято. [VERIFIED_SOURCE](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1019)

## Как проверить синтаксис

```bash
luajit -e 'assert(loadfile("docs/lua/examples/gadget-counter.lua"))'
luajit -e 'assert(loadfile("docs/lua/examples/widget-resource-overlay.lua"))'
luajit -e 'assert(loadfile("docs/lua/examples/calls-between-contexts.lua"))'
luac -p docs/lua/examples/gadget-counter.lua
luac -p docs/lua/examples/widget-resource-overlay.lua
luac -p docs/lua/examples/calls-between-contexts.lua
```

Примечание: `luac -p` из Lua 5.4 принимает подмножество Lua 5.1-синтаксиса, но не проверяет семантику; `luajit` (Lua 5.1-совместимый) используется как основная статическая проверка синтаксиса Lua 5.1.

## Как проверить в игре

1. Скопируйте файлы в `LuaRules/Gadgets/` и/или `LuaUI/Widgets/` вашего архива игры.
2. Убедитесь, что `LuaRules/main.lua` и `LuaRules/draw.lua` подключают `LuaGadgets/gadgets.lua`, а `LuaUI/main.lua` загружает `widgets.lua`.
3. Запустите локальный матч, создайте юнит через `/cheat` и `/give <unitName>`.
4. Проверьте `infolog.txt`: строки `created units: ...` от гаджета и `UI got count: ...` от виджета (если подключён `count_listener`).
5. Если видите `Failed to load ... (no GetInfo() call)` — у виджета отсутствует обязательный `GetInfo`, у гаджета проверьте `enabled`/`orderList`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Гаджет не загрузился | Нет `LuaRules/main.lua` или `draw.lua`, либо файл лежит не в `LuaRules/Gadgets/`. | Проверьте оба entry-файла и путь к гаджету. |
| `calls-between-contexts.lua` падает на `Script.LuaUI` | Файл запущен в `LuaUI` или `LuaIntro`/`LuaMenu`, где такого адреса нет. | Запускайте как гаджет `LuaRules`; помните, что `Script.LuaUI` доступен только в unsynced `LuaRules`/`LuaGaia`. |
| Виджет не отображается | Нет `GetInfo`, `enabled = false`, дубликат имени или не загружен `widgets.lua`. | Проверьте лог `Failed to load` и настройки виджета. |
| `example_unit_count` не доходит до виджета | На LuaUI-стороне не зарегистрирована глобальная функция `OnUnitCount`. | Зарегистрируйте её через `widget.widgetHandler:RegisterGlobal` до вызова из гаджета. |
| В `jq`/`luac` ошибка синтаксиса | Используется Lua 5.1: нет `goto`, `//`, `table.unpack`. | Сверьтесь с [../syntax-basics.md](../syntax-basics.md). |

## Ограничения

- Примеры не покрывают все контексты (`LuaGaia`, `LuaMenu`, `LuaIntro`, unit scripts); минимальные шаблоны для них даны в соответствующих главах.
- В примерах нет обработки всех ошибок и edge-case'ов (например, `GetTeamResources` может вернуть меньше значений, если команда не союзная/недоступна; LuaUI-права могут ограничивать видимость). Для продакшена добавляйте проверки типов/`nil` и следуйте [../sandboxing-security.md](../sandboxing-security.md).

## Технические подробности

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Оба entry-файла `LuaRules/main.lua`/`draw.lua` обязательны: [LuaHandleSynced.cpp:2405-2459](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405).
    - Сырой `widgetHandler:RegisterGlobal(owner, name, value)`: [widgets.lua:1019-1027](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1019); обёртка `widget.widgetHandler:RegisterGlobal(name, value)` подставляет владельца: [widgets.lua:553-555](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L553).
    - `SendToUnsynced` как глобальная synced-функция и `RecvFromSynced` как unsynced call-in: [LuaHandleSynced.cpp:493-495](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L493), [LuaHandleSynced.cpp:193-200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L193).
    - `Script.LuaUI` как userdata с `__index`/`__call`: [LuaInterCall.cpp:105-127](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L105).
    - Статус файлов: статическая проверка синтаксиса Lua 5.1 (`luajit`/`luac -p`); запуск в движке не выполнялся (`UNVERIFIED` для поведения в игре).

## Связанные материалы

- [../index.md](../index.md) — входная страница раздела Lua.
- [../luarules.md](../luarules.md) — `LuaRules` и гаджеты.
- [../luaui.md](../luaui.md) — `LuaUI` и виджеты.
- [../synced-vs-unsynced.md](../synced-vs-unsynced.md) — передача данных между контекстами.
- [../debugging-performance.md](../debugging-performance.md) — отладка и логирование.
