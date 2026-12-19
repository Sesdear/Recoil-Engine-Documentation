# Реклейм, ресёррект и взаимодействие с фичами

**Статус:** `VERIFIED_SOURCE` (`Feature.cpp#L267-L460`, `Builder.cpp#L390-L490`, `FeatureHandler.cpp`, `LuaSyncedCtrl.cpp`, `ModInfo.cpp`). Механика юнитов — [units/repair-reclaim-capture.md](../units/repair-reclaim-capture.md).

## Реклейм и «ремонт» фич: `CFeature::AddBuildPower(builder, amount)`

[`Feature.cpp#L267-L423`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L267):

### `amount > 0` — восстановление ресурсов перед ресёрректом

- Если `udef == nullptr` — `false` (нересёрректируемая фича не «ремонтируется»).
- `isRepairingBeforeResurrect = true`; если `reclaimLeft >= 1` или `reclaimLeft <= 0` — `false`.
- `step = amount / reclaimTime`; `resourceUse = defResources * step` (вектор metal/energy). Проверяется `builderTeam->HaveResources(resourceUse)` и `AllowFeatureBuildStep(builder, this, step)`.
- При разрешении: `builder->UseResources(resourceUse)`; `resources += resourceUse` (`.cap_at(defResources)`); `reclaimLeft = clamp(reclaimLeft + step, 0, 1)`; если `reclaimLeft >= 1` → `isRepairingBeforeResurrect = false`; если `reclaimLeft <= 0` (изменено гаджетом в хуке) → `DeleteFeature(this)` и `false`; иначе `true`.
- При отказе ресурсов/хука: `builderTeam->resPull += resourceUse`, возврат `false`.
- То есть при `reclaimMethod != 1` (gradual/chunk) перед ресёрректом нужно сначала «поднять» `reclaimLeft` до `1`, потратив ресурсы; после этого можно ресёрректить.

### `amount < 0` — собственно реклейм

- Если `!isReclaimable` или `reclaimLeft <= 0` — `false`.
- Защита от эксплойта: если `isRepairingBeforeResurrect && modInfo.reclaimMethod > 1` — `false`.
- `multiReclaim == 0 && lastReclaimFrame == frameNum` → `true` без прогресса (не более одного «списания» на фичу за кадр).
- `step = -amount / reclaimTime` (положительная доля); `AllowFeatureBuildStep(builder, this, -step)` (отрицательный `part`) — при `false` возврат `false`.
- `reclaimLeftTemp = max(0, reclaimLeft - step)`; `oldReclaimLeft = reclaimLeft`; `fractionReclaimed = oldReclaimLeft - reclaimLeftTemp`; `resourceFraction = (defResources * fractionReclaimed).cap_at(resources)` (не вернуть больше оставшегося).
- `resourceCost = resourceFraction.metal * modInfo.reclaimFeatureCostFactor` (`SResourcePack`, то есть стоимость реклейма фичи пропорциональна доле металла и `reclaimFeatureCostFactor`; настраивается в `modrules.lua` секция `reclaim`: `featureCostFactor`/`featureEnergyCostFactor`, по умолчанию `{0, 0}`).
- Формируется `SResourceOrder`: `use = resourceCost`, `add` зависит от `modInfo.reclaimMethod` (из `modrules.lua`, по умолчанию `1`):
  - если `reclaimLeftTemp == 0` (фича полностью реклеймлена) — `order.add = resources` (все остатки разом, независимо от метода);
  - `reclaimMethod == 0` (gradual) — `order.add = resourceFraction` каждый шаг;
  - `reclaimMethod == 1` (all-at-end) — `add = 0` до финального шага (см. предыдущее правило);
  - `reclaimMethod > 1` (chunks, `1/N`) — возвращается `defResources * (numChunks * chunkSize)` за пересечённые границы чанков (`ChunkNumber = ceil(f * reclaimMethod)`), `.cap_at(resources)`.
- `builder->IssueResourceOrder(&order)` — если `false`, возврат `false` **до** изменения `resources`/`reclaimLeft`.
- `resources -= order.add; reclaimLeft = reclaimLeftTemp; lastReclaimFrame = frameNum`.
- Если `reclaimLeft <= 0` — `featureHandler.DeleteFeature(this)`, возврат `false`; иначе `true`.

`modInfo.reclaimMethod` (по умолчанию `1`), `multiReclaim` (по умолчанию `0`), `reclaimFeatureCostFactor` (`reclaimTbl.featureCostFactor`/`featureEnergyCostFactor`) читаются в `ModInfo.cpp#L272-L289`.

