<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Spring.UnitRendering — ClearDeferredMaterialUniform — SetUnitLuaDraw

Таблица доступна только в unsynced-контексте LuaRules. См. [Рендеринг](../../rendering/index.md).

Страниц в группе: 1; функций на странице: 17.

---

### `Spring.UnitRendering.ClearDeferredMaterialUniform` {#fn-spring-unitrendering-cleardeferredmaterialuniform}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.UnitRendering.ClearDeferredMaterialUniform(objectID: ObjectID, ...: any) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `...` | `any` | нет | — | uniform indices |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Расхождение с doc-аннотацией:** В реализации `2026.11.11` этот метод вызывает очистку прохода `FWD`, а `ClearForwardMaterialUniform` — `DFR` (проходы перепутаны в исходнике).

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.ClearDeferredMaterialUniform(objectID, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:633](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L633)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::ClearDeferredMaterialUniform` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.ClearForwardMaterialUniform` {#fn-spring-unitrendering-clearforwardmaterialuniform}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.UnitRendering.ClearForwardMaterialUniform(objectID: ObjectID, ...: any) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `...` | `any` | нет | — | uniform indices |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Расхождение с doc-аннотацией:** В реализации `2026.11.11` этот метод вызывает очистку прохода `DFR`, а `ClearDeferredMaterialUniform` — `FWD` (проходы перепутаны в исходнике).

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.ClearForwardMaterialUniform(objectID, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:639](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L639)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::ClearForwardMaterialUniform` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.Debug` {#fn-spring-unitrendering-debug}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Print debug info about the object's material data.

#### Сигнатура

```lua
Spring.UnitRendering.Debug(objectID: ObjectID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.Debug(objectID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:729](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L729)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::Debug` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.GetLODCount` {#fn-spring-unitrendering-getlodcount}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get the number of LOD levels and the current LOD.

#### Сигнатура

```lua
Spring.UnitRendering.GetLODCount(objectID: ObjectID) -> integer lodCount, integer currentLOD
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `lodCount` |  |
| `integer` | `currentLOD` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local lodCount, currentLOD = Spring.UnitRendering.GetLODCount(objectID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:136](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L136)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::GetLODCount` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.GetMaterial` {#fn-spring-unitrendering-getmaterial}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get a material reference for a LOD level.

#### Сигнатура

```lua
Spring.UnitRendering.GetMaterial(objectID: ObjectID, lodLevel: integer, materialName: string) -> userdata matRef
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `lodLevel` | `integer` | да | — |  |
| `materialName` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `userdata` | `matRef` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Расхождение с doc-аннотацией:** В реализации `LuaObjectRendering.cpp` аргументы читаются как `(materialName, materialTable)`, а не `(objectID, lodLevel, materialName)` из doc-аннотации.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local matRef = Spring.UnitRendering.GetMaterial(objectID, lodLevel, materialName)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L386)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::GetMaterial` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetDeferredMaterialUniform` {#fn-spring-unitrendering-setdeferredmaterialuniform}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.UnitRendering.SetDeferredMaterialUniform(objectID: ObjectID, ...: any) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `...` | `any` | нет | — | uniform values |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetDeferredMaterialUniform(objectID, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:584](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L584)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetDeferredMaterialUniform` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetFeatureLuaDraw` {#fn-spring-unitrendering-setfeatureluadraw}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Enable or disable custom Lua drawing for a feature.

#### Сигнатура

```lua
Spring.UnitRendering.SetFeatureLuaDraw(featureID: FeatureID, enable: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |
| `enable` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetFeatureLuaDraw(featureID, enable)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:678](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L678)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetFeatureLuaDraw` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetForwardMaterialUniform` {#fn-spring-unitrendering-setforwardmaterialuniform}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.UnitRendering.SetForwardMaterialUniform(objectID: ObjectID, ...: any) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `...` | `any` | нет | — | uniform values |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetForwardMaterialUniform(objectID, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:590](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L590)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetForwardMaterialUniform` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetLODCount` {#fn-spring-unitrendering-setlodcount}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set the number of LOD levels.

#### Сигнатура

```lua
Spring.UnitRendering.SetLODCount(objectID: ObjectID, lodCount: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `lodCount` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetLODCount(objectID, lodCount)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L158)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetLODCount` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetLODDistance` {#fn-spring-unitrendering-setloddistance}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set the LOD transition distance for a given level (scaled for 45-degree FOV).

#### Сигнатура

```lua
Spring.UnitRendering.SetLODDistance(objectID: ObjectID, lodLevel: integer, lodDistance: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `lodLevel` | `integer` | да | — |  |
| `lodDistance` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetLODDistance(objectID, lodLevel, lodDistance)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L210)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetLODDistance` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetLODLength` {#fn-spring-unitrendering-setlodlength}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set the LOD transition length for a given level.

#### Сигнатура

```lua
Spring.UnitRendering.SetLODLength(objectID: ObjectID, lodLevel: integer, lodLength: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `lodLevel` | `integer` | да | — |  |
| `lodLength` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetLODLength(objectID, lodLevel, lodLength)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L195)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetLODLength` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetMaterial` {#fn-spring-unitrendering-setmaterial}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set a material for a LOD level.

#### Сигнатура

```lua
Spring.UnitRendering.SetMaterial(objectID: ObjectID, lodLevel: integer, materialName: string, materialTable: table) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `lodLevel` | `integer` | да | — |  |
| `materialName` | `string` | да | — |  |
| `materialTable` | `table` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetMaterial(objectID, lodLevel, materialName, materialTable)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:416](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L416)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetMaterial` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetMaterialDisplayLists` {#fn-spring-unitrendering-setmaterialdisplaylists}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set display lists for a material.

#### Сигнатура

```lua
Spring.UnitRendering.SetMaterialDisplayLists(objectID: ObjectID, lodLevel: integer, materialName: string, displayListTable: table) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `lodLevel` | `integer` | да | — |  |
| `materialName` | `string` | да | — |  |
| `displayListTable` | `table` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetMaterialDisplayLists(objectID, lodLevel, materialName, displayListTable)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:487](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L487)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetMaterialDisplayLists` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetMaterialLastLOD` {#fn-spring-unitrendering-setmateriallastlod}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set the last LOD level that uses a given material.

#### Сигнатура

```lua
Spring.UnitRendering.SetMaterialLastLOD(objectID: ObjectID, materialName: string, lastLOD: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `materialName` | `string` | да | — |  |
| `lastLOD` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetMaterialLastLOD(objectID, materialName, lastLOD)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:461](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L461)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetMaterialLastLOD` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetPieceList` {#fn-spring-unitrendering-setpiecelist}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set a display list for a piece at a given LOD and material.

#### Сигнатура

```lua
Spring.UnitRendering.SetPieceList(objectID: ObjectID, lodLevel: integer, piece: integer, ...: any) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `objectID` | `ObjectID` | да | — |  |
| `lodLevel` | `integer` | да | — |  |
| `piece` | `integer` | да | — |  |
| `...` | `any` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetPieceList(objectID, lodLevel, piece, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:231](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L231)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetPieceList` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetProjectileLuaDraw` {#fn-spring-unitrendering-setprojectileluadraw}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Enable or disable custom Lua drawing for a projectile.

#### Сигнатура

```lua
Spring.UnitRendering.SetProjectileLuaDraw(projectileID: ProjectileID, enable: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `projectileID` | `ProjectileID` | да | — |  |
| `enable` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetProjectileLuaDraw(projectileID, enable)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:691](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L691)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetProjectileLuaDraw` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitRendering.SetUnitLuaDraw` {#fn-spring-unitrendering-setunitluadraw}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Enable or disable custom Lua drawing for a unit.

#### Сигнатура

```lua
Spring.UnitRendering.SetUnitLuaDraw(unitID: UnitID, enable: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `enable` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitRendering.SetUnitLuaDraw(unitID, enable)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaObjectRendering.cpp:665](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L665)
    - **Регистрация в C++:** `LuaObjectRenderingImpl::SetUnitLuaDraw` — [rts/Lua/LuaObjectRendering.h:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.h#L64)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
