<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Synced Read API — GetGroundInfo — GetUnitArmored

Функции чтения синхронизированного состояния (LuaRules/Gaia synced, а также доступные в других контекстах через общие модули).

Страниц в группе: 4; функций на странице: 72.

Другие страницы группы: [AreHelperAIsEnabled — GetGroundHeight](spring-01.md) · [GetUnitArrayCentroid — GetUnitScriptPiece](spring-03.md) · [GetUnitScriptPiece — ValidUnitID](spring-04.md)

---

### `Spring.GetGroundInfo` {#fn-spring-getgroundinfo}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGroundInfo(x: number, z: number) -> integer ix, integer iz, integer terrainTypeIndex, string name, number metalExtraction, number hardness, number tankSpeed, number kbotSpeed, number hoverSpeed, number shipSpeed, boolean receiveTracks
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
| `integer` | `ix` |  |
| `integer` | `iz` |  |
| `integer` | `terrainTypeIndex` |  |
| `string` | `name` |  |
| `number` | `metalExtraction` |  |
| `number` | `hardness` |  |
| `number` | `tankSpeed` |  |
| `number` | `kbotSpeed` |  |
| `number` | `hoverSpeed` |  |
| `number` | `shipSpeed` |  |
| `boolean` | `receiveTracks` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7949](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7949)

**Регистрация в C++:** `GetGroundInfo` — [rts/Lua/LuaSyncedRead.cpp:362](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L362)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGroundNormal` {#fn-spring-getgroundnormal}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGroundNormal(x: number, z: number, smoothed: boolean?) -> number normalX, number normalY, number normalZ, number slope
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `smoothed` | `boolean?` | нет | `false` | (Default: `false`) raw or smoothed center normal |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `normalX` |  |
| `number` | `normalY` |  |
| `number` | `normalZ` |  |
| `number` | `slope` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7919](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7919)

**Регистрация в C++:** `GetGroundNormal` — [rts/Lua/LuaSyncedRead.cpp:361](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L361)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGroundOrigHeight` {#fn-spring-getgroundorigheight}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGroundOrigHeight(x: number, z: number) -> number
```

Get ground height as it was at game start

Returns the original height before the ground got deformed

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7901](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7901)

**Регистрация в C++:** `GetGroundOrigHeight` — [rts/Lua/LuaSyncedRead.cpp:360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L360)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetHeadingFromFacing` {#fn-spring-getheadingfromfacing}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetHeadingFromFacing(facing: FacingInteger) -> integer heading
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `facing` | `FacingInteger` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `heading` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1437](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1437)

**Регистрация в C++:** `GetHeadingFromFacing` — [rts/Lua/LuaSyncedRead.cpp:146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L146)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetHeadingFromVector` {#fn-spring-getheadingfromvector}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetHeadingFromVector(x: number, z: number) -> integer heading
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
| `integer` | `heading` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1389](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1389)

**Регистрация в C++:** `GetHeadingFromVector` — [rts/Lua/LuaSyncedRead.cpp:144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L144)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetMapOption` {#fn-spring-getmapoption}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetMapOption(mapOption: string) -> string value
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `mapOption` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `value` | Value of `modOption`. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1332](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1332)

**Регистрация в C++:** `GetMapOption` — [rts/Lua/LuaSyncedRead.cpp:136](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L136)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetMapOptions` {#fn-spring-getmapoptions}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetMapOptions() -> table<string, string> mapOptions
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<string, string>` | `mapOptions` | Table with options names as keys and values as values. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1344](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1344)

