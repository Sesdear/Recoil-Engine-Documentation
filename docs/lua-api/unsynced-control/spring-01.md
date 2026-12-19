<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Unsynced Control API — AddMapLight — SendLuaGaiaMsg

Функции управления клиентской частью: звук, ввод, UI, конфигурация.

Страниц в группе: 3; функций на странице: 57.

Другие страницы группы: [SendLuaMenuMsg — SetGroundDecalTexture](spring-02.md) · [SetGroundDecalTextureParams — Yield](spring-03.md)

---

### `Spring.AddMapLight` {#fn-spring-addmaplight}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddMapLight(lightParams: LightParams) -> integer lightHandle
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `lightParams` | `LightParams` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `lightHandle` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1781](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1781)

**Регистрация в C++:** `AddMapLight` — [rts/Lua/LuaUnsyncedCtrl.cpp:205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L205)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddModelLight` {#fn-spring-addmodellight}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddModelLight(lightParams: LightParams) -> integer lightHandle
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `lightParams` | `LightParams` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `lightHandle` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1807](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1807)

**Регистрация в C++:** `AddModelLight` — [rts/Lua/LuaUnsyncedCtrl.cpp:206](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L206)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddUnitIcon` {#fn-spring-adduniticon}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddUnitIcon(iconName: string, texFile: string, size: number?, dist: number?, radAdjust: number?, u0: number?, v0: number?, u1: number?, v1: number?, drawOrder: number?) -> boolean added
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `iconName` | `string` | да | — |  |
| 2 | `texFile` | `string` | да | — |  |
| 3 | `size` | `number?` | нет | `1.0f` |  |
| 4 | `dist` | `number?` | нет | `1.0f` |  |
| 5 | `radAdjust` | `number?` | нет | `false` |  |
| 6 | `u0` | `number?` | нет | `0.0f` |  |
| 7 | `v0` | `number?` | нет | `0.0f` |  |
| 8 | `u1` | `number?` | нет | `1.0f` |  |
| 9 | `v1` | `number?` | нет | `1.0f` |  |
| 10 | `drawOrder` | `number?` | нет | `0.0f` | (Default: 0) Sort priority for icon drawing; icons with higher values are drawn on top of lower ones. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `added` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2503](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2503)

**Регистрация в C++:** `AddUnitIcon` — [rts/Lua/LuaUnsyncedCtrl.cpp:230](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L230)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddWorldIcon` {#fn-spring-addworldicon}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddWorldIcon(cmdID: integer, posX: number, posY: number, posZ: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `cmdID` | `integer` | да | — |  |
| 2 | `posX` | `number` | да | — |  |
| 3 | `posY` | `number` | да | — |  |
| 4 | `posZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1079](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1079)

**Регистрация в C++:** `AddWorldIcon` — [rts/Lua/LuaUnsyncedCtrl.cpp:176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L176)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddWorldText` {#fn-spring-addworldtext}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddWorldText(text: string, posX: number, posY: number, posZ: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `text` | `string` | да | — |  |
| 2 | `posX` | `number` | да | — |  |
| 3 | `posY` | `number` | да | — |  |
| 4 | `posZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1099](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1099)

**Регистрация в C++:** `AddWorldText` — [rts/Lua/LuaUnsyncedCtrl.cpp:177](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L177)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AddWorldUnit` {#fn-spring-addworldunit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AddWorldUnit(unitDefID: UnitDefID, posX: number, posY: number, posZ: number, teamID: TeamID, facing: FacingInteger) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDefID` | `UnitDefID` | да | — |  |
| 2 | `posX` | `number` | да | — |  |
| 3 | `posY` | `number` | да | — |  |
| 4 | `posZ` | `number` | да | — |  |
| 5 | `teamID` | `TeamID` | да | — |  |
| 6 | `facing` | `FacingInteger` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1119](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1119)

**Регистрация в C++:** `AddWorldUnit` — [rts/Lua/LuaUnsyncedCtrl.cpp:178](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L178)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AssignMouseCursor` {#fn-spring-assignmousecursor}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AssignMouseCursor(cmdName: string, iconFileName: string, overwrite: boolean?, hotSpotTopLeft: boolean?) -> boolean? assigned
```

Changes/creates the cursor of a single CursorCmd.

