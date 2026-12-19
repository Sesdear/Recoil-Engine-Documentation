# Урон, броня, AoE и специальные эффекты

**Статус:** `VERIFIED_SOURCE` (`WeaponDef.cpp`, `DamageArray.h/.cpp`, `GameHelper.cpp`, `Unit.cpp`, `DamageArrayHandler.cpp`, `PlasmaRepulser.cpp`).

## Таблица `damage`

В `WeaponDef` урон хранится в `DynDamageArray damages` (наследник `DamageArray`). При загрузке (`WeaponDef.cpp#L425-L447`):

```lua
damage = {
    default = 100,          -- базовый урон для всех бронеклассов
    heavy   = 150,          -- имя класса брони/юнита из ArmorDefs
    light   = 80,
    building = 200,
}
```

- `damage.default` (`SetDefaultDamage`) заполняет все индексы; затем пары `armorName = value` перезаписывают индекс через `damageArrayHandler.GetTypeFromName(armorName)`. **Индекс `0` (`default`) из таблицы напрямую как именованная запись `default` не перезаписывается** — `default` читается отдельно как базовое значение.
- `GetTypeFromName` ищет имя категории `ArmorDefs` **или имя юнита** (в нижнем регистре); если не найдено — возвращает `0` (`DamageArrayHandler.cpp#L90`). В парсере `WeaponDef.cpp#L425-L436` пара с `armorType == 0` **пропускается** (`if (armorType == 0) continue;`): опечатка в имени бронекласса молча игнорируется, а не меняет `default`. Поэтому `heavy = 150` сработает, только если в `armor.txt`/`ArmorDefs` есть категория `heavy` (или юнит `heavy`).
- Броня цели — `unit->armorType` (числовой индекс), назначается по имени юнита из `ArmorDefs` ([units/stats-armor-categories.md](../units/stats-armor-categories.md)). При попадании `CUnit::DoDamage` берёт `damages.Get(armorType)` и умножает на `curArmorMultiple` (фланкирующий бонус) и `armoredMultiple` (`damageModifier` из `UnitDef`).
- `paralyzer = true` переводит урон в паралич: `damages.paralyzeDamageTime = paralyzeTime` (по умолчанию 10 с; `WeaponDef.cpp#L379-L381`, `#L422-L423`). Если `paralyzer=false`, `paralyzeDamageTime` принудительно 0 (обычный урон). Урон паралича не отнимает `health`; он копится в `paralyzeDamage` и оглушает при достижении порога (`Unit.cpp#L1347-L1390`).
- `damages` у конкретного экземпляра оружия можно менять во время игры через `Spring.SetUnitWeaponDamages(unitID, weaponNum, key, value)` / таблицей `WeaponDamages`; для снаряда — `Spring.SetProjectileDamages(projectileID, ...)`. `GetUnitWeaponDamages` возвращает таблицу с ключами `paralyzeDamageTime`, `impulseFactor`, `impulseBoost`, `craterMult`, `craterBoost`, `dynDamageExp`, `dynDamageMin`, `dynDamageRange`, `dynDamageInverted`, `craterAreaOfEffect`, `damageAreaOfEffect`, `edgeEffectiveness`, `explosionSpeed` и числовыми индексами бронеклассов.

## Динамический урон от расстояния (`dynDamage*`)

