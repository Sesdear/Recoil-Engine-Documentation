# Жизненный цикл фичи

**Статус:** `VERIFIED_SOURCE` (`Feature.cpp`, `FeatureHandler.cpp`, `FeatureDefHandler.cpp`, `LuaHandle.cpp`, `LuaHandleSynced.cpp`, `LuaSyncedCtrl.cpp`).

## Создание

1. **С карты:** `CFeatureHandler::LoadFeaturesFromMap()` читает `readMap->GetFeatureInfo`; для каждой записи `MapFeatureInfo` находит `FeatureDef` по `readMap->GetFeatureTypeName(featureType)` и вызывает `LoadFeature(FeatureLoadParams)` с `pos = (x, GetHeightReal(x,z), z)`, `heading = rotation`, `facing = FACING_SOUTH`, `featureID = -1`, `teamID = allyTeamID = -1`, `wreckLevels = 0`, `smokeTime = 0` ([`FeatureHandler.cpp#L64-L104`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L64)).
2. **Обломок юнита:** `CUnit::~CUnit` при `delayedWreckLevel >= 0` вызывает `CreateWreck(delayedWreckLevel - 1, 1)` → `CFeatureHandler::CreateWreckage(...)` (см. [wrecks.md](wrecks.md)).
3. **Обломок фичи:** `CFeature::DoDamage` при `health <= 0 && def->destructable` вызывает `CreateWreck(0, 0)` (создаёт фичу по `def->deathFeatureDefID`), затем `DeleteFeature(this)`; `CFeature::CreateWreck(wreckLevel, smokeTime)` — см. [wrecks.md](wrecks.md).
4. **Из Lua:** `Spring.CreateFeature(featureDef, x, y, z, heading?, teamID?, featureID?)` — `featureDef` строкой или ID; возвращает `FeatureID` или nil; `Spring.CreateUnitWreck`, `Spring.CreateFeatureWreck` — обломки.
5. **`CFeatureHandler::LoadFeature(params)`** ([`FeatureHandler.cpp#L107-L119`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L107)): проверяет `CanAddFeature(params.featureID)`; выделяет `CFeature` из `featureMemPool`; создаёт `Sim::registry` сущность; вызывает `CFeature::Initialize(params)`.

### `CFeature::Initialize(params)` (`Feature.cpp#L158-L265`)

- `def = params.featureDef`, `udef = params.unitDef`, `id = params.featureID`, `team = params.teamID`, `paletteIndex = team` (uint16), `allyteam = params.allyTeamID`, `heading = params.heading`, `buildFacing = params.facing`, `smokeTime = params.smokeTime`.
- `mass = def->mass`, `health = maxHealth = def->health`, `reclaimTime = def->reclaimTime`, `isReclaimable = def->reclaimable`, `defResources = resources = def->cost`, `crushResistance = def->crushResistance`.
- `noSelect = !def->selectable`; габариты `xsize`/`zsize` меняются местами при нечётном `buildFacing`.
- `moveCtrl.movementMask`/`velocityMask`: для обычных фич движение только по вертикали (`UpVector`), но `velocityMask` для деревьев (`drawType >= DRAWTYPE_TREE`) включает XZ (нужно для анимации падения при импульсе). Для обломков юнитов (`udef != nullptr`) движение разрешено по всем осям.
- Позиция: `Move(((po == nullptr)? params.pos : po->pos).cClampInMap(), false)`, где `po = params.parentObj`; скорость: `CWorldObject::SetVelocity((po == nullptr)? params.speed : po->speed)`.
- В зависимости от `def->drawType`:
  - `DRAWTYPE_NONE (-1)` — без модели и габаритов по модели;
  - `DRAWTYPE_MODEL (0)` — `def->LoadModel()`; при успехе `SetMidAndAimPos(model->relMidPos, ...)`, `SetRadiusAndHeight(model)`, `localModel.SetModel(model)`; при ошибке загрузки — лог `couldn't load model`;
  - иначе (`>= DRAWTYPE_TREE`): `TREE_RADIUS` (20): `SetMidAndAimPos(UpVector * TREE_RADIUS, ...)`, `SetRadiusAndHeight(TREE_RADIUS, 2*TREE_RADIUS)`; модель не загружается (процедурная отрисовка деревьев).
