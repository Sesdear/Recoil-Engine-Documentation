<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# RmlUi — глобальные функции — AddTranslationString — SetMouseCursorAlias

Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).

Страниц в группе: 8; функций на странице: 11.

Другие страницы группы: [Context:ActivateTheme — Context:Update](rmlui-context.md) · [Document:AppendToStyleSheet — Document:UpdateDocument](rmlui-document.md) · [Element:AddEventListener — Element:SetPseudoClass](rmlui-element.md) · [OnAttach — ProcessEvent](rmlui-eventlistener.md) · [ElementForm:Submit — ElementTabSet:SetTab](rmlui-forms.md) · [Event:StopImmediatePropagation — SolLuaDataModel:__SetDirty](rmlui-misc.md) · [RmlUi.Vector2f.new — RmlUi.Vector2i.new](rmlui-vectors.md)

---

### `RmlUi.AddTranslationString` {#fn-rmlui-addtranslationstring}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Add a translation string.

#### Сигнатура

```lua
RmlUi.AddTranslationString(key: string, translation: string) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `key` | `string` | да | — |  |
| `translation` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local success = RmlUi.AddTranslationString(key, translation)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Global.cpp:249](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L249)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:249](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L249)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ClearDocumentPathRequests` {#fn-rmlui-cleardocumentpathrequests}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Clear the list of paths requested for a document for the purpose of GetDocumentPathRequests.
Does not clear anything else related to those requests themselves.

#### Сигнатура

```lua
RmlUi.ClearDocumentPathRequests(document_path: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `document_path` | `string` | да | — | path of document |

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
RmlUi.ClearDocumentPathRequests(document_path)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Global.cpp:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L296)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L296)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.ClearTranslations` {#fn-rmlui-cleartranslations}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Clear registered translations.

#### Сигнатура

```lua
RmlUi.ClearTranslations() -> nil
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
RmlUi.ClearTranslations()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Global.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L261)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L261)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.CreateContext` {#fn-rmlui-createcontext}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Create a new context.

#### Сигнатура

```lua
RmlUi.CreateContext(name: string) -> RmlUi.Context? nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Context?` | `nil` | if failed. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = RmlUi.CreateContext(name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Global.cpp:142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L142)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L142)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.GetContext` {#fn-rmlui-getcontext}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get a context by name.

#### Сигнатура

```lua
RmlUi.GetContext(name: string) -> RmlUi.Context? nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Context?` | `nil` | if failed. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = RmlUi.GetContext(name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Global.cpp:188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L188)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L188)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.GetDocumentPathRequests` {#fn-rmlui-getdocumentpathrequests}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Retrieve the list of paths requested by the loaded RML document since the most recent RmlUi.ClearDocumentPathRequests call.

#### Сигнатура

```lua
RmlUi.GetDocumentPathRequests(document_path: string) -> string[] array
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `document_path` | `string` | да | — | path of document |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `array` | of paths requested by the document |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local array = RmlUi.GetDocumentPathRequests(document_path)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Global.cpp:309](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L309)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:309](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L309)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.LoadFontFace` {#fn-rmlui-loadfontface}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Load a font face.

#### Сигнатура

```lua
RmlUi.LoadFontFace(file_path: string, fallback: boolean?, weight: RmlUi.font_weight?, face_index: number?) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `file_path` | `string` | да | — |  |
| `fallback` | `boolean?` | нет | — |  |
| `weight` | `RmlUi.font_weight?` | нет | — |  |
| `face_index` | `number?` | нет | — | The index of the font face within a font collection. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local success = RmlUi.LoadFontFace(file_path, fallback, weight, face_index)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Global.cpp:170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L170)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L170)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.RegiserEventType` {#fn-rmlui-regisereventtype}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Register a new event type.

#### Сигнатура

```lua
RmlUi.RegiserEventType(event_type: string, interruptible: boolean?, bubbles: boolean?, default_phase: RmlUi.default_action_phase?) -> RmlUi.EventID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `event_type` | `string` | да | — |  |
| `interruptible` | `boolean?` | нет | — |  |
| `bubbles` | `boolean?` | нет | — |  |
| `default_phase` | `RmlUi.default_action_phase?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.EventID` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = RmlUi.RegiserEventType(event_type, interruptible, bubbles, default_phase)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Global.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L237)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L237)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.RemoveContext` {#fn-rmlui-removecontext}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Remove a context.

#### Сигнатура

```lua
RmlUi.RemoveContext(context: string|RmlUi.Context) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `context` | `string\|RmlUi.Context` | да | — |  |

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
RmlUi.RemoveContext(context)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Global.cpp:159](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L159)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:159](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L159)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.SetDebugContext` {#fn-rmlui-setdebugcontext}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set which context the debug inspector is meant to inspect.

#### Сигнатура

```lua
RmlUi.SetDebugContext(context: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `context` | `string` | да | — | \| RmlUi.Context |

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
RmlUi.SetDebugContext(context)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Global.cpp:279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L279)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L279)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.SetMouseCursorAlias` {#fn-rmlui-setmousecursoralias}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Converts the css names for cursors to the Recoil Engine names for cursors like `RmlUi.SetMouseCursorAlias("pointer", 'Move')`.
Web devs tend to want to use specific words for pointer types.

#### Сигнатура

```lua
RmlUi.SetMouseCursorAlias(rml_name: string, recoil_name: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `rml_name` | `string` | да | — | name used in rml script |
| `recoil_name` | `string` | да | — | name used in recoil |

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
RmlUi.SetMouseCursorAlias(rml_name, recoil_name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Global.cpp:269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L269)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Global.cpp:269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L269)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
