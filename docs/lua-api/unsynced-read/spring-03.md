<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Unsynced Read API — GetScanSymbol — WorldToScreenCoords

Функции чтения несинхронизированного/клиентского состояния.

Страниц в группе: 3; функций на странице: 64.

Другие страницы группы: [ClearFeaturesPreviousDrawFlag — GetGroundDecalTexture](spring-01.md) · [GetGroundDecalTextureParams — GetReplayRecordingFilePath](spring-02.md)

---

### `Spring.GetScanSymbol` {#fn-spring-getscansymbol}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetScanSymbol(scanCode: integer) -> string scanCodeName, string scanCodeDefaultName
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `scanCode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `scanCodeName` |  |
| `string` | `scanCodeDefaultName` | name when there are not aliases |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4490](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4490)

**Регистрация в C++:** `LuaUnsyncedRead::GetScanSymbol` — [rts/Lua/LuaIntro.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L237); `LuaUnsyncedRead::GetScanSymbol` — [rts/Lua/LuaMenu.cpp:263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L263); `GetScanSymbol` — [rts/Lua/LuaUnsyncedRead.cpp:281](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L281)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSceneTargetInfo` {#fn-spring-getscenetargetinfo}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSceneTargetInfo() -> table sceneTargetInfo
```

State of the HDR scene target and its display pass.
`active` is "direct" or "hdr" this frame, `fallback` explains any substitution,
`revision` increases on every successful (re)allocation, `depthCopy` is
"blit", "shader" (stencil not copied) or "none", and `displayPass` is "engine", or "game"
when a `DrawSceneDisplay` call-in drew the last display pass.
The other fields are the settings in effect (`requested`, `colorFormat`, `depthFormat`,
`requestedDepthFormat`, `displayTransform`, `boundary`, `dither`,
`exposureEV`, `exposureLinear`), the target's `width`, `height` and `samples`, `stencilCopied`
and `allocationFailures`.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table` | `sceneTargetInfo` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2931](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2931)

**Регистрация в C++:** `GetSceneTargetInfo` — [rts/Lua/LuaUnsyncedRead.cpp:216](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L216)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetScreenGeometry` {#fn-spring-getscreengeometry}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetScreenGeometry(displayIndex: integer?, queryUsable: boolean?) -> integer screenSizeX, integer screenSizeY, integer screenPosX, integer screenPosY, integer windowBorderTop, integer windowBorderLeft, integer windowBorderBottom, integer windowBorderRight, integer? screenUsableSizeX, integer? screenUsableSizeY, integer? screenUsablePosX, integer? screenUsablePosY
```

Get screen geometry

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `displayIndex` | `integer?` | нет | `-1` | (Default: `-1`) |
| 2 | `queryUsable` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `screenSizeX` | in px |
| `integer` | `screenSizeY` | in px |
| `integer` | `screenPosX` | in px |
| `integer` | `screenPosY` | in px |
| `integer` | `windowBorderTop` | in px |
| `integer` | `windowBorderLeft` | in px |
| `integer` | `windowBorderBottom` | in px |
| `integer` | `windowBorderRight` | in px |
| `integer?` | `screenUsableSizeX` | in px |
| `integer?` | `screenUsableSizeY` | in px |
| `integer?` | `screenUsablePosX` | in px |
| `integer?` | `screenUsablePosY` | in px |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1037](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1037)

**Регистрация в C++:** `LuaUnsyncedRead::GetScreenGeometry` — [rts/Lua/LuaIntro.cpp:208](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L208); `LuaUnsyncedRead::GetScreenGeometry` — [rts/Lua/LuaMenu.cpp:231](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L231); `GetScreenGeometry` — [rts/Lua/LuaUnsyncedRead.cpp:136](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L136)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSelectedGroup` {#fn-spring-getselectedgroup}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSelectedGroup() -> GroupID groupID
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `GroupID` | `groupID` | -1 when no group selected |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4623](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4623)

**Регистрация в C++:** `GetSelectedGroup` — [rts/Lua/LuaUnsyncedRead.cpp:292](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L292)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSelectedUnits` {#fn-spring-getselectedunits}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSelectedUnits() -> UnitID[] unitIDs
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2791](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2791)

