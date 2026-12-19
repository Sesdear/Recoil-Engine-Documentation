<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Synced Control API — SetUnitExperience — UseUnitResource

Функции изменения синхронизированного состояния симуляции.

Страниц в группе: 3; функций на странице: 74.

Другие страницы группы: [AddFeatureDamage — SetFeatureDirection](spring-01.md) · [SetFeatureFireTime — SetUnitDirection](spring-02.md)

---

### `Spring.SetUnitExperience` {#fn-spring-setunitexperience}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitExperience(unitID: UnitID, experience: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `experience` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2800](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2800)

**Регистрация в C++:** `SetUnitExperience` — [rts/Lua/LuaSyncedCtrl.cpp:200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L200)

**См. также:** `Spring.AddUnitExperience`, `Spring.GetUnitExperience`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitFlanking` {#fn-spring-setunitflanking}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitFlanking(unitID: UnitID, type: string, arg1: number, y: number?, z: number?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `type` | `string` | да | — | "dir"\|"minDamage"\|"maxDamage"\|"moveFactor"\|"mode" |
| 3 | `arg1` | `number` | да | — | x\|minDamage\|maxDamage\|moveFactor\|mode |
| 4 | `y` | `number?` | нет | — | only when type is "dir" |
| 5 | `z` | `number?` | нет | — | only when type is "dir" |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3515](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3515)

**Регистрация в C++:** `SetUnitFlanking` — [rts/Lua/LuaSyncedCtrl.cpp:223](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L223)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitFuel` {#fn-spring-setunitfuel}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
Spring.SetUnitFuel() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L227)

**Регистрация в C++:** `SetUnitFuel` — [rts/Lua/LuaSyncedCtrl.cpp:227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L227)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitHarvestStorage` {#fn-spring-setunitharveststorage}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitHarvestStorage(unitID: UnitID, metal: number?) -> nil
```

See also harvestStorage UnitDef tag.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `metal` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3221](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3221)

**Регистрация в C++:** `SetUnitHarvestStorage` — [rts/Lua/LuaSyncedCtrl.cpp:214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L214)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitHeadingAndUpDir` {#fn-spring-setunitheadingandupdir}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitHeadingAndUpDir(unitID: UnitID, heading: Heading, upx: number, upy: number, upz: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `heading` | `Heading` | да | — |  |
| 3 | `upx` | `number` | да | — |  |
| 4 | `upy` | `number` | да | — |  |
| 5 | `upz` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4296)

**Регистрация в C++:** `SetUnitHeadingAndUpDir` — [rts/Lua/LuaSyncedCtrl.cpp:251](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L251)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitHealth` {#fn-spring-setunithealth}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitHealth(unitID: UnitID, health: number|SetUnitHealthAmounts) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `health` | `number\|SetUnitHealthAmounts` | да | — | If a number, sets the units health to that value. Pass a table to update health, capture progress, paralyze damage, and build progress. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2346](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2346)

**Регистрация в C++:** `SetUnitHealth` — [rts/Lua/LuaSyncedCtrl.cpp:193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L193)

**См. также:** `SetUnitHealthAmounts`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitLandGoal` {#fn-spring-setunitlandgoal}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitLandGoal(unitID: UnitID, goalX: number, goalY: number, goalZ: number, goalRadius: number?) -> nil
```

Used in conjunction with Spring.UnitAttach et al. to re-implement old airbase & fuel system in Lua.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `goalX` | `number` | да | — |  |
| 3 | `goalY` | `number` | да | — |  |
| 4 | `goalZ` | `number` | да | — |  |
| 5 | `goalRadius` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4089](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4089)

**Регистрация в C++:** `SetUnitLandGoal` — [rts/Lua/LuaSyncedCtrl.cpp:229](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L229)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitLeavesGhost` {#fn-spring-setunitleavesghost}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitLeavesGhost(leavesGhost: boolean, leaveDeadGhost: boolean?) -> nil
```

Set whether unit leaves static radar ghosts.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `leavesGhost` | `boolean` | да | — |  |
| 2 | `leaveDeadGhost` | `boolean?` | нет | — | (Default: `false`) leave a dead ghost behind if disabling and the unit had a live static ghost. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3105](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3105)

**Регистрация в C++:** `SetUnitLeavesGhost` — [rts/Lua/LuaSyncedCtrl.cpp:209](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L209)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitLoadingTransport` {#fn-spring-setunitloadingtransport}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitLoadingTransport(passengerID: UnitID, transportID: UnitID) -> nil
```

