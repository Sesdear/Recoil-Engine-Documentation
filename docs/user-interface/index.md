# Пользовательский интерфейс

Начните с одного числа на экране, например запаса ресурса. Получите его в виджете и отрисуйте без сложной вёрстки. Когда данные и обновление заработают, можно менять оформление или переходить к RmlUi.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для перечисления подсистем, порядка отрисовки и доступности API; примеры интерфейса в движке не запускались (`PARTIAL`), кроме загрузки виджета `Hello HUD` в headless-режиме.

Этот раздел о том, как устроен UI в Recoil Engine `2026.11.11` и как своими руками создать первый элемент интерфейса: HUD-виджет на Lua/OpenGL (`gl.*`) или документ RmlUi. Вы узнаете, какие окружения и API доступны, где лежат виджеты, как проверить результат в игре и каких ошибок избегать.

## Что это такое

**Пользовательский интерфейс (UI)** в Recoil — это всё, что игрок видит поверх мира и чем управляет мышью и клавиатурой: HUD с ресурсами и выделенными юнитами, панель команд, мини-карта, подсказки, главное меню и загрузочный экран.

В движке есть два Lua-окружения для UI:

- **`LuaUI`** (unsynced) — игровой интерфейс во время матча. Виджеты `LuaUI/Widgets/*.lua` рисуют через `gl.*` (OpenGL) или создают документы **RmlUi** (RML + RCSS + Lua).
- **`LuaMenu`** — главное меню и экраны до/после матча. RmlUi здесь недоступен; используется `gl.*` и собственный Lua-код.

Кроме Lua-кода, движок содержит встроенный C++ интерфейс (`aGui`, стандартные панели `CGuiHandler`) — он не экспортируется в Lua, но его можно дополнять или заменять виджетами.

## Зачем это нужно

В RTS-матче игроку постоянно нужны ответы на вопросы: сколько металла и энергии, который час матча, кто выбран, какие команды доступны, где находится база на мини-карте. Без собственного интерфейса это приходится смотреть в лог или стандартные панели движка.

Создав один HUD-виджет, вы за несколько десятков строк получаете:

- панель ресурсов и времени в удобном месте экрана;
- собственную подсказку или кнопку;
- возможность скрыть/показать панель по горячей клавише;
- основу для более сложных панелей и окон на RmlUi.

## Как это работает

1. **Точка входа.** Движок запускает `LuaUI/main.lua` (или `luaui.lua`, если он есть в VFS). Точка входа подключает менеджер: legacy `cont/LuaUI/widgets.lua` либо `LuaHandler/handler.lua` из basecontent.
2. **Загрузка виджетов.** Менеджер сканирует `LuaUI/Widgets/*.lua`, исполняет каждый файл в отдельной таблице `widget`, читает `GetInfo()`, сортирует виджеты по `layer` и вызывает `Initialize()`.
3. **Кадр игры.** Движок вызывает call-in'ы виджета: `Update(dt)` — на каждом кадре отрисовки, `DrawWorld` — в мире, `DrawScreen` — экранный HUD, `DrawInMiniMap` — поверх мини-карты, `KeyPress`/`MousePress` — ввод.
4. **RmlUi.** Если включён RmlUi (только `LuaUI`), виджет создаёт контекст `RmlUi.CreateContext("shared")`, загружает `.rml` через `ctx:LoadDocument(...)`, открывает data model через `ctx:OpenDataModel(...)` и обновляет её поля в `Update(dt)`. RmlUi сам рисует документы после LuaUI `DrawScreen` и получает ввод раньше LuaUI.
5. **Синхронизация.** UI — unsynced: он не должен менять состояние симуляции напрямую. Игровые данные приходят из synced-гаджетов через RulesParams, `SendToUnsynced` или сообщения.

## Практическая реализация

### Вариант 1: HUD-виджет на Lua + OpenGL (быстрый старт)

