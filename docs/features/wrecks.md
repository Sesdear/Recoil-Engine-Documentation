# Обломки (wrecks) и цепочка `featureDead`

**Статус:** `VERIFIED_SOURCE` (`Unit.cpp#L103-L123`, `#L159-L162`, `#L493-L547`, `FeatureHandler.cpp#L157-L184`, `Feature.cpp#L446-L460`, `LuaSyncedCtrl.cpp#L5533-L5590`). См. также [units/wrecks-and-death.md](../units/wrecks-and-death.md).

## 1. Назначение обломка юниту

- `UnitDef.corpse` (строковое имя `FeatureDef`) читается в `UnitDef.cpp#L293` в поле `wreckName`. `UnitDefs[id].wreckName` доступно в Lua.
- `CUnit::PreInit` ([`Unit.cpp#L208-L226`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L208)): `featureDefID = -1`; если `unitDef->wreckName` непусто, ищет `FeatureDef` через `featureDefHandler->GetFeatureDef(wreckName)` (string), при успехе `featureDefID = fd->id`; иначе оставляет `-1`.
- `CUnitDefHandler::SanitizeUnitDefs` при отсутствии `FeatureDef` очищает `wreckName` (с предупреждением из `GetFeatureDef`).

## 2. Уровень обломка (`delayedWreckLevel`)

