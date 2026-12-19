# RmlUi (RML / RCSS / Lua)

**Статус:** `VERIFIED_SOURCE` для интеграции, C++-биндингов, порядка ввода/отрисовки и ограничений из официальной статьи; примеры не запускались в движке (`PARTIAL`). Внутренние детали самого RmlUi (не входящего в исходники движка) не проверялись по его submodule.

RmlUi — встроенная в Recoil интеграция HTML/CSS-подобного UI-фреймворка: разметка **RML** (well-formed XML) и стили **RCSS** (CSS2-подобные), логика на Lua через Sol2-биндинги. Доступна **только в `LuaUI`**: `CLuaUI` вызывает `InitializeRmlUi()`, который создаёт таблицу `RmlUi` в Lua state `LuaUI` ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152), [`LuaHandle.cpp#L4745`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4745), [`RmlSolLua.cpp#L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/RmlSolLua.cpp#L53)). В `LuaMenu`, `LuaIntro`, `LuaRules` и `LuaGaia` таблицы `RmlUi` нет.

## Инициализация и жизненный цикл бэкенда

- При первом запуске `RmlGui::Initialize()` инициализирует RmlUi, грузит fallback-шрифт `fonts/FreeSansBold.otf`, регистрирует элемент `<texture>` (`ElementLuaTexture`) и SVG-плагин (`DynamicSVGPlugin`), а также подключает обработчик SDL-событий ([`RmlUi_Backend.cpp#L138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L138), [`RmlUi_Backend.cpp#L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L162), [`RmlUi_Backend.cpp#L167`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L167)).
- `RmlGui::InitializeLua(L)` создаёт bindings в `LuaUI`; `RemoveLua()` вызывается при выгрузке `LuaUI` ([`RmlUi_Backend.cpp#L177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L177), [`RmlUi_Backend.cpp#L195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L195)). При `/luaui reload` движок вызывает `RmlGui::Shutdown()` перед повторной загрузкой `LuaUI` ([`GuiHandler.cpp#L171`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L171)).
- В каждом draw-frame `RmlGui::Update()` обновляет все контексты и удаляет помеченные на удаление; `RmlGui::RenderFrame()` рендерит контексты после LuaUI `DrawScreen` ([`RmlUi_Backend.cpp#L366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L366), [`RmlUi_Backend.cpp#L399`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L399), [`Game.cpp#L1494`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1494), [`Game.cpp#L1588`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1588)).
- Версия API проверяется через `Engine.FeatureSupport.rmlUiApiVersion` (в 2026.11.11 равно `1`) ([`LuaConstEngine.cpp#L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L83)); `RmlUi.version` возвращает версию RmlUi. Submodule RmlUi закреплён на commit `2230d1a6e8e0848ed87a5761e2a5160b2a175ba4` (`.gitmodules`, [`RmlUi_Backend.cpp#L4`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L4)).

## Контексты и документы

```lua
local ctx = RmlUi.GetContext("shared") or RmlUi.CreateContext("shared")
local doc = ctx:LoadDocument("luaui/widgets/my_hud.rml", widget)
doc:Show()
```

- `RmlUi.CreateContext(name)` возвращает `RmlUi.Context` или `nil`; контекст создаётся с размерами `{0,0}` и сразу получает размеры окна через `OnContextCreate` ([`Global.cpp#L142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L142), [`RmlUi_Backend.cpp#L314`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L314)).
- `RmlUi.GetContext(name)` / `RmlUi.RemoveContext(contextOrName)`; `RmlUi.contexts` — индексируемая таблица контекстов; `RmlUi.SetDebugContext(ctxOrName)` включает встроенный отладчик DOM.
- `ctx:LoadDocument(path, widgetTable)` загружает RML из VFS и возвращает `RmlUi.Document`; второй аргумент (в source-биндинге не подписан в документации, но присутствует в коде) помещается в окружение документа как `widget`, его можно использовать в inline-событиях (`onclick="widget:Method()"`) ([`Context.cpp#L407`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L407)).
- `ctx:CreateDocument()` создаёт пустой документ; `ctx:GetDocument(name)`, `ctx:UnloadDocument(doc)`, `ctx:UnloadAllDocuments()`.
- Документ: `doc:Show([modal], [focus])`, `doc:Hide()`, `doc:Close()`, `doc:ReloadStyleSheet([load])`, `doc:UpdateDocument()`, `doc:PushToFront()`, `doc:PullToFront()`, `doc:PushToBack()`, `doc:CreateElement(tag)`, `doc:CreateTextNode(text)`, `doc:AppendToStyleSheet(rcss)`, `doc:LoadInlineScript(code)`, `doc:LoadExternalScript(path)` ([`Document.cpp#L143`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L143), [`Document.cpp#L185`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L185)).
- Элементы: `doc:GetElementById(id)`, `el:QuerySelector(sel)`, `el:SetClass(name, bool)`, `el:SetAttribute(name, value)`, `el:AddEventListener(event, fnOrCode, capture?)`, `el:GetValue()`, свойства `inner_rml`, `class_name`, `id`, `style` (proxy `RmlUi.StyleProxy`), `attributes`, `child_nodes` и др. ([`Element.cpp#L255`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L255), [`Element.cpp#L515`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L515)). Полный список — в [../lua-api/namespaces/rmlui-element.md](../lua-api/namespaces/rmlui-element.md), [rmlui-document.md](../lua-api/namespaces/rmlui-document.md), [rmlui-context.md](../lua-api/namespaces/rmlui-context.md), [rmlui-forms.md](../lua-api/namespaces/rmlui-forms.md).

## Data model

```lua
local dm = ctx:OpenDataModel("hud_model", {
    metal = 0,
    energy = 0,
    players = { { name = "A", score = 0 } },
})
-- Обязательно сохраните возвращаемый handle: без ссылки движок может упасть при использовании модели
```

- `ctx:OpenDataModel(name, modelTable, widgetTable?)` копирует таблицу в data model и возвращает handle `RmlUi.SolLuaDataModel<T>`; handle **нужно сохранить в переменной** — официальная статья предупреждает о падении при отсутствии ссылки ([`Context.cpp#L457`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L457), [`getting-started-with-rmlui.md#L367`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L367)).
- `dm.field = value` автоматически вызывает `DirtyVariable(field)` и обновляет привязки; чтение возвращает значение. Вложенные таблицы/массивы требуют `dm:__GetTable()` (не помечено в Lua API, но реализовано), после изменения вложенного поля нужно вручную вызвать `dm:__SetDirty("topLevelKey")` ([`DataModel.cpp#L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/DataModel.cpp#L55), [`Context.cpp#L339`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L339), [`getting-started-with-rmlui.md#L321`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L321)).
- `ctx:RemoveDataModel(name)` при завершении; имя модели должно быть уникально в пределах контекста.

## RML и RCSS: особенности Recoil

- RML — well-formed XML с корнем `<rml>`; подключайте стили через `<link type="text/rcss" href="..."/>` или `<style>...</style>` в `<head>`. Примеры: `hud.rml`/`hud.rcss` в [examples/rml-hud/](examples/rml-hud/README.md).
- **Нет браузерных стилей по умолчанию:** без явных правил `display`, размеров и цветов элементы могут не отображаться; задавайте стили (например, `display:block`, `position:absolute`, `width`, `height`, `background-color`, `color`, `border`). Официальная статья отмечает отсутствие default stylesheet ([`getting-started-with-rmlui.md#L180`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L180)).
- **RGBA alpha** в RCSS задаётся `0..255`, а `opacity` — `0..1`; только сплошные рамки (`border: 1dp black;`, без `border-style`); списки `ul/ol/li` без встроенных маркеров; `button`/`submit` не берут текст из `value` (как в HTML) ([`getting-started-with-rmlui.md#L371`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L371)).
- **Data bindings** (синтаксис RmlUi): `data-model="name"` на контейнере, `{{field}}` в тексте, `data-class-имя="поле"``, `data-checked="поле"`, `data-for="item, i: array"`, `data-if`, `data-click="fn(...)"` (data events) и обычные события `onclick="widget:Method()"`. У data-событий в области видимости data model; у обычных событий — таблица, переданная в `LoadDocument` как `widget` ([`getting-started-with-rmlui.md#L218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L218), [`getting-started-with-rmlui.md#L377`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L377)).
- **Расширения Recoil относительно upstream RmlUi:** элемент `<texture src="...">` для ссылки на Lua-текстуру/URI (аналог `<img>`), а `<svg>` принимает путь к файлу или raw SVG в `src` ([`RmlUi_Backend.cpp#L167`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L167), [`ElementLuaTexture.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Components/ElementLuaTexture.cpp), [`getting-started-with-rmlui.md#L428`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L428)).

## События, ввод и фокус

- Бэкенд `RmlGui` автоматически обрабатывает SDL-события: `RmlGui::ProcessEvent` (окно/размер), `ProcessMouseMove/Press/Release/Wheel`, `ProcessKeyPressed/Released`, `ProcessTextInput` ([`RmlUi_Backend.cpp#L431`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L431), [`RmlUi_Backend.cpp#L586`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L586)). Контексты получают ввод **раньше** LuaUI; при попадании в интерактивный элемент LuaUI-событие не вызывается ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343), [`GameInputReceiver.cpp#L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameInputReceiver.cpp#L40)).
- Ручные методы `ctx:ProcessMouseMove(Vector2f)`, `ProcessMouseButtonDown(button, mods)`, `ProcessMouseButtonUp`, `ProcessMouseWheel`, `ProcessMouseLeave`, `ProcessKeyDown(key, mods)`, `ProcessKeyUp`, `ProcessTextInput` доступны для собственной маршрутизации ввода ([`Context.cpp#L471`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L471)).
- Inline-обработчики (`onclick="widget:Reload()"`, `data-click="add(1,2)"`) компилируются как функция `(event, element, document)` и исполняются в окружении документа; `event.parameters` содержит `button`, `mouse_x`, `mouse_y`, модификаторы (`Event.cpp#L48`, [`SolLuaEventListener.cpp#L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/plugin/SolLuaEventListener.cpp#L38)).
- `el:AddEventListener(event, function(event) ... end)` — программная подписка; `el:Click()`, `el:Focus()`, `el:Blur()`, `ctx:GetElementAtPoint(Vector2f)`, `ctx:IsMouseInteracting()`.
- События вроде `dragstart`, `dragdrop`, `dragend` входят в список `RmlUi.EventID` ([`Global.cpp#L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L190)); поддержка drag-and-drop см. [drag-and-drop.md](drag-and-drop.md) (`PARTIAL`).

## Шрифты, курсоры, отладчик

- Движок уже загружает fallback-шрифт `fonts/FreeSansBold.otf`; свои шрифты загружайте `RmlUi.LoadFontFace(path, fallback?, weight?, faceIndex?)` ([`RmlUi_Backend.cpp#L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L162), [`Global.cpp#L173`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L173)).
- Курсоры: `RmlUi.SetMouseCursorAlias("pointer", "Move")` и т. п.; базовый `cont/LuaUI/rml_setup.lua` выставляет алиас `default -> cursornormal` и грузит `Fonts/FreeMonoBold.ttf` ([`rml_setup.lua#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/rml_setup.lua#L14), [`rml_setup.lua#L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/rml_setup.lua#L25)). **Проверьте наличие файла шрифта в своей сборке** (`PARTIAL`: путь `Fonts/FreeMonoBold.ttf` не входит в `cont/fonts` движка, который содержит `FreeSansBold.otf`).
- Отладчик: `RmlUi.SetDebugContext("shared")` включает debug-контекст по имени/объекту контекста; Lua-биндинг `SetDebugContext` принимает контекст или строку, поэтому вызывайте его с именем существующего контекста ([`Global.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L57)).
- `RmlUi.ClearDocumentPathRequests(path)` / `GetDocumentPathRequests(path)` — отслеживание запрошенных документом путей (например, для предзагрузки) ([`Global.cpp#L296`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L296)).

## Переводы

- `RmlUi.AddTranslationString(key, translation)` добавляет соответствие в таблицу переводов; `RmlUi.ClearTranslations()` очищает её ([`Global.cpp#L249`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L249)).
- `RmlSystemInterface::TranslateString(translated, input)` ищет **точное** совпадение `input` в таблице: если найдено — возвращает перевод и `1`, иначе возвращает исходную строку и `0` ([`RmlUi_SystemInterface.cpp#L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_SystemInterface.cpp#L57)).
- Нюанс `AddTranslationString`: C++ `TranslationTable::addTranslation` возвращает `existed` (был ли ключ раньше), а не «успех» ([`TranslationTable.h#L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/TranslationTable.h#L18), [`Global.cpp#L258`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L258)); не полагайтесь на boolean как «true = добавлено».
- Как именно RmlUi вызывает `TranslateString` для текстовых узлов/атрибутов — внутренняя логика submodule, в исходниках движка не проверялась (`PARTIAL`); надёжнее хранить локализованные строки в Lua data model (`labels.title = L("title")`) и подставлять через `{{labels.title}}` (`VERIFIED_SOURCE` для data bindings). Пример в [scaling-localization.md](scaling-localization.md).

## Ограничения и рекомендации

1. **Только LuaUI.** Для `LuaMenu`/`LuaRules`/`LuaGaia` используйте `gl`/Lua-таблицы; RmlUi там не инициализируется ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)).
2. **Утечки и закрытие:** в `widget:Shutdown()` вызывайте `ctx:RemoveDataModel(name)` и `doc:Close()`; при перезагрузке `LuaUI` движок сам очищает контексты/RmlUi, но при горячей перезагрузке отдельного виджета это ваша ответственность ([`getting-started-with-rmlui.md#L298`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L298)).
3. **Data model handle** всегда сохраняйте; не создавайте модель в `DrawScreen` каждый кадр.
4. **Производительность:** обновляйте только изменившиеся поля; для массивов — `__GetTable()` и один `__SetDirty` на пакет изменений; не делайте `document:ReloadStyleSheet()` каждый кадр.
5. **Никаких браузерных допущений:** нет default CSS, списков, сложных border-style, web-события отличаются по области видимости (`data-*` vs `on*`).

## Полный пример

Готовый набор файлов: [examples/rml-hud/README.md](examples/rml-hud/README.md) (`widget.lua`, `hud.rml`, `hud.rcss`) — HUD с ресурсами, временем, выбранными юнитами и кнопкой переключения панели.

Минимальный фрагмент:

```lua
-- LuaUI/Widgets/rml_demo.lua
if not RmlUi then return end

local widget = widget

function widget:GetInfo()
    return { name = "Rml Demo", desc = "RmlUi data model demo", author = "Me",
             layer = -1000, enabled = true }
end

local function GetContext()
    return RmlUi.GetContext("shared") or RmlUi.CreateContext("shared")
end

function widget:Initialize()
    widget.ctx = GetContext()
    widget.model = {
        title = "Demo HUD",
        metal = 0,
        energy = 0,
        open = true,
    }
    widget.dm = widget.ctx:OpenDataModel("rml_demo", widget.model)
    widget.doc = widget.ctx:LoadDocument("luaui/widgets/rml_demo.rml", widget)
    if widget.doc then
        widget.doc:Show()
    end
end

function widget:Update(dt)
    if not widget.dm then return end
    local team = Spring.GetMyTeamID()
    local metal = Spring.GetTeamResources(team, "metal") or 0
    local energy = Spring.GetTeamResources(team, "energy") or 0
    local m = math.floor(metal)
    local e = math.floor(energy)
    if widget.dm.metal ~= m then widget.dm.metal = m end
    if widget.dm.energy ~= e then widget.dm.energy = e end
end

function widget:Toggle()
    widget.dm.open = not widget.dm.open
end

function widget:Shutdown()
    if widget.ctx then widget.ctx:RemoveDataModel("rml_demo") end
    if widget.doc then widget.doc:Close() end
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

## Ссылки

- [../lua-api/namespaces/rmlui-global.md](../lua-api/namespaces/rmlui-global.md), [rmlui-context.md](../lua-api/namespaces/rmlui-context.md), [rmlui-document.md](../lua-api/namespaces/rmlui-document.md), [rmlui-element.md](../lua-api/namespaces/rmlui-element.md), [rmlui-forms.md](../lua-api/namespaces/rmlui-forms.md), [rmlui-vectors.md](../lua-api/namespaces/rmlui-vectors.md)
- [`doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md) — официальная статья (`DOCUMENTED`).
- [`rts/Rml/SolLua/bind/`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L57), [`rts/Rml/Backends/RmlUi_Backend.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L138) — реализация (`VERIFIED_SOURCE`).
- [examples/rml-hud/](examples/rml-hud/README.md) — пример HUD.