Disables collisions between the two units to allow colvol intersection during the approach.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `passengerID` | `UnitID` | да | — |  |
| 2 | `transportID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7465](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7465)

**Регистрация в C++:** `SetUnitLoadingTransport` — [rts/Lua/LuaSyncedCtrl.cpp:375](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L375)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitLosMask` {#fn-spring-setunitlosmask}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitLosMask(unitID: UnitID, allyTeam: AllyTeamID, losTypes: LosTable|LosMask|integer) -> nil
```

Set visibility status mask for a unit and team

Use this to allow or disallow a unit from having its visibility status
against a certain team updated by the engine.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `allyTeam` | `AllyTeamID` | да | — |  |
| 3 | `losTypes` | `LosTable\|LosMask\|integer` | да | — | A bitmask of `LosMask` bits or a table. True bits disable engine updates to visibility. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2926](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2926)

**Регистрация в C++:** `SetUnitLosMask` — [rts/Lua/LuaSyncedCtrl.cpp:203](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L203)

**См. также:** `Spring.SetUnitLosState`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitLosState` {#fn-spring-setunitlosstate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitLosState(unitID: UnitID, allyTeam: AllyTeamID, losTypes: LosTable|LosMask|integer) -> nil
```

Set current visibility status for a unit and team

Note this state will not be persisted if the visibility state is not masked.

Use it to change visibility state, once you set the unit to not receive
engine visibility updates.

A few notes on certain bits:

- `contradar`: True when the unit entered los at some point, remains set
  until radar is lost. Useful for tracking the unit type in radar, if you
  lost los you still know what unit type that radar dot refers to.
- `prevlos`: True when the unit has entered los at least once, useful for
  tracking building locations (controls whether a ghost appears or not in
  the location)

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `allyTeam` | `AllyTeamID` | да | — |  |
| 3 | `losTypes` | `LosTable\|LosMask\|integer` | да | — | A bitmask of `LosMask` bits or a table. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2962](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2962)

**Регистрация в C++:** `SetUnitLosState` — [rts/Lua/LuaSyncedCtrl.cpp:204](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L204)

**См. также:** `Spring.SetUnitLosMask`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitMass` {#fn-spring-setunitmass}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitMass(unitID: UnitID, mass: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `mass` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4159](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4159)

**Регистрация в C++:** `SetUnitMass` — [rts/Lua/LuaSyncedCtrl.cpp:246](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L246)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitMaxHealth` {#fn-spring-setunitmaxhealth}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitMaxHealth(unitID: UnitID, maxHealth: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `maxHealth` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2409)

**Регистрация в C++:** `SetUnitMaxHealth` — [rts/Lua/LuaSyncedCtrl.cpp:194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L194)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitMaxRange` {#fn-spring-setunitmaxrange}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitMaxRange(unitID: UnitID, maxRange: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `maxRange` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2782](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2782)

**Регистрация в C++:** `SetUnitMaxRange` — [rts/Lua/LuaSyncedCtrl.cpp:199](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L199)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitMetalExtraction` {#fn-spring-setunitmetalextraction}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitMetalExtraction(unitID: UnitID, depth: number, range: number?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `depth` | `number` | да | — | corresponds to metal extraction rate |
| 3 | `range` | `number?` | нет | `mex->GetExtractionRange()` | similar to "extractsMetal" in unitDefs. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3194)

**Регистрация в C++:** `SetUnitMetalExtraction` — [rts/Lua/LuaSyncedCtrl.cpp:213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L213)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitMidAndAimPos` {#fn-spring-setunitmidandaimpos}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitMidAndAimPos(unitID: UnitID, mpX: number, mpY: number, mpZ: number, apX: number, apY: number, apZ: number, relative: boolean?) -> boolean success
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `mpX` | `number` | да | — | new middle positionX of unit |
| 3 | `mpY` | `number` | да | — | new middle positionY of unit |
| 4 | `mpZ` | `number` | да | — | new middle positionZ of unit |
| 5 | `apX` | `number` | да | — | new positionX that enemies aim at on this unit |
| 6 | `apY` | `number` | да | — | new positionY that enemies aim at on this unit |
| 7 | `apZ` | `number` | да | — | new positionZ that enemies aim at on this unit |
| 8 | `relative` | `boolean?` | нет | `false` | (Default: `false`) are the new coordinates relative to world (false) or unit (true) coordinates? Also, note that apy is inverted! |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3723](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3723)

**Регистрация в C++:** `SetUnitMidAndAimPos` — [rts/Lua/LuaSyncedCtrl.cpp:234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L234)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitMoveGoal` {#fn-spring-setunitmovegoal}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitMoveGoal(unitID: UnitID, goalX: number, goalY: number, goalZ: number, goalRadius: number?, moveSpeed: number?, moveRaw: boolean?) -> nil
```

Used by default commands to get in build-, attackrange etc.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `goalX` | `number` | да | — |  |
| 3 | `goalY` | `number` | да | — |  |
| 4 | `goalZ` | `number` | да | — |  |
| 5 | `goalRadius` | `number?` | нет | `0.0f` |  |
| 6 | `moveSpeed` | `number?` | нет | `unit->moveType->GetMaxSpeed()` |  |
| 7 | `moveRaw` | `boolean?` | нет | `false` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4053](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4053)

**Регистрация в C++:** `SetUnitMoveGoal` — [rts/Lua/LuaSyncedCtrl.cpp:228](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L228)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitNanoPieces` {#fn-spring-setunitnanopieces}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitNanoPieces(builderID: UnitID, pieces: table) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `builderID` | `UnitID` | да | — |  |
| 2 | `pieces` | `table` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3327](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3327)

**Регистрация в C++:** `SetUnitNanoPieces` — [rts/Lua/LuaSyncedCtrl.cpp:217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L217)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitNeutral` {#fn-spring-setunitneutral}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitNeutral(unitID: UnitID, neutral: boolean) -> nil|boolean setNeutral
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `neutral` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil\|boolean` | `setNeutral` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3604](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3604)

**Регистрация в C++:** `SetUnitNeutral` — [rts/Lua/LuaSyncedCtrl.cpp:231](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L231)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitPhysicalStateBit` {#fn-spring-setunitphysicalstatebit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitPhysicalStateBit(unitID: UnitID, Physical: number[bit]) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `Physical` | `number[bit]` | да | — | state bit |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3562](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3562)

**Регистрация в C++:** `SetUnitPhysicalStateBit` — [rts/Lua/LuaSyncedCtrl.cpp:225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L225)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitPhysics` {#fn-spring-setunitphysics}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitPhysics(unitID: UnitID, posX: number, posY: number, posZ: number, velX: number, velY: number, velZ: number, rotX: number, rotY: number, rotZ: number, dragX: number, dragY: number, dragZ: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `posX` | `number` | да | — |  |
| 3 | `posY` | `number` | да | — |  |
| 4 | `posZ` | `number` | да | — |  |
| 5 | `velX` | `number` | да | — |  |
| 6 | `velY` | `number` | да | — |  |
| 7 | `velZ` | `number` | да | — |  |
| 8 | `rotX` | `number` | да | — |  |
| 9 | `rotY` | `number` | да | — |  |
| 10 | `rotZ` | `number` | да | — |  |
| 11 | `dragX` | `number` | да | — |  |
| 12 | `dragY` | `number` | да | — |  |
| 13 | `dragZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4137)

**Регистрация в C++:** `SetUnitPhysics` — [rts/Lua/LuaSyncedCtrl.cpp:245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L245)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitPieceCollisionVolumeData` {#fn-spring-setunitpiececollisionvolumedata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitPieceCollisionVolumeData(unitID: UnitID, pieceIndex: integer, enable: boolean, scaleX: number, scaleY: number, scaleZ: number, offsetX: number, offsetY: number, offsetZ: number, volumeType: integer?, primaryAxis: integer?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `pieceIndex` | `integer` | да | — |  |
| 3 | `enable` | `boolean` | да | — |  |
| 4 | `scaleX` | `number` | да | — |  |
| 5 | `scaleY` | `number` | да | — |  |
| 6 | `scaleZ` | `number` | да | — |  |
| 7 | `offsetX` | `number` | да | — |  |
| 8 | `offsetY` | `number` | да | — |  |
| 9 | `offsetZ` | `number` | да | — |  |
| 10 | `volumeType` | `integer?` | нет | — |  |
| 11 | `primaryAxis` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3928](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3928)

**Регистрация в C++:** `SetUnitPieceCollisionVolumeData` — [rts/Lua/LuaSyncedCtrl.cpp:239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L239)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitPieceMatrix` {#fn-spring-setunitpiecematrix}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitPieceMatrix(unitID: UnitID, pieceNum: integer, matrix: number[]) -> boolean? valid
```

Sets the local (i.e. parent-relative) matrix of the given piece.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `pieceNum` | `integer` | да | — |  |
| 3 | `matrix` | `number[]` | да | — | an array of 16 floats |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `valid` | whether the matrix can be used for the purpose of defining the piece spatial transformation. Blocks the piece animation, if true. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3868](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3868)

**Регистрация в C++:** `SetUnitPieceMatrix` — [rts/Lua/LuaSyncedCtrl.cpp:242](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L242)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitPieceParent` {#fn-spring-setunitpieceparent}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitPieceParent(unitID: UnitID, AlteredPiece: integer, ParentPiece: integer) -> nil
```

Changes the pieces hierarchy of a unit by attaching a piece to a new parent.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `AlteredPiece` | `integer` | да | — |  |
| 3 | `ParentPiece` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3827](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3827)

**Регистрация в C++:** `SetUnitPieceParent` — [rts/Lua/LuaSyncedCtrl.cpp:241](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L241)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitPieceVisible` {#fn-spring-setunitpiecevisible}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitPieceVisible(unitID: UnitID, pieceIndex: integer, visible: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `pieceIndex` | `integer` | да | — |  |
| 3 | `visible` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3949](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3949)

**Регистрация в C++:** `SetUnitPieceVisible` — [rts/Lua/LuaSyncedCtrl.cpp:240](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L240)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitPosErrorParams` {#fn-spring-setunitposerrorparams}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitPosErrorParams(unitID: UnitID, posErrorVectorX: number?, posErrorVectorY: number?, posErrorVectorZ: number?, posErrorDeltaX: number?, posErrorDeltaY: number?, posErrorDeltaZ: number?, nextPosErrorUpdate: integer?) -> nil
```

Sets a unit's radar wobble

Controls how much a unit's radar dot will wobble. Note that setting
this above the allyTeam's default wobble may result in the edgemost
dot positions failing to register in ray traces, i.e. things like
native "is under cursor" checks and some Lua interfaces.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `posErrorVectorX` | `number?` | нет | `unit->posErrorVector.x` |  |
| 3 | `posErrorVectorY` | `number?` | нет | `unit->posErrorVector.y` |  |
| 4 | `posErrorVectorZ` | `number?` | нет | `unit->posErrorVector.z` |  |
| 5 | `posErrorDeltaX` | `number?` | нет | `unit->posErrorDelta.x` |  |
| 6 | `posErrorDeltaY` | `number?` | нет | `unit->posErrorDelta.y` |  |
| 7 | `posErrorDeltaZ` | `number?` | нет | `unit->posErrorDelta.z` |  |
| 8 | `nextPosErrorUpdate` | `integer?` | нет | `unit->nextPosErrorUpdate` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4012](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4012)

**Регистрация в C++:** `SetUnitPosErrorParams` — [rts/Lua/LuaSyncedCtrl.cpp:244](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L244)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitPosition` {#fn-spring-setunitposition}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitPosition(unitID: UnitID, x: number, z: number, floating: boolean?) -> nil
```

Set unit position (2D)

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `x` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |
| 4 | `floating` | `boolean?` | нет | `false` | (Default: `false`) If true, over water the position is on surface. If false, on seafloor. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4171)

**Регистрация в C++:** `SetUnitPosition` — [rts/Lua/LuaSyncedCtrl.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L247)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitPosition` {#fn-spring-setunitposition-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.SetUnitPosition(unitID: UnitID, x: number, y: number, z?: number) -> nil
```

Set unit position (3D)

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `x` | `number` | да | — |  |
| 3 | `y` | `number` | да | — |  |
| 4 | `z` | `number` | нет | `false` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4184](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4184)

**Регистрация в C++:** `SetUnitPosition` — [rts/Lua/LuaSyncedCtrl.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L247)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitRadiusAndHeight` {#fn-spring-setunitradiusandheight}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitRadiusAndHeight(unitID: UnitID, radius: number?, height: number?) -> boolean success
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `radius` | `number?` | нет | `unit->radius` |  |
| 3 | `height` | `number?` | нет | `unit->height` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3771](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3771)

**Регистрация в C++:** `SetUnitRadiusAndHeight` — [rts/Lua/LuaSyncedCtrl.cpp:235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L235)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitReclaimable` {#fn-spring-setunitreclaimable}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitReclaimable(unitID: UnitID, reclaimable: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `reclaimable` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3623](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3623)

**Регистрация в C++:** `SetUnitReclaimable` — [rts/Lua/LuaSyncedCtrl.cpp:232](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L232)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitResourcing` {#fn-spring-setunitresourcing}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitResourcing(unitID: UnitID, res: string, amount: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `res` | `string` | да | — |  |
| 3 | `amount` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2229](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2229)

**Регистрация в C++:** `SetUnitResourcing` — [rts/Lua/LuaSyncedCtrl.cpp:190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L190)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitResourcing` {#fn-spring-setunitresourcing-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.SetUnitResourcing(unitID: UnitID, res: table<string,number>) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `res` | `table<string,number>` | да | — | keys are: "[u\|c][u\|m][m\|e]" unconditional \| conditional, use \| make, metal \| energy. Values are amounts |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2237)

**Регистрация в C++:** `SetUnitResourcing` — [rts/Lua/LuaSyncedCtrl.cpp:190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L190)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitRotation` {#fn-spring-setunitrotation}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitRotation(unitID: UnitID, pitch: number, yaw: number, roll: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `pitch` | `number` | да | — | Rotation in X axis |
| 3 | `yaw` | `number` | да | — | Rotation in Y axis |
| 4 | `roll` | `number` | да | — | Rotation in Z axis |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4226)

**Регистрация в C++:** `SetUnitRotation` — [rts/Lua/LuaSyncedCtrl.cpp:249](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L249)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitRulesParam` {#fn-spring-setunitrulesparam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitRulesParam(unitID: UnitID, paramName: string, paramValue: (number|string|boolean)?, losAccess: losAccess?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `paramName` | `string` | да | — |  |
| 3 | `paramValue` | `(number\|string\|boolean)?` | нет | — | numeric paramValues in quotes will be converted to number. |
| 4 | `losAccess` | `losAccess?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1669](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1669)

**Регистрация в C++:** `SetUnitRulesParam` — [rts/Lua/LuaSyncedCtrl.cpp:174](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L174)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitSeismicSignature` {#fn-spring-setunitseismicsignature}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitSeismicSignature(unitID: UnitID, seismicSignature: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `seismicSignature` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3089](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3089)

**Регистрация в C++:** `SetUnitSeismicSignature` — [rts/Lua/LuaSyncedCtrl.cpp:208](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L208)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitSelfDTime` {#fn-spring-setunitselfdtime}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitSelfDTime(unitID: UnitID, seconds: number?) -> nil
```

Start, restart or cancel a unit's self-destruct countdown, whether or not its unit def has `canSelfD`.

Restarting a running countdown sends `UnitSelfDestructStarted` again.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `seconds` | `number?` | нет | — | Seconds until the unit self-destructs, `nil` cancels the countdown. `0` self-destructs it during this call unless it is stunned. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3127](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3127)

**Регистрация в C++:** `SetUnitSelfDTime` — [rts/Lua/LuaSyncedCtrl.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L210)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitSensorRadius` {#fn-spring-setunitsensorradius}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitSensorRadius(unitID: UnitID, type: "los"|"airLos"|"radar"|"sonar"|"seismic"|"radarJammer"|"sonarJammer", radius: integer) -> integer? newRadius
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `type` | `"los"\|"airLos"\|"radar"\|"sonar"\|"seismic"\|"radarJammer"\|"sonarJammer"` | да | — |  |
| 3 | `radius` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `newRadius` | New radius, or `nil` if unit is invalid. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3963](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3963)

**Регистрация в C++:** `SetUnitSensorRadius` — [rts/Lua/LuaSyncedCtrl.cpp:243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L243)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitShieldRechargeDelay` {#fn-spring-setunitshieldrechargedelay}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitShieldRechargeDelay(unitID: UnitID, weaponID: integer?, rechargeTime: number?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponID` | `integer?` | нет | — | (optional if the unit only has one shield) |
| 3 | `rechargeTime` | `number?` | нет | — | (in seconds; emulates a regular hit if nil) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3478](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3478)

**Регистрация в C++:** `SetUnitShieldRechargeDelay` — [rts/Lua/LuaSyncedCtrl.cpp:222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L222)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitShieldState` {#fn-spring-setunitshieldstate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitShieldState(unitID: UnitID, weaponID: integer?, enabled: boolean?, power: number?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponID` | `integer?` | нет | `-1` | (Default: `-1`) |
| 3 | `enabled` | `boolean?` | нет | — |  |
| 4 | `power` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3440](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3440)

**Регистрация в C++:** `SetUnitShieldState` — [rts/Lua/LuaSyncedCtrl.cpp:221](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L221)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitSonarStealth` {#fn-spring-setunitsonarstealth}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitSonarStealth(unitID: UnitID, sonarStealth: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `sonarStealth` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3072](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3072)

**Регистрация в C++:** `SetUnitSonarStealth` — [rts/Lua/LuaSyncedCtrl.cpp:207](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L207)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitStealth` {#fn-spring-setunitstealth}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitStealth(unitID: UnitID, stealth: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `stealth` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3054](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3054)

**Регистрация в C++:** `SetUnitStealth` — [rts/Lua/LuaSyncedCtrl.cpp:206](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L206)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitStockpile` {#fn-spring-setunitstockpile}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitStockpile(unitID: UnitID, stockpile: integer?, buildPercent: number?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `stockpile` | `integer?` | нет | — |  |
| 3 | `buildPercent` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2428](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2428)

**Регистрация в C++:** `SetUnitStockpile` — [rts/Lua/LuaSyncedCtrl.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L195)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitStorage` {#fn-spring-setunitstorage}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitStorage(unitID: UnitID, res: string, amount: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `res` | `string` | да | — |  |
| 3 | `amount` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2275](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2275)

**Регистрация в C++:** `SetUnitStorage` — [rts/Lua/LuaSyncedCtrl.cpp:191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L191)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitStorage` {#fn-spring-setunitstorage-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.SetUnitStorage(unitID: UnitID, res: ResourceUsage) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `res` | `ResourceUsage` | да | — | keys are: "[m\|e]" metal \| energy. Values are amounts |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2282](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2282)

**Регистрация в C++:** `SetUnitStorage` — [rts/Lua/LuaSyncedCtrl.cpp:191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L191)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitTarget` {#fn-spring-setunittarget}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitTarget(unitID: UnitID, enemyUnitID: UnitID?, dgun: boolean?, userTarget: boolean?, dontForceTarget: boolean?, weaponNum: integer?) -> boolean success
```

Defines a unit's target.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `enemyUnitID` | `UnitID?` | нет | — | when nil drops the units current target. |
| 3 | `dgun` | `boolean?` | нет | `false` | (Default: `false`) |
| 4 | `userTarget` | `boolean?` | нет | `false` | (Default: `false`) |
| 5 | `dontForceTarget` | `boolean?` | нет | `false` |  |
| 6 | `weaponNum` | `integer?` | нет | `false` | (Default: `-1`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3641](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3641)

**Регистрация в C++:** `SetUnitTarget` — [rts/Lua/LuaSyncedCtrl.cpp:233](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L233)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitTarget` {#fn-spring-setunittarget-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.SetUnitTarget(unitID: UnitID, x: number?, y: number?, z: number?, dgun: boolean?, userTarget: boolean?, dontForceTarget: boolean?, weaponNum: integer?) -> boolean success
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `x` | `number?` | нет | — | when nil or not passed it will drop target and ignore other parameters |
| 3 | `y` | `number?` | нет | `false` |  |
| 4 | `z` | `number?` | нет | `false` |  |
| 5 | `dgun` | `boolean?` | нет | `false` | (Default: `false`) |
| 6 | `userTarget` | `boolean?` | нет | `false` | (Default: `false`) |
| 7 | `dontForceTarget` | `boolean?` | нет | `0` |  |
| 8 | `weaponNum` | `integer?` | нет | — | (Default: `-1`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3653](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3653)

**Регистрация в C++:** `SetUnitTarget` — [rts/Lua/LuaSyncedCtrl.cpp:233](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L233)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitTooltip` {#fn-spring-setunittooltip}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitTooltip(unitID: UnitID, tooltip: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `tooltip` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2314)

**Регистрация в C++:** `SetUnitTooltip` — [rts/Lua/LuaSyncedCtrl.cpp:192](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L192)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitTravel` {#fn-spring-setunittravel}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
Spring.SetUnitTravel() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L226)

**Регистрация в C++:** `SetUnitTravel` — [rts/Lua/LuaSyncedCtrl.cpp:226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L226)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitUseAirLos` {#fn-spring-setunituseairlos}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitUseAirLos(unitID: UnitID, useAirLos: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `useAirLos` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3181](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3181)

**Регистрация в C++:** `SetUnitUseAirLos` — [rts/Lua/LuaSyncedCtrl.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L212)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitUseWeapons` {#fn-spring-setunituseweapons}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitUseWeapons(unitID: UnitID, forceUseWeapons: number?, allowUseWeapons: number?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `forceUseWeapons` | `number?` | нет | `unit->forceUseWeapons` |  |
| 3 | `allowUseWeapons` | `number?` | нет | `unit->allowUseWeapons` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2567](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2567)

**Регистрация в C++:** `SetUnitUseWeapons` — [rts/Lua/LuaSyncedCtrl.cpp:196](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L196)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitVelocity` {#fn-spring-setunitvelocity}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitVelocity(unitID: UnitID, velX: number, velY: number, velZ: number) -> nil
```

Set the velocity of a Unit

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `velX` | `number` | да | — | Velocity x component in elmos/frame. |
| 3 | `velY` | `number` | да | — | Velocity y component in elmos/frame. |
| 4 | `velZ` | `number` | да | — | Velocity z component in elmos/frame. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4314)

**Регистрация в C++:** `SetUnitVelocity` — [rts/Lua/LuaSyncedCtrl.cpp:248](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L248)

**См. также:** `Spring.SetUnitMoveCtrl for disabling/enabling this control`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitWeaponDamages` {#fn-spring-setunitweapondamages}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitWeaponDamages(unitID: UnitID, weaponNum: integer|"selfDestruct"|"explode", damages: WeaponDamages) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer\|"selfDestruct"\|"explode"` | да | — |  |
| 3 | `damages` | `WeaponDamages` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2722](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2722)

**Регистрация в C++:** `SetUnitWeaponDamages` — [rts/Lua/LuaSyncedCtrl.cpp:198](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L198)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitWeaponDamages` {#fn-spring-setunitweapondamages-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.SetUnitWeaponDamages(unitID: UnitID, weaponNum: integer|"selfDestruct"|"explode", key: string, value: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer\|"selfDestruct"\|"explode"` | да | — |  |
| 3 | `key` | `string` | да | — |  |
| 4 | `value` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2729](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2729)

**Регистрация в C++:** `SetUnitWeaponDamages` — [rts/Lua/LuaSyncedCtrl.cpp:198](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L198)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitWeaponState` {#fn-spring-setunitweaponstate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetUnitWeaponState(unitID: UnitID, weaponNum: integer, states: WeaponState) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `states` | `WeaponState` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2587](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2587)

**Регистрация в C++:** `SetUnitWeaponState` — [rts/Lua/LuaSyncedCtrl.cpp:197](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L197)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetUnitWeaponState` {#fn-spring-setunitweaponstate-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.SetUnitWeaponState(unitID: UnitID, weaponNum: integer, key: string, value: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `key` | `string` | да | — |  |
| 4 | `value` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2595](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2595)

**Регистрация в C++:** `SetUnitWeaponState` — [rts/Lua/LuaSyncedCtrl.cpp:197](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L197)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetWind` {#fn-spring-setwind}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetWind(minStrength: number?, maxStrength: number?) -> nil
```

Set wind strength

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `minStrength` | `number?` | нет | `envResHandler.GetMinWindStrength()` |  |
| 2 | `maxStrength` | `number?` | нет | `envResHandler.GetMaxWindStrength()` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1177](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1177)

**Регистрация в C++:** `SetWind` — [rts/Lua/LuaSyncedCtrl.cpp:363](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L363)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ShareTeamResource` {#fn-spring-shareteamresource}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ShareTeamResource(teamID_src: TeamID, teamID_recv: TeamID, type: ResourceName, amount: number) -> nil
```

Transfers resources between two teams.
Transfers directly, without involving AllowResourceTransfer callin.
Approximately equivalent to doing Use and Add for the sender and receiver,
the difference being that it counts to sent/received stats rather than
used/produced in end-game statistics graphs.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID_src` | `TeamID` | да | — |  |
| 2 | `teamID_recv` | `TeamID` | да | — |  |
| 3 | `type` | `ResourceName` | да | — |  |
| 4 | `amount` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1455](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1455)

**Регистрация в C++:** `ShareTeamResource` — [rts/Lua/LuaSyncedCtrl.cpp:169](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L169)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SpawnCEG` {#fn-spring-spawnceg}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SpawnCEG(cegname: string, posX: number?, posY: number?, posZ: number?, dirX: number?, dirY: number?, dirZ: number?, radius: number?, damage: number?) -> boolean? success, integer cegID
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `cegname` | `string` | да | — |  |
| 2 | `posX` | `number?` | нет | `0.0f` | (Default: `0`) |
| 3 | `posY` | `number?` | нет | `0.0f` | (Default: `0`) |
| 4 | `posZ` | `number?` | нет | `0.0f` | (Default: `0`) |
| 5 | `dirX` | `number?` | нет | `0.0f` | (Default: `0`) |
| 6 | `dirY` | `number?` | нет | `0.0f` | (Default: `0`) |
| 7 | `dirZ` | `number?` | нет | `0.0f` | (Default: `0`) |
| 8 | `radius` | `number?` | нет | `0.0f` | (Default: `0`) |
| 9 | `damage` | `number?` | нет | `0.0f` | (Default: `0`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `success` |  |
| `integer` | `cegID` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7759](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7759)

**Регистрация в C++:** `SpawnCEG` — [rts/Lua/LuaSyncedCtrl.cpp:380](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L380)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SpawnExplosion` {#fn-spring-spawnexplosion}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SpawnExplosion(posX: number?, posY: number?, posZ: number?, dirX: number?, dirY: number?, dirZ: number?, explosionParams: ExplosionParams?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `posX` | `number?` | нет | — | (Default: `0`) |
| 2 | `posY` | `number?` | нет | — | (Default: `0`) |
| 3 | `posZ` | `number?` | нет | — | (Default: `0`) |
| 4 | `dirX` | `number?` | нет | `0.0f` | (Default: `0`) |
| 5 | `dirY` | `number?` | нет | `0.0f` | (Default: `0`) |
| 6 | `dirZ` | `number?` | нет | `0.0f` | (Default: `0`) |
| 7 | `explosionParams` | `ExplosionParams?` | нет | `1.0f` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7687](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7687)

**Регистрация в C++:** `SpawnExplosion` — [rts/Lua/LuaSyncedCtrl.cpp:379](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L379)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SpawnProjectile` {#fn-spring-spawnprojectile}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SpawnProjectile(weaponDefID: WeaponDefID, projectileParams: ProjectileParams) -> ProjectileID? projectileID
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `weaponDefID` | `WeaponDefID` | да | — |  |
| 2 | `projectileParams` | `ProjectileParams` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `ProjectileID?` | `projectileID` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7514](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7514)

**Регистрация в C++:** `SpawnProjectile` — [rts/Lua/LuaSyncedCtrl.cpp:377](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L377)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SpawnSFX` {#fn-spring-spawnsfx}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SpawnSFX(unitID: UnitID?, sfxID: integer?, posX: number?, posY: number?, posZ: number?, dirX: number?, dirY: number?, dirZ: number?, radius: number?, damage: number?, absolute: boolean?) -> boolean? success
```

Equal to the UnitScript versions of EmitSFX, but takes position and direction arguments (in either unit- or piece-space) instead of a piece index.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID?` | нет | — | (Default: `0`) |
| 2 | `sfxID` | `integer?` | нет | — | (Default: `0`) |
| 3 | `posX` | `number?` | нет | — | (Default: `0`) |
| 4 | `posY` | `number?` | нет | — | (Default: `0`) |
| 5 | `posZ` | `number?` | нет | — | (Default: `0`) |
| 6 | `dirX` | `number?` | нет | — | (Default: `0`) |
| 7 | `dirY` | `number?` | нет | — | (Default: `0`) |
| 8 | `dirZ` | `number?` | нет | — | (Default: `0`) |
| 9 | `radius` | `number?` | нет | `true` | (Default: `0`) |
| 10 | `damage` | `number?` | нет | — | (Default: `0`) |
| 11 | `absolute` | `boolean?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `success` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7800](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7800)

**Регистрация в C++:** `SpawnSFX` — [rts/Lua/LuaSyncedCtrl.cpp:381](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L381)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TransferFeature` {#fn-spring-transferfeature}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TransferFeature(featureID: FeatureID, teamID: TeamID) -> nil
```

Feature Control

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4858](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4858)

**Регистрация в C++:** `TransferFeature` — [rts/Lua/LuaSyncedCtrl.cpp:184](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L184)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TransferTeamMaxUnits` {#fn-spring-transferteammaxunits}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TransferTeamMaxUnits(fromTeamID: TeamID, newTeamID: TeamID, transferAmnt: integer) -> boolean successfulTransfer
```

Transfer capacity of units from one team to another

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `fromTeamID` | `TeamID` | да | — |  |
| 2 | `newTeamID` | `TeamID` | да | — |  |
| 3 | `transferAmnt` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `successfulTransfer` | Whether the max unit limit was successfully transferred. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2056](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2056)

**Регистрация в C++:** `TransferTeamMaxUnits` — [rts/Lua/LuaSyncedCtrl.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L180)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TransferUnit` {#fn-spring-transferunit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TransferUnit(unitID: UnitID, newTeamID: TeamID, given: boolean?, adjustUnitLimit: boolean?) -> boolean successfulTransfer
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `newTeamID` | `TeamID` | да | — |  |
| 3 | `given` | `boolean?` | нет | — | (Default: `true`) if false, the unit is captured. |
| 4 | `adjustUnitLimit` | `boolean?` | нет | `false` | (Default: `false`) if true, also transfer the limit slot |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `successfulTransfer` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1997](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1997)

**Регистрация в C++:** `TransferUnit` — [rts/Lua/LuaSyncedCtrl.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L179)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitAttach` {#fn-spring-unitattach}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitAttach(transporterID: UnitID, passengerID: UnitID, pieceNum: integer, force: boolean?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `transporterID` | `UnitID` | да | — |  |
| 2 | `passengerID` | `UnitID` | да | — |  |
| 3 | `pieceNum` | `integer` | да | — |  |
| 4 | `force` | `boolean?` | нет | `!transporter->unitDef->IsTransportUnit()` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7369](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7369)

**Регистрация в C++:** `UnitAttach` — [rts/Lua/LuaSyncedCtrl.cpp:372](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L372)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitDetach` {#fn-spring-unitdetach}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitDetach(passengerID: UnitID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `passengerID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7411](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7411)

**Регистрация в C++:** `UnitDetach` — [rts/Lua/LuaSyncedCtrl.cpp:373](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L373)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitDetachFromAir` {#fn-spring-unitdetachfromair}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitDetachFromAir(passengerID: UnitID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `passengerID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7433](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7433)

