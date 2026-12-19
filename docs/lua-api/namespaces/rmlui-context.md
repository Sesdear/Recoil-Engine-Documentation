<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# RmlUi.Context — Context:ActivateTheme — Context:Update

Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).

Страниц в группе: 8; функций на странице: 25.

Другие страницы группы: [Document:AppendToStyleSheet — Document:UpdateDocument](rmlui-document.md) · [Element:AddEventListener — Element:SetPseudoClass](rmlui-element.md) · [OnAttach — ProcessEvent](rmlui-eventlistener.md) · [ElementForm:Submit — ElementTabSet:SetTab](rmlui-forms.md) · [AddTranslationString — SetMouseCursorAlias](rmlui-global.md) · [Event:StopImmediatePropagation — SolLuaDataModel:__SetDirty](rmlui-misc.md) · [RmlUi.Vector2f.new — RmlUi.Vector2i.new](rmlui-vectors.md)

---

### `RmlUi.Context:ActivateTheme` {#fn-rmlui-context-activatetheme}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:ActivateTheme(theme_name: string, activate: boolean) -> nil
```

Activates a theme for the context.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `theme_name` | `string` | да | — |  |
| 2 | `activate` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:546](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L546)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:AddEventListener` {#fn-rmlui-context-addeventlistener}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:AddEventListener(event: string, script: RmlUi.Element, element_context: boolean, in_capture_phase: boolean) -> nil
```

Adds the inline Lua script, script, as an event listener to the context. element_context is an optional Element; if it is not None, then the script will be executed as if it was bound to that element.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `event` | `string` | да | — |  |
| 2 | `script` | `RmlUi.Element` | да | — |  |
| 3 | `element_context` | `boolean` | да | — |  |
| 4 | `in_capture_phase` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:385](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L385)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:CreateDocument` {#fn-rmlui-context-createdocument}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:CreateDocument(tag: string) -> RmlUi.Document
```

Creates a new document with the tag name of tag.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `tag` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Document` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:394](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L394)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:EnableMouseCursor` {#fn-rmlui-context-enablemousecursor}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:EnableMouseCursor(enable: boolean) -> nil
```

Enables or disables the mouse cursor for the context.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `enable` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:540](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L540)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:GetDocument` {#fn-rmlui-context-getdocument}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:GetDocument(name: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:421](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L421)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:GetElementAtPoint` {#fn-rmlui-context-getelementatpoint}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:GetElementAtPoint(point: RmlUi.Vector2f, ignore: RmlUi.Element?) -> RmlUi.Element
```

Returns the element at the point specified by point.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `point` | `RmlUi.Vector2f` | да | — |  |
| 2 | `ignore` | `RmlUi.Element?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Element` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:560](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L560)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:IsMouseInteracting` {#fn-rmlui-context-ismouseinteracting}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:IsMouseInteracting() -> boolean
```

Returns true if the mouse is currently interacting with the context, false if not.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:510](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L510)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:IsThemeActive` {#fn-rmlui-context-isthemeactive}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:IsThemeActive(theme_name: string) -> boolean
```

Returns true if the theme is active, false if not.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `theme_name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:553](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L553)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:LoadDocument` {#fn-rmlui-context-loaddocument}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:LoadDocument(document_path: string) -> RmlUi.Document
```

Attempts to load a document from the RML file found at document_path. If successful, the document will be returned with a reference count of one.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `document_path` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Document` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:405](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L405)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:OpenDataModel` {#fn-rmlui-context-opendatamodel}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:OpenDataModel(name: string, model: T, widget: table) -> RmlUi.SolLuaDataModel<T>
```

Create a new data model from a base table `model` and register to the context. The model table is copied.
Note that `widget` does not actually have to be a widget; it can be any table. This table can be accessed in widgets like `<button class="mode-button" onclick="widget:SetCamMode()">Set Dolly Mode</button>`. Also note that your data model is inaccessible in `onx` properties.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |
| 2 | `model` | `T` | да | — |  |
| 3 | `widget` | `table` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.SolLuaDataModel<T>` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:454](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L454)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:ProcessKeyDown` {#fn-rmlui-context-processkeydown}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:ProcessKeyDown(key: RmlUi.key_identifier, key_modifier_state: integer) -> boolean
```

Processes a key down event.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `key` | `RmlUi.key_identifier` | да | — |  |
| 2 | `key_modifier_state` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:516](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L516)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:ProcessKeyUp` {#fn-rmlui-context-processkeyup}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:ProcessKeyUp(key: RmlUi.key_identifier, key_modifier_state: integer) -> boolean
```

Processes a key up event.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `key` | `RmlUi.key_identifier` | да | — |  |
| 2 | `key_modifier_state` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L524)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:ProcessMouseButtonDown` {#fn-rmlui-context-processmousebuttondown}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:ProcessMouseButtonDown(button: RmlUi.MouseButton, key_modifier_state: integer) -> boolean
```

