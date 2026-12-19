# Как составить `WeaponDef`

**Статус:** `VERIFIED_SOURCE` в части имён тегов, значений по умолчанию и загрузки (`WeaponDef.cpp`, `weapondefs.lua`, `weapondefs_post.lua`, `WeaponDefHandler.cpp`). Полные таблицы 182 тегов — [`../definitions/weapondefs/reference.md`](../definitions/weapondefs/reference.md) и `inventory/weapondefs.json`.

## Где лежат определения

`gamedata/weapondefs.lua` загружает:

- `weapons/*.tdf` — TDF-секции `[weaponName] { ... }`;
- `weapons/*.lua` — Lua-файл возвращает `{ [weaponName] = { ... } }` (перекрывает TDF);
- до и после — `gamedata/weapondefs_pre.lua` и `gamedata/weapondefs_post.lua`.

`gamedata/weapondefs_post.lua` дополнительно:

- обрабатывает встроенные оружия из `UnitDef.weapondefs` (получают имена `<unitName>_<weaponName>`);
- конвертирует legacy-теги (`rendertype`, `dropped`, `vlaunch`, `beamlaser`, `isshield`, `lineofsight`, `beamweapon`, `color`, `color2`, `ballistic` и др.) и удаляет их, чтобы не было предупреждений; определяет `weaponType` по старым признакам, если он не задан;
- `BackwardCompability`: если у stockpile-оружия нет `stockpileTime`, переносит `reloadTime` в `stockpileTime` и ставит `reloadTime=2`; исправляет `LightingCannon` → `LightningCannon`; настраивает burst для старых `AircraftBomb` с `manualbombsettings`;
- преобразует `weapons[i].def` в `weapons[i].name`, если оружие было встроено в `UnitDef.weapondefs`;
- для `ud.explodeAs`/`selfDestructAs` ищет встроенное оружие `<unitName>_<name>`.

Полезно: в новых конфигурациях используйте актуальные имена (`weaponType`, `reloadTime`, `weaponVelocity`, `burst`, `burstRate`, `areaOfEffect`, `damage = { default=..., ... }`) и не смешивайте legacy-теги.

## Минимальный `WeaponDef`

```lua
-- weapons/pulse_cannon.lua (иллюстративно; проверяйте по reference.md)
return {
    pulse_cannon = {
        name        = "Pulse Cannon",   -- отображаемое имя (поле WeaponDef::description); ключ таблицы — техническое имя
        weaponType  = "Cannon",         -- тип (см. weapons/weapon-types.md)
        turret      = true,             -- наводится независимо от корпуса
        range       = 400,              -- элмо, макс. дальность наведения
        weaponVelocity = 450,           -- элмо/с
        reloadTime  = 2.0,              -- сек между очередями
        damage      = { default = 80, heavy = 100, light = 60 },
        areaOfEffect = 16,              -- диаметр (в WeaponDef), внутри DamageArray — радиус
        edgeEffectiveness = 0.4,
        explosionGenerator = "custom:pulse_cannon_impact",
        soundStart  = "pulse_cannon_fire",
        soundHitDry = "pulse_cannon_hit",
    },
}
```

## Группы тегов (ориентир)