**Регистрация в C++:** `GetSelectedUnits` — [rts/Lua/LuaUnsyncedRead.cpp:207](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L207)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSelectedUnitsCount` {#fn-spring-getselectedunitscount}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSelectedUnitsCount() -> integer selectedUnitsCount
```

Returns the amount of selected units

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `selectedUnitsCount` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2833](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2833)

**Регистрация в C++:** `GetSelectedUnitsCount` — [rts/Lua/LuaUnsyncedRead.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L210)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSelectedUnitsCounts` {#fn-spring-getselectedunitscounts}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSelectedUnitsCounts() -> table<UnitDefID,integer> unitsCounts, integer countDefs
```

Get an aggregate count of selected units per unitDefID

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<UnitDefID,integer>` | `unitsCounts` |  |
| `integer` | `countDefs` | the number of unitDefIDs |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2817](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2817)

**Регистрация в C++:** `GetSelectedUnitsCounts` — [rts/Lua/LuaUnsyncedRead.cpp:209](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L209)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSelectedUnitsSorted` {#fn-spring-getselectedunitssorted}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSelectedUnitsSorted() -> table<UnitDefID,UnitID[]> unitsIDs, integer countDefs
```

Get selected units aggregated by unitDefID

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<UnitDefID,UnitID[]>` | `unitsIDs` |  |
| `integer` | `countDefs` | the number of unitDefIDs |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2802](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2802)

**Регистрация в C++:** `GetSelectedUnitsSorted` — [rts/Lua/LuaUnsyncedRead.cpp:208](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L208)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSelectionBox` {#fn-spring-getselectionbox}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSelectionBox() -> number? left, number? top, number? right, number? bottom
```

Get vertices from currently active selection box

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `left` |  |
| `number?` | `top` |  |
| `number?` | `right` |  |
| `number?` | `bottom` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1159](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1159)

**Регистрация в C++:** `GetSelectionBox` — [rts/Lua/LuaUnsyncedRead.cpp:140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L140)

