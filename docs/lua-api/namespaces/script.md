<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Script — CreateScream — UpdateCallIn

Страниц в группе: 1; функций на странице: 29.

---

### `Script.CreateScream` {#fn-script-createscream}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
Script.CreateScream() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaScream.cpp:14](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaScream.cpp#L14)

**Регистрация в C++:** `CreateScream` — [rts/Lua/LuaScream.cpp:14](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaScream.cpp#L14)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.DelayByFrames` {#fn-script-delaybyframes}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.DelayByFrames(frameDelay: integer, func: fun(...)) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `frameDelay` | `integer` | да | — |  |
| 2 | `func` | `fun(...)` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4681](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4681)

**Регистрация в C++:** `CallOutDelayByFrames` — [rts/Lua/LuaHandle.cpp:4532](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4532)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetCallInList` {#fn-script-getcallinlist}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
Script.GetCallInList() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4531](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4531)

**Регистрация в C++:** `CallOutGetCallInList` — [rts/Lua/LuaHandle.cpp:4531](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4531)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetCtrlTeam` {#fn-script-getctrlteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetCtrlTeam() -> TeamID teamID
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `TeamID` | `teamID` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4603](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4603)

**Регистрация в C++:** `CallOutGetCtrlTeam` — [rts/Lua/LuaHandle.cpp:4525](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4525)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetFullCtrl` {#fn-script-getfullctrl}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetFullCtrl() -> boolean fullCtrl
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `fullCtrl` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4581](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4581)

**Регистрация в C++:** `CallOutGetFullCtrl` — [rts/Lua/LuaHandle.cpp:4523](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4523)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetFullRead` {#fn-script-getfullread}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetFullRead() -> boolean fullRead
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `fullRead` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4592](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4592)

**Регистрация в C++:** `CallOutGetFullRead` — [rts/Lua/LuaHandle.cpp:4524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4524)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetGlobal` {#fn-script-getglobal}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetGlobal() -> integer? global
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `global` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4647](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4647)

**Регистрация в C++:** `CallOutGetGlobal` — [rts/Lua/LuaHandle.cpp:4529](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4529)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetName` {#fn-script-getname}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetName() -> string name
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `name` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4559](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4559)

**Регистрация в C++:** `CallOutGetName` — [rts/Lua/LuaHandle.cpp:4521](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4521)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetReadAllyTeam` {#fn-script-getreadallyteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetReadAllyTeam() -> AllyTeamID allyTeamID
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `AllyTeamID` | `allyTeamID` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4625](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4625)

**Регистрация в C++:** `CallOutGetReadAllyTeam` — [rts/Lua/LuaHandle.cpp:4527](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4527)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetReadTeam` {#fn-script-getreadteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetReadTeam() -> TeamID teamID
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `TeamID` | `teamID` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4614](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4614)

**Регистрация в C++:** `CallOutGetReadTeam` — [rts/Lua/LuaHandle.cpp:4526](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4526)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetRegistry` {#fn-script-getregistry}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetRegistry() -> integer? registry
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer?` | `registry` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4661](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4661)

**Регистрация в C++:** `CallOutGetRegistry` — [rts/Lua/LuaHandle.cpp:4530](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4530)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetSelectTeam` {#fn-script-getselectteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetSelectTeam() -> TeamID teamID
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `TeamID` | `teamID` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4636](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4636)

**Регистрация в C++:** `CallOutGetSelectTeam` — [rts/Lua/LuaHandle.cpp:4528](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4528)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetSynced` {#fn-script-getsynced}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetSynced() -> boolean synced
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `synced` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4570](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4570)

**Регистрация в C++:** `CallOutGetSynced` — [rts/Lua/LuaHandle.cpp:4522](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4522)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetWatchAllowTarget` {#fn-script-getwatchallowtarget}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetWatchAllowTarget(weaponDefID: WeaponDefID) -> boolean watched
```