- `CUnit::ForcedKillUnit` в конце запускает `script->Killed()` (если `deathScriptFinished` ещё false и `wd`/взрывы обработаны). В Lua-скрипте `Killed(recentDamage, maxHealth)` должен **вернуть число** `wreckLevel` либо вызвать `Spring.UnitScript.SetDeathScriptFinished(wreckLevel)` (framework сам вызывает его по возврату). В COB `Killed` возвращает число.
- `CUnit::KilledScriptFinished(wreckLevel)` ([`Unit.h#L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L236)): `deathScriptFinished = true; delayedWreckLevel = wreckLevel;`.
- Дефолт `delayedWreckLevel` — `-1` (без обломка). Если `Killed` отсутствует/не вернул число у Lua (`CLuaUnitScript::Killed`) — `unit->KilledScriptFinished(unit->delayedWreckLevel)` (обычно `-1`). Если `Killed` у COB не имеет `return`, `ThreadCallback(CBKilled, retCode = -1)` → `KilledScriptFinished(-1)`.
- Пока `deathScriptFinished == false`, `CUnitHandler::QueueDeleteUnit` не ставит юнит на удаление (юнит остаётся «зомби» до завершения скрипта смерти; это нужно для анимации/эффектов).

## 3. Создание обломка в деструкторе

`CUnit::~CUnit` ([`Unit.cpp#L103-L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L103)):

- для зданий (`IsBuildingUnit()`) сначала `UnBlock()`, чтобы площадка освободилась до спавна обломка (для мобильных — `UnBlock()` позже);
- если `delayedWreckLevel >= 0` — вызывает `CreateWreck(delayedWreckLevel - 1, 1)`.
- `CUnit::CreateWreck(int wreckLevel, int smokeTime)` → `featureHandler.CreateWreckage(FeatureLoadParams{this, unitDef, FeatureDefs[featureDefID], {}, {}, -1, team, -1, heading, buildFacing, wreckLevel, smokeTime})`.

## 4. `CFeatureHandler::CreateWreckage(cparams)`

[`FeatureHandler.cpp#L157-L184`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L157):

1. `fd = cparams.featureDef` (для юнита — `FeatureDef` из `UnitDef.corpse`, для фичи — `FeatureDefs[def->deathFeatureDefID]`). Если `nullptr` — `nullptr`.
2. Цикл `for (i = 0; i < cparams.wreckLevels; ++i)`: `fd = GetFeatureDefByID(fd->deathFeatureDefID)`; если `nullptr` (цепочка оборвалась) — возврат `nullptr`. То есть `wreckLevels = 0` использует исходный `fd`, `wreckLevels = 1` — первый `featureDead`, и т. д. `CUnit::~CUnit` передаёт `wreckLevel = delayedWreckLevel - 1`; поэтому `Killed` → `1` даёт `wreckLevels = 0` (первый деф из `corpse`), `Killed` → `2` — `wreckLevels = 1` (переход на один шаг по `featureDead`), `Killed` → `3` — два шага и т. д.
3. `eventHandler.AllowFeatureCreation(fd, cparams.teamID, cparams.pos)` — если `false`, возврат `nullptr` (хук Lua `AllowFeatureCreation(featureDefID, teamID, x, y, z)`; для `LoadFeaturesFromMap`/`Spring.CreateFeature` не вызывается).
4. `params.unitDef = ((fd->resurrectable == 0) || (cparams.wreckLevels > 0 && fd->resurrectable < 0)) ? nullptr : cparams.unitDef` — определяет, можно ли ресёрректить этот обломок (см. таблицу ниже).
5. `params.smokeTime = fd->smokeTime * cparams.smokeTime` — множитель; `CUnit::~CUnit` передаёт `1`, `CreateWreck(..., 0)` (фича) — `0`; для `Spring.CreateUnitWreck`/`CreateFeatureWreck` `doSmoke` даёт `1` или `0`.
6. `params.parentObj = cparams.parentObj` (юнит/фича); `params.featureDef = fd`; `LoadFeature(params)` создаёт `CFeature`.

### `resurrectable`

`FeatureDef.resurrectable` (входной ключ, по умолчанию `-1`):

| Значение | `wreckLevels == 0` (первый в цепочке) | `wreckLevels > 0` (следующие) |
|---|---|---|
| `0` | `udef = nullptr` (не ресёрректится) | `nullptr` |
| `-1` (по умолчанию) | `udef = cparams.unitDef` (можно) | `nullptr` |
| `> 0` (обычно `1`) | `udef = cparams.unitDef` | `udef = cparams.unitDef` |

### Ресурсы и реклейм

`CFeature::Initialize` выставляет `reclaimTime = fd->reclaimTime`, `defResources = resources = fd->cost` (metal/energy), `isReclaimable = fd->reclaimable`, `udef = params.unitDef`. Обломок юнита получает начальную позицию/скорость от родителя (`parentObj`), если передан (`pos = po->pos`, `speed = po->speed`).

`CFeature::CreateWreck(wreckLevel, smokeTime)` для фичи ([`Feature.cpp#L446-L460`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L446)): создаёт `FeatureLoadParams{nullptr, nullptr, FeatureDefs[def->deathFeatureDefID], pos, speed, -1, team, -1, heading, buildFacing, wreckLevel, smokeTime}` и вызывает `CreateWreckage`. Если новый обломок создан и родительская фича была частично реклеймлена, `deathFeature->resources *= resources / defResources` (пропорциональное уменьшение содержимого).

## Lua API обломков и ресёрректа

- `Spring.CreateUnitWreck(unitID, wreckLevel?, doSmoke?)` — `wreckLevel` по умолчанию `1` (внутри передаётся `wreckLevel - 1`), `doSmoke` по умолчанию `true` (множитель `smokeTime = 1`, иначе `0`). Возвращает `featureID`/nil. [`LuaSyncedCtrl.cpp#L5533-L5560`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5533).
- `Spring.CreateFeatureWreck(featureID, wreckLevel?, doSmoke?)` — `wreckLevel` по умолчанию `1`, `doSmoke` по умолчанию `false`. Возвращает `featureID`/nil.
- `Spring.GetFeatureResurrect(featureID)` → `featureDefName` (имя `udef->name` или `""`, если `udef == nullptr`), `buildFacing` (0..3). **Прогресс не возвращается.**
- `Spring.SetFeatureResurrect(featureID, unitDef?, facing?, progress?)` — `unitDef` — ID/имя/`-1` для снятия (`nil` — не менять); `facing` — строка/число (если `nil` — не менять); `progress` — `clamp(..., 0, 1)`, если не `nil`. См. [`LuaSyncedCtrl.cpp#L5011-L5041`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5011).
- `Spring.GetFeatureResources(featureID)` → `metal, defMetal, energy, defEnergy, reclaimLeft, reclaimTime`.
- `Spring.SetFeatureResources(featureID, metal, energy, reclaimTime?, reclaimLeft?, defMetal?, defEnergy?)` — `metal`/`energy` clamp в `[0, defResources]`, `reclaimTime` clamp `[1, 1e6]`, `reclaimLeft` clamp `[0,1]`.
- `Spring.SetFeatureReclaim(featureID, reclaimLeft)`, `SetFeatureReclaimable(featureID, boolean)`.
- `FeatureCreated`/`FeatureDestroyed`/`FeatureDamaged`/`FeaturePreDamaged` — Lua call-in'ы (не функции таблицы `Spring`); см. [feature-lifecycle.md](feature-lifecycle.md).

## Типичные ошибки

- В `UnitDef` указан `corpse`, но `FeatureDef` с этим именем отсутствует → в `PreInit` `featureDefID = -1`, обломка нет; `SanitizeUnitDefs` очищает `wreckName`.
- `UnitDef` без `corpse` → обломка нет даже при `Killed` → `1`.
- `Killed` в Lua-скрипте ничего не вернул и не вызвал `SetDeathScriptFinished` (или поток завис) → `deathScriptFinished` остаётся `false`, юнит не удаляется (зомби). Framework `unit_script.lua` гарантирует вызов `SetDeathScriptFinished(returnValue)` в конце потока `Killed`, в том числе при ошибке; при ручном `SetDeathScriptFinished` возвращайте `nil` (иначе вызовется дважды).
- `featureDead` ссылается на несуществующее имя → `deathFeatureDefID = -1`; запрос следующего уровня обломка вернёт `nullptr` (обломок не создаётся).
- Для цепочки из нескольких обломков `resurrectable=-1` (дефолт) у второго и далее уровня даёт `udef = nullptr`; задайте `resurrectable=1` во всех звеньях, если нужен ресёррект.
- `smokeTime=0` в `FeatureDef` — дыма нет; у обломка юнита `doSmoke` — множитель, а не абсолютное время.

## Ссылки

- [`rts/Sim/Features/FeatureHandler.cpp#L157-L184`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L157)
- [`rts/Sim/Features/Feature.cpp#L446-L460`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L446)
- [`rts/Sim/Units/Unit.cpp#L103-L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L103)
- [`rts/Lua/LuaSyncedCtrl.cpp#L5011-L5041`, `#L5533-L5590`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5011)
- [Юниты: смерть и обломки](../units/wrecks-and-death.md) · [Реклейм/ресёррект](reclaim-resurrect.md) · [FeatureDef](../definitions/featuredefs/index.md)