| Группа | Примеры тегов | Примечания |
|---|---|---|
| Идентификация/тип | `weaponType`, `name` (описание), `customParams` | `name` в `WeaponDef` — человекочитаемое имя (в `WeaponDef.cpp` internal `description` с externalName `name`), ключ таблицы — техническое имя. `customParams` — произвольные строки для гаджетов |
| Дальность/наведение | `range`, `heightmod`, `heightBoostFactor`, `targetBorder`, `cylinderTargeting`, `turret`, `tolerance`, `firetolerance`, `canAttackGround`, `manualfire`/`commandfire`, `proximityPriority` | `tolerance`=`maxAngle` (для `turret=false`), `firetolerance`=`maxFireAngle`; `turret` влияет на `onlyForward`; `manualfire` делает `noAutoTarget=true`. `noAutoTarget` и `onlyForward` — вычисляемые поля, не входные теги; `slaveTo` — поле `UnitDefWeapon`, не `WeaponDef` |
| Точность/упреждение | `accuracy`, `sprayAngle`, `movingAccuracy`, `targetMoveError`, `leadLimit`, `leadBonus`, `predictBoost`, `ownerExpAccWeight`, `accurateLeading`, `autoTargetRangeBoost` | См. [reload-burst-accuracy.md](reload-burst-accuracy.md) |
| Темп | `reloadTime`, `burst`, `burstRate`, `windup`, `projectiles`, `stockpile`, `stockpileTime`, `flighttime` | См. [reload-burst-accuracy.md](reload-burst-accuracy.md) |
| Урон/AoE | `damage` (таблица), `areaOfEffect`, `edgeEffectiveness`, `impulseFactor`, `impulseBoost`, `craterMult`, `craterBoost`, `craterAreaOfEffect`, `explosionSpeed`, `impactOnly`, `noSelfDamage`, `noExplode`, `burnblow`, `paralyzer`, `paralyzeTime` | См. [damage-and-armor.md](damage-and-armor.md) |
| Динамический урон | `dynDamageExp`, `dynDamageMin`, `dynDamageRange`, `dynDamageInverted` | См. [damage-and-armor.md](damage-and-armor.md) |
| Снаряд/движение | `startvelocity`, `weaponacceleration`, `weaponVelocity` (`projectilespeed`), `myGravity`, `gravityAffected` (DGun), `tracks`, `turnrate`, `trajectoryHeight`, `wobble`, `dance`, `fixedLauncher`, `waterweapon`, `fireSubmersed`, `submissile`, `collisionSize`, `groundBounce`, `waterBounce`, `bounceSlip`, `bounceRebound`, `numBounce`, `bounceExplosionGenerator` | См. [projectiles/](../projectiles/index.md) |
| Тип-специфичные | `duration` (LaserCannon), `hardstop`, `falloffRate`, `coreThickness`, `thickness`, `beamtime`, `beamburst`, `beamTTL`, `largeBeamLaser`, `sweepFire`, `pulseSpeed`, `tileLength`, `scrollSpeed`, `minIntensity`, `sizeGrowth`, `flameGfxTime` (→ `duration`), `size`, `stages`, `sizeDecay`, `alphaDecay`, `separation`, `noGap` | Внешние имена: `hardstop`, `beamTTL`; `flameGfxTime` читается только для `Flame` и записывается в `duration` |
| Взаимодействие | `avoidFriendly`, `avoidFeature`, `avoidNeutral`, `avoidGround`, `avoidCloaked`; `collideEnemy`, `collideFriendly`, `collideFeature`, `collideNeutral`, `collideGround`, `collideFireBase`, `collideNonTarget`, `collideCloaked`; `targetBorder`, `interceptor`, `coverage`, `interceptSolo`, `targetable`, `interceptedByShieldType` | `collide*` — `WeaponDef.cpp#L352-L364`; `avoid*` — `#L49-L53`. См. [targeting-and-aiming.md](targeting-and-aiming.md) и [interceptors-and-shields.md](interceptors-and-shields.md) |
| Щит | `shield.radius`, `shield.power`, `shield.startingPower`, `shield.powerRegen`, `shield.powerRegenEnergy`, `shield.energyUse`, `rechargeDelay`, `shield.repulser`, `shield.smart`, `shield.exterior`, `shield.force`, `shield.maxSpeed`, `shield.armorType`, `shield.interceptType`, `shield.visible`, `shield.visibleHitFrames`, `shield.visibleRepulse`, `shield.alpha`, `shield.goodColor`, `shield.badColor` | Fallback-имена `shieldRadius`, `shieldPower`, ... (`WeaponDef.cpp#L179-L258`) |
| Визуал/звук | `model`, `size`, `rgbColor`, `rgbColor2`, `intensity`, `colormap`, `texture1`/`textures1`, `texture2`/`textures2`, `texture3`, `texture4`, `textures.1`..., `animParams*`, `smokeTrail`, `smokeTime`, `smokePeriod`, `smokeSize`, `smokeColor`, `castShadow`, `cameraShake`, `explosionGenerator`, `bounceExplosionGenerator`, `cegTag`, `explosionScar`, `scar*`, `soundStart`, `soundHitDry`, `soundHitWet`, `soundStartVolume`, `soundHitDryVolume`, `soundHitWetVolume`, `soundTrigger` | `soundTrigger` по умолчанию `true` для `BeamLaser` без `beamburst`, `Melee`, `Rifle`; иначе `false` (`WeaponDef.cpp#L449-L455`). Визуал — [projectiles/visuals.md](../projectiles/visuals.md) |
| Стоимость | `metalPerShot`, `energyPerShot` | Списание в `UpdateFire` или постепенно для stockpile |
| Ресурсы | `shield.energyUse`, `shield.powerRegenEnergy` | Для щитов |

