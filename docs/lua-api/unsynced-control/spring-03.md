<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Unsynced Control API — SetGroundDecalTextureParams — Yield

Функции управления клиентской частью: звук, ввод, UI, конфигурация.

Страниц в группе: 3; функций на странице: 56.

Другие страницы группы: [AddMapLight — SendLuaGaiaMsg](spring-01.md) · [SendLuaMenuMsg — SetGroundDecalTexture](spring-02.md)

---

### `Spring.SetGroundDecalTextureParams` {#fn-spring-setgrounddecaltextureparams}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetGroundDecalTextureParams(decalID: DecalID, texWrapDistance: number?, texTraveledDistance: number?) -> nil|boolean decalSet
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |
| `texWrapDistance` | `number?` | нет | `decal->uvWrapDistance` | (Default: currTexWrapDistance) if non-zero sets the mode to repeat the texture along the left-right direction of the decal every texWrapFactor elmos |
| `texTraveledDistance` | `number?` | нет | `decal->uvTraveledDistance` | (Default: currTexTraveledDistance) shifts the texture repetition defined by texWrapFactor so the texture of a next line in the continuous multiline can start where the previous finished. For that it should collect all elmo lengths of the previously set multiline segments. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `nil\|boolean` | `decalSet` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local decalSet = Spring.SetGroundDecalTextureParams(decalID, texWrapDistance, texTraveledDistance)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5131)
    - **Регистрация в C++:** `SetGroundDecalTextureParams` — [rts/Lua/LuaUnsyncedCtrl.cpp:332](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L332)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetGroundDecalTint` {#fn-spring-setgrounddecaltint}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetGroundDecalTint(decalID: DecalID, tintColR: number?, tintColG: number?, tintColB: number?, tintColA: number?) -> boolean decalSet
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |
| `tintColR` | `number?` | нет | `tintColor.r` | (Default: curTintColR) |
| `tintColG` | `number?` | нет | `tintColor.g` | (Default: curTintColG) |
| `tintColB` | `number?` | нет | `tintColor.b` | (Default: curTintColB) |
| `tintColA` | `number?` | нет | `tintColor.a` | (Default: curTintColA) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `decalSet` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local decalSet = Spring.SetGroundDecalTint(decalID, tintColR, tintColG, tintColB, tintColA)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5210)
    - **Регистрация в C++:** `SetGroundDecalTint` — [rts/Lua/LuaUnsyncedCtrl.cpp:335](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L335)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetGroundDecalUserData` {#fn-spring-setgrounddecaluserdata}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetGroundDecalUserData(decalID: DecalID, udQuad: integer, x: number?, y: number?, z: number?, w: number?) -> boolean decalSet
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `decalID` | `DecalID` | да | — |  |
| `udQuad` | `integer` | да | — | vec4 index, must be within [0;1] for now |
| `x` | `number?` | нет | — | Any valid Lua float number (Default: current data) |
| `y` | `number?` | нет | — | Any valid Lua float number (Default: current data) |
| `z` | `number?` | нет | — | Any valid Lua float number (Default: current data) |
| `w` | `number?` | нет | — | Any valid Lua float number (Default: current data) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `decalSet` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local decalSet = Spring.SetGroundDecalUserData(decalID, udQuad, x, y, z, w)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5324](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5324)
    - **Регистрация в C++:** `SetGroundDecalUserData` — [rts/Lua/LuaUnsyncedCtrl.cpp:339](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L339)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetLastMessagePosition` {#fn-spring-setlastmessageposition}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetLastMessagePosition(x: number, y: number, z: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `z` | `number` | да | — |  |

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
Spring.SetLastMessagePosition(x, y, z)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4013](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4013)
    - **Регистрация в C++:** `SetLastMessagePosition` — [rts/Lua/LuaUnsyncedCtrl.cpp:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L296)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetLogSectionFilterLevel` {#fn-spring-setlogsectionfilterlevel}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetLogSectionFilterLevel(sectionName: string, logLevel: ?string|number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `sectionName` | `string` | да | — |  |
| `logLevel` | `?string\|number` | да | — |  |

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
Spring.SetLogSectionFilterLevel(sectionName, logLevel)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4458](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4458)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SetLogSectionFilterLevel` — [rts/Lua/LuaIntro.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L195); `LuaUnsyncedCtrl::SetLogSectionFilterLevel` — [rts/Lua/LuaMenu.cpp:205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L205); `SetLogSectionFilterLevel` — [rts/Lua/LuaUnsyncedCtrl.cpp:316](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L316)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetLosViewColors` {#fn-spring-setlosviewcolors}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetLosViewColors(always: rgb, LOS: rgb, radar: rgb, jam: rgb, radar2: rgb) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `always` | `rgb` | да | — |  |
| `LOS` | `rgb` | да | — |  |
| `radar` | `rgb` | да | — |  |
| `jam` | `rgb` | да | — |  |
| `radar2` | `rgb` | да | — |  |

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
Spring.SetLosViewColors(always, LOS, radar, jam, radar2)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3231](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3231)
    - **Регистрация в C++:** `SetLosViewColors` — [rts/Lua/LuaUnsyncedCtrl.cpp:276](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L276)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetMapLightTrackingState` {#fn-spring-setmaplighttrackingstate}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set a map-illuminating light to start/stop tracking the position of a moving object (unit or projectile)

#### Сигнатура

```lua
Spring.SetMapLightTrackingState(lightHandle: integer, unitOrProjectileID: UnitID|ProjectileID, enableTracking: boolean?, unitOrProjectile: boolean?) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `lightHandle` | `integer` | да | — |  |
| `unitOrProjectileID` | `UnitID\|ProjectileID` | да | — |  |
| `enableTracking` | `boolean?` | нет | `true` |  |
| `unitOrProjectile` | `boolean?` | нет | `true` |  |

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
local success = Spring.SetMapLightTrackingState(lightHandle, unitOrProjectileID, enableTracking, unitOrProjectile)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1934](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1934)
    - **Регистрация в C++:** `SetMapLightTrackingState` — [rts/Lua/LuaUnsyncedCtrl.cpp:209](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L209)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetMapRenderingParams` {#fn-spring-setmaprenderingparams}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Allows to change map rendering params at runtime.

#### Сигнатура

```lua
Spring.SetMapRenderingParams(params: MapRenderingParams) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `params` | `MapRenderingParams` | да | — |  |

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
Spring.SetMapRenderingParams(params)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4320](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4320)
    - **Регистрация в C++:** `SetMapRenderingParams` — [rts/Lua/LuaUnsyncedCtrl.cpp:310](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L310)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetMapShader` {#fn-spring-setmapshader}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetMapShader(standardShaderID: integer, deferredShaderID: integer, combinedShader: boolean?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `standardShaderID` | `integer` | да | — |  |
| `deferredShaderID` | `integer` | да | — |  |
| `combinedShader` | `boolean?` | нет | `false` | (Default: `false`) Declares that the deferred program also writes the lit forward color to fragment output 5, with non-zero alpha where ground is opaque (the composite skips zero-alpha pixels). With `AllowCombinedMapRendering` the ground is then rasterized only once (no forward pass, `DrawGroundPreForward` is not called, and on void maps the alpha test reads output 0's alpha); otherwise the flag is ignored and both programs run as before. |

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
Spring.SetMapShader(standardShaderID, deferredShaderID, combinedShader)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2012](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2012)
    - **Регистрация в C++:** `SetMapShader` — [rts/Lua/LuaUnsyncedCtrl.cpp:211](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L211)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetMapShadingTexture` {#fn-spring-setmapshadingtexture}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetMapShadingTexture(texType: string, texName: string) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `texType` | `string` | да | — |  |
| `texName` | `string` | да | — |  |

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
local success = Spring.SetMapShadingTexture(texType, texName)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2141)
    - **Регистрация в C++:** `SetMapShadingTexture` — [rts/Lua/LuaUnsyncedCtrl.cpp:213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L213)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetMapSquareTexture` {#fn-spring-setmapsquaretexture}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetMapSquareTexture(texSqrX: integer, texSqrY: integer, luaTexName: string) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `texSqrX` | `integer` | да | — |  |
| `texSqrY` | `integer` | да | — |  |
| `luaTexName` | `string` | да | — |  |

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
local success = Spring.SetMapSquareTexture(texSqrX, texSqrY, luaTexName)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2044](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2044)
    - **Регистрация в C++:** `SetMapSquareTexture` — [rts/Lua/LuaUnsyncedCtrl.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L212)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetMiniMapRotation` {#fn-spring-setminimaprotation}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetMiniMapRotation(rotation: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `rotation` | `number` | да | — | amount in radians |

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
Spring.SetMiniMapRotation(rotation)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2258](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2258)
    - **Регистрация в C++:** `SetMiniMapRotation` — [rts/Lua/LuaUnsyncedCtrl.cpp:348](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L348)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetModelLightTrackingState` {#fn-spring-setmodellighttrackingstate}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set a model-illuminating light to start/stop tracking the position of a moving object (unit or projectile)

#### Сигнатура

```lua
Spring.SetModelLightTrackingState(lightHandle: integer, unitOrProjectileID: UnitID|ProjectileID, enableTracking: boolean?, unitOrProjectile: boolean?) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `lightHandle` | `integer` | да | — |  |
| `unitOrProjectileID` | `UnitID\|ProjectileID` | да | — |  |
| `enableTracking` | `boolean?` | нет | `true` |  |
| `unitOrProjectile` | `boolean?` | нет | `true` |  |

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
local success = Spring.SetModelLightTrackingState(lightHandle, unitOrProjectileID, enableTracking, unitOrProjectile)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1970](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1970)
    - **Регистрация в C++:** `SetModelLightTrackingState` — [rts/Lua/LuaUnsyncedCtrl.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L210)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetMouseCursor` {#fn-spring-setmousecursor}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetMouseCursor(cursorName: string, cursorScale: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `cursorName` | `string` | да | — |  |
| `cursorScale` | `number?` | нет | `1.0f` | (Default: `1.0`) |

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
Spring.SetMouseCursor(cursorName, cursorScale)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3210)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SetMouseCursor` — [rts/Lua/LuaMenu.cpp:201](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L201); `SetMouseCursor` — [rts/Lua/LuaUnsyncedCtrl.cpp:269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L269)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetNanoProjectileParams` {#fn-spring-setnanoprojectileparams}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetNanoProjectileParams(rotVal: number?, rotVel: number?, rotAcc: number?, rotValRng: number?, rotVelRng: number?, rotAccRng: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `rotVal` | `number?` | нет | `0.0f` | (Default: `0`) in degrees |
| `rotVel` | `number?` | нет | `0.0f` | (Default: `0`) in degrees |
| `rotAcc` | `number?` | нет | `0.0f` | (Default: `0`) in degrees |
| `rotValRng` | `number?` | нет | `0.0f` | (Default: `0`) in degrees |
| `rotVelRng` | `number?` | нет | `0.0f` | (Default: `0`) in degrees |
| `rotAccRng` | `number?` | нет | `0.0f` | (Default: `0`) in degrees |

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
Spring.SetNanoProjectileParams(rotVal, rotVel, rotAcc, rotValRng, rotVelRng, rotAccRng)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3279)
    - **Регистрация в C++:** `SetNanoProjectileParams` — [rts/Lua/LuaUnsyncedCtrl.cpp:278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L278)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetShareLevel` {#fn-spring-setsharelevel}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetShareLevel(resource: string, shareLevel: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `resource` | `string` | да | — | metal \| energy |
| `shareLevel` | `number` | да | — |  |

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
Spring.SetShareLevel(resource, shareLevel)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3917](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3917)
    - **Регистрация в C++:** `SetShareLevel` — [rts/Lua/LuaUnsyncedCtrl.cpp:293](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L293)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetShockFrontFactors` {#fn-spring-setshockfrontfactors}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetShockFrontFactors(minArea: number?, minPower: number?, distAdj: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `minArea` | `number?` | нет | — |  |
| `minPower` | `number?` | нет | — |  |
| `distAdj` | `number?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.SetShockFrontFactors(minArea, minPower, distAdj)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUI.cpp:677](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L677)
    - **Регистрация в C++:** `SetShockFrontFactors` — [rts/Lua/LuaUI.cpp:271](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L271)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetSkyBoxTexture` {#fn-spring-setskyboxtexture}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetSkyBoxTexture(texName: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `texName` | `string` | да | — |  |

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
Spring.SetSkyBoxTexture(texName)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2162)
    - **Регистрация в C++:** `SetSkyBoxTexture` — [rts/Lua/LuaUnsyncedCtrl.cpp:214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L214)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetSoundEffectParams` {#fn-spring-setsoundeffectparams}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetSoundEffectParams(params: string|table) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `params` | `string\|table` | да | — | Имя EFX-пресета (строка) или таблица параметров; при неверном типе — ошибка Lua. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Расхождение с doc-аннотацией:** Doc-аннотация не содержит параметров, но реализация `LuaUnsyncedCtrl.cpp` принимает строку или таблицу параметров EFX и выдаёт `luaL_error` при неверном типе аргумента.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.SetSoundEffectParams(params)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:969](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L969)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SetSoundEffectParams` — [rts/Lua/LuaIntro.cpp:170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L170); `LuaUnsyncedCtrl::SetSoundEffectParams` — [rts/Lua/LuaMenu.cpp:181](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L181); `SetSoundEffectParams` — [rts/Lua/LuaUnsyncedCtrl.cpp:152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L152)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetSoundStreamVolume` {#fn-spring-setsoundstreamvolume}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set volume for SoundStream

#### Сигнатура

```lua
Spring.SetSoundStreamVolume(volume: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `volume` | `number` | да | — |  |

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
Spring.SetSoundStreamVolume(volume)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:956](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L956)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SetSoundStreamVolume` — [rts/Lua/LuaIntro.cpp:169](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L169); `LuaUnsyncedCtrl::SetSoundStreamVolume` — [rts/Lua/LuaMenu.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L180); `SetSoundStreamVolume` — [rts/Lua/LuaUnsyncedCtrl.cpp:151](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L151)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetSunDirection` {#fn-spring-setsundirection}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetSunDirection(dirX: number, dirY: number, dirZ: number, intensity: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `dirX` | `number` | да | — |  |
| `dirY` | `number` | да | — |  |
| `dirZ` | `number` | да | — |  |
| `intensity` | `number?` | нет | `1.0f` | (Default: `1.0`) |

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
Spring.SetSunDirection(dirX, dirY, dirZ, intensity)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4222)
    - **Регистрация в C++:** `SetSunDirection` — [rts/Lua/LuaUnsyncedCtrl.cpp:309](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L309)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetSunLighting` {#fn-spring-setsunlighting}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Modify sun lighting parameters.

```lua
Spring.SetSunLighting({groundAmbientColor = {1, 0.1, 1}, groundDiffuseColor = {1, 0.1, 1} })
```

#### Сигнатура

```lua
Spring.SetSunLighting(params: SunLightingParams) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `params` | `SunLightingParams` | да | — |  |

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
Spring.SetSunLighting(params)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4261)
    - **Регистрация в C++:** `SetSunLighting` — [rts/Lua/LuaUnsyncedCtrl.cpp:308](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L308)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetTeamColor` {#fn-spring-setteamcolor}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetTeamColor(teamID: TeamID, r: number, g: number, b: number, alpha: number?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `teamID` | `TeamID` | да | — |  |
| `r` | `number` | да | — |  |
| `g` | `number` | да | — |  |
| `b` | `number` | да | — |  |
| `alpha` | `number?` | нет | `1.0f` |  |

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
Spring.SetTeamColor(teamID, r, g, b, alpha)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2981](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2981)
    - **Регистрация в C++:** `SetTeamColor` — [rts/Lua/LuaUnsyncedCtrl.cpp:182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L182)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitAlwaysUpdateMatrix` {#fn-spring-setunitalwaysupdatematrix}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitAlwaysUpdateMatrix(unitID: UnitID, alwaysUpdateMatrix: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `alwaysUpdateMatrix` | `boolean` | да | — |  |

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
Spring.SetUnitAlwaysUpdateMatrix(unitID, alwaysUpdateMatrix)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2221](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2221)
    - **Регистрация в C++:** `SetUnitAlwaysUpdateMatrix` — [rts/Lua/LuaUnsyncedCtrl.cpp:218](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L218)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitDefIcon` {#fn-spring-setunitdeficon}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitDefIcon(unitDefID: UnitDefID, iconName: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitDefID` | `UnitDefID` | да | — |  |
| `iconName` | `string` | да | — |  |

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
Spring.SetUnitDefIcon(unitDefID, iconName)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2633](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2633)
    - **Регистрация в C++:** `SetUnitDefIcon` — [rts/Lua/LuaUnsyncedCtrl.cpp:288](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L288)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitDefImage` {#fn-spring-setunitdefimage}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitDefImage(unitDefID: UnitDefID, image: string?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitDefID` | `UnitDefID` | да | — |  |
| `image` | `string?` | нет | — | luaTexture\|texFile |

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
Spring.SetUnitDefImage(unitDefID, image)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2681](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2681)
    - **Регистрация в C++:** `SetUnitDefImage` — [rts/Lua/LuaUnsyncedCtrl.cpp:289](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L289)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitEngineDrawMask` {#fn-spring-setunitenginedrawmask}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitEngineDrawMask(unitID: UnitID, drawMask: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `drawMask` | `number` | да | — |  |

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
Spring.SetUnitEngineDrawMask(unitID, drawMask)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2202](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2202)
    - **Регистрация в C++:** `SetUnitEngineDrawMask` — [rts/Lua/LuaUnsyncedCtrl.cpp:217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L217)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitGroup` {#fn-spring-setunitgroup}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitGroup(unitID: UnitID, groupID: GroupID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `groupID` | `GroupID` | да | — | the group number to be assigned, or -1 for deassignment |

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
Spring.SetUnitGroup(unitID, groupID)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3476](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3476)
    - **Регистрация в C++:** `SetUnitGroup` — [rts/Lua/LuaUnsyncedCtrl.cpp:291](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L291)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitIcon` {#fn-spring-setuniticon}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitIcon(unitID: UnitID, iconName: string?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `iconName` | `string?` | нет | — | supply nil to reset to the default |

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
Spring.SetUnitIcon(unitID, iconName)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2598](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2598)
    - **Регистрация в C++:** `SetUnitIcon` — [rts/Lua/LuaUnsyncedCtrl.cpp:234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L234)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitIconDraw` {#fn-spring-setuniticondraw}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitIconDraw(unitID: UnitID, drawIcon: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `drawIcon` | `boolean` | да | — |  |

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
Spring.SetUnitIconDraw(unitID, drawIcon)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2580](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2580)
    - **Регистрация в C++:** `SetUnitIconDraw` — [rts/Lua/LuaUnsyncedCtrl.cpp:233](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L233)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitLeaveTracks` {#fn-spring-setunitleavetracks}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitLeaveTracks(unitID: UnitID, unitLeaveTracks: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitLeaveTracks` | `boolean` | да | — | whether unit leaves tracks on movement |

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
Spring.SetUnitLeaveTracks(unitID, unitLeaveTracks)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2338](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2338)
    - **Регистрация в C++:** `SetUnitLeaveTracks` — [rts/Lua/LuaUnsyncedCtrl.cpp:222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L222)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitNoDraw` {#fn-spring-setunitnodraw}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitNoDraw(unitID: UnitID, noDraw: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `noDraw` | `boolean` | да | — |  |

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
Spring.SetUnitNoDraw(unitID, noDraw)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2183](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2183)
    - **Регистрация в C++:** `SetUnitNoDraw` — [rts/Lua/LuaUnsyncedCtrl.cpp:216](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L216)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitNoGroup` {#fn-spring-setunitnogroup}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitNoGroup(unitID: UnitID, unitNoGroup: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitNoGroup` | `boolean` | да | — | Whether unit can be added to selection groups |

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
Spring.SetUnitNoGroup(unitID, unitNoGroup)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2288](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2288)
    - **Регистрация в C++:** `SetUnitNoGroup` — [rts/Lua/LuaUnsyncedCtrl.cpp:220](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L220)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitNoMinimap` {#fn-spring-setunitnominimap}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitNoMinimap(unitID: UnitID, unitNoMinimap: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitNoMinimap` | `boolean` | да | — |  |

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
Spring.SetUnitNoMinimap(unitID, unitNoMinimap)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2240](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2240)
    - **Регистрация в C++:** `SetUnitNoMinimap` — [rts/Lua/LuaUnsyncedCtrl.cpp:219](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L219)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitNoSelect` {#fn-spring-setunitnoselect}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitNoSelect(unitID: UnitID, unitNoSelect: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitNoSelect` | `boolean` | да | — | whether unit can be selected or not |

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
Spring.SetUnitNoSelect(unitID, unitNoSelect)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2310](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2310)
    - **Регистрация в C++:** `SetUnitNoSelect` — [rts/Lua/LuaUnsyncedCtrl.cpp:221](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L221)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitPaletteIndex` {#fn-spring-setunitpaletteindex}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Sets a custom color for a unit from the palette. Custom assignments are permanent
until explicitly reset by passing nil, and are NOT affected by team changes.

#### Сигнатура

```lua
Spring.SetUnitPaletteIndex(unitID: UnitID, customIndex: integer?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `customIndex` | `integer?` | нет | — | [0..MAX_CUSTOM_COLORS) index into custom palette, or nil to reset to team color |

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
Spring.SetUnitPaletteIndex(unitID, customIndex)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3031](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3031)
    - **Регистрация в C++:** `SetUnitPaletteIndex` — [rts/Lua/LuaUnsyncedCtrl.cpp:185](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L185)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetUnitSelectionVolumeData` {#fn-spring-setunitselectionvolumedata}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetUnitSelectionVolumeData(unitID: UnitID, scaleX: number, scaleY: number, scaleZ: number, offsetX: number, offsetY: number, offsetZ: number, vType: integer, tType: integer, Axis: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `scaleX` | `number` | да | — |  |
| `scaleY` | `number` | да | — |  |
| `scaleZ` | `number` | да | — |  |
| `offsetX` | `number` | да | — |  |
| `offsetY` | `number` | да | — |  |
| `offsetZ` | `number` | да | — |  |
| `vType` | `integer` | да | — |  |
| `tType` | `integer` | да | — |  |
| `Axis` | `integer` | да | — |  |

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
Spring.SetUnitSelectionVolumeData(unitID, scaleX, scaleY, scaleZ, offsetX, offsetY, offsetZ, vType, tType, Axis)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2357](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2357)
    - **Регистрация в C++:** `SetUnitSelectionVolumeData` — [rts/Lua/LuaUnsyncedCtrl.cpp:223](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L223)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetVideoCapturingMode` {#fn-spring-setvideocapturingmode}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

This doesn't actually record the game in any way, it just regulates the framerate and interpolations.

#### Сигнатура

```lua
Spring.SetVideoCapturingMode(allowCaptureMode: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `allowCaptureMode` | `boolean` | да | — |  |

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
Spring.SetVideoCapturingMode(allowCaptureMode)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4601](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4601)
    - **Регистрация в C++:** `SetVideoCapturingMode` — [rts/Lua/LuaUnsyncedCtrl.cpp:200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L200)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetVideoCapturingTimeOffset` {#fn-spring-setvideocapturingtimeoffset}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetVideoCapturingTimeOffset(timeOffset: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `timeOffset` | `boolean` | да | — |  |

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
Spring.SetVideoCapturingTimeOffset(timeOffset)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4614](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4614)
    - **Регистрация в C++:** `SetVideoCapturingTimeOffset` — [rts/Lua/LuaUnsyncedCtrl.cpp:201](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L201)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetWaterParams` {#fn-spring-setwaterparams}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Does not need cheating enabled.

Allows to change water params (mostly `BumpWater` ones) at runtime. You may
want to set `BumpWaterUseUniforms` in your `springrc` to 1, then you don't even
need to restart `BumpWater` via `/water 4`.

#### Сигнатура

```lua
Spring.SetWaterParams(waterParams: WaterParams) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `waterParams` | `WaterParams` | да | — |  |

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
Spring.SetWaterParams(waterParams)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4670](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4670)
    - **Регистрация в C++:** `SetWaterParams` — [rts/Lua/LuaUnsyncedCtrl.cpp:203](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L203)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetWindowGeometry` {#fn-spring-setwindowgeometry}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.SetWindowGeometry(displayIndex: integer, winRelPosX: integer, winRelPosY: integer, winSizeX: integer, winSizeY: integer, fullScreen: boolean, borderless: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `displayIndex` | `integer` | да | — |  |
| `winRelPosX` | `integer` | да | — |  |
| `winRelPosY` | `integer` | да | — |  |
| `winSizeX` | `integer` | да | — |  |
| `winSizeY` | `integer` | да | — |  |
| `fullScreen` | `boolean` | да | — |  |
| `borderless` | `boolean` | да | — |  |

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
Spring.SetWindowGeometry(displayIndex, winRelPosX, winRelPosY, winSizeX, winSizeY, fullScreen, borderless)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5414](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5414)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SetWindowGeometry` — [rts/Lua/LuaIntro.cpp:191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L191); `LuaUnsyncedCtrl::SetWindowGeometry` — [rts/Lua/LuaMenu.cpp:196](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L196); `SetWindowGeometry` — [rts/Lua/LuaUnsyncedCtrl.cpp:345](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L345)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetWindowMaximized` {#fn-spring-setwindowmaximized}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Does nothing and returns false when the engine was started with `--background-window`.

#### Сигнатура

```lua
Spring.SetWindowMaximized() -> boolean maximized
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `maximized` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local maximized = Spring.SetWindowMaximized()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5457](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5457)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SetWindowMaximized` — [rts/Lua/LuaIntro.cpp:193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L193); `SetWindowMaximized` — [rts/Lua/LuaUnsyncedCtrl.cpp:347](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L347)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetWindowMinimized` {#fn-spring-setwindowminimized}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Does nothing and returns false when the engine was started with `--background-window`.

#### Сигнатура

```lua
Spring.SetWindowMinimized() -> boolean minimized
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `minimized` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local minimized = Spring.SetWindowMinimized()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5444)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SetWindowMinimized` — [rts/Lua/LuaIntro.cpp:192](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L192); `SetWindowMinimized` — [rts/Lua/LuaUnsyncedCtrl.cpp:346](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L346)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetWMCaption` {#fn-spring-setwmcaption}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set the window title for the process

> [!NOTE]
> shortTitle is only ever possibly used under X11 (Linux & OS X), but not
> with QT (KDE) and never under Windows.

#### Сигнатура

```lua
Spring.SetWMCaption(title: string, titleShort: string?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `title` | `string` | да | — | (Default: `"Spring <version>"`) |
| `titleShort` | `string?` | нет | — | (Default: `"Spring <version>"`) Displayed in the OS task-bar. |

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
Spring.SetWMCaption(title, titleShort)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5553](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5553)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SetWMCaption` — [rts/Lua/LuaIntro.cpp:190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L190); `LuaUnsyncedCtrl::SetWMCaption` — [rts/Lua/LuaMenu.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L195); `SetWMCaption` — [rts/Lua/LuaUnsyncedCtrl.cpp:286](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L286)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.SetWMIcon` {#fn-spring-setwmicon}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Sets the icon for the process which is seen in the OS task-bar and other places (default: spring-logo).

#### Сигнатура

```lua
Spring.SetWMIcon(iconFileName: string, autoFree: boolean?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `iconFileName` | `string` | да | — |  |
| `autoFree` | `boolean?` | нет | `false` |  |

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
Spring.SetWMIcon(iconFileName, autoFree)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5523](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5523)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::SetWMIcon` — [rts/Lua/LuaIntro.cpp:189](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L189); `LuaUnsyncedCtrl::SetWMIcon` — [rts/Lua/LuaMenu.cpp:194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L194); `SetWMIcon` — [rts/Lua/LuaUnsyncedCtrl.cpp:285](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L285)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.ShareResources` {#fn-spring-shareresources}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.ShareResources(teamID: TeamID, units: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `teamID` | `TeamID` | да | — |  |
| `units` | `string` | да | — |  |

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
Spring.ShareResources(teamID, units)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3948](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3948)
    - **Регистрация в C++:** `ShareResources` — [rts/Lua/LuaUnsyncedCtrl.cpp:294](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L294)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.ShareResources` {#fn-spring-shareresources-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Spring.ShareResources(teamID: TeamID, resource: string, amount: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `teamID` | `TeamID` | да | — |  |
| `resource` | `string` | да | — | metal \| energy |
| `amount` | `number` | да | — |  |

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
Spring.ShareResources(teamID, resource, amount)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3957](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3957)
    - **Регистрация в C++:** `ShareResources` — [rts/Lua/LuaUnsyncedCtrl.cpp:294](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L294)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.Start` {#fn-spring-start}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Launches a new Spring instance without terminating the existing one.

#### Сигнатура

```lua
Spring.Start(commandline_args: string, startScript: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `commandline_args` | `string` | да | — | commandline arguments passed to spring executable. |
| `startScript` | `string` | да | — | the CONTENT of the script.txt spring should use to start (if empty, no start-script is added, you can still point spring to your custom script.txt when you add the file-path to commandline_args. |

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
Spring.Start(commandline_args, startScript)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5502](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5502)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::Start` — [rts/Lua/LuaMenu.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L210); `Start` — [rts/Lua/LuaUnsyncedCtrl.cpp:282](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L282)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.StopSoundByFilename` {#fn-spring-stopsoundbyfilename}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Stops every playing instance of a sound started with `Spring.PlaySoundFile`.

#### Сигнатура

```lua
Spring.StopSoundByFilename(soundfile: string, channel: SoundChannel?) -> boolean stopped
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `soundfile` | `string` | да | — | the name passed to `Spring.PlaySoundFile` |
| `channel` | `SoundChannel?` | нет | — | (Default: all channels) |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `stopped` | (always false in synced) |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local stopped = Spring.StopSoundByFilename(soundfile, channel)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:887](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L887)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::StopSoundByFilename` — [rts/Lua/LuaIntro.cpp:165](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L165); `LuaUnsyncedCtrl::StopSoundByFilename` — [rts/Lua/LuaMenu.cpp:176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L176); `StopSoundByFilename` — [rts/Lua/LuaUnsyncedCtrl.cpp:147](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L147)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.StopSoundStream` {#fn-spring-stopsoundstream}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Terminates any SoundStream currently running.

#### Сигнатура

```lua
Spring.StopSoundStream() -> nil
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
Spring.StopSoundStream()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:932](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L932)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::StopSoundStream` — [rts/Lua/LuaIntro.cpp:167](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L167); `LuaUnsyncedCtrl::StopSoundStream` — [rts/Lua/LuaMenu.cpp:178](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L178); `StopSoundStream` — [rts/Lua/LuaUnsyncedCtrl.cpp:149](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L149)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnbindAll` {#fn-spring-unbindall}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Completely unbinds all key bindings without setting fallback bootstrap keys.

#### Сигнатура

```lua
Spring.UnbindAll() -> nil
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
Spring.UnbindAll()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3316](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3316)
    - **Регистрация в C++:** `UnbindAll` — [rts/Lua/LuaUnsyncedCtrl.cpp:354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L354)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UnitIconSetDraw` {#fn-spring-uniticonsetdraw}

**call-out** · **VERIFIED_SOURCE** · **deprecated**

#### Сигнатура

```lua
Spring.UnitIconSetDraw(unitID: UnitID, drawIcon: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `drawIcon` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Устарело:** помечено в doc-комментарии как deprecated

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
Spring.UnitIconSetDraw(unitID, drawIcon)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2564](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2564)
    - **Регистрация в C++:** `UnitIconSetDraw` — [rts/Lua/LuaUnsyncedCtrl.cpp:232](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L232)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.
    - **Deprecated:** помечено в doc-комментарии как deprecated

---

### `Spring.UpdateMapLight` {#fn-spring-updatemaplight}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.UpdateMapLight(lightHandle: integer, lightParams: LightParams) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `lightHandle` | `integer` | да | — |  |
| `lightParams` | `LightParams` | да | — |  |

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
local success = Spring.UpdateMapLight(lightHandle, lightParams)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1833](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1833)
    - **Регистрация в C++:** `UpdateMapLight` — [rts/Lua/LuaUnsyncedCtrl.cpp:207](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L207)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.UpdateModelLight` {#fn-spring-updatemodellight}

**call-out** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Spring.UpdateModelLight(lightHandle: integer, lightParams: LightParams) -> boolean success
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `lightHandle` | `integer` | да | — |  |
| `lightParams` | `LightParams` | да | — |  |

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
local success = Spring.UpdateModelLight(lightHandle, lightParams)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1855](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1855)
    - **Регистрация в C++:** `UpdateModelLight` — [rts/Lua/LuaUnsyncedCtrl.cpp:208](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L208)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.WarpMouse` {#fn-spring-warpmouse}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Does not move the system pointer while the window has no focus and the pointer is
not over it (the player is in another window); the engine still uses the new position.

#### Сигнатура

```lua
Spring.WarpMouse(x: integer, y: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `integer` | да | — |  |
| `y` | `integer` | да | — |  |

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
Spring.WarpMouse(x, y)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3188)
    - **Регистрация в C++:** `LuaUnsyncedCtrl::WarpMouse` — [rts/Lua/LuaMenu.cpp:202](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L202); `WarpMouse` — [rts/Lua/LuaUnsyncedCtrl.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L270)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Spring.Yield` {#fn-spring-yield}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Relinquish control of the game loading thread and OpenGL context back to the UI (LuaIntro).

#### Сигнатура

```lua
Spring.Yield() -> boolean continueYielding
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `continueYielding` | when true caller should continue calling `Spring.Yield` during the widgets/gadgets load, when false it shouldn't call it any longer. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local continueYielding = Spring.Yield()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5605](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5605)
    - **Регистрация в C++:** `Yield` — [rts/Lua/LuaUnsyncedCtrl.cpp:352](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L352)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
