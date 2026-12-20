<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Unsynced Control API — AddMapLight — SendLuaGaiaMsg

Функции управления клиентской частью: звук, ввод, UI, конфигурация.

Страниц в группе: 3; функций на странице: 57.

Другие страницы группы: [SendLuaMenuMsg — SetGroundDecalTexture](spring-02.md) · [SetGroundDecalTextureParams — Yield](spring-03.md)

---

### `Spring.AddMapLight` {#fn-spring-addmaplight}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.AddMapLight(lightParams: LightParams) -> integer lightHandle
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `lightParams` | `LightParams` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `lightHandle` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local lightHandle = Spring.AddMapLight(lightParams)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1781](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1781)
    - **Регистрация в C++:** `AddMapLight` — [rts/Lua/LuaUnsyncedCtrl.cpp:205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L205)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.AddModelLight` {#fn-spring-addmodellight}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.AddModelLight(lightParams: LightParams) -> integer lightHandle
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `lightParams` | `LightParams` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `lightHandle` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local lightHandle = Spring.AddModelLight(lightParams)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1807](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1807)
    - **Регистрация в C++:** `AddModelLight` — [rts/Lua/LuaUnsyncedCtrl.cpp:206](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L206)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.AddUnitIcon` {#fn-spring-adduniticon}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.AddUnitIcon(iconName: string, texFile: string, size: number?, dist: number?, radAdjust: number?, u0: number?, v0: number?, u1: number?, v1: number?, drawOrder: number?) -> boolean added
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `iconName` | `string` | да | — |  |
| `texFile` | `string` | да | — |  |
| `size` | `number?` | нет | `1.0f` |  |
| `dist` | `number?` | нет | `1.0f` |  |
| `radAdjust` | `number?` | нет | `false` |  |
| `u0` | `number?` | нет | `0.0f` |  |
| `v0` | `number?` | нет | `0.0f` |  |
| `u1` | `number?` | нет | `1.0f` |  |
| `v1` | `number?` | нет | `1.0f` |  |
| `drawOrder` | `number?` | нет | `0.0f` | (Default: 0) Sort priority for icon drawing; icons with higher values are drawn on top of lower ones. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `added` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local added = Spring.AddUnitIcon(iconName, texFile, size, dist, radAdjust, u0, v0, u1, v1, drawOrder)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2503](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2503)
    - **Регистрация в C++:** `AddUnitIcon` — [rts/Lua/LuaUnsyncedCtrl.cpp:230](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L230)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.AddWorldIcon` {#fn-spring-addworldicon}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.AddWorldIcon(cmdID: integer, posX: number, posY: number, posZ: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `cmdID` | `integer` | да | — |  |
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |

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
Spring.AddWorldIcon(cmdID, posX, posY, posZ)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1079](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1079)
    - **Регистрация в C++:** `AddWorldIcon` — [rts/Lua/LuaUnsyncedCtrl.cpp:176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L176)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.AddWorldText` {#fn-spring-addworldtext}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.AddWorldText(text: string, posX: number, posY: number, posZ: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `text` | `string` | да | — |  |
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |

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
Spring.AddWorldText(text, posX, posY, posZ)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1099](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1099)
    - **Регистрация в C++:** `AddWorldText` — [rts/Lua/LuaUnsyncedCtrl.cpp:177](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L177)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.AddWorldUnit` {#fn-spring-addworldunit}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.AddWorldUnit(unitDefID: UnitDefID, posX: number, posY: number, posZ: number, teamID: TeamID, facing: FacingInteger) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitDefID` | `UnitDefID` | да | — |  |
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |
| `teamID` | `TeamID` | да | — |  |
| `facing` | `FacingInteger` | да | — |  |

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
Spring.AddWorldUnit(unitDefID, posX, posY, posZ, teamID, facing)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1119](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1119)
    - **Регистрация в C++:** `AddWorldUnit` — [rts/Lua/LuaUnsyncedCtrl.cpp:178](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L178)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.AssignMouseCursor` {#fn-spring-assignmousecursor}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Changes/creates the cursor of a single CursorCmd.

`iconFileName` is not the full filename, instead it is like this:

    Wanted filename: Anims/cursorattack_0.bmp
    => iconFileName: cursorattack

#### Сигнатура

```lua
Spring.AssignMouseCursor(cmdName: string, iconFileName: string, overwrite: boolean?, hotSpotTopLeft: boolean?) -> boolean? assigned
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `cmdName` | `string` | да | — |  |
| `iconFileName` | `string` | да | — | The cursor name, without path, frame number or extension. |
| `overwrite` | `boolean?` | нет | `true` | (Default: `true`) |
| `hotSpotTopLeft` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `assigned` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local assigned = Spring.AssignMouseCursor(cmdName, iconFileName, overwrite, hotSpotTopLeft)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3086](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3086)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::AssignMouseCursor` — [rts/Lua/LuaMenu.cpp:199](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L199); `AssignMouseCursor` — [rts/Lua/LuaUnsyncedCtrl.cpp:188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L188)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.ClearWatchDogTimer` {#fn-spring-clearwatchdogtimer}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.ClearWatchDogTimer(threadName: string?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `threadName` | `string?` | нет | — | (Default: main) |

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
Spring.ClearWatchDogTimer(threadName)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5573](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5573)
    - **Регистрация в C++:** `ClearWatchDogTimer` — [rts/Lua/LuaUnsyncedCtrl.cpp:318](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L318)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.CreateDir` {#fn-spring-createdir}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.CreateDir(path: string) -> boolean? dirCreated
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `path` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `dirCreated` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local dirCreated = Spring.CreateDir(path)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2797](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2797)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::CreateDir` — [rts/Lua/LuaIntro.cpp:183](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L183); `LuaUnsyncedCtrl::CreateDir` — [rts/Lua/LuaMenu.cpp:192](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L192); `CreateDir` — [rts/Lua/LuaUnsyncedCtrl.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L247)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.CreateGroundDecal` {#fn-spring-creategrounddecal}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.CreateGroundDecal() -> DecalID? decalID
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `DecalID?` | `decalID` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local decalID = Spring.CreateGroundDecal()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4978](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4978)
    - **Регистрация в C++:** `CreateGroundDecal` — [rts/Lua/LuaUnsyncedCtrl.cpp:326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L326)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.DeselectUnit` {#fn-spring-deselectunit}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.DeselectUnit(unitID: UnitID) -> nil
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
Spring.DeselectUnit(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1551](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1551)
    - **Регистрация в C++:** `DeselectUnit` — [rts/Lua/LuaUnsyncedCtrl.cpp:168](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L168)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.DeselectUnitArray` {#fn-spring-deselectunitarray}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Deselects multiple units.

#### Сигнатура

```lua
Spring.DeselectUnitArray(unitIDs: UnitID[]) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitIDs` | `UnitID[]` | да | — | Table with unit IDs as values. |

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
Spring.DeselectUnitArray(unitIDs)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1593](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1593)
    - **Регистрация в C++:** `DeselectUnitArray` — [rts/Lua/LuaUnsyncedCtrl.cpp:170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L170)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.DeselectUnitMap` {#fn-spring-deselectunitmap}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Deselects multiple units.

#### Сигнатура

```lua
Spring.DeselectUnitMap(unitMap: table<UnitID, any>) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitMap` | `table<UnitID, any>` | да | — | Table with unit IDs as keys. |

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
Spring.DeselectUnitMap(unitMap)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1604](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1604)
    - **Регистрация в C++:** `DeselectUnitMap` — [rts/Lua/LuaUnsyncedCtrl.cpp:169](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L169)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.DestroyGroundDecal` {#fn-spring-destroygrounddecal}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.DestroyGroundDecal(decalID: DecalID) -> boolean delSuccess
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `delSuccess` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local delSuccess = Spring.DestroyGroundDecal(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4994](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4994)
    - **Регистрация в C++:** `DestroyGroundDecal` — [rts/Lua/LuaUnsyncedCtrl.cpp:327](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L327)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.DrawUnitCommands` {#fn-spring-drawunitcommands}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.DrawUnitCommands(unitID: UnitID) -> nil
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
Spring.DrawUnitCommands(unitID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1152)
    - **Регистрация в C++:** `DrawUnitCommands` — [rts/Lua/LuaUnsyncedCtrl.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L180)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.DrawUnitCommands` {#fn-spring-drawunitcommands-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.DrawUnitCommands(unitIDs: UnitID[], tableOrArray?: false|nil) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitIDs` | `UnitID[]` | да | — | Unit ids. |
| `tableOrArray` | `false\|nil` | нет | `false` | Set to `true` if the unit IDs should be read from the keys of `unitIDs`. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.DrawUnitCommands(unitIDs, tableOrArray)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1156](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1156)
    - **Регистрация в C++:** `DrawUnitCommands` — [rts/Lua/LuaUnsyncedCtrl.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L180)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.DrawUnitCommands` {#fn-spring-drawunitcommands-3}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 3**

#### Сигнатура

```lua
Spring.DrawUnitCommands(unitIDs: table<UnitID, any>, tableOrArray?: true) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitIDs` | `table<UnitID, any>` | да | — | Table with unit IDs as keys. |
| `tableOrArray` | `true` | нет | `false` | Set to `false` if the unit IDs should be read from the values of `unitIDs`. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 3:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.DrawUnitCommands(unitIDs, tableOrArray)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1161)
    - **Регистрация в C++:** `DrawUnitCommands` — [rts/Lua/LuaUnsyncedCtrl.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L180)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.Echo` {#fn-spring-echo}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Prints values in the spring chat console. Useful for debugging.

Hint: the default print() writes to STDOUT.

#### Сигнатура

```lua
Spring.Echo(arg: any, ...: any) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `arg` | `any` | да | — |  |
| `...` | `any` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.Echo(arg, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUtils.cpp:1394](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1394)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::Echo` — [rts/Lua/LuaIntro.cpp:160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L160); `LuaUnsyncedCtrl::Echo` — [rts/Lua/LuaMenu.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L171); `Echo` — [rts/Lua/LuaUnsyncedCtrl.cpp:131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L131)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.ExtractModArchiveFile` {#fn-spring-extractmodarchivefile}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.ExtractModArchiveFile(modfile: string) -> boolean extracted
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `modfile` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `extracted` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local extracted = Spring.ExtractModArchiveFile(modfile)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2733](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2733)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::ExtractModArchiveFile` — [rts/Lua/LuaIntro.cpp:177](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L177); `LuaUnsyncedCtrl::ExtractModArchiveFile` — [rts/Lua/LuaMenu.cpp:186](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L186); `ExtractModArchiveFile` — [rts/Lua/LuaUnsyncedCtrl.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L237)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.ForceLayoutUpdate` {#fn-spring-forcelayoutupdate}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.ForceLayoutUpdate() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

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
Spring.ForceLayoutUpdate()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2939](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2939)
    - **Регистрация в C++:** `ForceLayoutUpdate` — [rts/Lua/LuaUnsyncedCtrl.cpp:267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L267)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.ForceTesselationUpdate` {#fn-spring-forcetesselationupdate}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.ForceTesselationUpdate(normal: boolean?, shadow: boolean?) -> boolean updated
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `normal` | `boolean?` | нет | `true` | (Default: `true`) |
| `shadow` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `updated` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local updated = Spring.ForceTesselationUpdate(normal, shadow)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4386)
    - **Регистрация в C++:** `ForceTesselationUpdate` — [rts/Lua/LuaUnsyncedCtrl.cpp:312](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L312)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.FreeUnitIcon` {#fn-spring-freeuniticon}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.FreeUnitIcon(iconName: string) -> boolean? freed
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `iconName` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `freed` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local freed = Spring.FreeUnitIcon(iconName)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2546](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2546)
    - **Регистрация в C++:** `FreeUnitIcon` — [rts/Lua/LuaUnsyncedCtrl.cpp:231](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L231)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GarbageCollectCtrl` {#fn-spring-garbagecollectctrl}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GarbageCollectCtrl(itersPerBatch: integer?, numStepsPerIter: integer?, minStepsPerIter: integer?, maxStepsPerIter: integer?, minLoopRunTime: number?, maxLoopRunTime: number?, baseRunTimeMult: number?, baseMemLoadMult: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `itersPerBatch` | `integer?` | нет | `gcCtrl.itersPerBatch` |  |
| `numStepsPerIter` | `integer?` | нет | `gcCtrl.numStepsPerIter` |  |
| `minStepsPerIter` | `integer?` | нет | `gcCtrl.minStepsPerIter` |  |
| `maxStepsPerIter` | `integer?` | нет | `gcCtrl.maxStepsPerIter` |  |
| `minLoopRunTime` | `number?` | нет | `gcCtrl.minLoopRunTime` |  |
| `maxLoopRunTime` | `number?` | нет | `gcCtrl.maxLoopRunTime` |  |
| `baseRunTimeMult` | `number?` | нет | `gcCtrl.baseRunTimeMult` |  |
| `baseMemLoadMult` | `number?` | нет | `gcCtrl.baseMemLoadMult` |  |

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
Spring.GarbageCollectCtrl(itersPerBatch, numStepsPerIter, minStepsPerIter, maxStepsPerIter, minLoopRunTime, maxLoopRunTime, baseRunTimeMult, baseMemLoadMult)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4473)
    - **Регистрация в C++:** `GarbageCollectCtrl` — [rts/Lua/LuaUnsyncedCtrl.cpp:319](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L319)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GiveOrder` {#fn-spring-giveorder}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Give order to selected units.

#### Сигнатура

```lua
Spring.GiveOrder(cmdID: CMD|integer, params: CreateCommandParams?, options: CreateCommandOptions?, timeout: integer?) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `cmdID` | `CMD\|integer` | да | — | The command ID. |
| `params` | `CreateCommandParams?` | нет | — | Parameters for the given command. |
| `options` | `CreateCommandOptions?` | нет | — |  |
| `timeout` | `integer?` | нет | — | Absolute frame number. The command will be discarded after this frame. Only respected by mobile units. |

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
local result1 = Spring.GiveOrder(cmdID, params, options, timeout)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3569](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3569)
    - **Регистрация в C++:** `GiveOrder` — [rts/Lua/LuaUnsyncedCtrl.cpp:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L250)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.LoadCmdColorsConfig` {#fn-spring-loadcmdcolorsconfig}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.LoadCmdColorsConfig(config: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `config` | `string` | да | — |  |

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
Spring.LoadCmdColorsConfig(config)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2914](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2914)
    - **Регистрация в C++:** `LoadCmdColorsConfig` — [rts/Lua/LuaUnsyncedCtrl.cpp:263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L263)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.LoadCtrlPanelConfig` {#fn-spring-loadctrlpanelconfig}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.LoadCtrlPanelConfig(config: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `config` | `string` | да | — |  |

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
Spring.LoadCtrlPanelConfig(config)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2925](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2925)
    - **Регистрация в C++:** `LoadCtrlPanelConfig` — [rts/Lua/LuaUnsyncedCtrl.cpp:264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L264)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.LoadModelTextures` {#fn-spring-loadmodeltextures}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.LoadModelTextures(modelName: string?) -> boolean? success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `modelName` | `string?` | нет | `""` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `success` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local success = Spring.LoadModelTextures(modelName)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4942](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4942)
    - **Регистрация в C++:** `LoadModelTextures` — [rts/Lua/LuaUnsyncedCtrl.cpp:324](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L324)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.LoadSoundDef` {#fn-spring-loadsounddef}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Loads a SoundDefs file, the format is the same as in `gamedata/sounds.lua`.

#### Сигнатура

```lua
Spring.LoadSoundDef(soundfile: string) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `soundfile` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local success = Spring.LoadSoundDef(soundfile)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:777](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L777)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::LoadSoundDef` — [rts/Lua/LuaIntro.cpp:163](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L163); `LuaUnsyncedCtrl::LoadSoundDef` — [rts/Lua/LuaMenu.cpp:174](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L174); `LoadSoundDef` — [rts/Lua/LuaUnsyncedCtrl.cpp:145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L145)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.Log` {#fn-spring-log}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Logs a message to the logfile/console.

#### Сигнатура

```lua
Spring.Log(section: string, logLevel: (LogLevel|LOG)?, ...: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `section` | `string` | да | — | Sets an arbitrary section. Level filtering can be applied per-section |
| `logLevel` | `(LogLevel\|LOG)?` | нет | — | (Default: `"notice"`) |
| `...` | `string` | нет | — | messages |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Расхождение с doc-аннотацией:** Doc-аннотация считает уровень необязательным (`default = "notice"`), но реализация `LuaUtils.cpp` требует минимум три аргумента `(section, level, message...)`; передавайте уровень явно.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.Log(section, logLevel, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUtils.cpp:1474](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1474)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::Log` — [rts/Lua/LuaIntro.cpp:161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L161); `LuaUnsyncedCtrl::Log` — [rts/Lua/LuaMenu.cpp:172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L172); `Log` — [rts/Lua/LuaUnsyncedCtrl.cpp:132](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L132)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.MarkerAddLine` {#fn-spring-markeraddline}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.MarkerAddLine(x1: number, y1: number, z1: number, x2: number, y2: number, z2: number, localOnly: boolean?, playerId: PlayerID?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x1` | `number` | да | — |  |
| `y1` | `number` | да | — |  |
| `z1` | `number` | да | — |  |
| `x2` | `number` | да | — |  |
| `y2` | `number` | да | — |  |
| `z2` | `number` | да | — |  |
| `localOnly` | `boolean?` | нет | `false` | (Default: `false`) |
| `playerId` | `PlayerID?` | нет | `gu->myPlayerNum` |  |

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
Spring.MarkerAddLine(x1, y1, z1, x2, y2, z2, localOnly, playerId)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4066](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4066)
    - **Регистрация в C++:** `MarkerAddLine` — [rts/Lua/LuaUnsyncedCtrl.cpp:299](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L299)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.MarkerAddPoint` {#fn-spring-markeraddpoint}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.MarkerAddPoint(x: number, y: number, z: number, text: string?, localOnly: boolean?, playerID: PlayerID?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `z` | `number` | да | — |  |
| `text` | `string?` | нет | `""` | (Default: `""`) |
| `localOnly` | `boolean?` | нет | `true` |  |
| `playerID` | `PlayerID?` | нет | `gu->myPlayerNum` | Local labels pretend they are from this player |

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
Spring.MarkerAddPoint(x, y, z, text, localOnly, playerID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4036](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4036)
    - **Регистрация в C++:** `MarkerAddPoint` — [rts/Lua/LuaUnsyncedCtrl.cpp:298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L298)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.MarkerErasePosition` {#fn-spring-markereraseposition}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.MarkerErasePosition(x: number, y: number, z: number, unused: nil, localOnly: boolean?, playerId: PlayerID?, alwaysErase: boolean?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `z` | `number` | да | — |  |
| `unused` | `nil` | да | — | This argument is ignored. |
| `localOnly` | `boolean?` | нет | `false` | (Default: `false`) do not issue a network message, erase only for the current player |
| `playerId` | `PlayerID?` | нет | `gu->myPlayerNum` | when not specified it uses the issuer playerId |
| `alwaysErase` | `boolean?` | нет | `false` | (Default: `false`) erase any marker when `localOnly` and current player is spectating. Allows spectators to erase players markers locally |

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
Spring.MarkerErasePosition(x, y, z, unused, localOnly, playerId, alwaysErase)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4100)
    - **Регистрация в C++:** `MarkerErasePosition` — [rts/Lua/LuaUnsyncedCtrl.cpp:300](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L300)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.PauseDollyCamera` {#fn-spring-pausedollycamera}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Pause Dolly Camera

#### Сигнатура

```lua
Spring.PauseDollyCamera(fraction: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `fraction` | `number?` | нет | `-1` | Fraction of the total runtime to pause at, 0 to 1 inclusive. A null value pauses at current percent |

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
Spring.PauseDollyCamera(fraction)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1349](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1349)
    - **Регистрация в C++:** `PauseDollyCamera` — [rts/Lua/LuaUnsyncedCtrl.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L158)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.PauseSoundStream` {#fn-spring-pausesoundstream}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Pause any SoundStream currently running.

#### Сигнатура

```lua
Spring.PauseSoundStream() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.PauseSoundStream()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:944](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L944)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::PauseSoundStream` — [rts/Lua/LuaIntro.cpp:168](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L168); `LuaUnsyncedCtrl::PauseSoundStream` — [rts/Lua/LuaMenu.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L179); `PauseSoundStream` — [rts/Lua/LuaUnsyncedCtrl.cpp:150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L150)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.Ping` {#fn-spring-ping}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Send a ping request to the server

#### Сигнатура

```lua
Spring.Ping(pingTag: integer?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `pingTag` | `integer?` | нет | `0` |  |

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
Spring.Ping(pingTag)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:476](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L476)
    - **Регистрация в C++:** `Ping` — [rts/Lua/LuaUnsyncedCtrl.cpp:130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L130)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.PlaySoundFile` {#fn-spring-playsoundfile}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.PlaySoundFile(soundfile: string, volume: number?, posx: number?, posy: number?, posz: number?, speedx: number?, speedy: number?, speedz: number?, channel: SoundChannel?) -> boolean playSound
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `soundfile` | `string` | да | — |  |
| `volume` | `number?` | нет | `1.0f` | (Default: 1.0) optional; all following arguments are optional |
| `posx` | `number?` | нет | — | world position X (use with `posy` and `posz`, or omit all three) |
| `posy` | `number?` | нет | — |  |
| `posz` | `number?` | нет | — |  |
| `speedx` | `number?` | нет | — | velocity X (use with `speedy` and `speedz` after position, or omit all three) |
| `speedy` | `number?` | нет | — |  |
| `speedz` | `number?` | нет | — |  |
| `channel` | `SoundChannel?` | нет | — | (Default: `0\|"general"`) optional; parsed from the last argument index after position and speed triples |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `playSound` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local playSound = Spring.PlaySoundFile(soundfile, volume, posx, posy, posz, speedx, speedy, speedz, channel)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:824](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L824)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::PlaySoundFile` — [rts/Lua/LuaIntro.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L164); `LuaUnsyncedCtrl::PlaySoundFile` — [rts/Lua/LuaMenu.cpp:175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L175); `PlaySoundFile` — [rts/Lua/LuaUnsyncedCtrl.cpp:146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L146)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.PlaySoundStream` {#fn-spring-playsoundstream}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Allows to play an Ogg Vorbis (.OGG) and mp3 compressed sound file.

#### Сигнатура

```lua
Spring.PlaySoundStream(oggfile: string, volume: number?, enqueue: boolean?) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `oggfile` | `string` | да | — |  |
| `volume` | `number?` | нет | `1.0f` | (Default: 1.0) |
| `enqueue` | `boolean?` | нет | `false` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local success = Spring.PlaySoundStream(oggfile, volume, enqueue)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:908](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L908)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::PlaySoundStream` — [rts/Lua/LuaIntro.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L166); `LuaUnsyncedCtrl::PlaySoundStream` — [rts/Lua/LuaMenu.cpp:177](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L177); `PlaySoundStream` — [rts/Lua/LuaUnsyncedCtrl.cpp:148](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L148)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.PreloadFeatureDefModel` {#fn-spring-preloadfeaturedefmodel}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.PreloadFeatureDefModel(featureDefID: FeatureDefID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureDefID` | `FeatureDefID` | да | — |  |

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
Spring.PreloadFeatureDefModel(featureDefID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4910](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4910)
    - **Регистрация в C++:** `PreloadFeatureDefModel` — [rts/Lua/LuaUnsyncedCtrl.cpp:322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L322)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.PreloadSoundItem` {#fn-spring-preloadsounditem}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.PreloadSoundItem(name: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |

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
Spring.PreloadSoundItem(name)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4926](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4926)
    - **Регистрация в C++:** `PreloadSoundItem` — [rts/Lua/LuaUnsyncedCtrl.cpp:323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L323)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.PreloadUnitDefModel` {#fn-spring-preloadunitdefmodel}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.PreloadUnitDefModel(unitDefID: UnitDefID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitDefID` | `UnitDefID` | да | — |  |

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
Spring.PreloadUnitDefModel(unitDefID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4891](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4891)
    - **Регистрация в C++:** `PreloadUnitDefModel` — [rts/Lua/LuaUnsyncedCtrl.cpp:321](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L321)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.Quit` {#fn-spring-quit}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Closes the application

#### Сигнатура

```lua
Spring.Quit() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.Quit()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3460](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3460)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::Quit` — [rts/Lua/LuaMenu.cpp:209](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L209); `Quit` — [rts/Lua/LuaUnsyncedCtrl.cpp:283](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L283)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.Reload` {#fn-spring-reload}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.Reload(startScript: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `startScript` | `string` | да | — | the CONTENT of the script.txt spring should use to start. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.Reload(startScript)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5477](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5477)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::Reload` — [rts/Lua/LuaMenu.cpp:208](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L208); `Reload` — [rts/Lua/LuaUnsyncedCtrl.cpp:280](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L280)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.ReplaceMouseCursor` {#fn-spring-replacemousecursor}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Mass replace all occurrences of the cursor in all CursorCmds.

#### Сигнатура

```lua
Spring.ReplaceMouseCursor(oldFileName: string, newFileName: string, hotSpotTopLeft: boolean?) -> boolean? assigned
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `oldFileName` | `string` | да | — |  |
| `newFileName` | `string` | да | — |  |
| `hotSpotTopLeft` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `assigned` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local assigned = Spring.ReplaceMouseCursor(oldFileName, newFileName, hotSpotTopLeft)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3116](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3116)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::ReplaceMouseCursor` — [rts/Lua/LuaMenu.cpp:200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L200); `ReplaceMouseCursor` — [rts/Lua/LuaUnsyncedCtrl.cpp:189](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L189)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.RequestStartPosition` {#fn-spring-requeststartposition}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.RequestStartPosition(x: number, y: number, z: number, ready??: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `z` | `number` | да | — |  |
| `ready?` | `boolean` | нет | `playerHandler.Player(gu->myPlayerNum)->IsReadyToStart()` |  |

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
Spring.RequestStartPosition(x, y, z, ready)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:744](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L744)
    - **Регистрация в C++:** `RequestStartPosition` — [rts/Lua/LuaUnsyncedCtrl.cpp:350](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L350)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.Restart` {#fn-spring-restart}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.Restart(commandline_args: string, startScript: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `commandline_args` | `string` | да | — | commandline arguments passed to spring executable. |
| `startScript` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.Restart(commandline_args, startScript)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5487](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5487)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::Restart` — [rts/Lua/LuaMenu.cpp:207](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L207); `Restart` — [rts/Lua/LuaUnsyncedCtrl.cpp:281](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L281)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.ResumeDollyCamera` {#fn-spring-resumedollycamera}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Resume Dolly Camera

#### Сигнатура

```lua
Spring.ResumeDollyCamera() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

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
Spring.ResumeDollyCamera()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1364](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1364)
    - **Регистрация в C++:** `ResumeDollyCamera` — [rts/Lua/LuaUnsyncedCtrl.cpp:159](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L159)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.RunDollyCamera` {#fn-spring-rundollycamera}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Runs Dolly Camera

#### Сигнатура

```lua
Spring.RunDollyCamera(runtime: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `runtime` | `number` | да | — | Runtime in milliseconds. |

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
Spring.RunDollyCamera(runtime)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1334](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1334)
    - **Регистрация в C++:** `RunDollyCamera` — [rts/Lua/LuaUnsyncedCtrl.cpp:157](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L157)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SDLSetTextInputRect` {#fn-spring-sdlsettextinputrect}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SDLSetTextInputRect(x: integer, y: integer, width: integer, height: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `integer` | да | — |  |
| `y` | `integer` | да | — |  |
| `width` | `integer` | да | — |  |
| `height` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.SDLSetTextInputRect(x, y, width, height)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5366)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SDLSetTextInputRect` — [rts/Lua/LuaMenu.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L212); `SDLSetTextInputRect` — [rts/Lua/LuaUnsyncedCtrl.cpp:341](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L341)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SDLStartTextInput` {#fn-spring-sdlstarttextinput}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SDLStartTextInput() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.SDLStartTextInput()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5386)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SDLStartTextInput` — [rts/Lua/LuaMenu.cpp:213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L213); `SDLStartTextInput` — [rts/Lua/LuaUnsyncedCtrl.cpp:342](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L342)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SDLStopTextInput` {#fn-spring-sdlstoptextinput}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SDLStopTextInput() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.SDLStopTextInput()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5397)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SDLStopTextInput` — [rts/Lua/LuaMenu.cpp:214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L214); `SDLStopTextInput` — [rts/Lua/LuaUnsyncedCtrl.cpp:343](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L343)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SelectUnit` {#fn-spring-selectunit}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Selects a single unit

#### Сигнатура

```lua
Spring.SelectUnit(unitID: UnitID?, append: boolean?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID?` | нет | — |  |
| `append` | `boolean?` | нет | `false` | (Default: `false`) Append to current selection. |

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
Spring.SelectUnit(unitID, append)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1527](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1527)
    - **Регистрация в C++:** `SelectUnit` — [rts/Lua/LuaUnsyncedCtrl.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L171)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SelectUnitArray` {#fn-spring-selectunitarray}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Selects multiple units, or appends to selection. Accepts a table with unitIDs as values

#### Сигнатура

```lua
Spring.SelectUnitArray(unitIDs: UnitID[], append: boolean?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitIDs` | `UnitID[]` | да | — | Table with unit IDs as values. |
| `append` | `boolean?` | нет | — | (Default: `false`) append to current selection |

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
Spring.SelectUnitArray(unitIDs, append)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1615](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1615)
    - **Регистрация в C++:** `SelectUnitArray` — [rts/Lua/LuaUnsyncedCtrl.cpp:173](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L173)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SelectUnitMap` {#fn-spring-selectunitmap}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Selects multiple units, or appends to selection. Accepts a table with unitIDs as keys

#### Сигнатура

```lua
Spring.SelectUnitMap(unitMap: table<UnitID, any>, append: boolean?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitMap` | `table<UnitID, any>` | да | — | Table with unit IDs as keys. |
| `append` | `boolean?` | нет | — | (Default: `false`) append to current selection |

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
Spring.SelectUnitMap(unitMap, append)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1627](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1627)
    - **Регистрация в C++:** `SelectUnitMap` — [rts/Lua/LuaUnsyncedCtrl.cpp:172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L172)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SendAllyChat` {#fn-spring-sendallychat}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Sends a chat message to the sender's ally team (if a spectator, to other spectators).

#### Сигнатура

```lua
Spring.SendAllyChat(message: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `message` | `string` | да | — |  |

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
Spring.SendAllyChat(message)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:608](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L608)
    - **Регистрация в C++:** `SendAllyChat` — [rts/Lua/LuaUnsyncedCtrl.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L141)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SendCommands` {#fn-spring-sendcommands}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SendCommands(commands: string[]) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `commands` | `string[]` | да | — |  |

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
Spring.SendCommands(commands)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:508](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L508)
    - **Регистрация в C++:** `SendCommands` — [rts/Lua/LuaUnsyncedCtrl.cpp:249](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L249)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SendCommands` {#fn-spring-sendcommands-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.SendCommands(command: string, ...: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `command` | `string` | да | — |  |
| `...` | `string` | нет | — | additional commands |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.SendCommands(command, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:513](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L513)
    - **Регистрация в C++:** `SendCommands` — [rts/Lua/LuaUnsyncedCtrl.cpp:249](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L249)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SendLuaGaiaMsg` {#fn-spring-sendluagaiamsg}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SendLuaGaiaMsg(message: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `message` | `string` | да | — |  |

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
Spring.SendLuaGaiaMsg(message)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3859](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3859)
    - **Регистрация в C++:** `SendLuaGaiaMsg` — [rts/Lua/LuaUnsyncedCtrl.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L259)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