1. Возьмите `minimal-game.sdd` из [урока 01](../tutorials/01-first-game.md).
2. Создайте `LuaUI/Widgets/hello_hud.lua` с кодом из раздела [«Пример кода»](#пример-кода).
3. Проверьте синтаксис:

   ```bash
   luac -p LuaUI/Widgets/hello_hud.lua
   ```

4. Запустите игру:

   ```bash
   ./spring --isolation --isolation-dir "$PWD" \
            --game "Minimal Recoil Game 0.1.0" --map "<НАЗВАНИЕ КАРТЫ>"
   ```

5. **Проверка:** внизу экрана появится полупрозрачная полоса с ресурсами и временем; в `infolog.txt` — `Loading widget: Hello HUD <hello_hud.lua>` и `[hello-hud] initialized`. Нажмите F5 (`/hideinterface`) — интерфейс скроется. После правки текста выполните `/luaui reload`.

### Вариант 2: HUD на RmlUi

1. Скопируйте файлы из [`examples/rml-hud/`](examples/rml-hud/README.md) в `LuaUI/Widgets/` вашей игры: `widget.lua` → `rml_hud_example.lua`, а также `hud.rml`/`hud.rcss` → `rml_hud.rml`/`rml_hud.rcss` (или поправьте пути в `LoadDocument`/`href`).
2. Убедитесь, что игра использует `LuaHandler` или legacy-менеджер; `RmlUi` доступен только в `LuaUI`.
3. Запустите игру и проверьте в правом/левом верхнем углу панель с металлом, энергией, временем и числом выделенных юнитов; кнопка `Toggle` сворачивает строки через `data-if="expanded"`.

Подробный разбор RML/RCSS, data model и событий — в [rmlui.md](rmlui.md).

## Пример кода

### HUD-виджет на Lua + OpenGL: `LuaUI/Widgets/hello_hud.lua`

```lua
-- LuaUI/Widgets/hello_hud.lua (unsynced LuaUI)
function widget:GetInfo()
    return {
        name    = "Hello HUD",
        desc    = "Простой HUD: ресурсы команды и время матча",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

function widget:Initialize()
    Spring.Echo("[hello-hud] initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
    if Spring.IsGUIHidden() then
        return
    end

    -- LuaHandler передаёт vsx/vsy аргументами, legacy widgets.lua — нет.
    local vsx, vsy = viewSizeX, viewSizeY
    if not vsx or not vsy then
        vsx, vsy = Spring.GetViewGeometry()
    end

    local teamID = Spring.GetMyTeamID()
    local metal, metalMax = Spring.GetTeamResources(teamID, "metal")
    local energy, energyMax = Spring.GetTeamResources(teamID, "energy")
    local seconds = math.floor(Spring.GetGameSeconds() or 0)

    -- Панель внизу экрана (в OpenGL y растёт вверх)
    gl.Color(0.05, 0.07, 0.11, 0.80)
    gl.Rect(0, 0, vsx, 28)
    gl.Color(0.25, 0.65, 1.0, 1.0)
    gl.Rect(0, 28, vsx, 30)

    gl.Color(1, 1, 1, 0.95)
    gl.Text(string.format("Metal %d/%d   Energy %d/%d   Time %ds",
        math.floor(metal or 0), math.floor(metalMax or 0),
        math.floor(energy or 0), math.floor(energyMax or 0), seconds),
        vsx * 0.5, 14, 14, "cv")
end

function widget:Shutdown()
    Spring.Echo("[hello-hud] shutdown")
end
```

### Мини-вариант на RmlUi (фрагмент)

```lua
-- LuaUI/Widgets/rml_hello.lua
if not RmlUi then
    return false
end

function widget:GetInfo()
    return { name = "Rml Hello", desc = "RmlUi HUD", author = "Me",
             license = "GPL-3.0-or-later", layer = 0, enabled = true }
end

function widget:Initialize()
    widget.ctx = RmlUi.GetContext("shared") or RmlUi.CreateContext("shared")
    widget.model = { metal = 0, time = 0 }
    widget.dm = widget.ctx:OpenDataModel("rml_hello_model", widget.model)
    widget.doc = widget.ctx:LoadDocument("luaui/widgets/rml_hello.rml", widget)
    if widget.doc then
        widget.doc:Show()
    end
end

function widget:Update()
    if not widget.dm then
        return
    end
    local teamID = Spring.GetMyTeamID()
    local metal = Spring.GetTeamResources(teamID, "metal") or 0
    local m = math.floor(metal)
    if widget.dm.metal ~= m then
        widget.dm.metal = m
    end
    local t = math.floor(Spring.GetGameSeconds() or 0)
    if widget.dm.time ~= t then
        widget.dm.time = t
    end
end

function widget:Shutdown()
    if widget.ctx then
        widget.ctx:RemoveDataModel("rml_hello_model")
    end
    if widget.doc then
        widget.doc:Close()
    end
end
```

```html
<!-- LuaUI/Widgets/rml_hello.rml -->
<rml>
<head>
    <title>Rml Hello</title>
    <style>
        body { font-size: 14dp; color: white; }
        #panel { position: absolute; left: 12dp; top: 12dp; width: 220dp;
                 padding: 8dp; background-color: rgba(10, 16, 24, 220); }
    </style>
</head>
<body>
    <div id="panel" data-model="rml_hello_model">
        <div>Metal: {{metal}}</div>
        <div>Time: {{time}} s</div>
    </div>
</body>
</rml>
```

### Что важно в примерах

- `GetInfo()` обязателен для менеджера: без него виджет не загрузится.
- `gl.*` работает только внутри Draw-call-in'ов (`DrawScreen`, `DrawWorld`, `DrawInMiniMap` и т. п.).
- В OpenGL координаты начинаются в **левом нижнем углу**, `y` растёт вверх; `Spring.GetViewGeometry()` возвращает `viewSizeX, viewSizeY, viewPosX, viewPosY`.
- `DrawScreen` в `LuaHandler` получает `(viewSizeX, viewSizeY)`; в legacy `widgets.lua` — без аргументов, поэтому пример подстраховывается `Spring.GetViewGeometry()`.
- Результат `ctx:OpenDataModel(...)` обязательно сохраняйте в переменной/поле: без сохранённой ссылки движок может упасть при обращении к модели из RML.
- В RmlUi нет браузерных стилей по умолчанию: задавайте `display`, размеры и цвета явно; alpha в `rgba()` — 0..255.

## Таблица возможностей

| Вариант | Где доступен | Что это | Ограничения и статус |
|---|---|---|---|
| LuaUI widgets + `gl` (OpenGL) | `LuaUI` (`LuaUI/main.lua` / `luaui.lua`) | Виджеты рисуют HUD/оверлеи напрямую через `gl.*` в `DrawScreen`/`DrawWorld`/`DrawInMiniMap` | Нет браузерной вёрстки; нужно вручную управлять состоянием GL и координатами. `VERIFIED_SOURCE` ([../widgets/drawing.md](../widgets/drawing.md)) |
| **RmlUi** (RML + RCSS + Lua) | **только `LuaUI`** | Встроенная интеграция [RmlUi](https://mikke89.github.io/RmlUiDoc/) через Sol2 bindings: документы, контексты, data model, события, CSS-подобные стили | Нет default CSS; `border` только сплошной; alpha `rgba` 0..255; data model handle нужно хранить. `VERIFIED_SOURCE` ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)) |
| LuaMenu + `gl` | `LuaMenu` (`LuaMenu/main.lua`) | Главное меню/лобби-подобный экран на Lua и OpenGL | Часть OpenGL-функций удалена (`gl.Unit`, `gl.DrawMiniMap`, `gl.UnitShape`, `gl.Feature*` и др.). `VERIFIED_SOURCE` ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136)) |
| Встроенный C++ `aGui` | Только C++ | Простой внутренний GUI движка (`rts/aGui`: `Window`, `Button`, `List`, `LineEdit`), используется экранами движка (`SpringApp`, `SelectMenu`, `UpdaterWindow`, `PreGame`), **не экспортируется в Lua** | Недоступен из Lua-скриптов. `VERIFIED_SOURCE` ([`rts/aGui/Gui.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/aGui/Gui.h), [`SpringApp.cpp#L306`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L306)) |
| Встроенный «стандартный» LuaUI | `LuaUI` | `cont/LuaUI`: `ctrlpanel.txt`, `layout.lua` (кнопки команд), шрифты/иконки, selector; это Lua-код basecontent, а не C++ API | Не является готовой библиотекой виджетов; зависит от менеджера. `VERIFIED_SOURCE` ([`cont/LuaUI/main.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14)) |

Внешние библиотеки (например, FlowUi из BAR или Chili из Chobby) **не являются частью движка**; их можно использовать как сторонний Lua-код, но документация движка их не гарантирует (`UNSUPPORTED` как нативная возможность). См. [ui-libraries.md](ui-libraries.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Виджет не загружается | Нет `GetInfo()` или ошибка в файле | `Failed to load: ...` в `infolog.txt`; проверьте `luac -p` и определите `GetInfo()` |
| Виджет есть в логе, но ничего не рисует | Вызов `gl.*` вне Draw-call-in'а или неверные координаты | `OpenGL calls can only be used in Draw() call-ins`; перенесите рисование в `DrawScreen`/`DrawWorld`; помните, что `gl` рисует от левого нижнего угла |
| `gl.DrawMiniMap` или `gl.SlaveMiniMap` не работают | Вызов в `LuaMenu` (функции удалены) или мини-карта не в slave-режиме | Включайте `gl.SlaveMiniMap(true)` в `LuaUI`; см. [minimap.md](minimap.md) |
| RmlUi-документ пуст или невидим | Нет `RmlUi` (не `LuaUI`) или в RCSS не заданы `display`/размеры/цвета | Проверьте `if not RmlUi then return false end`; добавьте явные стили и `doc:Show()` |
| Ошибка `LuaUI error` после клика/кадра | Ошибка в call-in; при `SAFEWRAP=1` виджет удаляется | Ищите traceback в `infolog.txt`; исправьте Lua-ошибку |
| Интерфейс не скрывается по F5 | Вы рисуете в обход `DrawScreen` или не проверяете `Spring.IsGUIHidden()` | Проверьте условие `Spring.IsGUIHidden()`; движок не вызывает LuaUI `DrawScreen`, когда `hideInterface` истинно |
| `OpenDataModel` падает при использовании модели | Результат не сохранён в переменной | Сохраняйте handle (`widget.dm = ctx:OpenDataModel(...)`) и не создавайте модель каждый кадр |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Порядок отрисовки в игровом кадре:**

    ```mermaid
    flowchart TD
        W["Мир / HUD движка"] --> A["DrawScreenEffects"]
        A --> B["HUD движка / InputReceivers"]
        B --> C["luaInputReceiver->Draw: LuaUI DrawScreen, включая gl"]
        C --> D["RmlGui::RenderFrame: RmlUi контексты"]
        D --> E["Курсор мыши"]
        E --> F["DrawScreenPost"]
    ```

    - `DrawScreen` LuaUI-виджетов выполняется в `DrawInputReceivers()` до `RmlGui::RenderFrame()`; `DrawScreenPost` — после RmlUi и курсора ([`Game.cpp#L1579`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1579), [`Game.cpp#L1588`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1588), [`Game.cpp#L1591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1591)).
    - Ввод: RmlUi получает мышь/клавиатуру до LuaUI (`RmlGui::ProcessMousePress` и `ProcessKeyPressed` вызываются раньше `luaInputReceiver`); если RmlUi обработал событие, LuaUI его не получает ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343), [`GameInputReceiver.cpp#L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameInputReceiver.cpp#L40)).
    - При этом `DrawScreen` LuaUI рисуется **до** RmlUi, поэтому RmlUi-документы визуально выше обычного LuaUI HUD; для оверлея поверх всего используйте `DrawScreenPost` ([`LuaHandle.cpp#L3142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3142)).
    - Скрытие GUI: `/hideinterface` (клавиша F5 по умолчанию) выставляет `hideInterface`; `DrawScreen` LuaUI не вызывается в `DrawInputReceivers`, когда `hideInterface` истинно ([`Game.cpp#L1618`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1618), [`LuaUnsyncedRead.cpp#L2868`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2868)).
    - `CLuaUI` вызывает `InitializeRmlUi()` в конструкторе; в `LuaMenu`, `LuaIntro`, `LuaRules`, `LuaGaia` таблицы `RmlUi` нет ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152), [`LuaHandle.cpp#L4745`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4745)).
    - `CLuaMenu` использует `SPRING_VFS_MENU SPRING_VFS_MOD SPRING_VFS_BASE` и удаляет часть OpenGL-функций, не работающих до загрузки игры ([`LuaMenu.cpp#L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L59), [`LuaMenu.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L123)).
    - Ключевые исходники: `rts/Lua/LuaUI.cpp`, `rts/Lua/LuaMenu.cpp`, `rts/Menu/LuaMenuController.cpp`, `rts/Lua/LuaOpenGL.cpp`, `rts/Lua/LuaFonts.cpp`, `rts/Rml/Backends/RmlUi_Backend.cpp`, `rts/Rml/SolLua/bind/*.cpp`, `rts/Rml/Components/ElementLuaTexture.cpp`, `rts/Rml/SVG/SVGPlugin.cpp`, `cont/LuaUI/*`, `cont/base/springcontent/LuaHandler/*`.

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: перечисление подсистем, порядок отрисовки и ввода, доступность RmlUi только в `LuaUI` — по исходникам движка на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `VERIFIED_RUNTIME` (headless): шаблон `minimal-game` загружает `LuaUI/main.lua` через `LuaHandler` и виджет `hello_hud.lua`; `gl.*` в headless не выполняется, поэтому внешний вид HUD не проверялся (`PARTIAL`).
    - Примеры `examples/gl-hud`, `examples/rml-hud`, `examples/menu` проверены статически (`luac -p`, RML как XML), но не запускались в движке (`PARTIAL`).
    - Официальное руководство: [`doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md) (`DOCUMENTED`).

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

## Связанные материалы

- [Widgets](../widgets/index.md) · [Gadgets](../gadgets/index.md)
- [Lua API](../lua-api/index.md) · [Rendering](../rendering/index.md) · [Configuration](../configuration/index.md)
- [HUD](../user-interface/hud.md) · [RmlUi](../user-interface/rmlui.md) · [Примеры UI](examples/README.md)
- [Урок 05. Первый виджет](../tutorials/05-first-widget.md) · [Урок 06. HUD и панель команд](../tutorials/06-hud-and-commands.md)
- [Проект 15-game-hud](../projects/15-game-hud.md) · [Проект 16-custom-widget](../projects/16-custom-widget.md)

## Следующий шаг

Изучите [индекс раздела виджетов](../widgets/index.md), чтобы загрузить HUD-виджет в `LuaUI` и разобрать его жизненный цикл.

<div class="lesson-nav" markdown>

[← Искусственный интеллект](../artificial-intelligence/index.md){ .md-button }

[Далее: Widgets →](../widgets/index.md){ .md-button .md-button--primary .lesson-next }

</div>
