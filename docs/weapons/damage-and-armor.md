# Урон, броня, AoE и специальные эффекты

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`WeaponDef.cpp`, `DamageArray.h/.cpp`, `GameHelper.cpp`, `Unit.cpp`, `DamageArrayHandler.cpp`, `PlasmaRepulser.cpp`).

Страница объясняет, как `WeaponDef.damage` превращается в урон по конкретному юниту, как работает взрыв по площади (`areaOfEffect`, `edgeEffectiveness`), динамический урон от расстояния и паралич. Если вы ещё не составляли `WeaponDef`, начните с [Как составить WeaponDef](weapon-definition-guide.md).

## Таблица `damage`

В `WeaponDef` урон хранится в `DynDamageArray damages` (наследник `DamageArray`). При загрузке (`WeaponDef.cpp`):

```lua
damage = {
    default = 100,          -- базовый урон для всех бронеклассов
    heavy   = 150,          -- имя класса брони/юнита из ArmorDefs
    light   = 80,
    building = 200,
}
```

- `damage.default` (`SetDefaultDamage`) заполняет все индексы; затем пары `armorName = value` перезаписывают индекс через `damageArrayHandler.GetTypeFromName(armorName)`.
- **Индекс `0` (`default`) из таблицы напрямую как именованная запись `default` не перезаписывается** — `default` читается отдельно как базовое значение.
- `GetTypeFromName` ищет имя категории `ArmorDefs` **или имя юнита** (в нижнем регистре); если не найдено — возвращает `0` (`DamageArrayHandler.cpp`). В парсере `WeaponDef.cpp` пара с `armorType == 0` **пропускается** (`if (armorType == 0) continue;`): опечатка в имени бронекласса молча игнорируется, а не меняет `default`. Поэтому `heavy = 150` сработает, только если в `armor.txt`/`ArmorDefs` есть категория `heavy` (или юнит `heavy`).
- Броня цели — `unit->armorType` (числовой индекс), назначается по имени юнита из `ArmorDefs` (см. [units/stats-armor-categories.md](../units/stats-armor-categories.md)). При попадании `CUnit::DoDamage` берёт `damages.Get(armorType)` и умножает на `curArmorMultiple` (фланкирующий бонус) и `armoredMultiple` (`damageModifier` из `UnitDef`).
- `paralyzer = true` переводит урон в паралич: `damages.paralyzeDamageTime = paralyzeTime` (по умолчанию 10 с; `WeaponDef.cpp`). Если `paralyzer=false`, `paralyzeDamageTime` принудительно 0 (обычный урон). Урон паралича не отнимает `health`; он копится в `paralyzeDamage` и оглушает при достижении порога (`Unit.cpp`).
- `damages` у конкретного экземпляра оружия можно менять во время игры через `Spring.SetUnitWeaponDamages(unitID, weaponNum, key, value)` / таблицей `WeaponDamages`; для снаряда — `Spring.SetProjectileDamages(projectileID, ...)`.

`Spring.GetUnitWeaponDamages(unitID, weaponNum)` возвращает таблицу с ключами `paralyzeDamageTime`, `impulseFactor`, `impulseBoost`, `craterMult`, `craterBoost`, `dynDamageExp`, `dynDamageMin`, `dynDamageRange`, `dynDamageInverted`, `craterAreaOfEffect`, `damageAreaOfEffect`, `edgeEffectiveness`, `explosionSpeed` и числовыми индексами бронеклассов.

## Динамический урон от расстояния (`dynDamage*`)

`DynDamageArray::GetDynamicDamages(startPos, curPos)` (`DamageArray.cpp`) вызывается при взрыве снаряда (`CWeaponProjectile::Explode` → `damages->GetDynamicDamages(startPos, impactPos)`) и для лучей (`CBeamLaser`/`CLightningCannon`):

```text
travDist = min(dynDamageRange, distance2D(startPos, curPos))
damageMod = 1 - (travDist / dynDamageRange) ^ dynDamageExp
if inverted: d = base - damageMod * base   -- растёт с дистанцией
else:        d = damageMod * base          -- падает с дистанцией
if dynDamageMin > 0: d = max(base * (dynDamageMin / base_default), d)
```

