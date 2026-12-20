<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# RmlUi.Element — Element:AddEventListener — Element:SetPseudoClass

Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).

Страниц в группе: 8; функций на странице: 34.

Другие страницы группы: [Context:ActivateTheme — Context:Update](rmlui-context.md) · [Document:AppendToStyleSheet — Document:UpdateDocument](rmlui-document.md) · [OnAttach — ProcessEvent](rmlui-eventlistener.md) · [ElementForm:Submit — ElementTabSet:SetTab](rmlui-forms.md) · [AddTranslationString — SetMouseCursorAlias](rmlui-global.md) · [Event:StopImmediatePropagation — SolLuaDataModel:__SetDirty](rmlui-misc.md) · [RmlUi.Vector2f.new — RmlUi.Vector2i.new](rmlui-vectors.md)

---

### `RmlUi.Element:AddEventListener` {#fn-rmlui-element-addeventlistener}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Adds an event listener to the element.

#### Сигнатура

```lua
RmlUi.Element:AddEventListener(event: string, listener: function|string, in_capture_phase: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `event` | `string` | да | — |  |
| `listener` | `function\|string` | да | — |  |
| `in_capture_phase` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
object:AddEventListener(event, listener, in_capture_phase)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:265](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L265)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:AppendChild` {#fn-rmlui-element-appendchild}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Appends element as a child to this element.

#### Сигнатура

```lua
RmlUi.Element:AppendChild(element: RmlUi.ElementPtr) -> RmlUi.ElementPtr
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `element` | `RmlUi.ElementPtr` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:AppendChild(element)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L278)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:ArePseudoCLassesSet` {#fn-rmlui-element-arepseudoclassesset}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Element:ArePseudoCLassesSet(class_names: string[]) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `class_names` | `string[]` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:ArePseudoCLassesSet(class_names)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:462](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L462)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:Blur` {#fn-rmlui-element-blur}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Removes input focus from this element.

#### Сигнатура

```lua
RmlUi.Element:Blur() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
object:Blur()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:287](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L287)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:Click` {#fn-rmlui-element-click}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Fakes a click on this element.

#### Сигнатура

```lua
RmlUi.Element:Click() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
object:Click()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:292](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L292)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:Clone` {#fn-rmlui-element-clone}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Element:Clone() -> RmlUi.ElementPtr
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:Clone()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:441](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L441)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:Closest` {#fn-rmlui-element-closest}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Element:Closest() -> RmlUi.Element?
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Element?` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:Closest()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:446](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L446)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:DispatchEvent` {#fn-rmlui-element-dispatchevent}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Dispatches an event to this element.

#### Сигнатура

```lua
RmlUi.Element:DispatchEvent(event: string, parameters: table, interruptible: string) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `event` | `string` | да | — |  |
| `parameters` | `table` | да | — |  |
| `interruptible` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:DispatchEvent(event, parameters, interruptible)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:297](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L297)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:Focus` {#fn-rmlui-element-focus}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Gives input focus to this element.

#### Сигнатура

```lua
RmlUi.Element:Focus() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
object:Focus()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L306)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:GetActivePseudoCLasses` {#fn-rmlui-element-getactivepseudoclasses}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Element:GetActivePseudoCLasses() -> string[]
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:GetActivePseudoCLasses()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:468](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L468)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:GetAttribute` {#fn-rmlui-element-getattribute}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Returns the value of the attribute named name. If no such attribute exists, the empty string will be returned.

#### Сигнатура

```lua
RmlUi.Element:GetAttribute(name: string) -> string?
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string?` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:GetAttribute(name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L314)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:GetChild` {#fn-rmlui-element-getchild}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Element:GetChild(index: integer) -> RmlUi.Element?
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `index` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Element?` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:GetChild(index)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:507](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L507)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:GetElementById` {#fn-rmlui-element-getelementbyid}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Returns the descendant element with an id of id.

#### Сигнатура

```lua
RmlUi.Element:GetElementById(id: string) -> RmlUi.Element?
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `id` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Element?` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:GetElementById(id)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:321](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L321)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:GetElementsByClassName` {#fn-rmlui-element-getelementsbyclassname}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Element:GetElementsByClassName(class_name: string) -> RmlUi.Element[]
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `class_name` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Element[]` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:GetElementsByClassName(class_name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:435](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L435)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:GetElementsByTagName` {#fn-rmlui-element-getelementsbytagname}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Returns a list of all descendant elements with the tag of tag_name.

#### Сигнатура

```lua
RmlUi.Element:GetElementsByTagName(tag_name: string) -> RmlUi.ElementPtr[]
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `tag_name` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr[]` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:GetElementsByTagName(tag_name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:328](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L328)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:GetValue` {#fn-rmlui-element-getvalue}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Get the value of this element.

#### Сигнатура

```lua
RmlUi.Element:GetValue() -> number |
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `\|` | string \| "" value Returns number if it has the tag "input", a string if it has the tag "textarea", else an empty string. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:GetValue()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:494](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L494)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:HasAttribute` {#fn-rmlui-element-hasattribute}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Returns True if the element has a value for the attribute named name, False if not.

#### Сигнатура

```lua
RmlUi.Element:HasAttribute(name: string) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:HasAttribute(name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:356](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L356)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:HasChildNodes` {#fn-rmlui-element-haschildnodes}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Returns True if the element has at least one child node, false if not.

#### Сигнатура

```lua
RmlUi.Element:HasChildNodes() -> boolean
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:HasChildNodes()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:363](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L363)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:InsertBefore` {#fn-rmlui-element-insertbefore}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Inserts the element element as a child of this element, directly before adjacent_element in the list of children.

#### Сигнатура

```lua
RmlUi.Element:InsertBefore(element: RmlUi.ElementPtr, adjacent_element: RmlUi.Element) -> RmlUi.Element?
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `element` | `RmlUi.ElementPtr` | да | — |  |
| `adjacent_element` | `RmlUi.Element` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Element?` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:InsertBefore(element, adjacent_element)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:369](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L369)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:IsClassSet` {#fn-rmlui-element-isclassset}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Returns true if the class name is set on the element, false if not.

#### Сигнатура

```lua
RmlUi.Element:IsClassSet(name: string) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:IsClassSet(name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:379](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L379)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:IsPointWithinElement` {#fn-rmlui-element-ispointwithinelement}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Is a screen-space point within this element?

#### Сигнатура

```lua
RmlUi.Element:IsPointWithinElement(point: RmlUi.Vector2f) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `point` | `RmlUi.Vector2f` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:IsPointWithinElement(point)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L473)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:IsPseudoClassSet` {#fn-rmlui-element-ispseudoclassset}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Element:IsPseudoClassSet(class_name: string) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `class_name` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:IsPseudoClassSet(class_name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:456](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L456)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:IsVisible` {#fn-rmlui-element-isvisible}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Element:IsVisible() -> boolean
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:IsVisible()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L485)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:Matches` {#fn-rmlui-element-matches}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Checks if the current element matches the given RCSS selector(s).

#### Сигнатура

```lua
RmlUi.Element:Matches(selectors: string) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `selectors` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:Matches(selectors)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:349](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L349)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:ProcessDefaultAction` {#fn-rmlui-element-processdefaultaction}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Element:ProcessDefaultAction(event: RmlUi.Event) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `event` | `RmlUi.Event` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
object:ProcessDefaultAction(event)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:480](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L480)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:QuerySelector` {#fn-rmlui-element-queryselector}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

JQuery-like element selector

#### Сигнатура

```lua
RmlUi.Element:QuerySelector(query: string) -> RmlUi.ElementPtr?
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `query` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr?` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:QuerySelector(query)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:335](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L335)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:QuerySelectorAll` {#fn-rmlui-element-queryselectorall}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

JQuery-like element selector

#### Сигнатура

```lua
RmlUi.Element:QuerySelectorAll(selectors: string) -> RmlUi.ElementPtr[]
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `selectors` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.ElementPtr[]` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:QuerySelectorAll(selectors)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:342](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L342)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:RemoveAttribute` {#fn-rmlui-element-removeattribute}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Removes the attribute named name from the element.

#### Сигнатура

```lua
RmlUi.Element:RemoveAttribute(name: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
object:RemoveAttribute(name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L386)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:RemoveChild` {#fn-rmlui-element-removechild}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Removes the child element element from this element.

#### Сигнатура

```lua
RmlUi.Element:RemoveChild(element: RmlUi.Element) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `element` | `RmlUi.Element` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:RemoveChild(element)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:392](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L392)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:ReplaceChild` {#fn-rmlui-element-replacechild}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Replaces the child element replaced_element with inserted_element in this element's list of children. If replaced_element is not a child of this element, inserted_element will be appended onto the list instead.

#### Сигнатура

```lua
RmlUi.Element:ReplaceChild(inserted_element: RmlUi.ElementPtr, replaced_element: RmlUi.Element) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `inserted_element` | `RmlUi.ElementPtr` | да | — |  |
| `replaced_element` | `RmlUi.Element` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
local result1 = object:ReplaceChild(inserted_element, replaced_element)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:399](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L399)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:ScrollIntoView` {#fn-rmlui-element-scrollintoview}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Scrolls this element into view if its ancestors have hidden overflow.

#### Сигнатура

```lua
RmlUi.Element:ScrollIntoView(align_with_top: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `align_with_top` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
object:ScrollIntoView(align_with_top)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L409)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:SetAttribute` {#fn-rmlui-element-setattribute}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Sets the value of the attribute named name to value.

#### Сигнатура

```lua
RmlUi.Element:SetAttribute(name: string, value: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |
| `value` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
object:SetAttribute(name, value)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:420](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L420)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:SetClass` {#fn-rmlui-element-setclass}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Sets (if value is true) or clears (if value is false) the class name on the element.

#### Сигнатура

```lua
RmlUi.Element:SetClass(name: string, value: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |
| `value` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
object:SetClass(name, value)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L427)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Element:SetPseudoClass` {#fn-rmlui-element-setpseudoclass}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Element:SetPseudoClass(class_name: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `class_name` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.Element (получите его в своём коде).
object:SetPseudoClass(class_name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Element.cpp:451](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Element.cpp#L451)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
