<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# RmlUi.Element — Element:AddEventListener — Element:SetPseudoClass

Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).

Страниц в группе: 8; функций на странице: 34.

Другие страницы группы: [Context:ActivateTheme — Context:Update](rmlui-context.md) · [Document:AppendToStyleSheet — Document:UpdateDocument](rmlui-document.md) · [OnAttach — ProcessEvent](rmlui-eventlistener.md) · [ElementForm:Submit — ElementTabSet:SetTab](rmlui-forms.md) · [AddTranslationString — SetMouseCursorAlias](rmlui-global.md) · [Event:StopImmediatePropagation — SolLuaDataModel:__SetDirty](rmlui-misc.md) · [RmlUi.Vector2f.new — RmlUi.Vector2i.new](rmlui-vectors.md)

---

### `RmlUi.Element:AddEventListener` {#fn-rmlui-element-addeventlistener}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:AddEventListener(event: string, listener: function|string, in_capture_phase: boolean) -> nil
```

Adds an event listener to the element.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `event` | `string` | да | — |  |
| 2 | `listener` | `function\|string` | да | — |  |
| 3 | `in_capture_phase` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:265](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L265)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:AppendChild` {#fn-rmlui-element-appendchild}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:AppendChild(element: RmlUi.ElementPtr) -> RmlUi.ElementPtr
```

Appends element as a child to this element.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `element` | `RmlUi.ElementPtr` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L278)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:ArePseudoCLassesSet` {#fn-rmlui-element-arepseudoclassesset}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:ArePseudoCLassesSet(class_names: string[]) -> boolean
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `class_names` | `string[]` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:462](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L462)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:Blur` {#fn-rmlui-element-blur}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:Blur() -> nil
```

Removes input focus from this element.

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:287](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L287)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:Click` {#fn-rmlui-element-click}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:Click() -> nil
```

Fakes a click on this element.

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:292](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L292)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:Clone` {#fn-rmlui-element-clone}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:Clone() -> RmlUi.ElementPtr
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:441](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L441)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:Closest` {#fn-rmlui-element-closest}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:Closest() -> RmlUi.Element?
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Element?` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:446](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L446)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:DispatchEvent` {#fn-rmlui-element-dispatchevent}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:DispatchEvent(event: string, parameters: table, interruptible: string) -> boolean
```

Dispatches an event to this element.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `event` | `string` | да | — |  |
| 2 | `parameters` | `table` | да | — |  |
| 3 | `interruptible` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:297](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L297)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:Focus` {#fn-rmlui-element-focus}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:Focus() -> nil
```

Gives input focus to this element.

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L306)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:GetActivePseudoCLasses` {#fn-rmlui-element-getactivepseudoclasses}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:GetActivePseudoCLasses() -> string[]
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:468](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L468)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:GetAttribute` {#fn-rmlui-element-getattribute}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:GetAttribute(name: string) -> string?
```

Returns the value of the attribute named name. If no such attribute exists, the empty string will be returned.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L314)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:GetChild` {#fn-rmlui-element-getchild}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:GetChild(index: integer) -> RmlUi.Element?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `index` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Element?` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:507](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L507)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:GetElementById` {#fn-rmlui-element-getelementbyid}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:GetElementById(id: string) -> RmlUi.Element?
```

Returns the descendant element with an id of id.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `id` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Element?` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:321](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L321)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:GetElementsByClassName` {#fn-rmlui-element-getelementsbyclassname}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:GetElementsByClassName(class_name: string) -> RmlUi.Element[]
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `class_name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Element[]` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:435](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L435)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:GetElementsByTagName` {#fn-rmlui-element-getelementsbytagname}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:GetElementsByTagName(tag_name: string) -> RmlUi.ElementPtr[]
```

Returns a list of all descendant elements with the tag of tag_name.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `tag_name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr[]` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:328](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L328)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:GetValue` {#fn-rmlui-element-getvalue}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:GetValue() -> number |
```

Get the value of this element.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `\|` | string \| "" value Returns number if it has the tag "input", a string if it has the tag "textarea", else an empty string. |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:494](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L494)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:HasAttribute` {#fn-rmlui-element-hasattribute}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:HasAttribute(name: string) -> boolean
```

