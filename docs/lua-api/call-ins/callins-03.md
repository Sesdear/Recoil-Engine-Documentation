<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Callins (базовые события Lua handle) — TextInput … WorldTooltip

Записей на странице: 45.

---

### `Callins:TextInput` {#fn-callins-textinput}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:TextInput(utf8char: string) -> nil
```

Called whenever a key press results in text input.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `utf8char` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3540](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3540)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitArrivedAtGoal` {#fn-callins-unitarrivedatgoal}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitArrivedAtGoal(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2048](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2048)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitCloaked` {#fn-callins-unitcloaked}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitCloaked(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

Called when a unit cloaks.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1892](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1892)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitCmdDone` {#fn-callins-unitcmddone}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitCmdDone(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, cmdID: integer, cmdParams: table, options: CommandOptions, cmdTag: integer) -> nil
```

Called when a unit completes a command.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `cmdID` | `integer` | да | — |  |
| 5 | `cmdParams` | `table` | да | — |  |
| 6 | `options` | `CommandOptions` | да | — |  |
| 7 | `cmdTag` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1397)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitCommand` {#fn-callins-unitcommand}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitCommand(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, cmdID: integer, cmdParams: table, options: CommandOptions, cmdTag: integer) -> nil
```

Called after when a unit accepts a command, after `AllowCommand` returns true.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `cmdID` | `integer` | да | — |  |
| 5 | `cmdParams` | `table` | да | — |  |
| 6 | `options` | `CommandOptions` | да | — |  |
| 7 | `cmdTag` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1363](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1363)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitConstructionDecayed` {#fn-callins-unitconstructiondecayed}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitConstructionDecayed(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, timeSinceLastBuild: number, iterationPeriod: number, part: number) -> nil
```

Called when a unit being built starts decaying.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `timeSinceLastBuild` | `number` | да | — |  |
| 5 | `iterationPeriod` | `number` | да | — |  |
| 6 | `part` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1220](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1220)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitCreated` {#fn-callins-unitcreated}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitCreated(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, builderID: UnitID?) -> nil
```

