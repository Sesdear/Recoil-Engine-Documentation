<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# RmlUi — прочие классы — Event:StopImmediatePropagation — SolLuaDataModel:__SetDirty

Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).

Страниц в группе: 8; функций на странице: 3.

Другие страницы группы: [Context:ActivateTheme — Context:Update](rmlui-context.md) · [Document:AppendToStyleSheet — Document:UpdateDocument](rmlui-document.md) · [Element:AddEventListener — Element:SetPseudoClass](rmlui-element.md) · [OnAttach — ProcessEvent](rmlui-eventlistener.md) · [ElementForm:Submit — ElementTabSet:SetTab](rmlui-forms.md) · [AddTranslationString — SetMouseCursorAlias](rmlui-global.md) · [RmlUi.Vector2f.new — RmlUi.Vector2i.new](rmlui-vectors.md)

---

### `RmlUi.Event:StopImmediatePropagation` {#fn-rmlui-event-stopimmediatepropagation}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Event:StopImmediatePropagation() -> nil
```

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Event.cpp:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Event.cpp#L121)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.Event:StopPropagation` {#fn-rmlui-event-stoppropagation}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.Event:StopPropagation() -> nil
```

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/Event.cpp:116](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Event.cpp#L116)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `RmlUi.SolLuaDataModel:__SetDirty` {#fn-rmlui-solluadatamodel-setdirty}

**метод** · **VERIFIED_SOURCE**

```lua
RmlUi.SolLuaDataModel:__SetDirty(property: string) -> nil
```

Set a table property dirty to trigger a rerender

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `property` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaUI

**Источник:** [rts/Rml/SolLua/bind/DataModel.cpp:72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/DataModel.cpp#L72)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
