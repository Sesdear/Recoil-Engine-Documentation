# WeaponDefs — определения оружия

Здесь собраны параметры игрового оружия. Чтобы разобраться в определении, отдельно проверьте его имя, ссылку на него в описании юнита и поведение в тестовом матче. Поля одной части системы не заменяют настройки другой.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для парсинга/тегов (`rts/Sim/Weapons/WeaponDef.cpp`, `WeaponDefHandler.cpp`, `WeaponLoader.cpp`, `gamedata/weapondefs.lua`, `weapondefs_post.lua`, `LuaWeaponDefs.cpp`) и `VERIFIED_RUNTIME` для метаданных тегов официального бинарника (`spring --list-def-tags`, `2026.11.11`). Полные таблицы: [`reference.md`](reference.md) (`182` тега), [Lua-прокси](reference-lua-01.md) (`130` полей, `13` getter'ов, `4` устаревших ключа); машинный индекс — `inventory/weapondefs.json`.

`WeaponDefs` — таблица описаний оружия: пушки, лазеры, ракеты, торпеды, щиты и перехватчики. Каждый `WeaponDef` загружается из `weapons/*.lua` или `weapons/*.tdf` и привязывается к юниту через `UnitDef.weapons` (или встроенный `UnitDef.weaponDefs`). Страница объясняет формат, минимальный пример, основные соответствия тегов и подводные камни; полный список 182 тегов — в [`reference.md`](reference.md).

## Пример

```lua
-- weapons/pulse_cannon.lua (иллюстративно; не запускалось)
return {
    pulse_cannon = {
        name        = "Pulse Cannon",
        weaponType  = "Cannon",
        turret      = true,
        range       = 440,
        weaponVelocity = 460,
        reloadTime  = 2.4,
        burst       = 1,
        accuracy    = 180,
        sprayAngle  = 60,
        damage      = { default = 95, heavy = 120, light = 70 },
        areaOfEffect = 24,
        edgeEffectiveness = 0.35,
        craterAreaOfEffect = 36,
        explosionGenerator = "custom:pulse_cannon_hit",
        soundStart  = "pulse_cannon_fire",
        soundHitDry = "pulse_cannon_hit",
        customParams = { role = "cannon" },
    },
}
```

Ключ таблицы `pulse_cannon` — имя оружия для `UnitDef.weapons[i].name = "pulse_cannon"`. Значение `weaponType` регистрозависимо и определяет C++-класс оружия и тип снаряда. `damage` — таблица `{ default = ..., имя_брони = ... }`. `areaOfEffect` — диаметр в элмо (при загрузке делится на 2).

## Как проверить

```lua
-- Synced-гаджет: найти оружие по внутреннему имени и проверить ключевые поля.
function gadget:GameStart()
    for id, wd in pairs(WeaponDefs) do
        if wd.name == "pulse_cannon" then
            Spring.Echo("WeaponDefID", id, "description", wd.description, "type", wd.type,
                        "range", wd.range, "projectilespeed", wd.projectilespeed, "reload", wd.reload)
            break
        end
    end
    local unitDefID = UnitDefNames["scout"] and UnitDefNames["scout"].id
    local ud = unitDefID and UnitDefs[unitDefID]
    if ud and ud.weapons[1] then
        Spring.Echo("weaponDef id:", ud.weapons[1].weaponDef)
    end
end
```

В Lua `WeaponDefs[id].name` — внутреннее имя (ключ таблицы, например `pulse_cannon`), а отображаемое имя из входного `name = "Pulse Cannon"` доступно как `WeaponDefs[id].description`.

- В игре: `/cheat` + `/give <юнит>` и выстрел по цели; в лог попадут ошибки загрузки (`removed ... weaponDef`, неизвестный `weaponType`) и предупреждения `ReportUnknownTags`.
- `spring --list-def-tags` выводит метаданные тегов (используется для `VERIFIED_RUNTIME` в [`reference.md`](reference.md)).
- Из Lua читайте поля через `WeaponDefs[id]` (например, `WeaponDefs[id].type`, `.range`, `.damages` (getter)). Помните, что в конфиге поле `name` — это описание, а не ключ таблицы.

## Где лежат определения

`gamedata/defs.lua` → `LoadDefs('weaponDefs')` → `gamedata/weapondefs.lua`:

1. `gamedata/weapondefs_pre.lua` (если есть) — доступ к `WeaponDefs`/`Shared`.
2. `weapons/*.tdf` — TDF-секции `[weaponName] { ... }` через `parse_tdf.lua`.
3. `weapons/*.lua` — возвращают `{ [weaponName] = { ... } }`; **перекрывают** `.tdf`-записи.
4. `gamedata/weapondefs_post.lua` — обрабатывает встроенные `UnitDef.weaponDefs` (`<unitName>_<weaponName>`), конвертирует/удаляет legacy-теги, выставляет `weaponType` по старым признакам и исправляет `LightingCannon` → `LightningCannon`.
5. Проверка `gamedata/weapondefs.lua`: если задан `model` и файла `objects3d/<model>` (`.3do`/`.s3o`) нет — оружие удаляется с ошибкой.

??? note "Внутреннее устройство движка (C++): загрузка и конвейер тегов"
    **Загрузка.** `gamedata/weapondefs_post.lua`:

    - обрабатывает `UnitDef.weaponDefs` (вложенные определения получают имена `<unitName>_<weaponName>`);
    - конвертирует legacy-теги (`rendertype`, `dropped`, `vlaunch`, `beamlaser`, `isshield`, `lineofsight`, `beamweapon`, `manualbombsettings`, `color`, `color2`, `ballistic`) и удаляет их;
    - выставляет `weaponType` по старым признакам, исправляет `LightingCannon` → `LightningCannon`;
    - настраивает `stockpileTime`/`reloadTime` для stockpile-оружий и `burst`/`burstRate` для legacy `AircraftBomb`;
    - конвертирует `ud.weapons[i].def` в `name` для встроенных оружий;
    - переназначает `ud.explodeAs`/`selfDestructAs` на `<unit>_<name>`.

    `CWeaponDefHandler::Init(LuaParser*)` создаёт `WeaponDef` для каждого ключа `WeaponDefs`; **ID начинаются с 0** (нулевого dummy нет; `weaponDefsVector[0]` — первый загруженный WeaponDef), Lua `WeaponDefs[id]` строится для всех. `CWeaponLoader::LoadWeapon` выбирает C++ класс оружия по `WeaponDef::type` (`Cannon`, `Rifle`, `Melee`, `MissileLauncher`, `Shield`, `StarburstLauncher`, `Flame`, `AircraftBomb`, `TorpedoLauncher`, `LaserCannon`, `LightningCannon`, `BeamLaser`, `EmgCannon`, `DGun`; иначе `CNoWeapon` с ошибкой). `NOWEAPON` (регистронезависимо) помечается `isNulled` и создаёт `CNoWeapon`.

    **Конвейер тегов.** Теги объявляются макросом `WEAPONTAG(T, cppName).externalName(...).fallbackName(...).defaultValue(...).scaleValue(...).tagFunction(...).description(...)` в `WeaponDef.cpp` (`DefType WeaponDefs("WeaponDefs")`). При чтении `wdTable`:

    - ключ ищется по `externalName` (внешнее имя из конфига), если не передан — по внутреннему C++ имени; если не найден и задан `fallbackName`, читается fallback;
    - если задан `scaleValue`, значение умножается на множитель при загрузке (например, `weaponVelocity` хранится в элмо/кадр: `INV_GAME_SPEED`; `areaOfEffect` — диаметр, масштабируется `0.5` в радиус `damageAreaOfEffect`; `turnRate`/`wobble`/`tolerance` конвертируются из 16-битных COB-углов; `flighttime`/`windup`/`stockpileTime` — в кадры);
    - `tagFunction` (например, `accuracy` → `sin(x * π / 0xafff)`) преобразует угол в косинус/синус для внутренних проверок;
    - вложенные имена с точкой (`shield.radius`, `shield.power`, ...) ищутся как путь в подтаблицах (`shield = { radius = ... }`), fallback-имена `shieldRadius` и т. п. поддерживаются.

    **Dummy-теги.** Некоторые теги — **dummy** (`WEAPONDUMMYTAG`, например `damage`, `collision flags`-группа, `customParams`, `salvoWindup`, `explosionSpeed`, `flighttime`): они читаются вручную в конструкторе `WeaponDef` и не попадают в авто-массив `WEAPONTAG`; при этом они присутствуют в `WeaponDefs`-метаданных (`inventory/weapondefs.json`) и доступны как входные ключи. Список dummy-тегов и их статусы — в [`reference.md`](reference.md).

## Соответствия входных ключей и внутренних полей

Примеры соответствий (полный список — в [`reference.md`](reference.md)):

| Внешний ключ | Внутреннее поле / fallback | Примечание |
|---|---|---|
| `name` | `description` | Отображаемое имя (не ключ таблицы) |
| `weaponType` | `type` | По умолчанию `Cannon`; определяет класс и `projectileType` |
| `weaponVelocity` | `projectilespeed` (`projectileSpeed`), fallback `maxVelocity` | Макс. скорость, элмо/с; по умолчанию 0 → ошибка/минимум `0.01` |
| `startvelocity` | `startvelocity` | Начальная скорость, элмо/с |
| `weaponacceleration` | `weaponacceleration`, fallback `acceleration` | Элмо/с² |
| `reloadTime` | `reload` | Секунды между очередями |
| `burst` | `salvosize` | Выстрелов в очереди |
| `burstRate` | `salvodelay` | Секунды между выстрелами очереди |
| `windup` | `salvoWindup` | Задержка первого выстрела, секунды |
| `projectiles` | `projectilespershot` | Снарядов за выстрел |
| `areaOfEffect` | `damageAreaOfEffect` (`damages.damageAreaOfEffect`) | **Диаметр**; при загрузке умножается на 0.5 → радиус в `DynDamageArray` |
| `craterAreaOfEffect` | `craterAreaOfEffect` | Диаметр кратеринга, ×0.5; fallback `areaOfEffect` |
| `edgeEffectiveness` | `edgeEffectiveness` | 0..1 (допускается отрицательное); формула спада урона — [weapons/damage-and-armor.md](../../weapons/damage-and-armor.md) |
| `burnblow` | `selfExplode` | Для `LaserCannon` по умолчанию `true`; для `Cannon`/ракет — взрыв при исчерпании топлива/достижении цели |
| `coverage` | `coverageRange` | Радиус зоны перехвата |
| `interceptor` | `interceptor` | Битовая маска перехватываемых типов (int) |
| `targetable` | `targetable` | Битовая маска типов перехватчиков; по умолчанию `0` (не `defInterceptType`!) |
| `interceptedByShieldType` | `interceptedByShieldType` | По умолчанию `defInterceptType` |
| `tolerance` | `maxAngle` (`TAANG2RAD`) | Конус для `turret=false`; по умолчанию 3000 (≈16.5°) |
| `firetolerance` | `maxFireAngle` | Порог принудительного перенаведения; по умолчанию 3640 |
| `turret` | `turret` | Наводится ли оружие относительно корпуса; по умолчанию `false` |
| `commandfire` | `manualfire` | Отключает автонаведение (`noAutoTarget`), требует `CMD_MANUALFIRE` |
| `shield.repulser` | `shieldRepulser`, fallback `shieldRepulser` | Вложенная таблица `shield` |
| `shield.radius`, `shield.power`, `shield.startingPower`, `shield.powerRegen`, `shield.interceptType`, `shield.armorType`, `shield.energyUse`, ... | `shieldRadius`, `shieldPower`, ... | Fallback-имена без точки (`shieldRadius`, `shieldPower`, ...) также работают |
| `rechargeDelay` | `shieldRechargeDelay` | **Верхнеуровневый** ключ, не внутри `shield` |
| `damage` | таблица `DamageArray` | Таблица `{ default=..., armorName=... }`; см. `LuaSyncedRead`/`WeaponDef` |
| `customParams` | map `customParams` | Строковые пары ключ-значение для гаджетов |
| `dynDamageExp`, `dynDamageMin`, `dynDamageRange`, `dynDamageInverted` | `damages.*` | Динамический урон по дистанции |
| `cegTag` | `visuals.ptrailExpGenTag` | CEG-шлейф; `explosionGenerator`/`bounceExplosionGenerator` — CEG удара/отскока |

## Группы тегов (кратко)

??? note "Внутреннее устройство движка (C++): полный перечень групп тегов"
    - **Общее/тип:** `weaponType`, `name` (описание), `customParams`, `model`, `size`, `metalPerShot`, `energyPerShot`, `stockpile`, `stockpileTime`, `cameraShake`, `soundTrigger`.
    - **Коллизии/избегание:** `avoidFriendly`, `avoidFeature`, `avoidNeutral`, `avoidGround`, `avoidCloaked`; `collideEnemy`, `collideFriendly`, `collideFeature`, `collideNeutral`, `collideFireBase`, `collideNonTarget`, `collideGround`, `collideCloaked` (флаги `collide*` собираются в `collisionFlags` и вручную в `WeaponDef.cpp#L352-L370`; `noAutoTarget`, `onlyForward` вычисляются в конце конструктора `WeaponDef.cpp#L571-L575`).
    - **Урон/AoE/импульс/кратер:** `damage`, `areaOfEffect`, `edgeEffectiveness`, `impactOnly`, `noSelfDamage`, `noExplode`, `burnblow`, `explosionSpeed`, `impulseFactor`, `impulseBoost`, `craterMult`, `craterBoost`, `craterAreaOfEffect`, `paralyzer`, `paralyzeTime`, `fireStarter`; динамический урон `dynDamage*`.
    - **Снаряд/движение:** `weaponVelocity`, `startvelocity`, `weaponacceleration`, `flighttime`, `myGravity`, `gravityAffected`, `tracks`, `turnRate`, `wobble`, `dance`, `trajectoryHeight`, `fixedLauncher`, `waterWeapon`, `subMissile`, `fireSubmersed`, `collisionSize`, `groundBounce`, `waterBounce`, `bouncerebound`, `groundslip`, `numBounce`, `bounceExplosionGenerator`, `burnblow`.
    - **Наведение/точность/очереди:** `range`, `heightmod`, `heightBoostFactor`, `targetBorder`, `cylinderTargeting`, `turret`, `tolerance`, `firetolerance`, `highTrajectory`, `canAttackGround`, `commandfire`, `leadLimit`, `leadBonus`, `predictBoost`, `targetMoveError`, `movingAccuracy`, `accuracy`, `sprayAngle`, `ownerExpAccWeight`, `autoTargetRangeBoost`, `reloadTime`, `burst`, `burstRate`, `windup`, `projectiles`, `burstControlWhenOutOfArc` (в `UnitDefWeapon`), `allowNonBlockingAim`, `proximityPriority`.
    - **Тип-специфичные:** `duration`, `minIntensity`, `beamtime`, `beamburst`, `beamTTL`, `sweepFire`, `largeBeamLaser`, `hardstop` (внешнее имя тега `laserHardStop`), `falloffRate`, `sizeGrowth` (Flame), `uptime` (внешнее имя `weaponTimer`), `fixedLauncher`; legacy-ключ `flameGfxTime` читается вручную в `WeaponDef.cpp` только для `weaponType="Flame"` (как fallback для `duration`).
    - **Перехват/щиты:** `interceptor`, `coverage`, `interceptSolo`, `targetable`, `interceptedByShieldType`; щит: `shield.radius`, `shield.force`, `shield.maxSpeed`, `shield.power`, `shield.startingPower`, `shield.powerRegen`, `shield.powerRegenEnergy`, `shield.energyUse`, `shield.repulser`, `shield.smart`, `shield.exterior`, `shield.interceptType`, `shield.armorType`, `shield.visible`, `shield.visibleHitFrames`, `shield.visibleRepulse`, `shield.alpha`, `shield.goodColor`, `shield.badColor`, `rechargeDelay`.
    - **Визуал/звук:** `model`, `size`, `rgbColor`, `rgbColor2`, `intensity`, `colormap`, `texture1..4`/`textures.1..4`, `animParams1..4`, `thickness`, `coreThickness`, `beamDecay`, `tileLength`, `scrollSpeed`, `pulseSpeed`, `laserFlareSize`, `stages`, `sizeDecay`, `alphaDecay`, `separation`, `noGap`, `smokeTrail`, `smokePeriod`, `smokeTime`, `smokeSize`, `smokeColor`, `smokeTrailCastShadow`, `castShadow`, `alwaysVisible`, `lodDistance`, `explosionGenerator`, `bounceExplosionGenerator`, `cegTag`, `explosionScar`, `scar*`, `soundStart`, `soundHitDry`, `soundHitWet`, `soundStartVolume`, `soundHitDryVolume`, `soundHitWetVolume`, `soundTrigger`.

## Lua-прокси `WeaponDefs[id]`

`LuaWeaponDefs.cpp` (`InitParamMap`, 130 полей) экспортирует C++-поля `WeaponDef` с плоскими именами: `id`, `name`, `description`, `type`, `range`, `accuracy`, `weaponAcceleration`, `projectilespeed`, `reload`, `salvoSize`, `salvoDelay`, `projectiles`, `turnRate`, `damages` (getter-таблица), `customParams` (getter), `visuals` (getter), `fireSound`/`hitSound` (getter-таблицы), флаги `no*Collide` (getter'ы по `collisionFlags`), `isShield`, `shield*` (плоские `shieldRepulser`, `shieldRadius`, ...), `windup` (getter, переводит кадры `salvoWindup` в секунды), `laserHardStop`, `flightTime` (integer, оставшиеся кадры `WeaponDef::flighttime`), `areaOfEffect`/`maxVelocity`/`onlyTargetCategories`/`restTime` — **deprecated-key**; подробности с типами и источниками — [Lua-прокси reference](reference-lua-01.md) и `inventory/weapondefs.json`.

**Изменение в рантайме:** запись в `WeaponDefs[id].<field>` разрешена только при `gs->editDefsEnabled` (synced-команда `EditDefs`); getter'ы (`damages`, `customParams`, `visuals`, `fireSound`, `hitSound`, `no*Collide`, `windup`) и readonly-поля только для чтения; попытка записи при выключенном режиме — Lua-ошибка. См. [UnitDefs → изменение в рантайме](../unitdefs/index.md).

## Особенности и подводные камни

- **`weaponType` определяет и C++ класс, и `projectileType`/`defInterceptType`** (`WeaponDef.cpp#L490-L568`): `Cannon` → `WEAPON_EXPLOSIVE_PROJECTILE`, `LaserCannon` → `WEAPON_LASER_PROJECTILE`, `BeamLaser` → `WEAPON_BEAMLASER_PROJECTILE` (или `WEAPON_LARGEBEAMLASER_PROJECTILE` при `largeBeamLaser=true`), `LightningCannon` → `WEAPON_LIGHTNING_PROJECTILE`, `MissileLauncher` → `WEAPON_MISSILE_PROJECTILE`, `StarburstLauncher` → `WEAPON_STARBURST_PROJECTILE`, `TorpedoLauncher` → `WEAPON_TORPEDO_PROJECTILE` (и принудительно `waterweapon = true`), `AircraftBomb` → `WEAPON_EXPLOSIVE_PROJECTILE`, `EmgCannon` → `WEAPON_EMG_PROJECTILE`, `Flame` → `WEAPON_FLAME_PROJECTILE`, `DGun` → `WEAPON_FIREBALL_PROJECTILE`; `Rifle`/`Melee` — hitscan/instant без снаряда. Неизвестное имя типа → `CNoWeapon` + ошибка в лог.
- **`damage` — таблица**, а не число; legacy-ключи `areaOfEffect`/`damages` не эквивалентны Lua-полям: в конфиге используйте `damage = { default = ..., heavy = ... }`, а `damageAreaOfEffect`/`areaOfEffect` (диаметр) — отдельно.
- **Имена бронеклассов в `damage`** и `shield.armorType` должны существовать в `armor.txt` (`ArmorDefs`). В `damage` неизвестное имя даёт `GetTypeFromName` → `0`, после чего пара пропускается парсером (`WeaponDef.cpp#L425-L436`): запись молча игнорируется, `default` не меняется. Для `shield.armorType` неизвестное имя даёт индекс `0`, то есть броню `default` ([DamageArrayHandler.cpp#L90-L99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DamageArrayHandler.cpp#L90)).
- **Щит:** теги `shield.*` можно задавать как вложенную таблицу `shield = { radius=..., power=..., ... }` или плоскими fallback-именами `shieldRadius`, `shieldPower`, `shieldPowerRegen`, `shieldRepulser`, `shieldInterceptType`, ...; **`rechargeDelay`** — отдельный верхнеуровневый ключ (не `shield.rechargeDelay`), значение в секундах × `GAME_SPEED`. `isShield` удалён — используйте `weaponType = "Shield"`.
- **Legacy-теги** (`rendertype`, `dropped`, `vlaunch`, `beamlaser`, `isshield`, `lineofsight`, `beamweapon`, `manualbombsettings`, `color1`, `color2`, `ballistic`) удаляются/предупреждаются в `weapondefs_post.lua`/`WeaponDef.cpp`; новый конфиг должен использовать актуальные имена.
- **`cylinderTargetting`** (две `t`) — устаревшее написание `cylinderTargeting`; движок предупреждает и читает оба, но используйте `cylinderTargeting`.
- **`soundTrigger`:** по умолчанию `true` для `BeamLaser` без `beamburst`, а также для `Melee` и `Rifle`; иначе `false`.
- **`manualfire`/`commandfire`:** выставляет `noAutoTarget = manualfire || interceptor || isShield` и требует ручного прицеливания (оружие наводится только по `CMD_MANUALFIRE`/цели игрока).
- **`stockpile`:** движок корректно поддерживает stockpile только для первого stockpile-оружия юнита; `stockpileTime=0` останавливает производство.
- **`customParams`:** только строковые пары; числа/булевы значения конвертируйте в строки вручную, если гаджет ожидает строки.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `removed <name> weaponDef` / ошибка модели | Задан `model`, но файла `objects3d/<model>` нет | Уберите `model` (для hitscan/лазеров часто не нужен) или добавьте модель |
| `CNoWeapon` / ошибка неизвестного типа | Опечатка в `weaponType` или неверный регистр | Используйте точные значения: `Cannon`, `LaserCannon`, `BeamLaser`, `MissileLauncher`, `TorpedoLauncher`, `StarburstLauncher`, `AircraftBomb`, `Flame`, `LightningCannon`, `Melee`, `DGun`, `EmgCannon`, `Rifle`, `Shield` |
| Урон по классу брони не применяется | Неизвестное имя бронекласса в `damage` | Класс должен быть в `armor.txt` (`ArmorDefs`); неизвестная пара молча пропускается |
| Оружие само наводится, хотя нужно ручное | `manualfire=false`/`commandfire=false` | Установите `manualfire = true` (алиас `commandfire`) и отправляйте `CMD.MANUALFIRE` |
| Щит не настраивается через `shield = {...}` | Используются неверные ключи или `rechargeDelay` внутри `shield` | `rechargeDelay` — верхнеуровневый; `isShield` удалён, используйте `weaponType="Shield"` |
| `areaOfEffect` ведёт себя как радиус | Это диаметр, при загрузке ×0.5 | Задавайте диаметр в 2 раза больше желаемого радиуса |
| `accuracy`/`sprayAngle` ведут себя странно | Углы в 16-битных единицах, преобразуются `tagFunction` | Сверьте единицы в [reload-burst-accuracy.md](../../weapons/reload-burst-accuracy.md) |
| `turret=true` в `UnitDef.weapons` не действует | `turret` — тег `WeaponDef` | Перенесите в `weapons/<name>.lua` |
| Предупреждение о `cylinderTargetting` | Устаревшее написание с двумя `t` | Используйте `cylinderTargeting` |
| Запись в `WeaponDefs[id]` не работает | `editDefs` выключен или поле — getter | Меняйте входной файл; getter'ы и readonly-поля не пишутся |

## Технические подробности

??? note "Внутреннее устройство движка (C++): выбор класса и загрузка"
    - `CWeaponDefHandler::Init` (`WeaponDefHandler.cpp#L21-L42`): ID с 0, `weaponDefsVector[0]` — первый загруженный WeaponDef, `weaponDefIDs` заполняется для каждого ключа; `NOWEAPON` (регистронезависимо) помечается `isNulled` и создаёт `CNoWeapon` (`WeaponDef.cpp#L569`).
    - `WeaponDef::WeaponDef` (`WeaponDef.cpp#L317`): `DefType WeaponDefs("WeaponDefs")`, `WEAPONTAG`/`WEAPONDUMMYTAG`, масштабирование `scaleValue` и `tagFunction`; `weaponType` → `type`; `projectileType`/`defInterceptType` (`WeaponDef.cpp#L490-L568`); `waterweapon = true` для `TorpedoLauncher` (`#L518-L520`); `fireSubmersed` fallback на `waterweapon` (`#L100-L102`); `collisionFlags` (`#L352-L370`); `noAutoTarget`/`onlyForward` (`#L571-L575`); `ownerExpAccWeight` default `0.0f` (`#L543`).
    - `CWeaponLoader::LoadWeapon` (`WeaponLoader.cpp#L100-L180`) выбирает C++-класс по `weaponDef->type`; неизвестный тип — `CNoWeapon` с ошибкой; `WeaponLoader::LoadWeapons`/`InitWeapon`.
    - `LuaWeaponDefs.cpp` (`#L433-L620`): `InitParamMap()` с 130 полями; `windup` — getter, переводящий `salvoWindup` из кадров в секунды; deprecated-key `areaOfEffect`, `maxVelocity`, `onlyTargetCategories`, `restTime`; getter'ы `damages`, `customParams`, `visuals`, `fireSound`, `hitSound`, `windup`, `no*Collide`.

??? info "Источники и проверка достоверности"
    - [Сгенерированный справочник тегов `WeaponDefs`](reference.md) · [Lua-прокси](reference-lua-01.md) · [Lua-прокси (продолжение)](reference-lua-02.md)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L24-L270`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L24)
    - [`cont/base/springcontent/gamedata/weapondefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/weapondefs.lua#L18)
    - [`cont/base/springcontent/gamedata/weapondefs_post.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/weapondefs_post.lua#L15)
    - [`rts/Sim/Weapons/WeaponDefHandler.cpp#L21-L42`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDefHandler.cpp#L21)
    - [`rts/Sim/Weapons/WeaponLoader.cpp#L100-L180`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L100)
    - [`rts/Lua/LuaWeaponDefs.cpp#L433-L620`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaWeaponDefs.cpp#L433)
    - [Оружие: виды и механика](../../weapons/index.md) · [Руководство по WeaponDef](../../weapons/weapon-definition-guide.md) · [Примеры](../../weapons/examples.md)
    - Пример `pulse_cannon` иллюстративный, не запускался; поля сверены с `WeaponDef.cpp` и `inventory/weapondefs.json`.

## Связанные материалы

- [Оружие: виды и механика](../../weapons/index.md) · [Руководство по WeaponDef](../../weapons/weapon-definition-guide.md) · [Примеры оружия](../../weapons/examples.md)
- [Урон и броня](../../weapons/damage-and-armor.md) · [Перезарядка, очереди и точность](../../weapons/reload-burst-accuracy.md) · [Перехватчики и щиты](../../weapons/interceptors-and-shields.md)
- [UnitDefs](../unitdefs/index.md) · [Снаряды](../../projectiles/index.md) · [Справочник WeaponDef](reference.md)

## Следующий шаг

Изучите [FeatureDefs — определения фич](../featuredefs/index.md).
