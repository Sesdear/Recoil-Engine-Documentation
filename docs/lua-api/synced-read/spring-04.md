<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Synced Read API — GetUnitScriptPiece — ValidUnitID

Функции чтения синхронизированного состояния (LuaRules/Gaia synced, а также доступные в других контекстах через общие модули).

Страниц в группе: 4; функций на странице: 71.

Другие страницы группы: [AreHelperAIsEnabled — GetGroundHeight](spring-01.md) · [GetGroundInfo — GetUnitArmored](spring-02.md) · [GetUnitArrayCentroid — GetUnitScriptPiece](spring-03.md)

---

### `Spring.GetUnitScriptPiece` {#fn-spring-getunitscriptpiece-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GetUnitScriptPiece(unitID: UnitID, scriptPiece: integer) -> integer pieceIndex
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `scriptPiece` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `pieceIndex` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9242](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9242)

**Регистрация в C++:** `GetUnitScriptPiece` — [rts/Lua/LuaSyncedRead.cpp:397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L397)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitSeismicSignature` {#fn-spring-getunitseismicsignature}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitSeismicSignature(unitID: UnitID) -> number? seismicSignature
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `seismicSignature` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3855](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3855)

**Регистрация в C++:** `GetUnitSeismicSignature` — [rts/Lua/LuaSyncedRead.cpp:234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L234)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitSelfDTime` {#fn-spring-getunitselfdtime}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitSelfDTime(unitID: UnitID) -> number? selfDTime
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `selfDTime` | Seconds until the unit self-destructs, `nil` if it is not counting down. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3887](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3887)

**Регистрация в C++:** `GetUnitSelfDTime` — [rts/Lua/LuaSyncedRead.cpp:236](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L236)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitSensorRadius` {#fn-spring-getunitsensorradius}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitSensorRadius(unitID: UnitID, type: string) -> integer? radius
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `type` | `string` | да | — | one of los, airLos, radar, sonar, seismic, radarJammer, sonarJammer |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `radius` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3933](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3933)

**Регистрация в C++:** `GetUnitSensorRadius` — [rts/Lua/LuaSyncedRead.cpp:238](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L238)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitSeparation` {#fn-spring-getunitseparation}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitSeparation(unitID1: UnitID, unitID2: UnitID, direction: boolean?, subtractRadii: boolean?) -> number?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID1` | `UnitID` | да | — |  |
| 2 | `unitID2` | `UnitID` | да | — |  |
| 3 | `direction` | `boolean?` | нет | `false` | (Default: `false`) to subtract from, default unitID1 - unitID2 |
| 4 | `subtractRadii` | `boolean?` | нет | `false` | (Default: `false`) whether units radii should be subtracted from the total |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5981](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5981)

**Регистрация в C++:** `GetUnitSeparation` — [rts/Lua/LuaSyncedRead.cpp:279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L279)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitShieldState` {#fn-spring-getunitshieldstate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitShieldState(unitID: UnitID, weaponNum: integer?) -> integer isEnabled, number currentPower
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer?` | нет | `-1` | Optional if the unit has just one shield |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `isEnabled` | Warning, number not boolean. 0 or 1 |
| `number` | `currentPower` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5054](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5054)

**Регистрация в C++:** `GetUnitShieldState` — [rts/Lua/LuaSyncedRead.cpp:262](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L262)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitsInBox` {#fn-spring-getunitsinbox}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitsInBox(xmin: number, ymin: number, zmin: number, xmax: number, ymax: number, zmax: number, allegiance: integer?) -> UnitID[] unitIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `xmin` | `number` | да | — |  |
| 2 | `ymin` | `number` | да | — |  |
| 3 | `zmin` | `number` | да | — |  |
| 4 | `xmax` | `number` | да | — |  |
| 5 | `ymax` | `number` | да | — |  |
| 6 | `zmax` | `number` | да | — |  |
| 7 | `allegiance` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3032](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3032)

**Регистрация в C++:** `GetUnitsInBox` — [rts/Lua/LuaSyncedRead.cpp:192](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L192)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitsInCylinder` {#fn-spring-getunitsincylinder}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitsInCylinder(x: number, z: number, radius: number, teamID: TeamID?) -> UnitID[] unitIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `radius` | `number` | да | — |  |
| 4 | `teamID` | `TeamID?` | нет | — | filter by team, defaults to all units |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3077](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3077)

