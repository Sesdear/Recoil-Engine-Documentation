<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Synced Read API — AreHelperAIsEnabled — GetGroundHeight

Функции чтения синхронизированного состояния (LuaRules/Gaia synced, а также доступные в других контекстах через общие модули).

Страниц в группе: 4; функций на странице: 72.

Другие страницы группы: [GetGroundInfo — GetUnitArmored](spring-02.md) · [GetUnitArrayCentroid — GetUnitScriptPiece](spring-03.md) · [GetUnitScriptPiece — ValidUnitID](spring-04.md)

---

### `Spring.AreHelperAIsEnabled` {#fn-spring-arehelperaisenabled}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AreHelperAIsEnabled() -> boolean enabled
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:865](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L865)

**Регистрация в C++:** `LuaSyncedRead::AreHelperAIsEnabled` — [rts/Lua/LuaIntro.cpp:253](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L253); `AreHelperAIsEnabled` — [rts/Lua/LuaSyncedRead.cpp:120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L120)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ArePlayersAllied` {#fn-spring-areplayersallied}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ArePlayersAllied(playerID1: PlayerID, playerID2: PlayerID) -> boolean?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID1` | `PlayerID` | да | — |  |
| 2 | `playerID2` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2393](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2393)

**Регистрация в C++:** `LuaSyncedRead::ArePlayersAllied` — [rts/Lua/LuaIntro.cpp:278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L278); `ArePlayersAllied` — [rts/Lua/LuaSyncedRead.cpp:177](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L177)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.AreTeamsAllied` {#fn-spring-areteamsallied}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.AreTeamsAllied(teamID1: TeamID, teamID2: TeamID) -> boolean?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID1` | `TeamID` | да | — |  |
| 2 | `teamID2` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2373](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2373)

**Регистрация в C++:** `LuaSyncedRead::AreTeamsAllied` — [rts/Lua/LuaIntro.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L277); `AreTeamsAllied` — [rts/Lua/LuaSyncedRead.cpp:176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L176)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.ClosestBuildPos` {#fn-spring-closestbuildpos}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.ClosestBuildPos(teamID: TeamID, unitDefID: UnitDefID, posX: number, posY: number, posZ: number, searchRadius: number, minDistance: number, buildFacing: number) -> number buildPosX, number buildPosY, number buildPosZ
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `posX` | `number` | да | — |  |
| 4 | `posY` | `number` | да | — |  |
| 5 | `posZ` | `number` | да | — |  |
| 6 | `searchRadius` | `number` | да | — |  |
| 7 | `minDistance` | `number` | да | — |  |
| 8 | `buildFacing` | `number` | да | — | one of SOUTH = 0, EAST = 1, NORTH = 2, WEST  = 3 |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `buildPosX` |  |
| `number` | `buildPosY` |  |
| `number` | `buildPosZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8359](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8359)

**Регистрация в C++:** `ClosestBuildPos` — [rts/Lua/LuaSyncedRead.cpp:374](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L374)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.FindUnitCmdDesc` {#fn-spring-findunitcmddesc}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.FindUnitCmdDesc(unitID: UnitID, cmdID: integer) -> integer?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `cmdID` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6890](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6890)

**Регистрация в C++:** `FindUnitCmdDesc` — [rts/Lua/LuaSyncedRead.cpp:303](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L303)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.FixedAllies` {#fn-spring-fixedallies}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.FixedAllies() -> boolean? enabled
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `enabled` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:878](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L878)

**Регистрация в C++:** `LuaSyncedRead::FixedAllies` — [rts/Lua/LuaIntro.cpp:254](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L254); `FixedAllies` — [rts/Lua/LuaSyncedRead.cpp:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L121)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.FreePathNodeCostsArray` {#fn-spring-freepathnodecostsarray}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.FreePathNodeCostsArray(overlayIndex: integer) -> boolean success
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `overlayIndex` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `success` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaPathFinder.cpp:304](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L304)

**Регистрация в C++:** `FreePathNodeCostsArray` — [rts/Lua/LuaPathFinder.cpp:67](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L67)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetAIInfo` {#fn-spring-getaiinfo}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetAIInfo(teamID: TeamID) -> integer skirmishAIID, string name, PlayerID hostingPlayerID, string shortName, string version, table<string,string> options
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `skirmishAIID` |  |
| `string` | `name` |  |
| `PlayerID` | `hostingPlayerID` |  |
| `string` | `shortName` | When synced `"SYNCED_NOSHORTNAME"`, otherwise the AI shortname or `"UNKNOWN"`. |
| `string` | `version` | When synced `"SYNCED_NOVERSION"`, otherwise the AI version or `"UNKNOWN"`. |
| `table<string,string>` | `options` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2288](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2288)

