<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Spring.UnitScript — AttachUnit — WaitForTurn

Таблица `Spring.UnitScript` доступна только в синхронизированных контекстах LuaRules/LuaGaia. Подробное руководство — в разделе [Анимации и Unit Scripts](../../animations/index.md).

Страниц в группе: 1; функций на странице: 38.

---

### `Spring.UnitScript.AttachUnit` {#fn-spring-unitscript-attachunit}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Attach a unit to a piece of another unit.

#### Сигнатура

```lua
Spring.UnitScript.AttachUnit(piece: integer, transporteeID: UnitID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `transporteeID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.AttachUnit(piece, transporteeID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1438](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1438)
    - **Регистрация в C++:** `AttachUnit` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1053](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1053)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.CallAsUnit` {#fn-spring-unitscript-callasunit}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Execute a function in the context of a unit's script environment.

#### Сигнатура

```lua
Spring.UnitScript.CallAsUnit(unitID: UnitID, func: function, ...: any) -> any ...
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `func` | `function` | да | — |  |
| `...` | `any` | нет | — | arguments passed to func |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `any` | `...` | values returned by func |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.UnitScript.CallAsUnit(unitID, func, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1221](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1221)
    - **Регистрация в C++:** `CallAsUnit` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1047](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1047)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.CreateScript` {#fn-spring-unitscript-createscript}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Create a Lua unit script for the given unit, replacing any existing script.

#### Сигнатура

```lua
Spring.UnitScript.CreateScript(unitID: UnitID, callIns: table<string, function>) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `callIns` | `table<string, function>` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.CreateScript(unitID, callIns)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1154](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1154)
    - **Регистрация в C++:** `CreateScript` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1045](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1045)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.DropUnit` {#fn-spring-unitscript-dropunit}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Drop a transported unit.

#### Сигнатура

```lua
Spring.UnitScript.DropUnit(transporteeID: UnitID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `transporteeID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.DropUnit(transporteeID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1462](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1462)
    - **Регистрация в C++:** `DropUnit` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1054](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1054)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.EmitSfx` {#fn-spring-unitscript-emitsfx}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Emit a special effect at a piece. Must be called from within a UnitScript callin.

#### Сигнатура

```lua
Spring.UnitScript.EmitSfx(piece: integer, type: integer|string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `type` | `integer\|string` | да | — | SFX type constant or CEG name |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.EmitSfx(piece, type)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1415](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1415)
    - **Регистрация в C++:** `EmitSfx` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1052](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1052)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.Explode` {#fn-spring-unitscript-explode}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Explode a piece with the given flags.

#### Сигнатура

```lua
Spring.UnitScript.Explode(piece: integer, flags: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `flags` | `integer` | да | — | SFX explosion flags (bitfield) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.Explode(piece, flags)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1485)
    - **Регистрация в C++:** `Explode` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1055](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1055)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.GetActiveUnitID` {#fn-spring-unitscript-getactiveunitid}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get the unit ID of the currently executing unit script.

#### Сигнатура

```lua
Spring.UnitScript.GetActiveUnitID() -> UnitID? unitID
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `UnitID?` | `unitID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local unitID = Spring.UnitScript.GetActiveUnitID()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1980](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1980)
    - **Регистрация в C++:** `GetActiveUnitID` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1085](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1085)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.GetPiecePosDir` {#fn-spring-unitscript-getpieceposdir}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get the world-space emit position and direction of a piece.

#### Сигнатура

```lua
Spring.UnitScript.GetPiecePosDir(piece: integer) -> number posX, number posY, number posZ, number dirX, number dirY, number dirZ
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `posX` |  |
| `number` | `posY` |  |
| `number` | `posZ` |  |
| `number` | `dirX` |  |
| `number` | `dirY` |  |
| `number` | `dirZ` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local posX, posY, posZ, dirX, dirY, dirZ = Spring.UnitScript.GetPiecePosDir(piece)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1947](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1947)
    - **Регистрация в C++:** `GetPiecePosDir` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1083](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1083)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.GetPieceRotation` {#fn-spring-unitscript-getpiecerotation}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get the rotation of a piece in radians.

#### Сигнатура

```lua
Spring.UnitScript.GetPieceRotation(piece: integer) -> number rx, number ry, number rz
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `rx` |  |
| `number` | `ry` |  |
| `number` | `rz` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local rx, ry, rz = Spring.UnitScript.GetPieceRotation(piece)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1911](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1911)
    - **Регистрация в C++:** `GetPieceRotation` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1081](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1081)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.GetPieceScale` {#fn-spring-unitscript-getpiecescale}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get the scale factor of a piece.

#### Сигнатура

```lua
Spring.UnitScript.GetPieceScale(piece: integer) -> number scale
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `scale` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local scale = Spring.UnitScript.GetPieceScale(piece)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1929](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1929)
    - **Регистрация в C++:** `GetPieceScale` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1082](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1082)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.GetPieceTranslation` {#fn-spring-unitscript-getpiecetranslation}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get the local translation of a piece relative to its rest position.

#### Сигнатура

```lua
Spring.UnitScript.GetPieceTranslation(piece: integer) -> number x, number y, number z
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `x` |  |
| `number` | `y` |  |
| `number` | `z` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local x, y, z = Spring.UnitScript.GetPieceTranslation(piece)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1892](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1892)
    - **Регистрация в C++:** `GetPieceTranslation` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1080](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1080)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.GetUnitCOBValue` {#fn-spring-unitscript-getunitcobvalue}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get a COB/script value for a unit (synced gadget API).

#### Сигнатура

```lua
Spring.GetUnitCOBValue(unitID: UnitID, val: integer, ...: number) -> integer value
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `val` | `integer` | да | — | COB value ID (use COB constants) |
| `...` | `number` | нет | — | optional extra args for certain COB values |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `value` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Расхождение с doc-аннотацией:** Doc-аннотация указывает таблицу `UnitScriptTable`, но фактическая регистрация в `LuaUnitScript.cpp` попадает в таблицу `Spring` — используйте `Spring.GetUnitCOBValue`; `Spring.UnitScript.GetUnitCOBValue` в рантайме равен `nil` (подтверждено `reports/runtime/probe-lua-facts.log`).

