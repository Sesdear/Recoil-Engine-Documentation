<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Spring.MoveCtrl — Disable — SetWindFactor

Таблица `Spring.MoveCtrl` доступна в синхронизированных контекстах LuaRules/LuaGaia. См. [Передвижение](../../movement/index.md).

Страниц в группе: 1; функций на странице: 40.

---

### `Spring.MoveCtrl.Disable` {#fn-spring-movectrl-disable}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.Disable(unitID: UnitID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:173](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L173)

**Регистрация в C++:** `Disable` — [rts/Lua/LuaSyncedMoveCtrl.cpp:47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L47)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.Enable` {#fn-spring-movectrl-enable}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.Enable(unitID: UnitID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:157](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L157)

**Регистрация в C++:** `Enable` — [rts/Lua/LuaSyncedMoveCtrl.cpp:46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L46)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.GetTag` {#fn-spring-movectrl-gettag}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.GetTag(tag: integer?) -> integer? tag
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `tag` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `tag` | `nil` if the unit is not using a script move type. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:208](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L208)

**Регистрация в C++:** `GetTag` — [rts/Lua/LuaSyncedMoveCtrl.cpp:50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L50)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.IsEnabled` {#fn-spring-movectrl-isenabled}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.IsEnabled(unitID: UnitID) -> boolean? isEnabled
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `isEnabled` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L140)

**Регистрация в C++:** `IsEnabled` — [rts/Lua/LuaSyncedMoveCtrl.cpp:44](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L44)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetAirMoveTypeData` {#fn-spring-movectrl-setairmovetypedata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetAirMoveTypeData(unitID: UnitID, moveType: StrafeAirMoveType) -> integer numAssignedValues
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `moveType` | `StrafeAirMoveType` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numAssignedValues` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:860](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L860)

**Регистрация в C++:** `SetAirMoveTypeData` — [rts/Lua/LuaSyncedMoveCtrl.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L83)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetAirMoveTypeData` {#fn-spring-movectrl-setairmovetypedata-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.MoveCtrl.SetAirMoveTypeData(unitID: UnitID, key: any, value: boolean) -> integer numAssignedValues
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `key` | `any` | да | — |  |
| 3 | `value` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numAssignedValues` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:866](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L866)

**Регистрация в C++:** `SetAirMoveTypeData` — [rts/Lua/LuaSyncedMoveCtrl.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L83)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetAirMoveTypeData` {#fn-spring-movectrl-setairmovetypedata-3}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 3**

```lua
Spring.MoveCtrl.SetAirMoveTypeData(unitID: UnitID, key: any, value: number) -> integer numAssignedValues
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `key` | `any` | да | — |  |
| 3 | `value` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numAssignedValues` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:877](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L877)

**Регистрация в C++:** `SetAirMoveTypeData` — [rts/Lua/LuaSyncedMoveCtrl.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L83)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetAirMoveTypeData` {#fn-spring-movectrl-setairmovetypedata-4}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 4**

```lua
Spring.MoveCtrl.SetAirMoveTypeData(unitID: UnitID, key: any, value: integer) -> integer numAssignedValues
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `key` | `any` | да | — |  |
| 3 | `value` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numAssignedValues` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:898](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L898)

**Регистрация в C++:** `SetAirMoveTypeData` — [rts/Lua/LuaSyncedMoveCtrl.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L83)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetCollideStop` {#fn-spring-movectrl-setcollidestop}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetCollideStop(unitID: UnitID, collideStop: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `collideStop` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:642](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L642)

**Регистрация в C++:** `SetCollideStop` — [rts/Lua/LuaSyncedMoveCtrl.cpp:80](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L80)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetDrag` {#fn-spring-movectrl-setdrag}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetDrag(unitID: UnitID, drag: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `drag` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:560](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L560)

**Регистрация в C++:** `SetDrag` — [rts/Lua/LuaSyncedMoveCtrl.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L70)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetExtrapolate` {#fn-spring-movectrl-setextrapolate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetExtrapolate(unitID: UnitID, extrapolate: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `extrapolate` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L279)

**Регистрация в C++:** `SetExtrapolate` — [rts/Lua/LuaSyncedMoveCtrl.cpp:54](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L54)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetGravity` {#fn-spring-movectrl-setgravity}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetGravity(unitID: UnitID, gravityFactor: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `gravityFactor` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:543](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L543)

**Регистрация в C++:** `SetGravity` — [rts/Lua/LuaSyncedMoveCtrl.cpp:69](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L69)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetGroundMoveTypeData` {#fn-spring-movectrl-setgroundmovetypedata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetGroundMoveTypeData(unitID: UnitID, moveType: GroundMoveType) -> integer numAssignedValues
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `moveType` | `GroundMoveType` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numAssignedValues` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:929](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L929)

**Регистрация в C++:** `SetGroundMoveTypeData` — [rts/Lua/LuaSyncedMoveCtrl.cpp:84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L84)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetGroundMoveTypeData` {#fn-spring-movectrl-setgroundmovetypedata-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.MoveCtrl.SetGroundMoveTypeData(unitID: UnitID, key: any, value: boolean) -> integer numAssignedValues
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `key` | `any` | да | — |  |
| 3 | `value` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numAssignedValues` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:935](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L935)

**Регистрация в C++:** `SetGroundMoveTypeData` — [rts/Lua/LuaSyncedMoveCtrl.cpp:84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L84)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetGroundMoveTypeData` {#fn-spring-movectrl-setgroundmovetypedata-3}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 3**

```lua
Spring.MoveCtrl.SetGroundMoveTypeData(unitID: UnitID, key: any, value: number) -> integer numAssignedValues
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `key` | `any` | да | — |  |
| 3 | `value` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numAssignedValues` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:946](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L946)

**Регистрация в C++:** `SetGroundMoveTypeData` — [rts/Lua/LuaSyncedMoveCtrl.cpp:84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L84)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetGroundMoveTypeData` {#fn-spring-movectrl-setgroundmovetypedata-4}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 4**

```lua
Spring.MoveCtrl.SetGroundMoveTypeData(unitID: UnitID, key: any, value: integer) -> integer numAssignedValues
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `key` | `any` | да | — |  |
| 3 | `value` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numAssignedValues` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:963](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L963)

**Регистрация в C++:** `SetGroundMoveTypeData` — [rts/Lua/LuaSyncedMoveCtrl.cpp:84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L84)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetGroundOffset` {#fn-spring-movectrl-setgroundoffset}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetGroundOffset(unitID: UnitID, groundOffset: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `groundOffset` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:526](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L526)

**Регистрация в C++:** `SetGroundOffset` — [rts/Lua/LuaSyncedMoveCtrl.cpp:68](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L68)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetGunshipMoveTypeData` {#fn-spring-movectrl-setgunshipmovetypedata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetGunshipMoveTypeData(unitID: UnitID, moveType: HoverAirMoveType) -> integer numAssignedValues
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `moveType` | `HoverAirMoveType` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numAssignedValues` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L798)

**Регистрация в C++:** `SetGunshipMoveTypeData` — [rts/Lua/LuaSyncedMoveCtrl.cpp:85](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L85)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetGunshipMoveTypeData` {#fn-spring-movectrl-setgunshipmovetypedata-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.MoveCtrl.SetGunshipMoveTypeData(unitID: UnitID, key: any, value: boolean) -> integer numAssignedValues
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `key` | `any` | да | — |  |
| 3 | `value` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numAssignedValues` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:804](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L804)

**Регистрация в C++:** `SetGunshipMoveTypeData` — [rts/Lua/LuaSyncedMoveCtrl.cpp:85](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L85)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetGunshipMoveTypeData` {#fn-spring-movectrl-setgunshipmovetypedata-3}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 3**

```lua
Spring.MoveCtrl.SetGunshipMoveTypeData(unitID: UnitID, key: any, value: number) -> integer numAssignedValues
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `key` | `any` | да | — |  |
| 3 | `value` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numAssignedValues` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:817](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L817)

**Регистрация в C++:** `SetGunshipMoveTypeData` — [rts/Lua/LuaSyncedMoveCtrl.cpp:85](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L85)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetHeading` {#fn-spring-movectrl-setheading}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetHeading(unitID: UnitID, heading: Heading) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `heading` | `Heading` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:454](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L454)

**Регистрация в C++:** `SetHeading` — [rts/Lua/LuaSyncedMoveCtrl.cpp:63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L63)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetLimits` {#fn-spring-movectrl-setlimits}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetLimits(unitID: UnitID, minX: number, minY: number, minZ: number, maxX: number, maxY: number, maxZ: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `minX` | `number` | да | — | Minimum position X component. |
| 3 | `minY` | `number` | да | — | Minimum position Y component. |
| 4 | `minZ` | `number` | да | — | Minimum position Z component. |
| 5 | `maxX` | `number` | да | — | Maximum position X component. |
| 6 | `maxY` | `number` | да | — | Maximum position Y component. |
| 7 | `maxZ` | `number` | да | — | Maximum position Z component. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:594](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L594)

**Регистрация в C++:** `SetLimits` — [rts/Lua/LuaSyncedMoveCtrl.cpp:74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L74)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetLimitsStop` {#fn-spring-movectrl-setlimitsstop}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetLimitsStop(unitID: UnitID, limitsStop: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `limitsStop` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:659](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L659)

**Регистрация в C++:** `SetLimitsStop` — [rts/Lua/LuaSyncedMoveCtrl.cpp:81](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L81)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetMoveDef` {#fn-spring-movectrl-setmovedef}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetMoveDef(unitID: UnitID, moveDef: integer|string) -> boolean success
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `moveDef` | `integer\|string` | да | — | Name or path type of the MoveDef. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` | `true` if the `MoveDef` was set, `false` if `unitID` or `moveDef` were invalid, or if the unit does not support a `MoveDef`. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:981](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L981)

**Регистрация в C++:** `SetMoveDef` — [rts/Lua/LuaSyncedMoveCtrl.cpp:87](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L87)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetNoBlocking` {#fn-spring-movectrl-setnoblocking}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetNoBlocking(unitID: UnitID, noBlocking: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `noBlocking` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:619](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L619)

**Регистрация в C++:** `SetNoBlocking` — [rts/Lua/LuaSyncedMoveCtrl.cpp:76](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L76)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetPhysics` {#fn-spring-movectrl-setphysics}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetPhysics(unitID: UnitID, posX: number, posY: number, posZ: number, velX: number, velY: number, velZ: number, rotX: number, rotY: number, rotZ: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `posX` | `number` | да | — | Position X component. |
| 3 | `posY` | `number` | да | — | Position Y component. |
| 4 | `posZ` | `number` | да | — | Position Z component. |
| 5 | `velX` | `number` | да | — | Velocity X component. |
| 6 | `velY` | `number` | да | — | Velocity Y component. |
| 7 | `velZ` | `number` | да | — | Velocity Z component. |
| 8 | `rotX` | `number` | да | — | Rotation X component. |
| 9 | `rotY` | `number` | да | — | Rotation Y component. |
| 10 | `rotZ` | `number` | да | — | Rotation Z component. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L298)

**Регистрация в C++:** `SetPhysics` — [rts/Lua/LuaSyncedMoveCtrl.cpp:56](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L56)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetPosition` {#fn-spring-movectrl-setposition}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetPosition(unitID: UnitID, posX: number, posY: number, posZ: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `posX` | `number` | да | — | Position X component. |
| 3 | `posY` | `number` | да | — | Position Y component. |
| 4 | `posZ` | `number` | да | — | Position Z component. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L329)

**Регистрация в C++:** `SetPosition` — [rts/Lua/LuaSyncedMoveCtrl.cpp:57](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L57)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetProgressState` {#fn-spring-movectrl-setprogressstate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetProgressState(unitID: UnitID, state: any) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `state` | `any` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:229](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L229)

**Регистрация в C++:** `SetProgressState` — [rts/Lua/LuaSyncedMoveCtrl.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L52)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetRelativeVelocity` {#fn-spring-movectrl-setrelativevelocity}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetRelativeVelocity(unitID: UnitID, relVelX: number, relVelY: number, relVelZ: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `relVelX` | `number` | да | — | Relative velocity X component. |
| 3 | `relVelY` | `number` | да | — | Relative velocity Y component. |
| 4 | `relVelZ` | `number` | да | — | Relative velocity Z component. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:375](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L375)

**Регистрация в C++:** `SetRelativeVelocity` — [rts/Lua/LuaSyncedMoveCtrl.cpp:59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L59)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetRotation` {#fn-spring-movectrl-setrotation}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetRotation(unitID: UnitID, rotX: number, rotY: number, rotZ: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `rotX` | `number` | да | — | Rotation X component. |
| 3 | `rotY` | `number` | да | — | Rotation Y component. |
| 4 | `rotZ` | `number` | да | — | Rotation Z component. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:398](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L398)

**Регистрация в C++:** `SetRotation` — [rts/Lua/LuaSyncedMoveCtrl.cpp:60](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L60)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetRotationOffset` {#fn-spring-movectrl-setrotationoffset}

**call-out** · **VERIFIED_SOURCE** · **deprecated**

```lua
Spring.MoveCtrl.SetRotationOffset() -> nil
```

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:421](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L421)

**Регистрация в C++:** `SetRotationOffset` — [rts/Lua/LuaSyncedMoveCtrl.cpp:62](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L62)

!!! warning "Deprecated"
    помечено в doc-комментарии как deprecated

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetRotationVelocity` {#fn-spring-movectrl-setrotationvelocity}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetRotationVelocity(unitID: UnitID, rotVelX: number, rotVelY: number, rotVelZ: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `rotVelX` | `number` | да | — | Rotation velocity X component. |
| 3 | `rotVelY` | `number` | да | — | Rotation velocity Y component. |
| 4 | `rotVelZ` | `number` | да | — | Rotation velocity Z component. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:432](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L432)

**Регистрация в C++:** `SetRotationVelocity` — [rts/Lua/LuaSyncedMoveCtrl.cpp:61](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L61)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetShotStop` {#fn-spring-movectrl-setshotstop}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
Spring.MoveCtrl.SetShotStop() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L78)

**Регистрация в C++:** `SetShotStop` — [rts/Lua/LuaSyncedMoveCtrl.cpp:78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L78)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetSlopeStop` {#fn-spring-movectrl-setslopestop}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
Spring.MoveCtrl.SetSlopeStop() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:79](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L79)

**Регистрация в C++:** `SetSlopeStop` — [rts/Lua/LuaSyncedMoveCtrl.cpp:79](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L79)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetTag` {#fn-spring-movectrl-settag}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetTag(unitID: UnitID, tag: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `tag` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L191)

**Регистрация в C++:** `SetTag` — [rts/Lua/LuaSyncedMoveCtrl.cpp:49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L49)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetTrackGround` {#fn-spring-movectrl-settrackground}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetTrackGround(unitID: UnitID, trackGround: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `trackGround` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:492](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L492)

**Регистрация в C++:** `SetTrackGround` — [rts/Lua/LuaSyncedMoveCtrl.cpp:66](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L66)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetTrackLimits` {#fn-spring-movectrl-settracklimits}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetTrackLimits(unitID: UnitID, trackLimits: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `trackLimits` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:509](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L509)

**Регистрация в C++:** `SetTrackLimits` — [rts/Lua/LuaSyncedMoveCtrl.cpp:67](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L67)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetTrackSlope` {#fn-spring-movectrl-settrackslope}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetTrackSlope(unitID: UnitID, trackSlope: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `trackSlope` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L475)

**Регистрация в C++:** `SetTrackSlope` — [rts/Lua/LuaSyncedMoveCtrl.cpp:65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L65)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetVelocity` {#fn-spring-movectrl-setvelocity}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetVelocity(unitID: UnitID, velX: number, velY: number, velZ: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `velX` | `number` | да | — | Velocity X component. |
| 3 | `velY` | `number` | да | — | Velocity Y component. |
| 4 | `velZ` | `number` | да | — | Velocity Z component. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:352](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L352)

**Регистрация в C++:** `SetVelocity` — [rts/Lua/LuaSyncedMoveCtrl.cpp:58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L58)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MoveCtrl.SetWindFactor` {#fn-spring-movectrl-setwindfactor}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MoveCtrl.SetWindFactor(unitID: UnitID, windFactor: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `windFactor` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedMoveCtrl.cpp:577](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L577)

**Регистрация в C++:** `SetWindFactor` — [rts/Lua/LuaSyncedMoveCtrl.cpp:72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L72)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
