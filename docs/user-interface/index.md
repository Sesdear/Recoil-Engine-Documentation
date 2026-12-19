# Пользовательский интерфейс

**Статус:** `VERIFIED_SOURCE` для перечисления подсистем, порядка отрисовки и доступности API; примеры интерфейса не запускались в движке (`PARTIAL`).

Этот раздел описывает способы построения UI в Recoil Engine `2026.11.11`: HUD и меню на Lua/OpenGL, RmlUi (RML/RCSS + Lua), мини-карту, панель команд, выделение юнитов, ввод, камеру, подсказки и масштабирование.

## Варианты UI

| Вариант | Где доступен | Что это | Статус |
|---|---|---|---|
| LuaUI widgets + `gl` (OpenGL) | `LuaUI` (`LuaUI/main.lua` / `luaui.lua`) | Виджеты рисуют HUD/оверлеи напрямую через `gl.*` в `DrawScreen`/`DrawWorld`/`DrawInMiniMap` | `VERIFIED_SOURCE` (см. [../widgets/drawing.md](../widgets/drawing.md)) |
| **RmlUi** (RML + RCSS + Lua) | **только `LuaUI`** | Встроенная интеграция [RmlUi](https://mikke89.github.io/RmlUiDoc/) через Sol2 bindings: документы, контексты, data model, события, CSS-подобные стили | `VERIFIED_SOURCE`: `InitializeRmlUi()` вызывается только в `CLuaUI` ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)); в `LuaMenu`/`LuaIntro`/`LuaRules` его нет |
| LuaMenu + `gl` | `LuaMenu` (`LuaMenu/main.lua`) | Главное меню/лобби-подобный экран на Lua и OpenGL; часть OpenGL-функций удалена (`gl.Unit`, `gl.DrawMiniMap`, ...) | `VERIFIED_SOURCE` ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136)) |
| Встроенный C++ `aGui` | Только C++ | Простой внутренний GUI движка (`rts/aGui`: `Window`, `Button`, `List`, `LineEdit`), используется экранами движка (`SpringApp`, `SelectMenu`, `UpdaterWindow`, `PreGame`), **не экспортируется в Lua** | `VERIFIED_SOURCE` ([`rts/aGui/Gui.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/aGui/Gui.h)), [`SpringApp.cpp#L306`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L306) |
| Встроенный «стандартный» LuaUI | `LuaUI` | `cont/LuaUI`: `ctrlpanel.txt`, `layout.lua` (кнопки команд), шрифты/иконки, selector; это Lua-код basecontent, а не C++ API | `VERIFIED_SOURCE` ([`cont/LuaUI/main.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14)) |

Внешние библиотеки (например, FlowUi из BAR или Chili из Chobby) **не являются частью движка**; их можно использовать как сторонний Lua-код, но документация движка их не гарантирует (`UNSUPPORTED` как нативная возможность). См. [ui-libraries.md](ui-libraries.md).

## Порядок отрисовки и ввода

```mermaid
flowchart TD
    W[Мир / HUD движка] --> A[DrawScreenEffects]
    A --> B[HUD движка / InputReceivers]
    B --> C[luaInputReceiver->Draw: LuaUI DrawScreen, включая gl]
    C --> D[RmlGui::RenderFrame: RmlUi контексты]
    D --> E[Курсор мыши]
    E --> F[DrawScreenPost]
```

- `DrawScreen` LuaUI-виджетов выполняется в `DrawInputReceivers()` до `RmlGui::RenderFrame()`; `DrawScreenPost` — после RmlUi и курсора ([`Game.cpp#L1579`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1579), [`Game.cpp#L1588`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1588), [`Game.cpp#L1591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1591)).
- Ввод: RmlUi получает мышь/клавиатуру до LuaUI (`RmlGui::ProcessMousePress` и `ProcessKeyPressed` вызываются раньше `luaInputReceiver`); если RmlUi обработал событие, LuaUI его не получает ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343), [`GameInputReceiver.cpp#L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameInputReceiver.cpp#L40)). При этом `DrawScreen` LuaUI рисуется **до** RmlUi, поэтому RmlUi-документы визуально выше обычного LuaUI HUD; для оверлея поверх всего используйте `DrawScreenPost` ([`LuaHandle.cpp#L3142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3142)).
- Скрытие GUI: `/hideinterface` (клавиша F5 по умолчанию) выставляет `hideInterface`; `DrawScreen` LuaUI не вызывается в `DrawInputReceivers`, когда `hideInterface` истинно ([`Game.cpp#L1618`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1618), [`LuaUnsyncedRead.cpp#L2868`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2868)).

## Карта раздела

| Тема | Страница |
|---|---|
| RmlUi: контексты, RML/RCSS, data model, события, шрифты, переводы | [rmlui.md](rmlui.md) |
| Главное меню на LuaMenu | [main-menu.md](main-menu.md) |
| HUD: ресурсы, выбранные юниты, панель команд, мини-карта | [hud.md](hud.md) |
| Мини-карта | [minimap.md](minimap.md) |
| Панель команд (command card) | [command-panel.md](command-panel.md) |
| Выделение юнитов | [unit-selection.md](unit-selection.md) |
| Клавиши, горячие клавиши, `uikeys.txt`, действия | [hotkeys-and-input.md](hotkeys-and-input.md) |
| Камера | [camera.md](camera.md) |
| Подсказки, tooltip'ы и контекстные меню | [tooltips-context-menus.md](tooltips-context-menus.md) |
| Drag-and-drop | [drag-and-drop.md](drag-and-drop.md) |
| Масштабирование, DPI и локализация | [scaling-localization.md](scaling-localization.md) |
| Библиотеки UI (RmlUi, внешние) | [ui-libraries.md](ui-libraries.md) |
| Примеры кода | [examples/README.md](examples/README.md) |

## Ключевые исходники

- `rts/Rml/Backends/RmlUi_Backend.cpp`, `rts/Rml/SolLua/bind/*.cpp`, `rts/Rml/Components/ElementLuaTexture.cpp`, `rts/Rml/SVG/SVGPlugin.cpp` — RmlUi.
- `rts/Lua/LuaUI.cpp`, `rts/Lua/LuaMenu.cpp`, `rts/Menu/LuaMenuController.cpp` — окружения и меню.
- `rts/Lua/LuaOpenGL.cpp`, `rts/Lua/LuaFonts.cpp` — `gl` и шрифты.
- `rts/Lua/LuaUnsyncedRead.cpp`, `rts/Lua/LuaUnsyncedCtrl.cpp`, `rts/Lua/LuaSyncedRead.cpp`, `rts/Lua/LuaSyncedCtrl.cpp` — чтение/управление UI и состоянием.
- `cont/LuaUI/*` — стандартный LuaUI (layout, selector, fonts, rml_setup).
- `cont/base/springcontent/LuaHandler/*` — универсальный менеджер аддонов.

## Связанные разделы

- [Widgets](../widgets/index.md) · [Gadgets](../gadgets/index.md)
- [Lua API](../lua-api/index.md) · [Rendering](../rendering/index.md) · [Configuration](../configuration/index.md)
