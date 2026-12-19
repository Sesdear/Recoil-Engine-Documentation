<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# table (расширения)

Страниц в группе: 1; функций на странице: 1.

---

### `table.new` {#fn-table-new}

**call-out** · **VERIFIED_SOURCE**

```lua
table.new(nArray?: number, nHashed?: number) -> table
```

Returns a table with preallocated memory

Returns an empty table with more memory allocated.
This lets you microoptimize cases where a table receives
a lot of elements and you know the number beforehand,
such as one for each UnitDef, by avoiding reallocation.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `nArray` | `number` | нет | `0` | hint for count of array elements |
| 2 | `nHashed` | `number` | нет | `0` | hint for count of hashtable elements |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaTableExtra.cpp:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTableExtra.cpp#L10)

**Регистрация в C++:** `TableExtra_new` — [rts/Lua/LuaTableExtra.cpp:39](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTableExtra.cpp#L39)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
