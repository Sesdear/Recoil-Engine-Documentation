<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# table (расширения)

Страниц в группе: 1; функций на странице: 1.

---

### `table.new` {#fn-table-new}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns a table with preallocated memory

Returns an empty table with more memory allocated.
This lets you microoptimize cases where a table receives
a lot of elements and you know the number beforehand,
such as one for each UnitDef, by avoiding reallocation.

#### Сигнатура

```lua
table.new(nArray?: number, nHashed?: number) -> table
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `nArray` | `number` | нет | `0` | hint for count of array elements |
| `nHashed` | `number` | нет | `0` | hint for count of hashtable elements |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `table` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = table.new(nArray, nHashed)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaTableExtra.cpp:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTableExtra.cpp#L10)
    - **Регистрация в C++:** `TableExtra_new` — [rts/Lua/LuaTableExtra.cpp:39](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTableExtra.cpp#L39)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
