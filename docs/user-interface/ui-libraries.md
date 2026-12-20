# UI-библиотеки и готовые компоненты

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для встроенных возможностей; внешние библиотеки не входят в движок и не проверялись (`UNSUPPORTED` как нативная функциональность).

Страница помогает выбрать подход к интерфейсу: что уже есть в Recoil `2026.11.11`, что является лишь Lua-кодом basecontent, а какие библиотеки (FlowUi, Chili) — сторонние и требуют собственной интеграции.

## Что встроено в движок

| Компонент | Тип | Где | Статус/примечание |
|---|---|---|---|
| LuaUI (`gl` OpenGL) | API | `LuaUI` | `VERIFIED_SOURCE`: богатый набор `gl.*` вызовов ([`LuaOpenGL.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1173)) |
| **RmlUi** | Встроенная библиотека + Lua bindings | Только `LuaUI` | `VERIFIED_SOURCE`: RML/RCSS, data bindings, `texture`/`svg` элементы ([`RmlUi_Backend.cpp#L138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L138)) |
| Стандартный LuaUI basecontent | Lua-код | `cont/LuaUI` | `VERIFIED_SOURCE`: `layout.lua` (панель команд), `selector.lua` (менеджер виджетов), `ctrlpanel.txt`, шрифты, `rml_setup.lua` ([`cont/LuaUI/main.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14)) |
| `LuaHandler/handler.lua` | Lua-менеджер аддонов | `cont/base/springcontent/LuaHandler` | `VERIFIED_SOURCE`: rev1/rev2 аддоны, зависимости, `LuaUI/Widgets` сканирование; используется шаблонами Recoil |
| `LuaGadgets/gadgets.lua` | Lua-менеджер гаджетов | `cont/base/springcontent/LuaGadgets` | `VERIFIED_SOURCE`: `Gadgets/*.lua`, `GG`, actions |
| `aGui` | C++ внутренний GUI | `rts/aGui` | `VERIFIED_SOURCE`: используется движком для стартовых экранов, **не доступен из Lua** ([`rts/aGui/Gui.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/aGui/Gui.h#L1)) |

> «Встроенных готовых виджетов» (библиотеки кнопок/окон на Lua) в движке нет: `LuaUI` даёт API, а компоненты пишет игра или сторонний Lua-код. `cont/LuaUI` содержит только базовый менеджер/селектор/раскладку и служебные утилиты.

## Внешние библиотеки (не часть движка)

Следующие библиотеки упоминаются в официальной статье [`widgets-and-gadgets.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md) как примеры сторонних UI-решений; они **не поставляются** с Recoil и не гарантируются движком:

- **FlowUi** (Beyond All Reason, `flowui_gl4.lua`) — внешняя Lua/OpenGL библиотека UI. Не является частью Recoil (`UNSUPPORTED` как нативная); для использования нужно скопировать код и зависимости из соответствующего проекта с учётом его лицензии.
- **Chili** (ранее использовалась в Chobby/Zero-K) — внешний фреймворк Lua-UI; не входит в движок Recoil `2026.11.11`. Упоминание `LuaUI/chili/` в `config.lua` — legacy-совместимость путей, а не поставка библиотеки ([`config.lua#L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L48)).
- **RmlUi** — единственная UI-библиотека, реально интегрированная в движок на уровне C++ и Lua API; см. [rmlui.md](rmlui.md).

## Что выбрать

| Задача | Рекомендация |
|---|---|
| Быстрый HUD/оверлей, графики, мировые маркеры | LuaUI + `gl` ([drawing.md](../widgets/drawing.md)) |
| Сложные панели, формы, списки, адаптивная вёрстка, data binding | RmlUi в `LuaUI` ([rmlui.md](rmlui.md)) |
| Главное меню/лобби | `LuaMenu` + `gl` (RmlUi недоступен) ([main-menu.md](main-menu.md)) |
| Команды/меню в игре | LuaUI виджет или `layout.lua` ([command-panel.md](command-panel.md)) |
| Готовые внешние компоненты | Только как сторонний Lua-код с проверкой лицензии и совместимости; не ожидайте поддержки от движка |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `RmlUi` равен `nil` в `LuaMenu`/`LuaRules` | RmlUi инициализируется только в `CLuaUI` | Используйте `gl` или Lua-таблицы в меню/правилах; RmlUi — только LuaUI |
| Импорт FlowUi/Chili падает с ошибкой загрузки | Библиотека не входит в поставку движка | Скопируйте исходники и зависимости в свой мод/игру с учётом лицензии; проверьте `VFS.Include` |
| Нет готовых кнопок/окон после установки движка | В движке нет Lua-библиотеки виджетов | Пишите виджеты на `gl` или подключайте RmlUi/сторонний фреймворк |
| Не работают файлы `LuaUI/chili/...` | `config.lua` лишь содержит legacy-путь; самой библиотеки нет | Не полагайтесь на путь `chili` без реально добавленного кода |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - Встроенные рендер-API: `rts/Lua/LuaOpenGL.cpp` (`gl.*`), `rts/Lua/LuaFonts.cpp`, `rts/Lua/LuaVBOImpl.cpp`, `rts/Lua/LuaVAOImpl.cpp`; RmlUi — `rts/Rml/Backends/RmlUi_Backend.cpp`, `rts/Rml/SolLua/bind/*.cpp`, `rts/Rml/Components/ElementLuaTexture.cpp`, `rts/Rml/SVG/SVGPlugin.cpp`.
    - `aGui` (`rts/aGui`) — C++-классы `Window`, `Button`, `List`, `LineEdit`, используемые `SpringApp`, `SelectMenu`, `UpdaterWindow`, `PreGame`; в Lua не экспортируются.
    - Менеджеры аддонов `cont/LuaUI/widgets.lua`, `cont/base/springcontent/LuaHandler/handler.lua`, `cont/base/springcontent/LuaGadgets/gadgets.lua` — это Lua-код, поставляемый в `springcontent.sdz`/`LuaUI`, а не C++-библиотеки.

??? info "Источники и проверка достоверности"
    - [`doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md) — обзор виджетов, гаджетов и UI-библиотек (`DOCUMENTED`).
    - [`rts/Rml/Backends/RmlUi_Backend.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L138), [`cont/base/springcontent/LuaHandler/config.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L48) — встроенные компоненты и legacy-путь `chili` (`VERIFIED_SOURCE`).
    - Внешние библиотеки в движке не поставляются (`UNSUPPORTED` как нативная функциональность).

## Связанные материалы

- [Обзор UI](index.md) · [RmlUi](rmlui.md) · [Примеры UI](examples/README.md) · [RmlUi-пример](examples/rml-hud/README.md)
- [Рисование виджетов](../widgets/drawing.md) · [Обмен данными виджетов](../widgets/widget-communication.md)
- [Главное меню](main-menu.md) · [Панель команд](command-panel.md)
- [Проект 15-game-hud](../projects/15-game-hud.md) · [Проект 16-custom-widget](../projects/16-custom-widget.md)

## Следующий шаг

Перейдите к [примерам UI](examples/README.md), чтобы запустить готовый HUD на OpenGL или RmlUi и адаптировать его под свою игру.

<div class="lesson-nav" markdown>

[← Масштабирование и локализация](scaling-localization.md){ .md-button }

[Далее: Примеры UI →](examples/README.md){ .md-button .md-button--primary .lesson-next }

</div>