- `buildeeRadius = radius`; `UpdateMidAndAimPos()`; `UpdateTransformAndPhysState()`.
- `collisionVolume = def->collisionVolume`, `selectionVolume = def->selectionVolume`; затем `InitDefault(float4(radius, height, xsize*SQUARE_SIZE, zsize*SQUARE_SIZE))` — если у `FeatureDef` не задан кастомный объем, используется сфера/бокс по умолчанию.
- `featureHandler.AddFeature(this)` (вставка в `features[id]`, `activeFeatureIDs`, очередь обновления), `quadField.AddFeature(this)`, `ChangeTeam(team)`, `UpdateCollidableStateBit(...SOLIDOBJECTS, def->collidable)`, `Block()`, `MoveTypes::RegisterFeatureForUnitTrapCheck(this)`.
- События: `eventHandler.RenderFeaturePreCreated(this)` → `eventHandler.FeatureCreated(this)` → `eventHandler.RenderFeatureCreated(this)`. В Lua гаджет получает `FeatureCreated(featureID, allyTeamID)` и может, например, вызвать `Spring.SetFeatureBlocking`/`SetFeatureResurrect`/`SetFeatureNoSelect`.

## Обновление

`CFeatureHandler::Update()` ([`FeatureHandler.cpp#L195-L224`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L195)):

- раз в 32 кадра (`(frameNum & 31) == 0`) пытается вернуть в пул ID из `deletedFeatureIDs`; `TryFreeFeatureID` откладывает освобождение, пока `CBuilderCaches::IsFeatureBeingReclaimed(id)` истинно;
- по `updateFeatures` вызывает `UpdateFeature(f)`:
  - если `f->deleteMe` — `Sim::registry.destroy`, `eventHandler.RenderFeatureDestroyed(f)`, `eventHandler.FeatureDestroyed(f)` (Lua `FeatureDestroyed(featureID, allyTeamID)`), `deletedFeatureIDs.push_back(id)`, удаление из `activeFeatureIDs`, `features[id] = nullptr`, `featureMemPool.free(f)`, возврат `true`; освобождение ID в пул произойдёт при следующей очистке (`& 31`), когда `CBuilderCaches::IsFeatureBeingReclaimed` вернёт `false`;
  - иначе `f->Update()`; если вернул `false` — `inUpdateQue = false` и фича удаляется из очереди обновления.
- `CFeatureHandler::UpdatePreFrame()` вызывает `UpdatePrevFrameTransform()` для всех active-фич (интерполяция рендера).

`CFeature::Update()` ([`Feature.cpp#L650-L679`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L650)):

1. `UpdatePosition()`: при `moveCtrl.enabled` — `speed = velVector += accVector` и обновление QuadField; иначе drag + гравитация (`UpdateVelocity`), горизонтальное/вертикальное движение, удержание над землёй, clamp в границы карты; проверка `moveCtrl` в `UpdateVelocity`: в воде вертикальная гравитация умножается на `(1 - def->floating)`; при `moveCtrl.enabled` возврат `true` всегда, при смещении без moveCtrl — `true`, иначе `false`.
2. `continueUpdating = UpdatePosition() | (smokeTime != 0) | (fireTime != 0) | def->geoThermal`.
3. **Дым (`smokeTime != 0`):** примерно каждый 4-й кадр (`!((frameNum + id) & 3)`) при `projectileHandler.GetParticleSaturation() < 0.7f` создаёт `CBubbleProjectile` (если `pos.y < 0`) или `CSmokeProjectile`; `smokeTime` уменьшается на 1 каждый `Update`.
4. **Огонь (`fireTime != 0`):** при `fireTime == 1` вызывается `featureHandler.DeleteFeature(this)`; затем `fireTime = max(fireTime - 1, 0)`. `CFeature::StartFire()` (если `fireTime == 0 && def->burnable`) ставит `fireTime = 200 + gsRNG.NextInt(GAME_SPEED)` и добавляет фичу в очередь обновления. **В `2026.11.11` `StartFire` не создаёт `CFireProjectile`:** поиск по `rts/` показывает, что класс `CFireProjectile` (`rts/Sim/Projectiles/FireProjectile.*`) нигде не инстанцируется; огонь на фиче представлен только таймером, по истечении которого фича удаляется (`PARTIAL` для визуала огня; не полагайтесь на `CFireProjectile`).
5. **Геотермальный дым:** `EmitGeoSmoke()` — примерно раз в 5 кадров ищет ближайший `CSolidObject` в `QuadField` (`GetSolidsExact` в точке `pos`, радиус 0), запоминает `solidOnTop`; если это `CUnit` с `unitDef->needGeo`, дым не спавнится; иначе при насыщенности частиц ниже порога (1.0 или 0.7 в зависимости от кадра) создаёт `CGeoThermSmokeProjectile`.

