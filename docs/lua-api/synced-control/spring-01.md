<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Synced Control API — AddFeatureDamage — SetFeatureDirection

Функции изменения синхронизированного состояния симуляции.

Страниц в группе: 3; функций на странице: 76.

Другие страницы группы: [SetFeatureFireTime — SetUnitDirection](spring-02.md) · [SetUnitExperience — UseUnitResource](spring-03.md)

---

### `Spring.AddFeatureDamage` {#fn-spring-addfeaturedamage}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddFeatureDamage(featureID: FeatureID, damage: number, paralyze: integer?, attackerID: UnitID?, weaponID: WeaponDefID?, impulseX: number?, impulseY: number?, impulseZ: number?) -> nil
```

Apply damage to feature

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `damage` | `number` | да | — |  |
| 3 | `paralyze` | `integer?` | нет | — | (Default: `0`) equals to the paralyzetime in the WeaponDef. |
| 4 | `attackerID` | `UnitID?` | нет | — | (Default: `-1`) |
| 5 | `weaponID` | `WeaponDefID?` | нет | — | (Default: `-1`) |
| 6 | `impulseX` | `number?` | нет | — |  |
| 7 | `impulseY` | `number?` | нет | — |  |
| 8 | `impulseZ` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4432](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4432)

**Регистрация в C++:** `AddFeatureDamage` — [rts/Lua/LuaSyncedCtrl.cpp:256](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L256)

**См. также:** `SyncedCallins:FeaturePreDamaged`, `SyncedCallins:FeatureDamaged`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddGrass` {#fn-spring-addgrass}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddGrass(x: number, z: number) -> nil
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
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4707](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4707)

**Регистрация в C++:** `AddGrass` — [rts/Lua/LuaSyncedCtrl.cpp:266](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L266)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddHeightMap` {#fn-spring-addheightmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddHeightMap(x: number, z: number, height: number) -> integer? newHeight
```

Can only be called in `Spring.SetHeightMapFunc`

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `newHeight` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6493](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6493)

**Регистрация в C++:** `AddHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:337](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L337)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddObjectDecal` {#fn-spring-addobjectdecal}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddObjectDecal(unitID: UnitID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4666](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4666)

**Регистрация в C++:** `AddObjectDecal` — [rts/Lua/LuaSyncedCtrl.cpp:264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L264)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddOriginalHeightMap` {#fn-spring-addoriginalheightmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddOriginalHeightMap(x: number, y: number, height: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6792](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6792)

**Регистрация в C++:** `AddOriginalHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:345](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L345)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddSmoothMesh` {#fn-spring-addsmoothmesh}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddSmoothMesh(x: number, z: number, height: number) -> number? height
```

Can only be called in `Spring.SetSmoothMeshFunc`.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `height` | The new height, or `nil` if coordinates are invalid. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7062](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7062)

**Регистрация в C++:** `AddSmoothMesh` — [rts/Lua/LuaSyncedCtrl.cpp:355](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L355)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddTeamResource` {#fn-spring-addteamresource}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddTeamResource(teamID: TeamID, type: ResourceName, amount: number) -> nil
```

Adds metal or energy resources to the specified team.
Counts as production in post-game graph statistics.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `type` | `ResourceName` | да | — |  |
| 3 | `amount` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190)

**Регистрация в C++:** `AddTeamResource` — [rts/Lua/LuaSyncedCtrl.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L164)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddTeamResourceExcessStats` {#fn-spring-addteamresourceexcessstats}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddTeamResourceExcessStats(teamID: TeamID, type: ResourceName, excess: number) -> nil
```

Records resource excess for a team without moving resources.

The engine normally tracks excess, but if you use `gadget:ResourceExcess`
to handle it manually it's now also up to you to track stats.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `type` | `ResourceName` | да | — |  |
| 3 | `excess` | `number` | да | — | Amount wasted this tick. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1409)