`iconFileName` is not the full filename, instead it is like this:

    Wanted filename: Anims/cursorattack_0.bmp
    => iconFileName: cursorattack

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `cmdName` | `string` | да | — |  |
| 2 | `iconFileName` | `string` | да | — | The cursor name, without path, frame number or extension. |
| 3 | `overwrite` | `boolean?` | нет | `true` | (Default: `true`) |
| 4 | `hotSpotTopLeft` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `assigned` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3086](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3086)

**Регистрация в C++:** `LuaUnsyncedCtrl::AssignMouseCursor` — [rts/Lua/LuaMenu.cpp:199](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L199); `AssignMouseCursor` — [rts/Lua/LuaUnsyncedCtrl.cpp:188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L188)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ClearWatchDogTimer` {#fn-spring-clearwatchdogtimer}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ClearWatchDogTimer(threadName: string?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `threadName` | `string?` | нет | — | (Default: main) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5573](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5573)

**Регистрация в C++:** `ClearWatchDogTimer` — [rts/Lua/LuaUnsyncedCtrl.cpp:318](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L318)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.CreateDir` {#fn-spring-createdir}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.CreateDir(path: string) -> boolean? dirCreated
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `path` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `dirCreated` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2797](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2797)

**Регистрация в C++:** `LuaUnsyncedCtrl::CreateDir` — [rts/Lua/LuaIntro.cpp:183](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L183); `LuaUnsyncedCtrl::CreateDir` — [rts/Lua/LuaMenu.cpp:192](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L192); `CreateDir` — [rts/Lua/LuaUnsyncedCtrl.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L247)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.CreateGroundDecal` {#fn-spring-creategrounddecal}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.CreateGroundDecal() -> DecalID? decalID
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `DecalID?` | `decalID` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4978](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4978)

**Регистрация в C++:** `CreateGroundDecal` — [rts/Lua/LuaUnsyncedCtrl.cpp:326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L326)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.DeselectUnit` {#fn-spring-deselectunit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.DeselectUnit(unitID: UnitID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1551](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1551)

**Регистрация в C++:** `DeselectUnit` — [rts/Lua/LuaUnsyncedCtrl.cpp:168](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L168)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.DeselectUnitArray` {#fn-spring-deselectunitarray}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.DeselectUnitArray(unitIDs: UnitID[]) -> nil
```

Deselects multiple units.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitIDs` | `UnitID[]` | да | — | Table with unit IDs as values. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1593](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1593)

**Регистрация в C++:** `DeselectUnitArray` — [rts/Lua/LuaUnsyncedCtrl.cpp:170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L170)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.DeselectUnitMap` {#fn-spring-deselectunitmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.DeselectUnitMap(unitMap: table<UnitID, any>) -> nil
```

Deselects multiple units.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitMap` | `table<UnitID, any>` | да | — | Table with unit IDs as keys. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1604](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1604)

**Регистрация в C++:** `DeselectUnitMap` — [rts/Lua/LuaUnsyncedCtrl.cpp:169](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L169)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.DestroyGroundDecal` {#fn-spring-destroygrounddecal}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.DestroyGroundDecal(decalID: DecalID) -> boolean delSuccess
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `decalID` | `DecalID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `delSuccess` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4994](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4994)

**Регистрация в C++:** `DestroyGroundDecal` — [rts/Lua/LuaUnsyncedCtrl.cpp:327](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L327)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.DrawUnitCommands` {#fn-spring-drawunitcommands}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.DrawUnitCommands(unitID: UnitID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1152)

**Регистрация в C++:** `DrawUnitCommands` — [rts/Lua/LuaUnsyncedCtrl.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L180)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.DrawUnitCommands` {#fn-spring-drawunitcommands-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.DrawUnitCommands(unitIDs: UnitID[], tableOrArray?: false|nil) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitIDs` | `UnitID[]` | да | — | Unit ids. |
| 2 | `tableOrArray` | `false\|nil` | нет | `false` | Set to `true` if the unit IDs should be read from the keys of `unitIDs`. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1156](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1156)