**См. также:** `Spring.GetUnitsInScreenRectangle`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSoundDevices` {#fn-spring-getsounddevices}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSoundDevices() -> SoundDeviceSpec[] devices
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `SoundDeviceSpec[]` | `devices` | Sound devices. |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3686](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3686)

**Регистрация в C++:** `GetSoundDevices` — [rts/Lua/LuaUnsyncedRead.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L247)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSoundEffectParams` {#fn-spring-getsoundeffectparams}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSoundEffectParams() -> table? soundEffectParams
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table?` | `soundEffectParams` | `nil` on headless/no-sound builds or when EFX is unsupported. |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3720](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3720)

**Регистрация в C++:** `LuaUnsyncedRead::GetSoundEffectParams` — [rts/Lua/LuaIntro.cpp:223](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L223); `LuaUnsyncedRead::GetSoundEffectParams` — [rts/Lua/LuaMenu.cpp:248](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L248); `GetSoundEffectParams` — [rts/Lua/LuaUnsyncedRead.cpp:249](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L249)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSoundStreamTime` {#fn-spring-getsoundstreamtime}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSoundStreamTime() -> number playTime, number time
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `playTime` |  |
| `number` | `time` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3706](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3706)

**Регистрация в C++:** `LuaUnsyncedRead::GetSoundStreamTime` — [rts/Lua/LuaIntro.cpp:222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L222); `LuaUnsyncedRead::GetSoundStreamTime` — [rts/Lua/LuaMenu.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L247); `GetSoundStreamTime` — [rts/Lua/LuaUnsyncedRead.cpp:248](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L248)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSpectatingState` {#fn-spring-getspectatingstate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSpectatingState() -> boolean spectating, boolean spectatingFullView, boolean spectatingFullSelect
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `spectating` |  |
| `boolean` | `spectatingFullView` |  |
| `boolean` | `spectatingFullSelect` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2772](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2772)

**Регистрация в C++:** `LuaUnsyncedRead::GetSpectatingState` — [rts/Lua/LuaIntro.cpp:217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L217); `LuaUnsyncedRead::GetSpectatingState` — [rts/Lua/LuaMenu.cpp:242](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L242); `GetSpectatingState` — [rts/Lua/LuaUnsyncedRead.cpp:205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L205)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetSyncedGCInfo` {#fn-spring-getsyncedgcinfo}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetSyncedGCInfo(collectGC: boolean?) -> integer? GC
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `collectGC` | `boolean?` | нет | `false` | (Default: `false`) collect before returning metric |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `GC` | values are expressed in Kbytes: #bytes/2^10 |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5502](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5502)

**Регистрация в C++:** `GetSyncedGCInfo` — [rts/Lua/LuaUnsyncedRead.cpp:334](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L334)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamColor` {#fn-spring-getteamcolor}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamColor(teamID: TeamID) -> number? r, number? g, number? b, number? a
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `r` | factor from 0 to 1 |
| `number?` | `g` | factor from 0 to 1 |
| `number?` | `b` | factor from 0 to 1 |
| `number?` | `a` | factor from 0 to 1 |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3543](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3543)

**Регистрация в C++:** `LuaUnsyncedRead::GetTeamColor` — [rts/Lua/LuaIntro.cpp:211](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L211); `LuaUnsyncedRead::GetTeamColor` — [rts/Lua/LuaMenu.cpp:236](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L236); `GetTeamColor` — [rts/Lua/LuaUnsyncedRead.cpp:190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L190)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTeamOrigColor` {#fn-spring-getteamorigcolor}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTeamOrigColor(teamID: TeamID) -> number? r, number? g, number? b, number? a
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `r` | factor from 0 to 1 |
| `number?` | `g` | factor from 0 to 1 |
| `number?` | `b` | factor from 0 to 1 |
| `number?` | `a` | factor from 0 to 1 |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3570](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3570)

**Регистрация в C++:** `LuaUnsyncedRead::GetTeamOrigColor` — [rts/Lua/LuaIntro.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L212); `LuaUnsyncedRead::GetTeamOrigColor` — [rts/Lua/LuaMenu.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L237); `GetTeamOrigColor` — [rts/Lua/LuaUnsyncedRead.cpp:191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L191)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTimer` {#fn-spring-gettimer}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTimer() -> integer
```

Get a timer with millisecond resolution

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | — |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:779](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L779)

**Регистрация в C++:** `LuaUnsyncedRead::GetTimer` — [rts/Lua/LuaIntro.cpp:219](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L219); `LuaUnsyncedRead::GetTimer` — [rts/Lua/LuaMenu.cpp:244](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L244); `GetTimer` — [rts/Lua/LuaUnsyncedRead.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L237)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetTimerMicros` {#fn-spring-gettimermicros}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetTimerMicros() -> integer
```

Get a timer with microsecond resolution

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | — |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:791](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L791)

**Регистрация в C++:** `GetTimerMicros` — [rts/Lua/LuaUnsyncedRead.cpp:238](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L238)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUICommands` {#fn-spring-getuicommands}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
Spring.GetUICommands() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUICommand.cpp:21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUICommand.cpp#L21)

**Регистрация в C++:** `GetUICommands` — [rts/Lua/LuaUICommand.cpp:21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUICommand.cpp#L21)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitAlwaysUpdateMatrix` {#fn-spring-getunitalwaysupdatematrix}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitAlwaysUpdateMatrix(unitID: UnitID) -> boolean? alwaysUpdateMatrix
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `alwaysUpdateMatrix` | `nil` when unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1435](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1435)

**Регистрация в C++:** `GetUnitAlwaysUpdateMatrix` — [rts/Lua/LuaUnsyncedRead.cpp:160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L160)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitDrawFlag` {#fn-spring-getunitdrawflag}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitDrawFlag(unitID: UnitID) -> number? drawFlag
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `drawFlag` | `nil` when unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1452](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1452)

**Регистрация в C++:** `GetUnitDrawFlag` — [rts/Lua/LuaUnsyncedRead.cpp:161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L161)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitEngineDrawMask` {#fn-spring-getunitenginedrawmask}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitEngineDrawMask(unitID: UnitID) -> boolean? drawMask
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `drawMask` | `nil` when unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1424](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1424)

