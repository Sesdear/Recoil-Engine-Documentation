<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# UnsyncedCallins — несинхронизированные call-in'ы

Записей на странице: 6.

---

### `UnsyncedCallins:DrawFeature` {#fn-unsyncedcallins-drawfeature}

**call-in** · **VERIFIED_SOURCE** · **deprecated**

```lua
UnsyncedCallins:DrawFeature(featureID: FeatureID, drawMode: integer) -> boolean suppressEngineDraw
```

For custom rendering of features

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `drawMode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `suppressEngineDraw` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L247)

!!! warning "Deprecated"
    помечено в doc-комментарии как deprecated

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `UnsyncedCallins:DrawMaterial` {#fn-unsyncedcallins-drawmaterial}

**call-in** · **VERIFIED_SOURCE** · **deprecated**

```lua
UnsyncedCallins:DrawMaterial(uuid: integer, drawMode: integer) -> boolean suppressEngineDraw
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `uuid` | `integer` | да | — |  |
| 2 | `drawMode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `suppressEngineDraw` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L360)

!!! warning "Deprecated"
    помечено в doc-комментарии как deprecated

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `UnsyncedCallins:DrawProjectile` {#fn-unsyncedcallins-drawprojectile}

**call-in** · **VERIFIED_SOURCE** · **deprecated**

```lua
UnsyncedCallins:DrawProjectile(projectileID: ProjectileID, drawMode: integer) -> boolean suppressEngineDraw
```

For custom rendering of weapon (& other) projectiles

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `projectileID` | `ProjectileID` | да | — |  |
| 2 | `drawMode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `suppressEngineDraw` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L322)

!!! warning "Deprecated"
    помечено в doc-комментарии как deprecated

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `UnsyncedCallins:DrawShield` {#fn-unsyncedcallins-drawshield}

**call-in** · **VERIFIED_SOURCE** · **deprecated**

```lua
UnsyncedCallins:DrawShield(unitID: UnitID, weaponID: integer, drawMode: integer) -> boolean suppressEngineDraw
```

For custom rendering of shields.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `weaponID` | `integer` | да | — |  |
| 3 | `drawMode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `suppressEngineDraw` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:283](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L283)

!!! warning "Deprecated"
    помечено в doc-комментарии как deprecated

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `UnsyncedCallins:DrawUnit` {#fn-unsyncedcallins-drawunit}

**call-in** · **VERIFIED_SOURCE** · **deprecated**

```lua
UnsyncedCallins:DrawUnit(unitID: UnitID, drawMode: integer) -> boolean suppressEngineDraw
```

For custom rendering of units

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `drawMode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `suppressEngineDraw` |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L210)

!!! warning "Deprecated"
    помечено в doc-комментарии как deprecated

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `UnsyncedCallins:RecvFromSynced` {#fn-unsyncedcallins-recvfromsynced}

**call-in** · **VERIFIED_SOURCE**

```lua
UnsyncedCallins:RecvFromSynced(...: any) -> nil
```

Receives data sent via `SendToUnsynced` callout.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `...` | `any` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L179)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
