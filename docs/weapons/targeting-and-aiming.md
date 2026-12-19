# Наведение и выбор цели

**Статус:** `VERIFIED_SOURCE` (`Weapon.cpp`, `Weapon.h`, `GameHelper.cpp`, `WeaponDef.cpp`). Здесь — как движок выбирает цель, проверяет досягаемость и когда вызывает скрипт наведения.

## Данные цели `SWeaponTarget`

`rts/Sim/Weapons/WeaponTarget.h#L14`: `TargetType` = `Target_None`, `Target_Unit`, `Target_Pos`, `Target_Intercept`. Поля: `unit`, `groundPos`, `intercept` (снаряд-цель перехвата), `isUserTarget`, `isAutoTarget`, `isManualFire`. Цель может быть;

- **юнит** (`AttackUnit`, `TryTargetRotate(const CUnit*, ...)`);
- **точка земли** (`AttackGround`, `TryTargetRotate(const float3&, ...)`, `AdjustTargetPosToWater` — поднимает `y` до земли/воды для `waterweapon`, ограничивает FPS-режим);
- **снаряд** (`Target_Intercept` — для `interceptor`-оружия; `WeaponTarget(Target_Intercept)`).

## Проверка цели (`CWeapon::TestTarget` и `TestRange`)

`TestTarget(pos, trg)` (`Weapon.cpp#L1039`):

- `isManualFire != weaponDef->manualfire && owner->unitDef->canManualFire` → false (оружие с `commandfire`/`manualfire` требует ручного выстрела; `canManualFire` у юнита разрешает `CMD_MANUALFIRE`).
- **Юнит:** не сам владелец и не null; `(target->category & onlyTargetCategory) != 0`; мёртвый/падающий (`isDead`/`IsCrashing`) разрешены только при `modInfo.fireAtKilled`/`fireAtCrashing`; цель должна быть в LOS или радаре владельца (`losStatus[owner->allyteam] & (LOS_INLOS | LOS_INRADAR)`); нейтральная цель — только если `fireState >= FIRESTATE_FIREATNEUTRAL` и не `isUserTarget`; союзная — запрещена для автоцели (`!isUserTarget`); перевозимый враг — только при `modInfo.targetableTransportedUnits`.
- **Точка:** требуется `weaponDef->canAttackGround`.
- **Перехват:** `weaponDef->interceptor` должен быть ненулевым; `interceptSolo && target->IsBeingIntercepted()` → false; `trg.intercept->CanBeInterceptedBy(weaponDef)` — `(weaponDef->targetable & wd->interceptor) != 0`.
- Если `weaponDef->interceptor != 0`, оружие может целиться **только** в перехватываемые снаряды (`trg.type == Target_Intercept`), но не в юнитов/землю.
- `CWeapon::TestTarget` соответствует `weaponDef->waterweapon`: при `waterweapon=false` надводный владелец (`!owner->IsUnderWater()`) не может выбрать подводную цель (`TargetUnderWater(...) -> false`), а подводный владелец (`owner->IsUnderWater()`) не может выбрать цель в воде (`TargetInWater(...) -> false`). При `waterweapon=true` эти проверки отключены (подводные и надводные цели доступны). Отдельно `CanFire` запрещает выстрел из-под воды (`aimFromPos.y <= 0`) при `fireSubmersed=false`; `fireSubmersed` имеет fallback на `waterweapon` (`WeaponDef.cpp#L100-L102`).

`TestRange(tgtPos, trg)` (`Weapon.cpp#L1106`):

- `heightDiff = tgtPos.y - aimFromPos.y`; если `cylinderTargeting < 0.01` — сферическая (эллипсоидная) дальность `GetRange2D(0, heightDiff * heightmod)`; иначе цилиндр: `cylinderTargeting * range > |heightDiff * heightmod|` → `GetRange2D(0,0)`.
- Дальше проверяется `CheckTargetAngleConstraint(worldTargetDir, owner->GetObjectSpaceVec(mainDir))`:
  - `onlyForward` (нет `turret`, кроме `StarburstLauncher`): `maxForwardAngleDif = cos(maxAngle)` (`maxAngle` = `tolerance`, в 16-битных единицах), угол между `owner->frontdir` и направлением на цель;
  - иначе `maxMainDirAngleDif = cos(maxAngleDif * 0.5 * DEG_TO_RAD)` (из `UnitDefWeapon`), угол между `mainDir` (в системе юнита) и направлением на цель. `maxAngleDif=360` означает полный круг (`cos(180°) = -1`).
