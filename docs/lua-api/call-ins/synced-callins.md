<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# SyncedCallins — синхронизированные call-in'ы

Записей на странице: 28.

---

### `SyncedCallins:AllowBuilderHoldFire` {#fn-syncedcallins-allowbuilderholdfire}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a construction unit wants to "use his nano beams".

`action` is one of the following:
- `-1` build,
- `CMD.REPAIR` repair,
- `CMD.RECLAIM` reclaim,
- `CMD.RESTORE` restore,
- `CMD.RESURRECT` resurrect, or
- `CMD.CAPTURE` capture.

#### Сигнатура

```lua
SyncedCallins:AllowBuilderHoldFire(unitID: UnitID, unitDefID: UnitDefID, action: -1|CMD) -> boolean actionAllowed
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `action` | `-1\|CMD` | да | — | The action the builder wants to perform. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `actionAllowed` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowBuilderHoldFire(unitID, unitDefID, action)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1278)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowCommand` {#fn-syncedcallins-allowcommand}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the command is given, before the unit's queue is altered.

#### Сигнатура

```lua
SyncedCallins:AllowCommand(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, cmdID: integer, cmdParams: number[], cmdOptions: CommandOptions, cmdTag: integer, synced: boolean, fromLua: boolean) -> boolean allowCmd
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `cmdID` | `integer` | да | — |  |
| `cmdParams` | `number[]` | да | — |  |
| `cmdOptions` | `CommandOptions` | да | — |  |
| `cmdTag` | `integer` | да | — |  |
| `synced` | `boolean` | да | — |  |
| `fromLua` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allowCmd` | whether it should be let into the queue. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Расхождение с doc-аннотацией:** Doc-аннотация перечисляет 9 аргументов, но в вызов `LuaHandleSynced.cpp` после `cmdTag` добавляются `playerID`, `fromSynced`, `fromLua` — всего 10 аргументов.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, synced, fromLua)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:608](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L608)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowDirectUnitControl` {#fn-syncedcallins-allowdirectunitcontrol}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Determines if this unit can be controlled directly in FPS view.

#### Сигнатура

```lua
SyncedCallins:AllowDirectUnitControl(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, playerID: PlayerID) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowDirectUnitControl(unitID, unitDefID, unitTeam, playerID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1243)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowFeatureBuildStep` {#fn-syncedcallins-allowfeaturebuildstep}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called just before a feature changes its build percentage.

#### Сигнатура

```lua
SyncedCallins:AllowFeatureBuildStep(builderID: UnitID, builderTeam: TeamID, featureID: FeatureID, featureDefID: FeatureDefID, part: number) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `builderID` | `UnitID` | да | — |  |
| `builderTeam` | `TeamID` | да | — |  |
| `featureID` | `FeatureID` | да | — |  |
| `featureDefID` | `FeatureDefID` | да | — |  |
| `part` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the change is permitted |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowFeatureBuildStep(builderID, builderTeam, featureID, featureDefID, part)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1094](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1094)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowFeatureCreation` {#fn-syncedcallins-allowfeaturecreation}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called just before feature is created.

#### Сигнатура

```lua
SyncedCallins:AllowFeatureCreation(featureDefID: FeatureDefID, teamID: TeamID, x: number, y: number, z: number) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureDefID` | `FeatureDefID` | да | — |  |
| `teamID` | `TeamID` | да | — |  |
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the creation is permitted |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowFeatureCreation(featureDefID, teamID, x, y, z)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1057](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1057)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowResourceLevel` {#fn-syncedcallins-allowresourcelevel}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a team sets the sharing level of a resource.

#### Сигнатура

```lua
SyncedCallins:AllowResourceLevel(teamID: TeamID, res: string, level: number) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `teamID` | `TeamID` | да | — |  |
| `res` | `string` | да | — |  |
| `level` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the sharing level is permitted |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowResourceLevel(teamID, res, level)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1139](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1139)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowResourceTransfer` {#fn-syncedcallins-allowresourcetransfer}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called just before resources are transferred between players.

#### Сигнатура

```lua
SyncedCallins:AllowResourceTransfer(oldTeamID: TeamID, newTeamID: TeamID, res: string, amount: number) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `oldTeamID` | `TeamID` | да | — |  |
| `newTeamID` | `TeamID` | да | — |  |
| `res` | `string` | да | — |  |
| `amount` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the transfer is permitted. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowResourceTransfer(oldTeamID, newTeamID, res, amount)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1172)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowStartPosition` {#fn-syncedcallins-allowstartposition}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Whether a start position should be allowed

#### Сигнатура

```lua
SyncedCallins:AllowStartPosition(playerID: PlayerID, teamID: TeamID, readyState: integer, clampedX: number, clampedY: number, clampedZ: number, rawX: number, rawY: number, rawZ: number) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `playerID` | `PlayerID` | да | — |  |
| `teamID` | `TeamID` | да | — |  |
| `readyState` | `integer` | да | — |  |
| `clampedX` | `number` | да | — |  |
| `clampedY` | `number` | да | — |  |
| `clampedZ` | `number` | да | — |  |
| `rawX` | `number` | да | — |  |
| `rawY` | `number` | да | — |  |
| `rawZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowStartPosition(playerID, teamID, readyState, clampedX, clampedY, clampedZ, rawX, rawY, rawZ)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1321](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1321)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowUnitBuildStep` {#fn-syncedcallins-allowunitbuildstep}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called just before a unit progresses its build percentage.

#### Сигнатура

```lua
SyncedCallins:AllowUnitBuildStep(builderID: UnitID, builderTeam: TeamID, unitID: UnitID, unitDefID: UnitDefID, part: number) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `builderID` | `UnitID` | да | — |  |
| `builderTeam` | `TeamID` | да | — |  |
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `part` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the build makes progress. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowUnitBuildStep(builderID, builderTeam, unitID, unitDefID, part)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:737](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L737)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowUnitCaptureStep` {#fn-syncedcallins-allowunitcapturestep}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
SyncedCallins:AllowUnitCaptureStep(builderID: UnitID, builderTeam: TeamID, unitID: UnitID, unitDefID: UnitDefID, part: number) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `builderID` | `UnitID` | да | — |  |
| `builderTeam` | `TeamID` | да | — |  |
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `part` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the capture makes progress. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowUnitCaptureStep(builderID, builderTeam, unitID, unitDefID, part)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:774](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L774)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowUnitCloak` {#fn-syncedcallins-allowunitcloak}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
SyncedCallins:AllowUnitCloak(unitID: UnitID, enemyID: UnitID?) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `enemyID` | `UnitID?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether unit is allowed to cloak |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowUnitCloak(unitID, enemyID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:947](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L947)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowUnitCreation` {#fn-syncedcallins-allowunitcreation}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called just before unit is created.

#### Сигнатура

```lua
SyncedCallins:AllowUnitCreation(unitDefID: UnitDefID, builderID: UnitID, builderTeam: TeamID, x: number, y: number, z: number, facing: FacingInteger) -> boolean allow, boolean dropOrder
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitDefID` | `UnitDefID` | да | — |  |
| `builderID` | `UnitID` | да | — |  |
| `builderTeam` | `TeamID` | да | — |  |
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `z` | `number` | да | — |  |
| `facing` | `FacingInteger` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` |  |
| `boolean` | `dropOrder` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowUnitCreation(unitDefID, builderID, builderTeam, x, y, z, facing)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:652](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L652)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowUnitDecloak` {#fn-syncedcallins-allowunitdecloak}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
SyncedCallins:AllowUnitDecloak(unitID: UnitID, objectID: ObjectID?, weaponNum: integer?) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `objectID` | `ObjectID?` | нет | — |  |
| `weaponNum` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether unit is allowed to decloak |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowUnitDecloak(unitID, objectID, weaponNum)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:983](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L983)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowUnitKamikaze` {#fn-syncedcallins-allowunitkamikaze}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
SyncedCallins:AllowUnitKamikaze(unitID: UnitID, targetID: UnitID) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `targetID` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether unit is allowed to selfd |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowUnitKamikaze(unitID, targetID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1027](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1027)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowUnitTransfer` {#fn-syncedcallins-allowunittransfer}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called just before a unit is transferred to a different team.

#### Сигнатура

```lua
SyncedCallins:AllowUnitTransfer(unitID: UnitID, unitDefID: UnitDefID, oldTeam: TeamID, newTeam: TeamID, capture: boolean) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `oldTeam` | `TeamID` | да | — |  |
| `newTeam` | `TeamID` | да | — |  |
| `capture` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the transfer is permitted. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowUnitTransfer(unitID, unitDefID, oldTeam, newTeam, capture)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:700](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L700)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowUnitTransport` {#fn-syncedcallins-allowunittransport}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
SyncedCallins:AllowUnitTransport(transporterID: UnitID, transporterUnitDefID: UnitDefID, transporterTeam: TeamID, transporteeID: UnitID, transporteeUnitDefID: UnitDefID, transporteeTeam: TeamID) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `transporterID` | `UnitID` | да | — |  |
| `transporterUnitDefID` | `UnitDefID` | да | — |  |
| `transporterTeam` | `TeamID` | да | — |  |
| `transporteeID` | `UnitID` | да | — |  |
| `transporteeUnitDefID` | `UnitDefID` | да | — |  |
| `transporteeTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the transport is allowed |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowUnitTransport(transporterID, transporterUnitDefID, transporterTeam, transporteeID, transporteeUnitDefID, transporteeTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:811](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L811)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowUnitTransportLoad` {#fn-syncedcallins-allowunittransportload}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
SyncedCallins:AllowUnitTransportLoad(transporterID: UnitID, transporterUnitDefID: UnitDefID, transporterTeam: TeamID, transporteeID: UnitID, transporteeUnitDefID: UnitDefID, transporteeTeam: TeamID, x: number, y: number, z: number) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `transporterID` | `UnitID` | да | — |  |
| `transporterUnitDefID` | `UnitDefID` | да | — |  |
| `transporterTeam` | `TeamID` | да | — |  |
| `transporteeID` | `UnitID` | да | — |  |
| `transporteeUnitDefID` | `UnitDefID` | да | — |  |
| `transporteeTeam` | `TeamID` | да | — |  |
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the transport load is allowed |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowUnitTransportLoad(transporterID, transporterUnitDefID, transporterTeam, transporteeID, transporteeUnitDefID, transporteeTeam, x, y, z)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:849](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L849)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowUnitTransportUnload` {#fn-syncedcallins-allowunittransportunload}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
SyncedCallins:AllowUnitTransportUnload(transporterID: UnitID, transporterUnitDefID: UnitDefID, transporterTeam: TeamID, transporteeID: UnitID, transporteeUnitDefID: UnitDefID, transporteeTeam: TeamID, x: number, y: number, z: number) -> boolean allow
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `transporterID` | `UnitID` | да | — |  |
| `transporterUnitDefID` | `UnitDefID` | да | — |  |
| `transporterTeam` | `TeamID` | да | — |  |
| `transporteeID` | `UnitID` | да | — |  |
| `transporteeUnitDefID` | `UnitDefID` | да | — |  |
| `transporteeTeam` | `TeamID` | да | — |  |
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | whether or not the transport unload is allowed |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowUnitTransportUnload(transporterID, transporterUnitDefID, transporterTeam, transporteeID, transporteeUnitDefID, transporteeTeam, x, y, z)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:899](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L899)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowWeaponInterceptTarget` {#fn-syncedcallins-allowweaponintercepttarget}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Controls blocking of a specific intercept target from being considered during an interceptor weapon's periodic auto-targeting sweep.

#### Сигнатура

```lua
SyncedCallins:AllowWeaponInterceptTarget(interceptorUnitID: UnitID, interceptorWeaponID: integer, targetProjectileID: ProjectileID) -> boolean allowed
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `interceptorUnitID` | `UnitID` | да | — |  |
| `interceptorWeaponID` | `integer` | да | — |  |
| `targetProjectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allowed` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowWeaponInterceptTarget(interceptorUnitID, interceptorWeaponID, targetProjectileID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`Script.SetWatchAllowTarget`, `Script.SetWatchWeapon`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1852](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1852)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowWeaponTarget` {#fn-syncedcallins-allowweapontarget}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Controls blocking of a specific target from being considered during a weapon's periodic auto-targeting sweep.

#### Сигнатура

```lua
SyncedCallins:AllowWeaponTarget(attackerID: UnitID, targetID: UnitID, attackerWeaponNum: integer, attackerWeaponDefID: WeaponDefID, defPriority: number) -> boolean allowed, number newPriority
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `attackerID` | `UnitID` | да | — |  |
| `targetID` | `UnitID` | да | — |  |
| `attackerWeaponNum` | `integer` | да | — |  |
| `attackerWeaponDefID` | `WeaponDefID` | да | — |  |
| `defPriority` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allowed` |  |
| `number` | `newPriority` | The new priority for this target (if you don't want to change it, return defPriority). Lower priority targets are targeted first. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowWeaponTarget(attackerID, targetID, attackerWeaponNum, attackerWeaponDefID, defPriority)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`Script.SetWatchAllowTarget`, `Script.SetWatchWeapon`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1782](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1782)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:AllowWeaponTargetCheck` {#fn-syncedcallins-allowweapontargetcheck}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Determines if this weapon can automatically generate targets itself. See also commandFire weaponDef tag.

#### Сигнатура

```lua
SyncedCallins:AllowWeaponTargetCheck(attackerID: UnitID, attackerWeaponNum: integer, attackerWeaponDefID: WeaponDefID) -> boolean allowCheck, boolean ignoreCheck
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `attackerID` | `UnitID` | да | — |  |
| `attackerWeaponNum` | `integer` | да | — |  |
| `attackerWeaponDefID` | `WeaponDefID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allowCheck` |  |
| `boolean` | `ignoreCheck` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowWeaponTargetCheck(attackerID, attackerWeaponNum, attackerWeaponDefID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`Script.SetWatchAllowTarget`, `Script.SetWatchWeapon`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1735](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1735)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:CommandFallback` {#fn-syncedcallins-commandfallback}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the unit reaches an unknown command in its queue (i.e. one not handled by the engine).

#### Сигнатура

```lua
SyncedCallins:CommandFallback(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, cmdID: integer, cmdParams: number[], cmdOptions: CommandOptions, cmdTag: integer) -> boolean removeCmd
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `cmdID` | `integer` | да | — |  |
| `cmdParams` | `number[]` | да | — |  |
| `cmdOptions` | `CommandOptions` | да | — |  |
| `cmdTag` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `removeCmd` | whether to remove the command from the queue |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:CommandFallback(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:575](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L575)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:FeaturePreDamaged` {#fn-syncedcallins-featurepredamaged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called before damage is applied to the feature.

#### Сигнатура

```lua
SyncedCallins:FeaturePreDamaged(featureID: FeatureID, featureDefID: FeatureDefID, featureTeam: TeamID, damage: number, weaponDefID: DamageWeaponDefID, projectileID: ProjectileID, attackerID: UnitID, attackerDefID: UnitDefID, attackerTeam: TeamID) -> number newDamage, number impulseMult
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |
| `featureDefID` | `FeatureDefID` | да | — |  |
| `featureTeam` | `TeamID` | да | — |  |
| `damage` | `number` | да | — |  |
| `weaponDefID` | `DamageWeaponDefID` | да | — |  |
| `projectileID` | `ProjectileID` | да | — |  |
| `attackerID` | `UnitID` | да | — |  |
| `attackerDefID` | `UnitDefID` | да | — |  |
| `attackerTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `newDamage` |  |
| `number` | `impulseMult` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:FeaturePreDamaged(featureID, featureDefID, featureTeam, damage, weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1572](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1572)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:MoveCtrlNotify` {#fn-syncedcallins-movectrlnotify}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Enable both Spring.MoveCtrl.SetCollideStop and Spring.MoveCtrl.SetTrackGround to enable this call-in.

#### Сигнатура

```lua
SyncedCallins:MoveCtrlNotify(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, data: integer) -> boolean engineControl
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `data` | `integer` | да | — | was supposed to indicate the type of notification but currently never has a value other than 1 ("unit hit the ground"). |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `engineControl` | whether or not the unit should remain script-controlled (false) or return to engine controlled movement (true). |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:MoveCtrlNotify(unitID, unitDefID, unitTeam, data)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1379](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1379)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:ResourceExcess` {#fn-syncedcallins-resourceexcess}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when excess resources are added.
Accumulates all excesses within a single gameframe.

#### Сигнатура

```lua
SyncedCallins:ResourceExcess(excesses: table) -> boolean handled
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `excesses` | `table` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `handled` | whether or not Lua handled the event |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:ResourceExcess(excesses)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1206](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1206)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:ShieldPreDamaged` {#fn-syncedcallins-shieldpredamaged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called before any engine shield-vs-projectile logic executes.

#### Сигнатура

```lua
SyncedCallins:ShieldPreDamaged(projectileID: ProjectileID, projectileOwnerID: UnitID, shieldWeaponNum: integer, shieldCarrierID: UnitID, bounceProjectile: boolean, beamEmitterWeaponNum: integer?, beamEmitterUnitID: UnitID?, startX: number, startY: number, startZ: number, hitX: number, hitY: number, hitZ: number) -> boolean handle
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `projectileID` | `ProjectileID` | да | — | `-1` when the weapon type is `BeamLaser` or `LightningCannon` |
| `projectileOwnerID` | `UnitID` | да | — | `-1` when the weapon type is `BeamLaser` or `LightningCannon` |
| `shieldWeaponNum` | `integer` | да | — |  |
| `shieldCarrierID` | `UnitID` | да | — |  |
| `bounceProjectile` | `boolean` | да | — |  |
| `beamEmitterWeaponNum` | `integer?` | нет | — | present only when the weapon type is `BeamLaser` or `LightningCannon` |
| `beamEmitterUnitID` | `UnitID?` | нет | — | present only when the weapon type is `BeamLaser` or `LightningCannon` |
| `startX` | `number` | да | — |  |
| `startY` | `number` | да | — |  |
| `startZ` | `number` | да | — |  |
| `hitX` | `number` | да | — |  |
| `hitY` | `number` | да | — |  |
| `hitZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `handle` | if true the gadget handles the collision event and the engine does not remove the projectile |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:ShieldPreDamaged(projectileID, projectileOwnerID, shieldWeaponNum, shieldCarrierID, bounceProjectile, beamEmitterWeaponNum, beamEmitterUnitID, startX, startY, startZ, hitX, hitY, hitZ)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1655](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1655)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:TerraformComplete` {#fn-syncedcallins-terraformcomplete}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when pre-building terrain levelling terraforms are completed (c.f. levelGround)

#### Сигнатура

```lua
SyncedCallins:TerraformComplete(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, buildUnitID: UnitID, buildUnitDefID: UnitDefID, buildUnitTeam: TeamID) -> boolean stop
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `buildUnitID` | `UnitID` | да | — |  |
| `buildUnitDefID` | `UnitDefID` | да | — |  |
| `buildUnitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `stop` | if true the current build order is terminated |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:TerraformComplete(unitID, unitDefID, unitTeam, buildUnitID, buildUnitDefID, buildUnitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1417](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1417)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `SyncedCallins:UnitPreDamaged` {#fn-syncedcallins-unitpredamaged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called before damage is applied to the unit, allows fine control over how much damage and impulse is applied.

#### Сигнатура

```lua
SyncedCallins:UnitPreDamaged(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, damage: number, paralyzer: boolean, weaponDefID: DamageWeaponDefID?, projectileID: ProjectileID?, attackerID: UnitID?, attackerDefID: UnitDefID?, attackerTeam: TeamID?) -> number newDamage, number impulseMult
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `damage` | `number` | да | — |  |
| `paralyzer` | `boolean` | да | — |  |
| `weaponDefID` | `DamageWeaponDefID?` | нет | — | Synced Only |
| `projectileID` | `ProjectileID?` | нет | — | Synced Only |
| `attackerID` | `UnitID?` | нет | — | Synced Only |
| `attackerDefID` | `UnitDefID?` | нет | — | Synced Only |
| `attackerTeam` | `TeamID?` | нет | — | Synced Only |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `newDamage` |  |
| `number` | `impulseMult` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitPreDamaged(unitID, unitDefID, unitTeam, damage, paralyzer, weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:1475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1475)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