**Регистрация в C++:** `AddTeamResourceExcessStats` — [rts/Lua/LuaSyncedCtrl.cpp:167](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L167)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddUnitDamage` {#fn-spring-addunitdamage}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddUnitDamage(unitID: UnitID, damage: number, paralyze: integer?, attackerID: UnitID?, weaponID: WeaponDefID?, impulseX: number?, impulseY: number?, impulseZ: number?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `damage` | `number` | да | — |  |
| 3 | `paralyze` | `integer?` | нет | — | (Default: `0`) equals to the paralyzetime in the WeaponDef. |
| 4 | `attackerID` | `UnitID?` | нет | — | (Default: `-1`) |
| 5 | `weaponID` | `WeaponDefID?` | нет | — | (Default: `-1`) |
| 6 | `impulseX` | `number?` | нет | — |  |
| 7 | `impulseY` | `number?` | нет | — |  |
| 8 | `impulseZ` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4477](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4477)

**Регистрация в C++:** `AddUnitDamage` — [rts/Lua/LuaSyncedCtrl.cpp:257](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L257)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddUnitExperience` {#fn-spring-addunitexperience}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddUnitExperience(unitID: UnitID, deltaExperience: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `deltaExperience` | `number` | да | — | Can be negative to subtract, but the unit will never have negative total afterwards |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:2819](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2819)

**Регистрация в C++:** `AddUnitExperience` — [rts/Lua/LuaSyncedCtrl.cpp:201](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L201)

**См. также:** `Spring.SetUnitExperience`, `Spring.GetUnitExperience`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddUnitImpulse` {#fn-spring-addunitimpulse}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddUnitImpulse(unitID: UnitID, x: number, y: number, z: number, decayRate: number?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `x` | `number` | да | — |  |
| 3 | `y` | `number` | да | — |  |
| 4 | `z` | `number` | да | — |  |
| 5 | `decayRate` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4514](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4514)

**Регистрация в C++:** `AddUnitImpulse` — [rts/Lua/LuaSyncedCtrl.cpp:258](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L258)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddUnitResource` {#fn-spring-addunitresource}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddUnitResource(unitID: UnitID, resource: string, amount: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `resource` | `string` | да | — | "m" \| "e" |
| 3 | `amount` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4559](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4559)

**Регистрация в C++:** `AddUnitResource` — [rts/Lua/LuaSyncedCtrl.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L261)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddUnitSeismicPing` {#fn-spring-addunitseismicping}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddUnitSeismicPing(unitID: UnitID, pindSize: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `pindSize` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4539](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4539)

**Регистрация в C++:** `AddUnitSeismicPing` — [rts/Lua/LuaSyncedCtrl.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L259)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AdjustHeightMap` {#fn-spring-adjustheightmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AdjustHeightMap(x: number, z: number, height: number) -> nil
```

Add height to a point in the world.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6395](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6395)

**Регистрация в C++:** `AdjustHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:334](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L334)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AdjustHeightMap` {#fn-spring-adjustheightmap-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.AdjustHeightMap(x1: number, z1: number, x2: number, z2: number, height: number?) -> nil
```

Add height to a rectangle in the world.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x1` | `number` | да | — |  |
| 2 | `z1` | `number` | да | — |  |
| 3 | `x2` | `number` | да | — |  |
| 4 | `z2` | `number` | да | — |  |
| 5 | `height` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6404](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6404)

**Регистрация в C++:** `AdjustHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:334](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L334)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AdjustOriginalHeightMap` {#fn-spring-adjustoriginalheightmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AdjustOriginalHeightMap(x: number, z: number, height: number) -> nil
```

Add height to a point in the original map height cache.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6697](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6697)

**Регистрация в C++:** `AdjustOriginalHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:342](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L342)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AdjustOriginalHeightMap` {#fn-spring-adjustoriginalheightmap-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.AdjustOriginalHeightMap(x1: number, z1: number, x2: number, z2: number, height: number) -> nil
```

Add height to a rectangle area in the original map height cache.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x1` | `number` | да | — |  |
| 2 | `z1` | `number` | да | — |  |
| 3 | `x2` | `number` | да | — |  |
| 4 | `z2` | `number` | да | — |  |
| 5 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6705](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6705)

**Регистрация в C++:** `AdjustOriginalHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:342](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L342)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AdjustSmoothMesh` {#fn-spring-adjustsmoothmesh}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AdjustSmoothMesh(x: number, z: number, height: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6985](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6985)

**Регистрация в C++:** `AdjustSmoothMesh` — [rts/Lua/LuaSyncedCtrl.cpp:352](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L352)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AdjustSmoothMesh` {#fn-spring-adjustsmoothmesh-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.AdjustSmoothMesh(x1: number, z1: number, x2: number, z2: number, height: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x1` | `number` | да | — |  |
| 2 | `z1` | `number` | да | — |  |
| 3 | `x2` | `number` | да | — |  |
| 4 | `z2` | `number` | да | — |  |
| 5 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6991](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6991)

**Регистрация в C++:** `AdjustSmoothMesh` — [rts/Lua/LuaSyncedCtrl.cpp:352](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L352)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AssignPlayerToTeam` {#fn-spring-assignplayertoteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AssignPlayerToTeam(playerID: PlayerID, teamID: TeamID) -> nil
```

Assigns a player to a team.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |
| 2 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:945](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L945)

**Регистрация в C++:** `AssignPlayerToTeam` — [rts/Lua/LuaSyncedCtrl.cpp:155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L155)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.BuggerOff` {#fn-spring-buggeroff}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.BuggerOff(x: number, y: number, z: number?, radius: number, teamID: TeamID, spherical: boolean?, forced: boolean?, excludeUnitID: UnitID?, excludeUnitDefIDs: UnitDefID[]?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number?` | нет | — | uses ground height when unspecified |
| 4 | `radius` | `number` | да | — |  |
| 5 | `teamID` | `TeamID` | да | — |  |
| 6 | `spherical` | `boolean?` | нет | `true` | (Default: `true`) |
| 7 | `forced` | `boolean?` | нет | `true` | (Default: `true`) |
| 8 | `excludeUnitID` | `UnitID?` | нет | — |  |
| 9 | `excludeUnitDefIDs` | `UnitDefID[]?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4363](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4363)

**Регистрация в C++:** `BuggerOff` — [rts/Lua/LuaSyncedCtrl.cpp:254](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L254)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.CallCOBScript` {#fn-spring-callcobscript}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.CallCOBScript(unitID: UnitID, funcName: integer|string?, retArgs: integer, ...: any) -> integer
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `funcName` | `integer\|string?` | нет | — | Function ID or name. |
| 3 | `retArgs` | `integer` | да | — | Number of values to return. |
| 4 | `...` | `any` | нет | — | Arguments |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | — | ... |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1754](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1754)

