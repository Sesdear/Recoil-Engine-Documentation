<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Callins (базовые события Lua handle) — TextInput … WorldTooltip

Записей на странице: 45.

---

### `Callins:TextInput` {#fn-callins-textinput}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called whenever a key press results in text input.

#### Сигнатура

```lua
Callins:TextInput(utf8char: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `utf8char` | `string` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:TextInput(utf8char)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3540](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3540)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitArrivedAtGoal` {#fn-callins-unitarrivedatgoal}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:UnitArrivedAtGoal(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitArrivedAtGoal(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2048](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2048)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitCloaked` {#fn-callins-unitcloaked}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit cloaks.

#### Сигнатура

```lua
Callins:UnitCloaked(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitCloaked(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1892](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1892)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitCmdDone` {#fn-callins-unitcmddone}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit completes a command.

#### Сигнатура

```lua
Callins:UnitCmdDone(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, cmdID: integer, cmdParams: table, options: CommandOptions, cmdTag: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `cmdID` | `integer` | да | — |  |
| `cmdParams` | `table` | да | — |  |
| `options` | `CommandOptions` | да | — |  |
| `cmdTag` | `integer` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitCmdDone(unitID, unitDefID, unitTeam, cmdID, cmdParams, options, cmdTag)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1397)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitCommand` {#fn-callins-unitcommand}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called after when a unit accepts a command, after `AllowCommand` returns true.

#### Сигнатура

```lua
Callins:UnitCommand(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, cmdID: integer, cmdParams: table, options: CommandOptions, cmdTag: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `cmdID` | `integer` | да | — |  |
| `cmdParams` | `table` | да | — |  |
| `options` | `CommandOptions` | да | — |  |
| `cmdTag` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Расхождение с doc-аннотацией:** Doc-аннотация перечисляет 7 аргументов, но в вызов `LuaHandle.cpp` после `cmdTag` добавляются `playerID`, `fromSynced`, `fromLua` — всего 10 аргументов.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, options, cmdTag)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1363](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1363)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitConstructionDecayed` {#fn-callins-unitconstructiondecayed}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit being built starts decaying.

#### Сигнатура

```lua
Callins:UnitConstructionDecayed(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, timeSinceLastBuild: number, iterationPeriod: number, part: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `timeSinceLastBuild` | `number` | да | — |  |
| `iterationPeriod` | `number` | да | — |  |
| `part` | `number` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitConstructionDecayed(unitID, unitDefID, unitTeam, timeSinceLastBuild, iterationPeriod, part)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1220](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1220)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitCreated` {#fn-callins-unitcreated}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called at the moment the unit is created.

#### Сигнатура

```lua
Callins:UnitCreated(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, builderID: UnitID?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `builderID` | `UnitID?` | нет | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitCreated(unitID, unitDefID, unitTeam, builderID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1121)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitDamaged` {#fn-callins-unitdamaged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit is damaged (after UnitPreDamaged).

#### Сигнатура

```lua
Callins:UnitDamaged(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, damage: number, paralyzer: number, weaponDefID: WeaponDefID, projectileID: ProjectileID, attackerID: UnitID, attackerDefID: UnitDefID, attackerTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `damage` | `number` | да | — |  |
| `paralyzer` | `number` | да | — |  |
| `weaponDefID` | `WeaponDefID` | да | — |  |
| `projectileID` | `ProjectileID` | да | — |  |
| `attackerID` | `UnitID` | да | — |  |
| `attackerDefID` | `UnitDefID` | да | — |  |
| `attackerTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitDamaged(unitID, unitDefID, unitTeam, damage, paralyzer, weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1427)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitDecloaked` {#fn-callins-unitdecloaked}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit decloaks.

#### Сигнатура

```lua
Callins:UnitDecloaked(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitDecloaked(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1907](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1907)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitDestroyed` {#fn-callins-unitdestroyed}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit is destroyed.

#### Сигнатура

```lua
Callins:UnitDestroyed(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, attackerID: UnitID?, attackerDefID: UnitDefID?, attackerTeam: TeamID?, weaponDefID: WeaponDefID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `attackerID` | `UnitID?` | нет | — | Subject to visibility rules |
| `attackerDefID` | `UnitDefID?` | нет | — | Subject to visibility rules |
| `attackerTeam` | `TeamID?` | нет | — | Subject to visibility rules |
| `weaponDefID` | `WeaponDefID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitDestroyed(unitID, unitDefID, unitTeam, attackerID, attackerDefID, attackerTeam, weaponDefID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1253](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1253)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitEnteredAir` {#fn-callins-unitenteredair}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:UnitEnteredAir(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitEnteredAir(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1877](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1877)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitEnteredLos` {#fn-callins-unitenteredlos}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit enters LOS of an allyteam.

Its called after the unit is in LOS, so you can query that unit.

#### Сигнатура

```lua
Callins:UnitEnteredLos(unitID: UnitID, unitTeam: TeamID, allyTeam: AllyTeamID, unitDefID: UnitDefID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `allyTeam` | `AllyTeamID` | да | — | who's LOS the unit entered. |
| `unitDefID` | `UnitDefID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitEnteredLos(unitID, unitTeam, allyTeam, unitDefID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1672)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitEnteredRadar` {#fn-callins-unitenteredradar}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit enters radar of an allyteam.

Also called when a unit enters LOS without any radar coverage.

#### Сигнатура

```lua
Callins:UnitEnteredRadar(unitID: UnitID, unitTeam: TeamID, allyTeam: AllyTeamID, unitDefID: UnitDefID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `allyTeam` | `AllyTeamID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitEnteredRadar(unitID, unitTeam, allyTeam, unitDefID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1653](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1653)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitEnteredUnderwater` {#fn-callins-unitenteredunderwater}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:UnitEnteredUnderwater(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitEnteredUnderwater(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1805](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1805)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitEnteredWater` {#fn-callins-unitenteredwater}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:UnitEnteredWater(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitEnteredWater(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1819](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1819)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitExperience` {#fn-callins-unitexperience}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit gains experience greater or equal to the minimum limit set by calling `Spring.SetExperienceGrade`.

Should be called more reliably with small values of experience grade.

#### Сигнатура

```lua
Callins:UnitExperience(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, experience: number, oldExperience: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `experience` | `number` | да | — |  |
| `oldExperience` | `number` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitExperience(unitID, unitDefID, unitTeam, experience, oldExperience)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1506](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1506)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitFeatureCollision` {#fn-callins-unitfeaturecollision}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit collides with a feature.

#### Сигнатура

```lua
Callins:UnitFeatureCollision(colliderID: UnitID, collideeID: UnitID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `colliderID` | `UnitID` | да | — |  |
| `collideeID` | `UnitID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitFeatureCollision(colliderID, collideeID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1973](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1973)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitFinished` {#fn-callins-unitfinished}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called at the moment the unit is completed.

#### Сигнатура

```lua
Callins:UnitFinished(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitFinished(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1152)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitFromFactory` {#fn-callins-unitfromfactory}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a factory finishes construction of a unit.

#### Сигнатура

```lua
Callins:UnitFromFactory(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, factID: UnitID, factDefID: UnitDefID, userOrders: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `factID` | `UnitID` | да | — |  |
| `factDefID` | `UnitDefID` | да | — |  |
| `userOrders` | `boolean` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitFromFactory(unitID, unitDefID, unitTeam, factID, factDefID, userOrders)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1171)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitGiven` {#fn-callins-unitgiven}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit is transferred between teams. This is called after `UnitTaken` and in that moment unit is assigned to the newTeam.

#### Сигнатура

```lua
Callins:UnitGiven(unitID: UnitID, unitDefID: UnitDefID, newTeam: TeamID, oldTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `newTeam` | `TeamID` | да | — |  |
| `oldTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitGiven(unitID, unitDefID, newTeam, oldTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1320](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1320)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitHarvestStorageFull` {#fn-callins-unitharveststoragefull}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit's harvestStorage is full (according to its unitDef's entry).

#### Сигнатура

```lua
Callins:UnitHarvestStorageFull(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitHarvestStorageFull(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1542](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1542)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitIdle` {#fn-callins-unitidle}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit is idle (empty command queue).

#### Сигнатура

```lua
Callins:UnitIdle(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitIdle(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1349](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1349)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitLeftAir` {#fn-callins-unitleftair}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:UnitLeftAir(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitLeftAir(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1833](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1833)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitLeftLos` {#fn-callins-unitleftlos}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit leaves LOS of an allyteam.

For widgets, this one is called just before the unit leaves los, so you can still get the position of a unit that left los.

#### Сигнатура

```lua
Callins:UnitLeftLos(unitID: UnitID, unitTeam: TeamID, allyTeam: AllyTeamID, unitDefID: UnitDefID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `allyTeam` | `AllyTeamID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitLeftLos(unitID, unitTeam, allyTeam, unitDefID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1711](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1711)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitLeftRadar` {#fn-callins-unitleftradar}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit leaves radar of an allyteam.

Also called when a unit leaves LOS without any radar coverage.
For widgets, this is called just after a unit leaves radar coverage, so
widgets cannot get the position of units that left their radar.

#### Сигнатура

```lua
Callins:UnitLeftRadar(unitID: UnitID, unitTeam: TeamID, allyTeam: AllyTeamID, unitDefID: UnitDefID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `allyTeam` | `AllyTeamID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitLeftRadar(unitID, unitTeam, allyTeam, unitDefID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1690](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1690)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitLeftUnderwater` {#fn-callins-unitleftunderwater}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:UnitLeftUnderwater(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitLeftUnderwater(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1848](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1848)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitLeftWater` {#fn-callins-unitleftwater}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:UnitLeftWater(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitLeftWater(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1862](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1862)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitLoaded` {#fn-callins-unitloaded}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit is loaded by a transport.

#### Сигнатура

```lua
Callins:UnitLoaded(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, transportID: UnitID, transportTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `transportID` | `UnitID` | да | — |  |
| `transportTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitLoaded(unitID, unitDefID, unitTeam, transportID, transportTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1735](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1735)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitMoveFailed` {#fn-callins-unitmovefailed}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:UnitMoveFailed(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitMoveFailed(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2026](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2026)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitReverseBuilt` {#fn-callins-unitreversebuilt}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a living unit becomes a nanoframe again.

#### Сигнатура

```lua
Callins:UnitReverseBuilt(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitReverseBuilt(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1205)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitSeismicPing` {#fn-callins-unitseismicping}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit emits a seismic ping.

#### Сигнатура

```lua
Callins:UnitSeismicPing(x: number, y: number, z: number, strength: number, allyTeam: AllyTeamID, unitID: UnitID, unitDefID: UnitDefID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `z` | `number` | да | — |  |
| `strength` | `number` | да | — |  |
| `allyTeam` | `AllyTeamID` | да | — |  |
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitSeismicPing(x, y, z, strength, allyTeam, unitID, unitDefID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1586](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1586)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitSelfDestructCancelled` {#fn-callins-unitselfdestructcancelled}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit's self-destruct countdown is cancelled.

#### Сигнатура

```lua
Callins:UnitSelfDestructCancelled(unitID: integer, unitDefID: integer, unitTeam: integer, remainingSeconds: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `integer` | да | — |  |
| `unitDefID` | `integer` | да | — |  |
| `unitTeam` | `integer` | да | — |  |
| `remainingSeconds` | `number` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitSelfDestructCancelled(unitID, unitDefID, unitTeam, remainingSeconds)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1569](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1569)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitSelfDestructStarted` {#fn-callins-unitselfdestructstarted}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit's self-destruct countdown starts.

#### Сигнатура

```lua
Callins:UnitSelfDestructStarted(unitID: integer, unitDefID: integer, unitTeam: integer, remainingSeconds: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `integer` | да | — |  |
| `unitDefID` | `integer` | да | — |  |
| `unitTeam` | `integer` | да | — |  |
| `remainingSeconds` | `number` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitSelfDestructStarted(unitID, unitDefID, unitTeam, remainingSeconds)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1555](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1555)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitStunned` {#fn-callins-unitstunned}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit changes its stun status.

#### Сигнатура

```lua
Callins:UnitStunned(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, stunned: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `stunned` | `boolean` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitStunned(unitID, unitDefID, unitTeam, stunned)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1475)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitTaken` {#fn-callins-unittaken}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit is transferred between teams. This is called before `UnitGiven` and in that moment unit is still assigned to the oldTeam.

#### Сигнатура

```lua
Callins:UnitTaken(unitID: UnitID, unitDefID: UnitDefID, oldTeam: TeamID, newTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `oldTeam` | `TeamID` | да | — |  |
| `newTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitTaken(unitID, unitDefID, oldTeam, newTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1291](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1291)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitUnitCollision` {#fn-callins-unitunitcollision}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when two units collide.

Both units must be registered with `Script.SetWatchUnit`.

#### Сигнатура

```lua
Callins:UnitUnitCollision(colliderID: UnitID, collideeID: UnitID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `colliderID` | `UnitID` | да | — |  |
| `collideeID` | `UnitID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitUnitCollision(colliderID, collideeID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1922](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1922)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnitUnloaded` {#fn-callins-unitunloaded}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit is unloaded by a transport.

#### Сигнатура

```lua
Callins:UnitUnloaded(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, transportID: UnitID, transportTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `transportID` | `UnitID` | да | — |  |
| `transportTeam` | `TeamID` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnitUnloaded(unitID, unitDefID, unitTeam, transportID, transportTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1767](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1767)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UnsyncedHeightMapUpdate` {#fn-callins-unsyncedheightmapupdate}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the unsynced copy of the height-map is altered.

#### Сигнатура

```lua
Callins:UnsyncedHeightMapUpdate() -> integer x1, integer z1, integer x2, integer z2
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `x1` |  |
| `integer` | `z1` |  |
| `integer` | `x2` |  |
| `integer` | `z2` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UnsyncedHeightMapUpdate()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2593](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2593)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:Update` {#fn-callins-update}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called for every draw frame (including when the game is paused) and at least once per sim frame except when catching up.

#### Сигнатура

```lua
Callins:Update(dt: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `dt` | `number` | да | — | the time since the last update. |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:Update(dt)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2620](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2620)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:UpdateTimeOffset` {#fn-callins-updatetimeoffset}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called each draw frame before the camera moves. A number returned replaces that value for this frame,
nil keeps it. Each handle sees the values the one before it returned.

#### Сигнатура

```lua
Callins:UpdateTimeOffset(timeOffset: number, drawSimRatio: number, presentedUpdateSeconds: number) -> number? timeOffset, number? presentedUpdateSeconds
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `timeOffset` | `number` | да | — | the fraction of a sim frame units are drawn ahead of the last one, see `Spring.GetFrameTimeOffset` |
| `drawSimRatio` | `number` | да | — | sim frames per draw frame, averaged (about 0.5 at 60 fps and 30 sim frames a second) |
| `presentedUpdateSeconds` | `number` | да | — | see `Spring.GetPresentedUpdateSeconds` |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number?` | `timeOffset` | clamped to [-0.5, 1.5] (half a sim frame back, for a draw shown late, to one and a half ahead) |
| `number?` | `presentedUpdateSeconds` | clamped to [0, the larger of 4 display periods (0.25 s with no known period) and the engine's value] |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:UpdateTimeOffset(timeOffset, drawSimRatio, presentedUpdateSeconds)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2641](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2641)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:ViewResize` {#fn-callins-viewresize}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called whenever the window is resized.

#### Сигнатура

```lua
Callins:ViewResize(viewSizeX: integer, viewSizeY: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `viewSizeX` | `integer` | да | — |  |
| `viewSizeY` | `integer` | да | — |  |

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
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:ViewResize(viewSizeX, viewSizeY)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2685](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2685)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:WorldTooltip` {#fn-callins-worldtooltip}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:WorldTooltip(type: "unit", unitId: UnitID) -> string tooltip
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `type` | `"unit"` | да | — |  |
| `unitId` | `UnitID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `tooltip` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:WorldTooltip(type, unitId)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4043](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4043)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:WorldTooltip` {#fn-callins-worldtooltip-2}

**call-in** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Callins:WorldTooltip(type: "feature", featureId: FeatureID) -> string tooltip
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `type` | `"feature"` | да | — |  |
| `featureId` | `FeatureID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `tooltip` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:WorldTooltip(type, featureId)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4049](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4049)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:WorldTooltip` {#fn-callins-worldtooltip-3}

**call-in** · **VERIFIED_SOURCE** · **перегрузка 3**

#### Сигнатура

```lua
Callins:WorldTooltip(type: "ground", posX: number, posY: number, posZ: number) -> string tooltip
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `type` | `"ground"` | да | — |  |
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `tooltip` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 3:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:WorldTooltip(type, posX, posY, posZ)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4055](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4055)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:WorldTooltip` {#fn-callins-worldtooltip-4}

**call-in** · **VERIFIED_SOURCE** · **перегрузка 4**

#### Сигнатура

```lua
Callins:WorldTooltip(type: "selection") -> string tooltip
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `type` | `"selection"` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `tooltip` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 4:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:WorldTooltip(type)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4063](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4063)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