- `dynDamageExp` по умолчанию `0` — динамический урон отключён; `1` — линейный; `2` — квадратичный.
- `dynDamageRange` по умолчанию `0`; если не задан — заменяется на `range` при загрузке (`WeaponDef.cpp`), то есть урон падает до нуля на максимальной дальности наведения (по 2D-расстоянию старт → финиш, а не по прямой дистанции до точки).
- `dynDamageMin` — «пол» урона, задаётся в единицах базового урона (`damages[0]`); масштабируется на каждый тип (`ddmod = dynDamageMin / damages[0]`).
- `dynDamageInverted=true` — урон растёт с расстоянием (снайперские/дальнобойные механики).
- Для `BeamLaser` дополнительно работает `minIntensity`: `hitIntensity = max(minIntensity, 1 - curLength/(range*2))` умножает урон (`BeamLaser.cpp`).

## Взрыв и площадь (`areaOfEffect`, `edgeEffectiveness`, `explosionSpeed`)

`CGameHelper::Explosion(CExplosionParams)` (`GameHelper.cpp`) выполняет взрыв в таком порядке:

1. `damageAOE = max(1, damageAreaOfEffect)`, `craterAOE = max(1, craterAreaOfEffect)`. В `WeaponDef`/Lua `areaOfEffect` — **диаметр**, а в `CExplosionParams`/`DynDamageArray` (после `scaleValue(0.5f)`) — **радиус**. При создании `CExplosionParams` в `CWeaponProjectile::Explode` передаётся `damages->damageAreaOfEffect` (радиус); Lua `Spring.SpawnExplosion` тоже принимает радиус в `damageAreaOfEffect`/`craterAreaOfEffect`.
2. `eventHandler.Explosion(weaponDefID, weaponDef, params)` вызывается **до** урона; Lua call-in `Explosion` может вернуть `true` (`noGfx`), чтобы подавить CEG-визуал.
3. Если `impactOnly=true`: урон наносится только `hitObject` (юнит или фича) с `expRadius=0`; иначе — всем юнитам и фичам в радиусе `damageAOE`.
4. **Спад урона:** в `DoExplosionDamage` (`GameHelper.cpp`) для каждого объекта вычисляется `expDist = vol->GetPointSurfaceDistance(unit, lhp, expPos)` (расстояние от точки взрыва до поверхности коллизионного объёма); `expRim = expDist * edgeEffectiveness`; если `expDist > expRadius` — урона нет. Иначе:

```text
expDistanceMod = 1                                      -- если edgeEffectiveness == 1 или expDist < 1
               = (expRadius + 0.001 - expDist)
                 / (expRadius + 0.001 - expDist*edgeEffectiveness)   -- иначе
damage = damages * expDistanceMod
```

`edgeEffectiveness` не является экспонентой: при `expDist < 1.0` или `edgeEffectiveness == 1.0` модификатор принудительно `1.0`; иначе используется `(expRadius + 0.001 - expDist) / (expRadius + 0.001 - expDist * edgeEffectiveness)`. При `edgeEffectiveness=0` урон линейно падает от 1 в центре до 0 на границе (`expDist == expRadius`); при `0<edge<1` знаменатель меньше, чем при `0`, поэтому урон внутри радиуса выше, чем при линейном спаде; при `1` модификатор равен 1 для всех `expDist < expRadius` (резкий обрыв за границей). `WeaponDef.cpp` ограничивает `edgeEffectiveness` сверху `1.0`, допуская отрицательные значения.