## Огонь, дым, тесла и геотермальный дым

- `CFeature::StartFire()` (`Feature.cpp#L684-L695`): если `fireTime != 0` или `!def->burnable` — выход; `fireTime = 200 + gsRNG.NextInt(GAME_SPEED)` (200..200+GAME_SPEED-1 кадров); `featureHandler.SetFeatureUpdateable(this)`. Вызывается из `CWeaponProjectile::Collision(CFeature*)` с вероятностью `fireStarter`. Также `StartFire` есть в `CFireProjectile::Update`, но **в `2026.11.11` `CFeature::StartFire` не создаёт `CFireProjectile`**, и поиск по `rts/` не находит инстанцирования этого класса. По достижении `fireTime == 1` `CFeature::Update` вызывает `DeleteFeature(this)`. Таким образом, горение фичи в этой версии — только таймер удаления (`PARTIAL` относительно визуала огня).
- `smokeTime`: `CFeature::Update` каждые 4 кадра создаёт `CBubbleProjectile` (если `pos.y < 0`) или `CSmokeProjectile` при `GetParticleSaturation() < 0.7f`; таймер уменьшается на 1 за кадр; `Spring.SetFeatureSmokeTime(featureID, seconds)` переводит секунды в кадры (`* GAME_SPEED`), добавляет фичу в очередь при переходе `0 → >0`.
- `Spring.SetFeatureFireTime(featureID, seconds)` — аналогично `fireTime = seconds * GAME_SPEED`; при `> 0` фича в очереди; при достижении 1 удаляется.
- `EmitGeoSmoke`: раз в 5 кадров (с учётом `id % 5`) ищет ближайший `CSolidObject` в точке `pos` (`GetSolidsExact`); если это `CUnit` с `needGeo` — дым скрыт; иначе при насыщенности частиц ниже 1.0/0.7 создаёт `CGeoThermSmokeProjectile`.

## Ресёррект

- Ресёррект возможен, если `CFeature::udef != nullptr` (см. таблицу `resurrectable` в [wrecks.md](wrecks.md)).
- `CBuilder::UpdateResurrect` (`rts/Sim/Units/UnitTypes/Builder.cpp#L390-L483`):
  - если `modInfo.reclaimMethod != 1 && targetFeature->reclaimLeft < 1` — сначала восстанавливает ресурсы/`reclaimLeft` через `AddBuildPower(this, resurrectSpeed)` (положительный `amount`), пока `reclaimLeft < 1`;
  - `step = resurrectSpeed / resurrecteeDef->buildTime`; проверяет `AllowFeatureBuildStep(builder, feature, step)`; стоимость ресёрректа — `resurrecteeDef->cost * step * modInfo.resurrectCostFactor` (по умолчанию `{0.0f, 0.5f}`: металл 0, энергия 0.5; в `ModInfo.cpp#L305-L307` из `modrules.lua` секции `resurrect` читается только `energyCostFactor`, металлическая часть остаётся 0); `UseResources(...)` списывает ресурсы; при нехватке/запрете прогресс не растёт;
  - `resurrectProgress += step` clamp до 1; спавн наночастиц; при достижении 1: `curResurrectee->UnBlock()`, `unitLoader->LoadUnit(UnitLoadParams{resurrecteeDef, this, pos, ZeroVector, -1, team, buildFacing, false, false})`, `resurrectee->SetSoloBuilder(this, resurrecteeDef)`, `SetHeading(curResurrectee->heading, ...)`, всем ресёрректорам-помощникам с `CMD_RESURRECT` на эту фичу назначается `lastResurrected`, `featureHandler.DeleteFeature(curResurrectee)` (удаление на следующий кадр), `StopBuild(true)`.

  Внимание: код возврата `AddBuildPower` при `amount > 0` в `UpdateResurrect` не проверяется; если `reclaimLeft < 1` и `reclaimMethod != 1`, метод просто повторно вызывает `AddBuildPower(this, resurrectSpeed)` и возвращает `true` до тех пор, пока запас не восстановится до 1.
