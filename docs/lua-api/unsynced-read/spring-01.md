<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Unsynced Read API — ClearFeaturesPreviousDrawFlag — GetGroundDecalTexture

Функции чтения несинхронизированного/клиентского состояния.

Страниц в группе: 3; функций на странице: 65.

Другие страницы группы: [GetGroundDecalTextureParams — GetReplayRecordingFilePath](spring-02.md) · [GetScanSymbol — WorldToScreenCoords](spring-03.md)

---

### `Spring.ClearFeaturesPreviousDrawFlag` {#fn-spring-clearfeaturespreviousdrawflag}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.ClearFeaturesPreviousDrawFlag() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.ClearFeaturesPreviousDrawFlag()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2582](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2582)
    - **Регистрация в C++:** `ClearFeaturesPreviousDrawFlag` — [rts/Lua/LuaUnsyncedRead.cpp:185](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L185)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.ClearUnitsPreviousDrawFlag` {#fn-spring-clearunitspreviousdrawflag}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.ClearUnitsPreviousDrawFlag() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.ClearUnitsPreviousDrawFlag()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2572](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2572)
    - **Регистрация в C++:** `ClearUnitsPreviousDrawFlag` — [rts/Lua/LuaUnsyncedRead.cpp:184](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L184)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.DiffTimers` {#fn-spring-difftimers}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.DiffTimers(endTimer: integer, startTimer: integer, returnMs: boolean?, fromMicroSecs: boolean?) -> number timeAmount
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `endTimer` | `integer` | да | — |  |
| `startTimer` | `integer` | да | — |  |
| `returnMs` | `boolean?` | нет | `false` | (Default: `false`) whether to return `timeAmount` in milliseconds as opposed to seconds |
| `fromMicroSecs` | `boolean?` | нет | `false` | (Default: `false`) whether timers are in microseconds instead of milliseconds |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `timeAmount` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local timeAmount = Spring.DiffTimers(endTimer, startTimer, returnMs, fromMicroSecs)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:875](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L875)
    - **Регистрация в C++:** `LuaUnsyncedRead::DiffTimers` — [rts/Lua/LuaIntro.cpp:220](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L220); `LuaUnsyncedRead::DiffTimers` — [rts/Lua/LuaMenu.cpp:245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L245); `DiffTimers` — [rts/Lua/LuaUnsyncedRead.cpp:243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L243)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetActionHotKeys` {#fn-spring-getactionhotkeys}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetActionHotKeys(actionName: string) -> string[]? hotkeys
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `actionName` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string[]?` | `hotkeys` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local hotkeys = Spring.GetActionHotKeys(actionName)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4569](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4569)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetActionHotKeys` — [rts/Lua/LuaIntro.cpp:239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L239); `LuaUnsyncedRead::GetActionHotKeys` — [rts/Lua/LuaMenu.cpp:265](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L265); `GetActionHotKeys` — [rts/Lua/LuaUnsyncedRead.cpp:283](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L283)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetActiveCmdDesc` {#fn-spring-getactivecmddesc}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetActiveCmdDesc(cmdIndex: integer) -> CommandDescription?
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `cmdIndex` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `CommandDescription?` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetActiveCmdDesc(cmdIndex)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3954](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3954)
    - **Регистрация в C++:** `GetActiveCmdDesc` — [rts/Lua/LuaUnsyncedRead.cpp:258](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L258)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetActiveCmdDescs` {#fn-spring-getactivecmddescs}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetActiveCmdDescs() -> CommandDescription[] cmdDescs
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `CommandDescription[]` | `cmdDescs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local cmdDescs = Spring.GetActiveCmdDescs()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3925](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3925)
    - **Регистрация в C++:** `GetActiveCmdDescs` — [rts/Lua/LuaUnsyncedRead.cpp:257](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L257)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetActiveCommand` {#fn-spring-getactivecommand}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetActiveCommand() -> integer? cmdIndex, integer? cmdID, integer? cmdType, string? cmdName
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `cmdIndex` |  |
| `integer?` | `cmdID` |  |
| `integer?` | `cmdType` |  |
| `string?` | `cmdName` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local cmdIndex, cmdID, cmdType, cmdName = Spring.GetActiveCommand()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3867](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3867)
    - **Регистрация в C++:** `GetActiveCommand` — [rts/Lua/LuaUnsyncedRead.cpp:255](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L255)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetActivePage` {#fn-spring-getactivepage}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetActivePage() -> integer activePage, integer maxPage
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `activePage` |  |
| `integer` | `maxPage` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local activePage, maxPage = Spring.GetActivePage()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4064](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4064)
    - **Регистрация в C++:** `GetActivePage` — [rts/Lua/LuaUnsyncedRead.cpp:263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L263)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetAllGroundDecals` {#fn-spring-getallgrounddecals}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetAllGroundDecals() -> DecalID[] decalIDs
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `DecalID[]` | `decalIDs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local decalIDs = Spring.GetAllGroundDecals()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5069](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5069)
    - **Регистрация в C++:** `GetAllGroundDecals` — [rts/Lua/LuaUnsyncedRead.cpp:310](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L310)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetAllIconDataArray` {#fn-spring-getallicondataarray}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get icon data

#### Сигнатура

```lua
Spring.GetAllIconDataArray(fullData: boolean?) -> IconData[] iconDataList
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `fullData` | `boolean?` | нет | `false` | (Default: false) Whether additional information about each icon is returned, otherwise only `name` and `atlasTexCoords` are returned |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `IconData[]` | `iconDataList` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local iconDataList = Spring.GetAllIconDataArray(fullData)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`Spring.GetUnitIconData`, `Spring.GetIconData`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1679](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1679)
    - **Регистрация в C++:** `GetAllIconDataArray` — [rts/Lua/LuaUnsyncedRead.cpp:332](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L332)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetBoxSelectionByEngine` {#fn-spring-getboxselectionbyengine}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get if selection box is handled by engine.

#### Сигнатура

```lua
Spring.GetBoxSelectionByEngine() -> boolean isHandledByEngine
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `isHandledByEngine` | `true` if the engine will select units inside selection box on release, otherwise `false`. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local isHandledByEngine = Spring.GetBoxSelectionByEngine()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`Spring.GetSelectionBox`, `Spring.SetBoxSelectionByEngine`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2844](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2844)
    - **Регистрация в C++:** `GetBoxSelectionByEngine` — [rts/Lua/LuaUnsyncedRead.cpp:211](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L211)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetBuildFacing` {#fn-spring-getbuildfacing}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetBuildFacing() -> FacingInteger buildFacing
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `FacingInteger` | `buildFacing` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local buildFacing = Spring.GetBuildFacing()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4017](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4017)
    - **Регистрация в C++:** `GetBuildFacing` — [rts/Lua/LuaUnsyncedRead.cpp:260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L260)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetBuildSpacing` {#fn-spring-getbuildspacing}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetBuildSpacing() -> integer buildSpacing
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `buildSpacing` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local buildSpacing = Spring.GetBuildSpacing()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4032](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4032)
    - **Регистрация в C++:** `GetBuildSpacing` — [rts/Lua/LuaUnsyncedRead.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L261)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetCameraDirection` {#fn-spring-getcameradirection}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetCameraDirection() -> number dirX, number dirY, number dirZ
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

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
local dirX, dirY, dirZ = Spring.GetCameraDirection()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3259)
    - **Регистрация в C++:** `GetCameraDirection` — [rts/Lua/LuaUnsyncedRead.cpp:229](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L229)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetCameraFOV` {#fn-spring-getcamerafov}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetCameraFOV() -> number vFOV, number hFOV
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `vFOV` |  |
| `number` | `hFOV` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local vFOV, hFOV = Spring.GetCameraFOV()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3288](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3288)
    - **Регистрация в C++:** `GetCameraFOV` — [rts/Lua/LuaUnsyncedRead.cpp:231](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L231)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetCameraNames` {#fn-spring-getcameranames}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get available cameras.

#### Сигнатура

```lua
Spring.GetCameraNames() -> table<string, integer> indexByName
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `table<string, integer>` | `indexByName` | Table where where keys are names and values are indices. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local indexByName = Spring.GetCameraNames()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3148](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3148)
    - **Регистрация в C++:** `GetCameraNames` — [rts/Lua/LuaUnsyncedRead.cpp:226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L226)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetCameraPosition` {#fn-spring-getcameraposition}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetCameraPosition() -> number posX, number posY, number posZ
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `posX` |  |
| `number` | `posY` |  |
| `number` | `posZ` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local posX, posY, posZ = Spring.GetCameraPosition()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3245)
    - **Регистрация в C++:** `GetCameraPosition` — [rts/Lua/LuaUnsyncedRead.cpp:228](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L228)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetCameraRotation` {#fn-spring-getcamerarotation}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get camera rotation in radians.

#### Сигнатура

```lua
Spring.GetCameraRotation() -> number rotX, number rotY, number rotZ
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `rotX` | Rotation around X axis in radians. |
| `number` | `rotY` | Rotation around Y axis in radians. |
| `number` | `rotZ` | Rotation around Z axis in radians. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local rotX, rotY, rotZ = Spring.GetCameraRotation()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3273](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3273)
    - **Регистрация в C++:** `GetCameraRotation` — [rts/Lua/LuaUnsyncedRead.cpp:230](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L230)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetCameraState` {#fn-spring-getcamerastate}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetCameraState(useTable?: false) -> CameraName name, any ...
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `useTable` | `false` | нет | `true` |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `CameraName` | `name` |  |
| `any` | `...` | depends on the current controller mode. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local name, result2 = Spring.GetCameraState(useTable)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3169](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3169)
    - **Регистрация в C++:** `GetCameraState` — [rts/Lua/LuaUnsyncedRead.cpp:227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L227)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetCameraState` {#fn-spring-getcamerastate-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.GetCameraState(useTable: true?) -> CameraState cameraState
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `useTable` | `true?` | нет | `true` | (Default: `true`) Return a table instead of multiple values. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `CameraState` | `cameraState` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local cameraState = Spring.GetCameraState(useTable)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3175)
    - **Регистрация в C++:** `GetCameraState` — [rts/Lua/LuaUnsyncedRead.cpp:227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L227)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetCameraVectors` {#fn-spring-getcameravectors}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetCameraVectors() -> CameraVectors
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `CameraVectors` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetCameraVectors()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3312](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3312)
    - **Регистрация в C++:** `GetCameraVectors` — [rts/Lua/LuaUnsyncedRead.cpp:232](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L232)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetClipboard` {#fn-spring-getclipboard}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetClipboard() -> string text
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `text` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local text = Spring.GetClipboard()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4207](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4207)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetClipboard` — [rts/Lua/LuaMenu.cpp:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L250); `GetClipboard` — [rts/Lua/LuaUnsyncedRead.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L277)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetCmdDescIndex` {#fn-spring-getcmddescindex}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetCmdDescIndex(cmdID: integer) -> integer? cmdDescIndex
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `cmdID` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `cmdDescIndex` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local cmdDescIndex = Spring.GetCmdDescIndex(cmdID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3978](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3978)
    - **Регистрация в C++:** `GetCmdDescIndex` — [rts/Lua/LuaUnsyncedRead.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L259)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetConfigFloat` {#fn-spring-getconfigfloat}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetConfigFloat(name: string, default?: number) -> number
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |
| `default` | `number` | нет | `0.0f` | Default value if `name` is not found |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetConfigFloat(name, default)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4997](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4997)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetConfigFloat` — [rts/Lua/LuaIntro.cpp:244](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L244); `LuaUnsyncedRead::GetConfigFloat` — [rts/Lua/LuaMenu.cpp:275](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L275); `GetConfigFloat` — [rts/Lua/LuaUnsyncedRead.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L306)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetConfigInt` {#fn-spring-getconfigint}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetConfigInt(name: string, default?: integer) -> integer
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |
| `default` | `integer` | нет | `0` | Default value if `name` is not found |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetConfigInt(name, default)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4975](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4975)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetConfigInt` — [rts/Lua/LuaIntro.cpp:243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L243); `LuaUnsyncedRead::GetConfigInt` — [rts/Lua/LuaMenu.cpp:274](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L274); `GetConfigInt` — [rts/Lua/LuaUnsyncedRead.cpp:305](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L305)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetConfigParams` {#fn-spring-getconfigparams}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetConfigParams() -> Configuration[]
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `Configuration[]` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetConfigParams()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4901](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4901)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetConfigParams` — [rts/Lua/LuaMenu.cpp:268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L268); `GetConfigParams` — [rts/Lua/LuaUnsyncedRead.cpp:304](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L304)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetConfigString` {#fn-spring-getconfigstring}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetConfigString(name: string, default?: string) -> string
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `name` | `string` | да | — |  |
| `default` | `string` | нет | `""` | Default value if `name` is not found |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetConfigString(name, default)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5019](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5019)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetConfigString` — [rts/Lua/LuaIntro.cpp:245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L245); `LuaUnsyncedRead::GetConfigString` — [rts/Lua/LuaMenu.cpp:276](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L276); `GetConfigString` — [rts/Lua/LuaUnsyncedRead.cpp:307](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L307)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetConsoleBuffer` {#fn-spring-getconsolebuffer}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetConsoleBuffer(maxLines: integer) -> { text: string, priority: integer }[] buffer
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `maxLines` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `{ text: string, priority: integer }[]` | `buffer` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local buffer = Spring.GetConsoleBuffer(maxLines)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4264)
    - **Регистрация в C++:** `GetConsoleBuffer` — [rts/Lua/LuaUnsyncedRead.cpp:286](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L286)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetCurrentTooltip` {#fn-spring-getcurrenttooltip}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetCurrentTooltip() -> string tooltip
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `tooltip` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local tooltip = Spring.GetCurrentTooltip()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4300](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4300)
    - **Регистрация в C++:** `GetCurrentTooltip` — [rts/Lua/LuaUnsyncedRead.cpp:287](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L287)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetCustomPaletteColor` {#fn-spring-getcustompalettecolor}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetCustomPaletteColor(index: integer) -> number? r, number? g, number? b
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `index` | `integer` | да | — | 0-based index into custom palette |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `r` | factor from 0 to 1 |
| `number?` | `g` | factor from 0 to 1 |
| `number?` | `b` | factor from 0 to 1 |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local r, g, b = Spring.GetCustomPaletteColor(index)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3597](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3597)
    - **Регистрация в C++:** `GetCustomPaletteColor` — [rts/Lua/LuaUnsyncedRead.cpp:193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L193)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetDefaultCommand` {#fn-spring-getdefaultcommand}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetDefaultCommand() -> integer? cmdIndex, integer? cmdID, integer? cmdType, string? cmdName
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `cmdIndex` |  |
| `integer?` | `cmdID` |  |
| `integer?` | `cmdType` |  |
| `string?` | `cmdName` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local cmdIndex, cmdID, cmdType, cmdName = Spring.GetDefaultCommand()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3896](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3896)
    - **Регистрация в C++:** `GetDefaultCommand` — [rts/Lua/LuaUnsyncedRead.cpp:256](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L256)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetDisplayTiming` {#fn-spring-getdisplaytiming}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get what the presented frame time is computed from

#### Сигнатура

```lua
Spring.GetDisplayTiming() -> number displayPeriod, integer swapInterval, boolean fastSync
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `displayPeriod` | seconds between refreshes of the display the window is on, 0 when unknown |
| `integer` | `swapInterval` | the swap interval in effect: 0 off, N standard, -N adaptive (the `VSync` config value is only the one asked for) |
| `boolean` | `fastSync` | vsync is on but frames outpace the display refresh, so the presented frame time is the raw frame time |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local displayPeriod, swapInterval, fastSync = Spring.GetDisplayTiming()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:858](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L858)
    - **Регистрация в C++:** `GetDisplayTiming` — [rts/Lua/LuaUnsyncedRead.cpp:242](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L242)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetDrawFrame` {#fn-spring-getdrawframe}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetDrawFrame() -> integer low_16bit, integer high_16bit
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `low_16bit` |  |
| `integer` | `high_16bit` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local low_16bit, high_16bit = Spring.GetDrawFrame()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1237)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetDrawFrame` — [rts/Lua/LuaMenu.cpp:233](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L233); `GetDrawFrame` — [rts/Lua/LuaUnsyncedRead.cpp:123](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L123)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetDrawSeconds` {#fn-spring-getdrawseconds}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetDrawSeconds() -> integer time
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `time` | Time in seconds. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local time = Spring.GetDrawSeconds()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3661](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3661)
    - **Регистрация в C++:** `GetDrawSeconds` — [rts/Lua/LuaUnsyncedRead.cpp:245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L245)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetDrawSelectionInfo` {#fn-spring-getdrawselectioninfo}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetDrawSelectionInfo() -> boolean
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetDrawSelectionInfo()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1193)
    - **Регистрация в C++:** `GetDrawSelectionInfo` — [rts/Lua/LuaUnsyncedRead.cpp:302](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L302)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetDualViewGeometry` {#fn-spring-getdualviewgeometry}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get dual view geometry (minimap when enabled)

#### Сигнатура

```lua
Spring.GetDualViewGeometry() -> integer dualViewSizeX, integer dualViewSizeY, integer dualViewPosX, integer dualViewPosY
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `dualViewSizeX` | in px |
| `integer` | `dualViewSizeY` | in px |
| `integer` | `dualViewPosX` | offset from leftmost screen left border in px |
| `integer` | `dualViewPosY` | offset from bottommost screen bottom border in px |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local dualViewSizeX, dualViewSizeY, dualViewPosX, dualViewPosY = Spring.GetDualViewGeometry()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:965](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L965)
    - **Регистрация в C++:** `GetDualViewGeometry` — [rts/Lua/LuaUnsyncedRead.cpp:133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L133)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFeatureAlwaysUpdateMatrix` {#fn-spring-getfeaturealwaysupdatematrix}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetFeatureAlwaysUpdateMatrix(featureID: FeatureID) -> boolean? alwaysUpdateMatrix
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `alwaysUpdateMatrix` | `nil` when featureID cannot be parsed |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local alwaysUpdateMatrix = Spring.GetFeatureAlwaysUpdateMatrix(featureID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1767](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1767)
    - **Регистрация в C++:** `GetFeatureAlwaysUpdateMatrix` — [rts/Lua/LuaUnsyncedRead.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L166)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFeatureDrawFlag` {#fn-spring-getfeaturedrawflag}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetFeatureDrawFlag(featureID: FeatureID) -> number? drawFlag
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `drawFlag` | `nil` when featureID cannot be parsed |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local drawFlag = Spring.GetFeatureDrawFlag(featureID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1784](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1784)
    - **Регистрация в C++:** `GetFeatureDrawFlag` — [rts/Lua/LuaUnsyncedRead.cpp:167](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L167)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFeatureEngineDrawMask` {#fn-spring-getfeatureenginedrawmask}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetFeatureEngineDrawMask(featureID: FeatureID) -> boolean? drawMask
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `drawMask` | `nil` when featureID cannot be parsed |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local drawMask = Spring.GetFeatureEngineDrawMask(featureID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1756](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1756)
    - **Регистрация в C++:** `GetFeatureEngineDrawMask` — [rts/Lua/LuaUnsyncedRead.cpp:165](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L165)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFeatureLuaDraw` {#fn-spring-getfeatureluadraw}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetFeatureLuaDraw(featureID: FeatureID) -> boolean? luaDraw
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `luaDraw` | `nil` when featureID cannot be parsed |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local luaDraw = Spring.GetFeatureLuaDraw(featureID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1734](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1734)
    - **Регистрация в C++:** `GetFeatureLuaDraw` — [rts/Lua/LuaUnsyncedRead.cpp:163](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L163)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFeatureNoDraw` {#fn-spring-getfeaturenodraw}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetFeatureNoDraw(featureID: FeatureID) -> boolean? noDraw
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `noDraw` | `nil` when featureID cannot be parsed |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local noDraw = Spring.GetFeatureNoDraw(featureID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1745](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1745)
    - **Регистрация в C++:** `GetFeatureNoDraw` — [rts/Lua/LuaUnsyncedRead.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L164)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFeaturePaletteIndex` {#fn-spring-getfeaturepaletteindex}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns the custom palette index for a feature, or nil if using team color.

#### Сигнатура

```lua
Spring.GetFeaturePaletteIndex(featureID: FeatureID) -> integer? customIndex
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `customIndex` | [0..MAX_CUSTOM_COLORS) if feature uses a custom color, nil if using team color |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local customIndex = Spring.GetFeaturePaletteIndex(featureID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3639](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3639)
    - **Регистрация в C++:** `GetFeaturePaletteIndex` — [rts/Lua/LuaUnsyncedRead.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L195)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFeatureSelectionVolumeData` {#fn-spring-getfeatureselectionvolumedata}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetFeatureSelectionVolumeData(featureID: FeatureID) -> number? scaleX, number scaleY, number scaleZ, number offsetX, number offsetY, number offsetZ, integer volumeType, integer useContHitTest, integer getPrimaryAxis, boolean ignoreHits
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `scaleX` | nil when featureID cannot be parsed |
| `number` | `scaleY` |  |
| `number` | `scaleZ` |  |
| `number` | `offsetX` |  |
| `number` | `offsetY` |  |
| `number` | `offsetZ` |  |
| `integer` | `volumeType` |  |
| `integer` | `useContHitTest` |  |
| `integer` | `getPrimaryAxis` |  |
| `boolean` | `ignoreHits` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local scaleX, scaleY, scaleZ, offsetX, offsetY, offsetZ, volumeType, useContHitTest, getPrimaryAxis, ignoreHits = Spring.GetFeatureSelectionVolumeData(featureID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1801](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1801)
    - **Регистрация в C++:** `GetFeatureSelectionVolumeData` — [rts/Lua/LuaUnsyncedRead.cpp:168](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L168)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFeaturesInScreenRectangle` {#fn-spring-getfeaturesinscreenrectangle}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get features inside a rectangle area on the map

#### Сигнатура

```lua
Spring.GetFeaturesInScreenRectangle(left: number, top: number, right: number, bottom: number) -> FeatureID[]? featureIDs
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `left` | `number` | да | — |  |
| `top` | `number` | да | — |  |
| `right` | `number` | да | — |  |
| `bottom` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID[]?` | `featureIDs` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local featureIDs = Spring.GetFeaturesInScreenRectangle(left, top, right, bottom)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2677](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2677)
    - **Регистрация в C++:** `GetFeaturesInScreenRectangle` — [rts/Lua/LuaUnsyncedRead.cpp:188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L188)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFeatureTransformMatrix` {#fn-spring-getfeaturetransformmatrix}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetFeatureTransformMatrix(featureID: FeatureID) -> nil #
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `nil` | `#` | when featureID cannot be parsed |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = Spring.GetFeatureTransformMatrix(featureID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1880](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1880)
    - **Регистрация в C++:** `GetFeatureTransformMatrix` — [rts/Lua/LuaUnsyncedRead.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L171)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFeatureTransformMatrix` {#fn-spring-getfeaturetransformmatrix-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.GetFeatureTransformMatrix(featureID: FeatureID) -> number m11, number m12, number m13, number m14, number m21, number m22, number m23, number m24, number m31, number m32, number m33, number m34, number m41, number m42, number m43, number m44
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `m11` |  |
| `number` | `m12` |  |
| `number` | `m13` |  |
| `number` | `m14` |  |
| `number` | `m21` |  |
| `number` | `m22` |  |
| `number` | `m23` |  |
| `number` | `m24` |  |
| `number` | `m31` |  |
| `number` | `m32` |  |
| `number` | `m33` |  |
| `number` | `m34` |  |
| `number` | `m41` |  |
| `number` | `m42` |  |
| `number` | `m43` |  |
| `number` | `m44` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local m11, m12, m13, m14, m21, m22, m23, m24, m31, m32, m33, m34, m41, m42, m43, m44 = Spring.GetFeatureTransformMatrix(featureID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1886](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1886)
    - **Регистрация в C++:** `GetFeatureTransformMatrix` — [rts/Lua/LuaUnsyncedRead.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L171)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFPS` {#fn-spring-getfps}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetFPS() -> integer fps
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `fps` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local fps = Spring.GetFPS()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3811](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3811)
    - **Регистрация в C++:** `GetFPS` — [rts/Lua/LuaUnsyncedRead.cpp:251](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L251)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFrameTimeOffset` {#fn-spring-getframetimeoffset}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetFrameTimeOffset() -> number? offset
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `offset` | of the current draw frame from the last sim frame, expressed in fractions of a frame |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local offset = Spring.GetFrameTimeOffset()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1252](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1252)
    - **Регистрация в C++:** `GetFrameTimeOffset` — [rts/Lua/LuaUnsyncedRead.cpp:124](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L124)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetFrameTimer` {#fn-spring-getframetimer}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Get a timer for the start of the frame

#### Сигнатура

```lua
Spring.GetFrameTimer(lastFrameTime: boolean?, micros: boolean?) -> integer
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `lastFrameTime` | `boolean?` | нет | `false` | (Default: `false`) whether to use last frame time instead of last frame start |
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
local result1 = Spring.GetFrameTimer(lastFrameTime, micros)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:803](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L803)
    - **Регистрация в C++:** `GetFrameTimer` — [rts/Lua/LuaUnsyncedRead.cpp:239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L239)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGameName` {#fn-spring-getgamename}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGameName() -> string name
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `name` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaMenu, LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local name = Spring.GetGameName()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:529](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L529)
    - **Регистрация в C++:** `LuaUnsyncedRead::GetGameName` — [rts/Lua/LuaMenu.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L270); `GetGameName` — [rts/Lua/LuaUnsyncedRead.cpp:112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L112)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGameSecondsInterpolated` {#fn-spring-getgamesecondsinterpolated}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Gets game time for drawing purposes

#### Сигнатура

```lua
Spring.GetGameSecondsInterpolated() -> number time
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `time` | in seconds |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local time = Spring.GetGameSecondsInterpolated()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1270)
    - **Регистрация в C++:** `GetGameSecondsInterpolated` — [rts/Lua/LuaUnsyncedRead.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L125)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGameSpeed` {#fn-spring-getgamespeed}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGameSpeed() -> number wantedSpeedFactor, number speedFactor, boolean paused
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `wantedSpeedFactor` |  |
| `number` | `speedFactor` |  |
| `boolean` | `paused` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local wantedSpeedFactor, speedFactor, paused = Spring.GetGameSpeed()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3825](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3825)
    - **Регистрация в C++:** `GetGameSpeed` — [rts/Lua/LuaUnsyncedRead.cpp:252](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L252)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGameState` {#fn-spring-getgamestate}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGameState(maxLatency: number?) -> boolean doneLoading, boolean isSavedGame, boolean isClientPaused, boolean isSimLagging
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `maxLatency` | `number?` | нет | `500.0f` | (Default: `500`) used for `isSimLagging` return parameter |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `doneLoading` |  |
| `boolean` | `isSavedGame` |  |
| `boolean` | `isClientPaused` |  |
| `boolean` | `isSimLagging` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local doneLoading, isSavedGame, isClientPaused, isSimLagging = Spring.GetGameState(maxLatency)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3840](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3840)
    - **Регистрация в C++:** `GetGameState` — [rts/Lua/LuaUnsyncedRead.cpp:253](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L253)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGatherMode` {#fn-spring-getgathermode}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGatherMode() -> integer gatherMode
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `gatherMode` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local gatherMode = Spring.GetGatherMode()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4047](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4047)
    - **Регистрация в C++:** `GetGatherMode` — [rts/Lua/LuaUnsyncedRead.cpp:262](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L262)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalAlpha` {#fn-spring-getgrounddecalalpha}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalAlpha(decalID: DecalID) -> number? alpha, number alphaFalloff
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `alpha` | Between 0 and 1 |
| `number` | `alphaFalloff` | Between 0 and 1, per second |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local alpha, alphaFalloff = Spring.GetGroundDecalAlpha(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5264)
    - **Регистрация в C++:** `GetGroundDecalAlpha` — [rts/Lua/LuaUnsyncedRead.cpp:318](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L318)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalCreationFrame` {#fn-spring-getgrounddecalcreationframe}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalCreationFrame(decalID: DecalID) -> number? creationFrameMin, number creationFrameMax
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `creationFrameMin` |  |
| `number` | `creationFrameMax` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local creationFrameMin, creationFrameMax = Spring.GetGroundDecalCreationFrame(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5362](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5362)
    - **Регистрация в C++:** `GetGroundDecalCreationFrame` — [rts/Lua/LuaUnsyncedRead.cpp:322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L322)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalGlowParams` {#fn-spring-getgrounddecalglowparams}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalGlowParams(decalID: DecalID) -> number? glow, number glowFalloff
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `glow` | Between 0 and 1 |
| `number` | `glowFalloff` | Between 0 and 1, per second |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local glow, glowFalloff = Spring.GetGroundDecalGlowParams(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5405](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5405)
    - **Регистрация в C++:** `GetGroundDecalGlowParams` — [rts/Lua/LuaUnsyncedRead.cpp:325](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L325)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalMiddlePos` {#fn-spring-getgrounddecalmiddlepos}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalMiddlePos(decalID: DecalID) -> number? posX, number posZ
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `posX` |  |
| `number` | `posZ` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local posX, posZ = Spring.GetGroundDecalMiddlePos(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5103)
    - **Регистрация в C++:** `GetGroundDecalMiddlePos` — [rts/Lua/LuaUnsyncedRead.cpp:311](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L311)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalMisc` {#fn-spring-getgrounddecalmisc}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalMisc(decalID: DecalID) -> number? dotElimExp, number refHeight, number minHeight, number maxHeight, number forceHeightMode
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `dotElimExp` |  |
| `number` | `refHeight` |  |
| `number` | `minHeight` |  |
| `number` | `maxHeight` |  |
| `number` | `forceHeightMode` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local dotElimExp, refHeight, minHeight, maxHeight, forceHeightMode = Spring.GetGroundDecalMisc(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5336](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5336)
    - **Регистрация в C++:** `GetGroundDecalMisc` — [rts/Lua/LuaUnsyncedRead.cpp:321](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L321)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalNormal` {#fn-spring-getgrounddecalnormal}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalNormal(decalID: DecalID) -> number?, number, number
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | — | normal.x |
| `number` | — | normal.y |
| `number` | — | normal.z |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1, result2, result3 = Spring.GetGroundDecalNormal(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5284](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5284)
    - **Регистрация в C++:** `GetGroundDecalNormal` — [rts/Lua/LuaUnsyncedRead.cpp:319](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L319)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalOwner` {#fn-spring-getgrounddecalowner}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalOwner(decalID: DecalID) -> integer? value
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `value` | If owner is a unit, then this is `unitID`, if owner is a feature it is `featureID + MAX_UNITS`. If there is no owner, then `nil`. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local value = Spring.GetGroundDecalOwner(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5386)
    - **Регистрация в C++:** `GetGroundDecalOwner` — [rts/Lua/LuaUnsyncedRead.cpp:323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L323)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalQuadPos` {#fn-spring-getgrounddecalquadpos}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalQuadPos(decalID: DecalID) -> number?, number, number, number, number, number, number, number
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | — | posTL.x |
| `number` | — | posTL.z |
| `number` | — | posTR.x |
| `number` | — | posTR.z |
| `number` | — | posBR.x |
| `number` | — | posBR.z |
| `number` | — | posBL.x |
| `number` | — | posBL.z |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1, result2, result3, result4, result5, result6, result7, result8 = Spring.GetGroundDecalQuadPos(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5124](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5124)
    - **Регистрация в C++:** `GetGroundDecalQuadPos` — [rts/Lua/LuaUnsyncedRead.cpp:312](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L312)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalRotation` {#fn-spring-getgrounddecalrotation}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalRotation(decalID: DecalID) -> number? rotation
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `rotation` | Rotation in radians. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local rotation = Spring.GetGroundDecalRotation(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5181](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5181)
    - **Регистрация в C++:** `GetGroundDecalRotation` — [rts/Lua/LuaUnsyncedRead.cpp:314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L314)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalSizeAndHeight` {#fn-spring-getgrounddecalsizeandheight}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalSizeAndHeight(decalID: DecalID) -> number? sizeX, number sizeY, number projCubeHeight
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `sizeX` |  |
| `number` | `sizeY` |  |
| `number` | `projCubeHeight` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local sizeX, sizeY, projCubeHeight = Spring.GetGroundDecalSizeAndHeight(decalID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5157](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5157)
    - **Регистрация в C++:** `GetGroundDecalSizeAndHeight` — [rts/Lua/LuaUnsyncedRead.cpp:313](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L313)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.GetGroundDecalTexture` {#fn-spring-getgrounddecaltexture}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.GetGroundDecalTexture(decalID: DecalID, isMainTex: boolean?) -> string? texture
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |
| `isMainTex` | `boolean?` | нет | `true` | (Default: `true`) If `false`, return the normal/glow map. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string?` | `texture` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local texture = Spring.GetGroundDecalTexture(decalID, isMainTex)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5200)
    - **Регистрация в C++:** `GetGroundDecalTexture` — [rts/Lua/LuaUnsyncedRead.cpp:315](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L315)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
