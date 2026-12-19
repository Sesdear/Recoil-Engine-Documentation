<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# VBO — VBO:BindBufferRange — VBO:Upload

Страниц в группе: 1; функций на странице: 16.

---

### `VBO:BindBufferRange` {#fn-vbo-bindbufferrange}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:BindBufferRange(index: integer, elementOffset: integer?, elementCount: integer?, target: GL?) -> integer bindingIndex
```

Bind a range within a buffer object to an indexed buffer target

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `index` | `integer` | да | — | Should be in the range between `5 < index < GL_MAX_UNIFORM_BUFFER_BINDINGS` value (usually 31). |
| 2 | `elementOffset` | `integer?` | нет | — |  |
| 3 | `elementCount` | `integer?` | нет | — |  |
| 4 | `target` | `GL?` | нет | — | glEnum |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `bindingIndex` | when successful, -1 otherwise |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:1421](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1421)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:CopyTo` {#fn-vbo-copyto}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:CopyTo(destVBO: VBO, copySizeInBytes: integer) -> boolean success
```

Copy the contents of the VBO to another VBO.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `destVBO` | `VBO` | да | — |  |
| 2 | `copySizeInBytes` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:1477](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1477)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:Define` {#fn-vbo-define}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:Define(size: integer, attribs: integer|VBOAttributeDef[]) -> nil
```

Specify the kind of VBO you will be using.

```lua
terrainVertexVBO:Define(numPoints, {{ id = 0, name = "pos", size = 2 }})
```

It is usually an array of vertex/color/uv data, but can also be an array of
instance uniforms.

If you want to specify multiple instances of something to render, you will
need to create another VBO, which also specifies the number of instances you
wish to render, and the size of the data passed to each instance.

If you want say 5 elements, and each element is defined in the layout:

```lua
{id = 0, name = "first", size = 1},{id = 1, name = "second", size = 2}}
```

Then the total size of your VBO will be `5 * (1 + 2)`.

They will be laid out consecutively: `[1,2],[1,2],[1,2],[1,2],[1,2]`.

This is important for when you call `VBO:Upload`, you need to make sure you
enter your data into the Lua array correctly.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `size` | `integer` | да | — | The maximum number of elements this VBO can have. |
| 2 | `attribs` | `integer\|VBOAttributeDef[]` | да | — | When integer, the maximum number of elements this VBO can have. Otherwise, an array of arrays specifying the layout. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:499](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L499)

**См. также:** `GL.OpenGL_Data_Types`, `VBO:Upload`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:Delete` {#fn-vbo-delete}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:Delete() -> nil
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L111)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:Download` {#fn-vbo-download}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:Download(attributeIndex: integer?, elementOffset: integer?, elementCount: integer?, forceGPURead: boolean?) -> number[] vboData
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `attributeIndex` | `integer?` | нет | — | (Default: `-1`) When supplied with non-default value: only data from specified attribute will be downloaded - otherwise all attributes are downloaded. |
| 2 | `elementOffset` | `integer?` | нет | — | (Default: `0`) download data starting from this element |
| 3 | `elementCount` | `integer?` | нет | — | number of elements to download |
| 4 | `forceGPURead` | `boolean?` | нет | — | (Default: `false`) Force downloading the data from GPU buffer as opposed to using shadow RAM buffer. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number[]` | `vboData` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:660](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L660)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:DumpDefinition` {#fn-vbo-dumpdefinition}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:DumpDefinition() -> nil
```