5. **Импульс:** `impulseDir = normalize(volPos - expPos)`; `CalcImpulseScale(damages, expDistanceMod) = damages.impulseFactor * expDistanceMod * (damages.GetDefault() + damages.impulseBoost)` (`GameHelper.cpp`). `CUnit::DoDamage` умножает импульс на `impulseMult` из `UnitPreDamaged`, затем `ApplyImpulse(impulse/mass)`.
6. **Задержка ударной волны:** если `expDist >= expSpeed * DIRECT_EXPLOSION_DAMAGE_SPEED_SCALE`, урон ставится в очередь `waitingDamages` на кадр `frame + int(expDist / explosionSpeed) - (SCALE - 1)` и применяется позже; `explosionSpeed` по умолчанию вычисляется эвристикой из урона (`WeaponDef.cpp`), либо задаётся тегом `explosionSpeed`. Юнит не может «убежать» от уже зарегистрированного взрыва: попадание в очередь определяется по позиции на момент взрыва.
7. **Кратеринг:** если `damageGround && !mapDamage->Disabled() && craterAOE > altitude && damages.craterMult > 0` (`altitude = pos.y - realHeight`, `altitude >= -1`): `craterDepth = damages.GetDefault() * (1 - altitude/craterAOE)`; `damageDepth = min(craterAOE*10, craterDepth)`; `craterStrength = (damageDepth + damages.craterBoost) * damages.craterMult`; `craterRadius = craterAOE - altitude`; `mapDamage->Explosion(pos, craterStrength, craterRadius, maxGroundDeformation)`. `craterAreaOfEffect` — диаметр в `WeaponDef`, после `scaleValue(0.5)` — радиус; в `WeaponDef.cpp` сказано, что внутренняя половина — воронка, внешняя — вал.
8. **Визуал:** если `!noGfx`, вызывается `explGenHandler.GenExplosion(impactExplosionGeneratorID, pos, dir, damages.GetDefault(), damageAOE, gfxMod, owner, hitObject)` — стандартный/кастомный CEG (см. [projectiles/damage-explosions.md](../projectiles/damage-explosions.md) и [projectiles/visuals.md](../projectiles/visuals.md)). `impactExplosionGeneratorID` берётся из `WeaponDef::explosionGenerator` (CEG-тег с префиксом `custom:`), `bounceExplosionGenerator` — для отскоков.
9. `CExplosionCreator::FireExplosionEvent(params)` — дополнительные события/эффекты (см. исходник).

## Паралич (оглушение)

- `paralyzer=true` + `paralyzeTime` (по умолчанию 10 с) — урон идёт в `paralyzeDamage`; при `paralyzeDamage >= baseHealth` (`modInfo.paralyzeOnMaxHealth ? maxHealth : health`) юнит оглушается (`SetStunned(true)`); скорость распада — `modInfo.paralyzeDeclineRate` (по умолчанию 40; чем больше, тем быстрее спадает паралич), настройки в `modrules.lua` секция `paralyze`.
- `CUnit::DoDamage` для парализатора: `experienceMod *= 0.1`, опыт не начисляется за уже оглушённую цель (`Unit.cpp`). `UnitPreDamaged` получает `isParalyzer` отдельным аргументом.
- Lua: `Spring.SetUnitHealth(unitID, { paralyze = value })`, `AddUnitDamage(..., paralyze)` и `GetUnitIsStunned` — см. [units/stats-armor-categories.md](../units/stats-armor-categories.md).

## Взаимодействие со щитами и перехватчиками