**Регистрация в C++:** `GetUnitEngineDrawMask` — [rts/Lua/LuaUnsyncedRead.cpp:156](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L156)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitGroup` {#fn-spring-getunitgroup}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitGroup(unitID: UnitID) -> GroupID? groupID
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `GroupID?` | `groupID` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4635](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4635)

**Регистрация в C++:** `GetUnitGroup` — [rts/Lua/LuaUnsyncedRead.cpp:290](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L290)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitIcon` {#fn-spring-getuniticon}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitIcon(unitID: UnitID) -> string iconName
```

Get unit icon name

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `iconName` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1636](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1636)

**Регистрация в C++:** `GetUnitIcon` — [rts/Lua/LuaUnsyncedRead.cpp:330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L330)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitIconData` {#fn-spring-getuniticondata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitIconData(unitID: UnitID, fullData: boolean?) -> IconData? `nil`
```

Get unit icon data

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `fullData` | `boolean?` | нет | `false` | (Default: false) Whether additional information about the icon is returned, otherwise only `name` and `atlasTexCoords` are returned |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `IconData?` | `` `nil` `` | if unit is not found or unit currentIconIndex is invalid |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1614](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1614)

**Регистрация в C++:** `GetUnitIconData` — [rts/Lua/LuaUnsyncedRead.cpp:329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L329)

**См. также:** `Spring.GetIconData`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitLuaDraw` {#fn-spring-getunitluadraw}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitLuaDraw(unitID: UnitID) -> boolean? draw
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `draw` | nil when unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1402](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1402)

**Регистрация в C++:** `GetUnitLuaDraw` — [rts/Lua/LuaUnsyncedRead.cpp:154](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L154)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitNoDraw` {#fn-spring-getunitnodraw}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitNoDraw(unitID: UnitID) -> boolean? noDraw
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `noDraw` | `nil` when unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1413](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1413)

**Регистрация в C++:** `GetUnitNoDraw` — [rts/Lua/LuaUnsyncedRead.cpp:155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L155)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitNoGroup` {#fn-spring-getunitnogroup}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitNoGroup(unitID: UnitID) -> boolean? noGroup
```

Check if a unit is not allowed to be added to a group by a player.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `noGroup` | `true` if the unit is not allowed to be added to a group, `false` if it is allowed to be added to a group, or `nil` when `unitID` is not valid. |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1486](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1486)

**Регистрация в C++:** `GetUnitNoGroup` — [rts/Lua/LuaUnsyncedRead.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L158)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitNoMinimap` {#fn-spring-getunitnominimap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitNoMinimap(unitID: UnitID) -> boolean? noMinimap
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `noMinimap` | `nil` when unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1469](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1469)

**Регистрация в C++:** `GetUnitNoMinimap` — [rts/Lua/LuaUnsyncedRead.cpp:157](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L157)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitNoSelect` {#fn-spring-getunitnoselect}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitNoSelect(unitID: UnitID) -> boolean? noSelect
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `noSelect` | `nil` when `unitID` cannot be parsed. |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1504](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1504)

**Регистрация в C++:** `GetUnitNoSelect` — [rts/Lua/LuaUnsyncedRead.cpp:159](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L159)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitPaletteIndex` {#fn-spring-getunitpaletteindex}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitPaletteIndex(unitID: UnitID) -> integer? customIndex
```

Returns the custom palette index for a unit, or nil if using team color.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `customIndex` | [0..MAX_CUSTOM_COLORS) if unit uses a custom color, nil if using team color |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3617](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3617)

**Регистрация в C++:** `GetUnitPaletteIndex` — [rts/Lua/LuaUnsyncedRead.cpp:194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L194)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitSelectionVolumeData` {#fn-spring-getunitselectionvolumedata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitSelectionVolumeData(unitID: UnitID) -> number? scaleX, number scaleY, number scaleZ, number offsetX, number offsetY, number offsetZ, integer volumeType, integer useContHitTest, integer getPrimaryAxis, boolean ignoreHits
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `scaleX` | nil when unitID cannot be parsed |
| `number` | `scaleY` |  |
| `number` | `scaleZ` |  |
| `number` | `offsetX` |  |
| `number` | `offsetY` |  |
| `number` | `offsetZ` |  |
| `integer` | `volumeType` |  |
| `integer` | `useContHitTest` |  |
| `integer` | `getPrimaryAxis` |  |
| `boolean` | `ignoreHits` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1707](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1707)

**Регистрация в C++:** `GetUnitSelectionVolumeData` — [rts/Lua/LuaUnsyncedRead.cpp:162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L162)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitsInScreenRectangle` {#fn-spring-getunitsinscreenrectangle}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitsInScreenRectangle(left: number, top: number, right: number, bottom: number, allegiance: integer?) -> UnitID[]? unitIDs
```

Get units inside a rectangle area on the map

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `left` | `number` | да | — |  |
| 2 | `top` | `number` | да | — |  |
| 3 | `right` | `number` | да | — |  |
| 4 | `bottom` | `number` | да | — |  |
| 5 | `allegiance` | `integer?` | нет | — | (Default: `-1`) teamID when > 0, when < 0 one of AllUnits = -1, MyUnits = -2, AllyUnits = -3, EnemyUnits = -4 |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]?` | `unitIDs` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2592](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2592)

**Регистрация в C++:** `GetUnitsInScreenRectangle` — [rts/Lua/LuaUnsyncedRead.cpp:187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L187)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitTransformMatrix` {#fn-spring-getunittransformmatrix}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitTransformMatrix(unitID: UnitID) -> nil #
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | `#` | when unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1850](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1850)

**Регистрация в C++:** `GetUnitTransformMatrix` — [rts/Lua/LuaUnsyncedRead.cpp:170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L170)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitTransformMatrix` {#fn-spring-getunittransformmatrix-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.GetUnitTransformMatrix(unitID: UnitID) -> number m11, number m12, number m13, number m14, number m21, number m22, number m23, number m24, number m31, number m32, number m33, number m34, number m41, number m42, number m43, number m44
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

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

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1856](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1856)

**Регистрация в C++:** `GetUnitTransformMatrix` — [rts/Lua/LuaUnsyncedRead.cpp:170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L170)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetUnitViewPosition` {#fn-spring-getunitviewposition}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetUnitViewPosition(unitID: UnitID, midPos: boolean?) -> number? x, number y, number z
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `midPos` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `x` | nil when unitID cannot be parsed |
| `number` | `y` |  |
| `number` | `z` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2044](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2044)

**Регистрация в C++:** `GetUnitViewPosition` — [rts/Lua/LuaUnsyncedRead.cpp:173](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L173)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetVideoCapturingMode` {#fn-spring-getvideocapturingmode}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetVideoCapturingMode() -> boolean allowRecord
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allowRecord` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1312](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1312)

**Регистрация в C++:** `GetVideoCapturingMode` — [rts/Lua/LuaUnsyncedRead.cpp:128](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L128)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetVidMemUsage` {#fn-spring-getvidmemusage}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetVidMemUsage() -> number usedMem, number availableMem
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `usedMem` | in MB |
| `number` | `availableMem` | in MB |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:725](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L725)

**Регистрация в C++:** `GetVidMemUsage` — [rts/Lua/LuaUnsyncedRead.cpp:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L121)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetViewGeometry` {#fn-spring-getviewgeometry}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetViewGeometry() -> integer viewSizeX, integer viewSizeY, integer viewPosX, integer viewPosY
```

Get main view geometry (map and game rendering)

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `viewSizeX` | in px |
| `integer` | `viewSizeY` | in px |
| `integer` | `viewPosX` | offset from leftmost screen left border in px |
| `integer` | `viewPosY` | offset from bottommost screen bottom border in px |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:946](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L946)

**Регистрация в C++:** `LuaUnsyncedRead::GetViewGeometry` — [rts/Lua/LuaIntro.cpp:206](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L206); `LuaUnsyncedRead::GetViewGeometry` — [rts/Lua/LuaMenu.cpp:229](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L229); `GetViewGeometry` — [rts/Lua/LuaUnsyncedRead.cpp:132](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L132)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetVisibleFeatures` {#fn-spring-getvisiblefeatures}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetVisibleFeatures(teamID: TeamID?, radius: number?, icons: boolean?, geos: boolean?) -> FeatureID[]? featureIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID?` | нет | `-1` | (Default: `-1`) |
| 2 | `radius` | `number?` | нет | — | (Default: `30`) |
| 3 | `icons` | `boolean?` | нет | `true` | (Default: `true`) |
| 4 | `geos` | `boolean?` | нет | `true` | (Default: `true`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID[]?` | `featureIDs` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2237)

**Регистрация в C++:** `GetVisibleFeatures` — [rts/Lua/LuaUnsyncedRead.cpp:176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L176)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetVisibleProjectiles` {#fn-spring-getvisibleprojectiles}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetVisibleProjectiles(allyTeamID: AllyTeamID?, addSyncedProjectiles: boolean?, addWeaponProjectiles: boolean?, addPieceProjectiles: boolean?) -> ProjectileID[]? projectileIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `allyTeamID` | `AllyTeamID?` | нет | `-1` | (Default: `-1`) |
| 2 | `addSyncedProjectiles` | `boolean?` | нет | `true` | (Default: `true`) |
| 3 | `addWeaponProjectiles` | `boolean?` | нет | `true` | (Default: `true`) |
| 4 | `addPieceProjectiles` | `boolean?` | нет | `true` | (Default: `true`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `ProjectileID[]?` | `projectileIDs` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2318](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2318)

**Регистрация в C++:** `GetVisibleProjectiles` — [rts/Lua/LuaUnsyncedRead.cpp:177](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L177)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetVisibleUnits` {#fn-spring-getvisibleunits}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetVisibleUnits(teamID: TeamID?, radius: number?, icons: boolean?) -> UnitID[]? unitIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID?` | нет | `-1` | (Default: `-1`) |
| 2 | `radius` | `number?` | нет | — | (Default: `30`) |
| 3 | `icons` | `boolean?` | нет | `true` | (Default: `true`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]?` | `unitIDs` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2139](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2139)

**Регистрация в C++:** `GetVisibleUnits` — [rts/Lua/LuaUnsyncedRead.cpp:175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L175)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetWaterMode` {#fn-spring-getwatermode}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetWaterMode() -> integer waterRendererID, string waterRendererName
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `waterRendererID` |  |
| `string` | `waterRendererName` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2915](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2915)

**Регистрация в C++:** `GetWaterMode` — [rts/Lua/LuaUnsyncedRead.cpp:215](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L215)

**См. также:** `rts/Rendering/Env/IWater.h`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetWindowDisplayMode` {#fn-spring-getwindowdisplaymode}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetWindowDisplayMode() -> integer width, integer height, integer bits, integer refresh
```

Get main window display mode

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `width` | in px |
| `integer` | `height` | in px |
| `integer` | `bits` | per pixel |
| `integer` | `refresh` | rate in Hz |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1014](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1014)

**Регистрация в C++:** `GetWindowDisplayMode` — [rts/Lua/LuaUnsyncedRead.cpp:135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L135)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetWindowGeometry` {#fn-spring-getwindowgeometry}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetWindowGeometry() -> integer winSizeX, integer winSizeY, integer winPosX, integer winPosY, integer windowBorderTop, integer windowBorderLeft, integer windowBorderBottom, integer windowBorderRight
```

Get main window geometry

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `winSizeX` | in px |
| `integer` | `winSizeY` | in px |
| `integer` | `winPosX` | in px |
| `integer` | `winPosY` | in px |
| `integer` | `windowBorderTop` | in px |
| `integer` | `windowBorderLeft` | in px |
| `integer` | `windowBorderBottom` | in px |
| `integer` | `windowBorderRight` | in px |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:984](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L984)

**Регистрация в C++:** `LuaUnsyncedRead::GetWindowGeometry` — [rts/Lua/LuaIntro.cpp:207](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L207); `LuaUnsyncedRead::GetWindowGeometry` — [rts/Lua/LuaMenu.cpp:230](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L230); `GetWindowGeometry` — [rts/Lua/LuaUnsyncedRead.cpp:134](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L134)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.HaveAdvShading` {#fn-spring-haveadvshading}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.HaveAdvShading() -> boolean useAdvShading, boolean groundUseAdvShading
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `useAdvShading` |  |
| `boolean` | `groundUseAdvShading` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2901](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2901)

**Регистрация в C++:** `HaveAdvShading` — [rts/Lua/LuaUnsyncedRead.cpp:214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L214)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.HaveShadows` {#fn-spring-haveshadows}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.HaveShadows() -> boolean shadowsLoaded
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `shadowsLoaded` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2889](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2889)

**Регистрация в C++:** `HaveShadows` — [rts/Lua/LuaUnsyncedRead.cpp:213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L213)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsAABBInView` {#fn-spring-isaabbinview}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsAABBInView(minX: number, minY: number, minZ: number, maxX: number, maxY: number, maxZ: number) -> boolean inView
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `minX` | `number` | да | — |  |
| 2 | `minY` | `number` | да | — |  |
| 3 | `minZ` | `number` | да | — |  |
| 4 | `maxX` | `number` | да | — |  |
| 5 | `maxY` | `number` | да | — |  |
| 6 | `maxZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inView` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1994](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1994)

**Регистрация в C++:** `IsAABBInView` — [rts/Lua/LuaUnsyncedRead.cpp:145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L145)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsAboveMiniMap` {#fn-spring-isaboveminimap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsAboveMiniMap(x: integer, y: integer) -> boolean isAbove
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `integer` | да | — |  |
| 2 | `y` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `isAbove` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1205)

**Регистрация в C++:** `IsAboveMiniMap` — [rts/Lua/LuaUnsyncedRead.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L141)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsBackgroundWindow` {#fn-spring-isbackgroundwindow}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsBackgroundWindow() -> boolean
```

Whether the engine was started with `--background-window`.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2875](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2875)

**Регистрация в C++:** `IsBackgroundWindow` — [rts/Lua/LuaUnsyncedRead.cpp:143](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L143)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsGUIHidden` {#fn-spring-isguihidden}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsGUIHidden() -> boolean
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (unsynced), LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2863](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2863)

**Регистрация в C++:** `LuaUnsyncedRead::IsGUIHidden` — [rts/Lua/LuaMenu.cpp:234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L234); `IsGUIHidden` — [rts/Lua/LuaUnsyncedRead.cpp:142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L142)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsReplay` {#fn-spring-isreplay}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsReplay() -> boolean isReplay
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `isReplay` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:496](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L496)

**Регистрация в C++:** `LuaUnsyncedRead::IsReplay` — [rts/Lua/LuaIntro.cpp:204](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L204); `IsReplay` — [rts/Lua/LuaUnsyncedRead.cpp:109](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L109)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsSphereInView` {#fn-spring-issphereinview}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsSphereInView(posX: number, posY: number, posZ: number, radius: number?) -> boolean inView
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `posX` | `number` | да | — |  |
| 2 | `posY` | `number` | да | — |  |
| 3 | `posZ` | `number` | да | — |  |
| 4 | `radius` | `number?` | нет | — | (Default: `0`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `inView` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2023](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2023)

**Регистрация в C++:** `IsSphereInView` — [rts/Lua/LuaUnsyncedRead.cpp:146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L146)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsUnitAllied` {#fn-spring-isunitallied}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsUnitAllied(unitID: UnitID) -> boolean? isAllied
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `isAllied` | nil with unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1360)

**Регистрация в C++:** `IsUnitAllied` — [rts/Lua/LuaUnsyncedRead.cpp:148](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L148)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsUnitIcon` {#fn-spring-isuniticon}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsUnitIcon(unitID: UnitID) -> boolean? isUnitIcon
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `isUnitIcon` | nil when unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1976](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1976)

**Регистрация в C++:** `IsUnitIcon` — [rts/Lua/LuaUnsyncedRead.cpp:151](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L151)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsUnitInView` {#fn-spring-isunitinview}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsUnitInView(unitID: UnitID) -> boolean? inView
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `inView` | nil when unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1916](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1916)

**Регистрация в C++:** `IsUnitInView` — [rts/Lua/LuaUnsyncedRead.cpp:149](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L149)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsUnitSelected` {#fn-spring-isunitselected}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsUnitSelected(unitID: UnitID) -> boolean? isSelected
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `isSelected` | nil when unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1384)

**Регистрация в C++:** `IsUnitSelected` — [rts/Lua/LuaUnsyncedRead.cpp:152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L152)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsUnitVisible` {#fn-spring-isunitvisible}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsUnitVisible(unitID: UnitID, radius: number?, checkIcon: boolean) -> boolean? isVisible
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `radius` | `number?` | нет | `unit->radius` | unitRadius when not specified |
| 3 | `checkIcon` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `isVisible` | nil when unitID cannot be parsed |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1934](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1934)

**Регистрация в C++:** `IsUnitVisible` — [rts/Lua/LuaUnsyncedRead.cpp:150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L150)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.IsUserWriting` {#fn-spring-isuserwriting}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.IsUserWriting() -> boolean
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:4223](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4223)

**Регистрация в C++:** `IsUserWriting` — [rts/Lua/LuaUnsyncedRead.cpp:288](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L288)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SolveNURBSCurve` {#fn-spring-solvenurbscurve}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SolveNURBSCurve(degree: integer, controlPoints: number[], knots: number[], segments: integer) -> number[] points
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `degree` | `integer` | да | — | Degree of the curve. |
| 2 | `controlPoints` | `number[]` | да | — | Flat array of `x, y, z, weight` quadruples; its length must be a multiple of 4. |
| 3 | `knots` | `number[]` | да | — | Knot vector. |
| 4 | `segments` | `integer` | да | — | Number of segments to evaluate. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number[]` | `points` | Flat array of `x, y, z` triples along the curve. |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:5529](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5529)

**Регистрация в C++:** `SolveNURBSCurve` — [rts/Lua/LuaUnsyncedRead.cpp:335](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L335)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TestDisplayTransforms` {#fn-spring-testdisplaytransforms}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TestDisplayTransforms() -> table result
```

Runs a 0..64 brightness ramp through every display curve on the GPU and compares it with the CPU reference.
`pass` needs every value within two half-float steps and finite, and the gray row monotonic.
The first call builds the display pass programs.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table` | `result` | fields ran, pass, samples, maxError, worstTransform, failure |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:2988](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2988)

**Регистрация в C++:** `TestDisplayTransforms` — [rts/Lua/LuaUnsyncedRead.cpp:218](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L218)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.TraceScreenRay` {#fn-spring-tracescreenray}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.TraceScreenRay(screenX: integer, screenY: integer, onlyCoords: boolean?, useMinimap: boolean?, includeSky: boolean?, ignoreWater: boolean?, heightOffset: number?) -> string? description, UnitID|FeatureID|string|xyz|nil unitID, FeatureID|string|nil featureID, xyz? coords
```

Get information about a ray traced from screen to world position

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `screenX` | `integer` | да | — | position on x axis in mouse coordinates (origin on left border of view) |
| 2 | `screenY` | `integer` | да | — | position on y axis in mouse coordinates (origin on top border of view) |
| 3 | `onlyCoords` | `boolean?` | нет | — | (Default: `false`) return only description (1st return value) and coordinates (2nd return value) |
| 4 | `useMinimap` | `boolean?` | нет | — | (Default: `false`) if position arguments are contained by minimap, use the minimap corresponding world position |
| 5 | `includeSky` | `boolean?` | нет | — | (Default: `false`) |
| 6 | `ignoreWater` | `boolean?` | нет | — | (Default: `false`) |
| 7 | `heightOffset` | `number?` | нет | — | (Default: `0`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | `description` | of traced position |
| `UnitID\|FeatureID\|string\|xyz\|nil` | `unitID` | or feature, position triple when onlyCoords=true |
| `FeatureID\|string\|nil` | `featureID` | or ground |
| `xyz?` | `coords` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3362](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3362)

**Регистрация в C++:** `TraceScreenRay` — [rts/Lua/LuaUnsyncedRead.cpp:234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L234)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.UnitIconGetDraw` {#fn-spring-uniticongetdraw}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.UnitIconGetDraw(unitID: UnitID) -> boolean? drawIcon
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `drawIcon` | `true` if icon is being drawn, `nil` when unitID is invalid, otherwise `false`. |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:1522](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1522)

**Регистрация в C++:** `UnitIconGetDraw` — [rts/Lua/LuaUnsyncedRead.cpp:328](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L328)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.WorldToScreenCoords` {#fn-spring-worldtoscreencoords}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.WorldToScreenCoords(x: number, y: number, z: number) -> number viewPortX, number viewPortY, number viewPortZ
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `viewPortX` |  |
| `number` | `viewPortY` |  |
| `number` | `viewPortZ` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedRead.cpp:3339](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3339)

**Регистрация в C++:** `WorldToScreenCoords` — [rts/Lua/LuaUnsyncedRead.cpp:233](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L233)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