Logs the definition of the VBO to the console

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:1456](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1456)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:GetBufferSize` {#fn-vbo-getbuffersize}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:GetBufferSize() -> integer elementsCount, integer bufferSizeInBytes, integer size
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `elementsCount` |  |
| `integer` | `bufferSizeInBytes` |  |
| `integer` | `size` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:580](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L580)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:GetID` {#fn-vbo-getid}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:GetID() -> integer bufferID
```

Gets the OpenGL Buffer ID

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `bufferID` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:1516](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1516)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:InstanceDataFromFeatureDefIDs` {#fn-vbo-instancedatafromfeaturedefids}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:InstanceDataFromFeatureDefIDs(featureDefIDs: FeatureDefID|FeatureDefID[], attrID: integer, teamIdOpt: integer?, elementOffset: integer?) -> [integer,integer,integer,integer] instanceData, integer elementOffset, integer attrID
```

Fills in attribute data for each specified featureDefID

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureDefIDs` | `FeatureDefID\|FeatureDefID[]` | да | — |  |
| 2 | `attrID` | `integer` | да | — |  |
| 3 | `teamIdOpt` | `integer?` | нет | — |  |
| 4 | `elementOffset` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `[integer,integer,integer,integer]` | `instanceData` |  |
| `integer` | `elementOffset` |  |
| `integer` | `attrID` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:1234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1234)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:InstanceDataFromFeatureIDs` {#fn-vbo-instancedatafromfeatureids}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:InstanceDataFromFeatureIDs(featureIDs: FeatureID|FeatureID[], attrID: integer, teamIdOpt: integer?, elementOffset: integer?) -> [integer,integer,integer,integer] instanceData, integer elementOffset, integer attrID
```

Fills in attribute data for each specified featureID

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureIDs` | `FeatureID\|FeatureID[]` | да | — |  |
| 2 | `attrID` | `integer` | да | — |  |
| 3 | `teamIdOpt` | `integer?` | нет | — |  |
| 4 | `elementOffset` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `[integer,integer,integer,integer]` | `instanceData` |  |
| `integer` | `elementOffset` |  |
| `integer` | `attrID` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:1311](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1311)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:InstanceDataFromUnitDefIDs` {#fn-vbo-instancedatafromunitdefids}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:InstanceDataFromUnitDefIDs(unitDefIDs: UnitDefID|UnitDefID[], attrID: integer, teamIdOpt: integer?, elementOffset: integer?) -> [integer,integer,integer,integer] instanceData, integer elementOffset, integer attrID
```

Fills in attribute data for each specified unitDefID

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDefIDs` | `UnitDefID\|UnitDefID[]` | да | — |  |
| 2 | `attrID` | `integer` | да | — |  |
| 3 | `teamIdOpt` | `integer?` | нет | — |  |
| 4 | `elementOffset` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `[integer,integer,integer,integer]` | `instanceData` |  |
| `integer` | `elementOffset` |  |
| `integer` | `attrID` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:1195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1195)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:InstanceDataFromUnitIDs` {#fn-vbo-instancedatafromunitids}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:InstanceDataFromUnitIDs(unitIDs: UnitID|UnitID[], attrID: integer, teamIdOpt: integer?, elementOffset: integer?) -> [integer,integer,integer,integer] instanceData, integer elementOffset, integer attrID
```

Fills in attribute data for each specified unitID

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitIDs` | `UnitID\|UnitID[]` | да | — |  |
| 2 | `attrID` | `integer` | да | — |  |
| 3 | `teamIdOpt` | `integer?` | нет | — |  |
| 4 | `elementOffset` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `[integer,integer,integer,integer]` | `instanceData` |  |
| `integer` | `elementOffset` |  |
| `integer` | `attrID` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:1273](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1273)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:MatrixDataFromProjectileIDs` {#fn-vbo-matrixdatafromprojectileids}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:MatrixDataFromProjectileIDs(projectileIDs: ProjectileID|ProjectileID[], attrID: integer, teamIdOpt: integer?, elementOffset: integer?) -> number[] matDataVec, integer elemOffset, integer|[integer,integer,integer,integer] attrID
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileIDs` | `ProjectileID\|ProjectileID[]` | да | — |  |
| 2 | `attrID` | `integer` | да | — |  |
| 3 | `teamIdOpt` | `integer?` | нет | — |  |
| 4 | `elementOffset` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number[]` | `matDataVec` | Flattened 4x4 matrix(es) |
| `integer` | `elemOffset` |  |
| `integer\|[integer,integer,integer,integer]` | `attrID` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:1339](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1339)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:ModelsVBO` {#fn-vbo-modelsvbo}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:ModelsVBO() -> integer? size
```

Binds engine side vertex or index VBO containing models (units, features) data.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `size` | buffer size in bytes |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:1176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1176)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:UnbindBufferRange` {#fn-vbo-unbindbufferrange}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:UnbindBufferRange(index: integer, elementOffset: integer?, elementCount: integer?, target: GL?) -> integer bindingIndex
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `index` | `integer` | да | — |  |
| 2 | `elementOffset` | `integer?` | нет | — |  |
| 3 | `elementCount` | `integer?` | нет | — |  |
| 4 | `target` | `GL?` | нет | — | glEnum |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `bindingIndex` | when successful, -1 otherwise |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:1441](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1441)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VBO:Upload` {#fn-vbo-upload}

**метод** · **VERIFIED_SOURCE**

```lua
VBO:Upload(vboData: number[], attributeIndex: integer?, elemOffset: integer?, luaStartIndex: integer?, luaFinishIndex: integer?) -> number[] indexData, integer elemOffset, integer|[integer,integer,integer,integer] attrID
```

Uploads data into the VBO.

If `attributeIndex` is supplied with non-default value then the data from
`vboData` will only be used to upload the data to this particular attribute.

The whole `vboData` is expected to contain only attributeIndex data.

Otherwise all attributes get updated sequentially across attributes and elements.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `vboData` | `number[]` | да | — | Array of values to upload into the VBO. |
| 2 | `attributeIndex` | `integer?` | нет | — | (Default: `-1`) The attribute to upload to, or all attributes. |
| 3 | `elemOffset` | `integer?` | нет | — | (Default: `0`) The index in destination VBO (on GPU) at which storing begins. |
| 4 | `luaStartIndex` | `integer?` | нет | — | (Default: `1`) The index of `vboData` at which copying begins. |
| 5 | `luaFinishIndex` | `integer?` | нет | — | (Default: `#vboData`) The index of `vboData` at which copying ends. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number[]` | `indexData` |  |
| `integer` | `elemOffset` |  |
| `integer\|[integer,integer,integer,integer]` | `attrID` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVBOImpl.cpp:597](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L597)

**См. также:** `VBO:Define`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