Query whether weapon targeting callins are registered for a weaponDefID.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `weaponDefID` | `WeaponDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `watched` | `true` if callins are registered, otherwise `false`. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2264)

**Регистрация в C++:** `CSyncedLuaHandle::GetWatchAllowTargetDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**См. также:** `Script.SetWatchAllowTarget`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetWatchExplosion` {#fn-script-getwatchexplosion}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetWatchExplosion(weaponDefID: WeaponDefID) -> boolean watched
```

Query whether explosion callins are registered for a weaponDefID.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `weaponDefID` | `WeaponDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `watched` | `true` if callins are registered, otherwise `false`. |

**Контексты:** LuaGaia (synced), LuaRules (synced), LuaUI

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2237)

**Регистрация в C++:** `CSyncedLuaHandle::GetWatchExplosionDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427); `CLuaUI::GetWatchExplosionDef` — [rts/Lua/LuaUI.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73)

**См. также:** `Script.SetWatchExplosion`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetWatchFeature` {#fn-script-getwatchfeature}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetWatchFeature(featureDefID: FeatureDefID) -> boolean watched
```

Query whether any callins are registered for a featureDefID.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureDefID` | `FeatureDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `watched` | `true` if callins are registered, otherwise `false`. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2209](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2209)

**Регистрация в C++:** `CSyncedLuaHandle::GetWatchFeatureDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**См. также:** `Script.SetWatchFeature`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetWatchProjectile` {#fn-script-getwatchprojectile}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetWatchProjectile(weaponDefID: WeaponDefID) -> boolean watched
```

Query whether projectile callins are registered for a weaponDefID.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `weaponDefID` | `WeaponDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `watched` | `true` if callins are registered, otherwise `false`. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2251](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2251)