**Регистрация в C++:** `LuaSyncedRead::GetAIInfo` — [rts/Lua/LuaIntro.cpp:271](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L271); `GetAIInfo` — [rts/Lua/LuaSyncedRead.cpp:161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L161)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetAllFeatures` {#fn-spring-getallfeatures}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetAllFeatures() -> FeatureID[] featureIDs
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID[]` | `featureIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6932](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6932)

**Регистрация в C++:** `GetAllFeatures` — [rts/Lua/LuaSyncedRead.cpp:310](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L310)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetAllProjectiles` {#fn-spring-getallprojectiles}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetAllProjectiles(excludeWeaponProjectiles: boolean?, excludePieceProjectiles: boolean?) -> ProjectileID[] projectileIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `excludeWeaponProjectiles` | `boolean?` | нет | `false` | (Default: `false`) |
| 2 | `excludePieceProjectiles` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `ProjectileID[]` | `projectileIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3584](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3584)

**Регистрация в C++:** `GetAllProjectiles` — [rts/Lua/LuaSyncedRead.cpp:204](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L204)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetAllUnits` {#fn-spring-getallunits}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetAllUnits() -> UnitID[] unitIDs
```

Get a list of all unitIDs

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID[]` | `unitIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2429](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2429)

**Регистрация в C++:** `GetAllUnits` — [rts/Lua/LuaSyncedRead.cpp:182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L182)

**См. также:** `UnsyncedRead.GetVisibleUnits`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetAllyTeamInfo` {#fn-spring-getallyteaminfo}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetAllyTeamInfo(allyTeamID: AllyTeamID) -> table<string,string>?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `allyTeamID` | `AllyTeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<string,string>?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:2347](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2347)

**Регистрация в C++:** `LuaSyncedRead::GetAllyTeamInfo` — [rts/Lua/LuaIntro.cpp:276](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L276); `GetAllyTeamInfo` — [rts/Lua/LuaSyncedRead.cpp:175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L175)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetAllyTeamList` {#fn-spring-getallyteamlist}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetAllyTeamList() -> AllyTeamID[] allyTeamIDs
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `AllyTeamID[]` | `allyTeamIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1638](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1638)

**Регистрация в C++:** `LuaSyncedRead::GetAllyTeamList` — [rts/Lua/LuaIntro.cpp:268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L268); `GetAllyTeamList` — [rts/Lua/LuaSyncedRead.cpp:157](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L157)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetAllyTeamStartBox` {#fn-spring-getallyteamstartbox}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetAllyTeamStartBox(allyID: AllyTeamID) -> number? xMin, number? zMin, number? xMax, number? zMax
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `allyID` | `AllyTeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `xMin` |  |
| `number?` | `zMin` |  |
| `number?` | `xMax` |  |
| `number?` | `zMax` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1552](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1552)

**Регистрация в C++:** `LuaSyncedRead::GetAllyTeamStartBox` — [rts/Lua/LuaIntro.cpp:263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L263); `GetAllyTeamStartBox` — [rts/Lua/LuaSyncedRead.cpp:151](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L151)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetCEGID` {#fn-spring-getcegid}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetCEGID() -> integer cegID
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `cegID` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6111)

**Регистрация в C++:** `GetCEGID` — [rts/Lua/LuaSyncedRead.cpp:308](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L308)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetClosestEnemyUnit` {#fn-spring-getclosestenemyunit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetClosestEnemyUnit(x: number, y: number, z: number, range: number?, allyTeamID: AllyTeamID?, useLOS: boolean?, sphereDistTest: boolean?, checkSightDist: boolean?) -> UnitID? unitID
```

Returns the enemy unit closest to a position.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — | x coordinate of query position |
| 2 | `y` | `number` | да | — | y coordinate of query position |
| 3 | `z` | `number` | да | — | z coordinate of query position |
| 4 | `range` | `number?` | нет | `1.0e9f` | (Default: `1.0e9`) |
| 5 | `allyTeamID` | `AllyTeamID?` | нет | — | whose enemies to consider, always own in non-full-read contexts |
| 6 | `useLOS` | `boolean?` | нет | `true` | (Default: true) requires LOS/radar visibility or not. Always true in non-full-read contexts |
| 7 | `sphereDistTest` | `boolean?` | нет | `false` | (Default: `false`) For non-LOS mode only. Determines if using spherical(3D, includes target radius) or cylindrical(2D) search |
| 8 | `checkSightDist` | `boolean?` | нет | `false` | (Default: `false`) For non-LOS mode only. Determine if during filter process, if candidate distance to be within candidate LOS radius |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `UnitID?` | `unitID` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3380](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3380)

**Регистрация в C++:** `GetClosestEnemyUnit` — [rts/Lua/LuaSyncedRead.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L210)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetClosestValidPosition` {#fn-spring-getclosestvalidposition}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
Spring.GetClosestValidPosition() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L384)

**Регистрация в C++:** `GetClosestValidPosition` — [rts/Lua/LuaSyncedRead.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L384)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetCommandQueue` {#fn-spring-getcommandqueue}

**call-out** · **VERIFIED_SOURCE** · **deprecated**

```lua
Spring.GetCommandQueue(unitID: UnitID, count: integer) -> Command[] commands
```

Get the commands for a unit.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `count` | `integer` | да | — | Number of commands to return, `-1` returns all commands, `0` returns command count. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `Command[]` | `commands` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6719](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6719)

**Регистрация в C++:** `GetCommandQueue` — [rts/Lua/LuaSyncedRead.cpp:298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L298)

!!! warning "Deprecated"
    Use Spring.GetUnitCommands instead.

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetCommandQueue` {#fn-spring-getcommandqueue-2}

**call-out** · **VERIFIED_SOURCE** · **deprecated** · **перегрузка 2**

```lua
Spring.GetCommandQueue(unitID: UnitID, count: 0) -> integer cmdCount
```

Get the count of commands for a unit.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `count` | `0` | да | — | Returns the number of commands in the units queue. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `cmdCount` | The number of commands in the unit queue. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6731](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6731)

**Регистрация в C++:** `GetCommandQueue` — [rts/Lua/LuaSyncedRead.cpp:298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L298)

!!! warning "Deprecated"
    Use Spring.GetUnitCommandCount instead.

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFacingFromHeading` {#fn-spring-getfacingfromheading}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFacingFromHeading(heading: integer) -> FacingInteger facing
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `heading` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `FacingInteger` | `facing` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1426](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1426)

**Регистрация в C++:** `GetFacingFromHeading` — [rts/Lua/LuaSyncedRead.cpp:147](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L147)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFactoryBuggerOff` {#fn-spring-getfactorybuggeroff}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFactoryBuggerOff(unitID: UnitID) -> boolean? boPerform, number boOffset, number boRadius, number boRelHeading, boolean boSherical, boolean boForced
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `boPerform` | `nil` if the unit does not exist or is not a factory. |
| `number` | `boOffset` |  |
| `number` | `boRadius` |  |
| `number` | `boRelHeading` |  |
| `boolean` | `boSherical` |  |
| `boolean` | `boForced` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6597](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6597)

**Регистрация в C++:** `GetFactoryBuggerOff` — [rts/Lua/LuaSyncedRead.cpp:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L296)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFactoryCommandCount` {#fn-spring-getfactorycommandcount}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFactoryCommandCount(unitID: UnitID) -> integer cmdCount
```

Get the number of commands in a factory queue.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `cmdCount` | The number of commands in the factory queue. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6567](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6567)

**Регистрация в C++:** `GetFactoryCommandCount` — [rts/Lua/LuaSyncedRead.cpp:293](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L293)

**См. также:** `Spring.GetFactoryCommands to get the factory commands.`, `Spring.GetFactoryCounts to get command counts grouped by cmdID.`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFactoryCommands` {#fn-spring-getfactorycommands}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFactoryCommands(unitID: UnitID, count: integer) -> Command[] commands
```

Get the number or list of commands for a factory

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `count` | `integer` | да | — | Maximum amount of commands to return, `-1` returns all commands. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `Command[]` | `commands` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6492](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6492)

