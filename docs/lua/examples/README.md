# Примеры Lua для Recoil

Каталог содержит минимальные примеры для разных Lua-контекстов Recoil Engine 2026.11.11 (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).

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
- Для `calls-between-contexts.lua` виджет на LuaUI-стороне должен зарегистрировать глобальную функцию `OnUnitCount` (например, через `widgetHandler:RegisterGlobal("OnUnitCount", func)` или как глобальную функцию в окружении виджета до вызова `Initialize`); иначе `Script.LuaUI("OnUnitCount")` вернёт `false` и вызов будет пропущен. [VERIFIED_SOURCE](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1019)
- `calls-between-contexts.lua` не работает как файл LuaUI: он рассчитан на окружение гаджета (`gadget`/`gadgetHandler`).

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

## Ограничения

- Примеры не покрывают все контексты (`LuaGaia`, `LuaMenu`, `LuaIntro`, unit scripts); минимальные шаблоны для них даны в соответствующих главах.
- В примерах нет обработки всех ошибок и edge-case'ов (например, `GetTeamResources` может вернуть меньше значений, если команда не союзная/недоступна; LuaUI-права могут ограничивать видимость). Для продакшена добавляйте проверки типов/`nil` и следуйте [../sandboxing-security.md](../sandboxing-security.md).