**Регистрация в C++:** `CallCOBScript` — [rts/Lua/LuaSyncedCtrl.cpp:320](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L320)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ClearUnitGoal` {#fn-spring-clearunitgoal}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ClearUnitGoal(unitID: UnitID, maneuver: boolean?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `maneuver` | `boolean?` | нет | `true` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4119](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4119)

**Регистрация в C++:** `ClearUnitGoal` — [rts/Lua/LuaSyncedCtrl.cpp:230](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L230)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.CreateFeature` {#fn-spring-createfeature}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.CreateFeature(featureDef: string|integer, x: number, y: number, z: number, heading: Heading?, teamID: TeamID?, featureID: FeatureID?) -> FeatureID? featureID
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureDef` | `string\|integer` | да | — | name or id |
| 2 | `x` | `number` | да | — |  |
| 3 | `y` | `number` | да | — |  |
| 4 | `z` | `number` | да | — |  |
| 5 | `heading` | `Heading?` | нет | — |  |
| 6 | `teamID` | `TeamID?` | нет | — |  |
| 7 | `featureID` | `FeatureID?` | нет | `-1` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID?` | `featureID` | returns nil if creation was unsuccessful |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4743](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4743)

**Регистрация в C++:** `CreateFeature` — [rts/Lua/LuaSyncedCtrl.cpp:182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L182)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.CreateFeatureWreck` {#fn-spring-createfeaturewreck}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.CreateFeatureWreck(featureID: FeatureID, wreckLevel: integer?, doSmoke: boolean?) -> FeatureID? featureID
```

Create a wreck from a feature

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `wreckLevel` | `integer?` | нет | `1` | (Default: `1`) Wreck index to use. |
| 3 | `doSmoke` | `boolean?` | нет | `false` | (Default: `false`) Wreck emits smoke when `true`. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID?` | `featureID` | The wreck featureID, or nil if it couldn't be created or unit doesn't exist. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:5563](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5563)

**Регистрация в C++:** `CreateFeatureWreck` — [rts/Lua/LuaSyncedCtrl.cpp:187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L187)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.CreateUnit` {#fn-spring-createunit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.CreateUnit(unitDef: string|integer, posX: number, posY: number, posZ: number, facing: Facing, teamID: TeamID?, build: boolean?, flattenGround: boolean?, unitID: UnitID?, builderID: UnitID?) -> UnitID? unitID
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDef` | `string\|integer` | да | — | UnitDef name or ID. |
| 2 | `posX` | `number` | да | — |  |
| 3 | `posY` | `number` | да | — |  |
| 4 | `posZ` | `number` | да | — |  |
| 5 | `facing` | `Facing` | да | — |  |
| 6 | `teamID` | `TeamID?` | нет | `CtrlTeam(L)` |  |
| 7 | `build` | `boolean?` | нет | `false` | (Default: `false`) The unit is created in "being built" state with zero `buildProgress`. |
| 8 | `flattenGround` | `boolean?` | нет | `true` | (Default: `true`) The unit flattens ground, if it normally does so. |
| 9 | `unitID` | `UnitID?` | нет | `-1` | Request a specific unitID. |
| 10 | `builderID` | `UnitID?` | нет | `-1` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID?` | `unitID` | The ID of the created unit, or `nil` if the unit could not be created. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1853](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1853)

**Регистрация в C++:** `CreateUnit` — [rts/Lua/LuaSyncedCtrl.cpp:177](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L177)

**См. также:** `Spring.DestroyUnit`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.CreateUnitWreck` {#fn-spring-createunitwreck}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.CreateUnitWreck(unitID: UnitID, wreckLevel: integer?, doSmoke: boolean?) -> FeatureID? featureID
```

Create a wreck from a unit

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `wreckLevel` | `integer?` | нет | `1` | (Default: `1`) Wreck index to use. |
| 3 | `doSmoke` | `boolean?` | нет | `true` | (Default: `true`) Wreck emits smoke when `true`. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID?` | `featureID` | The wreck featureID, or nil if it couldn't be created or unit doesn't exist. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:5533](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5533)

**Регистрация в C++:** `CreateUnitWreck` — [rts/Lua/LuaSyncedCtrl.cpp:186](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L186)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.DeleteProjectile` {#fn-spring-deleteprojectile}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.DeleteProjectile(projectileID: ProjectileID) -> nil
```

Silently removes projectiles (no explosion).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7536](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7536)

**Регистрация в C++:** `DeleteProjectile` — [rts/Lua/LuaSyncedCtrl.cpp:378](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L378)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.DestroyFeature` {#fn-spring-destroyfeature}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.DestroyFeature(featureID: FeatureID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4841](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4841)

**Регистрация в C++:** `DestroyFeature` — [rts/Lua/LuaSyncedCtrl.cpp:183](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L183)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.DestroyUnit` {#fn-spring-destroyunit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.DestroyUnit(unitID: UnitID, selfd: boolean?, reclaimed: boolean?, attackerID: UnitID?, cleanupImmediately: boolean?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `selfd` | `boolean?` | нет | `false` | (Default: `false`) makes the unit act like it self-destructed. |
| 3 | `reclaimed` | `boolean?` | нет | `false` | (Default: `false`) don't show any DeathSequences, don't leave a wreckage. This does not give back the resources to the team! |
| 4 | `attackerID` | `UnitID?` | нет | — |  |
| 5 | `cleanupImmediately` | `boolean?` | нет | `false` | (Default: `false`) stronger version of reclaimed, removes the unit unconditionally and makes its ID available for immediate reuse (otherwise it takes a few frames) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1953](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1953)

**Регистрация в C++:** `DestroyUnit` — [rts/Lua/LuaSyncedCtrl.cpp:178](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L178)

**См. также:** `Spring.CreateUnit`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.EditUnitCmdDesc` {#fn-spring-editunitcmddesc}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.EditUnitCmdDesc(unitID: UnitID, cmdDescID: integer, cmdArray: CommandDescription) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `cmdDescID` | `integer` | да | — |  |
| 3 | `cmdArray` | `CommandDescription` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:8024](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8024)

**Регистрация в C++:** `EditUnitCmdDesc` — [rts/Lua/LuaSyncedCtrl.cpp:383](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L383)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ForceUnitCollisionUpdate` {#fn-spring-forceunitcollisionupdate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ForceUnitCollisionUpdate(unitID: UnitID) -> nil
```

Prevent collision checks from working on outdated data

There's a rare edge case that requires units to be in specific positions
and being shot by specific weapons but which can result in shots ghosting
through the unit. This is because the unit's collision volume is stale.
The `movement.unitQuadPositionUpdateRate` modrule controls this behaviour
and can guarantee 100% correctness if set to 1, but the default value is 3
and large-scale games generally don't want to set it so low. This function
lets you guarantee success for important weapons regardless of how high
the normal update rate is set.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7342](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7342)

**Регистрация в C++:** `ForceUnitCollisionUpdate` — [rts/Lua/LuaSyncedCtrl.cpp:370](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L370)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GameOver` {#fn-spring-gameover}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GameOver(winningAllyTeamIDs: AllyTeamID[]) -> integer teams
```

Declare game over.

Pass multiple winners to declare a draw. Pass no arguments if undecided (e.g.
when dropped from the host).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `winningAllyTeamIDs` | `AllyTeamID[]` | да | — | List of winning ally team IDs. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `teams` | Number of accepted (valid) ally teams. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1119](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1119)

