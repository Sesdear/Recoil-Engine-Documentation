# UI-библиотеки и готовые компоненты

**Статус:** `VERIFIED_SOURCE` для встроенных возможностей; внешние библиотеки не входят в движок и не проверялись (`UNSUPPORTED` как нативная функциональность).

## Что встроено в движок

| Компонент | Тип | Где | Статус/примечание |
|---|---|---|---|
| LuaUI (`gl` OpenGL) | API | `LuaUI` | `VERIFIED_SOURCE`: богатый набор `gl.*` вызовов ([`LuaOpenGL.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1317)) |
| **RmlUi** | Встроенная библиотека + Lua bindings | Только `LuaUI` | `VERIFIED_SOURCE`: RML/RCSS, data bindings, `texture`/`svg` элементы ([`RmlUi_Backend.cpp#L138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L138)) |
| Стандартный LuaUI basecontent | Lua-код | `cont/LuaUI` | `VERIFIED_SOURCE`: `layout.lua` (панель команд), `selector.lua` (менеджер виджетов), `ctrlpanel.txt`, шрифты, `rml_setup.lua` ([`cont/LuaUI/main.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14)) |
| `LuaHandler/handler.lua` | Lua-менеджер аддонов | `cont/base/springcontent/LuaHandler` | `VERIFIED_SOURCE`: rev1/rev2 аддоны, зависимости, `LuaUI/Widgets` сканирование; используется шаблонами Recoil |
| `LuaGadgets/gadgets.lua` | Lua-менеджер гаджетов | `cont/base/springcontent/LuaGadgets` | `VERIFIED_SOURCE`: `Gadgets/*.lua`, `GG`, actions |
| `aGui` | C++ внутренний GUI | `rts/aGui` | `VERIFIED_SOURCE`: используется движком для стартовых экранов, **не доступен из Lua** ([`rts/aGui/Gui.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/aGui/Gui.h#L1)) |

> «Встроенных готовых виджетов» (библиотеки кнопок/окон на Lua) в движке нет: `LuaUI` даёт API, а компоненты пишет игра или сторонний Lua-код. `cont/LuaUI` содержит только базовый менеджер/селектор/раскладку и служебные утилиты.

## Внешние библиотеки (не часть движка)

Следующие библиотеки упоминаются в официальной статье [`widgets-and-gadgets.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md) как примеры сторонних UI-решений; они **не поставляются** с Recoil и не гарантируются движком:

- **FlowUi** (Beyond All Reason, `flowui_gl4.lua`) — внешняя Lua/OpenGL библиотека UI. Не является частью Recoil (`UNSUPPORTED` как нативная); для использования нужно скопировать код и зависимости из соответствующего проекта с учётом его лицензии.
- **Chili** (ранее использовалась в Chobby/Zero-K) — внешний фреймворк Lua-UI; не входит в движок Recoil `2026.11.11`. Упоминание `LuaUI/chili/` в `config.lua` — legacy-совместимость путей, а не поставка библиотеки ([`config.lua#L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14), [`Handler/config.lua#L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L48)).
- **RmlUi** — единственная UI-библиотека, реально интегрированная в движок на уровне C++ и Lua API; см. [rmlui.md](rmlui.md).

## Что выбрать

| Задача | Рекомендация |
|---|---|
| Быстрый HUD/оверлей, графики, мировые маркеры | LuaUI + `gl` ([drawing.md](../widgets/drawing.md)) |
| Сложные панели, формы, списки, адаптивная вёрстка, data binding | RmlUi в `LuaUI` ([rmlui.md](rmlui.md)) |
| Главное меню/лобби | `LuaMenu` + `gl` (RmlUi недоступен) ([main-menu.md](main-menu.md)) |
| Команды/меню в игре | LuaUI виджет или `layout.lua` ([command-panel.md](command-panel.md)) |
| Готовые внешние компоненты | Только как сторонний Lua-код с проверкой лицензии и совместимости; не ожидайте поддержки от движка |

## Ссылки

- [index.md](index.md) · [rmlui.md](rmlui.md) · [examples/README.md](examples/README.md)
- [`doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md) (`DOCUMENTED`)