Returns True if the element has a value for the attribute named name, False if not.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:356](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L356)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:HasChildNodes` {#fn-rmlui-element-haschildnodes}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:HasChildNodes() -> boolean
```

Returns True if the element has at least one child node, false if not.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:363](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L363)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:InsertBefore` {#fn-rmlui-element-insertbefore}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:InsertBefore(element: RmlUi.ElementPtr, adjacent_element: RmlUi.Element) -> RmlUi.Element?
```

Inserts the element element as a child of this element, directly before adjacent_element in the list of children.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `element` | `RmlUi.ElementPtr` | да | — |  |
| 2 | `adjacent_element` | `RmlUi.Element` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Element?` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:369](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L369)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:IsClassSet` {#fn-rmlui-element-isclassset}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:IsClassSet(name: string) -> boolean
```

Returns true if the class name is set on the element, false if not.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:379](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L379)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:IsPointWithinElement` {#fn-rmlui-element-ispointwithinelement}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:IsPointWithinElement(point: RmlUi.Vector2f) -> boolean
```

Is a screen-space point within this element?

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `point` | `RmlUi.Vector2f` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L473)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:IsPseudoClassSet` {#fn-rmlui-element-ispseudoclassset}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:IsPseudoClassSet(class_name: string) -> boolean
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `class_name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:456](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L456)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:IsVisible` {#fn-rmlui-element-isvisible}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:IsVisible() -> boolean
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L485)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:Matches` {#fn-rmlui-element-matches}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:Matches(selectors: string) -> boolean
```

Checks if the current element matches the given RCSS selector(s).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `selectors` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:349](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L349)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:ProcessDefaultAction` {#fn-rmlui-element-processdefaultaction}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:ProcessDefaultAction(event: RmlUi.Event) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `event` | `RmlUi.Event` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:480](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L480)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:QuerySelector` {#fn-rmlui-element-queryselector}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:QuerySelector(query: string) -> RmlUi.ElementPtr?
```

JQuery-like element selector

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `query` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr?` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:335](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L335)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:QuerySelectorAll` {#fn-rmlui-element-queryselectorall}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:QuerySelectorAll(selectors: string) -> RmlUi.ElementPtr[]
```

JQuery-like element selector

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `selectors` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr[]` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:342](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L342)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:RemoveAttribute` {#fn-rmlui-element-removeattribute}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:RemoveAttribute(name: string) -> nil
```

Removes the attribute named name from the element.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L386)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:RemoveChild` {#fn-rmlui-element-removechild}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:RemoveChild(element: RmlUi.Element) -> boolean
```

Removes the child element element from this element.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `element` | `RmlUi.Element` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:392](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L392)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:ReplaceChild` {#fn-rmlui-element-replacechild}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:ReplaceChild(inserted_element: RmlUi.ElementPtr, replaced_element: RmlUi.Element) -> boolean
```

Replaces the child element replaced_element with inserted_element in this element's list of children. If replaced_element is not a child of this element, inserted_element will be appended onto the list instead.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `inserted_element` | `RmlUi.ElementPtr` | да | — |  |
| 2 | `replaced_element` | `RmlUi.Element` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:399](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L399)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:ScrollIntoView` {#fn-rmlui-element-scrollintoview}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:ScrollIntoView(align_with_top: boolean) -> nil
```

Scrolls this element into view if its ancestors have hidden overflow.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `align_with_top` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L409)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:SetAttribute` {#fn-rmlui-element-setattribute}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:SetAttribute(name: string, value: string) -> nil
```

Sets the value of the attribute named name to value.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |
| 2 | `value` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:420](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L420)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:SetClass` {#fn-rmlui-element-setclass}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:SetClass(name: string, value: boolean) -> nil
```

Sets (if value is true) or clears (if value is false) the class name on the element.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |
| 2 | `value` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L427)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Element:SetPseudoClass` {#fn-rmlui-element-setpseudoclass}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Element:SetPseudoClass(class_name: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `class_name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Element.cpp:451](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L451)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
