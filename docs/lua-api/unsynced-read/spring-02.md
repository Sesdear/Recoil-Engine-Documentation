<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Unsynced Read API — GetGroundDecalTextureParams — GetReplayRecordingFilePath

Функции чтения несинхронизированного/клиентского состояния.

Страниц в группе: 3; функций на странице: 65.

Другие страницы группы: [ClearFeaturesPreviousDrawFlag — GetGroundDecalTexture](spring-01.md) · [GetScanSymbol — WorldToScreenCoords](spring-03.md)

---

### `Spring.GetGroundDecalTextureParams` {#fn-spring-getgrounddecaltextureparams}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalTextureParams(decalID: DecalID) -> number? texWrapDistance, number texTraveledDistance
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `texWrapDistance` | If non-zero, sets the mode to repeat the texture along the left-right direction of the decal every texWrapFactor elmos. |
| `number` | `texTraveledDistance` | Shifts the texture repetition defined by texWrapFactor so the texture of a next line in the continuous multiline can start where the previous finished. For that it should collect all elmo lengths of the previously set multiline segments. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local texWrapDistance, texTraveledDistance = Spring.GetGroundDecalTextureParams(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5243)
    - **Регистрация в C++:** `GetGroundDecalTextureParams` — [rts/Lua/LuaUnsyncedRead.cpp:317](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L317)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalTextures` {#fn-spring-getgrounddecaltextures}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalTextures(isMainTex: boolean|nil, addFilenames: boolean?) -> string[] textureNames
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `isMainTex` | `boolean\|nil` | да | — | (Default: `nil`). If `nil` - no filtering is done, if `false` - return normal/glow textures, if `true` - return main color textures. |
| `addFilenames` | `boolean?` | нет | `false` | (Default: `false`). If `true` add the texture filenames in the second table |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `textureNames` | All textures on the atlas and available for use in `SetGroundDecalTexture`. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local textureNames = Spring.GetGroundDecalTextures(isMainTex, addFilenames)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`Spring.GetGroundDecalTexture`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5215](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5215)
    - **Регистрация в C++:** `GetGroundDecalTextures` — [rts/Lua/LuaUnsyncedRead.cpp:316](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L316)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalTint` {#fn-spring-getgrounddecaltint}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalTint(decalID: DecalID) -> number? tintR, number tintG, number tintB, number tintA
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `tintR` |  |
| `number` | `tintG` |  |
| `number` | `tintB` |  |
| `number` | `tintA` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local tintR, tintG, tintB, tintA = Spring.GetGroundDecalTint(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5309](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5309)
    - **Регистрация в C++:** `GetGroundDecalTint` — [rts/Lua/LuaUnsyncedRead.cpp:320](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L320)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalType` {#fn-spring-getgrounddecaltype}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalType(decalID: DecalID) -> "explosion"|"plate"|"lua"|"track"|"unknown"|nil type
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `"explosion"\|"plate"\|"lua"\|"track"\|"unknown"\|nil` | `type` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local type = Spring.GetGroundDecalType(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5460](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5460)
    - **Регистрация в C++:** `GetGroundDecalType` — [rts/Lua/LuaUnsyncedRead.cpp:324](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L324)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalUserData` {#fn-spring-getgrounddecaluserdata}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalUserData(decalID: DecalID, udQuad: integer) -> number? x, number y, number z, number w
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |
| `udQuad` | `integer` | да | — | vec4 index, must be within [0;1] for now |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `x` |  |
| `number` | `y` |  |
| `number` | `z` |  |
| `number` | `w` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local x, y, z, w = Spring.GetGroundDecalUserData(decalID, udQuad)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5429](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5429)
    - **Регистрация в C++:** `GetGroundDecalUserData` — [rts/Lua/LuaUnsyncedRead.cpp:326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L326)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroupList` {#fn-spring-getgrouplist}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroupList() -> table<GroupID,integer>? groupCounts
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `table<GroupID,integer>?` | `groupCounts` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local groupCounts = Spring.GetGroupList()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4595](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4595)
    - **Регистрация в C++:** `GetGroupList` — [rts/Lua/LuaUnsyncedRead.cpp:291](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L291)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroupUnits` {#fn-spring-getgroupunits}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroupUnits(groupID: GroupID) -> UnitID[]? unitIDs
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `groupID` | `GroupID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]?` | `unitIDs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local unitIDs = Spring.GetGroupUnits(groupID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4670](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4670)
    - **Регистрация в C++:** `GetGroupUnits` — [rts/Lua/LuaUnsyncedRead.cpp:293](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L293)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroupUnitsCount` {#fn-spring-getgroupunitscount}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroupUnitsCount(groupID: GroupID) -> integer? groupSize
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `groupID` | `GroupID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `groupSize` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local groupSize = Spring.GetGroupUnitsCount(groupID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4721](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4721)
    - **Регистрация в C++:** `GetGroupUnitsCount` — [rts/Lua/LuaUnsyncedRead.cpp:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L296)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroupUnitsCounts` {#fn-spring-getgroupunitscounts}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroupUnitsCounts(groupID: GroupID) -> table<UnitDefID,integer>? unitsCounts
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `groupID` | `GroupID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `table<UnitDefID,integer>?` | `unitsCounts` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local unitsCounts = Spring.GetGroupUnitsCounts(groupID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4704](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4704)
    - **Регистрация в C++:** `GetGroupUnitsCounts` — [rts/Lua/LuaUnsyncedRead.cpp:295](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L295)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroupUnitsSorted` {#fn-spring-getgroupunitssorted}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroupUnitsSorted(groupID: GroupID) -> table<UnitDefID,UnitID[]>? unitsIDs
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `groupID` | `GroupID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `table<UnitDefID,UnitID[]>?` | `unitsIDs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local unitsIDs = Spring.GetGroupUnitsSorted(groupID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4687](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4687)
    - **Регистрация в C++:** `GetGroupUnitsSorted` — [rts/Lua/LuaUnsyncedRead.cpp:294](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L294)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetIconData` {#fn-spring-geticondata}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get icon data

#### Сигнатура

```lua
Spring.GetIconData(iconName: string, fullData: boolean?) -> IconData? `nil`
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `iconName` | `string` | да | — |  |
| `fullData` | `boolean?` | нет | `false` | (Default: false) Whether additional information about the icon is returned, otherwise only `name` and `atlasTexCoords` are returned |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `IconData?` | `` `nil` `` | if iconName lookup fails |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetIconData(iconName, fullData)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`Spring.GetUnitIconData`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1658](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1658)
    - **Регистрация в C++:** `GetIconData` — [rts/Lua/LuaUnsyncedRead.cpp:331](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L331)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetInvertQueueKey` {#fn-spring-getinvertqueuekey}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetInvertQueueKey() -> number? queueKey
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `queueKey` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local queueKey = Spring.GetInvertQueueKey()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4446](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4446)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetInvertQueueKey` — [rts/Lua/LuaIntro.cpp:233](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L233); `LuaUnsyncedRead::GetInvertQueueKey` — [rts/Lua/LuaMenu.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L259); `GetInvertQueueKey` — [rts/Lua/LuaUnsyncedRead.cpp:275](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L275)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetKeyBindings` {#fn-spring-getkeybindings}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetKeyBindings(keySet1: string?, keySet2: string?) -> KeyBinding[]
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `keySet1` | `string?` | нет | `""` | filters keybindings bound to this keyset |
| `keySet2` | `string?` | нет | `""` | OR bound to this keyset |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `KeyBinding[]` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetKeyBindings(keySet1, keySet2)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4516](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4516)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetKeyBindings` — [rts/Lua/LuaIntro.cpp:238](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L238); `LuaUnsyncedRead::GetKeyBindings` — [rts/Lua/LuaMenu.cpp:264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L264); `GetKeyBindings` — [rts/Lua/LuaUnsyncedRead.cpp:282](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L282)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetKeyCode` {#fn-spring-getkeycode}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetKeyCode(keySym: string) -> integer keyCode
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `keySym` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `keyCode` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local keyCode = Spring.GetKeyCode(keySym)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4461](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4461)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetKeyCode` — [rts/Lua/LuaIntro.cpp:235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L235); `LuaUnsyncedRead::GetKeyCode` — [rts/Lua/LuaMenu.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L261); `GetKeyCode` — [rts/Lua/LuaUnsyncedRead.cpp:279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L279)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetKeyFromScanSymbol` {#fn-spring-getkeyfromscansymbol}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetKeyFromScanSymbol(scanSymbol: string?) -> string keyName
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `scanSymbol` | `string?` | нет | `""` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `keyName` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local keyName = Spring.GetKeyFromScanSymbol(scanSymbol)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4317](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4317)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetKeyFromScanSymbol` — [rts/Lua/LuaIntro.cpp:228](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L228); `LuaUnsyncedRead::GetKeyFromScanSymbol` — [rts/Lua/LuaMenu.cpp:254](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L254); `GetKeyFromScanSymbol` — [rts/Lua/LuaUnsyncedRead.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L270)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetKeyState` {#fn-spring-getkeystate}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetKeyState(keyCode: integer) -> boolean pressed
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `keyCode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `pressed` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local pressed = Spring.GetKeyState(keyCode)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4352](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4352)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetKeyState` — [rts/Lua/LuaIntro.cpp:229](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L229); `LuaUnsyncedRead::GetKeyState` — [rts/Lua/LuaMenu.cpp:255](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L255); `GetKeyState` — [rts/Lua/LuaUnsyncedRead.cpp:271](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L271)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetKeySymbol` {#fn-spring-getkeysymbol}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetKeySymbol(keyCode: integer) -> string keyCodeName, string keyCodeDefaultName
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `keyCode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `keyCodeName` |  |
| `string` | `keyCodeDefaultName` | name when there are not aliases |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local keyCodeName, keyCodeDefaultName = Spring.GetKeySymbol(keyCode)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4474](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4474)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetKeySymbol` — [rts/Lua/LuaIntro.cpp:236](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L236); `LuaUnsyncedRead::GetKeySymbol` — [rts/Lua/LuaMenu.cpp:262](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L262); `GetKeySymbol` — [rts/Lua/LuaUnsyncedRead.cpp:280](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L280)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetLastMessagePositions` {#fn-spring-getlastmessagepositions}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetLastMessagePositions() -> xyz[] message
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `xyz[]` | `message` | positions |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local message = Spring.GetLastMessagePositions()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4241](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4241)
    - **Регистрация в C++:** `GetLastMessagePositions` — [rts/Lua/LuaUnsyncedRead.cpp:285](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L285)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetLastSwapBuffersDuration` {#fn-spring-getlastswapbuffersduration}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get how long the last buffer swap took

#### Сигнатура

```lua
Spring.GetLastSwapBuffersDuration() -> number seconds
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `seconds` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local seconds = Spring.GetLastSwapBuffersDuration()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:842](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L842)
    - **Регистрация в C++:** `GetLastSwapBuffersDuration` — [rts/Lua/LuaUnsyncedRead.cpp:241](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L241)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetLastSwapBuffersEnd` {#fn-spring-getlastswapbuffersend}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get a timer for when the last buffer swap finished

#### Сигнатура

```lua
Spring.GetLastSwapBuffersEnd(micros: boolean?) -> integer
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `micros` | `boolean?` | нет | `false` | (Default: `false`) a microsecond timer, as `Spring.GetTimerMicros` |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetLastSwapBuffersEnd(micros)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:826](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L826)
    - **Регистрация в C++:** `GetLastSwapBuffersEnd` — [rts/Lua/LuaUnsyncedRead.cpp:240](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L240)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetLastUpdateSeconds` {#fn-spring-getlastupdateseconds}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetLastUpdateSeconds() -> number? lastUpdateSeconds
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `lastUpdateSeconds` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local lastUpdateSeconds = Spring.GetLastUpdateSeconds()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1284](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1284)
    - **Регистрация в C++:** `GetLastUpdateSeconds` — [rts/Lua/LuaUnsyncedRead.cpp:126](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L126)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetLocalAllyTeamID` {#fn-spring-getlocalallyteamid}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetLocalAllyTeamID() -> AllyTeamID allyTeamID
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `AllyTeamID` | `allyTeamID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local allyTeamID = Spring.GetLocalAllyTeamID()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2759](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2759)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetLocalAllyTeamID` — [rts/Lua/LuaIntro.cpp:216](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L216); `LuaUnsyncedRead::GetLocalAllyTeamID` — [rts/Lua/LuaMenu.cpp:241](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L241); `GetLocalAllyTeamID` — [rts/Lua/LuaUnsyncedRead.cpp:198](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L198)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetLocalPlayerID` {#fn-spring-getlocalplayerid}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetLocalPlayerID() -> PlayerID playerID
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `PlayerID` | `playerID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local playerID = Spring.GetLocalPlayerID()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2733](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2733)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetLocalPlayerID` — [rts/Lua/LuaIntro.cpp:214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L214); `LuaUnsyncedRead::GetLocalPlayerID` — [rts/Lua/LuaMenu.cpp:239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L239); `GetLocalPlayerID` — [rts/Lua/LuaUnsyncedRead.cpp:196](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L196)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetLocalTeamID` {#fn-spring-getlocalteamid}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetLocalTeamID() -> TeamID teamID
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `TeamID` | `teamID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local teamID = Spring.GetLocalTeamID()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2746](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2746)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetLocalTeamID` — [rts/Lua/LuaIntro.cpp:215](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L215); `LuaUnsyncedRead::GetLocalTeamID` — [rts/Lua/LuaMenu.cpp:240](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L240); `GetLocalTeamID` — [rts/Lua/LuaUnsyncedRead.cpp:197](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L197)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetLogSections` {#fn-spring-getlogsections}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetLogSections() -> table<string,integer> sections
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `table<string,integer>` | `sections` | where keys are names and loglevel are values. E.g. `{ "KeyBindings" = LOG.INFO, "Font" = LOG.INFO, "Sound" = LOG.WARNING, ... }` |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local sections = Spring.GetLogSections()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5041](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5041)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetLogSections` — [rts/Lua/LuaIntro.cpp:241](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L241); `LuaUnsyncedRead::GetLogSections` — [rts/Lua/LuaMenu.cpp:267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L267); `GetLogSections` — [rts/Lua/LuaUnsyncedRead.cpp:308](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L308)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetLosViewColors` {#fn-spring-getlosviewcolors}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetLosViewColors() -> rgb always, rgb LOS, rgb radar, rgb jam, rgb radar2
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `rgb` | `always` |  |
| `rgb` | `LOS` |  |
| `rgb` | `radar` |  |
| `rgb` | `jam` |  |
| `rgb` | `radar2` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local always, LOS, radar, jam, radar2 = Spring.GetLosViewColors()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3096](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3096)
    - **Регистрация в C++:** `GetLosViewColors` — [rts/Lua/LuaUnsyncedRead.cpp:222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L222)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetLuaMemUsage` {#fn-spring-getluamemusage}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetLuaMemUsage() -> number luaHandleAllocedMem, number luaHandleNumAllocs, number luaGlobalAllocedMem, number luaGlobalNumAllocs, number luaUnsyncedGlobalAllocedMem, number luaUnsyncedGlobalNumAllocs, number luaSyncedGlobalAllocedMem, number luaSyncedGlobalNumAllocs
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `luaHandleAllocedMem` | in kilobytes |
| `number` | `luaHandleNumAllocs` | divided by 1000 |
| `number` | `luaGlobalAllocedMem` | in kilobytes |
| `number` | `luaGlobalNumAllocs` | divided by 1000 |
| `number` | `luaUnsyncedGlobalAllocedMem` | in kilobytes |
| `number` | `luaUnsyncedGlobalNumAllocs` | divided by 1000 |
| `number` | `luaSyncedGlobalAllocedMem` | in kilobytes |
| `number` | `luaSyncedGlobalNumAllocs` | divided by 1000 |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local luaHandleAllocedMem, luaHandleNumAllocs, luaGlobalAllocedMem, luaGlobalNumAllocs, luaUnsyncedGlobalAllocedMem, luaUnsyncedGlobalNumAllocs, luaSyncedGlobalAllocedMem, luaSyncedGlobalNumAllocs = Spring.GetLuaMemUsage()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:674](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L674)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetLuaMemUsage` — [rts/Lua/LuaMenu.cpp:227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L227); `GetLuaMemUsage` — [rts/Lua/LuaUnsyncedRead.cpp:120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L120)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMapDrawMode` {#fn-spring-getmapdrawmode}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetMapDrawMode() -> "normal"|"height"|"metal"|"pathTraversability"|"los"
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `"normal"\|"height"\|"metal"\|"pathTraversability"\|"los"` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetMapDrawMode()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3010](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3010)
    - **Регистрация в C++:** `GetMapDrawMode` — [rts/Lua/LuaUnsyncedRead.cpp:219](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L219)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMapSquareTexture` {#fn-spring-getmapsquaretexture}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetMapSquareTexture(texSquareX: integer, texSquareY: integer, lodMin: integer, luaTexName: string, lodMax: integer?) -> boolean? success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `texSquareX` | `integer` | да | — |  |
| `texSquareY` | `integer` | да | — |  |
| `lodMin` | `integer` | да | — |  |
| `luaTexName` | `string` | да | — |  |
| `lodMax` | `integer?` | нет | `lodMin` | (Default: lodMin) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `success` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local success = Spring.GetMapSquareTexture(texSquareX, texSquareY, lodMin, luaTexName, lodMax)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3039](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3039)
    - **Регистрация в C++:** `GetMapSquareTexture` — [rts/Lua/LuaUnsyncedRead.cpp:220](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L220)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMenuName` {#fn-spring-getmenuname}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetMenuName() -> string name
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `name` | name .. version from Modinfo.lua. E.g. "Spring: 1944 test-5640-ac2d15b". |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local name = Spring.GetMenuName()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:593](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L593)
    - **Регистрация в C++:** `GetMenuName` — [rts/Lua/LuaUnsyncedRead.cpp:115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L115)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMiniMapDualScreen` {#fn-spring-getminimapdualscreen}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetMiniMapDualScreen() -> "left"|"right"|false position
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `"left"\|"right"\|false` | `position` | `"left"` or `"right"` when dual screen is enabled, otherwise `false`. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local position = Spring.GetMiniMapDualScreen()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1137)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetMiniMapDualScreen` — [rts/Lua/LuaIntro.cpp:209](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L209); `LuaUnsyncedRead::GetMiniMapDualScreen` — [rts/Lua/LuaMenu.cpp:232](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L232); `GetMiniMapDualScreen` — [rts/Lua/LuaUnsyncedRead.cpp:138](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L138)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMiniMapGeometry` {#fn-spring-getminimapgeometry}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get minimap geometry

#### Сигнатура

```lua
Spring.GetMiniMapGeometry() -> integer minimapPosX, integer minimapPosY, integer minimapSizeX, integer minimapSizeY, boolean minimized, boolean maximized
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `minimapPosX` | in px |
| `integer` | `minimapPosY` | in px |
| `integer` | `minimapSizeX` | in px |
| `integer` | `minimapSizeY` | in px |
| `boolean` | `minimized` |  |
| `boolean` | `maximized` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local minimapPosX, minimapPosY, minimapSizeX, minimapSizeY, minimized, maximized = Spring.GetMiniMapGeometry()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1094](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1094)
    - **Регистрация в C++:** `GetMiniMapGeometry` — [rts/Lua/LuaUnsyncedRead.cpp:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L137)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMiniMapRotation` {#fn-spring-getminimaprotation}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get minimap rotation

#### Сигнатура

```lua
Spring.GetMiniMapRotation() -> number rotation
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `rotation` | in radians |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local rotation = Spring.GetMiniMapRotation()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1121)
    - **Регистрация в C++:** `GetMiniMapRotation` — [rts/Lua/LuaUnsyncedRead.cpp:139](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L139)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetModelGBufferEmissiveFormat` {#fn-spring-getmodelgbufferemissiveformat}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Format of the emissive attachment of the model deferred buffer (`$model_gbuffer_emittex`):
"rgba8", or "rgba16f" while the `ModelGBufferHDREmissive` setting is on and `SceneTarget` is hdr.
A change of either setting takes effect on the next frame.

#### Сигнатура

```lua
Spring.GetModelGBufferEmissiveFormat() -> string format
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `format` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local format = Spring.GetModelGBufferEmissiveFormat()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2972](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2972)
    - **Регистрация в C++:** `GetModelGBufferEmissiveFormat` — [rts/Lua/LuaUnsyncedRead.cpp:217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L217)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetModKeyState` {#fn-spring-getmodkeystate}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetModKeyState() -> boolean alt, boolean ctrl, boolean meta, boolean shift
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `alt` |  |
| `boolean` | `ctrl` |  |
| `boolean` | `meta` |  |
| `boolean` | `shift` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local alt, ctrl, meta, shift = Spring.GetModKeyState()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4366)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetModKeyState` — [rts/Lua/LuaIntro.cpp:230](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L230); `LuaUnsyncedRead::GetModKeyState` — [rts/Lua/LuaMenu.cpp:256](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L256); `GetModKeyState` — [rts/Lua/LuaUnsyncedRead.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L272)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMouseButtonsPressed` {#fn-spring-getmousebuttonspressed}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetMouseButtonsPressed(button1: integer, ...: integer) -> boolean ...
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `button1` | `integer` | да | — | Index of the first button. |
| `...` | `integer` | нет | — | Indices for more buttons. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `...` | Pressed status for the buttons. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetMouseButtonsPressed(button1, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4166)
    - **Регистрация в C++:** `GetMouseButtonsPressed` — [rts/Lua/LuaUnsyncedRead.cpp:265](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L265)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMouseCursor` {#fn-spring-getmousecursor}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetMouseCursor() -> string cursorName, number cursorScale
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `cursorName` |  |
| `number` | `cursorScale` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local cursorName, cursorScale = Spring.GetMouseCursor()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4115)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetMouseCursor` — [rts/Lua/LuaIntro.cpp:226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L226); `LuaUnsyncedRead::GetMouseCursor` — [rts/Lua/LuaMenu.cpp:252](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L252); `GetMouseCursor` — [rts/Lua/LuaUnsyncedRead.cpp:267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L267)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMouseStartPosition` {#fn-spring-getmousestartposition}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetMouseStartPosition(button: integer) -> integer x, integer y, number camPosX, number camPosY, number camPosZ, number dirX, number dirY, number dirZ
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `button` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `x` |  |
| `integer` | `y` |  |
| `number` | `camPosX` |  |
| `number` | `camPosY` |  |
| `number` | `camPosZ` |  |
| `number` | `dirX` |  |
| `number` | `dirY` |  |
| `number` | `dirZ` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local x, y, camPosX, camPosY, camPosZ, dirX, dirY, dirZ = Spring.GetMouseStartPosition(button)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4131)
    - **Регистрация в C++:** `GetMouseStartPosition` — [rts/Lua/LuaUnsyncedRead.cpp:268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L268)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMouseState` {#fn-spring-getmousestate}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetMouseState() -> integer x, integer y, boolean lmbPressed, boolean mmbPressed, boolean rmbPressed, boolean offscreen, boolean mmbScroll
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `x` |  |
| `integer` | `y` |  |
| `boolean` | `lmbPressed` | left mouse button pressed |
| `boolean` | `mmbPressed` | middle mouse button pressed |
| `boolean` | `rmbPressed` | right mouse button pressed |
| `boolean` | `offscreen` |  |
| `boolean` | `mmbScroll` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local x, y, lmbPressed, mmbPressed, rmbPressed, offscreen, mmbScroll = Spring.GetMouseState()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4087](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4087)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetMouseState` — [rts/Lua/LuaIntro.cpp:225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L225); `LuaUnsyncedRead::GetMouseState` — [rts/Lua/LuaMenu.cpp:251](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L251); `GetMouseState` — [rts/Lua/LuaUnsyncedRead.cpp:266](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L266)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMyAllyTeamID` {#fn-spring-getmyallyteamid}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Alias of GetLocalAllyTeamID

#### Сигнатура

```lua
Spring.GetMyAllyTeamID() -> AllyTeamID allyTeamID
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `AllyTeamID` | `allyTeamID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local allyTeamID = Spring.GetMyAllyTeamID()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2759](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2759)
    - **Регистрация в C++:** `GetLocalAllyTeamID` — [rts/Lua/LuaUnsyncedRead.cpp:203](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L203)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMyPlayerID` {#fn-spring-getmyplayerid}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Alias of GetLocalPlayerID

#### Сигнатура

```lua
Spring.GetMyPlayerID() -> PlayerID playerID
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `PlayerID` | `playerID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local playerID = Spring.GetMyPlayerID()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2733](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2733)
    - **Регистрация в C++:** `GetLocalPlayerID` — [rts/Lua/LuaUnsyncedRead.cpp:201](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L201)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetMyTeamID` {#fn-spring-getmyteamid}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Alias of GetLocalTeamID

#### Сигнатура

```lua
Spring.GetMyTeamID() -> TeamID teamID
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `TeamID` | `teamID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local teamID = Spring.GetMyTeamID()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2746](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2746)
    - **Регистрация в C++:** `GetLocalTeamID` — [rts/Lua/LuaUnsyncedRead.cpp:202](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L202)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetNanoProjectileParams` {#fn-spring-getnanoprojectileparams}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetNanoProjectileParams() -> number rotVal, number rotVel, number rotAcc, number rotValRng, number rotVelRng, number rotAccRng
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `rotVal` | in degrees |
| `number` | `rotVel` | in degrees |
| `number` | `rotAcc` | in degrees |
| `number` | `rotValRng` | in degrees |
| `number` | `rotVelRng` | in degrees |
| `number` | `rotAccRng` | in degrees |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local rotVal, rotVel, rotAcc, rotValRng, rotVelRng, rotAccRng = Spring.GetNanoProjectileParams()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3124](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3124)
    - **Регистрация в C++:** `GetNanoProjectileParams` — [rts/Lua/LuaUnsyncedRead.cpp:224](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L224)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetNumDisplays` {#fn-spring-getnumdisplays}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetNumDisplays() -> integer numDisplays
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `numDisplays` | as returned by `SDL_GetNumVideoDisplays` |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local numDisplays = Spring.GetNumDisplays()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:933](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L933)
    - **Регистрация в C++:** `GetNumDisplays` — [rts/Lua/LuaUnsyncedRead.cpp:131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L131)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetPixelDir` {#fn-spring-getpixeldir}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetPixelDir(x: integer, y: integer) -> number dirX, number dirY, number dirZ
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `integer` | да | — |  |
| `y` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `dirX` |  |
| `number` | `dirY` |  |
| `number` | `dirZ` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local dirX, dirY, dirZ = Spring.GetPixelDir(x, y)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3488)
    - **Регистрация в C++:** `GetPixelDir` — [rts/Lua/LuaUnsyncedRead.cpp:235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L235)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetPlayerRoster` {#fn-spring-getplayerroster}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetPlayerRoster(sortType: integer?, showPathingPlayers: boolean?) -> Roster[]? playerTable
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `sortType` | `integer?` | нет | — | return unsorted if unspecified. Disabled = 0, Allies = 1, TeamID = 2, PlayerName = 3, PlayerCPU = 4, PlayerPing = 5 |
| `showPathingPlayers` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `Roster[]?` | `playerTable` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local playerTable = Spring.GetPlayerRoster(sortType, showPathingPlayers)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4758](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4758)
    - **Регистрация в C++:** `GetPlayerRoster` — [rts/Lua/LuaUnsyncedRead.cpp:298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L298)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetPlayerStatistics` {#fn-spring-getplayerstatistics}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetPlayerStatistics(playerID: PlayerID) -> integer? mousePixels, integer mouseClicks, integer keyPresses, integer numCommands, integer unitCommands
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `mousePixels` | nil when invalid playerID |
| `integer` | `mouseClicks` |  |
| `integer` | `keyPresses` |  |
| `integer` | `numCommands` |  |
| `integer` | `unitCommands` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local mousePixels, mouseClicks, keyPresses, numCommands, unitCommands = Spring.GetPlayerStatistics(playerID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4846](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4846)
    - **Регистрация в C++:** `GetPlayerStatistics` — [rts/Lua/LuaUnsyncedRead.cpp:300](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L300)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetPlayerTraffic` {#fn-spring-getplayertraffic}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetPlayerTraffic(playerID: PlayerID, packetID: integer?) -> integer traffic
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `playerID` | `PlayerID` | да | — |  |
| `packetID` | `integer?` | нет | `-1` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `traffic` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local traffic = Spring.GetPlayerTraffic(playerID, packetID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4794](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4794)
    - **Регистрация в C++:** `GetPlayerTraffic` — [rts/Lua/LuaUnsyncedRead.cpp:299](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L299)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetPresentedUpdateSeconds` {#fn-spring-getpresentedupdateseconds}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get the seconds this draw frame advances by on screen

The camera moves by it under `CamFrameTimeCorrection` 2. With vsync on, whole display periods;
vsync off, under fast sync or for frames of 4 periods or more, the raw frame time.
The `UpdateTimeOffset` call-in can replace it.

#### Сигнатура

```lua
Spring.GetPresentedUpdateSeconds() -> number seconds
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `seconds` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local seconds = Spring.GetPresentedUpdateSeconds()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1296)
    - **Регистрация в C++:** `GetPresentedUpdateSeconds` — [rts/Lua/LuaUnsyncedRead.cpp:127](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L127)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetPressedKeys` {#fn-spring-getpressedkeys}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetPressedKeys() -> table<integer|string,true> keys
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `table<integer\|string,true>` | `keys` | where keys are keyCodes or key names |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local keys = Spring.GetPressedKeys()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4384)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetPressedKeys` — [rts/Lua/LuaIntro.cpp:231](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L231); `LuaUnsyncedRead::GetPressedKeys` — [rts/Lua/LuaMenu.cpp:257](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L257); `GetPressedKeys` — [rts/Lua/LuaUnsyncedRead.cpp:273](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L273)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetPressedScans` {#fn-spring-getpressedscans}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetPressedScans() -> table<integer|string,true> scans
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `table<integer\|string,true>` | `scans` | where keys are scanCodes or scan names |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local scans = Spring.GetPressedScans()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4415](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4415)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetPressedScans` — [rts/Lua/LuaIntro.cpp:232](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L232); `LuaUnsyncedRead::GetPressedScans` — [rts/Lua/LuaMenu.cpp:258](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L258); `GetPressedScans` — [rts/Lua/LuaUnsyncedRead.cpp:274](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L274)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetPrevFrameSyncChecksum` {#fn-spring-getprevframesyncchecksum}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns the engine's sync checksum for the previous simframe,
useful for testing. The returned string is NOT convertible to
a number within Lua.

Returns a dummy value if `Platform.hasSyncChecksums` is false,
or if no frames were processed yet.

#### Сигнатура

```lua
Spring.GetPrevFrameSyncChecksum() -> string checksum
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `checksum` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local checksum = Spring.GetPrevFrameSyncChecksum()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1325](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1325)
    - **Регистрация в C++:** `GetPrevFrameSyncChecksum` — [rts/Lua/LuaUnsyncedRead.cpp:129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L129)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetProfilerRecordNames` {#fn-spring-getprofilerrecordnames}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetProfilerRecordNames() -> string[] profilerNames
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `profilerNames` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local profilerNames = Spring.GetProfilerRecordNames()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:652](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L652)
    - **Регистрация в C++:** `GetProfilerRecordNames` — [rts/Lua/LuaUnsyncedRead.cpp:118](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L118)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetProfilerTimeRecord` {#fn-spring-getprofilertimerecord}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetProfilerTimeRecord(profilerName: string, frameData: boolean?) -> number total, number current, number max_dt, number time_pct, number peak_pct, table<integer,number>? frameData
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `profilerName` | `string` | да | — |  |
| `frameData` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `total` | in ms |
| `number` | `current` | in ms |
| `number` | `max_dt` |  |
| `number` | `time_pct` |  |
| `number` | `peak_pct` |  |
| `table<integer,number>?` | `frameData` | Table where key is the frame index and value is duration. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local total, current, max_dt, time_pct, peak_pct, frameData = Spring.GetProfilerTimeRecord(profilerName, frameData)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:612](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L612)
    - **Регистрация в C++:** `GetProfilerTimeRecord` — [rts/Lua/LuaUnsyncedRead.cpp:117](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L117)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetRenderFeatures` {#fn-spring-getrenderfeatures}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetRenderFeatures(drawMask: DrawMask, sendMask: true) -> FeatureID[] featureIDs, DrawFlag[] drawFlags
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `drawMask` | `DrawMask` | да | — | (Default: `0`) Filter objects by their draw flags. |
| `sendMask` | `true` | да | — | Whether to send objects draw flags as second return |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID[]` | `featureIDs` |  |
| `DrawFlag[]` | `drawFlags` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local featureIDs, drawFlags = Spring.GetRenderFeatures(drawMask, sendMask)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2532](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2532)
    - **Регистрация в C++:** `GetRenderFeatures` — [rts/Lua/LuaUnsyncedRead.cpp:181](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L181)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetRenderFeatures` {#fn-spring-getrenderfeatures-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.GetRenderFeatures(drawMask: DrawMask, sendMask: false?) -> FeatureID[] featureIDs
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `drawMask` | `DrawMask` | да | — | (Default: `0`) Filter objects by their draw flags. |
| `sendMask` | `false?` | нет | — | Whether to send objects draw flags as second return |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID[]` | `featureIDs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local featureIDs = Spring.GetRenderFeatures(drawMask, sendMask)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2541](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2541)
    - **Регистрация в C++:** `GetRenderFeatures` — [rts/Lua/LuaUnsyncedRead.cpp:181](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L181)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetRenderFeaturesDrawFlagChanged` {#fn-spring-getrenderfeaturesdrawflagchanged}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetRenderFeaturesDrawFlagChanged(sendMask: true) -> FeatureID[] ids, DrawFlag[] featureDrawFlags
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `sendMask` | `true` | да | — | Whether to send objects draw flags as second return. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID[]` | `ids` |  |
| `DrawFlag[]` | `featureDrawFlags` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local ids, featureDrawFlags = Spring.GetRenderFeaturesDrawFlagChanged(sendMask)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2553](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2553)
    - **Регистрация в C++:** `GetRenderFeaturesDrawFlagChanged` — [rts/Lua/LuaUnsyncedRead.cpp:182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L182)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetRenderFeaturesDrawFlagChanged` {#fn-spring-getrenderfeaturesdrawflagchanged-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.GetRenderFeaturesDrawFlagChanged(sendMask: false?) -> FeatureID[] ids
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `sendMask` | `false?` | нет | — | Whether to send objects draw flags as second return. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID[]` | `ids` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local ids = Spring.GetRenderFeaturesDrawFlagChanged(sendMask)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2561](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2561)
    - **Регистрация в C++:** `GetRenderFeaturesDrawFlagChanged` — [rts/Lua/LuaUnsyncedRead.cpp:182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L182)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetRenderUnits` {#fn-spring-getrenderunits}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetRenderUnits(drawMask: DrawMask, sendMask: true) -> UnitID[] unitIDs, DrawFlag[] drawFlags
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `drawMask` | `DrawMask` | да | — | (Default: `0`) Filter objects by their draw flags. |
| `sendMask` | `true` | да | — | Whether to send objects draw flags as second return |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |
| `DrawFlag[]` | `drawFlags` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local unitIDs, drawFlags = Spring.GetRenderUnits(drawMask, sendMask)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2492](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2492)
    - **Регистрация в C++:** `GetRenderUnits` — [rts/Lua/LuaUnsyncedRead.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L179)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetRenderUnits` {#fn-spring-getrenderunits-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.GetRenderUnits(drawMask: DrawMask, sendMask: false?) -> UnitID[] unitIDs
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `drawMask` | `DrawMask` | да | — | (Default: `0`) Filter objects by their draw flags. |
| `sendMask` | `false?` | нет | — | Whether to send objects draw flags as second return |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local unitIDs = Spring.GetRenderUnits(drawMask, sendMask)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2501](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2501)
    - **Регистрация в C++:** `GetRenderUnits` — [rts/Lua/LuaUnsyncedRead.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L179)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetRenderUnitsDrawFlagChanged` {#fn-spring-getrenderunitsdrawflagchanged}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetRenderUnitsDrawFlagChanged(sendMask: true) -> UnitID[] ids, DrawFlag[] unitDrawFlags
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `sendMask` | `true` | да | — | Whether to send objects draw flags as second return. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `ids` |  |
| `DrawFlag[]` | `unitDrawFlags` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local ids, unitDrawFlags = Spring.GetRenderUnitsDrawFlagChanged(sendMask)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2513](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2513)
    - **Регистрация в C++:** `GetRenderUnitsDrawFlagChanged` — [rts/Lua/LuaUnsyncedRead.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L180)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetRenderUnitsDrawFlagChanged` {#fn-spring-getrenderunitsdrawflagchanged-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.GetRenderUnitsDrawFlagChanged(sendMask: false?) -> UnitID[] ids
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `sendMask` | `false?` | нет | — | Whether to send objects draw flags as second return. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `ids` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local ids = Spring.GetRenderUnitsDrawFlagChanged(sendMask)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2521](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2521)
    - **Регистрация в C++:** `GetRenderUnitsDrawFlagChanged` — [rts/Lua/LuaUnsyncedRead.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L180)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetReplayFilePath` {#fn-spring-getreplayfilepath}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

If a replay is currently being watched, returns its file path.

#### Сигнатура

```lua
Spring.GetReplayFilePath() -> string filePath
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `filePath` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local filePath = Spring.GetReplayFilePath()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:541](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L541)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetReplayFilePath` — [rts/Lua/LuaMenu.cpp:271](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L271); `GetReplayFilePath` — [rts/Lua/LuaUnsyncedRead.cpp:113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L113)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetReplayLength` {#fn-spring-getreplaylength}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetReplayLength() -> number? timeInSeconds
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `timeInSeconds` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local timeInSeconds = Spring.GetReplayLength()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:509](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L509)
    - **Регистрация в C++:** `GetReplayLength` — [rts/Lua/LuaUnsyncedRead.cpp:110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L110)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetReplayRecordingFilePath` {#fn-spring-getreplayrecordingfilepath}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

If a replay is being recorded, returns its projected file path.
Note that replay contents are only written there at game exit.
Note also that watching a replay also records a meta-replay
if the DemoFromDemo springsetting is set.

#### Сигнатура

```lua
Spring.GetReplayRecordingFilePath() -> string filePath
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `filePath` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local filePath = Spring.GetReplayRecordingFilePath()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:559](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L559)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetReplayRecordingFilePath` — [rts/Lua/LuaMenu.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L272); `GetReplayRecordingFilePath` — [rts/Lua/LuaUnsyncedRead.cpp:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L114)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
