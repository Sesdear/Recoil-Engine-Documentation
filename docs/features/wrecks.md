# Обломки (wrecks) и цепочка `featureDead`

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`Unit.cpp`, `FeatureHandler.cpp`, `Feature.cpp`, `LuaSyncedCtrl.cpp`). См. также [units/wrecks-and-death.md](../units/wrecks-and-death.md).

Страница описывает, как юнит назначает себе обломок, как уровень обломка из скрипта смерти выбирает `FeatureDef` и как цепочка `featureDead` продолжается дальше. Если вы создаёте фичу с нуля, начните с [Features: как создать объект окружения](index.md).

## 1. Назначение обломка юниту

- `UnitDef.corpse` (строковое имя `FeatureDef`) читается в `UnitDef.cpp` в поле `wreckName`. `UnitDefs[id].wreckName` доступно в Lua.
- `CUnit::PreInit`: `featureDefID = -1`; если `unitDef->wreckName` непусто, ищет `FeatureDef` через `featureDefHandler->GetFeatureDef(wreckName)` (string), при успехе `featureDefID = fd->id`; иначе оставляет `-1`.
- `CUnitDefHandler::SanitizeUnitDefs` при отсутствии `FeatureDef` очищает `wreckName` (с предупреждением из `GetFeatureDef`).

## 2. Уровень обломка (`delayedWreckLevel`)

- `CUnit::ForcedKillUnit` в конце запускает `script->Killed()` (если `deathScriptFinished` ещё false и `wd`/взрывы обработаны). В Lua-скрипте `Killed(recentDamage, maxHealth)` должен **вернуть число** `wreckLevel` либо вызвать `Spring.UnitScript.SetDeathScriptFinished(wreckLevel)` (framework сам вызывает его по возврату). В COB `Killed` возвращает число.
- `CUnit::KilledScriptFinished(wreckLevel)`: `deathScriptFinished = true; delayedWreckLevel = wreckLevel;`.
- Дефолт `delayedWreckLevel` — `-1` (без обломка). Если `Killed` отсутствует/не вернул число у Lua (`CLuaUnitScript::Killed`) — `unit->KilledScriptFinished(unit->delayedWreckLevel)` (обычно `-1`). Если `Killed` у COB не имеет `return`, `ThreadCallback(CBKilled, retCode = -1)` → `KilledScriptFinished(-1)`.
- Пока `deathScriptFinished == false`, `CUnitHandler::QueueDeleteUnit` не ставит юнит на удаление (юнит остаётся «зомби» до завершения скрипта смерти; это нужно для анимации/эффектов).

## 3. Создание обломка в деструкторе

`CUnit::~CUnit`:

- для зданий (`IsBuildingUnit()`) сначала `UnBlock()`, чтобы площадка освободилась до спавна обломка (для мобильных — `UnBlock()` позже);
- если `delayedWreckLevel >= 0` — вызывает `CreateWreck(delayedWreckLevel - 1, 1)`;
- `CUnit::CreateWreck(int wreckLevel, int smokeTime)` → `featureHandler.CreateWreckage(FeatureLoadParams{this, unitDef, FeatureDefs[featureDefID], {}, {}, -1, team, -1, heading, buildFacing, wreckLevel, smokeTime})`.

## 4. `CFeatureHandler::CreateWreckage(cparams)`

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

`CFeature::CreateWreck(wreckLevel, smokeTime)` для фичи: создаёт `FeatureLoadParams{nullptr, nullptr, FeatureDefs[def->deathFeatureDefID], pos, speed, -1, team, -1, heading, buildFacing, wreckLevel, smokeTime}` и вызывает `CreateWreckage`. Если новый обломок создан и родительская фича была частично реклеймлена, `deathFeature->resources *= resources / defResources` (пропорциональное уменьшение содержимого).

## Lua API обломков и ресёрректа