**Регистрация в C++:** `GetFactoryCommands` — [rts/Lua/LuaSyncedRead.cpp:294](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L294)

**См. также:** `Spring.GetFactoryCommandCount to get the count of commands.`, `Spring.GetFactoryCounts to get command counts grouped by cmdID.`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFactoryCommands` {#fn-spring-getfactorycommands-2}

**call-out** · **VERIFIED_SOURCE** · **deprecated** · **перегрузка 2**

```lua
Spring.GetFactoryCommands(unitID: UnitID, count: 0) -> integer cmdCount
```

Get the count of commands for a factory.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `count` | `0` | да | — | Returns the number of commands in the factory queue. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `cmdCount` | The number of commands in the factory queue. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6503](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6503)

**Регистрация в C++:** `GetFactoryCommands` — [rts/Lua/LuaSyncedRead.cpp:294](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L294)

**См. также:** `Spring.GetFactoryCommandCount for replacement function.`

!!! warning "Deprecated"
    This overload is deprecated, use `Spring.GetFactoryCommandCount(unitId)` instead.

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFactoryCounts` {#fn-spring-getfactorycounts}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFactoryCounts(unitID: UnitID, count: integer?, addCmds: boolean?) -> table<number,number>? counts
```

Gets the build queue of a factory

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `count` | `integer?` | нет | `-1` | (Default: `-1`) Number of commands to retrieve, `-1` for all. |
| 3 | `addCmds` | `boolean?` | нет | `false` | (Default: `false`) Retrieve commands other than buildunit |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<number,number>?` | `counts` | Build queue count by `unitDefID` or `-cmdID`, or `nil` if unit is not found. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6683](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6683)

