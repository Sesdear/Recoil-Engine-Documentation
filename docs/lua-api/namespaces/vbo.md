<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# VBO — VBO:BindBufferRange — VBO:Upload

Страниц в группе: 1; функций на странице: 16.

---

### `VBO:BindBufferRange` {#fn-vbo-bindbufferrange}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Bind a range within a buffer object to an indexed buffer target

#### Сигнатура

```lua
VBO:BindBufferRange(index: integer, elementOffset: integer?, elementCount: integer?, target: GL?) -> integer bindingIndex
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `index` | `integer` | да | — | Should be in the range between `5 < index < GL_MAX_UNIFORM_BUFFER_BINDINGS` value (usually 31). |
| `elementOffset` | `integer?` | нет | — |  |
| `elementCount` | `integer?` | нет | — |  |
| `target` | `GL?` | нет | — | glEnum |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `bindingIndex` | when successful, -1 otherwise |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local bindingIndex = object:BindBufferRange(index, elementOffset, elementCount, target)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:1421](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1421)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:CopyTo` {#fn-vbo-copyto}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Copy the contents of the VBO to another VBO.

#### Сигнатура

```lua
VBO:CopyTo(destVBO: VBO, copySizeInBytes: integer) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `destVBO` | `VBO` | да | — |  |
| `copySizeInBytes` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local success = object:CopyTo(destVBO, copySizeInBytes)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:1477](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1477)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:Define` {#fn-vbo-define}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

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

#### Сигнатура

```lua
VBO:Define(size: integer, attribs: integer|VBOAttributeDef[]) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `size` | `integer` | да | — | The maximum number of elements this VBO can have. |
| `attribs` | `integer\|VBOAttributeDef[]` | да | — | When integer, the maximum number of elements this VBO can have. Otherwise, an array of arrays specifying the layout. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
object:Define(size, attribs)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`GL.OpenGL_Data_Types`, `VBO:Upload`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:499](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L499)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:Delete` {#fn-vbo-delete}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
VBO:Delete() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
object:Delete()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L111)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:Download` {#fn-vbo-download}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
VBO:Download(attributeIndex: integer?, elementOffset: integer?, elementCount: integer?, forceGPURead: boolean?) -> number[] vboData
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `attributeIndex` | `integer?` | нет | — | (Default: `-1`) When supplied with non-default value: only data from specified attribute will be downloaded - otherwise all attributes are downloaded. |
| `elementOffset` | `integer?` | нет | — | (Default: `0`) download data starting from this element |
| `elementCount` | `integer?` | нет | — | number of elements to download |
| `forceGPURead` | `boolean?` | нет | — | (Default: `false`) Force downloading the data from GPU buffer as opposed to using shadow RAM buffer. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number[]` | `vboData` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local vboData = object:Download(attributeIndex, elementOffset, elementCount, forceGPURead)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:660](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L660)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:DumpDefinition` {#fn-vbo-dumpdefinition}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Logs the definition of the VBO to the console

#### Сигнатура

```lua
VBO:DumpDefinition() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
object:DumpDefinition()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:1456](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1456)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:GetBufferSize` {#fn-vbo-getbuffersize}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
VBO:GetBufferSize() -> integer elementsCount, integer bufferSizeInBytes, integer size
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `elementsCount` |  |
| `integer` | `bufferSizeInBytes` |  |
| `integer` | `size` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local elementsCount, bufferSizeInBytes, size = object:GetBufferSize()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:580](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L580)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:GetID` {#fn-vbo-getid}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Gets the OpenGL Buffer ID

#### Сигнатура

```lua
VBO:GetID() -> integer bufferID
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `bufferID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local bufferID = object:GetID()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:1516](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1516)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:InstanceDataFromFeatureDefIDs` {#fn-vbo-instancedatafromfeaturedefids}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Fills in attribute data for each specified featureDefID

#### Сигнатура

```lua
VBO:InstanceDataFromFeatureDefIDs(featureDefIDs: FeatureDefID|FeatureDefID[], attrID: integer, teamIdOpt: integer?, elementOffset: integer?) -> [integer,integer,integer,integer] instanceData, integer elementOffset, integer attrID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureDefIDs` | `FeatureDefID\|FeatureDefID[]` | да | — |  |
| `attrID` | `integer` | да | — |  |
| `teamIdOpt` | `integer?` | нет | — |  |
| `elementOffset` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `[integer,integer,integer,integer]` | `instanceData` |  |
| `integer` | `elementOffset` |  |
| `integer` | `attrID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local instanceData, elementOffset, attrID = object:InstanceDataFromFeatureDefIDs(featureDefIDs, attrID, teamIdOpt, elementOffset)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:1234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1234)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:InstanceDataFromFeatureIDs` {#fn-vbo-instancedatafromfeatureids}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Fills in attribute data for each specified featureID

#### Сигнатура

```lua
VBO:InstanceDataFromFeatureIDs(featureIDs: FeatureID|FeatureID[], attrID: integer, teamIdOpt: integer?, elementOffset: integer?) -> [integer,integer,integer,integer] instanceData, integer elementOffset, integer attrID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureIDs` | `FeatureID\|FeatureID[]` | да | — |  |
| `attrID` | `integer` | да | — |  |
| `teamIdOpt` | `integer?` | нет | — |  |
| `elementOffset` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `[integer,integer,integer,integer]` | `instanceData` |  |
| `integer` | `elementOffset` |  |
| `integer` | `attrID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local instanceData, elementOffset, attrID = object:InstanceDataFromFeatureIDs(featureIDs, attrID, teamIdOpt, elementOffset)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:1311](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1311)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:InstanceDataFromUnitDefIDs` {#fn-vbo-instancedatafromunitdefids}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Fills in attribute data for each specified unitDefID

#### Сигнатура

```lua
VBO:InstanceDataFromUnitDefIDs(unitDefIDs: UnitDefID|UnitDefID[], attrID: integer, teamIdOpt: integer?, elementOffset: integer?) -> [integer,integer,integer,integer] instanceData, integer elementOffset, integer attrID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitDefIDs` | `UnitDefID\|UnitDefID[]` | да | — |  |
| `attrID` | `integer` | да | — |  |
| `teamIdOpt` | `integer?` | нет | — |  |
| `elementOffset` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `[integer,integer,integer,integer]` | `instanceData` |  |
| `integer` | `elementOffset` |  |
| `integer` | `attrID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local instanceData, elementOffset, attrID = object:InstanceDataFromUnitDefIDs(unitDefIDs, attrID, teamIdOpt, elementOffset)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:1195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1195)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:InstanceDataFromUnitIDs` {#fn-vbo-instancedatafromunitids}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Fills in attribute data for each specified unitID

#### Сигнатура

```lua
VBO:InstanceDataFromUnitIDs(unitIDs: UnitID|UnitID[], attrID: integer, teamIdOpt: integer?, elementOffset: integer?) -> [integer,integer,integer,integer] instanceData, integer elementOffset, integer attrID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitIDs` | `UnitID\|UnitID[]` | да | — |  |
| `attrID` | `integer` | да | — |  |
| `teamIdOpt` | `integer?` | нет | — |  |
| `elementOffset` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `[integer,integer,integer,integer]` | `instanceData` |  |
| `integer` | `elementOffset` |  |
| `integer` | `attrID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local instanceData, elementOffset, attrID = object:InstanceDataFromUnitIDs(unitIDs, attrID, teamIdOpt, elementOffset)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:1273](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1273)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:MatrixDataFromProjectileIDs` {#fn-vbo-matrixdatafromprojectileids}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
VBO:MatrixDataFromProjectileIDs(projectileIDs: ProjectileID|ProjectileID[], attrID: integer, teamIdOpt: integer?, elementOffset: integer?) -> number[] matDataVec, integer elemOffset, integer|[integer,integer,integer,integer] attrID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `projectileIDs` | `ProjectileID\|ProjectileID[]` | да | — |  |
| `attrID` | `integer` | да | — |  |
| `teamIdOpt` | `integer?` | нет | — |  |
| `elementOffset` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number[]` | `matDataVec` | Flattened 4x4 matrix(es) |
| `integer` | `elemOffset` |  |
| `integer\|[integer,integer,integer,integer]` | `attrID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local matDataVec, elemOffset, attrID = object:MatrixDataFromProjectileIDs(projectileIDs, attrID, teamIdOpt, elementOffset)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:1339](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1339)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:ModelsVBO` {#fn-vbo-modelsvbo}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Binds engine side vertex or index VBO containing models (units, features) data.

#### Сигнатура

```lua
VBO:ModelsVBO() -> integer? size
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `size` | buffer size in bytes |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local size = object:ModelsVBO()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:1176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1176)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:UnbindBufferRange` {#fn-vbo-unbindbufferrange}

**метод** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
VBO:UnbindBufferRange(index: integer, elementOffset: integer?, elementCount: integer?, target: GL?) -> integer bindingIndex
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `index` | `integer` | да | — |  |
| `elementOffset` | `integer?` | нет | — |  |
| `elementCount` | `integer?` | нет | — |  |
| `target` | `GL?` | нет | — | glEnum |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `bindingIndex` | when successful, -1 otherwise |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local bindingIndex = object:UnbindBufferRange(index, elementOffset, elementCount, target)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:1441](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1441)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `VBO:Upload` {#fn-vbo-upload}

**метод** · **VERIFIED_SOURCE**

**Назначение.**

Uploads data into the VBO.

If `attributeIndex` is supplied with non-default value then the data from
`vboData` will only be used to upload the data to this particular attribute.

The whole `vboData` is expected to contain only attributeIndex data.

Otherwise all attributes get updated sequentially across attributes and elements.

#### Сигнатура

```lua
VBO:Upload(vboData: number[], attributeIndex: integer?, elemOffset: integer?, luaStartIndex: integer?, luaFinishIndex: integer?) -> number[] indexData, integer elemOffset, integer|[integer,integer,integer,integer] attrID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `vboData` | `number[]` | да | — | Array of values to upload into the VBO. |
| `attributeIndex` | `integer?` | нет | — | (Default: `-1`) The attribute to upload to, or all attributes. |
| `elemOffset` | `integer?` | нет | — | (Default: `0`) The index in destination VBO (on GPU) at which storing begins. |
| `luaStartIndex` | `integer?` | нет | — | (Default: `1`) The index of `vboData` at which copying begins. |
| `luaFinishIndex` | `integer?` | нет | — | (Default: `#vboData`) The index of `vboData` at which copying ends. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number[]` | `indexData` |  |
| `integer` | `elemOffset` |  |
| `integer\|[integer,integer,integer,integer]` | `attrID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
-- object — экземпляр объекта VBO (получите его в своём коде).
local indexData, elemOffset, attrID = object:Upload(vboData, attributeIndex, elemOffset, luaStartIndex, luaFinishIndex)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`VBO:Define`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaVBOImpl.cpp:597](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L597)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