## Удаление

- `Spring.DestroyFeature(featureID)` → `DestroyFeatureCommon` → `CFeatureHandler::DeleteFeature(this)`.
- `CFeatureHandler::DeleteFeature(f)` ([`FeatureHandler.cpp#L148-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L148)): `SetFeatureUpdateable(f)` (если её нет в очереди — добавляет) и `f->deleteMe = true`. Фактическое удаление — в ближайшем `CFeatureHandler::Update()` (в том же кадре, если `Update` ещё не прошёл, иначе в следующем).
- При реклейме `CFeature::AddBuildPower` при `reclaimLeft <= 0` вызывает `featureHandler.DeleteFeature(this)` (в том же кадре, после чего возвращает `false`).
- При уничтожении уроном `CFeature::DoDamage` при `health <= 0 && def->destructable` сначала создаёт обломок `CreateWreck(0, 0)` (если `deathFeatureDefID` найден), затем `DeleteFeature(this)`.
- `~CFeature` вызывает `UnBlock()`, `quadField.RemoveFeature(this)`, а для `geoThermal` — `CGeoThermSmokeProjectile::GeoThermDestroyed(this)`.

## Lua-события и хуки

- `FeatureCreated(featureID, allyTeamID)`, `FeatureDestroyed(featureID, allyTeamID)`.
- `FeatureDamaged(featureID, featureDefID, featureTeam, damage, weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)` — вызывается после применения урона в `CFeature::DoDamage`; изменить урон здесь нельзя.
- `FeaturePreDamaged(featureID, featureDefID, featureTeam, damage, weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam) -> newDamage, impulseMult` — вызывается до `ApplyImpulse`/вычитания здоровья; `true`-возврат/`newDamage`/`impulseMult` см. [`LuaHandleSynced.cpp#L1574-L1625`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1574). В `CFeature::DoDamage` при получении непустого значения хук `return`-ит без применения урона вообще, поэтому для изменения урона возвращайте `newDamage, impulseMult` (а не `true`); `impulseMult` влияет на импульс (и на анимацию падения деревьев).
- `AllowFeatureCreation(featureDefID, teamID, x, y, z) -> boolean` — вызывается из `CFeatureHandler::CreateWreckage` перед созданием обломка; для `LoadFeaturesFromMap`/`CreateFeature` этот хук не вызывается.
- `AllowFeatureBuildStep(builderID, builderTeam, featureID, featureDefID, part) -> boolean` — на каждый шаг ремонта/реклейма/ресёрректа; `part` положителен для ремонта/ресёрректа и отрицателен для реклейма.

## Ссылки

- [`rts/Sim/Features/FeatureHandler.cpp#L64-L224`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L64)
- [`rts/Sim/Features/Feature.cpp#L158-L265`, `#L267-L460`, `#L650-L733`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L158)
- [`rts/Lua/LuaHandle.cpp#L2105-L2205`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2105)
- [`rts/Lua/LuaHandleSynced.cpp#L1059-L1135`, `#L1574-L1625`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1059)
- [`rts/Lua/LuaSyncedCtrl.cpp#L4842-L5050`, `#L5462-L5590`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4842)
