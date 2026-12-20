<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Synced Read API — GetUnitScriptPiece — ValidUnitID

Функции чтения синхронизированного состояния (LuaRules/Gaia synced, а также доступные в других контекстах через общие модули).

Страниц в группе: 4; функций на странице: 71.

Другие страницы группы: [AreHelperAIsEnabled — GetGroundHeight](spring-01.md) · [GetGroundInfo — GetUnitArmored](spring-02.md) · [GetUnitArrayCentroid — GetUnitScriptPiece](spring-03.md)

---

### `Spring.GetUnitScriptPiece` {#fn-spring-getunitscriptpiece-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.GetUnitScriptPiece(unitID: UnitID, scriptPiece: integer) -> integer pieceIndex
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `scriptPiece` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `pieceIndex` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local pieceIndex = Spring.GetUnitScriptPiece(unitID, scriptPiece)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:9242](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9242)
    - **Регистрация в C++:** `GetUnitScriptPiece` — [rts/Lua/LuaSyncedRead.cpp:397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L397)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitSeismicSignature` {#fn-spring-getunitseismicsignature}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitSeismicSignature(unitID: UnitID) -> number? seismicSignature
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `seismicSignature` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local seismicSignature = Spring.GetUnitSeismicSignature(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:3855](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3855)
    - **Регистрация в C++:** `GetUnitSeismicSignature` — [rts/Lua/LuaSyncedRead.cpp:234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L234)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitSelfDTime` {#fn-spring-getunitselfdtime}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitSelfDTime(unitID: UnitID) -> number? selfDTime
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `selfDTime` | Seconds until the unit self-destructs, `nil` if it is not counting down. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local selfDTime = Spring.GetUnitSelfDTime(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:3887](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3887)
    - **Регистрация в C++:** `GetUnitSelfDTime` — [rts/Lua/LuaSyncedRead.cpp:236](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L236)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitSensorRadius` {#fn-spring-getunitsensorradius}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitSensorRadius(unitID: UnitID, type: string) -> integer? radius
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `type` | `string` | да | — | one of los, airLos, radar, sonar, seismic, radarJammer, sonarJammer |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `radius` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local radius = Spring.GetUnitSensorRadius(unitID, type)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:3933](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3933)
    - **Регистрация в C++:** `GetUnitSensorRadius` — [rts/Lua/LuaSyncedRead.cpp:238](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L238)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitSeparation` {#fn-spring-getunitseparation}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitSeparation(unitID1: UnitID, unitID2: UnitID, direction: boolean?, subtractRadii: boolean?) -> number?
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID1` | `UnitID` | да | — |  |
| `unitID2` | `UnitID` | да | — |  |
| `direction` | `boolean?` | нет | `false` | (Default: `false`) to subtract from, default unitID1 - unitID2 |
| `subtractRadii` | `boolean?` | нет | `false` | (Default: `false`) whether units radii should be subtracted from the total |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetUnitSeparation(unitID1, unitID2, direction, subtractRadii)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5981](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5981)
    - **Регистрация в C++:** `GetUnitSeparation` — [rts/Lua/LuaSyncedRead.cpp:279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L279)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitShieldState` {#fn-spring-getunitshieldstate}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitShieldState(unitID: UnitID, weaponNum: integer?) -> integer isEnabled, number currentPower
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer?` | нет | `-1` | Optional if the unit has just one shield |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `isEnabled` | Warning, number not boolean. 0 or 1 |
| `number` | `currentPower` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local isEnabled, currentPower = Spring.GetUnitShieldState(unitID, weaponNum)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5054](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5054)
    - **Регистрация в C++:** `GetUnitShieldState` — [rts/Lua/LuaSyncedRead.cpp:262](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L262)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitsInBox` {#fn-spring-getunitsinbox}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitsInBox(xmin: number, ymin: number, zmin: number, xmax: number, ymax: number, zmax: number, allegiance: integer?) -> UnitID[] unitIDs
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `xmin` | `number` | да | — |  |
| `ymin` | `number` | да | — |  |
| `zmin` | `number` | да | — |  |
| `xmax` | `number` | да | — |  |
| `ymax` | `number` | да | — |  |
| `zmax` | `number` | да | — |  |
| `allegiance` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local unitIDs = Spring.GetUnitsInBox(xmin, ymin, zmin, xmax, ymax, zmax, allegiance)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:3032](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3032)
    - **Регистрация в C++:** `GetUnitsInBox` — [rts/Lua/LuaSyncedRead.cpp:192](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L192)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitsInCylinder` {#fn-spring-getunitsincylinder}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitsInCylinder(x: number, z: number, radius: number, teamID: TeamID?) -> UnitID[] unitIDs
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `z` | `number` | да | — |  |
| `radius` | `number` | да | — |  |
| `teamID` | `TeamID?` | нет | — | filter by team, defaults to all units |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local unitIDs = Spring.GetUnitsInCylinder(x, z, radius, teamID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:3077](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3077)
    - **Регистрация в C++:** `GetUnitsInCylinder` — [rts/Lua/LuaSyncedRead.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L195)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitsInPlanes` {#fn-spring-getunitsinplanes}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitsInPlanes(planes: Plane[], allegiance: integer?) -> UnitID[] unitIDs
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `planes` | `Plane[]` | да | — |  |
| `allegiance` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local unitIDs = Spring.GetUnitsInPlanes(planes, allegiance)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:3185](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3185)
    - **Регистрация в C++:** `GetUnitsInPlanes` — [rts/Lua/LuaSyncedRead.cpp:193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L193)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitsInRectangle` {#fn-spring-getunitsinrectangle}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitsInRectangle(xmin: number, zmin: number, xmax: number, zmax: number, allegiance: integer?) -> UnitID[] unitIDs
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `xmin` | `number` | да | — |  |
| `zmin` | `number` | да | — |  |
| `xmax` | `number` | да | — |  |
| `zmax` | `number` | да | — |  |
| `allegiance` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local unitIDs = Spring.GetUnitsInRectangle(xmin, zmin, xmax, zmax, allegiance)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:2986](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2986)
    - **Регистрация в C++:** `GetUnitsInRectangle` — [rts/Lua/LuaSyncedRead.cpp:191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L191)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitsInSphere` {#fn-spring-getunitsinsphere}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitsInSphere(x: number, y: number, z: number, radius: number) -> UnitID[] unitIDs
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `z` | `number` | да | — |  |
| `radius` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local unitIDs = Spring.GetUnitsInSphere(x, y, z, radius)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:3118](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3118)
    - **Регистрация в C++:** `GetUnitsInSphere` — [rts/Lua/LuaSyncedRead.cpp:194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L194)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitStates` {#fn-spring-getunitstates}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Gets various states for the given unit.

#### Сигнатура

```lua
Spring.GetUnitStates(unitID: UnitID, retTable?: false, binState?: true, amtState?: true) -> number fireState, number moveState, number autorepairlevel, boolean repeat, boolean cloak, boolean active, boolean trajectory, boolean? autoLand, boolean? loopbackAttack
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `retTable` | `false` | нет | `true` | Return a table instead of multiple values. Defaults to `true` |
| `binState` | `true` | нет | `retTable` | Include binary state (activated, etc)? Defaults to `retTable` |
| `amtState` | `true` | нет | `retTable` | Include Air/Hover MoveType state if available? Defaults to `retTable` |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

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

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local fireState, moveState, autorepairlevel, result4, cloak, active, trajectory, autoLand, loopbackAttack = Spring.GetUnitStates(unitID, retTable, binState, amtState)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:3692](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3692)
    - **Регистрация в C++:** `GetUnitStates` — [rts/Lua/LuaSyncedRead.cpp:230](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L230)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitStockpile` {#fn-spring-getunitstockpile}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitStockpile(unitID: UnitID) -> integer? numStockpiled, integer? numStockpileQued, number? buildPercent
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `numStockpiled` |  |
| `integer?` | `numStockpileQued` |  |
| `number?` | `buildPercent` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local numStockpiled, numStockpileQued, buildPercent = Spring.GetUnitStockpile(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:3909](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3909)
    - **Регистрация в C++:** `GetUnitStockpile` — [rts/Lua/LuaSyncedRead.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L237)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitStorage` {#fn-spring-getunitstorage}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitStorage(unitID: UnitID) -> number metalStorage, number energyStorage
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `metalStorage` | Unit's metal storage |
| `number` | `energyStorage` | Unit's energy storage |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local metalStorage, energyStorage = Spring.GetUnitStorage(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:4305](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4305)
    - **Регистрация в C++:** `GetUnitStorage` — [rts/Lua/LuaSyncedRead.cpp:224](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L224)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitTeam` {#fn-spring-getunitteam}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitTeam(unitID: UnitID) -> TeamID?
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `TeamID?` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetUnitTeam(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:4111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4111)
    - **Регистрация в C++:** `GetUnitTeam` — [rts/Lua/LuaSyncedRead.cpp:215](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L215)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitTooltip` {#fn-spring-getunittooltip}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitTooltip(unitID: UnitID) -> string?
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string?` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetUnitTooltip(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:4013](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4013)
    - **Регистрация в C++:** `GetUnitTooltip` — [rts/Lua/LuaSyncedRead.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L212)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitTransporter` {#fn-spring-getunittransporter}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get the transport carrying the unit

#### Сигнатура

```lua
Spring.GetUnitTransporter(unitID: UnitID) -> UnitID? transportUnitID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID?` | `transportUnitID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local transportUnitID = Spring.GetUnitTransporter(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5002](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5002)
    - **Регистрация в C++:** `GetUnitTransporter` — [rts/Lua/LuaSyncedRead.cpp:260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L260)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitTravel` {#fn-spring-getunittravel}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

**Назначение.**

Doc-комментарий в исходном коде отсутствует; функция найдена при анализе регистрационных таблиц.

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. Технические подробности и ссылка на исходник — ниже.

#### Сигнатура

```lua
Spring.GetUnitTravel() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Нет doc-комментария:** сигнатура и назначение требуют проверки по C++ реализации.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.GetUnitTravel()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:273](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L273)
    - **Регистрация в C++:** `GetUnitTravel` — [rts/Lua/LuaSyncedRead.cpp:273](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L273)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitVectors` {#fn-spring-getunitvectors}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitVectors(unitID: UnitID) -> float3? front, float3 up, float3 right
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `float3?` | `front` |  |
| `float3` | `up` |  |
| `float3` | `right` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local front, up, right = Spring.GetUnitVectors(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:4509](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4509)
    - **Регистрация в C++:** `GetUnitVectors` — [rts/Lua/LuaSyncedRead.cpp:246](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L246)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitVelocity` {#fn-spring-getunitvelocity}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitVelocity(unitID: UnitID) -> number vx, number vy, number vz, number speed
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `vx` |  |
| `number` | `vy` |  |
| `number` | `vz` |  |
| `number` | `speed` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Расхождение с doc-аннотацией:** Doc-аннотация не описывает возвраты, но реализация `LuaSyncedRead.cpp` возвращает четыре значения: `vx, vy, vz, speed`.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.GetUnitVelocity(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:4612](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4612)
    - **Регистрация в C++:** `GetUnitVelocity` — [rts/Lua/LuaSyncedRead.cpp:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L250)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponCanFire` {#fn-spring-getunitweaponcanfire}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitWeaponCanFire(unitID: UnitID, weaponNum: integer, ignoreAngleGood: boolean?, ignoreTargetType: boolean?, ignoreRequestedDir: boolean?) -> boolean canFire
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |
| `ignoreAngleGood` | `boolean?` | нет | `false` |  |
| `ignoreTargetType` | `boolean?` | нет | `false` |  |
| `ignoreRequestedDir` | `boolean?` | нет | `false` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `canFire` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local canFire = Spring.GetUnitWeaponCanFire(unitID, weaponNum, ignoreAngleGood, ignoreTargetType, ignoreRequestedDir)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5748](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5748)
    - **Регистрация в C++:** `GetUnitWeaponCanFire` — [rts/Lua/LuaSyncedRead.cpp:271](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L271)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponDamages` {#fn-spring-getunitweapondamages}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitWeaponDamages(unitID: UnitID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.GetUnitWeaponDamages(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5399](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5399)
    - **Регистрация в C++:** `GetUnitWeaponDamages` — [rts/Lua/LuaSyncedRead.cpp:265](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L265)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponHaveFreeLineOfFire` {#fn-spring-getunitweaponhavefreelineoffire}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitWeaponHaveFreeLineOfFire(unitID: UnitID, weaponNum: integer, targetID: UnitID) -> boolean haveFreeLineOfFire
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |
| `targetID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `haveFreeLineOfFire` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local haveFreeLineOfFire = Spring.GetUnitWeaponHaveFreeLineOfFire(unitID, weaponNum, targetID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5645](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5645)
    - **Регистрация в C++:** `GetUnitWeaponHaveFreeLineOfFire` — [rts/Lua/LuaSyncedRead.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L270)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponHaveFreeLineOfFire` {#fn-spring-getunitweaponhavefreelineoffire-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.GetUnitWeaponHaveFreeLineOfFire(unitID: UnitID, weaponNum: integer, srcPosX: number, srcPosY: number, srcPosZ: number) -> boolean haveFreeLineOfFire
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |
| `srcPosX` | `number` | да | — |  |
| `srcPosY` | `number` | да | — |  |
| `srcPosZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `haveFreeLineOfFire` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local haveFreeLineOfFire = Spring.GetUnitWeaponHaveFreeLineOfFire(unitID, weaponNum, srcPosX, srcPosY, srcPosZ)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5653](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5653)
    - **Регистрация в C++:** `GetUnitWeaponHaveFreeLineOfFire` — [rts/Lua/LuaSyncedRead.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L270)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponHaveFreeLineOfFire` {#fn-spring-getunitweaponhavefreelineoffire-3}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 3**

#### Сигнатура

```lua
Spring.GetUnitWeaponHaveFreeLineOfFire(unitID: UnitID, weaponNum: integer, srcPosX: number, srcPosY: number, srcPosZ: number, targetID: UnitID) -> boolean haveFreeLineOfFire
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |
| `srcPosX` | `number` | да | — |  |
| `srcPosY` | `number` | да | — |  |
| `srcPosZ` | `number` | да | — |  |
| `targetID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `haveFreeLineOfFire` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 3:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local haveFreeLineOfFire = Spring.GetUnitWeaponHaveFreeLineOfFire(unitID, weaponNum, srcPosX, srcPosY, srcPosZ, targetID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5663](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5663)
    - **Регистрация в C++:** `GetUnitWeaponHaveFreeLineOfFire` — [rts/Lua/LuaSyncedRead.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L270)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponHaveFreeLineOfFire` {#fn-spring-getunitweaponhavefreelineoffire-4}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 4**

#### Сигнатура

```lua
Spring.GetUnitWeaponHaveFreeLineOfFire(unitID: UnitID, weaponNum: integer, srcPosX: number, srcPosY: number, srcPosZ: number, tgtPosX: number, tgtPosY: number, tgtPosZ: number) -> boolean haveFreeLineOfFire
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |
| `srcPosX` | `number` | да | — |  |
| `srcPosY` | `number` | да | — |  |
| `srcPosZ` | `number` | да | — |  |
| `tgtPosX` | `number` | да | — |  |
| `tgtPosY` | `number` | да | — |  |
| `tgtPosZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `haveFreeLineOfFire` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 4:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local haveFreeLineOfFire = Spring.GetUnitWeaponHaveFreeLineOfFire(unitID, weaponNum, srcPosX, srcPosY, srcPosZ, tgtPosX, tgtPosY, tgtPosZ)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5674](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5674)
    - **Регистрация в C++:** `GetUnitWeaponHaveFreeLineOfFire` — [rts/Lua/LuaSyncedRead.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L270)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponState` {#fn-spring-getunitweaponstate}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Check the state of a unit's weapon

#### Сигнатура

```lua
Spring.GetUnitWeaponState(unitID: UnitID, weaponNum: integer, stateName: string?) -> number stateValue
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |
| `stateName` | `string?` | нет | `""` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `stateValue` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local stateValue = Spring.GetUnitWeaponState(unitID, weaponNum, stateName)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5189](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5189)
    - **Регистрация в C++:** `GetUnitWeaponState` — [rts/Lua/LuaSyncedRead.cpp:264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L264)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponTarget` {#fn-spring-getunitweapontarget}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Checks a weapon's target

Note that this doesn't need to reflect the unit's Attack orders or such, and
that weapons can aim individually unless slaved.

#### Сигнатура

```lua
Spring.GetUnitWeaponTarget(unitID: UnitID, weaponNum: integer) -> 0 TargetType, boolean isUserTarget
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `0` | `TargetType` | none |
| `boolean` | `isUserTarget` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local TargetType, isUserTarget = Spring.GetUnitWeaponTarget(unitID, weaponNum)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5786](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5786)
    - **Регистрация в C++:** `GetUnitWeaponTarget` — [rts/Lua/LuaSyncedRead.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L272)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponTarget` {#fn-spring-getunitweapontarget-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

**Назначение.**

Checks a weapon's target

Note that this doesn't need to reflect the unit's Attack orders or such, and
that weapons can aim individually unless slaved.

#### Сигнатура

```lua
Spring.GetUnitWeaponTarget(unitID: UnitID, weaponNum: integer) -> 1 TargetType, boolean isUserTarget, UnitID targetUnitID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `1` | `TargetType` | unit |
| `boolean` | `isUserTarget` |  |
| `UnitID` | `targetUnitID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local TargetType, isUserTarget, targetUnitID = Spring.GetUnitWeaponTarget(unitID, weaponNum)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5798)
    - **Регистрация в C++:** `GetUnitWeaponTarget` — [rts/Lua/LuaSyncedRead.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L272)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponTarget` {#fn-spring-getunitweapontarget-3}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 3**

**Назначение.**

Checks a weapon's target

Note that this doesn't need to reflect the unit's Attack orders or such, and
that weapons can aim individually unless slaved.

#### Сигнатура

```lua
Spring.GetUnitWeaponTarget(unitID: UnitID, weaponNum: integer) -> 2 TargetType, boolean isUserTarget, float3 targetPosition
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `2` | `TargetType` | position |
| `boolean` | `isUserTarget` |  |
| `float3` | `targetPosition` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 3:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local TargetType, isUserTarget, targetPosition = Spring.GetUnitWeaponTarget(unitID, weaponNum)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5811](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5811)
    - **Регистрация в C++:** `GetUnitWeaponTarget` — [rts/Lua/LuaSyncedRead.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L272)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponTarget` {#fn-spring-getunitweapontarget-4}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 4**

**Назначение.**

Checks a weapon's target

Note that this doesn't need to reflect the unit's Attack orders or such, and
that weapons can aim individually unless slaved.

#### Сигнатура

```lua
Spring.GetUnitWeaponTarget(unitID: UnitID, weaponNum: integer) -> 3 TargetType, boolean isUserTarget, ProjectileID targetProjectileId
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `3` | `TargetType` | projectileID |
| `boolean` | `isUserTarget` |  |
| `ProjectileID` | `targetProjectileId` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 4:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local TargetType, isUserTarget, targetProjectileId = Spring.GetUnitWeaponTarget(unitID, weaponNum)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5824](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5824)
    - **Регистрация в C++:** `GetUnitWeaponTarget` — [rts/Lua/LuaSyncedRead.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L272)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponTestRange` {#fn-spring-getunitweapontestrange}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitWeaponTestRange(unitID: UnitID, weaponNum: integer, targetID?: UnitID) -> boolean inRange
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |
| `targetID` | `UnitID` | нет | `0.0f` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inRange` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local inRange = Spring.GetUnitWeaponTestRange(unitID, weaponNum, targetID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5594](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5594)
    - **Регистрация в C++:** `GetUnitWeaponTestRange` — [rts/Lua/LuaSyncedRead.cpp:269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L269)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponTestRange` {#fn-spring-getunitweapontestrange-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.GetUnitWeaponTestRange(unitID: UnitID, weaponNum: integer, posX?: number, posY?: number, posZ?: number) -> boolean inRange
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |
| `posX` | `number` | нет | `0.0f` |  |
| `posY` | `number` | нет | `0.0f` |  |
| `posZ` | `number` | нет | `0.0f` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inRange` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local inRange = Spring.GetUnitWeaponTestRange(unitID, weaponNum, posX, posY, posZ)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5602](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5602)
    - **Регистрация в C++:** `GetUnitWeaponTestRange` — [rts/Lua/LuaSyncedRead.cpp:269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L269)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponTestTarget` {#fn-spring-getunitweapontesttarget}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitWeaponTestTarget(unitID: UnitID, weaponID: integer, targetUnitID?: UnitID) -> boolean validTarget
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponID` | `integer` | да | — | weapon number (1-based Lua index) |
| `targetUnitID` | `UnitID` | нет | `0.0f` | enemy unit to test (when fewer than five arguments) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `validTarget` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local validTarget = Spring.GetUnitWeaponTestTarget(unitID, weaponID, targetUnitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5543](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5543)
    - **Регистрация в C++:** `GetUnitWeaponTestTarget` — [rts/Lua/LuaSyncedRead.cpp:268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L268)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponTestTarget` {#fn-spring-getunitweapontesttarget-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.GetUnitWeaponTestTarget(unitID: UnitID, weaponID: integer, targetX?: number, targetY?: number, targetZ?: number) -> boolean validTarget
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponID` | `integer` | да | — | weapon number (1-based Lua index) |
| `targetX` | `number` | нет | `0.0f` | world X to test (with `targetY`, `targetZ`; used when at least five arguments are passed) |
| `targetY` | `number` | нет | `0.0f` |  |
| `targetZ` | `number` | нет | `0.0f` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `validTarget` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local validTarget = Spring.GetUnitWeaponTestTarget(unitID, weaponID, targetX, targetY, targetZ)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5551](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5551)
    - **Регистрация в C++:** `GetUnitWeaponTestTarget` — [rts/Lua/LuaSyncedRead.cpp:268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L268)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponTryTarget` {#fn-spring-getunitweapontrytarget}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitWeaponTryTarget(unitID: UnitID, weaponNum: integer, targetID?: UnitID) -> boolean canTarget
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |
| `targetID` | `UnitID` | нет | `0.0f` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `canTarget` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local canTarget = Spring.GetUnitWeaponTryTarget(unitID, weaponNum, targetID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5485)
    - **Регистрация в C++:** `GetUnitWeaponTryTarget` — [rts/Lua/LuaSyncedRead.cpp:267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L267)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponTryTarget` {#fn-spring-getunitweapontrytarget-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.GetUnitWeaponTryTarget(unitID: UnitID, weaponNum: integer, posX?: number, posY?: number, posZ?: number) -> boolean canTarget
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |
| `posX` | `number` | нет | `0.0f` |  |
| `posY` | `number` | нет | `0.0f` |  |
| `posZ` | `number` | нет | `0.0f` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `canTarget` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local canTarget = Spring.GetUnitWeaponTryTarget(unitID, weaponNum, posX, posY, posZ)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5493](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5493)
    - **Регистрация в C++:** `GetUnitWeaponTryTarget` — [rts/Lua/LuaSyncedRead.cpp:267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L267)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWeaponVectors` {#fn-spring-getunitweaponvectors}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetUnitWeaponVectors(unitID: UnitID, weaponNum: integer) -> number? posX, number posY, number posZ, number dirX, number dirY, number dirZ
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponNum` | `integer` | да | — | 1-indexed weapon number |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `posX` |  |
| `number` | `posY` |  |
| `number` | `posZ` |  |
| `number` | `dirX` |  |
| `number` | `dirY` |  |
| `number` | `dirZ` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local posX, posY, posZ, dirX, dirY, dirZ = Spring.GetUnitWeaponVectors(unitID, weaponNum)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:5438](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5438)
    - **Регистрация в C++:** `GetUnitWeaponVectors` — [rts/Lua/LuaSyncedRead.cpp:266](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L266)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetUnitWorkerTask` {#fn-spring-getunitworkertask}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Checks a builder's current task

#### Сигнатура

```lua
Spring.GetUnitWorkerTask(unitID: UnitID) -> integer cmdID, integer targetID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `cmdID` | of the relevant command |
| `integer` | `targetID` | if applicable (all except RESTORE) |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local cmdID, targetID = Spring.GetUnitWorkerTask(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:4728](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4728)
    - **Регистрация в C++:** `GetUnitWorkerTask` — [rts/Lua/LuaSyncedRead.cpp:253](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L253)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetVectorFromHeading` {#fn-spring-getvectorfromheading}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetVectorFromHeading(heading: integer) -> number x, number z
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `heading` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `x` |  |
| `number` | `z` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local x, z = Spring.GetVectorFromHeading(heading)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:1408](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1408)
    - **Регистрация в C++:** `GetVectorFromHeading` — [rts/Lua/LuaSyncedRead.cpp:145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L145)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetWaterLevel` {#fn-spring-getwaterlevel}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get water level in a specific position

Water is currently a flat plane, so this returns the same value regardless of XZ.
However water may become more dynamic at some point so by using this you are future-proof.

#### Сигнатура

```lua
Spring.GetWaterLevel(x: number, z: number) -> number waterLevel
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `waterLevel` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local waterLevel = Spring.GetWaterLevel(x, z)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:7882](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7882)
    - **Регистрация в C++:** `GetWaterLevel` — [rts/Lua/LuaSyncedRead.cpp:358](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L358)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetWaterPlaneLevel` {#fn-spring-getwaterplanelevel}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get water plane height

Water may at some point become shaped (rivers etc) but for now it is always a flat plane.
Use this function instead of GetWaterLevel to denote you are relying on that assumption.

#### Сигнатура

```lua
Spring.GetWaterPlaneLevel() -> number waterPlaneLevel
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `waterPlaneLevel` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local waterPlaneLevel = Spring.GetWaterPlaneLevel()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`Spring.GetWaterLevel`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:7867](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7867)
    - **Регистрация в C++:** `GetWaterPlaneLevel` — [rts/Lua/LuaSyncedRead.cpp:357](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L357)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetWind` {#fn-spring-getwind}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetWind() -> number windSpeedX, number windSpeedY, number windSpeedZ, number windStrength, number windDirX, number windDirY, number windDirZ
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `windSpeedX` |  |
| `number` | `windSpeedY` | (Always 0) |
| `number` | `windSpeedZ` |  |
| `number` | `windStrength` | (Length of windSpeed) |
| `number` | `windDirX` | (Normalized windSpeed) |
| `number` | `windDirY` | (Always 0) |
| `number` | `windDirZ` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local windSpeedX, windSpeedY, windSpeedZ, windStrength, windDirX, windDirY, windDirZ = Spring.GetWind()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:963](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L963)
    - **Регистрация в C++:** `GetWind` — [rts/Lua/LuaSyncedRead.cpp:142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L142)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.InitPathNodeCostsArray` {#fn-spring-initpathnodecostsarray}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.InitPathNodeCostsArray(overlayIndex: integer, sizeX: integer, sizeZ: integer) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `overlayIndex` | `integer` | да | — |  |
| `sizeX` | `integer` | да | — |  |
| `sizeZ` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local success = Spring.InitPathNodeCostsArray(overlayIndex, sizeX, sizeZ)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaPathFinder.cpp:265](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L265)
    - **Регистрация в C++:** `InitPathNodeCostsArray` — [rts/Lua/LuaPathFinder.cpp:66](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L66)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsCheatingEnabled` {#fn-spring-ischeatingenabled}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsCheatingEnabled() -> boolean enabled
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local enabled = Spring.IsCheatingEnabled()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:779](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L779)
    - **Регистрация в C++:** `IsCheatingEnabled` — [rts/Lua/LuaSyncedRead.cpp:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L114)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsDevLuaEnabled` {#fn-spring-isdevluaenabled}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsDevLuaEnabled() -> boolean enabled
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local enabled = Spring.IsDevLuaEnabled()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:807](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L807)
    - **Регистрация в C++:** `IsDevLuaEnabled` — [rts/Lua/LuaSyncedRead.cpp:116](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L116)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsEditDefsEnabled` {#fn-spring-iseditdefsenabled}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsEditDefsEnabled() -> boolean enabled
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local enabled = Spring.IsEditDefsEnabled()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:820](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L820)
    - **Регистрация в C++:** `IsEditDefsEnabled` — [rts/Lua/LuaSyncedRead.cpp:117](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L117)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsGameOver` {#fn-spring-isgameover}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsGameOver() -> boolean isGameOver
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `isGameOver` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local isGameOver = Spring.IsGameOver()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:891](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L891)
    - **Регистрация в C++:** `IsGameOver` — [rts/Lua/LuaSyncedRead.cpp:123](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L123)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsGodModeEnabled` {#fn-spring-isgodmodeenabled}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsGodModeEnabled() -> boolean enabled
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local enabled = Spring.IsGodModeEnabled()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:792](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L792)
    - **Регистрация в C++:** `IsGodModeEnabled` — [rts/Lua/LuaSyncedRead.cpp:115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L115)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsNoCostEnabled` {#fn-spring-isnocostenabled}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsNoCostEnabled() -> boolean enabled
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local enabled = Spring.IsNoCostEnabled()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:833](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L833)
    - **Регистрация в C++:** `IsNoCostEnabled` — [rts/Lua/LuaSyncedRead.cpp:118](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L118)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsPosInAirLos` {#fn-spring-isposinairlos}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsPosInAirLos(posX: number, posY: number, posZ: number, allyTeamID: AllyTeamID?) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |
| `allyTeamID` | `AllyTeamID?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.IsPosInAirLos(posX, posY, posZ, allyTeamID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:8519](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8519)
    - **Регистрация в C++:** `IsPosInAirLos` — [rts/Lua/LuaSyncedRead.cpp:379](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L379)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsPosInLos` {#fn-spring-isposinlos}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsPosInLos(posX: number, posY: number, posZ: number, allyTeamID: AllyTeamID?) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |
| `allyTeamID` | `AllyTeamID?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.IsPosInLos(posX, posY, posZ, allyTeamID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:8467](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8467)
    - **Регистрация в C++:** `IsPosInLos` — [rts/Lua/LuaSyncedRead.cpp:377](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L377)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsPosInMap` {#fn-spring-isposinmap}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsPosInMap(x: number, z: number) -> boolean inPlayArea, boolean inMap
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inPlayArea` | whether the position is in the active play area |
| `boolean` | `inMap` | whether the position is in the full map area (currently this is the same as above) |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local inPlayArea, inMap = Spring.IsPosInMap(x, z)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:7809](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7809)
    - **Регистрация в C++:** `IsPosInMap` — [rts/Lua/LuaSyncedRead.cpp:356](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L356)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsPosInRadar` {#fn-spring-isposinradar}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsPosInRadar(posX: number, posY: number, posZ: number, allyTeamID: AllyTeamID?) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |
| `allyTeamID` | `AllyTeamID?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.IsPosInRadar(posX, posY, posZ, allyTeamID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:8493](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8493)
    - **Регистрация в C++:** `IsPosInRadar` — [rts/Lua/LuaSyncedRead.cpp:378](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L378)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsUnitInAirLos` {#fn-spring-isunitinairlos}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsUnitInAirLos(unitID: UnitID, allyTeamID: AllyTeamID?) -> boolean inAirLos
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `allyTeamID` | `AllyTeamID?` | нет | — | defaults to the calling widget/gadget's ally team |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inAirLos` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local inAirLos = Spring.IsUnitInAirLos(unitID, allyTeamID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:8627](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8627)
    - **Регистрация в C++:** `IsUnitInAirLos` — [rts/Lua/LuaSyncedRead.cpp:381](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L381)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsUnitInJammer` {#fn-spring-isunitinjammer}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsUnitInJammer(unitID: UnitID, allyTeamID: AllyTeamID) -> boolean inJammer
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `allyTeamID` | `AllyTeamID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inJammer` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local inJammer = Spring.IsUnitInJammer(unitID, allyTeamID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:8675](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8675)
    - **Регистрация в C++:** `IsUnitInJammer` — [rts/Lua/LuaSyncedRead.cpp:383](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L383)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsUnitInLos` {#fn-spring-isunitinlos}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsUnitInLos(unitID: UnitID, allyTeamID: AllyTeamID?) -> boolean inLos
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `allyTeamID` | `AllyTeamID?` | нет | — | defaults to the calling widget/gadget's ally team |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inLos` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local inLos = Spring.IsUnitInLos(unitID, allyTeamID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:8603](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8603)
    - **Регистрация в C++:** `IsUnitInLos` — [rts/Lua/LuaSyncedRead.cpp:380](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L380)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.IsUnitInRadar` {#fn-spring-isunitinradar}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.IsUnitInRadar(unitID: UnitID, allyTeamID: AllyTeamID?) -> boolean inRadar
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `allyTeamID` | `AllyTeamID?` | нет | — | defaults to the calling widget/gadget's ally team |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inRadar` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local inRadar = Spring.IsUnitInRadar(unitID, allyTeamID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:8651](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8651)
    - **Регистрация в C++:** `IsUnitInRadar` — [rts/Lua/LuaSyncedRead.cpp:382](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L382)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.Pos2BuildPos` {#fn-spring-pos2buildpos}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Snaps a position to the building grid

#### Сигнатура

```lua
Spring.Pos2BuildPos(unitDefID: UnitDefID, posX: number, posY: number, posZ: number, buildFacing: number?) -> number buildPosX, number buildPosY, number buildPosZ
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitDefID` | `UnitDefID` | да | — |  |
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |
| `buildFacing` | `number?` | нет | `FACING_SOUTH` | (Default: `0`) one of SOUTH = 0, EAST = 1, NORTH = 2, WEST  = 3 |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `buildPosX` |  |
| `number` | `buildPosY` |  |
| `number` | `buildPosZ` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local buildPosX, buildPosY, buildPosZ = Spring.Pos2BuildPos(unitDefID, posX, posY, posZ, buildFacing)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:8330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8330)
    - **Регистрация в C++:** `Pos2BuildPos` — [rts/Lua/LuaSyncedRead.cpp:373](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L373)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.RequestPath` {#fn-spring-requestpath}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.RequestPath(moveID: integer|string, startX: number, startY: number, startZ: number, endX: number, endY: number, endZ: number, radius: number?) -> userdata? path
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `moveID` | `integer\|string` | да | — |  |
| `startX` | `number` | да | — |  |
| `startY` | `number` | да | — |  |
| `startZ` | `number` | да | — |  |
| `endX` | `number` | да | — |  |
| `endY` | `number` | да | — |  |
| `endZ` | `number` | да | — |  |
| `radius` | `number?` | нет | `8.0f` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `userdata?` | `path` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local path = Spring.RequestPath(moveID, startX, startY, startZ, endX, endY, endZ, radius)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaPathFinder.cpp:214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L214)
    - **Регистрация в C++:** `RequestPath` — [rts/Lua/LuaPathFinder.cpp:65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L65)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetPathNodeCost` {#fn-spring-setpathnodecost}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetPathNodeCost(overlayIndex: integer, costIndex: integer, cost: number) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `overlayIndex` | `integer` | да | — |  |
| `costIndex` | `integer` | да | — | 0-based index in the overlay |
| `cost` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local success = Spring.SetPathNodeCost(overlayIndex, costIndex, cost)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaPathFinder.cpp:407](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L407)
    - **Регистрация в C++:** `SetPathNodeCost` — [rts/Lua/LuaPathFinder.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L70)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetPathNodeCosts` {#fn-spring-setpathnodecosts}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetPathNodeCosts(overlayIndex: integer) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `overlayIndex` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local success = Spring.SetPathNodeCosts(overlayIndex)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaPathFinder.cpp:342](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L342)
    - **Регистрация в C++:** `SetPathNodeCosts` — [rts/Lua/LuaPathFinder.cpp:68](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L68)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.TestBuildOrder` {#fn-spring-testbuildorder}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.TestBuildOrder(unitDefID: UnitDefID, x: number, y: number, z: number, facing: Facing) -> BuildOrderBlockedStatus blocking, FeatureID? featureID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitDefID` | `UnitDefID` | да | — |  |
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `z` | `number` | да | — |  |
| `facing` | `Facing` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `BuildOrderBlockedStatus` | `blocking` |  |
| `FeatureID?` | `featureID` | A reclaimable feature in the way. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local blocking, featureID = Spring.TestBuildOrder(unitDefID, x, y, z, facing)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:8218](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8218)
    - **Регистрация в C++:** `TestBuildOrder` — [rts/Lua/LuaSyncedRead.cpp:371](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L371)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.TestBuildOrderOverlap` {#fn-spring-testbuildorderoverlap}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.TestBuildOrderOverlap(queuedBuild: BuildOrderSpec, proposedBuild: BuildOrderSpec) -> boolean overlaps, boolean cancels
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `queuedBuild` | `BuildOrderSpec` | да | — |  |
| `proposedBuild` | `BuildOrderSpec` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `overlaps` | Whether the builds conflict under the queued-build overlap rules. |
| `boolean` | `cancels` | Whether the proposed build would cancel the earlier queued build. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local overlaps, cancels = Spring.TestBuildOrderOverlap(queuedBuild, proposedBuild)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:8303](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8303)
    - **Регистрация в C++:** `TestBuildOrderOverlap` — [rts/Lua/LuaSyncedRead.cpp:372](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L372)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.TestMoveOrder` {#fn-spring-testmoveorder}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.TestMoveOrder(unitDefID: UnitDefID, posX: number, posY: number, posZ: number, dirX: number?, dirY: number?, dirZ: number?, testTerrain: boolean?, testObjects: boolean?, centerOnly: boolean?) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitDefID` | `UnitDefID` | да | — |  |
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |
| `dirX` | `number?` | нет | `0.0f` | (Default: `0.0`) |
| `dirY` | `number?` | нет | `0.0f` | (Default: `0.0`) |
| `dirZ` | `number?` | нет | `0.0f` | (Default: `0.0`) |
| `testTerrain` | `boolean?` | нет | `true` | (Default: `true`) |
| `testObjects` | `boolean?` | нет | `true` | (Default: `true`) |
| `centerOnly` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.TestMoveOrder(unitDefID, posX, posY, posZ, dirX, dirY, dirZ, testTerrain, testObjects, centerOnly)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:8153](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8153)
    - **Регистрация в C++:** `TestMoveOrder` — [rts/Lua/LuaSyncedRead.cpp:370](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L370)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.TraceRayBetweenPositions` {#fn-spring-traceraybetweenpositions}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Traces a ray between two positions

#### Сигнатура

```lua
Spring.TraceRayBetweenPositions(startX: number, startY: number, startZ: number, endX: number, endY: number, endZ: number, type: string) -> table[] hits
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `startX` | `number` | да | — |  |
| `startY` | `number` | да | — |  |
| `startZ` | `number` | да | — |  |
| `endX` | `number` | да | — |  |
| `endY` | `number` | да | — |  |
| `endZ` | `number` | да | — |  |
| `type` | `string` | да | — | Object type to test: `"unit"`, `"feature"`, or `"both"` |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `table[]` | `hits` | Array of `{hitLength, objectID, objectType}` entries |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local hits = Spring.TraceRayBetweenPositions(startX, startY, startZ, endX, endY, endZ, type)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:9420](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9420)
    - **Регистрация в C++:** `TraceRayBetweenPositions` — [rts/Lua/LuaSyncedRead.cpp:412](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L412)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.TraceRayGroundBetweenPositions` {#fn-spring-traceraygroundbetweenpositions}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Checks for a ground collision between two positions

#### Сигнатура

```lua
Spring.TraceRayGroundBetweenPositions(startX: number, startY: number, startZ: number, endX: number, endY: number, endZ: number, testWater: boolean?) -> number rayLength, number posX, number posY, number posZ
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `startX` | `number` | да | — |  |
| `startY` | `number` | да | — |  |
| `startZ` | `number` | да | — |  |
| `endX` | `number` | да | — |  |
| `endY` | `number` | да | — |  |
| `endZ` | `number` | да | — |  |
| `testWater` | `boolean?` | нет | `true` | (Default: `true`) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `rayLength` |  |
| `number` | `posX` |  |
| `number` | `posY` |  |
| `number` | `posZ` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local rayLength, posX, posY, posZ = Spring.TraceRayGroundBetweenPositions(startX, startY, startZ, endX, endY, endZ, testWater)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:9490](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9490)
    - **Регистрация в C++:** `TraceRayGroundBetweenPositions` — [rts/Lua/LuaSyncedRead.cpp:410](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L410)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.TraceRayGroundInDirection` {#fn-spring-traceraygroundindirection}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Checks for a ground collision in given direction

#### Сигнатура

```lua
Spring.TraceRayGroundInDirection(posX: number, posY: number, posZ: number, dirX: number, dirY: number, dirZ: number, maxLength: number?, testWater: boolean?) -> number? rayLength, number? posX, number? posY, number? posZ
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |
| `dirX` | `number` | да | — |  |
| `dirY` | `number` | да | — |  |
| `dirZ` | `number` | да | — |  |
| `maxLength` | `number?` | нет | `999999.f` | (Default: `999999`) |
| `testWater` | `boolean?` | нет | `true` | (Default: `true`) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `rayLength` |  |
| `number?` | `posX` |  |
| `number?` | `posY` |  |
| `number?` | `posZ` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local rayLength, posX, posY, posZ = Spring.TraceRayGroundInDirection(posX, posY, posZ, dirX, dirY, dirZ, maxLength, testWater)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:9460](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9460)
    - **Регистрация в C++:** `TraceRayGroundInDirection` — [rts/Lua/LuaSyncedRead.cpp:409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L409)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.TraceRayInDirection` {#fn-spring-tracerayindirection}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Traces a ray from a position in a direction

#### Сигнатура

```lua
Spring.TraceRayInDirection(posX: number, posY: number, posZ: number, dirX: number, dirY: number, dirZ: number, maxLength?: number, type: string) -> table[] hits
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |
| `dirX` | `number` | да | — |  |
| `dirY` | `number` | да | — |  |
| `dirZ` | `number` | да | — |  |
| `maxLength` | `number` | нет | `999999.f` |  |
| `type` | `string` | да | — | Object type to test: `"unit"`, `"feature"`, or `"both"` |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `table[]` | `hits` | Array of `{hitLength, objectID, objectType}` entries |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local hits = Spring.TraceRayInDirection(posX, posY, posZ, dirX, dirY, dirZ, maxLength, type)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:9394](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9394)
    - **Регистрация в C++:** `TraceRayInDirection` — [rts/Lua/LuaSyncedRead.cpp:411](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L411)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.ValidFeatureID` {#fn-spring-validfeatureid}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.ValidFeatureID(featureID: FeatureID) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.ValidFeatureID(featureID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:6919](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6919)
    - **Регистрация в C++:** `ValidFeatureID` — [rts/Lua/LuaSyncedRead.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L180)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.ValidUnitID` {#fn-spring-validunitid}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get whether a unitID is valid

Dead units are not valid.

#### Сигнатура

```lua
Spring.ValidUnitID(unitID: UnitID) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.ValidUnitID(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaSyncedRead.cpp:3662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3662)
    - **Регистрация в C++:** `ValidUnitID` — [rts/Lua/LuaSyncedRead.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L179)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