`DynDamageArray::GetDynamicDamages(startPos, curPos)` ([`DamageArray.cpp#L82-L115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DamageArray.cpp#L82)) вызывается при взрыве снаряда (`CWeaponProjectile::Explode` → `damages->GetDynamicDamages(startPos, impactPos)`) и для лучей (`CBeamLaser`/`CLightningCannon`):

```text
travDist = min(dynDamageRange, distance2D(startPos, curPos))
damageMod = 1 - (travDist / dynDamageRange) ^ dynDamageExp
if inverted: d = base - damageMod * base   -- растёт с дистанцией
else:        d = damageMod * base          -- падает с дистанцией
if dynDamageMin > 0: d = max(base * (dynDamageMin / base_default), d)
```

- `dynDamageExp` по умолчанию 0 — динамический урон отключён; `1` — линейный; `2` — квадратичный.
- `dynDamageRange` по умолчанию 0; если не задан — заменяется на `range` при загрузке (`WeaponDef.cpp#L445-L446`), то есть урон падает до нуля на максимальной дальности наведения (не по прямой дистанции до точки, а по 2D-расстоянию старт→финиш).
- `dynDamageMin` — «пол» урона, задаётся в единицах базового урона (`damages[0]`); масштабируется на каждый тип (`ddmod = dynDamageMin / damages[0]`).
- `dynDamageInverted=true` — урон растёт с расстоянием (снайперские/дальнобойные механики).
- Для `BeamLaser` дополнительно работает `minIntensity`: `hitIntensity = max(minIntensity, 1 - curLength/(range*2))` умножает урон (`BeamLaser.cpp#L418-L423`).

## Взрыв и площадь (`areaOfEffect`, `edgeEffectiveness`, `explosionSpeed`)

`CGameHelper::Explosion(CExplosionParams)` ([`GameHelper.cpp#L251-L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L251)):

1. `damageAOE = max(1, damageAreaOfEffect)`, `craterAOE = max(1, craterAreaOfEffect)`. В террейне `areaOfEffect`/`damageAreaOfEffect` — **диаметр**, не радиус (см. `WeaponDef.cpp#L71`), хотя в `CExplosionParams`/коде `DoExplosionDamage` переменная называется `expRadius` и используется как радиус в `GetUnitsAndFeaturesColVol`/`GetPointSurfaceDistance`. Фактически `CExplosionParams.damageAreaOfEffect` — это значение из `WeaponDef`, а в `DamageArray::damageAreaOfEffect` хранится `areaOfEffect * 0.5` (`scaleValue(0.5f)`), то есть в `DynDamageArray` это уже радиус. При создании `CExplosionParams` в `CWeaponProjectile::Explode` передаётся `damages->damageAreaOfEffect` (радиус). В `LuaSyncedCtrl::SpawnExplosion` параметр `damageAreaOfEffect` тоже передаётся как есть. Будьте внимательны: в `WeaponDef`/Lua `areaOfEffect` — диаметр, в `DynDamageArray` — радиус (после `scaleValue(0.5)`).
2. `eventHandler.Explosion(weaponDefID, weaponDef, params)` вызывается **до** урона; Lua callin `Explosion` может вернуть `true` (`noGfx`), чтобы подавить CEG-визуал.
3. Если `impactOnly=true`: урон наносится только `hitObject` (юнит или фича) с `expRadius=0`; иначе — всем юнитам и фичам в радиусе `damageAOE`.
4. **Спад урона:** в `DoExplosionDamage` (`GameHelper.cpp#L108-L174`) для каждого объекта вычисляется `expDist = vol->GetPointSurfaceDistance(unit, lhp, expPos)` (расстояние от точки взрыва до поверхности коллизионного объёма; для фич — аналогично), `expRim = expDist * edgeEffectiveness`; если `expDist > expRadius` — урона нет. Иначе:

```text
expDistanceMod = 1                                      -- если edgeEffectiveness == 1 или expDist < 1
               = (expRadius + 0.001 - expDist)
                 / (expRadius + 0.001 - expDist*edgeEffectiveness)   -- иначе
damage = damages * expDistanceMod
```

   То есть `edgeEffectiveness` не является экспонентой: при `expDist < 1.0` или `edgeEffectiveness == 1.0` модификатор принудительно `1.0`; иначе используется `(expRadius + 0.001 - expDist) / (expRadius + 0.001 - expDist * edgeEffectiveness)`. При `edgeEffectiveness=0` урон линейно падает от 1 в центре до 0 на границе (`expDist == expRadius`); при `0<edge<1` знаменатель меньше, чем при `0`, поэтому урон внутри радиуса выше, чем при линейном спаде; при `1` модификатор равен 1 для всех `expDist < expRadius` (резкий обрыв за границей). `WeaponDef.cpp#L72` ограничивает `edgeEffectiveness` сверху `1.0`, допуская отрицательные значения.
5. **Импульс:** `impulseDir = normalize(volPos - expPos)`; `CalcImpulseScale(damages, expDistanceMod) = damages.impulseFactor * expDistanceMod * (damages.GetDefault() + damages.impulseBoost)` (`GameHelper.cpp#L92-L106`). `CUnit::DoDamage` умножает импульс на `impulseMult` из `UnitPreDamaged`, затем `ApplyImpulse(impulse/mass)`.
6. **Задержка ударной волны:** если `expDist >= expSpeed * DIRECT_EXPLOSION_DAMAGE_SPEED_SCALE`, урон ставится в очередь `waitingDamages` на кадр `frame + int(expDist / explosionSpeed) - (SCALE - 1)` и применяется позже; `explosionSpeed` по умолчанию вычисляется эвристикой из урона (`WeaponDef.cpp#L438-L444`), либо задаётся тегом `explosionSpeed`. Юнит не может «убежать» от уже зарегистрированного взрыва: попадание в очередь определяется по позиции на момент взрыва (примечание в `WeaponDef.cpp#L66`).
7. **Кратеринг:** если `damageGround && !mapDamage->Disabled() && craterAOE > altitude && damages.craterMult > 0` (`altitude = pos.y - realHeight`, `altitude >= -1`): `craterDepth = damages.GetDefault() * (1 - altitude/craterAOE)`; `damageDepth = min(craterAOE*10, craterDepth)`; `craterStrength = (damageDepth + damages.craterBoost) * damages.craterMult`; `craterRadius = craterAOE - altitude`; `mapDamage->Explosion(pos, craterStrength, craterRadius, maxGroundDeformation)`. `craterAreaOfEffect` — диаметр (в `DynDamageArray` после `scaleValue(0.5)` — радиус); в `WeaponDef.cpp#L97` сказано, что внутренняя половина — воронка, внешняя — вал.
8. **Визуал:** если `!noGfx`, вызывается `explGenHandler.GenExplosion(impactExplosionGeneratorID, pos, dir, damages.GetDefault(), damageAOE, gfxMod, owner, hitObject)` — стандартный/кастомный CEG (см. [projectiles/damage-explosions.md](../projectiles/damage-explosions.md) и [projectiles/visuals.md](../projectiles/visuals.md)). `impactExplosionGeneratorID` берётся из `WeaponDef::explosionGenerator` (CEG-тег с префиксом `custom:`), `bounceExplosionGenerator` — для отскоков.
9. `CExplosionCreator::FireExplosionEvent(params)` — дополнительные события/эффекты (см. исходник).

## Паралич (оглушение)

- `paralyzer=true` + `paralyzeTime` (по умолчанию 10 с) — урон идёт в `paralyzeDamage`; при `paralyzeDamage >= baseHealth` (`modInfo.paralyzeOnMaxHealth ? maxHealth : health`) юнит оглушается (`SetStunned(true)`); скорость распада — `modInfo.paralyzeDeclineRate` (по умолчанию 40; чем больше, тем быстрее спадает паралич), настройки в `modrules.lua` секция `paralyze`.
- `CUnit::DoDamage` для парализатора: `experienceMod *= 0.1`, опыт не начисляется за уже оглушённую цель (`Unit.cpp#L1349-L1370`). `UnitPreDamaged` получает `isParalyzer` отдельным аргументом.
- `Spring.SetUnitHealth(unitID, { paralyze = value })`, `AddUnitDamage(..., paralyze)` и `GetUnitIsStunned` — см. [units/stats-armor-categories.md](../units/stats-armor-categories.md).

## Взаимодействие со щитами и перехватчиками

- Щит (`CPlasmaRepulser`) читает урон снаряда по **своему** `shieldArmorType` (определяется `shield.armorType`: имя бронекласса или имя юнита; `WeaponDef.cpp#L237-L240`) из `GetDynamicDamages(p->GetStartPos(), p->pos)`; при нехватке `curPower` или ресурсов `shieldResourceUse` — не поглощает (снаряд продолжает лететь). При `shieldRepulser=true` снаряд отражается (`ShieldRepulse`), при `false` — поглощается (`p->Collision(this)` → взрыв). `smartShield=true` пропускает снаряды союзников; `exteriorShield=true` не поглощает снаряды, уже находящиеся внутри радиуса (если они не были отражены). Подробнее — [interceptors-and-shields.md](interceptors-and-shields.md).
- `WeaponDef::interceptedByShieldType` (битовая маска) определяет, какие щиты видят снаряд (`shield.shieldInterceptType`), `targetable` — перехватчики. См. [interceptors-and-shields.md](interceptors-and-shields.md).

## Ссылки

- [`rts/Game/GameHelper.cpp#L108-L333`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L108)
- [`rts/Sim/Misc/DamageArray.cpp#L82-L115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DamageArray.cpp#L82)
- [`rts/Sim/Weapons/WeaponDef.cpp#L62-L98`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L62)
- [`rts/Sim/Units/Unit.cpp#L1328-L1470`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1328)