**Регистрация в C++:** `GetFactoryCounts` — [rts/Lua/LuaSyncedRead.cpp:292](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L292)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureAllyTeam` {#fn-spring-getfeatureallyteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureAllyTeam(featureID: FeatureID) -> AllyTeamID?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `AllyTeamID?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6998](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6998)

**Регистрация в C++:** `GetFeatureAllyTeam` — [rts/Lua/LuaSyncedRead.cpp:313](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L313)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureBlocking` {#fn-spring-getfeatureblocking}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureBlocking(featureID: FeatureID) -> boolean? isBlocking, boolean? isSolidObjectCollidable, boolean? isProjectileCollidable, boolean? isRaySegmentCollidable, boolean? crushable, boolean? blockEnemyPushing, boolean? blockHeightChanges
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `isBlocking` |  |
| `boolean?` | `isSolidObjectCollidable` |  |
| `boolean?` | `isProjectileCollidable` |  |
| `boolean?` | `isRaySegmentCollidable` |  |
| `boolean?` | `crushable` |  |
| `boolean?` | `blockEnemyPushing` |  |
| `boolean?` | `blockHeightChanges` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7261)

**Регистрация в C++:** `GetFeatureBlocking` — [rts/Lua/LuaSyncedRead.cpp:325](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L325)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureCollisionVolumeData` {#fn-spring-getfeaturecollisionvolumedata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureCollisionVolumeData(featureID: FeatureID) -> CollisionVolumeData?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `CollisionVolumeData?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7353](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7353)

**Регистрация в C++:** `GetFeatureCollisionVolumeData` — [rts/Lua/LuaSyncedRead.cpp:330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L330)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureDefID` {#fn-spring-getfeaturedefid}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureDefID(featureID: FeatureID) -> FeatureDefID?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `FeatureDefID?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6960](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6960)

**Регистрация в C++:** `GetFeatureDefID` — [rts/Lua/LuaSyncedRead.cpp:311](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L311)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureDirection` {#fn-spring-getfeaturedirection}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureDirection(featureID: FeatureID) -> number? frontDirX, number? frontDirY, number? frontDirZ, number? rightDirX, number? rightDirY, number? rightDirZ, number? upDirX, number? upDirY, number? upDirZ
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `frontDirX` |  |
| `number?` | `frontDirY` |  |
| `number?` | `frontDirZ` |  |
| `number?` | `rightDirX` |  |
| `number?` | `rightDirY` |  |
| `number?` | `rightDirZ` |  |
| `number?` | `upDirX` |  |
| `number?` | `upDirY` |  |
| `number?` | `upDirZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7160)