**Регистрация в C++:** `DrawUnitCommands` — [rts/Lua/LuaUnsyncedCtrl.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L180)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.DrawUnitCommands` {#fn-spring-drawunitcommands-3}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 3**

```lua
Spring.DrawUnitCommands(unitIDs: table<UnitID, any>, tableOrArray?: true) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitIDs` | `table<UnitID, any>` | да | — | Table with unit IDs as keys. |
| 2 | `tableOrArray` | `true` | нет | `false` | Set to `false` if the unit IDs should be read from the values of `unitIDs`. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1161)

**Регистрация в C++:** `DrawUnitCommands` — [rts/Lua/LuaUnsyncedCtrl.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L180)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.Echo` {#fn-spring-echo}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.Echo(arg: any, ...: any) -> nil
```

Prints values in the spring chat console. Useful for debugging.

Hint: the default print() writes to STDOUT.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `arg` | `any` | да | — |  |
| 2 | `...` | `any` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUtils.cpp:1394](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1394)

**Регистрация в C++:** `LuaUnsyncedCtrl::Echo` — [rts/Lua/LuaIntro.cpp:160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L160); `LuaUnsyncedCtrl::Echo` — [rts/Lua/LuaMenu.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L171); `Echo` — [rts/Lua/LuaUnsyncedCtrl.cpp:131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L131)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ExtractModArchiveFile` {#fn-spring-extractmodarchivefile}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ExtractModArchiveFile(modfile: string) -> boolean extracted
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `modfile` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `extracted` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2733](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2733)

**Регистрация в C++:** `LuaUnsyncedCtrl::ExtractModArchiveFile` — [rts/Lua/LuaIntro.cpp:177](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L177); `LuaUnsyncedCtrl::ExtractModArchiveFile` — [rts/Lua/LuaMenu.cpp:186](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L186); `ExtractModArchiveFile` — [rts/Lua/LuaUnsyncedCtrl.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L237)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ForceLayoutUpdate` {#fn-spring-forcelayoutupdate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ForceLayoutUpdate() -> nil
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2939](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2939)

**Регистрация в C++:** `ForceLayoutUpdate` — [rts/Lua/LuaUnsyncedCtrl.cpp:267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L267)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ForceTesselationUpdate` {#fn-spring-forcetesselationupdate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ForceTesselationUpdate(normal: boolean?, shadow: boolean?) -> boolean updated
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `normal` | `boolean?` | нет | `true` | (Default: `true`) |
| 2 | `shadow` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `updated` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4386)

**Регистрация в C++:** `ForceTesselationUpdate` — [rts/Lua/LuaUnsyncedCtrl.cpp:312](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L312)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.FreeUnitIcon` {#fn-spring-freeuniticon}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.FreeUnitIcon(iconName: string) -> boolean? freed
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `iconName` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `freed` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2546](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2546)

**Регистрация в C++:** `FreeUnitIcon` — [rts/Lua/LuaUnsyncedCtrl.cpp:231](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L231)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GarbageCollectCtrl` {#fn-spring-garbagecollectctrl}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GarbageCollectCtrl(itersPerBatch: integer?, numStepsPerIter: integer?, minStepsPerIter: integer?, maxStepsPerIter: integer?, minLoopRunTime: number?, maxLoopRunTime: number?, baseRunTimeMult: number?, baseMemLoadMult: number?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `itersPerBatch` | `integer?` | нет | `gcCtrl.itersPerBatch` |  |
| 2 | `numStepsPerIter` | `integer?` | нет | `gcCtrl.numStepsPerIter` |  |
| 3 | `minStepsPerIter` | `integer?` | нет | `gcCtrl.minStepsPerIter` |  |
| 4 | `maxStepsPerIter` | `integer?` | нет | `gcCtrl.maxStepsPerIter` |  |
| 5 | `minLoopRunTime` | `number?` | нет | `gcCtrl.minLoopRunTime` |  |
| 6 | `maxLoopRunTime` | `number?` | нет | `gcCtrl.maxLoopRunTime` |  |
| 7 | `baseRunTimeMult` | `number?` | нет | `gcCtrl.baseRunTimeMult` |  |
| 8 | `baseMemLoadMult` | `number?` | нет | `gcCtrl.baseMemLoadMult` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4473)

**Регистрация в C++:** `GarbageCollectCtrl` — [rts/Lua/LuaUnsyncedCtrl.cpp:319](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L319)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GiveOrder` {#fn-spring-giveorder}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GiveOrder(cmdID: CMD|integer, params: CreateCommandParams?, options: CreateCommandOptions?, timeout: integer?) -> boolean
```

Give order to selected units.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `cmdID` | `CMD\|integer` | да | — | The command ID. |
| 2 | `params` | `CreateCommandParams?` | нет | — | Parameters for the given command. |
| 3 | `options` | `CreateCommandOptions?` | нет | — |  |
| 4 | `timeout` | `integer?` | нет | — | Absolute frame number. The command will be discarded after this frame. Only respected by mobile units. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3569](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3569)

