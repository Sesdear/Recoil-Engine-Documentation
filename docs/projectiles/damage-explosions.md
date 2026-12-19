# Взрывы, урон и CEG

**Статус:** `VERIFIED_SOURCE` (`rts/Game/GameHelper.cpp`, `rts/Sim/Projectiles/ExplosionGenerator.*`, `rts/Sim/Projectiles/ExpGenSpawnable.*`, `rts/Sim/Weapons/WeaponDef.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`, `cont/base/springcontent/gamedata/explosions.lua`, `explosion_alias.lua`).

## `CExplosionParams`

`struct CExplosionParams` (`rts/Game/GameHelper.h`) — единый вход `CGameHelper::Explosion` ([`GameHelper.cpp#L251`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L251)):

| Поле | Смысл |
|---|---|
| `pos`, `dir` | центр и направление взрыва |
| `damages` | `DamageArray` / `DynDamageArray` (для снаряда — результат `GetDynamicDamages(startPos, impactPos)`) |
| `weaponDef` | `WeaponDef*` (может быть `nullptr` для piece-взрыва; тогда `weaponDefID = -DAMAGE_EXPLOSION_DEBRIS`) |
| `owner` | юнит-владелец (может быть `nullptr`) |
| `hitObject` | `ExplosionHitObject`: `CUnit*`, `CFeature*` или `CWeapon*` (щит) |
| `craterAreaOfEffect`, `damageAreaOfEffect` | радиусы кратеринга и урона в элмо (в `CGameHelper::Explosion` берётся `max(1.0f, ...)`; для оружейных снарядов приходят из `DynDamageArray`, где теги `WeaponDef` `craterAreaOfEffect`/`damageAreaOfEffect` — диаметры и умножены на `0.5f` при загрузке) |
| `edgeEffectiveness` | степень спада урона к краю (0..1; при загрузке из Lua clamp сверху `1.0`) |
| `explosionSpeed` | скорость распространения ударной волны (задержка урона) |
| `gfxMod` | множитель визуала |
| `maxGroundDeformation` | ограничение деформации карты |
| `impactOnly` | урон только по `hitObject` |
| `ignoreOwner` | не наносить урон владельцу |
| `damageGround` | разрешить кратеринг |
| `projectileID` | ID снаряда для call-in'ов/статистики (`-1`, если нет) |

## Порядок `CGameHelper::Explosion`