**Регистрация в C++:** `UnitDetachFromAir` — [rts/Lua/LuaSyncedCtrl.cpp:374](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L374)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitFinishCommand` {#fn-spring-unitfinishcommand}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitFinishCommand(unitID: UnitID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6007](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6007)

**Регистрация в C++:** `UnitFinishCommand` — [rts/Lua/LuaSyncedCtrl.cpp:325](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L325)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitWeaponFire` {#fn-spring-unitweaponfire}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitWeaponFire(unitID: UnitID, weaponID: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponID` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7298)

**Регистрация в C++:** `UnitWeaponFire` — [rts/Lua/LuaSyncedCtrl.cpp:367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L367)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitWeaponHoldFire` {#fn-spring-unitweaponholdfire}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitWeaponHoldFire(unitID: UnitID, weaponID: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponID` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7321](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7321)

**Регистрация в C++:** `UnitWeaponHoldFire` — [rts/Lua/LuaSyncedCtrl.cpp:368](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L368)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UseTeamResource` {#fn-spring-useteamresource}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UseTeamResource(teamID: TeamID, type: ResourceName, amount: number) -> boolean hadEnough
```

Consumes metal or energy resources of the specified team.
Counts as usage in post-game graph statistics.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `type` | `ResourceName` | да | — | Resource type. |
| 3 | `amount` | `number` | да | — | Amount of resource to use. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `hadEnough` | True if enough of the resource type was available and was consumed, otherwise false. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1227)