**Регистрация в C++:** `GetUnitsInCylinder` — [rts/Lua/LuaSyncedRead.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L195)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitsInPlanes` {#fn-spring-getunitsinplanes}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitsInPlanes(planes: Plane[], allegiance: integer?) -> UnitID[] unitIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `planes` | `Plane[]` | да | — |  |
| 2 | `allegiance` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3185](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3185)

**Регистрация в C++:** `GetUnitsInPlanes` — [rts/Lua/LuaSyncedRead.cpp:193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L193)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitsInRectangle` {#fn-spring-getunitsinrectangle}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitsInRectangle(xmin: number, zmin: number, xmax: number, zmax: number, allegiance: integer?) -> UnitID[] unitIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `xmin` | `number` | да | — |  |
| 2 | `zmin` | `number` | да | — |  |
| 3 | `xmax` | `number` | да | — |  |
| 4 | `zmax` | `number` | да | — |  |
| 5 | `allegiance` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2986](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2986)

**Регистрация в C++:** `GetUnitsInRectangle` — [rts/Lua/LuaSyncedRead.cpp:191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L191)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitsInSphere` {#fn-spring-getunitsinsphere}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitsInSphere(x: number, y: number, z: number, radius: number) -> UnitID[] unitIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |
| 4 | `radius` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3118](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3118)

**Регистрация в C++:** `GetUnitsInSphere` — [rts/Lua/LuaSyncedRead.cpp:194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L194)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitStates` {#fn-spring-getunitstates}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitStates(unitID: UnitID, retTable?: false, binState?: true, amtState?: true) -> number fireState, number moveState, number autorepairlevel, boolean repeat, boolean cloak, boolean active, boolean trajectory, boolean? autoLand, boolean? loopbackAttack
```

Gets various states for the given unit.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `retTable` | `false` | нет | `true` | Return a table instead of multiple values. Defaults to `true` |
| 3 | `binState` | `true` | нет | `retTable` | Include binary state (activated, etc)? Defaults to `retTable` |
| 4 | `amtState` | `true` | нет | `retTable` | Include Air/Hover MoveType state if available? Defaults to `retTable` |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `fireState` |  |
| `number` | `moveState` |  |
| `number` | `autorepairlevel` | `-1` if not set |
| `boolean` | `repeat` |  |
| `boolean` | `cloak` |  |
| `boolean` | `active` |  |
| `boolean` | `trajectory` |  |
| `boolean?` | `autoLand` |  |
| `boolean?` | `loopbackAttack` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3692](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3692)

**Регистрация в C++:** `GetUnitStates` — [rts/Lua/LuaSyncedRead.cpp:230](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L230)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitStockpile` {#fn-spring-getunitstockpile}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitStockpile(unitID: UnitID) -> integer? numStockpiled, integer? numStockpileQued, number? buildPercent
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `numStockpiled` |  |
| `integer?` | `numStockpileQued` |  |
| `number?` | `buildPercent` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3909](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3909)

**Регистрация в C++:** `GetUnitStockpile` — [rts/Lua/LuaSyncedRead.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L237)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitStorage` {#fn-spring-getunitstorage}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitStorage(unitID: UnitID) -> number metalStorage, number energyStorage
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `metalStorage` | Unit's metal storage |
| `number` | `energyStorage` | Unit's energy storage |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:4305](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4305)

**Регистрация в C++:** `GetUnitStorage` — [rts/Lua/LuaSyncedRead.cpp:224](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L224)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitTeam` {#fn-spring-getunitteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitTeam(unitID: UnitID) -> TeamID?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `TeamID?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:4111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4111)

**Регистрация в C++:** `GetUnitTeam` — [rts/Lua/LuaSyncedRead.cpp:215](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L215)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitTooltip` {#fn-spring-getunittooltip}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitTooltip(unitID: UnitID) -> string?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:4013](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4013)

**Регистрация в C++:** `GetUnitTooltip` — [rts/Lua/LuaSyncedRead.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L212)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitTransporter` {#fn-spring-getunittransporter}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitTransporter(unitID: UnitID) -> UnitID? transportUnitID
```

Get the transport carrying the unit

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID?` | `transportUnitID` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5002](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5002)

**Регистрация в C++:** `GetUnitTransporter` — [rts/Lua/LuaSyncedRead.cpp:260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L260)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitTravel` {#fn-spring-getunittravel}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
Spring.GetUnitTravel() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:273](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L273)

**Регистрация в C++:** `GetUnitTravel` — [rts/Lua/LuaSyncedRead.cpp:273](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L273)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitVectors` {#fn-spring-getunitvectors}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitVectors(unitID: UnitID) -> float3? front, float3 up, float3 right
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `float3?` | `front` |  |
| `float3` | `up` |  |
| `float3` | `right` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:4509](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4509)

**Регистрация в C++:** `GetUnitVectors` — [rts/Lua/LuaSyncedRead.cpp:246](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L246)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitVelocity` {#fn-spring-getunitvelocity}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitVelocity(unitID: UnitID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:4612](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4612)

**Регистрация в C++:** `GetUnitVelocity` — [rts/Lua/LuaSyncedRead.cpp:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L250)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponCanFire` {#fn-spring-getunitweaponcanfire}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitWeaponCanFire(unitID: UnitID, weaponNum: integer, ignoreAngleGood: boolean?, ignoreTargetType: boolean?, ignoreRequestedDir: boolean?) -> boolean canFire
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `ignoreAngleGood` | `boolean?` | нет | `false` |  |
| 4 | `ignoreTargetType` | `boolean?` | нет | `false` |  |
| 5 | `ignoreRequestedDir` | `boolean?` | нет | `false` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `canFire` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5748](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5748)

**Регистрация в C++:** `GetUnitWeaponCanFire` — [rts/Lua/LuaSyncedRead.cpp:271](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L271)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponDamages` {#fn-spring-getunitweapondamages}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitWeaponDamages(unitID: UnitID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5399](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5399)

**Регистрация в C++:** `GetUnitWeaponDamages` — [rts/Lua/LuaSyncedRead.cpp:265](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L265)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponHaveFreeLineOfFire` {#fn-spring-getunitweaponhavefreelineoffire}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitWeaponHaveFreeLineOfFire(unitID: UnitID, weaponNum: integer, targetID: UnitID) -> boolean haveFreeLineOfFire
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `targetID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `haveFreeLineOfFire` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5645](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5645)

**Регистрация в C++:** `GetUnitWeaponHaveFreeLineOfFire` — [rts/Lua/LuaSyncedRead.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L270)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponHaveFreeLineOfFire` {#fn-spring-getunitweaponhavefreelineoffire-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GetUnitWeaponHaveFreeLineOfFire(unitID: UnitID, weaponNum: integer, srcPosX: number, srcPosY: number, srcPosZ: number) -> boolean haveFreeLineOfFire
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `srcPosX` | `number` | да | — |  |
| 4 | `srcPosY` | `number` | да | — |  |
| 5 | `srcPosZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `haveFreeLineOfFire` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5653](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5653)

**Регистрация в C++:** `GetUnitWeaponHaveFreeLineOfFire` — [rts/Lua/LuaSyncedRead.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L270)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponHaveFreeLineOfFire` {#fn-spring-getunitweaponhavefreelineoffire-3}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 3**

```lua
Spring.GetUnitWeaponHaveFreeLineOfFire(unitID: UnitID, weaponNum: integer, srcPosX: number, srcPosY: number, srcPosZ: number, targetID: UnitID) -> boolean haveFreeLineOfFire
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `srcPosX` | `number` | да | — |  |
| 4 | `srcPosY` | `number` | да | — |  |
| 5 | `srcPosZ` | `number` | да | — |  |
| 6 | `targetID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `haveFreeLineOfFire` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5663](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5663)

**Регистрация в C++:** `GetUnitWeaponHaveFreeLineOfFire` — [rts/Lua/LuaSyncedRead.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L270)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponHaveFreeLineOfFire` {#fn-spring-getunitweaponhavefreelineoffire-4}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 4**

```lua
Spring.GetUnitWeaponHaveFreeLineOfFire(unitID: UnitID, weaponNum: integer, srcPosX: number, srcPosY: number, srcPosZ: number, tgtPosX: number, tgtPosY: number, tgtPosZ: number) -> boolean haveFreeLineOfFire
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `srcPosX` | `number` | да | — |  |
| 4 | `srcPosY` | `number` | да | — |  |
| 5 | `srcPosZ` | `number` | да | — |  |
| 6 | `tgtPosX` | `number` | да | — |  |
| 7 | `tgtPosY` | `number` | да | — |  |
| 8 | `tgtPosZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `haveFreeLineOfFire` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5674](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5674)

**Регистрация в C++:** `GetUnitWeaponHaveFreeLineOfFire` — [rts/Lua/LuaSyncedRead.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L270)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponState` {#fn-spring-getunitweaponstate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitWeaponState(unitID: UnitID, weaponNum: integer, stateName: string?) -> number stateValue
```

Check the state of a unit's weapon

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `stateName` | `string?` | нет | `""` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `stateValue` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5189](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5189)

**Регистрация в C++:** `GetUnitWeaponState` — [rts/Lua/LuaSyncedRead.cpp:264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L264)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponTarget` {#fn-spring-getunitweapontarget}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitWeaponTarget(unitID: UnitID, weaponNum: integer) -> 0 TargetType, boolean isUserTarget
```

Checks a weapon's target

Note that this doesn't need to reflect the unit's Attack orders or such, and
that weapons can aim individually unless slaved.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `0` | `TargetType` | none |
| `boolean` | `isUserTarget` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5786](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5786)

**Регистрация в C++:** `GetUnitWeaponTarget` — [rts/Lua/LuaSyncedRead.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L272)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponTarget` {#fn-spring-getunitweapontarget-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GetUnitWeaponTarget(unitID: UnitID, weaponNum: integer) -> 1 TargetType, boolean isUserTarget, UnitID targetUnitID
```

Checks a weapon's target

Note that this doesn't need to reflect the unit's Attack orders or such, and
that weapons can aim individually unless slaved.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `1` | `TargetType` | unit |
| `boolean` | `isUserTarget` |  |
| `UnitID` | `targetUnitID` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5798)

**Регистрация в C++:** `GetUnitWeaponTarget` — [rts/Lua/LuaSyncedRead.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L272)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponTarget` {#fn-spring-getunitweapontarget-3}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 3**

```lua
Spring.GetUnitWeaponTarget(unitID: UnitID, weaponNum: integer) -> 2 TargetType, boolean isUserTarget, float3 targetPosition
```

Checks a weapon's target

Note that this doesn't need to reflect the unit's Attack orders or such, and
that weapons can aim individually unless slaved.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `2` | `TargetType` | position |
| `boolean` | `isUserTarget` |  |
| `float3` | `targetPosition` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5811](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5811)

**Регистрация в C++:** `GetUnitWeaponTarget` — [rts/Lua/LuaSyncedRead.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L272)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponTarget` {#fn-spring-getunitweapontarget-4}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 4**

```lua
Spring.GetUnitWeaponTarget(unitID: UnitID, weaponNum: integer) -> 3 TargetType, boolean isUserTarget, ProjectileID targetProjectileId
```

Checks a weapon's target

Note that this doesn't need to reflect the unit's Attack orders or such, and
that weapons can aim individually unless slaved.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `3` | `TargetType` | projectileID |
| `boolean` | `isUserTarget` |  |
| `ProjectileID` | `targetProjectileId` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5824](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5824)

**Регистрация в C++:** `GetUnitWeaponTarget` — [rts/Lua/LuaSyncedRead.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L272)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponTestRange` {#fn-spring-getunitweapontestrange}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitWeaponTestRange(unitID: UnitID, weaponNum: integer, targetID?: UnitID) -> boolean inRange
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `targetID` | `UnitID` | нет | `0.0f` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inRange` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5594](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5594)

**Регистрация в C++:** `GetUnitWeaponTestRange` — [rts/Lua/LuaSyncedRead.cpp:269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L269)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponTestRange` {#fn-spring-getunitweapontestrange-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GetUnitWeaponTestRange(unitID: UnitID, weaponNum: integer, posX?: number, posY?: number, posZ?: number) -> boolean inRange
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `posX` | `number` | нет | `0.0f` |  |
| 4 | `posY` | `number` | нет | `0.0f` |  |
| 5 | `posZ` | `number` | нет | `0.0f` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inRange` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5602](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5602)

**Регистрация в C++:** `GetUnitWeaponTestRange` — [rts/Lua/LuaSyncedRead.cpp:269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L269)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponTestTarget` {#fn-spring-getunitweapontesttarget}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitWeaponTestTarget(unitID: UnitID, weaponID: integer, targetUnitID?: UnitID) -> boolean validTarget
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponID` | `integer` | да | — | weapon number (1-based Lua index) |
| 3 | `targetUnitID` | `UnitID` | нет | `0.0f` | enemy unit to test (when fewer than five arguments) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `validTarget` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5543](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5543)

**Регистрация в C++:** `GetUnitWeaponTestTarget` — [rts/Lua/LuaSyncedRead.cpp:268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L268)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponTestTarget` {#fn-spring-getunitweapontesttarget-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GetUnitWeaponTestTarget(unitID: UnitID, weaponID: integer, targetX?: number, targetY?: number, targetZ?: number) -> boolean validTarget
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponID` | `integer` | да | — | weapon number (1-based Lua index) |
| 3 | `targetX` | `number` | нет | `0.0f` | world X to test (with `targetY`, `targetZ`; used when at least five arguments are passed) |
| 4 | `targetY` | `number` | нет | `0.0f` |  |
| 5 | `targetZ` | `number` | нет | `0.0f` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `validTarget` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5551](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5551)

**Регистрация в C++:** `GetUnitWeaponTestTarget` — [rts/Lua/LuaSyncedRead.cpp:268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L268)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponTryTarget` {#fn-spring-getunitweapontrytarget}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitWeaponTryTarget(unitID: UnitID, weaponNum: integer, targetID?: UnitID) -> boolean canTarget
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `targetID` | `UnitID` | нет | `0.0f` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `canTarget` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5485)

**Регистрация в C++:** `GetUnitWeaponTryTarget` — [rts/Lua/LuaSyncedRead.cpp:267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L267)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponTryTarget` {#fn-spring-getunitweapontrytarget-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GetUnitWeaponTryTarget(unitID: UnitID, weaponNum: integer, posX?: number, posY?: number, posZ?: number) -> boolean canTarget
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — |  |
| 3 | `posX` | `number` | нет | `0.0f` |  |
| 4 | `posY` | `number` | нет | `0.0f` |  |
| 5 | `posZ` | `number` | нет | `0.0f` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `canTarget` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5493](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5493)

**Регистрация в C++:** `GetUnitWeaponTryTarget` — [rts/Lua/LuaSyncedRead.cpp:267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L267)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWeaponVectors` {#fn-spring-getunitweaponvectors}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitWeaponVectors(unitID: UnitID, weaponNum: integer) -> number? posX, number posY, number posZ, number dirX, number dirY, number dirZ
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponNum` | `integer` | да | — | 1-indexed weapon number |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `posX` |  |
| `number` | `posY` |  |
| `number` | `posZ` |  |
| `number` | `dirX` |  |
| `number` | `dirY` |  |
| `number` | `dirZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:5438](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5438)

**Регистрация в C++:** `GetUnitWeaponVectors` — [rts/Lua/LuaSyncedRead.cpp:266](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L266)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitWorkerTask` {#fn-spring-getunitworkertask}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitWorkerTask(unitID: UnitID) -> integer cmdID, integer targetID
```

Checks a builder's current task

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `cmdID` | of the relevant command |
| `integer` | `targetID` | if applicable (all except RESTORE) |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:4728](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4728)

**Регистрация в C++:** `GetUnitWorkerTask` — [rts/Lua/LuaSyncedRead.cpp:253](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L253)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetVectorFromHeading` {#fn-spring-getvectorfromheading}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetVectorFromHeading(heading: integer) -> number x, number z
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `heading` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `x` |  |
| `number` | `z` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1408](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1408)

**Регистрация в C++:** `GetVectorFromHeading` — [rts/Lua/LuaSyncedRead.cpp:145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L145)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetWaterLevel` {#fn-spring-getwaterlevel}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetWaterLevel(x: number, z: number) -> number waterLevel
```

Get water level in a specific position

Water is currently a flat plane, so this returns the same value regardless of XZ.
However water may become more dynamic at some point so by using this you are future-proof.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `waterLevel` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7882](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7882)

**Регистрация в C++:** `GetWaterLevel` — [rts/Lua/LuaSyncedRead.cpp:358](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L358)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetWaterPlaneLevel` {#fn-spring-getwaterplanelevel}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetWaterPlaneLevel() -> number waterPlaneLevel
```

Get water plane height

Water may at some point become shaped (rivers etc) but for now it is always a flat plane.
Use this function instead of GetWaterLevel to denote you are relying on that assumption.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `waterPlaneLevel` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7867](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7867)

**Регистрация в C++:** `GetWaterPlaneLevel` — [rts/Lua/LuaSyncedRead.cpp:357](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L357)

**См. также:** `Spring.GetWaterLevel`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetWind` {#fn-spring-getwind}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetWind() -> number windSpeedX, number windSpeedY, number windSpeedZ, number windStrength, number windDirX, number windDirY, number windDirZ
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `windSpeedX` |  |
| `number` | `windSpeedY` | (Always 0) |
| `number` | `windSpeedZ` |  |
| `number` | `windStrength` | (Length of windSpeed) |
| `number` | `windDirX` | (Normalized windSpeed) |
| `number` | `windDirY` | (Always 0) |
| `number` | `windDirZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:963](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L963)

**Регистрация в C++:** `GetWind` — [rts/Lua/LuaSyncedRead.cpp:142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L142)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.InitPathNodeCostsArray` {#fn-spring-initpathnodecostsarray}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.InitPathNodeCostsArray(overlayIndex: integer, sizeX: integer, sizeZ: integer) -> boolean success
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `overlayIndex` | `integer` | да | — |  |
| 2 | `sizeX` | `integer` | да | — |  |
| 3 | `sizeZ` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaPathFinder.cpp:265](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L265)

**Регистрация в C++:** `InitPathNodeCostsArray` — [rts/Lua/LuaPathFinder.cpp:66](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L66)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsCheatingEnabled` {#fn-spring-ischeatingenabled}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsCheatingEnabled() -> boolean enabled
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:779](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L779)

**Регистрация в C++:** `IsCheatingEnabled` — [rts/Lua/LuaSyncedRead.cpp:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L114)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsDevLuaEnabled` {#fn-spring-isdevluaenabled}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsDevLuaEnabled() -> boolean enabled
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:807](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L807)

**Регистрация в C++:** `IsDevLuaEnabled` — [rts/Lua/LuaSyncedRead.cpp:116](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L116)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsEditDefsEnabled` {#fn-spring-iseditdefsenabled}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsEditDefsEnabled() -> boolean enabled
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:820](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L820)

**Регистрация в C++:** `IsEditDefsEnabled` — [rts/Lua/LuaSyncedRead.cpp:117](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L117)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsGameOver` {#fn-spring-isgameover}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsGameOver() -> boolean isGameOver
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `isGameOver` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:891](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L891)

**Регистрация в C++:** `IsGameOver` — [rts/Lua/LuaSyncedRead.cpp:123](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L123)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsGodModeEnabled` {#fn-spring-isgodmodeenabled}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsGodModeEnabled() -> boolean enabled
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:792](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L792)

**Регистрация в C++:** `IsGodModeEnabled` — [rts/Lua/LuaSyncedRead.cpp:115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L115)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsNoCostEnabled` {#fn-spring-isnocostenabled}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsNoCostEnabled() -> boolean enabled
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:833](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L833)

**Регистрация в C++:** `IsNoCostEnabled` — [rts/Lua/LuaSyncedRead.cpp:118](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L118)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsPosInAirLos` {#fn-spring-isposinairlos}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsPosInAirLos(posX: number, posY: number, posZ: number, allyTeamID: AllyTeamID?) -> boolean
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `posX` | `number` | да | — |  |
| 2 | `posY` | `number` | да | — |  |
| 3 | `posZ` | `number` | да | — |  |
| 4 | `allyTeamID` | `AllyTeamID?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8519](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8519)

**Регистрация в C++:** `IsPosInAirLos` — [rts/Lua/LuaSyncedRead.cpp:379](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L379)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsPosInLos` {#fn-spring-isposinlos}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsPosInLos(posX: number, posY: number, posZ: number, allyTeamID: AllyTeamID?) -> boolean
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `posX` | `number` | да | — |  |
| 2 | `posY` | `number` | да | — |  |
| 3 | `posZ` | `number` | да | — |  |
| 4 | `allyTeamID` | `AllyTeamID?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8467](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8467)

**Регистрация в C++:** `IsPosInLos` — [rts/Lua/LuaSyncedRead.cpp:377](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L377)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsPosInMap` {#fn-spring-isposinmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsPosInMap(x: number, z: number) -> boolean inPlayArea, boolean inMap
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inPlayArea` | whether the position is in the active play area |
| `boolean` | `inMap` | whether the position is in the full map area (currently this is the same as above) |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7809](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7809)

**Регистрация в C++:** `IsPosInMap` — [rts/Lua/LuaSyncedRead.cpp:356](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L356)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsPosInRadar` {#fn-spring-isposinradar}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsPosInRadar(posX: number, posY: number, posZ: number, allyTeamID: AllyTeamID?) -> boolean
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `posX` | `number` | да | — |  |
| 2 | `posY` | `number` | да | — |  |
| 3 | `posZ` | `number` | да | — |  |
| 4 | `allyTeamID` | `AllyTeamID?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8493](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8493)

**Регистрация в C++:** `IsPosInRadar` — [rts/Lua/LuaSyncedRead.cpp:378](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L378)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsUnitInAirLos` {#fn-spring-isunitinairlos}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsUnitInAirLos(unitID: UnitID, allyTeamID: AllyTeamID?) -> boolean inAirLos
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `allyTeamID` | `AllyTeamID?` | нет | — | defaults to the calling widget/gadget's ally team |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inAirLos` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8627](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8627)

**Регистрация в C++:** `IsUnitInAirLos` — [rts/Lua/LuaSyncedRead.cpp:381](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L381)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsUnitInJammer` {#fn-spring-isunitinjammer}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsUnitInJammer(unitID: UnitID, allyTeamID: AllyTeamID) -> boolean inJammer
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `allyTeamID` | `AllyTeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inJammer` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8675](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8675)

**Регистрация в C++:** `IsUnitInJammer` — [rts/Lua/LuaSyncedRead.cpp:383](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L383)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsUnitInLos` {#fn-spring-isunitinlos}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsUnitInLos(unitID: UnitID, allyTeamID: AllyTeamID?) -> boolean inLos
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `allyTeamID` | `AllyTeamID?` | нет | — | defaults to the calling widget/gadget's ally team |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inLos` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8603](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8603)

**Регистрация в C++:** `IsUnitInLos` — [rts/Lua/LuaSyncedRead.cpp:380](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L380)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsUnitInRadar` {#fn-spring-isunitinradar}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsUnitInRadar(unitID: UnitID, allyTeamID: AllyTeamID?) -> boolean inRadar
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `allyTeamID` | `AllyTeamID?` | нет | — | defaults to the calling widget/gadget's ally team |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inRadar` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8651](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8651)

**Регистрация в C++:** `IsUnitInRadar` — [rts/Lua/LuaSyncedRead.cpp:382](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L382)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.Pos2BuildPos` {#fn-spring-pos2buildpos}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.Pos2BuildPos(unitDefID: UnitDefID, posX: number, posY: number, posZ: number, buildFacing: number?) -> number buildPosX, number buildPosY, number buildPosZ
```

Snaps a position to the building grid

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDefID` | `UnitDefID` | да | — |  |
| 2 | `posX` | `number` | да | — |  |
| 3 | `posY` | `number` | да | — |  |
| 4 | `posZ` | `number` | да | — |  |
| 5 | `buildFacing` | `number?` | нет | `FACING_SOUTH` | (Default: `0`) one of SOUTH = 0, EAST = 1, NORTH = 2, WEST  = 3 |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `buildPosX` |  |
| `number` | `buildPosY` |  |
| `number` | `buildPosZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8330)

**Регистрация в C++:** `Pos2BuildPos` — [rts/Lua/LuaSyncedRead.cpp:373](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L373)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RequestPath` {#fn-spring-requestpath}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.RequestPath(moveID: integer|string, startX: number, startY: number, startZ: number, endX: number, endY: number, endZ: number, radius: number?) -> userdata? path
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `moveID` | `integer\|string` | да | — |  |
| 2 | `startX` | `number` | да | — |  |
| 3 | `startY` | `number` | да | — |  |
| 4 | `startZ` | `number` | да | — |  |
| 5 | `endX` | `number` | да | — |  |
| 6 | `endY` | `number` | да | — |  |
| 7 | `endZ` | `number` | да | — |  |
| 8 | `radius` | `number?` | нет | `8.0f` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `userdata?` | `path` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaPathFinder.cpp:214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L214)

**Регистрация в C++:** `RequestPath` — [rts/Lua/LuaPathFinder.cpp:65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L65)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetPathNodeCost` {#fn-spring-setpathnodecost}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetPathNodeCost(overlayIndex: integer, costIndex: integer, cost: number) -> boolean success
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `overlayIndex` | `integer` | да | — |  |
| 2 | `costIndex` | `integer` | да | — | 0-based index in the overlay |
| 3 | `cost` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaPathFinder.cpp:407](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L407)

**Регистрация в C++:** `SetPathNodeCost` — [rts/Lua/LuaPathFinder.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L70)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetPathNodeCosts` {#fn-spring-setpathnodecosts}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetPathNodeCosts(overlayIndex: integer) -> boolean success
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `overlayIndex` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaPathFinder.cpp:342](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L342)

**Регистрация в C++:** `SetPathNodeCosts` — [rts/Lua/LuaPathFinder.cpp:68](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L68)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TestBuildOrder` {#fn-spring-testbuildorder}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TestBuildOrder(unitDefID: UnitDefID, x: number, y: number, z: number, facing: Facing) -> BuildOrderBlockedStatus blocking, FeatureID? featureID
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDefID` | `UnitDefID` | да | — |  |
| 2 | `x` | `number` | да | — |  |
| 3 | `y` | `number` | да | — |  |
| 4 | `z` | `number` | да | — |  |
| 5 | `facing` | `Facing` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `BuildOrderBlockedStatus` | `blocking` |  |
| `FeatureID?` | `featureID` | A reclaimable feature in the way. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8218](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8218)

**Регистрация в C++:** `TestBuildOrder` — [rts/Lua/LuaSyncedRead.cpp:371](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L371)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TestBuildOrderOverlap` {#fn-spring-testbuildorderoverlap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TestBuildOrderOverlap(queuedBuild: BuildOrderSpec, proposedBuild: BuildOrderSpec) -> boolean overlaps, boolean cancels
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `queuedBuild` | `BuildOrderSpec` | да | — |  |
| 2 | `proposedBuild` | `BuildOrderSpec` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `overlaps` | Whether the builds conflict under the queued-build overlap rules. |
| `boolean` | `cancels` | Whether the proposed build would cancel the earlier queued build. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8303](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8303)

**Регистрация в C++:** `TestBuildOrderOverlap` — [rts/Lua/LuaSyncedRead.cpp:372](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L372)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TestMoveOrder` {#fn-spring-testmoveorder}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TestMoveOrder(unitDefID: UnitDefID, posX: number, posY: number, posZ: number, dirX: number?, dirY: number?, dirZ: number?, testTerrain: boolean?, testObjects: boolean?, centerOnly: boolean?) -> boolean
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDefID` | `UnitDefID` | да | — |  |
| 2 | `posX` | `number` | да | — |  |
| 3 | `posY` | `number` | да | — |  |
| 4 | `posZ` | `number` | да | — |  |
| 5 | `dirX` | `number?` | нет | `0.0f` | (Default: `0.0`) |
| 6 | `dirY` | `number?` | нет | `0.0f` | (Default: `0.0`) |
| 7 | `dirZ` | `number?` | нет | `0.0f` | (Default: `0.0`) |
| 8 | `testTerrain` | `boolean?` | нет | `true` | (Default: `true`) |
| 9 | `testObjects` | `boolean?` | нет | `true` | (Default: `true`) |
| 10 | `centerOnly` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8153](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8153)

**Регистрация в C++:** `TestMoveOrder` — [rts/Lua/LuaSyncedRead.cpp:370](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L370)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TraceRayBetweenPositions` {#fn-spring-traceraybetweenpositions}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TraceRayBetweenPositions(startX: number, startY: number, startZ: number, endX: number, endY: number, endZ: number, type: string) -> table[] hits
```

Traces a ray between two positions

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `startX` | `number` | да | — |  |
| 2 | `startY` | `number` | да | — |  |
| 3 | `startZ` | `number` | да | — |  |
| 4 | `endX` | `number` | да | — |  |
| 5 | `endY` | `number` | да | — |  |
| 6 | `endZ` | `number` | да | — |  |
| 7 | `type` | `string` | да | — | Object type to test: `"unit"`, `"feature"`, or `"both"` |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table[]` | `hits` | Array of `{hitLength, objectID, objectType}` entries |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9420](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9420)

**Регистрация в C++:** `TraceRayBetweenPositions` — [rts/Lua/LuaSyncedRead.cpp:412](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L412)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TraceRayGroundBetweenPositions` {#fn-spring-traceraygroundbetweenpositions}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TraceRayGroundBetweenPositions(startX: number, startY: number, startZ: number, endX: number, endY: number, endZ: number, testWater: boolean?) -> number rayLength, number posX, number posY, number posZ
```

Checks for a ground collision between two positions

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `startX` | `number` | да | — |  |
| 2 | `startY` | `number` | да | — |  |
| 3 | `startZ` | `number` | да | — |  |
| 4 | `endX` | `number` | да | — |  |
| 5 | `endY` | `number` | да | — |  |
| 6 | `endZ` | `number` | да | — |  |
| 7 | `testWater` | `boolean?` | нет | `true` | (Default: `true`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `rayLength` |  |
| `number` | `posX` |  |
| `number` | `posY` |  |
| `number` | `posZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9490](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9490)

**Регистрация в C++:** `TraceRayGroundBetweenPositions` — [rts/Lua/LuaSyncedRead.cpp:410](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L410)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TraceRayGroundInDirection` {#fn-spring-traceraygroundindirection}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TraceRayGroundInDirection(posX: number, posY: number, posZ: number, dirX: number, dirY: number, dirZ: number, maxLength: number?, testWater: boolean?) -> number? rayLength, number? posX, number? posY, number? posZ
```

Checks for a ground collision in given direction

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `posX` | `number` | да | — |  |
| 2 | `posY` | `number` | да | — |  |
| 3 | `posZ` | `number` | да | — |  |
| 4 | `dirX` | `number` | да | — |  |
| 5 | `dirY` | `number` | да | — |  |
| 6 | `dirZ` | `number` | да | — |  |
| 7 | `maxLength` | `number?` | нет | `999999.f` | (Default: `999999`) |
| 8 | `testWater` | `boolean?` | нет | `true` | (Default: `true`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `rayLength` |  |
| `number?` | `posX` |  |
| `number?` | `posY` |  |
| `number?` | `posZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9460](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9460)

**Регистрация в C++:** `TraceRayGroundInDirection` — [rts/Lua/LuaSyncedRead.cpp:409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L409)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TraceRayInDirection` {#fn-spring-tracerayindirection}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TraceRayInDirection(posX: number, posY: number, posZ: number, dirX: number, dirY: number, dirZ: number, maxLength?: number, type: string) -> table[] hits
```

Traces a ray from a position in a direction

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `posX` | `number` | да | — |  |
| 2 | `posY` | `number` | да | — |  |
| 3 | `posZ` | `number` | да | — |  |
| 4 | `dirX` | `number` | да | — |  |
| 5 | `dirY` | `number` | да | — |  |
| 6 | `dirZ` | `number` | да | — |  |
| 7 | `maxLength` | `number` | нет | `999999.f` |  |
| 8 | `type` | `string` | да | — | Object type to test: `"unit"`, `"feature"`, or `"both"` |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table[]` | `hits` | Array of `{hitLength, objectID, objectType}` entries |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9394](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9394)

**Регистрация в C++:** `TraceRayInDirection` — [rts/Lua/LuaSyncedRead.cpp:411](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L411)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ValidFeatureID` {#fn-spring-validfeatureid}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ValidFeatureID(featureID: FeatureID) -> boolean
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6919](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6919)

**Регистрация в C++:** `ValidFeatureID` — [rts/Lua/LuaSyncedRead.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L180)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ValidUnitID` {#fn-spring-validunitid}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ValidUnitID(unitID: UnitID) -> boolean
```

Get whether a unitID is valid

Dead units are not valid.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3662)

**Регистрация в C++:** `ValidUnitID` — [rts/Lua/LuaSyncedRead.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L179)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