Processes a mouse button down event.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `button` | `RmlUi.MouseButton` | да | — |  |
| 2 | `key_modifier_state` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:478](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L478)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:ProcessMouseButtonUp` {#fn-rmlui-context-processmousebuttonup}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:ProcessMouseButtonUp(button: RmlUi.MouseButton, key_modifier_state: integer) -> boolean
```

Processes a mouse button up event.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `button` | `RmlUi.MouseButton` | да | — |  |
| 2 | `key_modifier_state` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:486](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L486)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:ProcessMouseLeave` {#fn-rmlui-context-processmouseleave}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:ProcessMouseLeave() -> boolean
```

Processes a mouse leave event.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:504](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L504)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:ProcessMouseMove` {#fn-rmlui-context-processmousemove}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:ProcessMouseMove(position: RmlUi.Vector2f) -> boolean
```

Processes a mouse move event.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `position` | `RmlUi.Vector2f` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:471](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L471)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:ProcessMouseWheel` {#fn-rmlui-context-processmousewheel}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:ProcessMouseWheel(delta: RmlUi.Vector2f, key_modifier_state: integer) -> boolean
```

Processes a mouse wheel event.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `delta` | `RmlUi.Vector2f` | да | — | \| number |
| 2 | `key_modifier_state` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:494](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L494)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:ProcessTextInput` {#fn-rmlui-context-processtextinput}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:ProcessTextInput(text: string) -> boolean
```

Processes a text input event.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `text` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:532](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L532)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:PullDocumentToFront` {#fn-rmlui-context-pulldocumenttofront}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:PullDocumentToFront(document: RmlUi.Document) -> nil
```

Pulls the document to the front of the context.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `document` | `RmlUi.Document` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:568](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L568)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:PushDocumentToBack` {#fn-rmlui-context-pushdocumenttoback}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:PushDocumentToBack(document: RmlUi.Document) -> nil
```

Pushes the document to the back of the context.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `document` | `RmlUi.Document` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:574](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L574)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:RemoveDataModel` {#fn-rmlui-context-removedatamodel}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:RemoveDataModel(name: string) -> nil
```

Removes a data model from the context.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:465](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L465)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:Render` {#fn-rmlui-context-render}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:Render() -> boolean
```

Renders the context.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:426](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L426)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:UnloadAllDocuments` {#fn-rmlui-context-unloadalldocuments}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:UnloadAllDocuments() -> nil
```

Closes all documents currently loaded with the context.

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:437](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L437)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:UnloadDocument` {#fn-rmlui-context-unloaddocument}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:UnloadDocument(document: RmlUi.Document) -> nil
```

Unloads a specific document within the context.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `document` | `RmlUi.Document` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:442](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L442)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Context:Update` {#fn-rmlui-context-update}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Context:Update() -> boolean
```

Updates the context.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Context.cpp:448](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L448)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
