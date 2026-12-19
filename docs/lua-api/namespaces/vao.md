<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# VAO — VAO:AddFeatureDefsToSubmission — VAO:Submit

Страниц в группе: 1; функций на странице: 12.

---

### `VAO:AddFeatureDefsToSubmission` {#fn-vao-addfeaturedefstosubmission}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:AddFeatureDefsToSubmission(featureDefIDs: FeatureDefID|FeatureDefID[]) -> integer submittedCount
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureDefIDs` | `FeatureDefID\|FeatureDefID[]` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `submittedCount` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:497](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L497)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VAO:AddFeaturesToSubmission` {#fn-vao-addfeaturestosubmission}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:AddFeaturesToSubmission(featureIDs: FeatureID|FeatureID[]) -> integer submittedCount
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureIDs` | `FeatureID\|FeatureID[]` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `submittedCount` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:477](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L477)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VAO:AddUnitDefsToSubmission` {#fn-vao-addunitdefstosubmission}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:AddUnitDefsToSubmission(unitDefIDs: UnitDefID|UnitDefID[]) -> integer submittedCount
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDefIDs` | `UnitDefID\|UnitDefID[]` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `submittedCount` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:487](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L487)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VAO:AddUnitsToSubmission` {#fn-vao-addunitstosubmission}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:AddUnitsToSubmission(unitIDs: UnitID|UnitID[]) -> integer submittedCount
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitIDs` | `UnitID\|UnitID[]` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `submittedCount` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:467](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L467)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VAO:AttachIndexBuffer` {#fn-vao-attachindexbuffer}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:AttachIndexBuffer(vbo: VBO) -> nil
```

Attaches a VBO to be used as an index buffer

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `vbo` | `VBO` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:118](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L118)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VAO:AttachInstanceBuffer` {#fn-vao-attachinstancebuffer}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:AttachInstanceBuffer(vbo: VBO) -> nil
```

Attaches a VBO to be used as an instance buffer

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `vbo` | `VBO` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:106](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L106)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VAO:AttachVertexBuffer` {#fn-vao-attachvertexbuffer}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:AttachVertexBuffer(vbo: VBO) -> nil
```

Attaches a VBO to be used as a vertex buffer

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `vbo` | `VBO` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:94](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L94)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VAO:Delete` {#fn-vao-delete}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:Delete() -> nil
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L40)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VAO:DrawArrays` {#fn-vao-drawarrays}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:DrawArrays(glEnum: GL, vertexCount: integer?, vertexFirst: integer?, instanceCount: integer?, instanceFirst: integer?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `glEnum` | `GL` | да | — | primitivesMode |
| 2 | `vertexCount` | `integer?` | нет | — |  |
| 3 | `vertexFirst` | `integer?` | нет | — |  |
| 4 | `instanceCount` | `integer?` | нет | — |  |
| 5 | `instanceFirst` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:368](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L368)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VAO:DrawElements` {#fn-vao-drawelements}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:DrawElements(glEnum: GL, drawCount: integer?, baseIndex: integer?, instanceCount: integer?, baseVertex: integer?, baseInstance: integer?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `glEnum` | `GL` | да | — | primitivesMode |
| 2 | `drawCount` | `integer?` | нет | — |  |
| 3 | `baseIndex` | `integer?` | нет | — |  |
| 4 | `instanceCount` | `integer?` | нет | — |  |
| 5 | `baseVertex` | `integer?` | нет | — |  |
| 6 | `baseInstance` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:405](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L405)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VAO:RemoveFromSubmission` {#fn-vao-removefromsubmission}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:RemoveFromSubmission(index: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `index` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:507](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L507)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VAO:Submit` {#fn-vao-submit}

**метод** · **VERIFIED_SOURCE**

```lua
VAO:Submit() -> nil
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVAOImpl.cpp:532](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L532)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