**Регистрация в C++:** `CSyncedLuaHandle::GetWatchProjectileDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**См. также:** `Script.SetWatchProjectile`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetWatchUnit` {#fn-script-getwatchunit}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetWatchUnit(unitDefID: UnitDefID) -> boolean watched
```

Query whether any callins are registered for a unitDefID.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDefID` | `UnitDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `watched` | Watch status. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2196](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2196)

**Регистрация в C++:** `CSyncedLuaHandle::GetWatchUnitDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**См. также:** `Script.SetWatchUnit`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.GetWatchWeapon` {#fn-script-getwatchweapon}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.GetWatchWeapon(weaponDefID: WeaponDefID) -> boolean watched
```

Query whether any callins are registered for a weaponDefID.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `weaponDefID` | `WeaponDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `watched` | `true` if watch is enabled for any weaponDefID callins. |

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2222)

**Регистрация в C++:** `CSyncedLuaHandle::GetWatchWeaponDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**См. также:** `Script.SetWatchWeapon`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.IsEngineMinVersion` {#fn-script-isengineminversion}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.IsEngineMinVersion(minMajorVer: integer, minMinorVer: integer?, minCommits: integer?) -> boolean satisfiesMin
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `minMajorVer` | `integer` | да | — |  |
| 2 | `minMinorVer` | `integer?` | нет | `0` | (Default: `0`) |
| 3 | `minCommits` | `integer?` | нет | `0` | (Default: `0`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `satisfiesMin` | `true` if the engine version is greater or equal to the specified version, otherwise `false`. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUtils.cpp:523](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L523)

**Регистрация в C++:** `CallOutIsEngineMinVersion` — [rts/Lua/LuaHandle.cpp:4533](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4533)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.Kill` {#fn-script-kill}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.Kill(killMessage: string?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `killMessage` | `string?` | нет | — | Kill message. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:232](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L232)

**Регистрация в C++:** `KillActiveHandle` — [rts/Lua/LuaHandle.cpp:4519](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4519)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.PermitHelperAIs` {#fn-script-permithelperais}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.PermitHelperAIs(permit: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `permit` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaRules (synced)

**Источник:** [rts/Lua/LuaRules.cpp:120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L120)

**Регистрация в C++:** `CLuaRules::PermitHelperAIs` — [rts/Lua/LuaRules.cpp:81](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L81)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.SetWatchAllowTarget` {#fn-script-setwatchallowtarget}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.SetWatchAllowTarget(weaponDefID: WeaponDefID, watch: boolean) -> nil
```

Register or deregister weaponDefID for weapon targeting callins.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `weaponDefID` | `WeaponDefID` | да | — |  |
| 2 | `watch` | `boolean` | да | — | Whether to register or deregister. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2360)

**Регистрация в C++:** `CSyncedLuaHandle::SetWatchAllowTargetDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**См. также:** `Script.GetWatchAllowTarget`, `SyncedCallins:AllowWeaponTargetCheck`, `SyncedCallins:AllowWeaponTarget`, `SyncedCallins:AllowWeaponInterceptTarget`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.SetWatchExplosion` {#fn-script-setwatchexplosion}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.SetWatchExplosion(weaponDefID: WeaponDefID, watch: boolean) -> nil
```

Register or deregister weaponDefID for explosion callins.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `weaponDefID` | `WeaponDefID` | да | — |  |
| 2 | `watch` | `boolean` | да | — | Whether to register or deregister. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced), LuaUI

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2330)

**Регистрация в C++:** `CSyncedLuaHandle::SetWatchExplosionDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427); `CLuaUI::SetWatchExplosionDef` — [rts/Lua/LuaUI.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73)

**См. также:** `Script.GetWatchExplosion`, `Callins:Explosion`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.SetWatchFeature` {#fn-script-setwatchfeature}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.SetWatchFeature(featureDefID: FeatureDefID, watch: boolean) -> nil
```

Register or deregister featureDefID for expensive callins.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureDefID` | `FeatureDefID` | да | — |  |
| 2 | `watch` | `boolean` | да | — | Whether to register or deregister. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2293](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2293)

**Регистрация в C++:** `CSyncedLuaHandle::SetWatchFeatureDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**См. также:** `Script.GetWatchFeature`, `Callins:UnitFeatureCollision`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.SetWatchProjectile` {#fn-script-setwatchprojectile}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.SetWatchProjectile(weaponDefID: WeaponDefID, watch: boolean) -> nil
```

Register or deregister weaponDefID for expensive projectile callins.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `weaponDefID` | `WeaponDefID` | да | — | weaponDefID for weapons or -1 to watch for debris. |
| 2 | `watch` | `boolean` | да | — | Whether to register or deregister. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2345](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2345)

**Регистрация в C++:** `CSyncedLuaHandle::SetWatchProjectileDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**См. также:** `Script.GetWatchProjectile`, `Callins:ProjectileCreated`, `Callins:ProjectileDestroyed`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.SetWatchUnit` {#fn-script-setwatchunit}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.SetWatchUnit(unitDefID: UnitDefID, watch: boolean) -> nil
```

Register or deregister unitDefID for expensive callins.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDefID` | `UnitDefID` | да | — |  |
| 2 | `watch` | `boolean` | да | — | Whether to register or deregister. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2277)

**Регистрация в C++:** `CSyncedLuaHandle::SetWatchUnitDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**См. также:** `Script.GetWatchUnit`, `Callins:UnitFeatureCollision`, `Callins:UnitUnitCollision`, `Callins:UnitMoveFailed`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.SetWatchWeapon` {#fn-script-setwatchweapon}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.SetWatchWeapon(weaponDefID: WeaponDefID, watch: boolean) -> nil
```

Register or deregister weaponDefID for all expensive callins.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `weaponDefID` | `WeaponDefID` | да | — |  |
| 2 | `watch` | `boolean` | да | — | Whether to register or deregister. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:2307](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2307)

**Регистрация в C++:** `CSyncedLuaHandle::SetWatchWeaponDef` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**См. также:** `Script.GetWatchWeapon`, `Script.SetWatchExplosion`, `Script.SetWatchProjectile`, `Script.SetWatchAllowTarget`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Script.UpdateCallIn` {#fn-script-updatecallin}

**call-out** · **VERIFIED_SOURCE**

```lua
Script.UpdateCallIn(name: string) -> nil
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

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4731](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4731)

**Регистрация в C++:** `CallOutUpdateCallIn` — [rts/Lua/LuaHandle.cpp:4520](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4520)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