**Регистрация в C++:** `GameOver` — [rts/Lua/LuaSyncedCtrl.cpp:156](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L156)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetCOBScriptID` {#fn-spring-getcobscriptid}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetCOBScriptID(unitID: UnitID, funcName: string) -> integer? funcID
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `funcName` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `funcID` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1814](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1814)

**Регистрация в C++:** `GetCOBScriptID` — [rts/Lua/LuaSyncedCtrl.cpp:321](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L321)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitPhysicalState` {#fn-spring-getunitphysicalstate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitPhysicalState(unitID: UnitID) -> integer physicalState
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `physicalState` | Unit's PhysicalState bitmask |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:3581](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3581)

**Регистрация в C++:** `GetUnitPhysicalState` — [rts/Lua/LuaSyncedCtrl.cpp:224](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L224)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderArrayToUnit` {#fn-spring-giveorderarraytounit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GiveOrderArrayToUnit(unitID: UnitID, commands: CreateCommand[]) -> boolean ordersGiven
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `commands` | `CreateCommand[]` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `ordersGiven` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6147](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6147)

**Регистрация в C++:** `GiveOrderArrayToUnit` — [rts/Lua/LuaSyncedCtrl.cpp:329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L329); `GiveOrderArrayToUnit` — [rts/Lua/LuaUnsyncedCtrl.cpp:254](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L254)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderArrayToUnit` {#fn-spring-giveorderarraytounit-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GiveOrderArrayToUnit(unitID: UnitID, commands: CreateCommand[]) -> boolean ordersGiven
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — | Unit ID. |
| 2 | `commands` | `CreateCommand[]` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `ordersGiven` | `true` if any orders were sent, otherwise `false`. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3690](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3690)

**Регистрация в C++:** `GiveOrderArrayToUnit` — [rts/Lua/LuaSyncedCtrl.cpp:329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L329); `GiveOrderArrayToUnit` — [rts/Lua/LuaUnsyncedCtrl.cpp:254](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L254)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderArrayToUnitArray` {#fn-spring-giveorderarraytounitarray}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GiveOrderArrayToUnitArray(unitIDs: UnitID[], commands: CreateCommand[], pairwise: boolean?) -> integer unitsOrdered
```

When `pairwise` is `false`, assign all commands to each unit.

When `true`, assign commands according to index between units and cmds arrays.

If `len(unitArray) < len(cmdArray)` only the first `len(unitArray)` commands
will be assigned, and vice-versa.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitIDs` | `UnitID[]` | да | — | Array of unit IDs. |
| 2 | `commands` | `CreateCommand[]` | да | — |  |
| 3 | `pairwise` | `boolean?` | нет | `false` | (Default: `false`) When `true`, assign commands to units by index. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `unitsOrdered` | The number of units ordered. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6226)

**Регистрация в C++:** `GiveOrderArrayToUnitArray` — [rts/Lua/LuaSyncedCtrl.cpp:331](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L331); `GiveOrderArrayToUnitArray` — [rts/Lua/LuaUnsyncedCtrl.cpp:256](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L256)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderArrayToUnitArray` {#fn-spring-giveorderarraytounitarray-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GiveOrderArrayToUnitArray(unitIDs: UnitID[], commands: CreateCommand[], pairwise: boolean?) -> boolean ordersGiven
```

When `pairwise` is `false`, assign all commands to each unit.

When `true`, assign commands according to index between units and cmds arrays.

If `len(unitArray) < len(cmdArray)` only the first `len(unitArray)` commands
will be assigned, and vice-versa.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitIDs` | `UnitID[]` | да | — | Array of unit IDs. |
| 2 | `commands` | `CreateCommand[]` | да | — |  |
| 3 | `pairwise` | `boolean?` | нет | — | (Default: `false`) When `true`, assign commands to units by index. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `ordersGiven` | `true` if any orders were sent, otherwise `false`. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3755](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3755)

**Регистрация в C++:** `GiveOrderArrayToUnitArray` — [rts/Lua/LuaSyncedCtrl.cpp:331](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L331); `GiveOrderArrayToUnitArray` — [rts/Lua/LuaUnsyncedCtrl.cpp:256](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L256)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderArrayToUnitMap` {#fn-spring-giveorderarraytounitmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GiveOrderArrayToUnitMap(unitMap: table<UnitID, any>, commands: CreateCommand[]) -> integer unitsOrdered
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitMap` | `table<UnitID, any>` | да | — | A table with unit IDs as keys. |
| 2 | `commands` | `CreateCommand[]` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `unitsOrdered` | The number of units ordered. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6186](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6186)