Called at the moment the unit is created.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `builderID` | `UnitID?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1121)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitDamaged` {#fn-callins-unitdamaged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitDamaged(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, damage: number, paralyzer: number, weaponDefID: WeaponDefID, projectileID: ProjectileID, attackerID: UnitID, attackerDefID: UnitDefID, attackerTeam: TeamID) -> nil
```

Called when a unit is damaged (after UnitPreDamaged).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `damage` | `number` | да | — |  |
| 5 | `paralyzer` | `number` | да | — |  |
| 6 | `weaponDefID` | `WeaponDefID` | да | — |  |
| 7 | `projectileID` | `ProjectileID` | да | — |  |
| 8 | `attackerID` | `UnitID` | да | — |  |
| 9 | `attackerDefID` | `UnitDefID` | да | — |  |
| 10 | `attackerTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1427)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitDecloaked` {#fn-callins-unitdecloaked}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitDecloaked(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

Called when a unit decloaks.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1907](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1907)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitDestroyed` {#fn-callins-unitdestroyed}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitDestroyed(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, attackerID: UnitID?, attackerDefID: UnitDefID?, attackerTeam: TeamID?, weaponDefID: WeaponDefID) -> nil
```

Called when a unit is destroyed.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `attackerID` | `UnitID?` | нет | — | Subject to visibility rules |
| 5 | `attackerDefID` | `UnitDefID?` | нет | — | Subject to visibility rules |
| 6 | `attackerTeam` | `TeamID?` | нет | — | Subject to visibility rules |
| 7 | `weaponDefID` | `WeaponDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1253](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1253)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitEnteredAir` {#fn-callins-unitenteredair}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitEnteredAir(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1877](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1877)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitEnteredLos` {#fn-callins-unitenteredlos}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitEnteredLos(unitID: UnitID, unitTeam: TeamID, allyTeam: AllyTeamID, unitDefID: UnitDefID) -> nil
```

Called when a unit enters LOS of an allyteam.

Its called after the unit is in LOS, so you can query that unit.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitTeam` | `TeamID` | да | — |  |
| 3 | `allyTeam` | `AllyTeamID` | да | — | who's LOS the unit entered. |
| 4 | `unitDefID` | `UnitDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1672)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitEnteredRadar` {#fn-callins-unitenteredradar}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitEnteredRadar(unitID: UnitID, unitTeam: TeamID, allyTeam: AllyTeamID, unitDefID: UnitDefID) -> nil
```

Called when a unit enters radar of an allyteam.

Also called when a unit enters LOS without any radar coverage.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitTeam` | `TeamID` | да | — |  |
| 3 | `allyTeam` | `AllyTeamID` | да | — |  |
| 4 | `unitDefID` | `UnitDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1653](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1653)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitEnteredUnderwater` {#fn-callins-unitenteredunderwater}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitEnteredUnderwater(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1805](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1805)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitEnteredWater` {#fn-callins-unitenteredwater}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitEnteredWater(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1819](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1819)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitExperience` {#fn-callins-unitexperience}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitExperience(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, experience: number, oldExperience: number) -> nil
```

Called when a unit gains experience greater or equal to the minimum limit set by calling `Spring.SetExperienceGrade`.

Should be called more reliably with small values of experience grade.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `experience` | `number` | да | — |  |
| 5 | `oldExperience` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1506](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1506)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitFeatureCollision` {#fn-callins-unitfeaturecollision}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitFeatureCollision(colliderID: UnitID, collideeID: UnitID) -> nil
```

Called when a unit collides with a feature.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `colliderID` | `UnitID` | да | — |  |
| 2 | `collideeID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1973](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1973)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitFinished` {#fn-callins-unitfinished}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitFinished(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

Called at the moment the unit is completed.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1152)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitFromFactory` {#fn-callins-unitfromfactory}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitFromFactory(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, factID: UnitID, factDefID: UnitDefID, userOrders: boolean) -> nil
```

Called when a factory finishes construction of a unit.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `factID` | `UnitID` | да | — |  |
| 5 | `factDefID` | `UnitDefID` | да | — |  |
| 6 | `userOrders` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1171)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitGiven` {#fn-callins-unitgiven}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitGiven(unitID: UnitID, unitDefID: UnitDefID, newTeam: TeamID, oldTeam: TeamID) -> nil
```

Called when a unit is transferred between teams. This is called after `UnitTaken` and in that moment unit is assigned to the newTeam.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `newTeam` | `TeamID` | да | — |  |
| 4 | `oldTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1320](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1320)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitHarvestStorageFull` {#fn-callins-unitharveststoragefull}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitHarvestStorageFull(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

Called when a unit's harvestStorage is full (according to its unitDef's entry).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1542](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1542)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitIdle` {#fn-callins-unitidle}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitIdle(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

Called when a unit is idle (empty command queue).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1349](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1349)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitLeftAir` {#fn-callins-unitleftair}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitLeftAir(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1833](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1833)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitLeftLos` {#fn-callins-unitleftlos}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitLeftLos(unitID: UnitID, unitTeam: TeamID, allyTeam: AllyTeamID, unitDefID: UnitDefID) -> nil
```

Called when a unit leaves LOS of an allyteam.

For widgets, this one is called just before the unit leaves los, so you can still get the position of a unit that left los.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitTeam` | `TeamID` | да | — |  |
| 3 | `allyTeam` | `AllyTeamID` | да | — |  |
| 4 | `unitDefID` | `UnitDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1711](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1711)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitLeftRadar` {#fn-callins-unitleftradar}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitLeftRadar(unitID: UnitID, unitTeam: TeamID, allyTeam: AllyTeamID, unitDefID: UnitDefID) -> nil
```

Called when a unit leaves radar of an allyteam.

Also called when a unit leaves LOS without any radar coverage.
For widgets, this is called just after a unit leaves radar coverage, so
widgets cannot get the position of units that left their radar.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitTeam` | `TeamID` | да | — |  |
| 3 | `allyTeam` | `AllyTeamID` | да | — |  |
| 4 | `unitDefID` | `UnitDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1690](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1690)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitLeftUnderwater` {#fn-callins-unitleftunderwater}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitLeftUnderwater(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1848](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1848)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitLeftWater` {#fn-callins-unitleftwater}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitLeftWater(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1862](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1862)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitLoaded` {#fn-callins-unitloaded}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitLoaded(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, transportID: UnitID, transportTeam: TeamID) -> nil
```

Called when a unit is loaded by a transport.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `transportID` | `UnitID` | да | — |  |
| 5 | `transportTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1735](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1735)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitMoveFailed` {#fn-callins-unitmovefailed}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitMoveFailed(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2026](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2026)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitReverseBuilt` {#fn-callins-unitreversebuilt}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitReverseBuilt(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

Called when a living unit becomes a nanoframe again.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1205)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitSeismicPing` {#fn-callins-unitseismicping}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitSeismicPing(x: number, y: number, z: number, strength: number, allyTeam: AllyTeamID, unitID: UnitID, unitDefID: UnitDefID) -> nil
```

Called when a unit emits a seismic ping.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |
| 4 | `strength` | `number` | да | — |  |
| 5 | `allyTeam` | `AllyTeamID` | да | — |  |
| 6 | `unitID` | `UnitID` | да | — |  |
| 7 | `unitDefID` | `UnitDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1586](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1586)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitSelfDestructCancelled` {#fn-callins-unitselfdestructcancelled}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitSelfDestructCancelled(unitID: integer, unitDefID: integer, unitTeam: integer, remainingSeconds: number) -> nil
```

Called when a unit's self-destruct countdown is cancelled.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `integer` | да | — |  |
| 2 | `unitDefID` | `integer` | да | — |  |
| 3 | `unitTeam` | `integer` | да | — |  |
| 4 | `remainingSeconds` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1569](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1569)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitSelfDestructStarted` {#fn-callins-unitselfdestructstarted}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitSelfDestructStarted(unitID: integer, unitDefID: integer, unitTeam: integer, remainingSeconds: number) -> nil
```

Called when a unit's self-destruct countdown starts.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `integer` | да | — |  |
| 2 | `unitDefID` | `integer` | да | — |  |
| 3 | `unitTeam` | `integer` | да | — |  |
| 4 | `remainingSeconds` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1555](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1555)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitStunned` {#fn-callins-unitstunned}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitStunned(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, stunned: boolean) -> nil
```

Called when a unit changes its stun status.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `stunned` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1475)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitTaken` {#fn-callins-unittaken}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitTaken(unitID: UnitID, unitDefID: UnitDefID, oldTeam: TeamID, newTeam: TeamID) -> nil
```

Called when a unit is transferred between teams. This is called before `UnitGiven` and in that moment unit is still assigned to the oldTeam.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `oldTeam` | `TeamID` | да | — |  |
| 4 | `newTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1291](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1291)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitUnitCollision` {#fn-callins-unitunitcollision}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitUnitCollision(colliderID: UnitID, collideeID: UnitID) -> nil
```

Called when two units collide.

Both units must be registered with `Script.SetWatchUnit`.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `colliderID` | `UnitID` | да | — |  |
| 2 | `collideeID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1922](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1922)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnitUnloaded` {#fn-callins-unitunloaded}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnitUnloaded(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, transportID: UnitID, transportTeam: TeamID) -> nil
```

Called when a unit is unloaded by a transport.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `transportID` | `UnitID` | да | — |  |
| 5 | `transportTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1767](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1767)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UnsyncedHeightMapUpdate` {#fn-callins-unsyncedheightmapupdate}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UnsyncedHeightMapUpdate() -> integer x1, integer z1, integer x2, integer z2
```

Called when the unsynced copy of the height-map is altered.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `x1` |  |
| `integer` | `z1` |  |
| `integer` | `x2` |  |
| `integer` | `z2` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2593](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2593)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:Update` {#fn-callins-update}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:Update(dt: number) -> nil
```

Called for every draw frame (including when the game is paused) and at least once per sim frame except when catching up.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `dt` | `number` | да | — | the time since the last update. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2620](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2620)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:UpdateTimeOffset` {#fn-callins-updatetimeoffset}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:UpdateTimeOffset(timeOffset: number, drawSimRatio: number, presentedUpdateSeconds: number) -> number? timeOffset, number? presentedUpdateSeconds
```

Called each draw frame before the camera moves. A number returned replaces that value for this frame,
nil keeps it. Each handle sees the values the one before it returned.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `timeOffset` | `number` | да | — | the fraction of a sim frame units are drawn ahead of the last one, see `Spring.GetFrameTimeOffset` |
| 2 | `drawSimRatio` | `number` | да | — | sim frames per draw frame, averaged (about 0.5 at 60 fps and 30 sim frames a second) |
| 3 | `presentedUpdateSeconds` | `number` | да | — | see `Spring.GetPresentedUpdateSeconds` |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `timeOffset` | clamped to [-0.5, 1.5] (half a sim frame back, for a draw shown late, to one and a half ahead) |
| `number?` | `presentedUpdateSeconds` | clamped to [0, the larger of 4 display periods (0.25 s with no known period) and the engine's value] |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2641](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2641)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:ViewResize` {#fn-callins-viewresize}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:ViewResize(viewSizeX: integer, viewSizeY: integer) -> nil
```

Called whenever the window is resized.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `viewSizeX` | `integer` | да | — |  |
| 2 | `viewSizeY` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2685](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2685)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:WorldTooltip` {#fn-callins-worldtooltip}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:WorldTooltip(type: "unit", unitId: UnitID) -> string tooltip
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `type` | `"unit"` | да | — |  |
| 2 | `unitId` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `tooltip` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4043](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4043)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:WorldTooltip` {#fn-callins-worldtooltip-2}

**call-in** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Callins:WorldTooltip(type: "feature", featureId: FeatureID) -> string tooltip
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `type` | `"feature"` | да | — |  |
| 2 | `featureId` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `tooltip` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4049](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4049)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:WorldTooltip` {#fn-callins-worldtooltip-3}

**call-in** · **VERIFIED_SOURCE** · **перегрузка 3**

```lua
Callins:WorldTooltip(type: "ground", posX: number, posY: number, posZ: number) -> string tooltip
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `type` | `"ground"` | да | — |  |
| 2 | `posX` | `number` | да | — |  |
| 3 | `posY` | `number` | да | — |  |
| 4 | `posZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `tooltip` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4055](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4055)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:WorldTooltip` {#fn-callins-worldtooltip-4}

**call-in** · **VERIFIED_SOURCE** · **перегрузка 4**

```lua
Callins:WorldTooltip(type: "selection") -> string tooltip
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `type` | `"selection"` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `tooltip` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4063](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4063)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