**Регистрация в C++:** `GetFeatureDirection` — [rts/Lua/LuaSyncedRead.cpp:321](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L321)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureFireTime` {#fn-spring-getfeaturefiretime}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureFireTime(featureID: FeatureID) -> number? fireTime
```

Get the feature current fire timer.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `fireTime` | in seconds, nil when featureID is invalid. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7381](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7381)

**Регистрация в C++:** `GetFeatureFireTime` — [rts/Lua/LuaSyncedRead.cpp:334](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L334)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureHeading` {#fn-spring-getfeatureheading}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureHeading(featureID: FeatureID) -> number? heading
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `heading` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7217)

**Регистрация в C++:** `GetFeatureHeading` — [rts/Lua/LuaSyncedRead.cpp:323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L323)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureHealth` {#fn-spring-getfeaturehealth}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureHealth(featureID: FeatureID) -> number? health, number defHealth, number resurrectProgress
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `health` |  |
| `number` | `defHealth` |  |
| `number` | `resurrectProgress` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7015](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7015)

**Регистрация в C++:** `GetFeatureHealth` — [rts/Lua/LuaSyncedRead.cpp:314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L314)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureHeight` {#fn-spring-getfeatureheight}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureHeight(featureID: FeatureID) -> number?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7052](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7052)

**Регистрация в C++:** `GetFeatureHeight` — [rts/Lua/LuaSyncedRead.cpp:316](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L316)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureLastAttackedPiece` {#fn-spring-getfeaturelastattackedpiece}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureLastAttackedPiece(featureID: FeatureID) -> string|""|nil pieceName, integer? frame
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string\|""\|nil` | `pieceName` | Last hit piece name |
| `integer?` | `frame` | frame it was last hit on, `nil` when featureID is not valid |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7323)

**Регистрация в C++:** `GetFeatureLastAttackedPiece` — [rts/Lua/LuaSyncedRead.cpp:329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L329)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureMass` {#fn-spring-getfeaturemass}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureMass(featureID: FeatureID) -> number?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7085](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7085)

**Регистрация в C++:** `GetFeatureMass` — [rts/Lua/LuaSyncedRead.cpp:319](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L319)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureNoSelect` {#fn-spring-getfeaturenoselect}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureNoSelect(featureID: FeatureID) -> boolean?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7279)

**Регистрация в C++:** `GetFeatureNoSelect` — [rts/Lua/LuaSyncedRead.cpp:326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L326)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturePieceCollisionVolumeData` {#fn-spring-getfeaturepiececollisionvolumedata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturePieceCollisionVolumeData(featureID: FeatureID) -> CollisionVolumeData?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `CollisionVolumeData?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7369](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7369)

**Регистрация в C++:** `GetFeaturePieceCollisionVolumeData` — [rts/Lua/LuaSyncedRead.cpp:331](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L331)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturePieceDirection` {#fn-spring-getfeaturepiecedirection}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturePieceDirection(featureID: FeatureID, pieceIndex: integer) -> number? dirX, number dirY, number dirZ
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `pieceIndex` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `dirX` |  |
| `number` | `dirY` |  |
| `number` | `dirZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9195)

**Регистрация в C++:** `GetFeaturePieceDirection` — [rts/Lua/LuaSyncedRead.cpp:405](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L405)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturePieceInfo` {#fn-spring-getfeaturepieceinfo}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturePieceInfo(featureID: FeatureID, pieceIndex: integer) -> PieceInfo? pieceInfo
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `pieceIndex` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `PieceInfo?` | `pieceInfo` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9152)

**Регистрация в C++:** `GetFeaturePieceInfo` — [rts/Lua/LuaSyncedRead.cpp:403](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L403)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturePieceList` {#fn-spring-getfeaturepiecelist}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturePieceList(featureID: FeatureID) -> string[] pieceNames
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `pieceNames` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9141)

**Регистрация в C++:** `GetFeaturePieceList` — [rts/Lua/LuaSyncedRead.cpp:402](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L402)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturePieceMap` {#fn-spring-getfeaturepiecemap}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturePieceMap(featureID: FeatureID) -> table<string,integer> pieceInfos
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<string,integer>` | `pieceInfos` | where keys are piece names and values are indices |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9130)

**Регистрация в C++:** `GetFeaturePieceMap` — [rts/Lua/LuaSyncedRead.cpp:401](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L401)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturePieceMatrix` {#fn-spring-getfeaturepiecematrix}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturePieceMatrix(featureID: FeatureID, pieceIndex: integer) -> number? m11, number m12, number m13, number m14, number m21, number m22, number m23, number m24, number m31, number m32, number m33, number m34, number m41, number m42, number m43, number m44
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `pieceIndex` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `m11` |  |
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

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9209](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9209)

**Регистрация в C++:** `GetFeaturePieceMatrix` — [rts/Lua/LuaSyncedRead.cpp:407](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L407)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturePiecePosDir` {#fn-spring-getfeaturepieceposdir}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturePiecePosDir(featureID: FeatureID, pieceIndex: integer) -> number? posX, number posY, number posZ, number dirX, number dirY, number dirZ
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `pieceIndex` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `posX` |  |
| `number` | `posY` |  |
| `number` | `posZ` |  |
| `number` | `dirX` |  |
| `number` | `dirY` |  |
| `number` | `dirZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9164)

**Регистрация в C++:** `GetFeaturePiecePosDir` — [rts/Lua/LuaSyncedRead.cpp:406](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L406)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturePiecePosition` {#fn-spring-getfeaturepieceposition}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturePiecePosition(featureID: FeatureID, pieceIndex: integer) -> number? posX, number posY, number posZ
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `pieceIndex` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `posX` |  |
| `number` | `posY` |  |
| `number` | `posZ` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9181](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9181)

**Регистрация в C++:** `GetFeaturePiecePosition` — [rts/Lua/LuaSyncedRead.cpp:404](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L404)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturePosition` {#fn-spring-getfeatureposition}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturePosition(featureID: FeatureID) -> number? x, number? y, number? z
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `x` |  |
| `number?` | `y` |  |
| `number?` | `z` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7096](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7096)

**Регистрация в C++:** `GetFeaturePosition` — [rts/Lua/LuaSyncedRead.cpp:318](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L318)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureRadius` {#fn-spring-getfeatureradius}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureRadius(featureID: FeatureID) -> number?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7069](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7069)

**Регистрация в C++:** `GetFeatureRadius` — [rts/Lua/LuaSyncedRead.cpp:317](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L317)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureReclaimable` {#fn-spring-getfeaturereclaimable}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureReclaimable(featureID: FeatureID) -> boolean? isReclaimable
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `isReclaimable` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7035](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7035)

**Регистрация в C++:** `GetFeatureReclaimable` — [rts/Lua/LuaSyncedRead.cpp:315](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L315)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureResources` {#fn-spring-getfeatureresources}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureResources(featureID: FeatureID) -> number? metal, number defMetal, number energy, number defEnergy, number reclaimLeft, number reclaimTime
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `metal` |  |
| `number` | `defMetal` |  |
| `number` | `energy` |  |
| `number` | `defEnergy` |  |
| `number` | `reclaimLeft` |  |
| `number` | `reclaimTime` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7234)

**Регистрация в C++:** `GetFeatureResources` — [rts/Lua/LuaSyncedRead.cpp:324](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L324)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureResurrect` {#fn-spring-getfeatureresurrect}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureResurrect(featureID: FeatureID) -> string|""|nil featureDefName, FacingInteger buildFacing
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string\|""\|nil` | `featureDefName` |  |
| `FacingInteger` | `buildFacing` | facing of footprint, 0 - 3 |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7297](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7297)

**Регистрация в C++:** `GetFeatureResurrect` — [rts/Lua/LuaSyncedRead.cpp:327](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L327)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureRootPiece` {#fn-spring-getfeaturerootpiece}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureRootPiece(featureID: FeatureID) -> integer index
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `index` | of the root piece |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:9120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9120)

**Регистрация в C++:** `GetFeatureRootPiece` — [rts/Lua/LuaSyncedRead.cpp:400](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L400)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureRotation` {#fn-spring-getfeaturerotation}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureRotation(featureID: FeatureID) -> number? pitch, number? yaw, number? roll
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `pitch` | Rotation in X axis |
| `number?` | `yaw` | Rotation in Y axis |
| `number?` | `roll` | Rotation in Z axis |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7142)

**Регистрация в C++:** `GetFeatureRotation` — [rts/Lua/LuaSyncedRead.cpp:320](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L320)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureRulesParam` {#fn-spring-getfeaturerulesparam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureRulesParam(featureID: FeatureID, ruleRef: number|string) -> number|string|nil value
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `ruleRef` | `number\|string` | да | — | the rule index or name |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number\|string\|nil` | `value` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1256](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1256)

**Регистрация в C++:** `GetFeatureRulesParam` — [rts/Lua/LuaSyncedRead.cpp:337](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L337)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureRulesParams` {#fn-spring-getfeaturerulesparams}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureRulesParams(featureID: FeatureID) -> RulesParams rulesParams
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RulesParams` | `rulesParams` | map with rules names as key and values as values |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1127](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1127)