**Регистрация в C++:** `GiveOrder` — [rts/Lua/LuaUnsyncedCtrl.cpp:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L250)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.LoadCmdColorsConfig` {#fn-spring-loadcmdcolorsconfig}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.LoadCmdColorsConfig(config: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `config` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2914](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2914)

**Регистрация в C++:** `LoadCmdColorsConfig` — [rts/Lua/LuaUnsyncedCtrl.cpp:263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L263)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.LoadCtrlPanelConfig` {#fn-spring-loadctrlpanelconfig}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.LoadCtrlPanelConfig(config: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `config` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2925](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2925)

**Регистрация в C++:** `LoadCtrlPanelConfig` — [rts/Lua/LuaUnsyncedCtrl.cpp:264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L264)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.LoadModelTextures` {#fn-spring-loadmodeltextures}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.LoadModelTextures(modelName: string?) -> boolean? success
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `modelName` | `string?` | нет | `""` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `success` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4942](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4942)

**Регистрация в C++:** `LoadModelTextures` — [rts/Lua/LuaUnsyncedCtrl.cpp:324](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L324)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.LoadSoundDef` {#fn-spring-loadsounddef}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.LoadSoundDef(soundfile: string) -> boolean success
```

Loads a SoundDefs file, the format is the same as in `gamedata/sounds.lua`.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `soundfile` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:777](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L777)

**Регистрация в C++:** `LuaUnsyncedCtrl::LoadSoundDef` — [rts/Lua/LuaIntro.cpp:163](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L163); `LuaUnsyncedCtrl::LoadSoundDef` — [rts/Lua/LuaMenu.cpp:174](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L174); `LoadSoundDef` — [rts/Lua/LuaUnsyncedCtrl.cpp:145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L145)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.Log` {#fn-spring-log}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.Log(section: string, logLevel: (LogLevel|LOG)?, ...: string) -> nil
```

Logs a message to the logfile/console.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `section` | `string` | да | — | Sets an arbitrary section. Level filtering can be applied per-section |
| 2 | `logLevel` | `(LogLevel\|LOG)?` | нет | — | (Default: `"notice"`) |
| 3 | `...` | `string` | нет | — | messages |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUtils.cpp:1474](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1474)

**Регистрация в C++:** `LuaUnsyncedCtrl::Log` — [rts/Lua/LuaIntro.cpp:161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L161); `LuaUnsyncedCtrl::Log` — [rts/Lua/LuaMenu.cpp:172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L172); `Log` — [rts/Lua/LuaUnsyncedCtrl.cpp:132](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L132)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MarkerAddLine` {#fn-spring-markeraddline}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MarkerAddLine(x1: number, y1: number, z1: number, x2: number, y2: number, z2: number, localOnly: boolean?, playerId: PlayerID?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x1` | `number` | да | — |  |
| 2 | `y1` | `number` | да | — |  |
| 3 | `z1` | `number` | да | — |  |
| 4 | `x2` | `number` | да | — |  |
| 5 | `y2` | `number` | да | — |  |
| 6 | `z2` | `number` | да | — |  |
| 7 | `localOnly` | `boolean?` | нет | `false` | (Default: `false`) |
| 8 | `playerId` | `PlayerID?` | нет | `gu->myPlayerNum` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4066](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4066)

**Регистрация в C++:** `MarkerAddLine` — [rts/Lua/LuaUnsyncedCtrl.cpp:299](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L299)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MarkerAddPoint` {#fn-spring-markeraddpoint}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MarkerAddPoint(x: number, y: number, z: number, text: string?, localOnly: boolean?, playerID: PlayerID?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |
| 4 | `text` | `string?` | нет | `""` | (Default: `""`) |
| 5 | `localOnly` | `boolean?` | нет | `true` |  |
| 6 | `playerID` | `PlayerID?` | нет | `gu->myPlayerNum` | Local labels pretend they are from this player |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4036](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4036)

**Регистрация в C++:** `MarkerAddPoint` — [rts/Lua/LuaUnsyncedCtrl.cpp:298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L298)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.MarkerErasePosition` {#fn-spring-markereraseposition}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.MarkerErasePosition(x: number, y: number, z: number, unused: nil, localOnly: boolean?, playerId: PlayerID?, alwaysErase: boolean?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |
| 4 | `unused` | `nil` | да | — | This argument is ignored. |
| 5 | `localOnly` | `boolean?` | нет | `false` | (Default: `false`) do not issue a network message, erase only for the current player |
| 6 | `playerId` | `PlayerID?` | нет | `gu->myPlayerNum` | when not specified it uses the issuer playerId |
| 7 | `alwaysErase` | `boolean?` | нет | `false` | (Default: `false`) erase any marker when `localOnly` and current player is spectating. Allows spectators to erase players markers locally |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4100)

**Регистрация в C++:** `MarkerErasePosition` — [rts/Lua/LuaUnsyncedCtrl.cpp:300](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L300)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.PauseDollyCamera` {#fn-spring-pausedollycamera}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.PauseDollyCamera(fraction: number?) -> nil
```

Pause Dolly Camera

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `fraction` | `number?` | нет | `-1` | Fraction of the total runtime to pause at, 0 to 1 inclusive. A null value pauses at current percent |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1349](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1349)

**Регистрация в C++:** `PauseDollyCamera` — [rts/Lua/LuaUnsyncedCtrl.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L158)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.PauseSoundStream` {#fn-spring-pausesoundstream}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.PauseSoundStream() -> nil
```

Pause any SoundStream currently running.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:944](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L944)

**Регистрация в C++:** `LuaUnsyncedCtrl::PauseSoundStream` — [rts/Lua/LuaIntro.cpp:168](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L168); `LuaUnsyncedCtrl::PauseSoundStream` — [rts/Lua/LuaMenu.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L179); `PauseSoundStream` — [rts/Lua/LuaUnsyncedCtrl.cpp:150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L150)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.Ping` {#fn-spring-ping}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.Ping(pingTag: integer?) -> nil
```

Send a ping request to the server

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `pingTag` | `integer?` | нет | `0` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:476](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L476)

