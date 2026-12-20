<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# RmlUi.Vector2f / Vector2i — RmlUi.Vector2f.new — RmlUi.Vector2i.new

Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).

Страниц в группе: 8; функций на странице: 2.

Другие страницы группы: [Context:ActivateTheme — Context:Update](rmlui-context.md) · [Document:AppendToStyleSheet — Document:UpdateDocument](rmlui-document.md) · [Element:AddEventListener — Element:SetPseudoClass](rmlui-element.md) · [OnAttach — ProcessEvent](rmlui-eventlistener.md) · [ElementForm:Submit — ElementTabSet:SetTab](rmlui-forms.md) · [AddTranslationString — SetMouseCursorAlias](rmlui-global.md) · [Event:StopImmediatePropagation — SolLuaDataModel:__SetDirty](rmlui-misc.md)

---

### `RmlUi.Vector2f.new` {#fn-rmlui-vector2f-new}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Vector2f.new(x: number, y: number) -> RmlUi.Vector2f
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Vector2f` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = RmlUi.Vector2f.new(x, y)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Vector.cpp:95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Vector.cpp#L95)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Vector.cpp:95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Vector.cpp#L95)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `RmlUi.Vector2i.new` {#fn-rmlui-vector2i-new}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
RmlUi.Vector2i.new(x: integer, y: integer) -> RmlUi.Vector2i
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `integer` | да | — |  |
| `y` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Vector2i` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = RmlUi.Vector2i.new(x, y)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Rml/SolLua/bind/Vector.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Vector.cpp#L52)
    - **Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Vector.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Vector.cpp#L52)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