- Щит (`CPlasmaRepulser`) читает урон снаряда по **своему** `shieldArmorType` (определяется `shield.armorType`: имя бронекласса или имя юнита; `WeaponDef.cpp`) из `GetDynamicDamages(p->GetStartPos(), p->pos)`; при нехватке `curPower` или ресурсов `shieldResourceUse` — не поглощает (снаряд продолжает лететь). При `shieldRepulser=true` снаряд отражается (`ShieldRepulse`), при `false` — поглощается (`p->Collision(this)` → взрыв). `smartShield=true` пропускает снаряды союзников; `exteriorShield=true` не поглощает снаряды, уже находящиеся внутри радиуса (если они не были отражены).
- `WeaponDef::interceptedByShieldType` (битовая маска) определяет, какие щиты видят снаряд (`shield.shieldInterceptType`), `targetable` — перехватчики. Подробнее — [interceptors-and-shields.md](interceptors-and-shields.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `heavy = 150` в `damage` не действует | Класса `heavy` нет в `armor.txt`/`ArmorDefs`; пара молча пропущена | Проверить имена в `ArmorDefs` или использовать имя юнита; `default` продолжает работать |
| `damage = { default = 100 }` даёт урон 1 | Ключ назван иначе (например, `damage = 100` или `default` вне таблицы) | Задавать именно таблицу `damage = { default = 100 }` |
| AoE бьёт по площади в 2 раза меньше/больше | Путаница диаметра (`areaOfEffect` в `WeaponDef`) и радиуса (`damageAreaOfEffect` в `SpawnExplosion`) | Помнить про масштаб `0.5`; в `SpawnExplosion` передавать радиус |
| `edgeEffectiveness = 1` не даёт плавного спада | При `1` модификатор равен 1 до самой границы и резко обрывается за ней | Для плавного спада использовать `0..0.9` |
| Юнит не парализуется | `paralyzer = true` не задан или урон обычный; либо `paralyzeTime` слишком мал | Включить `paralyzer = true` и проверить `paralyzeTime`, `GetUnitIsStunned` |
| Щит не поглощает урон | `shield.armorType` указывает на неизвестный класс или не хватает `curPower`/энергии | Проверить `armorType` в `ArmorDefs` и запас щита; подробнее — [interceptors-and-shields.md](interceptors-and-shields.md) |
| Урон падает слишком быстро с дистанцией | `dynDamageExp > 0`, а `dynDamageRange` не задан и взялся из `range` | Явно задать `dynDamageRange` или `dynDamageMin` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - **Парсер `damage`:** `WeaponDef.cpp#L413-L447`: `damage` читается через `SubTable("damage")`; `default` — `GetFloat("default", 1.0f)`; `SetDefaultDamage`; для каждой пары `GetPairs` вызывается `damageArrayHandler.GetTypeFromName(armorTypeName)` (`DamageArrayHandler.cpp#L90-L99`); при `armorType == 0` — `continue`; иначе `damages.Set(armorType, damage)`.
    - **Загрузка `areaOfEffect`:** теги `damageAreaOfEffect` и `craterAreaOfEffect` имеют `.fallbackName("areaOfEffect")` и `.scaleValue(0.5f)` (`WeaponDef.cpp#L62-L98`); `edgeEffectiveness` ограничивается `maximumValue(1.0f)`.
    - **Динамический урон:** `DynDamageArray::GetDynamicDamages` (`rts/Sim/Misc/DamageArray.cpp#L82-L115`); `dynDamageRange` при загрузке заменяется на `range`, если `<= 0` (`WeaponDef.cpp#L445-L446`).
    - **Взрыв:** `CGameHelper::Explosion` (`GameHelper.cpp#L251-L355`), `DoExplosionDamage` (`#L108-L174`), `CalcImpulseScale` (`#L92-L106`), `eventHandler.Explosion` (Lua call-in `Explosion`), `explGenHandler.GenExplosion`, `CExplosionCreator::FireExplosionEvent`. Полная логика `waitingDamages` и `explosionSpeed` — в `GameHelper.cpp`; `explosionSpeed` по умолчанию вычисляется в `WeaponDef.cpp#L438-L444`.
    - **Паралич:** `CUnit::DoDamage` (`rts/Sim/Units/Unit.cpp#L1328-L1470`); настройки `modrules.lua` секции `paralyze`: `paralyzeOnMaxHealth`, `paralyzeDeclineRate` (по умолчанию 40).
    - **Щит:** `CPlasmaRepulser` (`PlasmaRepulser.cpp`); `shieldArmorType` преобразуется через `GetTypeFromName` (`WeaponDef.cpp#L342`), `interceptedByShieldType` по умолчанию равен `defInterceptType`.

??? info "Источники и проверка достоверности"
    - [`rts/Game/GameHelper.cpp#L108-L174`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L108), [`#L251-L355`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L251) — спад урона, импульс, взрыв.
    - [`rts/Sim/Misc/DamageArray.cpp#L82-L115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DamageArray.cpp#L82) — `GetDynamicDamages`.
    - [`rts/Sim/Weapons/WeaponDef.cpp#L62-L98`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L62) — теги AoE, кратеринга, `edgeEffectiveness`.
    - [`rts/Sim/Units/Unit.cpp#L1328-L1470`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1328) — `DoDamage` и паралич.
    - Статус: `VERIFIED_SOURCE`; числовые значения и формулы сверены с исходниками `2026.11.11`.

## Связанные материалы

- [Как составить WeaponDef](weapon-definition-guide.md) · [Оружие: как добавить пушку юниту](index.md)
- [Типы оружия](weapon-types.md) · [Перезарядка, бурсты и точность](reload-burst-accuracy.md) · [Перехватчики и щиты](interceptors-and-shields.md)
- [Снаряды: взрывы и CEG](../projectiles/damage-explosions.md)
- [Юниты: броня и категории](../units/stats-armor-categories.md) · [Юниты: восстановление и реклейм](../units/repair-reclaim-capture.md)

## Следующий шаг

Настройте темп стрельбы и точность — переходите к [Перезарядке, бурстам и точности](reload-burst-accuracy.md).
