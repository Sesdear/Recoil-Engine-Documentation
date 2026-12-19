<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Spring.UnitRendering — ClearDeferredMaterialUniform — SetUnitLuaDraw

Таблица доступна только в unsynced-контексте LuaRules. См. [Рендеринг](../../rendering/index.md).

Страниц в группе: 1; функций на странице: 17.

---

### `Spring.UnitRendering.ClearDeferredMaterialUniform` {#fn-spring-unitrendering-cleardeferredmaterialuniform}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.ClearDeferredMaterialUniform(objectID: ObjectID, ...: any) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `...` | `any` | нет | — | uniform indices |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:633](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L633)

**Регистрация в C++:** `LuaObjectRenderingImpl::ClearDeferredMaterialUniform` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.ClearForwardMaterialUniform` {#fn-spring-unitrendering-clearforwardmaterialuniform}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.ClearForwardMaterialUniform(objectID: ObjectID, ...: any) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `...` | `any` | нет | — | uniform indices |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:639](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L639)

**Регистрация в C++:** `LuaObjectRenderingImpl::ClearForwardMaterialUniform` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.Debug` {#fn-spring-unitrendering-debug}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.Debug(objectID: ObjectID) -> nil
```

Print debug info about the object's material data.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:729](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L729)

**Регистрация в C++:** `LuaObjectRenderingImpl::Debug` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.GetLODCount` {#fn-spring-unitrendering-getlodcount}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.GetLODCount(objectID: ObjectID) -> integer lodCount, integer currentLOD
```

Get the number of LOD levels and the current LOD.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `lodCount` |  |
| `integer` | `currentLOD` |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:136](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L136)

**Регистрация в C++:** `LuaObjectRenderingImpl::GetLODCount` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.GetMaterial` {#fn-spring-unitrendering-getmaterial}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.GetMaterial(objectID: ObjectID, lodLevel: integer, materialName: string) -> userdata matRef
```

Get a material reference for a LOD level.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `lodLevel` | `integer` | да | — |  |
| 3 | `materialName` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `userdata` | `matRef` |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L386)

**Регистрация в C++:** `LuaObjectRenderingImpl::GetMaterial` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetDeferredMaterialUniform` {#fn-spring-unitrendering-setdeferredmaterialuniform}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetDeferredMaterialUniform(objectID: ObjectID, ...: any) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `...` | `any` | нет | — | uniform values |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:584](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L584)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetDeferredMaterialUniform` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetFeatureLuaDraw` {#fn-spring-unitrendering-setfeatureluadraw}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetFeatureLuaDraw(featureID: FeatureID, enable: boolean) -> nil
```

Enable or disable custom Lua drawing for a feature.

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

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:678](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L678)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetFeatureLuaDraw` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetForwardMaterialUniform` {#fn-spring-unitrendering-setforwardmaterialuniform}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetForwardMaterialUniform(objectID: ObjectID, ...: any) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `...` | `any` | нет | — | uniform values |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:590](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L590)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetForwardMaterialUniform` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetLODCount` {#fn-spring-unitrendering-setlodcount}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetLODCount(objectID: ObjectID, lodCount: integer) -> nil
```

Set the number of LOD levels.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `lodCount` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L158)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetLODCount` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetLODDistance` {#fn-spring-unitrendering-setloddistance}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetLODDistance(objectID: ObjectID, lodLevel: integer, lodDistance: number) -> nil
```

Set the LOD transition distance for a given level (scaled for 45-degree FOV).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `lodLevel` | `integer` | да | — |  |
| 3 | `lodDistance` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L210)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetLODDistance` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetLODLength` {#fn-spring-unitrendering-setlodlength}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetLODLength(objectID: ObjectID, lodLevel: integer, lodLength: number) -> nil
```

Set the LOD transition length for a given level.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `lodLevel` | `integer` | да | — |  |
| 3 | `lodLength` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L195)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetLODLength` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetMaterial` {#fn-spring-unitrendering-setmaterial}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetMaterial(objectID: ObjectID, lodLevel: integer, materialName: string, materialTable: table) -> nil
```

Set a material for a LOD level.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `lodLevel` | `integer` | да | — |  |
| 3 | `materialName` | `string` | да | — |  |
| 4 | `materialTable` | `table` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:416](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L416)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetMaterial` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetMaterialDisplayLists` {#fn-spring-unitrendering-setmaterialdisplaylists}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetMaterialDisplayLists(objectID: ObjectID, lodLevel: integer, materialName: string, displayListTable: table) -> nil
```

Set display lists for a material.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `lodLevel` | `integer` | да | — |  |
| 3 | `materialName` | `string` | да | — |  |
| 4 | `displayListTable` | `table` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:487](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L487)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetMaterialDisplayLists` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetMaterialLastLOD` {#fn-spring-unitrendering-setmateriallastlod}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetMaterialLastLOD(objectID: ObjectID, materialName: string, lastLOD: integer) -> nil
```

Set the last LOD level that uses a given material.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `materialName` | `string` | да | — |  |
| 3 | `lastLOD` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:461](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L461)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetMaterialLastLOD` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetPieceList` {#fn-spring-unitrendering-setpiecelist}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetPieceList(objectID: ObjectID, lodLevel: integer, piece: integer, ...: any) -> nil
```

Set a display list for a piece at a given LOD and material.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `objectID` | `ObjectID` | да | — |  |
| 2 | `lodLevel` | `integer` | да | — |  |
| 3 | `piece` | `integer` | да | — |  |
| 4 | `...` | `any` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:231](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L231)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetPieceList` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetProjectileLuaDraw` {#fn-spring-unitrendering-setprojectileluadraw}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetProjectileLuaDraw(projectileID: ProjectileID, enable: boolean) -> nil
```

Enable or disable custom Lua drawing for a projectile.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |
| 2 | `enable` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:691](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L691)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetProjectileLuaDraw` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitRendering.SetUnitLuaDraw` {#fn-spring-unitrendering-setunitluadraw}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitRendering.SetUnitLuaDraw(unitID: UnitID, enable: boolean) -> nil
```

Enable or disable custom Lua drawing for a unit.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `enable` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaRules (unsynced)

**Источник:** [rts/Lua/LuaObjectRendering.cpp:665](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L665)

**Регистрация в C++:** `LuaObjectRenderingImpl::SetUnitLuaDraw` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