**Регистрация в C++:** `GetFeatureRulesParams` — [rts/Lua/LuaSyncedRead.cpp:338](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L338)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureSeparation` {#fn-spring-getfeatureseparation}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureSeparation(featureID1: FeatureID, featureID2: FeatureID, direction: boolean?) -> number?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID1` | `FeatureID` | да | — |  |
| 2 | `featureID2` | `FeatureID` | да | — |  |
| 3 | `direction` | `boolean?` | нет | — | (Default: `false`) to subtract from, default featureID1 - featureID2 |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7110)

**Регистрация в C++:** `GetFeatureSeparation` — [rts/Lua/LuaSyncedRead.cpp:332](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L332)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturesInCylinder` {#fn-spring-getfeaturesincylinder}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturesInCylinder(x: number, z: number, radius: number, allegiance: integer?) -> FeatureID[] featureIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |
| 3 | `radius` | `number` | да | — |  |
| 4 | `allegiance` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID[]` | `featureIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3516](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3516)

**Регистрация в C++:** `GetFeaturesInCylinder` — [rts/Lua/LuaSyncedRead.cpp:202](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L202)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturesInRectangle` {#fn-spring-getfeaturesinrectangle}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturesInRectangle(xmin: number, zmin: number, xmax: number, zmax: number) -> FeatureID[] featureIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `xmin` | `number` | да | — |  |
| 2 | `zmin` | `number` | да | — |  |
| 3 | `xmax` | `number` | да | — |  |
| 4 | `zmax` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID[]` | `featureIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3465](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3465)

