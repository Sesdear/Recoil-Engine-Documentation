<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# RmlUi — формы и элементы — ElementForm:Submit — ElementTabSet:SetTab

Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).

Страниц в группе: 8; функций на странице: 13.

Другие страницы группы: [Context:ActivateTheme — Context:Update](rmlui-context.md) · [Document:AppendToStyleSheet — Document:UpdateDocument](rmlui-document.md) · [Element:AddEventListener — Element:SetPseudoClass](rmlui-element.md) · [OnAttach — ProcessEvent](rmlui-eventlistener.md) · [AddTranslationString — SetMouseCursorAlias](rmlui-global.md) · [Event:StopImmediatePropagation — SolLuaDataModel:__SetDirty](rmlui-misc.md) · [RmlUi.Vector2f.new — RmlUi.Vector2i.new](rmlui-vectors.md)

---

### `RmlUi.ElementForm:Submit` {#fn-rmlui-elementform-submit}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.ElementForm:Submit(name: string?, value: string?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string?` | нет | — |  |
| `value` | `string?` | нет | — |  |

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
-- object — экземпляр объекта RmlUi.ElementForm (получите его в своём коде).
object:Submit(name, value)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L166)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementFormControlInput:GetSelection` {#fn-rmlui-elementformcontrolinput-getselection}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.ElementFormControlInput:GetSelection() -> any selection_start
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `any` | `selection_start` | The first character selected; selection_end The first character *after* the selection; selected_text The selected text. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.ElementFormControlInput (получите его в своём коде).
local selection_start = object:GetSelection()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L217)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementFormControlInput:Select` {#fn-rmlui-elementformcontrolinput-select}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.ElementFormControlInput:Select() -> nil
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
-- object — экземпляр объекта RmlUi.ElementFormControlInput (получите его в своём коде).
object:Select()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L205)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementFormControlInput:SetSelection` {#fn-rmlui-elementformcontrolinput-setselection}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.ElementFormControlInput:SetSelection(selection_start: integer, selection_end: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `selection_start` | `integer` | да | — | The first character to be selected. |
| `selection_end` | `integer` | да | — | The first character *after* the selection. |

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
-- object — экземпляр объекта RmlUi.ElementFormControlInput (получите его в своём коде).
object:SetSelection(selection_start, selection_end)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L210)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementFormControlSelect:Add` {#fn-rmlui-elementformcontrolselect-add}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.ElementFormControlSelect:Add(element: RmlUi.Element, before: integer?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `element` | `RmlUi.Element` | да | — |  |
| `before` | `integer?` | нет | — |  |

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
-- object — экземпляр объекта RmlUi.ElementFormControlSelect (получите его в своём коде).
object:Add(element, before)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L263)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementFormControlSelect:Remove` {#fn-rmlui-elementformcontrolselect-remove}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.ElementFormControlSelect:Remove(index: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `index` | `integer` | да | — |  |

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
-- object — экземпляр объекта RmlUi.ElementFormControlSelect (получите его в своём коде).
object:Remove(index)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:273](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L273)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementFormControlSelect:RemoveAll` {#fn-rmlui-elementformcontrolselect-removeall}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.ElementFormControlSelect:RemoveAll() -> nil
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
-- object — экземпляр объекта RmlUi.ElementFormControlSelect (получите его в своём коде).
object:RemoveAll()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L278)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementFormControlTextArea:GetSelection` {#fn-rmlui-elementformcontroltextarea-getselection}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.ElementFormControlTextArea:GetSelection() -> any selection_start
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `any` | `selection_start` | The first character selected; selection_end The first character *after* the selection; selected_text The selected text. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта RmlUi.ElementFormControlTextArea (получите его в своём коде).
local selection_start = object:GetSelection()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:313](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L313)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementFormControlTextArea:Select` {#fn-rmlui-elementformcontroltextarea-select}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.ElementFormControlTextArea:Select() -> nil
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
-- object — экземпляр объекта RmlUi.ElementFormControlTextArea (получите его в своём коде).
object:Select()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:301](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L301)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementFormControlTextArea:SetSelection` {#fn-rmlui-elementformcontroltextarea-setselection}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.ElementFormControlTextArea:SetSelection(selection_start: integer, selection_end: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `selection_start` | `integer` | да | — | The first character to be selected. |
| `selection_end` | `integer` | да | — | The first character *after* the selection. |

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
-- object — экземпляр объекта RmlUi.ElementFormControlTextArea (получите его в своём коде).
object:SetSelection(selection_start, selection_end)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementForm.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementForm.cpp#L306)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementTabSet:RemoveTab` {#fn-rmlui-elementtabset-removetab}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.ElementTabSet:RemoveTab(index: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `index` | `integer` | да | — |  |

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
-- object — экземпляр объекта RmlUi.ElementTabSet (получите его в своём коде).
object:RemoveTab(index)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementDerived.cpp:78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementDerived.cpp#L78)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementTabSet:SetPanel` {#fn-rmlui-elementtabset-setpanel}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Sets the contents of a panel to the RML content rml. If index is out-of-bounds, a new panel will be added at the end.

#### Сигнатура

```lua
RmlUi.ElementTabSet:SetPanel(index: integer, rml: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `index` | `integer` | да | — |  |
| `rml` | `string` | да | — |  |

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
-- object — экземпляр объекта RmlUi.ElementTabSet (получите его в своём коде).
object:SetPanel(index, rml)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementDerived.cpp:63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementDerived.cpp#L63)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ElementTabSet:SetTab` {#fn-rmlui-elementtabset-settab}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Sets the contents of a tab to the RML content rml. If index is out-of-bounds, a new tab will be added at the end.

#### Сигнатура

```lua
RmlUi.ElementTabSet:SetTab(index: integer, rml: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `index` | `integer` | да | — |  |
| `rml` | `string` | да | — |  |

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
-- object — экземпляр объекта RmlUi.ElementTabSet (получите его в своём коде).
object:SetTab(index, rml)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/ElementDerived.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/ElementDerived.cpp#L70)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
