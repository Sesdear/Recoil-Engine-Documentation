<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# SyncedCallins — синхронизированные call-in'ы

Записей на странице: 28.

---

### `SyncedCallins:AllowBuilderHoldFire` {#fn-syncedcallins-allowbuilderholdfire}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowBuilderHoldFire(unitID: UnitID, unitDefID: UnitDefID, action: -1|CMD) -> boolean actionAllowed
```

Called when a construction unit wants to "use his nano beams".

`action` is one of the following:
- `-1` build,
- `CMD.REPAIR` repair,
- `CMD.RECLAIM` reclaim,
- `CMD.RESTORE` restore,
- `CMD.RESURRECT` resurrect, or
- `CMD.CAPTURE` capture.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `action` | `-1\|CMD` | да | — | The action the builder wants to perform. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `actionAllowed` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1278)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowCommand` {#fn-syncedcallins-allowcommand}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowCommand(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, cmdID: integer, cmdParams: number[], cmdOptions: CommandOptions, cmdTag: integer, synced: boolean, fromLua: boolean) -> boolean allowCmd
```

Called when the command is given, before the unit's queue is altered.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `cmdID` | `integer` | да | — |  |
| 5 | `cmdParams` | `number[]` | да | — |  |
| 6 | `cmdOptions` | `CommandOptions` | да | — |  |
| 7 | `cmdTag` | `integer` | да | — |  |
| 8 | `synced` | `boolean` | да | — |  |
| 9 | `fromLua` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allowCmd` | whether it should be let into the queue. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:608](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L608)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowDirectUnitControl` {#fn-syncedcallins-allowdirectunitcontrol}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowDirectUnitControl(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, playerID: PlayerID) -> boolean allow
```

Determines if this unit can be controlled directly in FPS view.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1243)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowFeatureBuildStep` {#fn-syncedcallins-allowfeaturebuildstep}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowFeatureBuildStep(builderID: UnitID, builderTeam: TeamID, featureID: FeatureID, featureDefID: FeatureDefID, part: number) -> boolean allow
```

Called just before a feature changes its build percentage.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `builderID` | `UnitID` | да | — |  |
| 2 | `builderTeam` | `TeamID` | да | — |  |
| 3 | `featureID` | `FeatureID` | да | — |  |
| 4 | `featureDefID` | `FeatureDefID` | да | — |  |
| 5 | `part` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the change is permitted |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1094](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1094)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowFeatureCreation` {#fn-syncedcallins-allowfeaturecreation}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowFeatureCreation(featureDefID: FeatureDefID, teamID: TeamID, x: number, y: number, z: number) -> boolean allow
```

Called just before feature is created.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureDefID` | `FeatureDefID` | да | — |  |
| 2 | `teamID` | `TeamID` | да | — |  |
| 3 | `x` | `number` | да | — |  |
| 4 | `y` | `number` | да | — |  |
| 5 | `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the creation is permitted |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1057](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1057)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowResourceLevel` {#fn-syncedcallins-allowresourcelevel}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowResourceLevel(teamID: TeamID, res: string, level: number) -> boolean allow
```

Called when a team sets the sharing level of a resource.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `res` | `string` | да | — |  |
| 3 | `level` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the sharing level is permitted |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1139](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1139)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowResourceTransfer` {#fn-syncedcallins-allowresourcetransfer}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowResourceTransfer(oldTeamID: TeamID, newTeamID: TeamID, res: string, amount: number) -> boolean allow
```

Called just before resources are transferred between players.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `oldTeamID` | `TeamID` | да | — |  |
| 2 | `newTeamID` | `TeamID` | да | — |  |
| 3 | `res` | `string` | да | — |  |
| 4 | `amount` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the transfer is permitted. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1172)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowStartPosition` {#fn-syncedcallins-allowstartposition}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowStartPosition(playerID: PlayerID, teamID: TeamID, readyState: integer, clampedX: number, clampedY: number, clampedZ: number, rawX: number, rawY: number, rawZ: number) -> boolean allow
```