**Регистрация в C++:** `GiveOrderArrayToUnitMap` — [rts/Lua/LuaSyncedCtrl.cpp:330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L330); `GiveOrderArrayToUnitMap` — [rts/Lua/LuaUnsyncedCtrl.cpp:255](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L255)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderArrayToUnitMap` {#fn-spring-giveorderarraytounitmap-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GiveOrderArrayToUnitMap(unitMap: table<UnitID, any>, commands: CreateCommand[]) -> boolean ordersGiven
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitMap` | `table<UnitID, any>` | да | — | A table with unit IDs as keys. |
| 2 | `commands` | `CreateCommand[]` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `ordersGiven` | `true` if any orders were sent, otherwise `false`. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3723](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3723)

**Регистрация в C++:** `GiveOrderArrayToUnitMap` — [rts/Lua/LuaSyncedCtrl.cpp:330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L330); `GiveOrderArrayToUnitMap` — [rts/Lua/LuaUnsyncedCtrl.cpp:255](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L255)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderToUnit` {#fn-spring-giveordertounit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GiveOrderToUnit(unitID: UnitID, cmdID: CMD|integer, params: CreateCommandParams?, options: CreateCommandOptions?, timeout: integer?) -> boolean unitOrdered
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `cmdID` | `CMD\|integer` | да | — | The command ID. |
| 3 | `params` | `CreateCommandParams?` | нет | — | Parameters for the given command. |
| 4 | `options` | `CreateCommandOptions?` | нет | — |  |
| 5 | `timeout` | `integer?` | нет | — | Absolute frame number. The command will be discarded after this frame. Only respected by mobile units. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `unitOrdered` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6024](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6024)

**Регистрация в C++:** `GiveOrderToUnit` — [rts/Lua/LuaSyncedCtrl.cpp:326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L326); `GiveOrderToUnit` — [rts/Lua/LuaUnsyncedCtrl.cpp:251](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L251)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderToUnit` {#fn-spring-giveordertounit-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GiveOrderToUnit(unitID: UnitID, cmdID: CMD|integer, params: CreateCommandParams?, options: CreateCommandOptions?, timeout: integer?) -> boolean
```

Give order to specific unit.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `cmdID` | `CMD\|integer` | да | — | The command ID. |
| 3 | `params` | `CreateCommandParams?` | нет | — | Parameters for the given command. |
| 4 | `options` | `CreateCommandOptions?` | нет | — |  |
| 5 | `timeout` | `integer?` | нет | — | Absolute frame number. The command will be discarded after this frame. Only respected by mobile units. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3593](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3593)

**Регистрация в C++:** `GiveOrderToUnit` — [rts/Lua/LuaSyncedCtrl.cpp:326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L326); `GiveOrderToUnit` — [rts/Lua/LuaUnsyncedCtrl.cpp:251](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L251)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderToUnitArray` {#fn-spring-giveordertounitarray}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GiveOrderToUnitArray(unitIDs: UnitID[], cmdID: CMD|integer, params: CreateCommandParams?, options: CreateCommandOptions?, timeout: integer?) -> integer unitsOrdered
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitIDs` | `UnitID[]` | да | — | An array of unit IDs. |
| 2 | `cmdID` | `CMD\|integer` | да | — | The command ID. |
| 3 | `params` | `CreateCommandParams?` | нет | — | Parameters for the given command. |
| 4 | `options` | `CreateCommandOptions?` | нет | — |  |
| 5 | `timeout` | `integer?` | нет | — | Absolute frame number. The command will be discarded after this frame. Only respected by mobile units. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `unitsOrdered` | The number of units ordered. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6103)

**Регистрация в C++:** `GiveOrderToUnitArray` — [rts/Lua/LuaSyncedCtrl.cpp:328](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L328); `GiveOrderToUnitArray` — [rts/Lua/LuaUnsyncedCtrl.cpp:253](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L253)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderToUnitArray` {#fn-spring-giveordertounitarray-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GiveOrderToUnitArray(unitIDs: UnitID[], cmdID: CMD|integer, params: CreateCommandParams?, options: CreateCommandOptions?, timeout: integer?) -> boolean ordersGiven
```

Give order to an array of units.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitIDs` | `UnitID[]` | да | — | Array of unit IDs. |
| 2 | `cmdID` | `CMD\|integer` | да | — | The command ID. |
| 3 | `params` | `CreateCommandParams?` | нет | — | Parameters for the given command. |
| 4 | `options` | `CreateCommandOptions?` | нет | — |  |
| 5 | `timeout` | `integer?` | нет | — | Absolute frame number. The command will be discarded after this frame. Only respected by mobile units. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `ordersGiven` | `true` if any orders were sent, otherwise `false`. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3659](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3659)

**Регистрация в C++:** `GiveOrderToUnitArray` — [rts/Lua/LuaSyncedCtrl.cpp:328](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L328); `GiveOrderToUnitArray` — [rts/Lua/LuaUnsyncedCtrl.cpp:253](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L253)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderToUnitMap` {#fn-spring-giveordertounitmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GiveOrderToUnitMap(unitMap: table<UnitID, any>, cmdID: CMD|integer, params: CreateCommandParams?, options: CreateCommandOptions?, timeout: integer?) -> integer unitsOrdered
```

Give order to multiple units, specified by table keys.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitMap` | `table<UnitID, any>` | да | — | A table with unit IDs as keys. |
| 2 | `cmdID` | `CMD\|integer` | да | — | The command ID. |
| 3 | `params` | `CreateCommandParams?` | нет | — | Parameters for the given command. |
| 4 | `options` | `CreateCommandOptions?` | нет | — |  |
| 5 | `timeout` | `integer?` | нет | — | Absolute frame number. The command will be discarded after this frame. Only respected by mobile units. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `unitsOrdered` | The number of units ordered. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6060](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6060)

**Регистрация в C++:** `GiveOrderToUnitMap` — [rts/Lua/LuaSyncedCtrl.cpp:327](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L327); `GiveOrderToUnitMap` — [rts/Lua/LuaUnsyncedCtrl.cpp:252](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L252)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrderToUnitMap` {#fn-spring-giveordertounitmap-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GiveOrderToUnitMap(unitMap: table<UnitID, any>, cmdID: CMD|integer, params: CreateCommandParams?, options: CreateCommandOptions?, timeout: integer?) -> boolean orderGiven
```

Give order to multiple units, specified by table keys.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitMap` | `table<UnitID, any>` | да | — | A table with unit IDs as keys. |
| 2 | `cmdID` | `CMD\|integer` | да | — | The command ID. |
| 3 | `params` | `CreateCommandParams?` | нет | — | Parameters for the given command. |
| 4 | `options` | `CreateCommandOptions?` | нет | — |  |
| 5 | `timeout` | `integer?` | нет | — | Absolute frame number. The command will be discarded after this frame. Only respected by mobile units. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `orderGiven` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3627](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3627)

**Регистрация в C++:** `GiveOrderToUnitMap` — [rts/Lua/LuaSyncedCtrl.cpp:327](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L327); `GiveOrderToUnitMap` — [rts/Lua/LuaUnsyncedCtrl.cpp:252](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L252)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.InsertUnitCmdDesc` {#fn-spring-insertunitcmddesc}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.InsertUnitCmdDesc(unitID: UnitID, index: integer, cmdDesc: CommandDescription) -> nil
```

Insert a command description at a specific index.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `index` | `integer` | да | — |  |
| 3 | `cmdDesc` | `CommandDescription` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:8056](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8056)

**Регистрация в C++:** `InsertUnitCmdDesc` — [rts/Lua/LuaSyncedCtrl.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L384)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.InsertUnitCmdDesc` {#fn-spring-insertunitcmddesc-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.InsertUnitCmdDesc(unitID: UnitID, cmdDesc: CommandDescription) -> nil
```

Insert a command description at the last position.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `cmdDesc` | `CommandDescription` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:8064](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8064)