**Регистрация в C++:** `UseTeamResource` — [rts/Lua/LuaSyncedCtrl.cpp:165](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L165)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UseTeamResource` {#fn-spring-useteamresource-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.UseTeamResource(teamID: TeamID, amount: ResourceUsage) -> boolean hadEnough
```

Consumes metal and/or energy resources of the specified team.
Counts as usage in post-game graph statistics.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `amount` | `ResourceUsage` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `hadEnough` | True if enough of the resource type(s) were available and was consumed, otherwise false. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1237)

**Регистрация в C++:** `UseTeamResource` — [rts/Lua/LuaSyncedCtrl.cpp:165](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L165)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UseUnitResource` {#fn-spring-useunitresource}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UseUnitResource(unitID: UnitID, resource: ResourceName, amount: number) -> boolean? okay
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `resource` | `ResourceName` | да | — |  |
| 3 | `amount` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `okay` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4588](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4588)

**Регистрация в C++:** `UseUnitResource` — [rts/Lua/LuaSyncedCtrl.cpp:262](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L262)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UseUnitResource` {#fn-spring-useunitresource-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.UseUnitResource(unitID: UnitID, resources: ResourceUsage) -> boolean? okay
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `resources` | `ResourceUsage` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `okay` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4596](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4596)

**Регистрация в C++:** `UseUnitResource` — [rts/Lua/LuaSyncedCtrl.cpp:262](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L262)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