**Регистрация в C++:** `Ping` — [rts/Lua/LuaUnsyncedCtrl.cpp:130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L130)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.PlaySoundFile` {#fn-spring-playsoundfile}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.PlaySoundFile(soundfile: string, volume: number?, posx: number?, posy: number?, posz: number?, speedx: number?, speedy: number?, speedz: number?, channel: SoundChannel?) -> boolean playSound
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `soundfile` | `string` | да | — |  |
| 2 | `volume` | `number?` | нет | `1.0f` | (Default: 1.0) optional; all following arguments are optional |
| 3 | `posx` | `number?` | нет | — | world position X (use with `posy` and `posz`, or omit all three) |
| 4 | `posy` | `number?` | нет | — |  |
| 5 | `posz` | `number?` | нет | — |  |
| 6 | `speedx` | `number?` | нет | — | velocity X (use with `speedy` and `speedz` after position, or omit all three) |
| 7 | `speedy` | `number?` | нет | — |  |
| 8 | `speedz` | `number?` | нет | — |  |
| 9 | `channel` | `SoundChannel?` | нет | — | (Default: `0\|"general"`) optional; parsed from the last argument index after position and speed triples |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `playSound` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:824](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L824)

**Регистрация в C++:** `LuaUnsyncedCtrl::PlaySoundFile` — [rts/Lua/LuaIntro.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L164); `LuaUnsyncedCtrl::PlaySoundFile` — [rts/Lua/LuaMenu.cpp:175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L175); `PlaySoundFile` — [rts/Lua/LuaUnsyncedCtrl.cpp:146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L146)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.PlaySoundStream` {#fn-spring-playsoundstream}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.PlaySoundStream(oggfile: string, volume: number?, enqueue: boolean?) -> boolean success
```

Allows to play an Ogg Vorbis (.OGG) and mp3 compressed sound file.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `oggfile` | `string` | да | — |  |
| 2 | `volume` | `number?` | нет | `1.0f` | (Default: 1.0) |
| 3 | `enqueue` | `boolean?` | нет | `false` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:908](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L908)

**Регистрация в C++:** `LuaUnsyncedCtrl::PlaySoundStream` — [rts/Lua/LuaIntro.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L166); `LuaUnsyncedCtrl::PlaySoundStream` — [rts/Lua/LuaMenu.cpp:177](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L177); `PlaySoundStream` — [rts/Lua/LuaUnsyncedCtrl.cpp:148](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L148)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.PreloadFeatureDefModel` {#fn-spring-preloadfeaturedefmodel}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.PreloadFeatureDefModel(featureDefID: FeatureDefID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureDefID` | `FeatureDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4910](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4910)

**Регистрация в C++:** `PreloadFeatureDefModel` — [rts/Lua/LuaUnsyncedCtrl.cpp:322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L322)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.PreloadSoundItem` {#fn-spring-preloadsounditem}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.PreloadSoundItem(name: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4926](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4926)

**Регистрация в C++:** `PreloadSoundItem` — [rts/Lua/LuaUnsyncedCtrl.cpp:323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L323)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.PreloadUnitDefModel` {#fn-spring-preloadunitdefmodel}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.PreloadUnitDefModel(unitDefID: UnitDefID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDefID` | `UnitDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4891](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4891)

**Регистрация в C++:** `PreloadUnitDefModel` — [rts/Lua/LuaUnsyncedCtrl.cpp:321](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L321)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.Quit` {#fn-spring-quit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.Quit() -> nil
```

Closes the application

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3460](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3460)

**Регистрация в C++:** `LuaUnsyncedCtrl::Quit` — [rts/Lua/LuaMenu.cpp:209](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L209); `Quit` — [rts/Lua/LuaUnsyncedCtrl.cpp:283](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L283)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.Reload` {#fn-spring-reload}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.Reload(startScript: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `startScript` | `string` | да | — | the CONTENT of the script.txt spring should use to start. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5477](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5477)

**Регистрация в C++:** `LuaUnsyncedCtrl::Reload` — [rts/Lua/LuaMenu.cpp:208](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L208); `Reload` — [rts/Lua/LuaUnsyncedCtrl.cpp:280](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L280)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ReplaceMouseCursor` {#fn-spring-replacemousecursor}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ReplaceMouseCursor(oldFileName: string, newFileName: string, hotSpotTopLeft: boolean?) -> boolean? assigned
```

Mass replace all occurrences of the cursor in all CursorCmds.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `oldFileName` | `string` | да | — |  |
| 2 | `newFileName` | `string` | да | — |  |
| 3 | `hotSpotTopLeft` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `assigned` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3116](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3116)

**Регистрация в C++:** `LuaUnsyncedCtrl::ReplaceMouseCursor` — [rts/Lua/LuaMenu.cpp:200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L200); `ReplaceMouseCursor` — [rts/Lua/LuaUnsyncedCtrl.cpp:189](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L189)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RequestStartPosition` {#fn-spring-requeststartposition}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.RequestStartPosition(x: number, y: number, z: number, ready??: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |
| 4 | `ready?` | `boolean` | нет | `playerHandler.Player(gu->myPlayerNum)->IsReadyToStart()` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:744](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L744)

**Регистрация в C++:** `RequestStartPosition` — [rts/Lua/LuaUnsyncedCtrl.cpp:350](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L350)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.Restart` {#fn-spring-restart}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.Restart(commandline_args: string, startScript: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `commandline_args` | `string` | да | — | commandline arguments passed to spring executable. |
| 2 | `startScript` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5487](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5487)

**Регистрация в C++:** `LuaUnsyncedCtrl::Restart` — [rts/Lua/LuaMenu.cpp:207](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L207); `Restart` — [rts/Lua/LuaUnsyncedCtrl.cpp:281](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L281)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ResumeDollyCamera` {#fn-spring-resumedollycamera}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ResumeDollyCamera() -> nil
```

Resume Dolly Camera

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1364](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1364)

**Регистрация в C++:** `ResumeDollyCamera` — [rts/Lua/LuaUnsyncedCtrl.cpp:159](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L159)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.RunDollyCamera` {#fn-spring-rundollycamera}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.RunDollyCamera(runtime: number) -> nil
```

Runs Dolly Camera

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `runtime` | `number` | да | — | Runtime in milliseconds. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1334](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1334)

**Регистрация в C++:** `RunDollyCamera` — [rts/Lua/LuaUnsyncedCtrl.cpp:157](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L157)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SDLSetTextInputRect` {#fn-spring-sdlsettextinputrect}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SDLSetTextInputRect(x: integer, y: integer, width: integer, height: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `integer` | да | — |  |
| 2 | `y` | `integer` | да | — |  |
| 3 | `width` | `integer` | да | — |  |
| 4 | `height` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5366)

**Регистрация в C++:** `LuaUnsyncedCtrl::SDLSetTextInputRect` — [rts/Lua/LuaMenu.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L212); `SDLSetTextInputRect` — [rts/Lua/LuaUnsyncedCtrl.cpp:341](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L341)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SDLStartTextInput` {#fn-spring-sdlstarttextinput}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SDLStartTextInput() -> nil
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5386)

**Регистрация в C++:** `LuaUnsyncedCtrl::SDLStartTextInput` — [rts/Lua/LuaMenu.cpp:213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L213); `SDLStartTextInput` — [rts/Lua/LuaUnsyncedCtrl.cpp:342](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L342)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SDLStopTextInput` {#fn-spring-sdlstoptextinput}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SDLStopTextInput() -> nil
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5397)

**Регистрация в C++:** `LuaUnsyncedCtrl::SDLStopTextInput` — [rts/Lua/LuaMenu.cpp:214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L214); `SDLStopTextInput` — [rts/Lua/LuaUnsyncedCtrl.cpp:343](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L343)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SelectUnit` {#fn-spring-selectunit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SelectUnit(unitID: UnitID?, append: boolean?) -> nil
```

Selects a single unit

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID?` | нет | — |  |
| 2 | `append` | `boolean?` | нет | `false` | (Default: `false`) Append to current selection. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1527](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1527)

**Регистрация в C++:** `SelectUnit` — [rts/Lua/LuaUnsyncedCtrl.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L171)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SelectUnitArray` {#fn-spring-selectunitarray}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SelectUnitArray(unitIDs: UnitID[], append: boolean?) -> nil
```

Selects multiple units, or appends to selection. Accepts a table with unitIDs as values

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitIDs` | `UnitID[]` | да | — | Table with unit IDs as values. |
| 2 | `append` | `boolean?` | нет | — | (Default: `false`) append to current selection |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1615](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1615)

**Регистрация в C++:** `SelectUnitArray` — [rts/Lua/LuaUnsyncedCtrl.cpp:173](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L173)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SelectUnitMap` {#fn-spring-selectunitmap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SelectUnitMap(unitMap: table<UnitID, any>, append: boolean?) -> nil
```

Selects multiple units, or appends to selection. Accepts a table with unitIDs as keys

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitMap` | `table<UnitID, any>` | да | — | Table with unit IDs as keys. |
| 2 | `append` | `boolean?` | нет | — | (Default: `false`) append to current selection |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1627](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1627)

**Регистрация в C++:** `SelectUnitMap` — [rts/Lua/LuaUnsyncedCtrl.cpp:172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L172)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendAllyChat` {#fn-spring-sendallychat}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendAllyChat(message: string) -> nil
```

Sends a chat message to the sender's ally team (if a spectator, to other spectators).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `message` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:608](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L608)

**Регистрация в C++:** `SendAllyChat` — [rts/Lua/LuaUnsyncedCtrl.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L141)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendCommands` {#fn-spring-sendcommands}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendCommands(commands: string[]) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `commands` | `string[]` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:508](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L508)

**Регистрация в C++:** `SendCommands` — [rts/Lua/LuaUnsyncedCtrl.cpp:249](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L249)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendCommands` {#fn-spring-sendcommands-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.SendCommands(command: string, ...: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `command` | `string` | да | — |  |
| 2 | `...` | `string` | нет | — | additional commands |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:513](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L513)

**Регистрация в C++:** `SendCommands` — [rts/Lua/LuaUnsyncedCtrl.cpp:249](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L249)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendLuaGaiaMsg` {#fn-spring-sendluagaiamsg}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendLuaGaiaMsg(message: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `message` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3859](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3859)

**Регистрация в C++:** `SendLuaGaiaMsg` — [rts/Lua/LuaUnsyncedCtrl.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L259)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
