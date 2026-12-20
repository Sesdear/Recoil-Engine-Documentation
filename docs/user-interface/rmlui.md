# RmlUi (RML / RCSS / Lua)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для интеграции, C++-биндингов, порядка ввода/отрисовки и ограничений; примеры не запускались в движке (`PARTIAL`). Внутренние детали самого RmlUi (submodule, не входящего в исходники движка) не проверялись по его дереву.

**RmlUi** — встроенная в Recoil интеграция HTML/CSS-подобного UI-фреймворка: разметка **RML** (well-formed XML) и стили **RCSS** (CSS2-подобные), логика на Lua через Sol2-биндинги.

Он доступен **только в `LuaUI`**: `CLuaUI` вызывает `InitializeRmlUi()`, который создаёт таблицу `RmlUi` в Lua state `LuaUI` ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152), [`LuaHandle.cpp#L4745`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4745), [`RmlSolLua.cpp#L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/RmlSolLua.cpp#L53)). В `LuaMenu`, `LuaIntro`, `LuaRules` и `LuaGaia` таблицы `RmlUi` нет.

## Быстрый старт: контекст, данные, документ

```lua
-- LuaUI/Widgets/rml_demo.lua
function widget:GetInfo()
    return {
        name    = "Rml Demo",
        desc    = "RmlUi data model demo",
        author  = "Me",
        layer   = -1000,
        enabled = true,
    }
end

function widget:Initialize()
    if not RmlUi then
        return -- виджет остаётся загруженным, но ничего не делает
    end
    widget.ctx = RmlUi.GetContext("shared") or RmlUi.CreateContext("shared")
    if not widget.ctx then
        return
    end
    widget.model = { title = "Demo HUD", metal = 0, energy = 0, open = true }
    widget.dm = widget.ctx:OpenDataModel("rml_demo", widget.model)
    widget.doc = widget.ctx:LoadDocument("luaui/widgets/rml_demo.rml", widget)
    if widget.doc then
        widget.doc:Show()
    end
end

function widget:Update(dt)
    if not widget.dm then
        return
    end
    local team = Spring.GetMyTeamID()
    local metal = math.floor(Spring.GetTeamResources(team, "metal") or 0)
    local energy = math.floor(Spring.GetTeamResources(team, "energy") or 0)
    if widget.dm.metal ~= metal then widget.dm.metal = metal end
    if widget.dm.energy ~= energy then widget.dm.energy = energy end
end

function widget:Toggle()
    if widget.dm then
        widget.dm.open = not widget.dm.open
    end
end

function widget:Shutdown()
    if widget.ctx then widget.ctx:RemoveDataModel("rml_demo") end
    if widget.doc then widget.doc:Close() end
    widget.doc, widget.dm, widget.ctx = nil, nil, nil
end
```

```html
<!-- luaui/widgets/rml_demo.rml -->
<rml>
<head>
    <title>Rml Demo</title>
    <style>
        body { font-size: 14dp; color: white; }
        #panel { position: absolute; left: 12dp; top: 12dp; width: 260dp; padding: 8dp;
                 background-color: rgba(10, 16, 24, 220); border: 1dp #35506e; }
    </style>
</head>
<body>
    <div id="panel" data-model="rml_demo">
        <div class="header">{{title}}</div>
        <div data-if="open">
            <div>Metal: {{metal}}</div>
            <div>Energy: {{energy}}</div>
        </div>
        <button onclick="widget:Toggle()">Toggle</button>
    </div>
</body>
</rml>
```

## Инициализация и жизненный цикл бэкенда

- При первом запуске `RmlGui::Initialize()` инициализирует RmlUi и грузит fallback-шрифт `fonts/FreeSansBold.otf`.
  - Регистрируются элемент `<texture>` (`ElementLuaTexture`) и SVG-плагин (`DynamicSVGPlugin`), подключается обработчик SDL-событий ([`RmlUi_Backend.cpp#L138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L138), [`RmlUi_Backend.cpp#L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L162), [`RmlUi_Backend.cpp#L167`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L167)).
- `RmlGui::InitializeLua(L)` создаёт bindings в `LuaUI`; `RemoveLua()` вызывается при выгрузке `LuaUI` ([`RmlUi_Backend.cpp#L177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L177), [`RmlUi_Backend.cpp#L195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L195)). При `/luaui reload` движок вызывает `RmlGui::Shutdown()` перед повторной загрузкой `LuaUI` ([`GuiHandler.cpp#L171`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L171)).
- В каждом draw-frame `RmlGui::Update()` обновляет все контексты и удаляет помеченные на удаление.
  - `RmlGui::RenderFrame()` рендерит контексты после LuaUI `DrawScreen` ([`RmlUi_Backend.cpp#L366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L366), [`RmlUi_Backend.cpp#L399`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L399), [`Game.cpp#L1494`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1494), [`Game.cpp#L1588`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1588)).
- Версия API проверяется через `Engine.FeatureSupport.rmlUiApiVersion` (в `2026.11.11` равно `1`); `RmlUi.version` возвращает строку версии RmlUi ([`LuaConstEngine.cpp#L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L83)).

## Контексты и документы

```lua
local ctx = RmlUi.GetContext("shared") or RmlUi.CreateContext("shared")
local doc = ctx:LoadDocument("luaui/widgets/my_hud.rml", widget)
if doc then
    doc:Show()
end
```

| API | Назначение и возврат | Источник |
|---|---|---|
| `RmlUi.CreateContext(name)` | Возвращает `RmlUi.Context` или `nil`; контекст создаётся с размерами `{0,0}` и сразу получает размеры окна через `OnContextCreate` | [`Global.cpp#L142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L142), [`RmlUi_Backend.cpp#L314`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L314) |
| `RmlUi.GetContext(name)` / `RmlUi.RemoveContext(ctxOrName)` | Получить контекст; пометить на удаление (реально удаляется в `RmlGui::Update`) | [`Global.cpp#L191`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L191) |
| `RmlUi.contexts`, `RmlUi.SetDebugContext(ctxOrName)` | Индексируемая таблица контекстов; включает встроенный отладчик DOM (принимает контекст или имя существующего контекста) | [`Global.cpp#L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L96) |
| `ctx:LoadDocument(path, widgetTable)` | Загружает RML из VFS и возвращает `RmlUi.Document` (или `nil`); второй аргумент помещается в окружение документа как `widget` и доступен в inline-событиях (`onclick="widget:Method()"`) | [`Context.cpp#L407`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L407) |
| `ctx:CreateDocument()`, `ctx:GetDocument(name)`, `ctx:UnloadDocument(doc)`, `ctx:UnloadAllDocuments()` | Создать пустой документ, найти по имени, выгрузить документ/все документы | [`Context.cpp#L185`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L185) |
| `doc:Show([modal], [focus])`, `doc:Hide()`, `doc:Close()` | Показать (с флагами `RmlModalFlag`/`RmlFocusFlag`), скрыть, закрыть и уничтожить содержимое | [`Document.cpp#L143`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L143) |
| `doc:PullToFront()`, `doc:PushToBack()` | Переместить документ вперёд/назад среди документов контекста | [`Document.cpp#L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L145), [`Document.cpp#L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L150) |
| `doc:ReloadStyleSheet([load])`, `doc:UpdateDocument()`, `doc:AppendToStyleSheet(rcss)`, `doc:LoadInlineScript(content, src?, line?)`, `doc:LoadExternalScript(path)` | Обновление стилей/документа и загрузка скриптов | [`Document.cpp#L185`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L185) |
| `doc:CreateElement(tag)`, `doc:CreateTextNode(text)` | Создать элемент/текстовый узел (`RmlUi.ElementPtr`) | [`Document.cpp#L168`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L168) |
| `el:QuerySelector(sel)`, `el:QuerySelectorAll(sel)`, `doc:GetElementById(id)` | Поиск элементов; `el:SetClass(name, bool)`, `el:SetAttribute(name, value)`, `el:AddEventListener(event, fnOrCode, capture?)`, `el:GetValue()`, свойства `inner_rml`, `class_name`, `id`, `style`, `attributes`, `child_nodes` и др. | [`Element.cpp#L255`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L255), [`Element.cpp#L515`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L515) |

> У `RmlUi.Document` нет метода `PushToFront` — для поднятия документа используйте `doc:PullToFront()`; `PushToBack()` отправляет его назад. Полный список — в [rmlui-element.md](../lua-api/namespaces/rmlui-element.md), [rmlui-document.md](../lua-api/namespaces/rmlui-document.md), [rmlui-context.md](../lua-api/namespaces/rmlui-context.md), [rmlui-forms.md](../lua-api/namespaces/rmlui-forms.md).

## Data model

```lua
local dm = ctx:OpenDataModel("hud_model", {
    metal = 0,
    energy = 0,
    players = { { name = "A", score = 0 } },
})
-- Обязательно сохраните возвращаемый handle: без ссылки движок может упасть при использовании модели
```

- `ctx:OpenDataModel(name, modelTable)` — **два аргумента**: имя модели и таблица.
  - Третьего аргумента `widgetTable` у функции нет; таблица для inline-событий передаётся в `ctx:LoadDocument(path, widgetTable)`.
  - Функция возвращает proxy-хэндл (в аннотациях — `RmlUi.SolLuaDataModel<T>`).
  - **Сохраните его в переменной** — официальная статья предупреждает о падении при отсутствии ссылки ([`Context.cpp#L457`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L457), [`Context.cpp#L254`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L254), [`getting-started-with-rmlui.md#L367`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L367)).
- `dm.field = value` автоматически вызывает `DirtyVariable(field)` и обновляет привязки; чтение возвращает значение.
  - Для доступа к вложенным таблицам по нестроковым ключам используйте `dm:__GetTable()` (возвращает исходную таблицу без уведомления привязок).
  - После изменения сырой таблицы вручную вызывайте `dm:__SetDirty("topLevelKey")` ([`DataModel.cpp#L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/DataModel.cpp#L55), [`Context.cpp#L339`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L339), [`getting-started-with-rmlui.md#L321`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L321)).
- `ctx:RemoveDataModel(name)` — удалить модель при завершении; имя модели должно быть уникально в пределах контекста.

## RML и RCSS: особенности Recoil

- RML — well-formed XML с корнем `<rml>`; подключайте стили через `<link type="text/rcss" href="..."/>` или `<style>...</style>` в `<head>`. Примеры: `hud.rml`/`hud.rcss` в [examples/rml-hud/](examples/rml-hud/README.md).
- **Нет браузерных стилей по умолчанию:** без явных правил `display`, размеров и цветов элементы могут не отображаться; задавайте стили (`display`, `position`, `width`, `height`, `background-color`, `color`, `border`).
- **RGBA alpha** в RCSS задаётся `0..255`, а `opacity` — `0..1`; только сплошные рамки (`border: 1dp black;`, без `border-style`); списки `ul/ol/li` без встроенных маркеров; `button`/`submit` не берут текст из `value` (как в HTML) ([`getting-started-with-rmlui.md#L371`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L371)).
- **Data bindings:** `data-model="name"` на контейнере, `{{field}}` в тексте, `data-class-имя="поле"`, `data-checked="поле"`, `data-for="item, i: array"`, `data-if`, `data-click="fn(...)"` (data-события) и обычные события `onclick="widget:Method()"`.
  - У data-событий в области видимости data model.
  - У обычных событий — таблица, переданная в `LoadDocument` как `widget` ([`getting-started-with-rmlui.md#L218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L218), [`getting-started-with-rmlui.md#L377`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L377)).
- **Расширения Recoil относительно upstream RmlUi:**
  - элемент `<texture src="...">` для ссылки на Lua-текстуру/URI (аналог `<img>`);
  - элемент `<svg>` принимает путь к файлу или raw SVG в `src` ([`RmlUi_Backend.cpp#L167`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L167), [`ElementLuaTexture.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Components/ElementLuaTexture.cpp), [`getting-started-with-rmlui.md#L428`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L428)).

## События, ввод и фокус

- Бэкенд `RmlGui` автоматически обрабатывает SDL-события: `ProcessEvent` (окно/размер), `ProcessMouseMove/Press/Release/Wheel`, `ProcessKeyPressed/Released`, `ProcessTextInput` ([`RmlUi_Backend.cpp#L431`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L431), [`RmlUi_Backend.cpp#L586`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L586)).
  - Контексты получают ввод **раньше** LuaUI; при попадании в интерактивный элемент LuaUI-событие не вызывается ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343), [`GameInputReceiver.cpp#L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameInputReceiver.cpp#L40)).
- Ручные методы `ctx:ProcessMouseMove(Vector2f)`, `ProcessMouseButtonDown(button, mods)`, `ProcessMouseButtonUp`, `ProcessMouseWheel`, `ProcessMouseLeave`, `ProcessKeyDown(key, mods)`, `ProcessKeyUp`, `ProcessTextInput` доступны для собственной маршрутизации ввода ([`Context.cpp#L471`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L471)).
- Inline-обработчики (`onclick="widget:Reload()"`, `data-click="add(1,2)"`) компилируются как функция `(event, element, document)` и исполняются в окружении документа.
  - `event.parameters` содержит `button`, `mouse_x`, `mouse_y`, `scroll_lock_key`, `meta_key`, `ctrl_key`, `shift_key`, `caps_lock_key`, `alt_key` (`0/1`) ([`Event.cpp#L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Event.cpp#L48), [`SolLuaEventListener.cpp#L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/plugin/SolLuaEventListener.cpp#L38)).
- `el:AddEventListener(event, function(event) ... end)` — программная подписка; `el:Click()`, `el:Focus()`, `el:Blur()`, `ctx:GetElementAtPoint(Vector2f)`, `ctx:IsMouseInteracting()`.
- События `dragstart`, `dragdrop`, `dragend` и т. п. входят в `RmlUi.EventID` ([`Global.cpp#L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L190)); поддержка drag-and-drop — [drag-and-drop.md](drag-and-drop.md) (`PARTIAL`).
- **Координаты:** события RmlUi/SDL используют оконные координаты с началом в левом верхнем углу, в отличие от LuaUI-мыши и `gl` (левый нижний угол).

## Шрифты, курсоры, отладчик и переводы

- Движок уже загружает fallback-шрифт `fonts/FreeSansBold.otf`; свои шрифты загружайте `RmlUi.LoadFontFace(path, fallback?, weight?, faceIndex?)` ([`RmlUi_Backend.cpp#L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L162), [`Global.cpp#L173`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L173)).
- Курсоры: `RmlUi.SetMouseCursorAlias("pointer", "Move")` и т. п.; базовый `cont/LuaUI/rml_setup.lua` выставляет алиас `default -> cursornormal` и грузит `Fonts/FreeMonoBold.ttf` ([`rml_setup.lua#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/rml_setup.lua#L14), [`rml_setup.lua#L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/rml_setup.lua#L25)). **Проверьте наличие файла шрифта в своей сборке** (`PARTIAL`: путь `Fonts/FreeMonoBold.ttf` не входит в `cont/fonts` движка, где лежит `FreeSansBold.otf`).
- Отладчик: `RmlUi.SetDebugContext("shared")` включает debug-контекст по имени/объекту контекста ([`Global.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L57)).
- `RmlUi.ClearDocumentPathRequests(path)` / `GetDocumentPathRequests(path)` — отслеживание запрошенных документом путей ([`Global.cpp#L296`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L296)).
- `RmlUi.AddTranslationString(key, translation)` добавляет соответствие в таблицу переводов; `RmlUi.ClearTranslations()` очищает её ([`Global.cpp#L249`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L249)).
- `RmlSystemInterface::TranslateString` ищет **точное** совпадение `input` в таблице: если найдено — возвращает перевод и `1`, иначе исходную строку и `0` ([`RmlUi_SystemInterface.cpp#L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_SystemInterface.cpp#L57)).
- Нюанс `AddTranslationString`: C++ `TranslationTable::addTranslation` возвращает `existed` (был ли ключ раньше), а не «успех» ([`TranslationTable.h#L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/TranslationTable.h#L18), [`Global.cpp#L258`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L258)); не полагайтесь на boolean как «true = добавлено».
- Как именно RmlUi вызывает `TranslateString` для текстовых узлов/атрибутов — внутренняя логика submodule, в исходниках движка не проверялась (`PARTIAL`); надёжнее хранить локализованные строки в Lua data model (`labels.title = L("title")`) и подставлять через `{{labels.title}}` (`VERIFIED_SOURCE` для data bindings). Пример — [scaling-localization.md](scaling-localization.md).

## Ограничения и рекомендации

1. **Только LuaUI.** Для `LuaMenu`/`LuaRules`/`LuaGaia` используйте `gl`/Lua-таблицы; RmlUi там не инициализируется.
2. **Утечки и закрытие:** в `widget:Shutdown()` вызывайте `ctx:RemoveDataModel(name)` и `doc:Close()`; при перезагрузке `LuaUI` движок сам очищает контексты/RmlUi, но при горячей перезагрузке отдельного виджета это ваша ответственность.
3. **Data model handle** всегда сохраняйте; не создавайте модель в `DrawScreen` каждый кадр.
4. **Производительность:** обновляйте только изменившиеся поля; для сырых вложенных таблиц — один `__SetDirty` на пакет изменений; не вызывайте `document:ReloadStyleSheet()` каждый кадр.
5. **Никаких браузерных допущений:** нет default CSS, списков, сложных border-style, web-события отличаются по области видимости (`data-*` vs `on*`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `RmlUi` равен `nil` | Окружение не `LuaUI` (например, `LuaMenu` или `LuaRules`) | RmlUi доступен только в LuaUI; проверяйте `if not RmlUi then return false end` до создания контекста |
| Падение при использовании модели | Handle `OpenDataModel` не сохранён | Сохраните возврат в поле/локальную переменную с временем жизни виджета |
| `Failed to load ...rml` | Неверный путь/VFS-режим | Проверьте путь в `ctx:LoadDocument`, `VFS.FileExists`; RmlUi читает через `VFSFileInterface` |
| RML-элементы не видны | Нет явных стилей (нет default CSS) или не вызван `doc:Show()` | Задайте `display`/размеры/цвета в RCSS и покажите документ |
| Модель не обновляется | Поле изменено в обход прокси или без сравнения | Используйте `dm.field = v`, для сырой таблицы — `dm:__SetDirty("key")` |
| `doc:PushToFront()` — `attempt to call method 'PushToFront' (a nil value)` | У документа нет такого метода | Используйте `doc:PullToFront()` или `doc:PushToBack()` |
| Клики по RmlUi не доходят до LuaUI | RmlUi обрабатывает ввод раньше | Это штатно; добавляйте обработчики на элементы RmlUi (`onclick`/`AddEventListener`) |
| `AddTranslationString` возвращает `false`, хотя перевод добавлен | Возвращается `existed`, а не успех | Не используйте возврат как индикатор успеха |

## Полный пример

Готовый набор файлов: [examples/rml-hud/README.md](examples/rml-hud/README.md) (`widget.lua`, `hud.rml`, `hud.rcss`) — HUD с ресурсами, временем, выбранными юнитами и кнопкой переключения панели. Также см. [examples/gl-hud/README.md](examples/gl-hud/README.md) — запасной HUD на OpenGL для проектов без RmlUi.

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `RmlGui` реализован в `rts/Rml/Backends/RmlUi_Backend.cpp`: `Initialize()` регистрирует render/system/file interfaces, вызывает `Rml::Initialise()`, грузит `fonts/FreeSansBold.otf`, регистрирует `ElementLuaTexture` как тег `texture` и `DynamicSVGPlugin`; `InitializeLua()` создаёт `SolLuaPlugin`; `RemoveLua()` удаляет Lua items, отладчик и плагин; `Shutdown()` освобождает RmlUi ([`RmlUi_Backend.cpp#L138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L138), [`RmlUi_Backend.cpp#L177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L177), [`RmlUi_Backend.cpp#L223`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L223)).
    - `RmlGui::Update()` обновляет контексты (`context->Update()`), двигает контекст с фокусом наверх, удаляет `contexts_to_remove` через `Rml::RemoveContext`; `RenderFrame()` рендерит контексты в обратном порядке (индекс 0 сверху) ([`RmlUi_Backend.cpp#L366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L366), [`RmlUi_Backend.cpp#L399`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L399)).
    - `RmlUi.Context:LoadDocument` после загрузки получает `SolLuaDocument::GetLuaEnvironment()` и кладёт туда `env["widget"] = widget`; `OpenDataModel` в `rts/Rml/SolLua/bind/Context.cpp` создаёт `SolLuaDataModel`, привязывает таблицу через `bindTable` и возвращает таблицу-прокси с `__raw`, `__SetDirty`, `__GetTable` — не `userdata` ([`Context.cpp#L254`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L254), [`Context.cpp#L407`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L407)).
    - `RmlUi.Context:OpenDataModel` в биндинге принимает `(name, model)`; `sol::this_state` — служебный параметр, а не аргумент Lua. Аннотация возврата в исходнике — `RmlUi.SolLuaDataModel<T>`, но фактически возвращается `sol::table` прокси ([`Context.cpp#L464`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L464), [`Context.cpp#L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L335)).
    - `RmlGui::ProcessMousePress/Move/KeyPressed/...` вызываются из `CMouseHandler`/`CGameInputReceiver` до `luaInputReceiver`; возврат `true` означает, что событие поглощено RmlUi ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343), [`GameInputReceiver.cpp#L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameInputReceiver.cpp#L40), [`RmlUi_Backend.cpp#L431`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L431)).
    - `ElementLuaTexture` и `DynamicSVGPlugin` — расширения Recoil поверх upstream RmlUi; `<texture src="...">` и `<svg src="...">` обрабатываются этими компонентами ([`ElementLuaTexture.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Components/ElementLuaTexture.cpp), [`SVGPlugin.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SVG/SVGPlugin.cpp)).
    - `VFSFileInterface` читает файлы через VFS; при `Failed to load` проверьте путь и режим доступа ([`RmlUi_VFSFileInterface.cpp#L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_VFSFileInterface.cpp#L22)).
    - Submodule RmlUi: `rts/lib/RmlUi`; в `doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md` приведены практические ограничения (`DOCUMENTED`).

??? info "Источники и проверка достоверности"
    - [`doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md) — официальная статья (`DOCUMENTED`).
    - [`rts/Rml/SolLua/bind/`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L57), [`rts/Rml/Backends/RmlUi_Backend.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L138) — реализация (`VERIFIED_SOURCE`).
    - `Engine.FeatureSupport.rmlUiApiVersion` равен `1` ([`LuaConstEngine.cpp#L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L83)).
    - `PARTIAL`: примеры и RmlUi-рантайм не запускались; внутренняя логика submodule не проверялась.

## Связанные материалы

- [Обзор UI](index.md) · [HUD на RmlUi](hud.md) · [Масштабирование и локализация](scaling-localization.md) · [Drag-and-drop](drag-and-drop.md)
- [Пример rml-hud](examples/rml-hud/README.md) · [Проект 15-game-hud](../projects/15-game-hud.md)
- [Lua API: RmlUi](../lua-api/namespaces/rmlui-global.md) · [Context](../lua-api/namespaces/rmlui-context.md) · [Document](../lua-api/namespaces/rmlui-document.md) · [Element](../lua-api/namespaces/rmlui-element.md) · [Forms](../lua-api/namespaces/rmlui-forms.md)
- [Урок 06. HUD и панель команд](../tutorials/06-hud-and-commands.md)

## Следующий шаг

Изучите [масштабирование и локализацию](scaling-localization.md), чтобы адаптировать RmlUi-HUD под разрешения и языки.

<div class="lesson-nav" markdown>

[← HUD](hud.md){ .md-button }

[Далее: Масштабирование и локализация →](scaling-localization.md){ .md-button .md-button--primary .lesson-next }

</div>
