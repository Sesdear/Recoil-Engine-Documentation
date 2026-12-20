# Как составить `WeaponDef`

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` в части имён тегов, значений по умолчанию и загрузки (`WeaponDef.cpp`, `weapondefs.lua`, `weapondefs_post.lua`, `WeaponDefHandler.cpp`). Полные таблицы 182 тегов — [`../definitions/weapondefs/reference.md`](../definitions/weapondefs/reference.md) и `inventory/weapondefs.json`.

Страница объясняет, откуда движок берёт `WeaponDef`, какие поля обязательны для простого оружия и какие ловушки встречаются при составлении таблицы. Готовые примеры для разных типов оружия собраны в [examples.md](examples.md).

## Где лежат определения

`gamedata/weapondefs.lua` (штатный файл basecontent) загружает определения в таком порядке:

1. `gamedata/weapondefs_pre.lua` — если файл существует;
2. `weapons/*.tdf` — TDF-секции `[weaponName] { ... }`;
3. `weapons/*.lua` — Lua-файл возвращает `{ [weaponName] = { ... } }` и перекрывает TDF;
4. `gamedata/weapondefs_post.lua` — постобработка.

Если ваша игра переопределяет `gamedata/weapondefs.lua` (как `examples/templates/rts-starter/gamedata/weapondefs.lua`), она сама отвечает за содержимое таблицы: `weapons/*.lua` в этом случае не сканируются автоматически. В проекте [05-first-weapon-unit](../projects/05-first-weapon-unit.md) `gamedata/weapondefs.lua` не переопределён, поэтому достаточно положить файл в `weapons/pulse_cannon.lua`.

`gamedata/weapondefs_post.lua` дополнительно:

- обрабатывает встроенные оружия из `UnitDef.weapondefs` (получают имена `<unitName>_<weaponName>`);
- конвертирует legacy-теги (`rendertype`, `dropped`, `vlaunch`, `beamlaser`, `isshield`, `lineofsight`, `beamweapon`, `color`, `color2`, `ballistic` и др.) и удаляет их, чтобы не было предупреждений; определяет `weaponType` по старым признакам, если он не задан;
- `BackwardCompability`: если у stockpile-оружия нет `stockpileTime`, переносит `reloadTime` в `stockpileTime` и ставит `reloadTime = 2`; исправляет `LightingCannon` → `LightningCannon`; настраивает burst для старых `AircraftBomb` с `manualbombsettings`;
- преобразует `weapons[i].def` в `weapons[i].name`, если оружие было встроено в `UnitDef.weapondefs`;
- для `ud.explodeAs`/`selfDestructAs` ищет встроенное оружие `<unitName>_<name>`.

В новых конфигурациях используйте актуальные имена (`weaponType`, `reloadTime`, `weaponVelocity`, `burst`, `burstRate`, `areaOfEffect`, `damage = { default = ..., ... }`) и не смешивайте legacy-теги.

## Минимальный `WeaponDef`

Ниже — базовый `Cannon` из проекта [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md) (`weapons/tank_cannon.lua`):

```lua
-- weapons/tank_cannon.lua (согласовано с проектом 06-tank-rotating-turret)
return {
    tank_cannon = {
        name            = "Tank Cannon",
        weaponType      = "Cannon",
        turret          = true,

        range           = 380,
        reloadTime      = 1.8,
        weaponVelocity  = 420,

        damage          = { default = 70 },
        areaOfEffect    = 16,
        edgeEffectiveness = 0.4,

        accuracy        = 80,
        sprayAngle      = 60,
        targetMoveError = 0.1,
        avoidFeature    = false,
        avoidGround     = false,

        rgbColor        = { 0.9, 0.6, 0.25 },
    },
}
```

Почему здесь именно такие поля:

- `weaponType = "Cannon"` — баллистический снаряд с гравитацией и взрывом по цели/земле; для небаллистического болта используйте `"LaserCannon"` (см. [weapon-types.md](weapon-types.md)).
- `turret = true` — наводится независимо от корпуса; для танка из проекта 06 сектор задаётся в `UnitDef.weapons` (`maxAngleDif = 360`, `mainDir = { 0, 0, 1 }`).
- `damage = { default = 70 }` — обязательная таблица урона; число вместо таблицы не подходит.
- `areaOfEffect = 16` — диаметр области поражения в `WeaponDef` (внутри движка преобразуется в радиус 8).
- `accuracy`/`sprayAngle` — **неточность** в 16-битных угловых единицах, а не точность.
- `avoidFeature`/`avoidGround` — избегать ли фич и земли на линии огня; `false` разрешает стрелять, даже если снаряд может задеть камень или склон.

Расширенный вариант того же типа с уроном по бронеклассам, звуком и CEG-взрывом (иллюстративно; классы `heavy`/`light` должны существовать в `armor.txt`/`ArmorDefs`):

```lua
-- weapons/tank_cannon.lua (расширенный вариант; иллюстративно)
return {
    tank_cannon = {
        name            = "Tank Cannon",
        weaponType      = "Cannon",
        turret          = true,
        range           = 420,
        weaponVelocity  = 450,
        reloadTime      = 2.0,
        damage          = { default = 80, heavy = 100, light = 60 },
        areaOfEffect    = 16,
        edgeEffectiveness = 0.4,
        explosionGenerator = "custom:tank_cannon_impact",
        soundStart      = "tank_cannon_fire",
        soundHitDry     = "tank_cannon_hit",
    },
}
```

Название ключа (`tank_cannon`, `pulse_cannon` и т. д.) — техническое имя, по которому оружие подключается в `UnitDef.weapons`. Поле `name` — отображаемое имя для интерфейса.

## Группы тегов (ориентир)

| Группа | Примеры тегов | Примечания |
|---|---|---|
| Идентификация/тип | `weaponType`, `name` (описание), `customParams` | `name` в `WeaponDef` — человекочитаемое имя (в `WeaponDef.cpp` internal `description` с externalName `name`), ключ таблицы — техническое имя. `customParams` — произвольные строки для гаджетов |
| Дальность/наведение | `range`, `heightmod`, `heightBoostFactor`, `targetBorder`, `cylinderTargeting`, `turret`, `tolerance`, `firetolerance`, `canAttackGround`, `manualfire`/`commandfire`, `proximityPriority` | `tolerance` = `maxAngle` (для `turret=false`), `firetolerance` = `maxFireAngle`; `turret` влияет на `onlyForward`; `manualfire` делает `noAutoTarget=true`. `noAutoTarget` и `onlyForward` — вычисляемые поля, не входные теги; `slaveTo` — поле `UnitDefWeapon`, не `WeaponDef` |
| Точность/упреждение | `accuracy`, `sprayAngle`, `movingAccuracy`, `targetMoveError`, `leadLimit`, `leadBonus`, `predictBoost`, `ownerExpAccWeight`, `accurateLeading`, `autoTargetRangeBoost` | См. [reload-burst-accuracy.md](reload-burst-accuracy.md) |
| Темп | `reloadTime`, `burst`, `burstRate`, `windup`, `projectiles`, `stockpile`, `stockpileTime`, `flighttime` | См. [reload-burst-accuracy.md](reload-burst-accuracy.md) |
| Урон/AoE | `damage` (таблица), `areaOfEffect`, `edgeEffectiveness`, `impulseFactor`, `impulseBoost`, `craterMult`, `craterBoost`, `craterAreaOfEffect`, `explosionSpeed`, `impactOnly`, `noSelfDamage`, `noExplode`, `burnblow`, `paralyzer`, `paralyzeTime` | См. [damage-and-armor.md](damage-and-armor.md) |
| Динамический урон | `dynDamageExp`, `dynDamageMin`, `dynDamageRange`, `dynDamageInverted` | См. [damage-and-armor.md](damage-and-armor.md) |
| Снаряд/движение | `startvelocity`, `weaponacceleration`, `weaponVelocity` (`projectilespeed`), `myGravity`, `gravityAffected` (DGun), `tracks`, `turnrate`, `trajectoryHeight`, `wobble`, `dance`, `fixedLauncher`, `waterweapon`, `fireSubmersed`, `submissile`, `collisionSize`, `groundBounce`, `waterBounce`, `bounceSlip`, `bounceRebound`, `numBounce`, `bounceExplosionGenerator` | См. [Снаряды](../projectiles/index.md) |
| Тип-специфичные | `duration` (LaserCannon), `hardstop`, `falloffRate`, `coreThickness`, `thickness`, `beamtime`, `beamburst`, `beamTTL`, `largeBeamLaser`, `sweepFire`, `pulseSpeed`, `tileLength`, `scrollSpeed`, `minIntensity`, `sizeGrowth`, `flameGfxTime` (→ `duration`), `size`, `stages`, `sizeDecay`, `alphaDecay`, `separation`, `noGap` | Внешние имена: `hardstop`, `beamTTL`; `flameGfxTime` читается только для `Flame` и записывается в `duration` |
| Взаимодействие | `avoidFriendly`, `avoidFeature`, `avoidNeutral`, `avoidGround`, `avoidCloaked`; `collideEnemy`, `collideFriendly`, `collideFeature`, `collideNeutral`, `collideGround`, `collideFireBase`, `collideNonTarget`, `collideCloaked`; `targetBorder`, `interceptor`, `coverage`, `interceptSolo`, `targetable`, `interceptedByShieldType` | `collide*` и `avoid*` — теги `WeaponDef.cpp`. См. [targeting-and-aiming.md](targeting-and-aiming.md) и [interceptors-and-shields.md](interceptors-and-shields.md) |
| Щит | `shield.radius`, `shield.power`, `shield.startingPower`, `shield.powerRegen`, `shield.powerRegenEnergy`, `shield.energyUse`, `rechargeDelay`, `shield.repulser`, `shield.smart`, `shield.exterior`, `shield.force`, `shield.maxSpeed`, `shield.armorType`, `shield.interceptType`, `shield.visible`, `shield.visibleHitFrames`, `shield.visibleRepulse`, `shield.alpha`, `shield.goodColor`, `shield.badColor` | Fallback-имена `shieldRadius`, `shieldPower`, ... (`WeaponDef.cpp`) |
| Визуал/звук | `model`, `size`, `rgbColor`, `rgbColor2`, `intensity`, `colormap`, `texture1`/`textures1`, `texture2`/`textures2`, `texture3`, `texture4`, `textures.1`..., `animParams*`, `smokeTrail`, `smokeTime`, `smokePeriod`, `smokeSize`, `smokeColor`, `castShadow`, `cameraShake`, `explosionGenerator`, `bounceExplosionGenerator`, `cegTag`, `explosionScar`, `scar*`, `soundStart`, `soundHitDry`, `soundHitWet`, `soundStartVolume`, `soundHitDryVolume`, `soundHitWetVolume`, `soundTrigger` | `soundTrigger` по умолчанию `true` для `BeamLaser` без `beamburst`, `Melee`, `Rifle`; иначе `false` (`WeaponDef.cpp`). Визуал — [projectiles/visuals.md](../projectiles/visuals.md) |
| Стоимость | `metalPerShot`, `energyPerShot` | Списание в `UpdateFire` или постепенно для stockpile |
| Ресурсы | `shield.energyUse`, `shield.powerRegenEnergy` | Для щитов |

## Проверка и отладка

- Запустите движок с вашим модом и посмотрите `infolog.txt`: предупреждения о неизвестных тегах `WeaponDef` пишет `WeaponDefs.ReportUnknownTags`, сообщения о неизвестном типе — `WeaponLoader` (`unknown weapon-type`).
- `--list-def-tags` — флаг приложения (`SpringApp.cpp`), выводит список всех известных тегов и метаданных в stdout; сверяйте имена с `inventory/weapondefs.json`.
- В Lua доступна таблица `WeaponDefs[id]`; состояние оружия на юните читают `Spring.GetUnitWeaponState(unitID, 1, "reloadTime")`, `Spring.GetUnitWeaponState(unitID, 1, "range")`, урон — `Spring.GetUnitWeaponDamages(unitID, 1)`.
- Для проверки на карте используйте проект [05-first-weapon-unit](../projects/05-first-weapon-unit.md) (турель + мишень + приказ `CMD.ATTACK`) или [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md).

## Подводные камни

1. **Тип `Cannon` / `LaserCannon` / `BeamLaser`** определяет и класс оружия, и `projectileType`. Если указать неверное написание `weaponType`, `WeaponLoader::LoadWeapon` попадёт в `default` и создаст `CNoWeapon` с ошибкой в лог (`WeaponLoader.cpp`).
2. **`damage` — таблица**, а не одно число. `WeaponDef.cpp` читает `SubTable("damage")` и `default` (по умолчанию `1.0`); для простого урона задавайте `damage = { default = 50 }`.
3. **Имена бронеклассов** должны существовать в `armor.txt`/`ArmorDefs`: `damageArrayHandler.GetTypeFromName(name)` ищет категорию или имя юнита (в нижнем регистре); если имя не найдено, возвращается `0` (`default`), и парсер `WeaponDef` **пропускает** такую пару (`if (armorType == 0) continue;`). То есть неизвестный бронекласс в `damage` молча игнорируется (не перезаписывает `default` и не вызывает ошибку), а базовый урон берётся из `damage.default` (`WeaponDef.cpp`, `DamageArrayHandler.cpp`).
4. **`areaOfEffect`** в `WeaponDef` — диаметр, масштабируется `0.5` при загрузке в `DynDamageArray` (радиус). `SpawnExplosion`/`CExplosionParams.damageAreaOfEffect` ожидает уже радиус.
5. **`LaserCannon`** по умолчанию `burnblow=true` (переопределяется `burnblow`); **`BeamLaser`** не поддерживает обычный `burst` без `beamburst=true`; **`MissileLauncher`/`TorpedoLauncher`** требует `turnrate > 0` для `tracks=true`, иначе поворот не работает (при `turnrate=0` `tracks` не даёт наведения); **`TorpedoLauncher`** автоматически получает `waterweapon=true`. **`targetable` по умолчанию `0`** (не `defInterceptType`): для перехвата нужно явно задать биты `targetable` у снаряда-цели.
6. **`manualfire=true`** (`commandfire`) отключает автонаведение; для ручного выстрела юниту нужен `canManualFire` (или `canDGun`) в `UnitDef`/`CMD_MANUALFIRE`. `canManualFire` в `UnitDef` читается как `getBool("canManualFire", getBool("canDGun", false))`.
7. **`stockpile`** работает только для первого stockpile-оружия юнита; `stockpileTime=0` отключает автоматическое производство боеприпасов.
8. **`soundTrigger`** определяет, проигрывать ли `soundStart` один раз на очередь (`true`) или на каждый выстрел (`false`).
9. **`customParams`** — только строковые пары ключ-значение (для Lua-гаджетов/скриптов), движок их не интерпретирует.
10. **Legacy-теги:** `cylinderTargetting` (две `t`) — устаревшее написание, движок предупреждает и читает оба варианта; `color1`/`color2` удалены — используйте `rgbColor`; `isShield` удалён — используйте `weaponType = "Shield"`; `soundHit` — старый fallback для `soundHitDry`/`Wet` (`WeaponDef.cpp`, `weapondefs_post.lua`).

## Типичные ошибки

| Симптом | Причина | Как исправить |
|---|---|---|
| Оружие не появилось, в логе `unknown weapon-type` | Опечатка или неверный регистр в `weaponType` | Сверить точное значение с [weapon-types.md](weapon-types.md) |
| `damage` не действует или равен 1 | Задано число или нет ключа `default` | Использовать `damage = { default = 50 }` |
| Урон по конкретному классу не отличается от `default` | Класс брони не найден в `ArmorDefs`/`armor.txt`; пара молча пропущена | Проверить имя категории брони; см. [damage-and-armor.md](damage-and-armor.md) |
| Радиус взрыва кажется в два раза меньше/больше ожидаемого | Перепутаны диаметр в `WeaponDef.areaOfEffect` и радиус в Lua `SpawnExplosion.damageAreaOfEffect` | Помнить о масштабе `0.5` при загрузке |
| `tracks = true`, но ракета не наводится | `turnrate = 0` | Задать положительный `turnrate` |
| Перехватчик не ловит ракету | У ракеты не задан `targetable` (по умолчанию `0`) | Явно задать биты `targetable`; см. [interceptors-and-shields.md](interceptors-and-shields.md) |
| `manualfire = true` не работает | У юнита нет `canManualFire` | Добавить `canManualFire = true` в `UnitDef` |
| В log предупреждения про `color1`/`isShield`/`cylinderTargetting` | Устаревшие теги | Заменить на `rgbColor`, `weaponType = "Shield"`, `cylinderTargeting` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    `WeaponDef` читает теги через `DefinitionTag` (`WeaponDef.cpp#L29`). Внешние имена задаются `.externalName(...)`, fallback-имена — `.fallbackName(...)`. Например, `damageAreaOfEffect` имеет fallback `areaOfEffect` и `scaleValue(0.5f)`, поэтому в `WeaponDef` это диаметр, а в `DynDamageArray` — радиус. `shieldRechargeDelay` читается как `rechargeDelay * GAME_SPEED`; `flighttime` — `flighttime * GAME_SPEED`; `salvoWindup` — `max(0, int(windup * GAME_SPEED))`.

    Разбор урона (`WeaponDef.cpp#L413-L437`): `dmgTable = wdTable.SubTable("damage")`, `defDamage = dmgTable.GetFloat("default", 1.0f)`, `damages.SetDefaultDamage(defDamage)`; затем `GetPairs` перебирает пары и для каждой вызывает `damageArrayHandler.GetTypeFromName(armorTypeName)`. Если `armorType == 0` — `continue`, поэтому неизвестный класс не перезаписывает `default`. `paralyzeDamageTime` обнуляется, если `paralyzer=false`.

    Постобработка legacy-тегов находится в [`weapondefs_post.lua#L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/weapondefs_post.lua#L74). Загрузка TDF/Lua-файлов — [`weapondefs.lua#L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/weapondefs.lua#L18). Неизвестные теги после загрузки репортятся `WeaponDefs.ReportUnknownTags`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Weapons/WeaponDef.cpp#L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L29) — объявление тегов и парсер.
    - [`cont/base/springcontent/gamedata/weapondefs.lua#L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/weapondefs.lua#L18) — загрузка TDF и Lua.
    - [`cont/base/springcontent/gamedata/weapondefs_post.lua#L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/weapondefs_post.lua#L74) — legacy-совместимость.
    - Статус: `VERIFIED_SOURCE`; примеры `tank_cannon` сверены с [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md), `pulse_cannon` — с [05-first-weapon-unit](../projects/05-first-weapon-unit.md).

## Связанные материалы

- [Оружие: как добавить пушку юниту](index.md) — практический маршрут с нуля.
- [Типы оружия](weapon-types.md) · [Наведение](targeting-and-aiming.md) · [Урон](damage-and-armor.md) · [Темп и точность](reload-burst-accuracy.md).
- [Примеры оружия](examples.md) · [Справочник WeaponDefs](../definitions/weapondefs/reference.md).

## Следующий шаг

Выберите подходящий тип оружия и изучите его поведение — переходите к [Типам оружия](weapon-types.md).