1. `noGfx = eventHandler.Explosion(weaponDefID, weaponDef, params)`: Lua call-in `Explosion(weaponDefID, px, py, pz, attackerID, projectileID) -> noGfx` вызывается **до** урона; возврат `true` подавляет CEG-визуал ([`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp)).
2. Если `luaUI != nullptr && weaponDef != nullptr`, вызывается `luaUI->ShockFront(pos, weaponDef->cameraShake, damageAOE)` (`damageAOE = max(1, params.damageAreaOfEffect)`).
3. Урон:
   - `impactOnly=true` → `DoExplosionDamage` только для `hitObject` с радиусом `0` (если это `CUnit` или `CFeature`; `hitWeapon` здесь не обрабатывается);
   - иначе `DamageObjectsInExplosionRadius(params, damageAOE, weaponDefID)` — все юниты и фичи в `QuadField` в радиусе `damageAOE`; при `expDistance >= explosionSpeed * DIRECT_EXPLOSION_DAMAGE_SPEED_SCALE` урон откладывается (подробнее — [weapons/damage-and-armor.md](../weapons/damage-and-armor.md)).
4. Кратеринг: если `altitude >= -1` и `damageGround && !mapDamage->Disabled() && craterAOE > altitude && damages.craterMult > 0`:
   `craterStrength = (min(craterAOE * 10, damages.GetDefault() * (1 - altitude / craterAOE)) + damages.craterBoost) * damages.craterMult`;
   `craterRadius = craterAOE - altitude`; затем `mapDamage->Explosion(pos, craterStrength, craterRadius, maxGroundDeformation)`.
5. Визуал: если `!noGfx`, `explGenHandler.GenExplosion(explosionID, pos, dir, damages.GetDefault(), damageAOE, gfxMod, owner, hitObject)`, где `explosionID = weaponDef != nullptr ? weaponDef->impactExplosionGeneratorID : EXPGEN_ID_STANDARD` (`EXPGEN_ID_STANDARD = 0`).
6. `CExplosionCreator::FireExplosionEvent(params)` — внутренняя обработка событий; при `weaponDef != nullptr` также проигрывается звук попадания из `weaponDef->hitSound` (выбор сухого/водного варианта зависит от флагов высоты/воды).

## Генераторы взрывов (CEG)

`CExplosionGeneratorHandler` (`rts/Sim/Projectiles/ExplosionGenerator.h/.cpp`) загружает:

- `gamedata/explosions.lua` — таблицу CEG-определений из `gamedata/explosions/*.tdf`, затем `effects/*.tdf`, затем `gamedata/explosions/*.lua`, затем `effects/*.lua`; более поздние источники перекрывают более ранние (`effects/` перекрывает `gamedata/explosions/`, Lua — TDF) ([`explosions.lua#L118-L131`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/explosions.lua#L118));
- `gamedata/explosion_alias.lua` — таблицу соответствий коротких имён классам (`CExpGenSpawnable` использует имена C++-классов; алиасы из `explosion_alias.tdf`/fallback-таблицы `aliases.projectiles`).

### Виды генераторов и ID

- Базовые константы: `EXPGEN_ID_INVALID = -1u` (`4294967295`), `EXPGEN_ID_STANDARD = 0`, `EXPGEN_ID_FALLBACK = 1`.
- `CExplosionGeneratorHandler::LoadGeneratorID(tag, prefix="")` формирует ключ `prefix + tag`; если в ключе есть `:` (например, `custom:my_explosion`), создаётся `CCustomExplosionGenerator` и его имя для загрузки — часть после первого `:`; иначе создаётся `CStdExplosionGenerator`. `LoadCustomGeneratorID(tag)` — сокращение `LoadGeneratorID(tag, "custom:")`.
- `WeaponDef.explosionGenerator` (входной тег, «имя с префиксом») и `bounceExplosionGenerator` передаются в `LoadGeneratorID(tag)` **как есть**: для custom-эффекта указывайте `"custom:my_explosion"`. `cegTag` (входной тег `WeaponDef`, «имя без префикса») передаётся в `LoadCustomGeneratorID(cegTag)` в `ProjectileDrawer::LoadWeaponTextures`, поэтому там префикс `custom:` добавляет движок. Значения по умолчанию `WeaponDef`: `ptrailExplosionGeneratorID = INVALID`, `impactExplosionGeneratorID = STANDARD`, `bounceExplosionGeneratorID = INVALID` (`WeaponDef.cpp#L303-L305`). Подробнее о визуале — [visuals.md](visuals.md).
- `CStdExplosionGenerator::Explosion` — процедурный стандартный взрыв: создаёт спрайты/частицы (`CStandardGroundFlash`, `CHeatCloudProjectile`, `CSmokeProjectile`, `CDirtProjectile`, `CExploSpikeProjectile`, `CSpherePartProjectile`, `CWreckProjectile`, `CBubbleProjectile`, `CWakeProjectile`, `CFireBall`-искры и т. п.) в зависимости от высоты, воды, радиуса и урона.

### Формат CEG-таблицы

`CCustomExplosionGenerator::Load` (`ExplosionGenerator.cpp#L942-L1046`) читает таблицу `CEG[tag]`:

- каждая подтаблица (`spawnName`), кроме `filename` и `groundflash`, — один «спавн» (эффект);
  - `class` (строка, по умолчанию равно `spawnName`) — имя класса-спавнабла; сначала разрешается алиас (`GetProjectileClasses().ResolveAlias`), затем ищется среди 13 зарегистрированных `CExpGenSpawnable`-классов (`CExpGenSpawnable::GetSpawnableID`). При неизвестном классе пишется предупреждение `unknown class` и спавн пропускается;
  - `count` (int, по умолчанию `1`) — число экземпляров за один спавн;
  - `properties = { ... }` — значения полей класса. Ключи приводятся к нижнему регистру; сравниваются с хешами имён полей из `GetMemberInfo` класса. Неизвестное поле пишется в лог (`unknown field ...`) и игнорируется;
  - флаги условий спавна (`GetFlagsFromTable`): boolean-ключи `ground`, `water`, `voidground`, `voidwater`, `air`, `underwater`, `unit`, `nounit`, `shield`, `intercepted`; дополнительно `properties.alwaysvisible = true` выставляет `CEG_SPWF_ALWAYS_VISIBLE`. Спавн выполняется, если `(psi.flags & flags) != 0`, где `flags` вычислены из высоты/типа поверхности и `hitObject` (`CUnit` → `unit`, щит → `shield`, попадание в не-щит оружие → `intercepted`, иначе `nounit`);
- `groundflash = { ttl = N, circleAlpha, flashSize, flashAlpha, circleGrowth, color }` — при `ttl > 0` задаёт `GroundFlashInfo` и флаги `CEG_SPWF_GROUND | GetFlagsFromTable(gndTable)`; при взрыве на земле (`groundExplosion && ttl > 0 && flashSize > 1`) создаётся `CStandardGroundFlash(pos, groundFlash)`;
- `useDefaultExplosions = true` (по умолчанию `false`) — после спавна своих эффектов вызвать `GenExplosion(EXPGEN_ID_STANDARD, ...)`.

**Выражения в `properties`:** `ParseExplosionCode` поддерживает числовые литералы и операции (операнд — число): `i` (добавить `spawnIndex * x`), `r` (случайное `rand * x`), `d` (добавить `damage * x`), `m` (sawtooth/mod: `val -= x * floor(val/x)`), `k` (discrete: `x * floor(val/x)`), `s` (sine: `x * sin(val)`), `p` (возведение в степень), `y` (записать `val` в буфер по индексу), `x` (умножить на значение буфера), `a` (добавить значение буфера), `q` (возвести в степень значения буфера), а также специальное значение `dir` для float3-поля (копирует направление взрыва). Ключ `animparams` в `properties` дополнительно копируется в `animparams1..4`, если те не заданы явно. Строковые свойства (текстуры, колормапы) передаются в callback-загрузчики (`CColorMap::LoadFromDefString`, `projectileDrawer->textureAtlas->GetTexturePtr` и т. п.).

**Доступные классы-спавнаблы в `2026.11.11` (13):** `CExpGenSpawner`, `CStandardGroundFlash`, `CSimpleGroundFlash`, `CBitmapMuzzleFlame`, `CDirtProjectile`, `CExploSpikeProjectile`, `CHeatCloudProjectile`, `CNanoProjectile`, `CSimpleParticleSystem`, `CSmokeProjectile`, `CSmokeProjectile2`, `CSpherePartSpawner`, `CTracerProjectile` (`CExpGenSpawnable::InitSpawnables`, `ExpGenSpawnable.cpp#L172-L187`). В `explosion_alias.lua` есть алиасы и для других классов (`beamlaser`, `missile`, `torpedo`, `flame`, `shieldpart`, `gfx`, `lighting`, `smoketrail` и т. д.), но `GetSpawnableID` ищет только среди этих 13 имён; для неизвестного имени пишется предупреждение и спавн пропускается. Оружейные снаряды создаются через `WeaponDef::projectileType`/`Spring.SpawnProjectile`, а не через CEG-спавн оружейных классов.

**Имена полей `properties` (проверено по `GetMemberInfo`):**

- `CHeatCloudProjectile`: `heat`, `maxheat`, `heatFalloff`, `size`, `sizeGrowth`, `sizemod`, `sizemodmod`, `texture`;
- `CSmokeProjectile`: `color`, `size`, `startSize`, `sizeExpansion`, `ageSpeed`;
- `CSmokeProjectile2`: `color`, `size`, `startSize`, `sizeExpansion`, `ageSpeed`, `glowFalloff`, `wantedPos` (float3);
- `CSimpleParticleSystem`: `emitVector` (float3), `emitMul` (float3), `gravity` (float3), `particleSpeed`, `particleSpeedSpread`, `emitRot`, `emitRotSpread`, `particleLife`, `particleLifeSpread`, `particleSize`, `particleSizeSpread`, `airdrag`, `sizeGrowth`, `sizeMod`, `numParticles`, `directional`, `texture`, `colorMap`;
- `CDirtProjectile`: `alpha`, `alphaFalloff`, `size`, `sizeExpansion`, `slowdown`, `color`, `texture`;
- `CExploSpikeProjectile`: `length`, `width`, `alpha`, `alphaDecay`, `lengthGrowth`, `color`;
- `CBitmapMuzzleFlame`: `sideTexture`, `frontTexture`, `colorMap`, `size`, `length`, `sizeGrowth`, `frontOffset`, `particleSpeed`, `particleSpeedSpread`, `airdrag`, `gravity`, `ttl`, `fixedSideDir`;
- `CSpherePartSpawner`: `alpha`, `expansionSpeed`, `ttl`, `color`;
- `CExpGenSpawner`: `delay`, `damage`, `explosionGenerator`;
- `CTracerProjectile`: `length`; `CNanoProjectile`: `deathFrame`, `color`;
- общие поля из `CExpGenSpawnable`/`CProjectile` (доступны у всех): `pos`, `speed`, `useAirLos`, `alwaysVisible`, `rotParams`, `animParams1..4`, `castShadow`, `dir`, `drawOrder`.

### Пример CEG (`effects/my_explosion.lua`)

```lua
-- effects/my_explosion.lua (иллюстративно; поля сверены с GetMemberInfo, в движке не запускалось)
return {
    my_explosion = {
        heatcloud = {
            class = "heatcloud",
            count = 1,
            air = true, ground = true, water = true, underwater = true,
            properties = {
                heat = 1,
                maxheat = 1,
                heatFalloff = 0.05,
                size = 20,
                sizeGrowth = 3,
                sizemod = 0,
                sizemodmod = 0.5,
                texture = "explo",
            },
        },
        smoke = {
            class = "smoke",
            count = 4,
            air = true, ground = true, water = true, underwater = true,
            properties = {
                color = 0.6,
                size = 8,
                startSize = 1,
                sizeExpansion = 0.3,
                ageSpeed = 0.02,
            },
        },
        groundflash = {
            ttl = 8,
            circleAlpha = 0.3,
            circleGrowth = 0.5,
            flashAlpha = 0.6,
            flashSize = 60,
            color = { 1.0, 0.8, 0.5 },
        },
        useDefaultExplosions = false,
    },
}
```

Имя текстуры (`"explo"`) должно существовать в атласе эффектов вашей игры/`springcontent`; при отсутствии загружается fallback-текстура/предупреждение. Если нужен эффект на всех условиях высоты/поверхности, задайте все требуемые флаги (`air`, `ground`, `water`, `underwater`, ...); иначе спавн не сработает для неподходящей высоты.

### Где используются CEG

- `WeaponDef.explosionGenerator` — визуал при взрыве в `CGameHelper::Explosion`; `WeaponDef.bounceExplosionGenerator` — при отскоке (`CWeaponProjectile::UpdateGroundBounce`); `WeaponDef.cegTag` — CEG-шлейф каждый кадр/тик полёта (`CWeaponProjectile::cegID` → `explGenHandler.GenExplosion` в `Update` классов).
- `UnitDef` `SFXTypes` (`explosionGenerators`, `pieceExplosionGenerators`, `crashExplosionGenerators`) — CEG для `EmitSfx`/`Explode`/крушения.
- `EmitSfx`/`Spring.SpawnCEG`/`Spring.SpawnExplosion`, `CExpGenSpawner` (CEG-спавнер с задержкой).

## Lua API

- `Spring.SpawnExplosion(posX?, posY?, posZ?, dirX?, dirY?, dirZ?, explosionParams)` — табличная форма; поддерживаемые ключи: `damages` (число = default-урон; таблица — числовые индексы бронеклассов и строковые `paralyzeDamageTime`, `impulseFactor`, `impulseBoost`, `craterMult`, `craterBoost`; остальные ключи таблицы `damages` игнорируются), `weaponDef`, `owner`, `hitUnit`, `hitFeature`, `hitWeapon` (не реализовано, ошибка в лог), `craterAreaOfEffect`, `damageAreaOfEffect`, `edgeEffectiveness`, `explosionSpeed`, `gfxMod`, `projectileID`, `impactOnly`, `ignoreOwner`, `damageGround`; неизвестный ключ → `luaL_error`. Есть также позиционная форма из 20 аргументов; полные детали и пример — [custom-projectiles.md](custom-projectiles.md).
- `Spring.SpawnCEG(cegName, x?, y?, z?, dirX?, dirY?, dirZ?, radius?, damage?, dmgMod?) -> success, cegID`: строковое имя трактуется как custom-имя без префикса (движок вызывает `LoadCustomGeneratorID`, добавляя `custom:`), число — как готовый ID; `radius` (8-й) передаётся как `radius`, `damage` (9-й) — как `damage`, `dmgMod` (10-й) — как `gfxMod`; `success` — результат `GenExplosion`, `cegID` — число (`EXPGEN_ID_INVALID`/`4294967295` при невалидном ID). Для стандартного взрыва используйте `SpawnExplosion`. [`LuaSyncedCtrl.cpp#L7773`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7773)
- `Spring.GetCEGID(cegName)` — `LoadCustomGeneratorID` по имени без префикса; см. [custom-projectiles.md](custom-projectiles.md).
- `Spring.SpawnSFX(unitID, sfxID, posX, posY, posZ, dirX, dirY, dirZ, absolute?) -> boolean`: `unitID` обязателен; `absolute` по умолчанию `true` (`EmitAbsSFX`), `false` — `EmitRelSFX`; см. [`LuaSyncedCtrl.cpp#L7816-L7833`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7816).
- Все перечисленные функции синхронизированы; вызывайте их из synced-гаджетов.

## Ссылки

- [`rts/Game/GameHelper.cpp#L251-L355`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L251)
- [`rts/Sim/Projectiles/ExplosionGenerator.cpp#L412`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExplosionGenerator.cpp#L412)
- [`rts/Sim/Projectiles/ExplosionGenerator.cpp#L942` — Load CEG](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExplosionGenerator.cpp#L942)
- [`rts/Sim/Projectiles/ExpGenSpawnable.cpp#L172-L200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExpGenSpawnable.cpp#L172)
- [`cont/base/springcontent/gamedata/explosions.lua#L118-L131`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/explosions.lua#L118)
- [`cont/base/springcontent/gamedata/explosion_alias.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/explosion_alias.lua)