Whether a start position should be allowed

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |
| 2 | `teamID` | `TeamID` | да | — |  |
| 3 | `readyState` | `integer` | да | — |  |
| 4 | `clampedX` | `number` | да | — |  |
| 5 | `clampedY` | `number` | да | — |  |
| 6 | `clampedZ` | `number` | да | — |  |
| 7 | `rawX` | `number` | да | — |  |
| 8 | `rawY` | `number` | да | — |  |
| 9 | `rawZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1321](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1321)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowUnitBuildStep` {#fn-syncedcallins-allowunitbuildstep}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowUnitBuildStep(builderID: UnitID, builderTeam: TeamID, unitID: UnitID, unitDefID: UnitDefID, part: number) -> boolean allow
```

Called just before a unit progresses its build percentage.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `builderID` | `UnitID` | да | — |  |
| 2 | `builderTeam` | `TeamID` | да | — |  |
| 3 | `unitID` | `UnitID` | да | — |  |
| 4 | `unitDefID` | `UnitDefID` | да | — |  |
| 5 | `part` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the build makes progress. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:737](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L737)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowUnitCaptureStep` {#fn-syncedcallins-allowunitcapturestep}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowUnitCaptureStep(builderID: UnitID, builderTeam: TeamID, unitID: UnitID, unitDefID: UnitDefID, part: number) -> boolean allow
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `builderID` | `UnitID` | да | — |  |
| 2 | `builderTeam` | `TeamID` | да | — |  |
| 3 | `unitID` | `UnitID` | да | — |  |
| 4 | `unitDefID` | `UnitDefID` | да | — |  |
| 5 | `part` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the capture makes progress. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:774](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L774)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowUnitCloak` {#fn-syncedcallins-allowunitcloak}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowUnitCloak(unitID: UnitID, enemyID: UnitID?) -> boolean allow
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `enemyID` | `UnitID?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether unit is allowed to cloak |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:947](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L947)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowUnitCreation` {#fn-syncedcallins-allowunitcreation}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowUnitCreation(unitDefID: UnitDefID, builderID: UnitID, builderTeam: TeamID, x: number, y: number, z: number, facing: FacingInteger) -> boolean allow, boolean dropOrder
```