- У строителя для ресёрректа должны быть `canResurrect=true` (и `resurrectSpeed > 0`, по умолчанию = `buildSpeed`), `canResurrect` вычисляется в `UnitDef.cpp#L399` как `GetBool("canResurrect", false) && resurrectSpeed > 0`.
- Lua-управление: `Spring.SetFeatureResurrect(featureID, unitDef?, facing?, progress?)` (см. [wrecks.md](wrecks.md)), `SetFeatureResources`, `SetFeatureReclaim`, `AllowFeatureBuildStep` для разрешения/запрета шагов; `GetFeatureResurrect(featureID)` возвращает имя типа юнита и `buildFacing` (прогресс не возвращается).

## Lua API фич (сводка проверенных функций)

- **Создание/удаление/передача:** `Spring.CreateFeature(defNameOrID, x, y, z, heading?, teamID?, featureID?)` → `featureID`/nil; `Spring.DestroyFeature(featureID)` → `DeleteFeature`; `Spring.TransferFeature(featureID, teamID)` (`ChangeTeam`); `Spring.CreateUnitWreck`, `Spring.CreateFeatureWreck`.
- **Чтение:** `Spring.GetFeatureDefID`, `GetFeatureHealth`, `GetFeatureReclaimable`, `GetFeatureResurrect`, `GetFeatureTeam`, `GetFeatureAllyTeam`, `GetFeaturePosition`, `GetFeatureRadius`, `GetFeatureHeight`, `GetFeatureMass`, `GetFeatureResources` (6 значений), `GetFeatureBlocking`, `GetFeatureNoSelect`, `GetFeatureVelocity`, `GetFeatureRotation`, `GetFeatureDirection`, `GetFeatureHeading`, `GetFeatureFireTime`, `GetFeatureSmokeTime`, `GetFeatureResurrect`, `GetFeatureRulesParam(s)`; массовые — `GetAllFeatures`, `GetFeaturesInRectangle/InSphere/InCylinder` (проверено наличие регистраций в `LuaSyncedRead.cpp`; см. сгенерированный Lua API).
- **Запись:** `SetFeatureHealth(featureID, health, checkDestruction?)`, `SetFeatureMaxHealth(featureID, maxHealth)`, `AddFeatureDamage(featureID, damage, paralyze?, attackerID?, weaponID?, impulseX?, impulseY?, impulseZ?)`, `SetFeatureReclaim(featureID, reclaimLeft)`, `SetFeatureResources(featureID, metal, energy, reclaimTime?, reclaimLeft?, defMetal?, defEnergy?)`, `SetFeatureReclaimable`, `SetFeatureResurrect`, `SetFeatureAlwaysVisible`, `SetFeatureUseAirLos`, `SetFeatureBlocking` (`isBlocking, isSolidObjectCollidable, isProjectileCollidable, isRaySegmentCollidable, crushable, blockEnemyPushing, blockHeightChanges` — все опциональны), `SetFeatureNoSelect`, `SetFeatureMidAndAimPos`, `SetFeatureRadiusAndHeight`, `SetFeatureMass`, `SetFeaturePosition`, `SetFeatureVelocity`, `SetFeatureRotation`, `SetFeatureDirection`, `SetFeatureHeadingAndUpDir`, `SetFeatureMoveCtrl`, `SetFeaturePhysics`, `SetFeaturePieceVisible`, `SetFeaturePieceMatrix`, `SetFeatureCollisionVolumeData`, `SetFeaturePieceCollisionVolumeData`, `SetFeatureFireTime`, `SetFeatureSmokeTime`, `SetFeatureRulesParam`.
- **События/хуки:** `FeatureCreated(featureID, allyTeamID)`, `FeatureDestroyed(featureID, allyTeamID)`, `FeatureDamaged`, `FeaturePreDamaged` (возврат `newDamage, impulseMult`), `AllowFeatureCreation(featureDefID, teamID, x, y, z)`, `AllowFeatureBuildStep(builderID, builderTeam, featureID, featureDefID, part)`. `FeaturePreDamaged` при возврате `true` (как boolean) полностью отменяет применение урона в `CFeature::DoDamage`; для изменения урона возвращайте числа.

## Ссылки

- [`rts/Sim/Features/Feature.cpp#L267-L460`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L267)
- [`rts/Sim/Units/UnitTypes/Builder.cpp#L390-L483`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L390)
- [`rts/Lua/LuaSyncedCtrl.cpp#L4842-L5050`, `#L5280-L5515`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4842)
- [`rts/Sim/Misc/ModInfo.cpp#L272-L289`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L272)
- [Обломки](wrecks.md) · [Жизненный цикл](feature-lifecycle.md) · [Features на карте](map-features.md) · [Юниты: реклейм/ресёррект](../units/repair-reclaim-capture.md)