**Регистрация в C++:** `InsertUnitCmdDesc` — [rts/Lua/LuaSyncedCtrl.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L384)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.KillTeam` {#fn-spring-killteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.KillTeam(teamID: TeamID) -> nil
```

Will declare a team to be dead (no further orders can be assigned to such teams units).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1088](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1088)

**Регистрация в C++:** `KillTeam` — [rts/Lua/LuaSyncedCtrl.cpp:154](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L154)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.LevelHeightMap` {#fn-spring-levelheightmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.LevelHeightMap(x: number, z: number, height: number) -> nil
```

Set the height of a point in the world.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6356](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6356)

**Регистрация в C++:** `LevelHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:333](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L333)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.LevelHeightMap` {#fn-spring-levelheightmap-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.LevelHeightMap(x1: number, z1: number, x2: number, z2: number, height: number?) -> nil
```

Set the height of a rectangle area in the world.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x1` | `number` | да | — |  |
| 2 | `z1` | `number` | да | — |  |
| 3 | `x2` | `number` | да | — |  |
| 4 | `z2` | `number` | да | — |  |
| 5 | `height` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6364](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6364)

**Регистрация в C++:** `LevelHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:333](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L333)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.LevelOriginalHeightMap` {#fn-spring-leveloriginalheightmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.LevelOriginalHeightMap(x: number, z: number, height: number) -> nil
```

Set the height of a point in the original map height cache.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6661](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6661)

**Регистрация в C++:** `LevelOriginalHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:341](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L341)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.LevelOriginalHeightMap` {#fn-spring-leveloriginalheightmap-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.LevelOriginalHeightMap(x1: number, z1: number, x2: number, z2: number, height: number) -> nil
```

Set the height of a rectangle area in the original map height cache.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x1` | `number` | да | — |  |
| 2 | `z1` | `number` | да | — |  |
| 3 | `x2` | `number` | да | — |  |
| 4 | `z2` | `number` | да | — |  |
| 5 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6669](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6669)

**Регистрация в C++:** `LevelOriginalHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:341](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L341)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.LevelSmoothMesh` {#fn-spring-levelsmoothmesh}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.LevelSmoothMesh(x: number, z: number, height: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6953](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6953)

**Регистрация в C++:** `LevelSmoothMesh` — [rts/Lua/LuaSyncedCtrl.cpp:351](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L351)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.LevelSmoothMesh` {#fn-spring-levelsmoothmesh-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.LevelSmoothMesh(x1: number, z1: number, x2: number, z2: number, height: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x1` | `number` | да | — |  |
| 2 | `z1` | `number` | да | — |  |
| 3 | `x2` | `number` | да | — |  |
| 4 | `z2` | `number` | да | — |  |
| 5 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6959)

**Регистрация в C++:** `LevelSmoothMesh` — [rts/Lua/LuaSyncedCtrl.cpp:351](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L351)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RebuildSmoothMesh` {#fn-spring-rebuildsmoothmesh}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.RebuildSmoothMesh() -> nil
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6938](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6938)

**Регистрация в C++:** `RebuildSmoothMesh` — [rts/Lua/LuaSyncedCtrl.cpp:349](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L349)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RemoveGrass` {#fn-spring-removegrass}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.RemoveGrass(x: number, z: number) -> nil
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
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4722](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4722)