- `TryTarget(tgtPos, trg, preFire)` = `TestTarget` && (если автоцель — `TestRange` можно игнорировать при `isAutoTarget` и `autoTargetRangeBoost > 0`, иначе `TestRange`) && проверка `preFire` (дуло не под землёй) && `HaveFreeLineOfFire(GetAimFromPos(preFire), tgtPos, trg)`.
- `HaveFreeLineOfFire` (`Weapon.cpp#L1131`, переопределяется в `Cannon`, `BeamLaser`, `MissileLauncher`, `TorpedoLauncher`, `StarburstLauncher`, `BombDropper`, `Melee`): базовая проверка использует `TraceRay` или `TestCone` с `avoidFlags` (из `avoidFriendly`, `avoidFeature`, `avoidGround`, `avoidNeutral`, `avoidCloaked`; `WeaponLoader.cpp#L200`). Если разброс `< 0.001` — один `TraceRay`, иначе конус (`TestCone` с углом `AccuracyExperience() + SprayAngleExperience()`). `Cannon` проверяет параболическую траекторию через `CGround::TrajectoryGroundCol` и `TestTrajectoryCone`; `BeamLaser`/`LightningCannon` — трассировку луча.

## Автоматический выбор цели (`AutoTarget`)

`CWeapon::AutoTarget` (`Weapon.cpp#L733`) вызывает `CGameHelper::GenerateWeaponTargets(weapon, avoidUnit, targetPairs)` (`GameHelper.cpp#L658`), которая собирает всех врагов в радиусе сканирования (`range + autoTargetRangeBoost + (aimPos.y - minMapHeight) * heightmod`), фильтрует через `weapon->TestTarget` и `TestRange`, и сортирует по **возрастанию** приоритета (меньше — лучше).

Приоритет в `GenerateWeaponTargets` (`GameHelper.cpp#L680-L780`):

```text
priority = base * frontAngleFactor² * (dist2D * proximityPriority + range*0.4 + 100) * multipliers
```

где `base` учитывает:

- `avoidUnit` (текущая цель при `avoidTarget`) — ×10;
- цель только в радаре (не в LOS) — ×10 и позиция с ошибкой радара (`GetUnitPositionWithError`);
- цель в `badTargetCategory` — ×100;
- падающий (`IsCrashing`) — ×1000 (и запрещён без `fireAtCrashing`);
- `lastAttacker` (если атаковал недавно, `lastAttackFrame + 200`) — ×0.5 (приоритет возврата огня);
- парализованная цель (`unit->paralyzeDamage > (modInfo.paralyzeOnMaxHealth ? maxHealth : health)`), **если оружие само является парализатором** (`paralyzeDamageTime != 0` у его `damageArray`/`damages`): `targetPriority *= 4` — уже парализованная цель для парализатора менее приоритетна, чем непарализованная (для непарализатора множитель не применяется);
- цель за пределами номинального `range` (но в boost-зоне) — ×100000.
- Угловой фактор: `angleMod = (1 - worldMainDir.dot(targetDir)) * weaponAimAdjustPriority + 1`, `angleMul = angleMod²`.
- Урон: `damageMul = max(0.0001, damages.Get(armorType) * curArmorMultiple)`; в приоритете также `secDamage + targetHealth` (при LOS).

После генерации `AutoTarget` идёт по списку и берёт первую цель, прошедшую `TryTarget(SWeaponTarget(unit, false, autoTargetRangeBoost > 0))`, пропуская нейтральных при `fireState < FIRESTATE_FIREATNEUTRAL`. Если «хороших» целей нет, выбирается лучшая из `badTargetCategory`. `AllowWeaponAutoTarget()` (`Weapon.cpp#L679`) начинает с `eventHandler.AllowWeaponTargetCheck(owner->id, weaponNum, weaponDef->id)`: для watched `WeaponDef` Lua-хук может вернуть число `>= 0`, которое сразу становится ответом (`0` — не автонаводить, ненулевое — разрешить; вернуть `-1`/не определять хук — использовать стандартную логику). Далее стандартно отключают автонаведение: `weaponDef->noAutoTarget || noAutoTarget` (`manualfire || interceptor || isShield`), `fireState < FIRESTATE_FIREATWILL`, `slavedTo != nullptr`, `weaponDef->interceptor`, `!owner->commandAI->CanWeaponAutoTarget(this)`.