Called just before unit is created.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDefID` | `UnitDefID` | да | — |  |
| 2 | `builderID` | `UnitID` | да | — |  |
| 3 | `builderTeam` | `TeamID` | да | — |  |
| 4 | `x` | `number` | да | — |  |
| 5 | `y` | `number` | да | — |  |
| 6 | `z` | `number` | да | — |  |
| 7 | `facing` | `FacingInteger` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` |  |
| `boolean` | `dropOrder` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:652](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L652)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowUnitDecloak` {#fn-syncedcallins-allowunitdecloak}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowUnitDecloak(unitID: UnitID, objectID: ObjectID?, weaponNum: integer?) -> boolean allow
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `objectID` | `ObjectID?` | нет | — |  |
| 3 | `weaponNum` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether unit is allowed to decloak |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:983](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L983)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowUnitKamikaze` {#fn-syncedcallins-allowunitkamikaze}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowUnitKamikaze(unitID: UnitID, targetID: UnitID) -> boolean allow
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `targetID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether unit is allowed to selfd |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1027](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1027)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowUnitTransfer` {#fn-syncedcallins-allowunittransfer}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowUnitTransfer(unitID: UnitID, unitDefID: UnitDefID, oldTeam: TeamID, newTeam: TeamID, capture: boolean) -> boolean allow
```

Called just before a unit is transferred to a different team.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `oldTeam` | `TeamID` | да | — |  |
| 4 | `newTeam` | `TeamID` | да | — |  |
| 5 | `capture` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the transfer is permitted. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:700](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L700)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowUnitTransport` {#fn-syncedcallins-allowunittransport}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowUnitTransport(transporterID: UnitID, transporterUnitDefID: UnitDefID, transporterTeam: TeamID, transporteeID: UnitID, transporteeUnitDefID: UnitDefID, transporteeTeam: TeamID) -> boolean allow
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `transporterID` | `UnitID` | да | — |  |
| 2 | `transporterUnitDefID` | `UnitDefID` | да | — |  |
| 3 | `transporterTeam` | `TeamID` | да | — |  |
| 4 | `transporteeID` | `UnitID` | да | — |  |
| 5 | `transporteeUnitDefID` | `UnitDefID` | да | — |  |
| 6 | `transporteeTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the transport is allowed |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:811](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L811)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowUnitTransportLoad` {#fn-syncedcallins-allowunittransportload}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowUnitTransportLoad(transporterID: UnitID, transporterUnitDefID: UnitDefID, transporterTeam: TeamID, transporteeID: UnitID, transporteeUnitDefID: UnitDefID, transporteeTeam: TeamID, x: number, y: number, z: number) -> boolean allow
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `transporterID` | `UnitID` | да | — |  |
| 2 | `transporterUnitDefID` | `UnitDefID` | да | — |  |
| 3 | `transporterTeam` | `TeamID` | да | — |  |
| 4 | `transporteeID` | `UnitID` | да | — |  |
| 5 | `transporteeUnitDefID` | `UnitDefID` | да | — |  |
| 6 | `transporteeTeam` | `TeamID` | да | — |  |
| 7 | `x` | `number` | да | — |  |
| 8 | `y` | `number` | да | — |  |
| 9 | `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the transport load is allowed |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:849](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L849)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowUnitTransportUnload` {#fn-syncedcallins-allowunittransportunload}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowUnitTransportUnload(transporterID: UnitID, transporterUnitDefID: UnitDefID, transporterTeam: TeamID, transporteeID: UnitID, transporteeUnitDefID: UnitDefID, transporteeTeam: TeamID, x: number, y: number, z: number) -> boolean allow
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `transporterID` | `UnitID` | да | — |  |
| 2 | `transporterUnitDefID` | `UnitDefID` | да | — |  |
| 3 | `transporterTeam` | `TeamID` | да | — |  |
| 4 | `transporteeID` | `UnitID` | да | — |  |
| 5 | `transporteeUnitDefID` | `UnitDefID` | да | — |  |
| 6 | `transporteeTeam` | `TeamID` | да | — |  |
| 7 | `x` | `number` | да | — |  |
| 8 | `y` | `number` | да | — |  |
| 9 | `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the transport unload is allowed |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:899](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L899)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowWeaponInterceptTarget` {#fn-syncedcallins-allowweaponintercepttarget}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowWeaponInterceptTarget(interceptorUnitID: UnitID, interceptorWeaponID: integer, targetProjectileID: ProjectileID) -> boolean allowed
```

Controls blocking of a specific intercept target from being considered during an interceptor weapon's periodic auto-targeting sweep.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `interceptorUnitID` | `UnitID` | да | — |  |
| 2 | `interceptorWeaponID` | `integer` | да | — |  |
| 3 | `targetProjectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allowed` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1852](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1852)

**См. также:** `Script.SetWatchAllowTarget`, `Script.SetWatchWeapon`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowWeaponTarget` {#fn-syncedcallins-allowweapontarget}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowWeaponTarget(attackerID: UnitID, targetID: UnitID, attackerWeaponNum: integer, attackerWeaponDefID: WeaponDefID, defPriority: number) -> boolean allowed, number newPriority
```

Controls blocking of a specific target from being considered during a weapon's periodic auto-targeting sweep.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `attackerID` | `UnitID` | да | — |  |
| 2 | `targetID` | `UnitID` | да | — |  |
| 3 | `attackerWeaponNum` | `integer` | да | — |  |
| 4 | `attackerWeaponDefID` | `WeaponDefID` | да | — |  |
| 5 | `defPriority` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allowed` |  |
| `number` | `newPriority` | The new priority for this target (if you don't want to change it, return defPriority). Lower priority targets are targeted first. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1782](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1782)

**См. также:** `Script.SetWatchAllowTarget`, `Script.SetWatchWeapon`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:AllowWeaponTargetCheck` {#fn-syncedcallins-allowweapontargetcheck}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:AllowWeaponTargetCheck(attackerID: UnitID, attackerWeaponNum: integer, attackerWeaponDefID: WeaponDefID) -> boolean allowCheck, boolean ignoreCheck
```

Determines if this weapon can automatically generate targets itself. See also commandFire weaponDef tag.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `attackerID` | `UnitID` | да | — |  |
| 2 | `attackerWeaponNum` | `integer` | да | — |  |
| 3 | `attackerWeaponDefID` | `WeaponDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allowCheck` |  |
| `boolean` | `ignoreCheck` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1735](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1735)

**См. также:** `Script.SetWatchAllowTarget`, `Script.SetWatchWeapon`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:CommandFallback` {#fn-syncedcallins-commandfallback}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:CommandFallback(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, cmdID: integer, cmdParams: number[], cmdOptions: CommandOptions, cmdTag: integer) -> boolean removeCmd
```

Called when the unit reaches an unknown command in its queue (i.e. one not handled by the engine).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `cmdID` | `integer` | да | — |  |
| 5 | `cmdParams` | `number[]` | да | — |  |
| 6 | `cmdOptions` | `CommandOptions` | да | — |  |
| 7 | `cmdTag` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `removeCmd` | whether to remove the command from the queue |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:575](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L575)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:FeaturePreDamaged` {#fn-syncedcallins-featurepredamaged}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:FeaturePreDamaged(featureID: FeatureID, featureDefID: FeatureDefID, featureTeam: TeamID, damage: number, weaponDefID: DamageWeaponDefID, projectileID: ProjectileID, attackerID: UnitID, attackerDefID: UnitDefID, attackerTeam: TeamID) -> number newDamage, number impulseMult
```

Called before damage is applied to the feature.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `featureDefID` | `FeatureDefID` | да | — |  |
| 3 | `featureTeam` | `TeamID` | да | — |  |
| 4 | `damage` | `number` | да | — |  |
| 5 | `weaponDefID` | `DamageWeaponDefID` | да | — |  |
| 6 | `projectileID` | `ProjectileID` | да | — |  |
| 7 | `attackerID` | `UnitID` | да | — |  |
| 8 | `attackerDefID` | `UnitDefID` | да | — |  |
| 9 | `attackerTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `newDamage` |  |
| `number` | `impulseMult` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1572](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1572)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:MoveCtrlNotify` {#fn-syncedcallins-movectrlnotify}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:MoveCtrlNotify(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, data: integer) -> boolean engineControl
```

Enable both Spring.MoveCtrl.SetCollideStop and Spring.MoveCtrl.SetTrackGround to enable this call-in.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `data` | `integer` | да | — | was supposed to indicate the type of notification but currently never has a value other than 1 ("unit hit the ground"). |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `engineControl` | whether or not the unit should remain script-controlled (false) or return to engine controlled movement (true). |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1379](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1379)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:ResourceExcess` {#fn-syncedcallins-resourceexcess}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:ResourceExcess(excesses: table) -> boolean handled
```

Called when excess resources are added.
Accumulates all excesses within a single gameframe.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `excesses` | `table` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `handled` | whether or not Lua handled the event |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1206](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1206)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:ShieldPreDamaged` {#fn-syncedcallins-shieldpredamaged}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:ShieldPreDamaged(projectileID: ProjectileID, projectileOwnerID: UnitID, shieldWeaponNum: integer, shieldCarrierID: UnitID, bounceProjectile: boolean, beamEmitterWeaponNum: integer?, beamEmitterUnitID: UnitID?, startX: number, startY: number, startZ: number, hitX: number, hitY: number, hitZ: number) -> boolean handle
```

Called before any engine shield-vs-projectile logic executes.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — | `-1` when the weapon type is `BeamLaser` or `LightningCannon` |
| 2 | `projectileOwnerID` | `UnitID` | да | — | `-1` when the weapon type is `BeamLaser` or `LightningCannon` |
| 3 | `shieldWeaponNum` | `integer` | да | — |  |
| 4 | `shieldCarrierID` | `UnitID` | да | — |  |
| 5 | `bounceProjectile` | `boolean` | да | — |  |
| 6 | `beamEmitterWeaponNum` | `integer?` | нет | — | present only when the weapon type is `BeamLaser` or `LightningCannon` |
| 7 | `beamEmitterUnitID` | `UnitID?` | нет | — | present only when the weapon type is `BeamLaser` or `LightningCannon` |
| 8 | `startX` | `number` | да | — |  |
| 9 | `startY` | `number` | да | — |  |
| 10 | `startZ` | `number` | да | — |  |
| 11 | `hitX` | `number` | да | — |  |
| 12 | `hitY` | `number` | да | — |  |
| 13 | `hitZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `handle` | if true the gadget handles the collision event and the engine does not remove the projectile |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1655](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1655)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:TerraformComplete` {#fn-syncedcallins-terraformcomplete}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:TerraformComplete(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, buildUnitID: UnitID, buildUnitDefID: UnitDefID, buildUnitTeam: TeamID) -> boolean stop
```

Called when pre-building terrain levelling terraforms are completed (c.f. levelGround)

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `buildUnitID` | `UnitID` | да | — |  |
| 5 | `buildUnitDefID` | `UnitDefID` | да | — |  |
| 6 | `buildUnitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `stop` | if true the current build order is terminated |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1417](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1417)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `SyncedCallins:UnitPreDamaged` {#fn-syncedcallins-unitpredamaged}

**call-in** · **VERIFIED_SOURCE**

```lua
SyncedCallins:UnitPreDamaged(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, damage: number, paralyzer: boolean, weaponDefID: DamageWeaponDefID?, projectileID: ProjectileID?, attackerID: UnitID?, attackerDefID: UnitDefID?, attackerTeam: TeamID?) -> number newDamage, number impulseMult
```

Called before damage is applied to the unit, allows fine control over how much damage and impulse is applied.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `damage` | `number` | да | — |  |
| 5 | `paralyzer` | `boolean` | да | — |  |
| 6 | `weaponDefID` | `DamageWeaponDefID?` | нет | — | Synced Only |
| 7 | `projectileID` | `ProjectileID?` | нет | — | Synced Only |
| 8 | `attackerID` | `UnitID?` | нет | — | Synced Only |
| 9 | `attackerDefID` | `UnitDefID?` | нет | — | Synced Only |
| 10 | `attackerTeam` | `TeamID?` | нет | — | Synced Only |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `newDamage` |  |
| `number` | `impulseMult` |  |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:1475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1475)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