- `Spring.CreateUnitWreck(unitID, wreckLevel?, doSmoke?)` — `wreckLevel` по умолчанию `1` (внутри передаётся `wreckLevel - 1`), `doSmoke` по умолчанию `true` (множитель `smokeTime = 1`, иначе `0`). Возвращает `featureID`/nil.
- `Spring.CreateFeatureWreck(featureID, wreckLevel?, doSmoke?)` — `wreckLevel` по умолчанию `1`, `doSmoke` по умолчанию `false`. Возвращает `featureID`/nil.
- `Spring.GetFeatureResurrect(featureID)` → `featureDefName` (имя `udef->name` или `""`, если `udef == nullptr`), `buildFacing` (0..3). **Прогресс не возвращается.**
- `Spring.SetFeatureResurrect(featureID, unitDef?, facing?, progress?)` — `unitDef` — ID/имя/`-1` для снятия (`nil` — не менять); `facing` — строка/число (если `nil` — не менять); `progress` — `clamp(..., 0, 1)`, если не `nil`.
- `Spring.GetFeatureResources(featureID)` → `metal, defMetal, energy, defEnergy, reclaimLeft, reclaimTime`.
- `Spring.SetFeatureResources(featureID, metal, energy, reclaimTime?, reclaimLeft?, defMetal?, defEnergy?)` — `metal`/`energy` clamp в `[0, defResources]`, `reclaimTime` clamp `[1, 1e6]`, `reclaimLeft` clamp `[0, 1]`.
- `Spring.SetFeatureReclaim(featureID, reclaimLeft)`, `SetFeatureReclaimable(featureID, boolean)`.
- `FeatureCreated`/`FeatureDestroyed`/`FeatureDamaged`/`FeaturePreDamaged` — Lua call-in'ы (не функции таблицы `Spring`); см. [feature-lifecycle.md](feature-lifecycle.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| В `UnitDef` указан `corpse`, но обломка нет | `FeatureDef` с этим именем отсутствует → в `PreInit` `featureDefID = -1`; `SanitizeUnitDefs` очищает `wreckName` | Создать `FeatureDef` с точным именем или исправить `corpse`; проверить лог |
| `UnitDef` без `corpse` не оставляет обломка | Нет `wreckName` | Добавить `corpse = "my_wreck"` в `UnitDef` |
| Юнит не удаляется после смерти (зомби) | `Killed` в Lua-скрипте ничего не вернул и не вызвал `SetDeathScriptFinished`, или поток завис → `deathScriptFinished` остаётся `false` | Framework `unit_script.lua` гарантирует вызов `SetDeathScriptFinished(returnValue)` в конце потока `Killed`, в том числе при ошибке; при ручном `SetDeathScriptFinished` возвращайте `nil` (иначе вызовется дважды) |
| Цепочка `wreckLevels` уходит не туда | `Killed` вернул `2`, а не `1`; `wreckLevels = delayedWreckLevel - 1`, поэтому `Killed → 1` — исходный `corpse` | Вернуть `1` для первого обломка, `2` для второго звена `featureDead` и т. д. |
| `featureDead` не даёт следующий обломок | Имя не существует → `deathFeatureDefID = -1`; запрос следующего уровня вернёт `nullptr` | Проверить точное имя `FeatureDef`; `GetFeatureDefByID(-1)` = `nullptr` |
| Второй и далее обломок нельзя ресёрректить | Для цепочки из нескольких обломков `resurrectable = -1` (дефолт) у второго и далее уровня даёт `udef = nullptr` | Задать `resurrectable = 1` во всех звеньях цепочки, если нужен ресёррект |
| `smokeTime = 0` в `FeatureDef` — дыма нет | Значение умножается на множитель `FeatureLoadParams::smokeTime`; у обломка юнита `doSmoke` — множитель, а не абсолютное время | Задать `smokeTime > 0` и `doSmoke = true` (или `CreateUnitWreck(..., true)`) |
| `Spring.CreateUnitWreck` не создаёт фичу | `featureDefID` у юнита не назначен или `AllowFeatureCreation` вернул `false` | Проверить `UnitDef.corpse` и хук `AllowFeatureCreation`; `CreateUnitWreck` требует валидный `unitID` |
| Обломок без `resurrectable` «исчезает» после ресёрректа | При `resurrectable = 0` `udef = nullptr`, ресёррект не запускается | Задать `resurrectable = 1` (или `-1` для первого звена) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CUnit::PreInit` (`rts/Sim/Units/Unit.cpp#L208-L226`): `featureDefID` по `unitDef->wreckName`; `CUnitDefHandler::SanitizeUnitDefs` очищает `wreckName` при отсутствии `FeatureDef`.
    - `CUnit::~CUnit` (`Unit.cpp#L103-L162`): `IsBuildingUnit()` → `UnBlock()`; при `delayedWreckLevel >= 0` — `CreateWreck(delayedWreckLevel - 1, 1)`; `CreateWreck` → `featureHandler.CreateWreckage(FeatureLoadParams{...})`.
    - `CUnit::KilledScriptFinished` (`Unit.h#L236`): `deathScriptFinished = true; delayedWreckLevel = wreckLevel;`; `CUnit::ForcedKillUnit` запускает `Killed()`, Lua `CLuaUnitScript::Killed`, COB `ThreadCallback(CBKilled)`.
    - `CFeatureHandler::CreateWreckage` (`rts/Sim/Features/FeatureHandler.cpp#L157-L184`): цикл по `wreckLevels`/`deathFeatureDefID`; `AllowFeatureCreation`; `params.unitDef` по `resurrectable`; `params.smokeTime = fd->smokeTime * cparams.smokeTime`; `LoadFeature`.
    - `CFeature::CreateWreck` (`Feature.cpp#L446-L460`): `FeatureLoadParams{nullptr, nullptr, FeatureDefs[def->deathFeatureDefID], pos, speed, -1, team, -1, heading, buildFacing, wreckLevel, smokeTime}`; `CreateWreckage`; пропорциональное уменьшение `resources` при частичном реклейме.
    - `Spring.CreateUnitWreck`/`CreateFeatureWreck` (`LuaSyncedCtrl.cpp#L5533-L5590`): `wreckLevel = optint(2, 1) - 1`, `doSmoke` по умолчанию `true`/`false`; `Spring.GetFeatureResurrect` (`LuaSyncedRead.cpp#L7297-L7318`), `SetFeatureResurrect` (`LuaSyncedCtrl.cpp#L5011-L5041`).
    - `CFeature::DoDamage`: `CreateWreck(0, 0)` при `health <= 0 && destructable`; `CFeature::Update`: удаление при `fireTime == 1` (`Feature.cpp#L650-L733`).

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Unit.cpp#L103-L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L103)
    - [`rts/Sim/Units/Unit.cpp#L208-L226`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L208)
    - [`rts/Sim/Units/Unit.h#L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L236)
    - [`rts/Sim/Features/FeatureHandler.cpp#L157-L184`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L157)
    - [`rts/Sim/Features/Feature.cpp#L446-L460`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L446)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L5011-L5041`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5011), [`#L5533-L5590`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5533)
    - Статус: `VERIFIED_SOURCE`.

## Связанные материалы

- [Юниты: смерть и обломки](../units/wrecks-and-death.md) · [Реклейм и ресёррект](reclaim-resurrect.md) · [FeatureDef](../definitions/featuredefs/index.md)
- [Features: как создать объект окружения](index.md) · [Жизненный цикл фичи](feature-lifecycle.md) · [FeatureDef: ключи и Lua-прокси](featuredefs.md)
- [Примеры фич](examples.md) · [Юниты: редактор UnitDef](../definitions/unitdefs/index.md)

## Следующий шаг

Разберитесь, как работает реклейм и ресёррект, — переходите к [Реклейму и ресёрректу](reclaim-resurrect.md).
