<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# RmlUi.Document — Document:AppendToStyleSheet — Document:UpdateDocument

Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).

Страниц в группе: 8; функций на странице: 12.

Другие страницы группы: [Context:ActivateTheme — Context:Update](rmlui-context.md) · [Element:AddEventListener — Element:SetPseudoClass](rmlui-element.md) · [OnAttach — ProcessEvent](rmlui-eventlistener.md) · [ElementForm:Submit — ElementTabSet:SetTab](rmlui-forms.md) · [AddTranslationString — SetMouseCursorAlias](rmlui-global.md) · [Event:StopImmediatePropagation — SolLuaDataModel:__SetDirty](rmlui-misc.md) · [RmlUi.Vector2f.new — RmlUi.Vector2i.new](rmlui-vectors.md)

---

### `RmlUi.Document:AppendToStyleSheet` {#fn-rmlui-document-appendtostylesheet}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:AppendToStyleSheet(content: string) -> nil
```

Append text to style sheet.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `content` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:208](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L208)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Document:Close` {#fn-rmlui-document-close}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:Close() -> nil
```

Hides and closes the document, destroying its contents.

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:163](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L163)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Document:CreateElement` {#fn-rmlui-document-createelement}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:CreateElement(tag_name: string) -> RmlUi.ElementPtr
```

Instances an element with a tag of tag_name.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `tag_name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:168](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L168)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Document:CreateTextNode` {#fn-rmlui-document-createtextnode}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:CreateTextNode(text: string) -> RmlUi.ElementPtr
```

Instances a text element containing the string text.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `text` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L175)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Document:Hide` {#fn-rmlui-document-hide}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:Hide() -> nil
```

Hides the document.

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L158)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Document:LoadExternalScript` {#fn-rmlui-document-loadexternalscript}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:LoadExternalScript(source_path: string) -> nil
```

Load an external script.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `source_path` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:197](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L197)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Document:LoadInlineScript` {#fn-rmlui-document-loadinlinescript}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:LoadInlineScript(content: string, source: string?, source_line: integer?) -> nil
```

Load scripts as if it were in the script tag.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `content` | `string` | да | — |  |
| 2 | `source` | `string?` | нет | — |  |
| 3 | `source_line` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:189](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L189)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Document:PullToFront` {#fn-rmlui-document-pulltofront}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:PullToFront() -> nil
```

Pulls the document in front of other documents within its context with a similar z-index.

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L141)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Document:PushToBack` {#fn-rmlui-document-pushtoback}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:PushToBack() -> nil
```

Pushes the document behind other documents within its context with a similar z-index.

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L146)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Document:ReloadStyleSheet` {#fn-rmlui-document-reloadstylesheet}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:ReloadStyleSheet(load: boolean?) -> nil
```

Reload the active style sheet.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `load` | `boolean?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:183](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L183)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Document:Show` {#fn-rmlui-document-show}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:Show(modal: RmlUi.RmlModalFlag?, focus: RmlUi.RmlFocusFlag?) -> nil
```

Shows the document.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `modal` | `RmlUi.RmlModalFlag?` | нет | — | Defaults to Focus |
| 2 | `focus` | `RmlUi.RmlFocusFlag?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:151](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L151)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Document:UpdateDocument` {#fn-rmlui-document-updatedocument}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Document:UpdateDocument() -> nil
```

Update the Document.

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Document.cpp:203](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L203)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
