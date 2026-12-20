# Примеры оружия

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` в части имён полей и API (сверено с `WeaponDef.cpp`, `WeaponLoader.cpp`, `inventory/weapondefs.json`). **Примеры не запускались в движке.** Полный список тегов — [`../definitions/weapondefs/reference.md`](../definitions/weapondefs/reference.md).

Здесь собраны готовые заготовки `WeaponDef` для типовых ролей: баллистической пушки, лазера, ракеты, торпеды, перехватчика и щита. Все они иллюстративны: имена и значения можно использовать как основу, но проверяйте их в своей игре.

Для базового примера, который совпадает с рабочими проектами, смотрите [Оружие: как добавить пушку юниту](index.md) (`pulse_cannon` из проекта 05), [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md) (`tank_cannon`), `aurora_cannon`/`ember_cannon` в `examples/templates/rts-starter`, `hud_cannon` в [15-game-hud](../projects/15-game-hud.md) и `det_laser` в [18-detection-system](../projects/18-detection-system.md).

## Как подключать

Оружие описывается в `weapons/*.lua` (таблица `{ [имя] = weaponDef }`) и упоминается в `UnitDef.weapons` по имени:

```lua
-- units/my_tank.lua
return {
    my_tank = {
        -- ...
        weapons = {
            [1] = { name = "my_tank_cannon", maxAngleDif = 360, mainDir = { 0, 0, 1 } },
            [2] = "my_tank_mg",   -- строка тоже допустима, если не нужны параметры UnitDefWeapon
        },
    },
}
```

`turret = true` задаётся **в `WeaponDef`**, а не в `UnitDef.weapons`. `maxAngleDif` (в градусах, полный угол сектора) и `mainDir` — параметры `UnitDefWeapon` (`UnitDef.cpp`).

## 1. Баллистическая пушка (`Cannon`)

```lua
-- weapons/heavy_cannon.lua (иллюстративно, не запускалось)
return {
    heavy_cannon = {
        name        = "heavy_cannon",
        weaponType  = "Cannon",
        turret      = true,
        range       = 520,
        weaponVelocity = 420,      -- elmo/s
        reloadTime  = 4.0,
        burst       = 1,
        accuracy    = 150,
        sprayAngle  = 80,
        movingAccuracy = 400,
        damage      = { default = 180, heavy = 240, building = 150 },
        areaOfEffect = 32,
        edgeEffectiveness = 0.3,
        craterAreaOfEffect = 48,
        highTrajectory = 2,        -- переключатель траектории (нужен UnitDef.highTrajectory = 2)
        trajectoryHeight = 0,
        avoidFriendly = true,
        avoidFeature  = true,
        avoidGround   = false,
        explosionGenerator = "custom:heavy_cannon_hit",
        soundStart  = "heavy_cannon_fire",
        soundHitDry = "heavy_cannon_hit",
        texture1    = "explo",
        rgbColor    = { 1.0, 0.5, 0.1 },
        customParams = { role = "cannon" },
    },
}
```

Что здесь важно:

- `weaponType = "Cannon"` — снаряд летит по баллистической траектории с гравитацией; для него работает `highTrajectory` (при значении `2` нужен `UnitDef.highTrajectory = 2`, иначе юнит не сможет переключать траекторию).
- Урон по классам `heavy`/`building` действует только при наличии таких классов брони в `ArmorDefs`/`armor.txt`.
- `avoidGround = false` разрешает стрельбу, даже если на пути земля; `avoidFeature = true` заставляет искать обход фич.

Сравните с `tank_cannon` из проекта 06 — там использован более простой набор полей без урона по классам и CEG.

## 2. Лазерное орудие (`LaserCannon`)

```lua
-- weapons/pulse_laser.lua (иллюстративно)
return {
    pulse_laser = {
        name        = "pulse_laser",
        weaponType  = "LaserCannon",
        turret      = true,
        range       = 330,
        weaponVelocity = 600,
        reloadTime  = 1.2,
        burst       = 3,
        burstRate   = 0.15,
        accuracy    = 100,
        sprayAngle  = 60,
        ownerExpAccWeight = 0.4,
        damage      = { default = 35, light = 45, heavy = 25 },
        areaOfEffect = 6,
        duration    = 0.05,        -- визуальная длина болта (доля от speed*GAME_SPEED)
        thickness   = 2.0,
        coreThickness = 0.25,
        falloffRate = 0.5,
        hardstop    = false,
        burnblow    = true,
        rgbColor    = { 1.0, 0.2, 0.1 },
        rgbColor2   = { 1.0, 0.9, 0.8 },
        texture1    = "laser",
        explosionGenerator = "custom:pulse_laser_impact",
        soundStart  = "pulse_laser_fire",
        soundHitDry = "pulse_laser_hit",
    },
}
```

Что здесь важно:

- Очередь из трёх выстрелов (`burst = 3`) с интервалом `burstRate = 0.15` с; `reloadTime = 1.2` отсчитывается от первого выстрела очереди.
- `duration`/`thickness`/`coreThickness`/`falloffRate`/`hardstop` — визуал и поведение болта; `burnblow` по умолчанию для `LaserCannon` и так `true`.
- В рабочем проекте [05-first-weapon-unit](../projects/05-first-weapon-unit.md) используется упрощённый `weapons/pulse_cannon.lua` с `weaponType = "LaserCannon"`; этот пример — расширенный вариант с очередью и уроном по классам.

## 3. Ракета (`MissileLauncher`)

```lua
-- weapons/aa_missile.lua (иллюстративно)
return {
    aa_missile = {
        name        = "aa_missile",
        weaponType  = "MissileLauncher",
        turret      = true,
        range       = 700,
        weaponVelocity = 520,      -- максимальная скорость
        startvelocity = 25,
        weaponacceleration = 8,
        turnrate    = 30000,       -- COB-угловые единицы/с (tracks=true требует >0)
        tracks      = true,
        flighttime  = 10,          -- сек топлива
        trajectoryHeight = 0,      -- >0 — дуга
        wobble      = 0,
        dance       = 0,
        smokeTrail  = true,
        smokePeriod = 1,
        smokeTime   = 60,
        smokeSize   = 7,
        smokeColor  = 0.65,
        texture2    = "smoketrail",
        reloadTime  = 2.8,
        burst       = 2,
        burstRate   = 0.4,
        accuracy    = 100,
        sprayAngle  = 50,
        targetMoveError = 0.1,
        leadLimit   = 500,
        predictBoost = 0.5,
        damage      = { default = 110, air = 150 },
        areaOfEffect = 14,
        edgeEffectiveness = 0.2,
        explosionGenerator = "custom:aa_missile_hit",
        soundStart  = "aa_missile_launch",
    },
}
```

Что здесь важно:

- `tracks = true` работает только при `turnrate > 0`; `turnrate` задаётся в COB-угловых единицах (65536 = полный оборот) в секунду.
- `flighttime` — запас топлива; после его истечения ракета падает.
- `predictBoost`, `leadLimit`, `targetMoveError` управляют упреждением и ошибкой наведения (см. [targeting-and-aiming.md](targeting-and-aiming.md)).

## 4. Торпеда (`TorpedoLauncher`)

```lua
-- weapons/light_torpedo.lua (иллюстративно)
return {
    light_torpedo = {
        name        = "light_torpedo",
        weaponType  = "TorpedoLauncher",
        turret      = true,
        range       = 380,
        weaponVelocity = 85,
        startvelocity = 8,
        weaponacceleration = 2,
        turnrate    = 5000,
        tracks      = true,
        flighttime  = 25,
        submissile  = false,       -- true: может выходить над водой / бить по надводным
        waterweapon = true,        -- для TorpedoLauncher выставляется принудительно
        fireSubmersed = true,
        reloadTime  = 7.0,
        burst       = 2,
        burstRate   = 0.5,
        accuracy    = 80,
        damage      = { default = 220, ship = 260, sub = 200 },
        areaOfEffect = 12,
        edgeEffectiveness = 0.25,
        explosionGenerator = "custom:torpedo_hit",
        soundStart  = "torpedo_launch",
        customParams = { role = "torpedo" },
    },
}
```

Что здесь важно:

- `TorpedoLauncher` автоматически получает `waterweapon = true`; для стрельбы из-под воды нужен `fireSubmersed = true` (иначе действует fallback на `waterweapon`).
- `submissile = false` оставляет торпеду под водой; `true` позволяет ей выходить над водой и бить по надводным целям.
- `turnrate` нужен положительный, иначе `tracks = true` не даст наведения.

## 5. Зенитный перехватчик (`interceptor`)

```lua
-- weapons/sam_interceptor.lua (иллюстративно)
return {
    sam_interceptor = {
        name        = "sam_interceptor",
        weaponType  = "MissileLauncher",
        interceptor = 4,           -- бит 4 = перехват MissileLauncher/StarburstLauncher (targetable=4)
        coverage    = 380,         -- радиус зоны перехвата (externalName coverageRange)
        interceptSolo = true,
        range       = 400,
        weaponVelocity = 560,
        startvelocity = 20,
        weaponacceleration = 8,
        turnrate    = 40000,
        tracks      = true,
        flighttime  = 6,
        collisionSize = 0.5,
        reloadTime  = 1.5,
        burst       = 2,
        burstRate   = 0.2,
        damage      = { default = 45, air = 65 },
        areaOfEffect = 10,
        canAttackGround = false,
        manualfire  = false,
        customParams = { role = "interceptor" },
    },
}
```

Что здесь важно:

- `interceptor` — битовая маска типов снарядов, которые перехватывает оружие; `coverage` (внутреннее поле `coverageRange`) — радиус зоны перехвата в элмо.
- Перехватчик не стреляет по юнитам и земле: при `interceptor != 0` он целится только в перехватываемые снаряды (`Target_Intercept`), а `noAutoTarget` включается автоматически.
- Цель перехвата должна сама иметь `targetable` с соответствующим битом: в `2026.11.11` `WeaponDef::targetable` по умолчанию `0`, поэтому без явного тега `targetable = 4` у ракет/торпед перехватчик `interceptor = 4` ничего не перехватит.

## 6. Щит (`Shield`)

```lua
-- weapons/energy_shield.lua (иллюстративно)
return {
    energy_shield = {
        name       = "energy_shield",
        weaponType = "Shield",
        shield = {
            radius      = 90,
            power       = 1500,
            startingPower = 1500,
            powerRegen  = 20,
            powerRegenEnergy = 4,
            energyUse   = 2,
            repulser    = false,   -- true — отражает снаряды
            smart       = true,
            exterior    = false,
            interceptType = 3,     -- биты 1|2 (Cannon, LaserCannon/BeamLaser)
            armorType   = "shield",
            visible     = true,
            visibleHitFrames = 12,
            alpha       = 0.2,
            goodColor   = { 0.5, 0.5, 1.0, 1.0 },
            badColor    = { 1.0, 0.5, 0.5, 1.0 },
        },
        rechargeDelay = 0.5,       -- externalName rechargeDelay, scale GAME_SPEED
    },
}
```

Что здесь важно:

- В `WeaponDef.cpp` теги `shield.*` задаются вложенной таблицей `shield = { radius = ..., power = ..., ... }`; fallback-имена без точки (`shieldRadius`, `shieldPower`, `shieldPowerRegen`, `shieldRepulser`, `shieldInterceptType`, `shieldArmorType`, ...) равнозначны (`WeaponDef.cpp`, парсер `DefType` поддерживает пути с точкой).
- `rechargeDelay` — отдельный **верхнеуровневый** ключ, а не поле внутри `shield`.
- `armorType` должен существовать как класс брони или имя юнита; неизвестное имя превращается в `default` (индекс `0`).
- Щит — это оружие юнита: юнит должен иметь его в `weapons`, а движок выбирает щит с наибольшим радиусом как основной `shieldWeapon`.

## Как проверить свои примеры

1. Подключите оружие к юниту в `UnitDef.weapons` (см. раздел [Как подключать](#как-подключать)).
2. Запустите локальный матч; в `infolog.txt` не должно быть `unknown weapon-type`, предупреждений о неизвестных тегах `WeaponDef` и ошибок Lua.
3. Для проверки состояния используйте `Spring.GetUnitWeaponState(unitID, 1, "range")`, `"reloadTime"`, `"reloadState"`, `"salvoLeft"`.
4. Для перехвата и щитов проверьте, что у цели-снаряда задан `targetable`, а у щита — `interceptType`; подробнее — [interceptors-and-shields.md](interceptors-and-shields.md).
5. Сравнивайте поля с [Справочником WeaponDefs](../definitions/weapondefs/reference.md).

## Типичные ошибки

| Симптом | Причина | Как исправить |
|---|---|---|
| Перехватчик не перехватывает ракету | У ракеты не задан `targetable` (по умолчанию `0`) или биты не пересекаются с `interceptor` | Добавить `targetable = 4` ракете с `MissileLauncher`/`StarburstLauncher` |
| Щит не поглощает снаряды | `interceptType` не пересекается с `interceptedByShieldType` снаряда (по умолчанию `defInterceptType` типа) | Проверить биты: `Cannon` → 1, `LaserCannon`/`BeamLaser` → 2, `MissileLauncher`/`StarburstLauncher` → 4 и т. д. |
| Поля `shield.radius` не действуют | Переданы как отдельные ключи с точкой без вложенной таблицы или наоборот перепутаны с fallback | Использовать `shield = { radius = ... }` либо плоские `shieldRadius = ...` |
| `rechargeDelay` «не работает» | Он положен внутрь `shield = {}` | Вынести `rechargeDelay` на верхний уровень |
| Урон по `heavy`/`building` не меняется | Нет такого класса брони в игре | Сверить имена бронеклассов; неизвестные пары игнорируются |
| Торпеда не стреляет по надводной цели | `submissile = false` (по умолчанию) | Включить `submissile = true` или использовать другой тип |
| Ракета не наводится | `tracks = true` при `turnrate = 0` | Задать `turnrate > 0` |
| `highTrajectory = 2` не переключает траекторию | В `UnitDef` не задано `highTrajectory = 2` | Добавить `highTrajectory = 2` в `UnitDef` |

## Связанные материалы

- [Оружие: как добавить пушку юниту](index.md) · [Как составить WeaponDef](weapon-definition-guide.md) · [Типы оружия](weapon-types.md)
- [Наведение и выбор цели](targeting-and-aiming.md) · [Урон и броня](damage-and-armor.md) · [Перезарядка, бурсты и точность](reload-burst-accuracy.md)
- [Перехватчики и щиты](interceptors-and-shields.md)
- [Снаряды: примеры CEG](../projectiles/custom-projectiles.md) · [Юниты: примеры](../units/examples.md) · [Справочник WeaponDef](../definitions/weapondefs/reference.md)

## Следующий шаг

Разберитесь, как работает перехват и щиты, — переходите к [Перехватчикам и щитам](interceptors-and-shields.md).
