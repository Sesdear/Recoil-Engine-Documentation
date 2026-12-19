<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Глобальные call-outs

Функции, доступные в глобальном пространстве имён Lua (не внутри таблицы `Spring`).

### `CallAsTeam` {#fn-callasteam}

**call-out** · **VERIFIED_SOURCE**

```lua
CallAsTeam(teamID: TeamID, func: fun(...), ...: any) -> any ...
```

Calls a function from given team's PoV. In particular this makes callouts obey that team's visibility rules.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — | Team ID. |
| 2 | `func` | `fun(...)` | да | — | The function to call. |
| 3 | `...` | `any` | нет | — | Arguments to pass to the function. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `any` | `...` | The return values of the function. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2548](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2548)

**Регистрация в C++:** `CSplitLuaHandle::CallAsTeam` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427); `CSplitLuaHandle::CallAsTeam` — [rts/Lua/LuaHandleSynced.cpp:85](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L85)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `CallAsTeam` {#fn-callasteam-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
CallAsTeam(options: CallAsTeamOptions, func: fun(...), ...: any) -> any ...
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `options` | `CallAsTeamOptions` | да | — | Options. |
| 2 | `func` | `fun(...)` | да | — | The function to call. |
| 3 | `...` | `any` | нет | — | Arguments to pass to the function. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `any` | `...` | The return values of the function. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2556](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2556)

**Регистрация в C++:** `CSplitLuaHandle::CallAsTeam` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427); `CSplitLuaHandle::CallAsTeam` — [rts/Lua/LuaHandleSynced.cpp:85](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L85)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SendToUnsynced` {#fn-sendtounsynced}

**call-out** · **VERIFIED_SOURCE**

```lua
SendToUnsynced(...: nil|boolean|number|string|table) -> nil
```

Invoke `UnsyncedCallins:RecvFromSynced` callin with the given arguments.

Typically the first argument is the name of a function to call.

Argument tables will be recursively copied and stripped of unsupported types and metatables.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `...` | `nil\|boolean\|number\|string\|table` | нет | — | Arguments. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2022](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022)

**Регистрация в C++:** `CSyncedLuaHandle::SendToUnsynced` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**См. также:** `UnsyncedCallins:RecvFromSynced`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