**Регистрация в C++:** `GetFeaturesInRectangle` — [rts/Lua/LuaSyncedRead.cpp:200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L200)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeaturesInSphere` {#fn-spring-getfeaturesinsphere}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeaturesInSphere(x: number, y: number, z: number, radius: number) -> FeatureID[] featureIDs
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |
| 4 | `radius` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `FeatureID[]` | `featureIDs` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:3491](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3491)

**Регистрация в C++:** `GetFeaturesInSphere` — [rts/Lua/LuaSyncedRead.cpp:201](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L201)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureSmokeTime` {#fn-spring-getfeaturesmoketime}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureSmokeTime(featureID: FeatureID) -> number? smokeTime
```

Get the feature current smoke timer.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `smokeTime` | in seconds, nil when featureID is invalid. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7400](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7400)

**Регистрация в C++:** `GetFeatureSmokeTime` — [rts/Lua/LuaSyncedRead.cpp:335](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L335)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureTeam` {#fn-spring-getfeatureteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureTeam(featureID: FeatureID) -> TeamID?
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `TeamID?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6977](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6977)

**Регистрация в C++:** `GetFeatureTeam` — [rts/Lua/LuaSyncedRead.cpp:312](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L312)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFeatureVelocity` {#fn-spring-getfeaturevelocity}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFeatureVelocity(featureID: FeatureID) -> number? x, number? y, number? z, number? w
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `x` |  |
| `number?` | `y` |  |
| `number?` | `z` |  |
| `number?` | `w` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7201](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7201)

**Регистрация в C++:** `GetFeatureVelocity` — [rts/Lua/LuaSyncedRead.cpp:322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L322)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetFullBuildQueue` {#fn-spring-getfullbuildqueue}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetFullBuildQueue(unitID: UnitID) -> table<UnitDefID,integer>? buildqueue
```

Returns the build queue

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `table<UnitDefID,integer>?` | `buildqueue` | indexed by unitDefID with count values |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:6824](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6824)

**Регистрация в C++:** `GetFullBuildQueue` — [rts/Lua/LuaSyncedRead.cpp:299](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L299)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGaiaTeamID` {#fn-spring-getgaiateamid}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGaiaTeamID() -> TeamID teamID
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `TeamID` | `teamID` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1536](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1536)

**Регистрация в C++:** `LuaSyncedRead::GetGaiaTeamID` — [rts/Lua/LuaIntro.cpp:256](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L256); `GetGaiaTeamID` — [rts/Lua/LuaSyncedRead.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L125)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGameFrame` {#fn-spring-getgameframe}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGameFrame() -> integer t1, integer t2
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `t1` | frameNum % dayFrames |
| `integer` | `t2` | frameNum / dayFrames |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:913](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L913)

**Регистрация в C++:** `GetGameFrame` — [rts/Lua/LuaSyncedRead.cpp:127](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L127)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGameRulesParam` {#fn-spring-getgamerulesparam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGameRulesParam(name: string) -> number|boolean|string|nil value
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — | rules-parameter key (only this argument is read) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number\|boolean\|string\|nil` | `value` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1163](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1163)