**Регистрация в C++:** `RemoveGrass` — [rts/Lua/LuaSyncedCtrl.cpp:267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L267)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RemoveObjectDecal` {#fn-spring-removeobjectdecal}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.RemoveObjectDecal(unitID: UnitID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4684](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4684)

**Регистрация в C++:** `RemoveObjectDecal` — [rts/Lua/LuaSyncedCtrl.cpp:265](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L265)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RemoveUnitCmdDesc` {#fn-spring-removeunitcmddesc}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.RemoveUnitCmdDesc(unitID: UnitID, cmdDescID: integer?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `cmdDescID` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:8105](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8105)

**Регистрация в C++:** `RemoveUnitCmdDesc` — [rts/Lua/LuaSyncedCtrl.cpp:385](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L385)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RevertHeightMap` {#fn-spring-revertheightmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.RevertHeightMap(x: number, z: number, height: number) -> nil
```

Restore map height at a point in the world.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6436](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6436)

**Регистрация в C++:** `RevertHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:335](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L335)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RevertHeightMap` {#fn-spring-revertheightmap-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.RevertHeightMap(x1: number, z1: number, x2: number, z2: number, height: number?) -> nil
```

Restore map height of a rectangle area in the world.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x1` | `number` | да | — |  |
| 2 | `z1` | `number` | да | — |  |
| 3 | `x2` | `number` | да | — |  |
| 4 | `z2` | `number` | да | — |  |
| 5 | `height` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6444)

**Регистрация в C++:** `RevertHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:335](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L335)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RevertOriginalHeightMap` {#fn-spring-revertoriginalheightmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.RevertOriginalHeightMap(x: number, z: number, height: number) -> nil
```

Restore original map height at a point in the world.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `height` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6736](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6736)

**Регистрация в C++:** `RevertOriginalHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:343](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L343)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RevertOriginalHeightMap` {#fn-spring-revertoriginalheightmap-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.RevertOriginalHeightMap(x1: number, z1: number, x2: number, z2: number, height: number?) -> nil
```

Restore original map height over a rectangle in the world.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x1` | `number` | да | — |  |
| 2 | `z1` | `number` | да | — |  |
| 3 | `x2` | `number` | да | — |  |
| 4 | `z2` | `number` | да | — |  |
| 5 | `height` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:6744](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6744)

**Регистрация в C++:** `RevertOriginalHeightMap` — [rts/Lua/LuaSyncedCtrl.cpp:343](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L343)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RevertSmoothMesh` {#fn-spring-revertsmoothmesh}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.RevertSmoothMesh(x: number, z: number, origFactor: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `origFactor` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7015](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7015)

**Регистрация в C++:** `RevertSmoothMesh` — [rts/Lua/LuaSyncedCtrl.cpp:353](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L353)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RevertSmoothMesh` {#fn-spring-revertsmoothmesh-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.RevertSmoothMesh(x1: number, z1: number, x2: number, z2: number, origFactor: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x1` | `number` | да | — |  |
| 2 | `z1` | `number` | да | — |  |
| 3 | `x2` | `number` | да | — |  |
| 4 | `z2` | `number` | да | — |  |
| 5 | `origFactor` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7021](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7021)

**Регистрация в C++:** `RevertSmoothMesh` — [rts/Lua/LuaSyncedCtrl.cpp:353](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L353)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetAlly` {#fn-spring-setally}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetAlly(firstAllyTeamID: AllyTeamID, secondAllyTeamID: AllyTeamID, ally: boolean) -> nil
```

Changes the value of the (one-sided) alliance between: firstAllyTeamID -> secondAllyTeamID.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `firstAllyTeamID` | `AllyTeamID` | да | — |  |
| 2 | `secondAllyTeamID` | `AllyTeamID` | да | — |  |
| 3 | `ally` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:890](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L890)

**Регистрация в C++:** `SetAlly` — [rts/Lua/LuaSyncedCtrl.cpp:152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L152)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetAllyTeamStartBox` {#fn-spring-setallyteamstartbox}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetAllyTeamStartBox(allyTeamID: AllyTeamID, xMin: number, zMin: number, xMax: number, zMax: number) -> nil
```

Changes the start box position of an allyTeam.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `allyTeamID` | `AllyTeamID` | да | — |  |
| 2 | `xMin` | `number` | да | — | left start box boundary (elmos) |
| 3 | `zMin` | `number` | да | — | top start box boundary (elmos) |
| 4 | `xMax` | `number` | да | — | right start box boundary (elmos) |
| 5 | `zMax` | `number` | да | — | bottom start box boundary (elmos) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:913](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L913)

**Регистрация в C++:** `SetAllyTeamStartBox` — [rts/Lua/LuaSyncedCtrl.cpp:153](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L153)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetCheatingEnabled` {#fn-spring-setcheatingenabled}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetCheatingEnabled(cheatsEnabled: boolean) -> nil
```

Changes whether activating cheats is allowed.
Note that already activated cheats (e.g. god mode) stay active even if you disallow activating.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `cheatsEnabled` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:1048](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1048)

**Регистрация в C++:** `SetCheatingEnabled` — [rts/Lua/LuaSyncedCtrl.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L158)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetExperienceGrade` {#fn-spring-setexperiencegrade}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetExperienceGrade(expGrade: number, ExpPowerScale: number?, ExpHealthScale: number?, ExpReloadScale: number?) -> nil
```