Callin `AllowWeaponTarget(attackerID, targetID, attackerWeaponNum, attackerWeaponDefID, defPriority)` вызывается при переборе целей (`GameHelper.cpp#L...`/`LuaHandleSynced.cpp#L1782`) и возвращает `(allowed, newPriority)` (если `allowed=false` цель отбрасывается, `newPriority` заменяет вычисленный приоритет).

## SLAVED-оружие и приоритеты

- `UnitDefWeapon::slaveTo` (входное имя `slaveTo`! `UnitDef.cpp#L36`) задаёт номер оружия (1-based), чью цель копирует данное оружие (`CWeapon::slavedTo`, `SlowUpdate` `SetAttackTarget(slavedTo->currentTarget)`). `slaveTo` загружается в `CWeaponLoader::InitWeapon` (только если `slavedTo > 0 && <= weapons.size()`). Такое оружие не ищет цель само (`AllowWeaponAutoTarget` возвращает `false`).
- Цель владельца (`owner->curTarget`, выставленная `AttackUnit`/`AttackGround` через `CAI`) имеет наивысший приоритет: `SlowUpdate` вызывает `Attack(owner->curTarget)`.
- `owner->lastAttacker` при `fireState == FIRESTATE_RETURNFIRE` — пытается атаковать последнего нападавшего.
- `avoidTarget` (`CWeapon::avoidTarget`, bool; по умолчанию `false`) — при `true` и наличии юнита-цели `AutoTarget` передаёт текущую цель как `avoidUnit` (её приоритет умножается на 10); при успешной `CWeapon::Attack(newTarget)` (после `TryTarget` и `SetAttackTarget`) флаг сбрасывается.

## Скриптовое наведение (Lua unit script / COB)

`CWeapon::UpdateAim` → `CallAimingScript(!weaponDef->allowNonBlockingAim)` (`Weapon.cpp#L359-L431`):

- `CanCallAimingScript(validAngle)`: вызов разрешён, если прошло `reaimTime` кадров с прошлого (`reaimTime = GAME_SPEED >> 1 = 15` по умолчанию, `Weapon.cpp#L137`), **или** `wantedDir.dot(lastRequestedDir) <= maxFireAngle` (`firetolerance`, по умолчанию 3640 = 20°), **или** угол больше 20° (константа `cos(20°)`). Скрипт может форсировать вызов через `Spring.SetUnitWeaponState(unitID, weaponNum, "forceAim", 1)` (сдвигает `lastAimedFrame`).
- В скрипт передаются `AimWeapon(weaponNum, heading, pitch)` в **радианах**, в локальной системе юнита (`heading = -atan2(localX, localZ)`, `pitch = asin(localY)`), где `heading/pitch` — направление `wantedDir` относительно `owner->rightdir/updir/frontdir`. Для `PlasmaRepulser` вызывается `AimShield(weaponNum)` (без углов; `CobInstance::AimShieldWeapon` передаёт 0,0 в старый `AimWeaponX`).
- `CWeapon::CallAimingScript(bool waitForAim)` (`Weapon.cpp#L397-L430`) вызывается из `UpdateAim()` с `waitForAim = !weaponDef->allowNonBlockingAim`:
  - `CanCallAimingScript(angleGood &= CheckAimingAngle())` проверяет только условия вызова: `frameNum >= lastAimedFrame + reaimTime` **или** `wantedDir.dot(lastRequestedDir) <= maxFireAngle` (`WeaponDef::maxFireAngle` из `firetolerance`) **или** `wantedDir.dot(lastRequestedDir) <= cos(20°)`; сам аргумент `validAngle` в этой версии внутри функции не используется;
  - затем `angleGood &= !waitForAim;`, обновляются `lastRequestedDir`/`lastAimedFrame`, вычисляются локальные `localX = wantedDir·rightdir`, `localY = wantedDir·updir`, `localZ = wantedDir·frontdir`, `heading = ClampRadPi(-GetHeadingFromVectorF(localX, localZ))` (аппроксимация `-atan2(localX, localZ)`) и `pitch = asin(clamp(localY,-1,1))` (радианы) и вызывается `owner->script->AimWeapon(weaponNum, heading, pitch)`.
  - При `allowNonBlockingAim=false` (`waitForAim=true`) `angleGood` обнуляется перед вызовом и оружие не может стрелять (`CanFire` проверяет `!angleGood`), пока скрипт/поток не выставит `aimReady` (COB возврат 1 → `AimScriptFinished(true)`; Lua `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1/0)` или возврат из `AimWeapon` в обёртке `unit_script.lua`). При `allowNonBlockingAim=true` (`waitForAim=false`) `angleGood` сохраняет результат `CheckAimingAngle()` (проверка сектора/mainDir), поэтому выстрел разрешён без ожидания завершения `AimWeapon`, как только цель в допустимом секторе и остальные проверки `CanFire` выполнены.