**Регистрация в C++:** `GetGameRulesParam` — [rts/Lua/LuaSyncedRead.cpp:130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L130)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGameRulesParams` {#fn-spring-getgamerulesparams}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGameRulesParams() -> RulesParams rulesParams
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `RulesParams` | `rulesParams` | map with rules names as key and values as values |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:1001](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1001)

**Регистрация в C++:** `GetGameRulesParams` — [rts/Lua/LuaSyncedRead.cpp:131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L131)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGameSeconds` {#fn-spring-getgameseconds}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGameSeconds() -> number seconds
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `seconds` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:931](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L931)

**Регистрация в C++:** `GetGameSeconds` — [rts/Lua/LuaSyncedRead.cpp:128](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L128)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGlobalLos` {#fn-spring-getgloballos}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGlobalLos(teamID: TeamID?) -> boolean enabled
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID?` | нет | `CLuaHandle::GetHandleReadAllyTeam(L)` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `enabled` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:846](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L846)

**Регистрация в C++:** `GetGlobalLos` — [rts/Lua/LuaSyncedRead.cpp:119](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L119)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGrass` {#fn-spring-getgrass}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGrass(x: number, z: number) -> number
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8113)

**Регистрация в C++:** `GetGrass` — [rts/Lua/LuaSyncedRead.cpp:366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L366)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGroundBlocked` {#fn-spring-getgroundblocked}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGroundBlocked(x: number, z: number, x2: number?, z2: number?) -> string? objectType, ObjectID? objectID
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — | world x coordinate (or xMin when using 4-arg form) |
| 2 | `z` | `number` | да | — | world z coordinate (or zMin when using 4-arg form) |
| 3 | `x2` | `number?` | нет | — | world xMax (4-arg rectangle form) |
| 4 | `z2` | `number?` | нет | — | world zMax (4-arg rectangle form) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | `objectType` | `"feature"` or `"unit"` |
| `ObjectID?` | `objectID` | the feature or unit ID |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8020](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8020)

**Регистрация в C++:** `GetGroundBlocked` — [rts/Lua/LuaSyncedRead.cpp:363](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L363)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGroundExtremes` {#fn-spring-getgroundextremes}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGroundExtremes() -> number initMinHeight, number initMaxHeight, number currMinHeight, number currMaxHeight
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `initMinHeight` |  |
| `number` | `initMaxHeight` |  |
| `number` | `currMinHeight` |  |
| `number` | `currMaxHeight` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:8071](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8071)

**Регистрация в C++:** `GetGroundExtremes` — [rts/Lua/LuaSyncedRead.cpp:364](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L364)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.GetGroundHeight` {#fn-spring-getgroundheight}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.GetGroundHeight(x: number, z: number) -> number
```

Get ground height

On sea, this returns the negative depth of the seafloor

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaSyncedRead.cpp:7850](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7850)

**Регистрация в C++:** `GetGroundHeight` — [rts/Lua/LuaSyncedRead.cpp:359](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L359)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
