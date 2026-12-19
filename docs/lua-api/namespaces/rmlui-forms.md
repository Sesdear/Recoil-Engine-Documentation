<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# RmlUi — формы и элементы — ElementForm:Submit — ElementTabSet:SetTab

Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).

Страниц в группе: 8; функций на странице: 13.

Другие страницы группы: [Context:ActivateTheme — Context:Update](rmlui-context.md) · [Document:AppendToStyleSheet — Document:UpdateDocument](rmlui-document.md) · [Element:AddEventListener — Element:SetPseudoClass](rmlui-element.md) · [OnAttach — ProcessEvent](rmlui-eventlistener.md) · [AddTranslationString — SetMouseCursorAlias](rmlui-global.md) · [Event:StopImmediatePropagation — SolLuaDataModel:__SetDirty](rmlui-misc.md) · [RmlUi.Vector2f.new — RmlUi.Vector2i.new](rmlui-vectors.md)

---

### `RmlUi.ElementForm:Submit` {#fn-rmlui-elementform-submit}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementForm:Submit(name: string?, value: string?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string?` | нет | — |  |
| 2 | `value` | `string?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L166)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementFormControlInput:GetSelection` {#fn-rmlui-elementformcontrolinput-getselection}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementFormControlInput:GetSelection() -> any selection_start
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `any` | `selection_start` | The first character selected; selection_end The first character *after* the selection; selected_text The selected text. |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L217)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementFormControlInput:Select` {#fn-rmlui-elementformcontrolinput-select}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementFormControlInput:Select() -> nil
```

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L205)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementFormControlInput:SetSelection` {#fn-rmlui-elementformcontrolinput-setselection}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementFormControlInput:SetSelection(selection_start: integer, selection_end: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `selection_start` | `integer` | да | — | The first character to be selected. |
| 2 | `selection_end` | `integer` | да | — | The first character *after* the selection. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L210)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementFormControlSelect:Add` {#fn-rmlui-elementformcontrolselect-add}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementFormControlSelect:Add(element: RmlUi.Element, before: integer?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `element` | `RmlUi.Element` | да | — |  |
| 2 | `before` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L263)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementFormControlSelect:Remove` {#fn-rmlui-elementformcontrolselect-remove}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementFormControlSelect:Remove(index: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `index` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:273](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L273)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementFormControlSelect:RemoveAll` {#fn-rmlui-elementformcontrolselect-removeall}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementFormControlSelect:RemoveAll() -> nil
```

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L278)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementFormControlTextArea:GetSelection` {#fn-rmlui-elementformcontroltextarea-getselection}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementFormControlTextArea:GetSelection() -> any selection_start
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `any` | `selection_start` | The first character selected; selection_end The first character *after* the selection; selected_text The selected text. |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:313](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L313)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementFormControlTextArea:Select` {#fn-rmlui-elementformcontroltextarea-select}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementFormControlTextArea:Select() -> nil
```

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:301](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L301)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementFormControlTextArea:SetSelection` {#fn-rmlui-elementformcontroltextarea-setselection}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementFormControlTextArea:SetSelection(selection_start: integer, selection_end: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `selection_start` | `integer` | да | — | The first character to be selected. |
| 2 | `selection_end` | `integer` | да | — | The first character *after* the selection. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L306)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementTabSet:RemoveTab` {#fn-rmlui-elementtabset-removetab}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementTabSet:RemoveTab(index: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `index` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementDerived.cpp:78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementDerived.cpp#L78)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementTabSet:SetPanel` {#fn-rmlui-elementtabset-setpanel}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementTabSet:SetPanel(index: integer, rml: string) -> nil
```

Sets the contents of a panel to the RML content rml. If index is out-of-bounds, a new panel will be added at the end.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `index` | `integer` | да | — |  |
| 2 | `rml` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementDerived.cpp:63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementDerived.cpp#L63)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.ElementTabSet:SetTab` {#fn-rmlui-elementtabset-settab}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.ElementTabSet:SetTab(index: integer, rml: string) -> nil
```

Sets the contents of a tab to the RML content rml. If index is out-of-bounds, a new tab will be added at the end.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `index` | `integer` | да | — |  |
| 2 | `rml` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/ElementDerived.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementDerived.cpp#L70)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
