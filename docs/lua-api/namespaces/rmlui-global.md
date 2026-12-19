<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# RmlUi — глобальные функции — AddTranslationString — SetMouseCursorAlias

Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).

Страниц в группе: 8; функций на странице: 11.

Другие страницы группы: [Context:ActivateTheme — Context:Update](rmlui-context.md) · [Document:AppendToStyleSheet — Document:UpdateDocument](rmlui-document.md) · [Element:AddEventListener — Element:SetPseudoClass](rmlui-element.md) · [OnAttach — ProcessEvent](rmlui-eventlistener.md) · [ElementForm:Submit — ElementTabSet:SetTab](rmlui-forms.md) · [Event:StopImmediatePropagation — SolLuaDataModel:__SetDirty](rmlui-misc.md) · [RmlUi.Vector2f.new — RmlUi.Vector2i.new](rmlui-vectors.md)

---

### `RmlUi.AddTranslationString` {#fn-rmlui-addtranslationstring}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.AddTranslationString(key: string, translation: string) -> boolean success
```

Add a translation string.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `key` | `string` | да | — |  |
| 2 | `translation` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Global.cpp:249](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L249)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:249](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L249)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ClearDocumentPathRequests` {#fn-rmlui-cleardocumentpathrequests}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.ClearDocumentPathRequests(document_path: string) -> nil
```

Clear the list of paths requested for a document for the purpose of GetDocumentPathRequests.
Does not clear anything else related to those requests themselves.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `document_path` | `string` | да | — | path of document |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Global.cpp:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L296)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L296)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ClearTranslations` {#fn-rmlui-cleartranslations}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.ClearTranslations() -> nil
```

Clear registered translations.

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Global.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L261)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L261)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.CreateContext` {#fn-rmlui-createcontext}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.CreateContext(name: string) -> RmlUi.Context? nil
```

Create a new context.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Context?` | `nil` | if failed. |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Global.cpp:142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L142)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L142)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.GetContext` {#fn-rmlui-getcontext}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.GetContext(name: string) -> RmlUi.Context? nil
```

Get a context by name.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Context?` | `nil` | if failed. |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Global.cpp:188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L188)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L188)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.GetDocumentPathRequests` {#fn-rmlui-getdocumentpathrequests}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.GetDocumentPathRequests(document_path: string) -> string[] array
```

Retrieve the list of paths requested by the loaded RML document since the most recent RmlUi.ClearDocumentPathRequests call.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `document_path` | `string` | да | — | path of document |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `array` | of paths requested by the document |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Global.cpp:309](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L309)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:309](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L309)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.LoadFontFace` {#fn-rmlui-loadfontface}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.LoadFontFace(file_path: string, fallback: boolean?, weight: RmlUi.font_weight?, face_index: number?) -> boolean success
```

Load a font face.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `file_path` | `string` | да | — |  |
| 2 | `fallback` | `boolean?` | нет | — |  |
| 3 | `weight` | `RmlUi.font_weight?` | нет | — |  |
| 4 | `face_index` | `number?` | нет | — | The index of the font face within a font collection. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Global.cpp:170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L170)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L170)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.RegiserEventType` {#fn-rmlui-regisereventtype}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.RegiserEventType(event_type: string, interruptible: boolean?, bubbles: boolean?, default_phase: RmlUi.default_action_phase?) -> RmlUi.EventID
```

Register a new event type.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `event_type` | `string` | да | — |  |
| 2 | `interruptible` | `boolean?` | нет | — |  |
| 3 | `bubbles` | `boolean?` | нет | — |  |
| 4 | `default_phase` | `RmlUi.default_action_phase?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.EventID` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Global.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L237)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L237)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.RemoveContext` {#fn-rmlui-removecontext}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.RemoveContext(context: string|RmlUi.Context) -> nil
```

Remove a context.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `context` | `string\|RmlUi.Context` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Global.cpp:159](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L159)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:159](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L159)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.SetDebugContext` {#fn-rmlui-setdebugcontext}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.SetDebugContext(context: string) -> nil
```

Set which context the debug inspector is meant to inspect.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `context` | `string` | да | — | \| RmlUi.Context |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Global.cpp:279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L279)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L279)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.SetMouseCursorAlias` {#fn-rmlui-setmousecursoralias}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.SetMouseCursorAlias(rml_name: string, recoil_name: string) -> nil
```

Converts the css names for cursors to the Recoil Engine names for cursors like `RmlUi.SetMouseCursorAlias("pointer", 'Move')`.
Web devs tend to want to use specific words for pointer types.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `rml_name` | `string` | да | — | name used in rml script |
| 2 | `recoil_name` | `string` | да | — | name used in recoil |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Global.cpp:269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L269)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L269)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