- `AimWeapon` возвращает `true/false` (COB: ненулевое значение); для `AimShield` — включает/выключает щит (`CPlasmaRepulser::SetEnabled`).
- `QueryWeapon(weaponNum) -> piece` (дуло) и `AimFromWeapon(weaponNum) -> piece` (точка прицеливания): вызываются раз в `SlowUpdate`/`UpdateWeaponPieces`; если один из них не задан/невалиден, используется другой (`Weapon.cpp#L235-L270`). Ошибка обоих — предупреждение в лог. `CBeamLaser` дополнительно каждый кадр запрашивает `QueryWeapon` в `UpdatePosAndMuzzlePos` (для свипа/слежения дулом), см. [`BeamLaser.cpp#L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BeamLaser.cpp#L118).

## Упреждение и ошибки наведения

- `GetPredictedImpactTime` (виртуальный; `Cannon`/`BeamLaser`/`BombDropper` переопределяют) — базово `distance / projectileSpeed`.
- `GetLeadVec(unit)`: `predictMult = mix(predictSpeedMod, 1, predictBoost)`, `predictTime = GetPredictedImpactTime` или `GetAccuratePredictedImpactTime` при `accurateLeading > 0`, `lead = unit->speed * predictTime * predictMult`; при `leadLimit >= 0` длина ограничена `leadLimit + leadBonus * owner->experience`.
- `predictSpeedMod` обновляется в `SlowUpdate`: `1 + (rand - 0.5) * 2 * ExperienceErrorScale()` — от опыта зависит только при `ownerExpAccWeight > 0`, иначе просто шум ±1 (сильно недооценивает/переоценивает скорость).
- `accurateLeading` (0, 1, 2...) — число итераций уточнения времени перехвата (для баллистики — метод секущих/Ньютона), `predictBoost` (0..1) смешивает `predictSpeedMod` к 1 (1 — точная оценка скорости цели, `predictBoost` по умолчанию 0; для `burnblow` оружия по умолчанию 0.5, `WeaponDef.cpp#L374`).
- `targetMoveError` — случайная добавка к позиции цели: в `GetUnitPositionWithError`: `errorVector * (MoveErrorExperience() * GAME_SPEED * unit->speed.w)`, где `MoveErrorExperience() = ExperienceErrorScale() * targetMoveError` (уменьшается с опытом при `ownerExpAccWeight`).
- `targetBorder` (`-1..1`): при `!= 0` `GetTargetBorderPos` рейкастит по временному масштабированному `collisionVolume` цели и выбирает точку входа/выхода/середину; `1` — ближний край, `-1` — дальний (см. `Weapon.cpp#L910-L970`). В `BeamLaser::FireInternal` добавляет `unit->radius * targetBorder` к эффективной дальности при положительном значении.

## Ссылки

- [`rts/Sim/Weapons/Weapon.cpp#L618` — Attack/SetAttackTarget](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L618)
- [`rts/Sim/Weapons/Weapon.cpp#L733` — AutoTarget](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L733)
- [`rts/Game/GameHelper.cpp#L658` — GenerateWeaponTargets](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L658)
- [`rts/Sim/Weapons/Weapon.cpp#L397` — CallAimingScript](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L397)
