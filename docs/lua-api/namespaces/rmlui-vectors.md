<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# RmlUi.Vector2f / Vector2i — RmlUi.Vector2f.new — RmlUi.Vector2i.new

Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).

Страниц в группе: 8; функций на странице: 2.

Другие страницы группы: [Context:ActivateTheme — Context:Update](rmlui-context.md) · [Document:AppendToStyleSheet — Document:UpdateDocument](rmlui-document.md) · [Element:AddEventListener — Element:SetPseudoClass](rmlui-element.md) · [OnAttach — ProcessEvent](rmlui-eventlistener.md) · [ElementForm:Submit — ElementTabSet:SetTab](rmlui-forms.md) · [AddTranslationString — SetMouseCursorAlias](rmlui-global.md) · [Event:StopImmediatePropagation — SolLuaDataModel:__SetDirty](rmlui-misc.md)

---

### `RmlUi.Vector2f.new` {#fn-rmlui-vector2f-new}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.Vector2f.new(x: number, y: number) -> RmlUi.Vector2f
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Vector2f` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Vector.cpp:95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Vector.cpp#L95)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Vector.cpp:95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Vector.cpp#L95)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Vector2i.new` {#fn-rmlui-vector2i-new}

**call-out** · **VERIFIED_SOURCE**

```lua
RmlUi.Vector2i.new(x: integer, y: integer) -> RmlUi.Vector2i
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `integer` | да | — |  |
| 2 | `y` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RmlUi.Vector2i` | — |  |

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Vector.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Vector.cpp#L52)

**Регистрация в C++:** `sol2 binding` — [rts/Rml/SolLua/bind/Vector.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Vector.cpp#L52)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