## Подводные камни

1. **Тип `Cannon` / `LaserCannon` / `BeamLaser`** определяет и класс оружия, и `projectileType`. Если указать неверное написание `weaponType`, `WeaponLoader::LoadWeapon` упадёт в `default` и создаст `CNoWeapon` с ошибкой в лог (`WeaponLoader.cpp#L156`).
2. **`damage` — таблица**, а не одно число. `WeaponDef.cpp#L413-L437` читает `SubTable("damage")` и `default` (по умолчанию `1.0`); для простого урона задавайте `damage = { default = 50 }`.
3. **Имена бронеклассов** должны существовать в `armor.txt`/`ArmorDefs`: `damageArrayHandler.GetTypeFromName(name)` ищет категорию или имя юнита (в нижнем регистре); если имя не найдено, возвращается `0` (`default`), и парсер `WeaponDef` **пропускает** такую пару (`if (armorType == 0) continue;`). То есть неизвестный бронекласс в `damage` молча игнорируется (не перезаписывает `default` и не вызывает ошибку), а базовый урон берётся из `damage.default` (`WeaponDef.cpp#L413-L437`, `DamageArrayHandler.cpp#L90-L99`).
4. **`areaOfEffect`** в `WeaponDef` — диаметр, масштабируется `0.5` при загрузке в `DynDamageArray` (радиус). `SpawnExplosion`/`CExplosionParams.damageAreaOfEffect` ожидает уже радиус.
5. **`LaserCannon`** по умолчанию `burnblow=true` (переопределяется `burnblow`); **`BeamLaser`** не поддерживает обычный `burst` без `beamburst=true`; **`MissileLauncher`/`TorpedoLauncher`** требует `turnrate > 0` для `tracks=true`, иначе поворот не работает (при `turnrate=0` `tracks` не даёт наведения); **`TorpedoLauncher`** автоматически получает `waterweapon=true`. **`targetable` по умолчанию `0`** (не `defInterceptType`): для перехвата нужно явно задать биты `targetable` у снаряда-цели.
6. **`manualfire=true`** (`commandfire`) отключает автонаведение; для ручного выстрела юниту нужен `canManualFire` (или `canDGun`) в `UnitDef`/`CMD_MANUALFIRE`. `canManualFire` в `UnitDef` читается как `getBool("canManualFire", getBool("canDGun", false))`.
7. **`stockpile`** работает только для первого stockpile-оружия юнита; `stockpileTime=0` отключает автоматическое производство боеприпасов.
8. **`soundTrigger`** определяет, проигрывать ли `soundStart` один раз на очередь (`true`) или на каждый выстрел (`false`).
9. **`customParams`** — только строковые пары ключ-значение (для Lua-гаджетов/скриптов), движок их не интерпретирует.
10. **Legacy-теги:** `cylinderTargetting` (две `t`) — устаревшее написание, движок предупреждает и читает оба варианта; `color1`/`color2` удалены — используйте `rgbColor`; `isShield` удалён — используйте `weaponType = "Shield"`; `soundHit` — старый fallback для `soundHitDry`/`Wet` (`WeaponDef.cpp#L334-L343`, `weapondefs_post.lua`).

## Как проверить свой `WeaponDef`

- Запуск движка с вашим модом: в логе ищите предупреждения о неизвестных тегах `WeaponDef` (`ReportUnknownTags`, `WeaponDef.cpp#L330`) и сообщения `WeaponLoader` о неизвестном типе (`unknown weapon-type`). `--list-def-tags` — флаг приложения (`SpringApp.cpp#L141`), выводит список всех известных тегов и метаданных в stdout; сверяйте имена с `inventory/weapondefs.json`.
- В Lua: `WeaponDefs[id]`; `Spring.GetUnitWeaponState(unitID, 1, "reloadTime")`, `Spring.GetUnitWeaponDamages(unitID, 1)`.
- Для формы конфигурации см. [examples.md](examples.md) и [../definitions/weapondefs/index.md](../definitions/weapondefs/index.md).

## Ссылки

- [`rts/Sim/Weapons/WeaponDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L29)
- [`cont/base/springcontent/gamedata/weapondefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/weapondefs.lua#L18)
- [`cont/base/springcontent/gamedata/weapondefs_post.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/weapondefs_post.lua#L74)