Defines how often `Callins.UnitExperience` will be called.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `expGrade` | `number` | да | — |  |
| 2 | `ExpPowerScale` | `number?` | нет | — |  |
| 3 | `ExpHealthScale` | `number?` | нет | — |  |
| 4 | `ExpReloadScale` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:7858](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7858)

**Регистрация в C++:** `SetExperienceGrade` — [rts/Lua/LuaSyncedCtrl.cpp:388](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L388)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFactoryBuggerOff` {#fn-spring-setfactorybuggeroff}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetFactoryBuggerOff(unitID: UnitID, buggerOff: boolean?, offset: number?, radius: number?, relHeading: Heading?, spherical: boolean?, forced: boolean?) -> nil|number buggerOff
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `buggerOff` | `boolean?` | нет | `f->boPerform` |  |
| 3 | `offset` | `number?` | нет | `f->boOffset` |  |
| 4 | `radius` | `number?` | нет | `f->boRadius` |  |
| 5 | `relHeading` | `Heading?` | нет | `f->boRelHeading` |  |
| 6 | `spherical` | `boolean?` | нет | `f->boSherical` |  |
| 7 | `forced` | `boolean?` | нет | `f->boForced` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil\|number` | `buggerOff` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4329)

**Регистрация в C++:** `SetFactoryBuggerOff` — [rts/Lua/LuaSyncedCtrl.cpp:253](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L253)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFeatureAlwaysVisible` {#fn-spring-setfeaturealwaysvisible}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetFeatureAlwaysVisible(featureID: FeatureID, enable: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `enable` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:4880](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4880)

**Регистрация в C++:** `SetFeatureAlwaysVisible` — [rts/Lua/LuaSyncedCtrl.cpp:269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L269)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFeatureBlocking` {#fn-spring-setfeatureblocking}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetFeatureBlocking(featureID: FeatureID, isBlocking: boolean?, isSolidObjectCollidable: boolean?, isProjectileCollidable: boolean?, isRaySegmentCollidable: boolean?, crushable: boolean?, blockEnemyPushing: boolean?, blockHeightChanges: boolean?) -> boolean isBlocking
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `isBlocking` | `boolean?` | нет | — | If `true` add this feature to the `GroundBlockingMap`, but only if it collides with solid objects (or is being set to collide with the `isSolidObjectCollidable` argument). If `false`, remove this feature from the `GroundBlockingMap`. No change if `nil`. |
| 3 | `isSolidObjectCollidable` | `boolean?` | нет | — | Enable or disable collision with solid objects, or no change if `nil`. |
| 4 | `isProjectileCollidable` | `boolean?` | нет | — | Enable or disable collision with projectiles, or no change if `nil`. |
| 5 | `isRaySegmentCollidable` | `boolean?` | нет | — | Enable or disable collision with ray segments, or no change if `nil`. |
| 6 | `crushable` | `boolean?` | нет | — | Enable or disable crushable, or no change if `nil`. |
| 7 | `blockEnemyPushing` | `boolean?` | нет | — | Enable or disable blocking enemy pushing, or no change if `nil`. |
| 8 | `blockHeightChanges` | `boolean?` | нет | — | Enable or disable blocking height changes, or no change if `nil`. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `isBlocking` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:5265](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5265)

**Регистрация в C++:** `SetFeatureBlocking` — [rts/Lua/LuaSyncedCtrl.cpp:287](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L287)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFeatureCollisionVolumeData` {#fn-spring-setfeaturecollisionvolumedata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetFeatureCollisionVolumeData(featureID: FeatureID, scaleX: number, scaleY: number, scaleZ: number, offsetX: number, offsetY: number, offsetZ: number, vType: integer, tType: integer, Axis: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `scaleX` | `number` | да | — |  |
| 3 | `scaleY` | `number` | да | — |  |
| 4 | `scaleZ` | `number` | да | — |  |
| 5 | `offsetX` | `number` | да | — |  |
| 6 | `offsetY` | `number` | да | — |  |
| 7 | `offsetZ` | `number` | да | — |  |
| 8 | `vType` | `integer` | да | — |  |
| 9 | `tType` | `integer` | да | — |  |
| 10 | `Axis` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:5387](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5387)

**Регистрация в C++:** `SetFeatureCollisionVolumeData` — [rts/Lua/LuaSyncedCtrl.cpp:291](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L291)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFeatureDirection` {#fn-spring-setfeaturedirection}

**call-out** · **VERIFIED_SOURCE** · **deprecated**

```lua
Spring.SetFeatureDirection(featureID: FeatureID, frontx: number, fronty: number, frontz: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `frontx` | `number` | да | — |  |
| 3 | `fronty` | `number` | да | — |  |
| 4 | `frontz` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:5197](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5197)

**Регистрация в C++:** `SetFeatureDirection` — [rts/Lua/LuaSyncedCtrl.cpp:284](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L284)

!!! warning "Deprecated"
    It's strongly that you use the overload that accepts

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFeatureDirection` {#fn-spring-setfeaturedirection-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.SetFeatureDirection(featureID: FeatureID, frontx: number, fronty: number, frontz: number, rightx: number, righty: number, rightz: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `frontx` | `number` | да | — |  |
| 3 | `fronty` | `number` | да | — |  |
| 4 | `frontz` | `number` | да | — |  |
| 5 | `rightx` | `number` | да | — |  |
| 6 | `righty` | `number` | да | — |  |
| 7 | `rightz` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaSyncedCtrl.cpp:5212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5212)

**Регистрация в C++:** `SetFeatureDirection` — [rts/Lua/LuaSyncedCtrl.cpp:284](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L284)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