**Регистрация в C++:** `LuaSyncedRead::GetMapOptions` — [rts/Lua/LuaIntro.cpp:258](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L258); `GetMapOptions` — [rts/Lua/LuaSyncedRead.cpp:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L137)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetMapStartPositions` {#fn-spring-getmapstartpositions}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetMapStartPositions() -> float3[] startPositions
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `float3[]` | `startPositions` | array of positions indexed by teamID |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1612](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1612)

**Регистрация в C++:** `GetMapStartPositions` — [rts/Lua/LuaSyncedRead.cpp:153](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L153)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetMetalAmount` {#fn-spring-getmetalamount}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetMetalAmount(x: integer, z: integer) -> number amount
```

Returns the amount of metal on a single square.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `integer` | да | — | X coordinate in worldspace / `Game.metalMapSquareSize`. |
| 2 | `z` | `integer` | да | — | Z coordinate in worldspace / `Game.metalMapSquareSize`. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `amount` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMetalMap.cpp:47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L47)

**Регистрация в C++:** `GetMetalAmount` — [rts/Lua/LuaMetalMap.cpp:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L22)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetMetalExtraction` {#fn-spring-getmetalextraction}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetMetalExtraction(x: integer, z: integer) -> number extraction
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `integer` | да | — | X coordinate in worldspace / `Game.metalMapSquareSize`. |
| 2 | `z` | `integer` | да | — | Z coordinate in worldspace / `Game.metalMapSquareSize`. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `extraction` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMetalMap.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L83)

**Регистрация в C++:** `GetMetalExtraction` — [rts/Lua/LuaMetalMap.cpp:23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L23)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetMetalMapSize` {#fn-spring-getmetalmapsize}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetMetalMapSize() -> integer x, integer z
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `x` | X coordinate in worldspace / `Game.metalMapSquareSize`. |
| `integer` | `z` | Z coordinate in worldspace / `Game.metalMapSquareSize`. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMetalMap.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L34)

**Регистрация в C++:** `GetMetalMapSize` — [rts/Lua/LuaMetalMap.cpp:21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L21)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetModelPieceList` {#fn-spring-getmodelpiecelist}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetModelPieceList(modelName?: string) -> string[]? pieceNames
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `modelName` | `string` | нет | `""` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string[]?` | `pieceNames` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8994](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8994)

**Регистрация в C++:** `GetModelPieceList` — [rts/Lua/LuaSyncedRead.cpp:387](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L387)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetModelPieceMap` {#fn-spring-getmodelpiecemap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetModelPieceMap(modelName?: string) -> table<string,integer>? pieceInfos
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `modelName` | `string` | нет | `""` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<string,integer>?` | `pieceInfos` | where keys are piece names and values are indices |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8983](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8983)

**Регистрация в C++:** `GetModelPieceMap` — [rts/Lua/LuaSyncedRead.cpp:388](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L388)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetModelRootPiece` {#fn-spring-getmodelrootpiece}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetModelRootPiece(modelName?: string) -> integer index
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `modelName` | `string` | нет | `""` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `index` | of the root piece |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8973](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8973)

**Регистрация в C++:** `GetModelRootPiece` — [rts/Lua/LuaSyncedRead.cpp:386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L386)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetModOption` {#fn-spring-getmodoption}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetModOption(modOption: string) -> string value
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `modOption` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `value` | Value of `modOption`. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1356](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1356)

**Регистрация в C++:** `GetModOption` — [rts/Lua/LuaSyncedRead.cpp:138](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L138)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetModOptions` {#fn-spring-getmodoptions}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetModOptions() -> table<string, string> modOptions
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<string, string>` | `modOptions` | Table with options names as keys and values as values. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1370](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1370)

**Регистрация в C++:** `LuaSyncedRead::GetModOptions` — [rts/Lua/LuaIntro.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L259); `GetModOptions` — [rts/Lua/LuaSyncedRead.cpp:139](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L139)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetPathNodeCost` {#fn-spring-getpathnodecost}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetPathNodeCost(nodeX: integer, nodeZ: integer) -> number cost
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `nodeX` | `integer` | да | — | Heightmap node X coordinate |
| 2 | `nodeZ` | `integer` | да | — | Heightmap node Z coordinate |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `cost` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaPathFinder.cpp:444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L444)

**Регистрация в C++:** `GetPathNodeCost` — [rts/Lua/LuaPathFinder.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L71)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetPathNodeCosts` {#fn-spring-getpathnodecosts}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetPathNodeCosts(overlayIndex: integer) -> boolean|table costs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `overlayIndex` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean\|table` | `costs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaPathFinder.cpp:371](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L371)

**Регистрация в C++:** `GetPathNodeCosts` — [rts/Lua/LuaPathFinder.cpp:69](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L69)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetPieceProjectileName` {#fn-spring-getpieceprojectilename}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetPieceProjectileName(projectileID: ProjectileID) -> string? pieceName
```

Returns the name of the model piece from which a piece projectile was spawned. Returns nil for other projectiles including weapons

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | `pieceName` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7735](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7735)

**Регистрация в C++:** `GetPieceProjectileName` — [rts/Lua/LuaSyncedRead.cpp:354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L354)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetPieceProjectileParams` {#fn-spring-getpieceprojectileparams}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetPieceProjectileParams(projectileID: ProjectileID) -> integer? explosionFlags, number spinAngle, number spinSpeed, number spinVectorX, number spinVectorY, number spinVectorZ
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `explosionFlags` | encoded bitwise with SHATTER = 1, EXPLODE = 2, EXPLODE_ON_HIT = 2, FALL = 4, SMOKE = 8, FIRE = 16, NONE = 32, NO_CEG_TRAIL = 64, NO_HEATCLOUD = 128 |
| `number` | `spinAngle` |  |
| `number` | `spinSpeed` |  |
| `number` | `spinVectorX` |  |
| `number` | `spinVectorY` |  |
| `number` | `spinVectorZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7502](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7502)

**Регистрация в C++:** `GetPieceProjectileParams` — [rts/Lua/LuaSyncedRead.cpp:353](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L353)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetPlayerControlledUnit` {#fn-spring-getplayercontrolledunit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetPlayerControlledUnit(playerID: PlayerID) -> UnitID?
```

Returns unit controlled by player on FPS mode

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2252](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2252)

**Регистрация в C++:** `GetPlayerControlledUnit` — [rts/Lua/LuaSyncedRead.cpp:160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L160)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetPlayerInfo` {#fn-spring-getplayerinfo}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetPlayerInfo(playerID: PlayerID, getPlayerOpts: boolean?) -> string name, boolean active, boolean spectator, TeamID teamID, AllyTeamID allyTeamID, number pingTime, number cpuUsage, string country, integer rank, boolean hasSkirmishAIsInTeam, {[string]: string} playerOpts, boolean desynced
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |
| 2 | `getPlayerOpts` | `boolean?` | нет | `true` | (Default: `true`) whether to return custom player options |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `name` |  |
| `boolean` | `active` |  |
| `boolean` | `spectator` |  |
| `TeamID` | `teamID` |  |
| `AllyTeamID` | `allyTeamID` |  |
| `number` | `pingTime` |  |
| `number` | `cpuUsage` |  |
| `string` | `country` |  |
| `integer` | `rank` |  |
| `boolean` | `hasSkirmishAIsInTeam` |  |
| `{[string]: string}` | `playerOpts` | when playerOpts is true |
| `boolean` | `desynced` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2187)

**Регистрация в C++:** `LuaSyncedRead::GetPlayerInfo` — [rts/Lua/LuaIntro.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L270); `GetPlayerInfo` — [rts/Lua/LuaSyncedRead.cpp:159](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L159)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetPlayerList` {#fn-spring-getplayerlist}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetPlayerList(teamID: TeamID?, active: boolean?) -> PlayerID[]? playerIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID?` | нет | — | (Default: `-1`) to filter by when >= 0 |
| 2 | `active` | `boolean?` | нет | — | (Default: `false`) whether to filter only active teams |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `PlayerID[]?` | `playerIDs` | List of playerIDs. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1705](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1705)

**Регистрация в C++:** `LuaSyncedRead::GetPlayerList` — [rts/Lua/LuaIntro.cpp:266](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L266); `GetPlayerList` — [rts/Lua/LuaSyncedRead.cpp:155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L155)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetPlayerRulesParam` {#fn-spring-getplayerrulesparam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetPlayerRulesParam(playerID: PlayerID, ruleRef: number|string) -> number|string|nil value
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |
| 2 | `ruleRef` | `number\|string` | да | — | the rule index or name |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number\|string\|nil` | `value` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1206](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1206)

**Регистрация в C++:** `GetPlayerRulesParam` — [rts/Lua/LuaSyncedRead.cpp:133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L133)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetPlayerRulesParams` {#fn-spring-getplayerrulesparams}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetPlayerRulesParams(playerID: PlayerID) -> RulesParams rulesParams
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RulesParams` | `rulesParams` | map with rules names as key and values as values |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1040](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1040)

**Регистрация в C++:** `GetPlayerRulesParams` — [rts/Lua/LuaSyncedRead.cpp:134](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L134)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetPositionLosState` {#fn-spring-getpositionlosstate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetPositionLosState(posX: number, posY: number, posZ: number, allyTeamID: AllyTeamID?) -> boolean inLosOrRadar, boolean inLos, boolean inRadar, boolean inJammer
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
| `boolean` | `inLosOrRadar` |  |
| `boolean` | `inLos` |  |
| `boolean` | `inRadar` |  |
| `boolean` | `inJammer` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8427)

**Регистрация в C++:** `GetPositionLosState` — [rts/Lua/LuaSyncedRead.cpp:376](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L376)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileAllyTeamID` {#fn-spring-getprojectileallyteamid}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileAllyTeamID(projectileID: ProjectileID) -> AllyTeamID?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `AllyTeamID?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7668](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7668)

**Регистрация в C++:** `GetProjectileAllyTeamID` — [rts/Lua/LuaSyncedRead.cpp:349](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L349)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileDamages` {#fn-spring-getprojectiledamages}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileDamages(projectileID: ProjectileID, tag: string) -> number?
```

`tag` is one of:
- `"paralyzeDamageTime"`
- `"impulseFactor"`
- `"impulseBoost"`
- `"craterMult"`
- `"craterBoost"`
- `"dynDamageExp"`
- `"dynDamageMin"`
- `"dynDamageRange"`
- `"dynDamageInverted"`
- `"craterAreaOfEffect"`
- `"damageAreaOfEffect"`
- `"edgeEffectiveness"`
- `"explosionSpeed"`

It can also be an armor type index, to get the damage against it.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |
| 2 | `tag` | `string` | да | — | The damage property, or an armor type index. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7760](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7760)

**Регистрация в C++:** `GetProjectileDamages` — [rts/Lua/LuaSyncedRead.cpp:352](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L352)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileDefID` {#fn-spring-getprojectiledefid}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileDefID(projectileID: ProjectileID) -> WeaponDefID?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `WeaponDefID?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7709](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7709)

**Регистрация в C++:** `GetProjectileDefID` — [rts/Lua/LuaSyncedRead.cpp:351](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L351)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileDirection` {#fn-spring-getprojectiledirection}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileDirection(projectileID: ProjectileID) -> number? dirX, number? dirY, number? dirZ
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `dirX` |  |
| `number?` | `dirY` |  |
| `number?` | `dirZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7447](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7447)

**Регистрация в C++:** `GetProjectileDirection` — [rts/Lua/LuaSyncedRead.cpp:341](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L341)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileGravity` {#fn-spring-getprojectilegravity}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileGravity(projectileID: ProjectileID) -> number?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7483](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7483)

**Регистрация в C++:** `GetProjectileGravity` — [rts/Lua/LuaSyncedRead.cpp:343](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L343)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileIsIntercepted` {#fn-spring-getprojectileisintercepted}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileIsIntercepted(projectileID: ProjectileID) -> boolean?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7585](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7585)

**Регистрация в C++:** `GetProjectileIsIntercepted` — [rts/Lua/LuaSyncedRead.cpp:345](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L345)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileOwnerID` {#fn-spring-getprojectileownerid}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileOwnerID(projectileID: ProjectileID) -> UnitID?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7625](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7625)

**Регистрация в C++:** `GetProjectileOwnerID` — [rts/Lua/LuaSyncedRead.cpp:347](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L347)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectilePosition` {#fn-spring-getprojectileposition}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectilePosition(projectileID: ProjectileID) -> number? posX, number? posY, number? posZ
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `posX` |  |
| `number?` | `posY` |  |
| `number?` | `posZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7426](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7426)

**Регистрация в C++:** `GetProjectilePosition` — [rts/Lua/LuaSyncedRead.cpp:340](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L340)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectilesInRectangle` {#fn-spring-getprojectilesinrectangle}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectilesInRectangle(xmin: number, zmin: number, xmax: number, zmax: number, excludeWeaponProjectiles: boolean?, excludePieceProjectiles: boolean?) -> ProjectileID[] projectileIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `xmin` | `number` | да | — |  |
| 2 | `zmin` | `number` | да | — |  |
| 3 | `xmax` | `number` | да | — |  |
| 4 | `zmax` | `number` | да | — |  |
| 5 | `excludeWeaponProjectiles` | `boolean?` | нет | `false` | (Default: `false`) |
| 6 | `excludePieceProjectiles` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `ProjectileID[]` | `projectileIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3600](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3600)

**Регистрация в C++:** `GetProjectilesInRectangle` — [rts/Lua/LuaSyncedRead.cpp:205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L205)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectilesInSphere` {#fn-spring-getprojectilesinsphere}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectilesInSphere(x: number, y: number, z: number, radius: number, excludeWeaponProjectiles: boolean?, excludePieceProjectiles: boolean?) -> ProjectileID[] projectileIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |
| 4 | `radius` | `number` | да | — |  |
| 5 | `excludeWeaponProjectiles` | `boolean?` | нет | `false` | (Default: false) |
| 6 | `excludePieceProjectiles` | `boolean?` | нет | `false` | (Default: false) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `ProjectileID[]` | `projectileIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3630](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3630)

**Регистрация в C++:** `GetProjectilesInSphere` — [rts/Lua/LuaSyncedRead.cpp:206](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L206)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileTarget` {#fn-spring-getprojectiletarget}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileTarget(projectileID: ProjectileID) -> integer? targetTypeInt, UnitID|FeatureID|ProjectileID|float3 target
```

`targetTypeInt` is one of:
- `string.byte('g')` ground
- `string.byte('u')` unit
- `string.byte('f')` feature
- `string.byte('p')` projectile

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `targetTypeInt` | The type of target. |
| `UnitID\|FeatureID\|ProjectileID\|float3` | `target` | targetID or targetPos when targetTypeInt == string.byte('g') |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7532](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7532)

**Регистрация в C++:** `GetProjectileTarget` — [rts/Lua/LuaSyncedRead.cpp:344](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L344)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileTeamID` {#fn-spring-getprojectileteamid}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileTeamID(projectileID: ProjectileID) -> TeamID?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `TeamID?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7647](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7647)

**Регистрация в C++:** `GetProjectileTeamID` — [rts/Lua/LuaSyncedRead.cpp:348](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L348)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileTimeToLive` {#fn-spring-getprojectiletimetolive}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileTimeToLive(projectileID: ProjectileID) -> integer?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7605](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7605)

**Регистрация в C++:** `GetProjectileTimeToLive` — [rts/Lua/LuaSyncedRead.cpp:346](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L346)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileType` {#fn-spring-getprojectiletype}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileType(projectileID: ProjectileID) -> boolean? weapon, boolean piece
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `weapon` |  |
| `boolean` | `piece` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7689](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7689)

**Регистрация в C++:** `GetProjectileType` — [rts/Lua/LuaSyncedRead.cpp:350](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L350)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetProjectileVelocity` {#fn-spring-getprojectilevelocity}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetProjectileVelocity(projectileID: ProjectileID) -> number? velX, number? velY, number? velZ, number? velW
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `velX` |  |
| `number?` | `velY` |  |
| `number?` | `velZ` |  |
| `number?` | `velW` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7468](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7468)

**Регистрация в C++:** `GetProjectileVelocity` — [rts/Lua/LuaSyncedRead.cpp:342](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L342)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetRadarErrorParams` {#fn-spring-getradarerrorparams}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetRadarErrorParams(allyTeamID: AllyTeamID) -> number? radarErrorSize, number baseRadarErrorSize, number baseRadarErrorMult
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `allyTeamID` | `AllyTeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `radarErrorSize` | actual radar error size (when allyTeamID is allied to current team) or base radar error size |
| `number` | `baseRadarErrorSize` |  |
| `number` | `baseRadarErrorMult` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9528](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9528)

**Регистрация в C++:** `GetRadarErrorParams` — [rts/Lua/LuaSyncedRead.cpp:414](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L414)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetRealBuildQueue` {#fn-spring-getrealbuildqueue}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetRealBuildQueue(unitID: UnitID) -> table<UnitDefID,integer>? buildqueue
```

Returns the build queue cleaned of things the unit can't build itself

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<UnitDefID,integer>?` | `buildqueue` | indexed by unitDefID with count values |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6836](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6836)

**Регистрация в C++:** `GetRealBuildQueue` — [rts/Lua/LuaSyncedRead.cpp:300](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L300)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSideData` {#fn-spring-getsidedata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSideData(sideName: string) -> string? startUnit, string? caseName
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `sideName` | `string` | да | — | Case-insensitive side name. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | `startUnit` |  |
| `string?` | `caseName` | Original case side name. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1470](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1470)

**Регистрация в C++:** `LuaSyncedRead::GetSideData` — [rts/Lua/LuaIntro.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L261); `GetSideData` — [rts/Lua/LuaSyncedRead.cpp:149](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L149)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSideData` {#fn-spring-getsidedata-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GetSideData(sideID: integer) -> string? sideName, string? startUnit, string? caseName
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `sideID` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | `sideName` | Lowercase side name. |
| `string?` | `startUnit` |  |
| `string?` | `caseName` | Original case side name. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1478](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1478)

**Регистрация в C++:** `LuaSyncedRead::GetSideData` — [rts/Lua/LuaIntro.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L261); `GetSideData` — [rts/Lua/LuaSyncedRead.cpp:149](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L149)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSideData` {#fn-spring-getsidedata-3}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 3**

```lua
Spring.GetSideData() -> SideSpec[] sideArray
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `SideSpec[]` | `sideArray` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1486](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1486)

**Регистрация в C++:** `LuaSyncedRead::GetSideData` — [rts/Lua/LuaIntro.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L261); `GetSideData` — [rts/Lua/LuaSyncedRead.cpp:149](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L149)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSmoothMeshHeight` {#fn-spring-getsmoothmeshheight}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSmoothMeshHeight(x: number, z: number) -> number height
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
| `number` | `height` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8129)

**Регистрация в C++:** `GetSmoothMeshHeight` — [rts/Lua/LuaSyncedRead.cpp:368](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L368)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamAllyTeamID` {#fn-spring-getteamallyteamid}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamAllyTeamID(teamID: TeamID) -> AllyTeamID? allyTeamID
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `AllyTeamID?` | `allyTeamID` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1810](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1810)

**Регистрация в C++:** `GetTeamAllyTeamID` — [rts/Lua/LuaSyncedRead.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L164)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamDamageStats` {#fn-spring-getteamdamagestats}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamDamageStats(teamID: TeamID) -> number damageDealt, number damageReceived
```

Gets team damage dealt/received totals

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `damageDealt` |  |
| `number` | `damageReceived` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1974](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1974)

**Регистрация в C++:** `GetTeamDamageStats` — [rts/Lua/LuaSyncedRead.cpp:168](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L168)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamInfo` {#fn-spring-getteaminfo}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamInfo(teamID: TeamID, getTeamKeys: boolean?) -> TeamID? teamID, PlayerID leader, number isDead, number hasAI, string side, AllyTeamID allyTeam, number incomeMultiplier, table<string,string> customTeamKeys
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `getTeamKeys` | `boolean?` | нет | `true` | (Default: `true`) whether to return the customTeamKeys table |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `TeamID?` | `teamID` |  |
| `PlayerID` | `leader` |  |
| `number` | `isDead` |  |
| `number` | `hasAI` |  |
| `string` | `side` |  |
| `AllyTeamID` | `allyTeam` |  |
| `number` | `incomeMultiplier` |  |
| `table<string,string>` | `customTeamKeys` | when getTeamKeys is true, otherwise nil |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1759](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1759)

**Регистрация в C++:** `LuaSyncedRead::GetTeamInfo` — [rts/Lua/LuaIntro.cpp:273](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L273); `GetTeamInfo` — [rts/Lua/LuaSyncedRead.cpp:163](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L163)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamList` {#fn-spring-getteamlist}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamList(allyTeamID: -1|nil) -> TeamID[] teamIDs
```

Get all team IDs.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `allyTeamID` | `-1\|nil` | да | — | (Default: `-1`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `TeamID[]` | `teamIDs` | List of team IDs. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1658](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1658)

**Регистрация в C++:** `LuaSyncedRead::GetTeamList` — [rts/Lua/LuaIntro.cpp:267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L267); `GetTeamList` — [rts/Lua/LuaSyncedRead.cpp:156](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L156)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamList` {#fn-spring-getteamlist-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GetTeamList(allyTeamID: AllyTeamID) -> TeamID[]? teamIDs
```

Get team IDs in a specific ally team.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `allyTeamID` | `AllyTeamID` | да | — | The ally team ID to filter teams by. A value less than 0 will return all teams. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `TeamID[]?` | `teamIDs` | List of team IDs or `nil` if `allyTeamID` is invalid. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1666](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1666)

**Регистрация в C++:** `LuaSyncedRead::GetTeamList` — [rts/Lua/LuaIntro.cpp:267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L267); `GetTeamList` — [rts/Lua/LuaSyncedRead.cpp:156](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L156)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamLuaAI` {#fn-spring-getteamluaai}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamLuaAI(teamID: TeamID) -> string
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2129)

**Регистрация в C++:** `LuaSyncedRead::GetTeamLuaAI` — [rts/Lua/LuaIntro.cpp:274](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L274); `GetTeamLuaAI` — [rts/Lua/LuaSyncedRead.cpp:172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L172)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamMaxUnits` {#fn-spring-getteammaxunits}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamMaxUnits(teamID: TeamID) -> integer maxUnits, integer? currentUnits
```

Returns a team's unit cap.

Also returns the current unit count for readable teams as the 2nd value.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `maxUnits` |  |
| `integer?` | `currentUnits` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2162)

**Регистрация в C++:** `GetTeamMaxUnits` — [rts/Lua/LuaSyncedRead.cpp:173](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L173)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamResources` {#fn-spring-getteamresources}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamResources(teamID: TeamID, resource: ResourceName) -> number? currentLevel, number storage, number pull, number income, number expense, number share, number sent, number received, number excess
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `resource` | `ResourceName` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `currentLevel` | The current amount of the resource that the team has in storage at this moment |
| `number` | `storage` | The maximum storage capacity for the resource. |
| `number` | `pull` | The total amount of the resource that is being requested/used by all units and buildings per second, regardless of whether the resource is actually available. |
| `number` | `income` | The total amount of the resource being generated per second from all sources (e.g., mines, generators, reclaiming, etc.). |
| `number` | `expense` | The total amount of the resource actually being spent per second. This is the real consumption, which may be less than pull if there isn’t enough resource available. |
| `number` | `share` | The fraction (0.0 to 1.0) of the storage that the team is sharing with allied teams. A value of 0.0 means 100% of storage is shared, while 1.0 means only any excess is shared. |
| `number` | `sent` | The total amount of the resource that has actually been sent to allies (via sharing or manual transfer). |
| `number` | `received` | The total amount of the resource that has actually been received from allies (via sharing or manual transfer). |
| `number` | `excess` | The amount of the resource that was lost due to storage overflow (wasted). |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1831](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1831)

**Регистрация в C++:** `GetTeamResources` — [rts/Lua/LuaSyncedRead.cpp:165](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L165)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamResourceStats` {#fn-spring-getteamresourcestats}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamResourceStats(teamID: TeamID, resource: ResourceName) -> number? used, number produced, number excessed, number received, number sent
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `resource` | `ResourceName` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `used` |  |
| `number` | `produced` |  |
| `number` | `excessed` |  |
| `number` | `received` |  |
| `number` | `sent` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1925](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1925)

**Регистрация в C++:** `GetTeamResourceStats` — [rts/Lua/LuaSyncedRead.cpp:167](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L167)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamRulesParam` {#fn-spring-getteamrulesparam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamRulesParam(teamID: TeamID, ruleRef: number|string) -> number|string|nil value
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `ruleRef` | `number\|string` | да | — | the rule index or name |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number\|string\|nil` | `value` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1178](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1178)

**Регистрация в C++:** `GetTeamRulesParam` — [rts/Lua/LuaSyncedRead.cpp:169](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L169)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamRulesParams` {#fn-spring-getteamrulesparams}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamRulesParams(teamID: TeamID) -> RulesParams rulesParams
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RulesParams` | `rulesParams` | map with rules names as key and values as values |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1014](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1014)

**Регистрация в C++:** `GetTeamRulesParams` — [rts/Lua/LuaSyncedRead.cpp:170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L170)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamStartPosition` {#fn-spring-getteamstartposition}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamStartPosition(teamID: TeamID) -> number? x, number? y, number? x
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `x` |  |
| `number?` | `y` |  |
| `number?` | `x` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1584](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1584)

**Регистрация в C++:** `LuaSyncedRead::GetTeamStartPosition` — [rts/Lua/LuaIntro.cpp:264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L264); `GetTeamStartPosition` — [rts/Lua/LuaSyncedRead.cpp:152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L152)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamStatsHistory` {#fn-spring-getteamstatshistory}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamStatsHistory(teamID: TeamID) -> integer? historyCount
```

Get the number of history entries.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `historyCount` | The number of history entries, or `nil` if unable to resolve team. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2030](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2030)

**Регистрация в C++:** `GetTeamStatsHistory` — [rts/Lua/LuaSyncedRead.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L171)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamStatsHistory` {#fn-spring-getteamstatshistory-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GetTeamStatsHistory(teamID: TeamID, startIndex: integer, endIndex: integer?) -> TeamStats[] teamStatsHistory
```

Get team stats history.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `startIndex` | `integer` | да | — |  |
| 3 | `endIndex` | `integer?` | нет | — | (Default: startIndex) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `TeamStats[]` | `teamStatsHistory` | The team stats history, or `nil` if unable to resolve team. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2036](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2036)

**Регистрация в C++:** `GetTeamStatsHistory` — [rts/Lua/LuaSyncedRead.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L171)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamUnitCount` {#fn-spring-getteamunitcount}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamUnitCount(teamID: TeamID) -> integer? count
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `count` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2883](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2883)

**Регистрация в C++:** `GetTeamUnitCount` — [rts/Lua/LuaSyncedRead.cpp:189](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L189)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamUnitDefCount` {#fn-spring-getteamunitdefcount}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamUnitDefCount(teamID: TeamID, unitDefID: UnitDefID) -> integer? count
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `count` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2822](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2822)

**Регистрация в C++:** `GetTeamUnitDefCount` — [rts/Lua/LuaSyncedRead.cpp:188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L188)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamUnits` {#fn-spring-getteamunits}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamUnits(teamID: TeamID) -> UnitID[]? unitIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]?` | `unitIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2467](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2467)

**Регистрация в C++:** `GetTeamUnits` — [rts/Lua/LuaSyncedRead.cpp:183](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L183)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamUnitsByDefs` {#fn-spring-getteamunitsbydefs}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamUnitsByDefs(teamID: TeamID, unitDefIDs: UnitDefID|UnitDefID[]) -> UnitID[]? unitIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `unitDefIDs` | `UnitDefID\|UnitDefID[]` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]?` | `unitIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2746](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2746)

**Регистрация в C++:** `GetTeamUnitsByDefs` — [rts/Lua/LuaSyncedRead.cpp:187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L187)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamUnitsCounts` {#fn-spring-getteamunitscounts}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamUnitsCounts(teamID: TeamID) -> table<UnitDefID,integer>? countByUnit
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<UnitDefID,integer>?` | `countByUnit` | A table where keys are unitDefIDs and values are counts. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2663](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2663)

**Регистрация в C++:** `GetTeamUnitsCounts` — [rts/Lua/LuaSyncedRead.cpp:186](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L186)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamUnitsSorted` {#fn-spring-getteamunitssorted}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamUnitsSorted(teamID: TeamID) -> table<UnitDefID,UnitID[]> unitsByDef
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<UnitDefID,UnitID[]>` | `unitsByDef` | A table where keys are unitDefIDs and values are arrays of unitIDs |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2567](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2567)

**Регистрация в C++:** `GetTeamUnitsSorted` — [rts/Lua/LuaSyncedRead.cpp:185](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L185)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamUnitStats` {#fn-spring-getteamunitstats}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamUnitStats(teamID: TeamID) -> integer? killed, integer died, integer capturedBy, integer capturedFrom, integer received, integer sent
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `killed` |  |
| `integer` | `died` |  |
| `integer` | `capturedBy` |  |
| `integer` | `capturedFrom` |  |
| `integer` | `received` |  |
| `integer` | `sent` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1890](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1890)

**Регистрация в C++:** `GetTeamUnitStats` — [rts/Lua/LuaSyncedRead.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L166)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTerrainTypeData` {#fn-spring-getterraintypedata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTerrainTypeData(terrainTypeInfo: integer) -> integer index, string name, number hardness, number tankSpeed, number kbotSpeed, number hoverSpeed, number shipSpeed, boolean receiveTracks
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `terrainTypeInfo` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `index` |  |
| `string` | `name` |  |
| `number` | `hardness` |  |
| `number` | `tankSpeed` |  |
| `number` | `kbotSpeed` |  |
| `number` | `hoverSpeed` |  |
| `number` | `shipSpeed` |  |
| `boolean` | `receiveTracks` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8089](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8089)

**Регистрация в C++:** `GetTerrainTypeData` — [rts/Lua/LuaSyncedRead.cpp:365](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L365)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTidal` {#fn-spring-gettidal}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTidal() -> number tidalStrength
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `tidalStrength` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:950](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L950)

**Регистрация в C++:** `GetTidal` — [rts/Lua/LuaSyncedRead.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L141)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitAllyTeam` {#fn-spring-getunitallyteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitAllyTeam(unitID: UnitID) -> AllyTeamID?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `AllyTeamID?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:4128](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4128)

**Регистрация в C++:** `GetUnitAllyTeam` — [rts/Lua/LuaSyncedRead.cpp:216](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L216)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitArmored` {#fn-spring-getunitarmored}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitArmored(unitID: UnitID) -> boolean? armored, number armorMultiple
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `armored` |  |
| `number` | `armorMultiple` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3802](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3802)

**Регистрация в C++:** `GetUnitArmored` — [rts/Lua/LuaSyncedRead.cpp:231](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L231)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
