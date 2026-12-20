<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# UnsyncedCallins — несинхронизированные call-in'ы

Записей на странице: 6.

---

### `UnsyncedCallins:DrawFeature` {#fn-unsyncedcallins-drawfeature}

**call-in** · **VERIFIED_SOURCE** · **deprecated**

**Назначение.**

For custom rendering of features

#### Сигнатура

```lua
UnsyncedCallins:DrawFeature(featureID: FeatureID, drawMode: integer) -> boolean suppressEngineDraw
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |
| `drawMode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `suppressEngineDraw` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Устарело:** помечено в doc-комментарии как deprecated

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:DrawFeature(featureID, drawMode)
    -- ...
end
```

См. практические руководства: [Widgets → жизненный цикл](../../widgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L247)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.
    - **Deprecated:** помечено в doc-комментарии как deprecated

---

### `UnsyncedCallins:DrawMaterial` {#fn-unsyncedcallins-drawmaterial}

**call-in** · **VERIFIED_SOURCE** · **deprecated**

#### Сигнатура

```lua
UnsyncedCallins:DrawMaterial(uuid: integer, drawMode: integer) -> boolean suppressEngineDraw
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `uuid` | `integer` | да | — |  |
| `drawMode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `suppressEngineDraw` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Устарело:** помечено в doc-комментарии как deprecated

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:DrawMaterial(uuid, drawMode)
    -- ...
end
```

См. практические руководства: [Widgets → жизненный цикл](../../widgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L360)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.
    - **Deprecated:** помечено в doc-комментарии как deprecated

---

### `UnsyncedCallins:DrawProjectile` {#fn-unsyncedcallins-drawprojectile}

**call-in** · **VERIFIED_SOURCE** · **deprecated**

**Назначение.**

For custom rendering of weapon (& other) projectiles

#### Сигнатура

```lua
UnsyncedCallins:DrawProjectile(projectileID: ProjectileID, drawMode: integer) -> boolean suppressEngineDraw
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `projectileID` | `ProjectileID` | да | — |  |
| `drawMode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `suppressEngineDraw` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Устарело:** помечено в doc-комментарии как deprecated

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:DrawProjectile(projectileID, drawMode)
    -- ...
end
```

См. практические руководства: [Widgets → жизненный цикл](../../widgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L322)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.
    - **Deprecated:** помечено в doc-комментарии как deprecated

---

### `UnsyncedCallins:DrawShield` {#fn-unsyncedcallins-drawshield}

**call-in** · **VERIFIED_SOURCE** · **deprecated**

**Назначение.**

For custom rendering of shields.

#### Сигнатура

```lua
UnsyncedCallins:DrawShield(unitID: UnitID, weaponID: integer, drawMode: integer) -> boolean suppressEngineDraw
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `weaponID` | `integer` | да | — |  |
| `drawMode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `suppressEngineDraw` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Устарело:** помечено в doc-комментарии как deprecated

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:DrawShield(unitID, weaponID, drawMode)
    -- ...
end
```

См. практические руководства: [Widgets → жизненный цикл](../../widgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:283](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L283)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.
    - **Deprecated:** помечено в doc-комментарии как deprecated

---

### `UnsyncedCallins:DrawUnit` {#fn-unsyncedcallins-drawunit}

**call-in** · **VERIFIED_SOURCE** · **deprecated**

**Назначение.**

For custom rendering of units

#### Сигнатура

```lua
UnsyncedCallins:DrawUnit(unitID: UnitID, drawMode: integer) -> boolean suppressEngineDraw
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `drawMode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `suppressEngineDraw` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Устарело:** помечено в doc-комментарии как deprecated

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:DrawUnit(unitID, drawMode)
    -- ...
end
```

См. практические руководства: [Widgets → жизненный цикл](../../widgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L210)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.
    - **Deprecated:** помечено в doc-комментарии как deprecated

---

### `UnsyncedCallins:RecvFromSynced` {#fn-unsyncedcallins-recvfromsynced}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Receives data sent via `SendToUnsynced` callout.

#### Сигнатура

```lua
UnsyncedCallins:RecvFromSynced(...: any) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `...` | `any` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (unsynced), LuaRules (unsynced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:RecvFromSynced(arg1)
    -- ...
end
```

См. практические руководства: [Widgets → жизненный цикл](../../widgets/lifecycle.md), [Synced и unsynced](../../lua/synced-vs-unsynced.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L179)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