#### Практический пример

```lua
-- Фактическая точка входа в рантайме — Spring.GetUnitCOBValue (не Spring.UnitScript.*).
local value = Spring.GetUnitCOBValue(unitID, val, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1297](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1297)
    - **Регистрация в C++:** `GetUnitCOBValue` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1090](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1090)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.GetUnitValue` {#fn-spring-unitscript-getunitvalue}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get a COB/script value. Must be called from within a UnitScript callin.

#### Сигнатура

```lua
Spring.UnitScript.GetUnitValue(val: integer) -> integer value
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `val` | `integer` | да | — | COB value ID (use COB constants) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `value` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local value = Spring.UnitScript.GetUnitValue(val)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1317](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1317)
    - **Регистрация в C++:** `GetUnitValue` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1049](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1049)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.IsInMove` {#fn-spring-unitscript-isinmove}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Check if a piece is currently moving.

#### Сигнатура

```lua
Spring.UnitScript.IsInMove(piece: integer, axis: integer) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `axis` | `integer` | да | — | axis (1=x, 2=y, 3=z) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.UnitScript.IsInMove(piece, axis)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1752](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1752)
    - **Регистрация в C++:** `IsInMove` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1071](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1071)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.IsInScale` {#fn-spring-unitscript-isinscale}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Check if a piece is currently scaling.

#### Сигнатура

```lua
Spring.UnitScript.IsInScale(piece: integer) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.UnitScript.IsInScale(piece)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1779](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1779)
    - **Регистрация в C++:** `IsInScale` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1073](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1073)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.IsInSpin` {#fn-spring-unitscript-isinspin}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Check if a piece is currently spinning.

#### Сигнатура

```lua
Spring.UnitScript.IsInSpin(piece: integer, axis: integer) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `axis` | `integer` | да | — | axis (1=x, 2=y, 3=z) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.UnitScript.IsInSpin(piece, axis)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1766](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1766)
    - **Регистрация в C++:** `IsInSpin` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1072](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1072)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.IsInTurn` {#fn-spring-unitscript-isinturn}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Check if a piece is currently turning.

#### Сигнатура

```lua
Spring.UnitScript.IsInTurn(piece: integer, axis: integer) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `axis` | `integer` | да | — | axis (1=x, 2=y, 3=z) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.UnitScript.IsInTurn(piece, axis)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1738](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1738)
    - **Регистрация в C++:** `IsInTurn` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1070](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1070)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.Move` {#fn-spring-unitscript-move}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Move a piece along an axis. If speed is 0 or omitted, moves instantly.

#### Сигнатура

```lua
Spring.UnitScript.Move(piece: integer, axis: integer, destination: number, speed: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `axis` | `integer` | да | — | axis (1=x, 2=y, 3=z) |
| `destination` | `number` | да | — | target position |
| `speed` | `number?` | нет | `0.0f` | movement speed (Default: `0`, instant) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.Move(piece, axis, destination, speed)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1607](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1607)
    - **Регистрация в C++:** `Move` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1061](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1061)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.MultiExplode` {#fn-spring-unitscript-multiexplode}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

**Назначение.**

Doc-комментарий в исходном коде отсутствует; функция найдена при анализе регистрационных таблиц.

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. Технические подробности и ссылка на исходник — ниже.

#### Сигнатура

```lua
Spring.UnitScript.MultiExplode() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Нет doc-комментария:** сигнатура и назначение требуют проверки по C++ реализации.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.MultiExplode()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1068](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1068)
    - **Регистрация в C++:** `MultiExplode` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1068](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1068)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.MultiMove` {#fn-spring-unitscript-multimove}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

**Назначение.**

Doc-комментарий в исходном коде отсутствует; функция найдена при анализе регистрационных таблиц.

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. Технические подробности и ссылка на исходник — ниже.

#### Сигнатура

```lua
Spring.UnitScript.MultiMove() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Нет doc-комментария:** сигнатура и назначение требуют проверки по C++ реализации.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.MultiMove()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1067](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1067)
    - **Регистрация в C++:** `MultiMove` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1067](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1067)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.MultiScale` {#fn-spring-unitscript-multiscale}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

**Назначение.**

Doc-комментарий в исходном коде отсутствует; функция найдена при анализе регистрационных таблиц.

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. Технические подробности и ссылка на исходник — ниже.

#### Сигнатура

```lua
Spring.UnitScript.MultiScale() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Нет doc-комментария:** сигнатура и назначение требуют проверки по C++ реализации.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.MultiScale()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1069](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1069)
    - **Регистрация в C++:** `MultiScale` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1069](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1069)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.MultiSetPieceVisibility` {#fn-spring-unitscript-multisetpiecevisibility}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

**Назначение.**

Doc-комментарий в исходном коде отсутствует; функция найдена при анализе регистрационных таблиц.

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. Технические подробности и ссылка на исходник — ниже.

#### Сигнатура

```lua
Spring.UnitScript.MultiSetPieceVisibility() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Нет doc-комментария:** сигнатура и назначение требуют проверки по C++ реализации.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.MultiSetPieceVisibility()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1063](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1063)
    - **Регистрация в C++:** `MultiSetPieceVisibility` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1063](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1063)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.MultiSpin` {#fn-spring-unitscript-multispin}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

**Назначение.**

Doc-комментарий в исходном коде отсутствует; функция найдена при анализе регистрационных таблиц.

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. Технические подробности и ссылка на исходник — ниже.

#### Сигнатура

```lua
Spring.UnitScript.MultiSpin() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Нет doc-комментария:** сигнатура и назначение требуют проверки по C++ реализации.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.MultiSpin()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1064](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1064)
    - **Регистрация в C++:** `MultiSpin` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1064](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1064)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.MultiStopSpin` {#fn-spring-unitscript-multistopspin}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

**Назначение.**

Doc-комментарий в исходном коде отсутствует; функция найдена при анализе регистрационных таблиц.

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. Технические подробности и ссылка на исходник — ниже.

#### Сигнатура

```lua
Spring.UnitScript.MultiStopSpin() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Нет doc-комментария:** сигнатура и назначение требуют проверки по C++ реализации.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.MultiStopSpin()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1065](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1065)
    - **Регистрация в C++:** `MultiStopSpin` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1065](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1065)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.MultiTurn` {#fn-spring-unitscript-multiturn}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

**Назначение.**

Doc-комментарий в исходном коде отсутствует; функция найдена при анализе регистрационных таблиц.

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. Технические подробности и ссылка на исходник — ниже.

#### Сигнатура

```lua
Spring.UnitScript.MultiTurn() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Нет doc-комментария:** сигнатура и назначение требуют проверки по C++ реализации.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.MultiTurn()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1066](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1066)
    - **Регистрация в C++:** `MultiTurn` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1066](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1066)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.Scale` {#fn-spring-unitscript-scale}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Scale a piece. If speed is 0 or omitted, scales instantly.

#### Сигнатура

```lua
Spring.UnitScript.Scale(piece: integer, destination: number, speed: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `destination` | `number` | да | — | target scale factor |
| `speed` | `number?` | нет | `0.0f` | scaling speed (Default: `0`, instant) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.Scale(piece, destination, speed)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1638](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1638)
    - **Регистрация в C++:** `Scale` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1062](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1062)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.SetDeathScriptFinished` {#fn-spring-unitscript-setdeathscriptfinished}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Signal that the Killed callin has finished. Must be called from Killed.

#### Сигнатура

```lua
Spring.UnitScript.SetDeathScriptFinished(wreckLevel: integer?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `wreckLevel` | `integer?` | нет | `-1` | (Default: `-1`) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.SetDeathScriptFinished(wreckLevel)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1869](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1869)
    - **Регистрация в C++:** `SetDeathScriptFinished` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1078](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1078)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.SetPieceVisibility` {#fn-spring-unitscript-setpiecevisibility}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set visibility of a piece. Must be called from within a UnitScript callin.

#### Сигнатура

```lua
Spring.UnitScript.SetPieceVisibility(piece: integer, visible: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `visible` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.SetPieceVisibility(piece, visible)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1391](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1391)
    - **Регистрация в C++:** `SetPieceVisibility` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1051](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1051)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.SetUnitCOBValue` {#fn-spring-unitscript-setunitcobvalue}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set a COB/script value for a unit (synced gadget API).

#### Сигнатура

```lua
Spring.SetUnitCOBValue(unitID: UnitID, val: integer, param: integer|boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `val` | `integer` | да | — | COB value ID (use COB constants) |
| `param` | `integer\|boolean` | да | — | value to set |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Расхождение с doc-аннотацией:** Doc-аннотация указывает таблицу `UnitScriptTable`, но фактическая регистрация в `LuaUnitScript.cpp` попадает в таблицу `Spring` — используйте `Spring.SetUnitCOBValue`; `Spring.UnitScript.SetUnitCOBValue` в рантайме равен `nil` (подтверждено `reports/runtime/probe-lua-facts.log`).

#### Практический пример

```lua
-- Фактическая точка входа в рантайме — Spring.SetUnitCOBValue (не Spring.UnitScript.*).
Spring.SetUnitCOBValue(unitID, val, param)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1354)
    - **Регистрация в C++:** `SetUnitCOBValue` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1091](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1091)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.SetUnitValue` {#fn-spring-unitscript-setunitvalue}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set a COB/script value. Must be called from within a UnitScript callin.

#### Сигнатура

```lua
Spring.UnitScript.SetUnitValue(val: integer, param: integer|boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `val` | `integer` | да | — | COB value ID (use COB constants) |
| `param` | `integer\|boolean` | да | — | value to set |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.SetUnitValue(val, param)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1374](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1374)
    - **Регистрация в C++:** `SetUnitValue` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1050](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1050)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.ShowFlare` {#fn-spring-unitscript-showflare}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Show a flare at a piece.

#### Сигнатура

```lua
Spring.UnitScript.ShowFlare(piece: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.ShowFlare(piece)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1506](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1506)
    - **Регистрация в C++:** `ShowFlare` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1056](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1056)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.Spin` {#fn-spring-unitscript-spin}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Start spinning a piece around an axis.

#### Сигнатура

```lua
Spring.UnitScript.Spin(piece: integer, axis: integer, speed: number, accel: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `axis` | `integer` | да | — | axis (1=x, 2=y, 3=z) |
| `speed` | `number` | да | — | angular speed in radians/frame |
| `accel` | `number?` | нет | `0.0f` | angular acceleration (Default: `0`, instant) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.Spin(piece, axis, speed, accel)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1525](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1525)
    - **Регистрация в C++:** `Spin` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1058](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1058)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.StopSpin` {#fn-spring-unitscript-stopspin}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Stop spinning a piece.

#### Сигнатура

```lua
Spring.UnitScript.StopSpin(piece: integer, axis: integer, decel: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `axis` | `integer` | да | — | axis (1=x, 2=y, 3=z) |
| `decel` | `number?` | нет | `0.0f` | angular deceleration (Default: `0`, instant) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.StopSpin(piece, axis, decel)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1551](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1551)
    - **Регистрация в C++:** `StopSpin` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1059](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1059)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.Turn` {#fn-spring-unitscript-turn}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Turn a piece to an angle. If speed is 0 or omitted, turns instantly.

#### Сигнатура

```lua
Spring.UnitScript.Turn(piece: integer, axis: integer, destination: number, speed: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `axis` | `integer` | да | — | axis (1=x, 2=y, 3=z) |
| `destination` | `number` | да | — | target angle in radians |
| `speed` | `number?` | нет | `0.0f` | angular speed (Default: `0`, instant) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.Turn(piece, axis, destination, speed)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1575](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1575)
    - **Регистрация в C++:** `Turn` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1060](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1060)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.UpdateCallIn` {#fn-spring-unitscript-updatecallin}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Update or remove a callIn on a unit script.

#### Сигнатура

```lua
Spring.UnitScript.UpdateCallIn(unitID: UnitID, callin: string, func: function?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `callin` | `string` | да | — |  |
| `func` | `function?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitScript.UpdateCallIn(unitID, callin, func)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1189](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1189)
    - **Регистрация в C++:** `UpdateCallIn` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1046](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1046)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.WaitForMove` {#fn-spring-unitscript-waitformove}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Check whether the calling thread needs to wait for a move to finish.

#### Сигнатура

```lua
Spring.UnitScript.WaitForMove(piece: integer, axis: integer) -> boolean needsWait
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `axis` | `integer` | да | — | axis (1=x, 2=y, 3=z) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `needsWait` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local needsWait = Spring.UnitScript.WaitForMove(piece, axis)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1831](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1831)
    - **Регистрация в C++:** `WaitForMove` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1075](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1075)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.WaitForScale` {#fn-spring-unitscript-waitforscale}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Check whether the calling thread needs to wait for a scale to finish.

#### Сигнатура

```lua
Spring.UnitScript.WaitForScale(piece: integer) -> boolean needsWait
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `needsWait` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local needsWait = Spring.UnitScript.WaitForScale(piece)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1844](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1844)
    - **Регистрация в C++:** `WaitForScale` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1076](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1076)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitScript.WaitForTurn` {#fn-spring-unitscript-waitforturn}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Check whether the calling thread needs to wait for a turn to finish.

#### Сигнатура

```lua
Spring.UnitScript.WaitForTurn(piece: integer, axis: integer) -> boolean needsWait
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `piece` | `integer` | да | — | 1-indexed piece number |
| `axis` | `integer` | да | — | axis (1=x, 2=y, 3=z) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `needsWait` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local needsWait = Spring.UnitScript.WaitForTurn(piece, axis)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1817](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1817)
    - **Регистрация в C++:** `WaitForTurn` — [rts/Sim/Units/Scripts/LuaUnitScript.cpp:1074](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1074)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
