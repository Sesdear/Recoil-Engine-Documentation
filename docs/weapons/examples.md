# Примеры оружия

**Статус:** `VERIFIED_SOURCE` в части имён полей и API (сверено с `WeaponDef.cpp`, `WeaponLoader.cpp`, `inventory/weapondefs.json`). **Примеры не запускались в движке.** Полный список тегов — [`../definitions/weapondefs/reference.md`](../definitions/weapondefs/reference.md).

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

`turret = true` задаётся **в `WeaponDef`**, а не в `UnitDef.weapons`. `maxAngleDif` (в градусах, полный угол сектора) и `mainDir` — параметры `UnitDefWeapon` (`UnitDef.cpp#L26-L59`).

## 1. Баллистическая пушка (Cannon)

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

## 2. Лазерное орудие (LaserCannon)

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

## 3. Ракета (MissileLauncher)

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

## 4. Торпеда (TorpedoLauncher)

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

## 5. Зенитный перехватчик (interceptor)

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

## 6. Щит (Shield)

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

> Цель перехватчика должна сама иметь `targetable` с соответствующим битом: в `2026.11.11` `WeaponDef::targetable` по умолчанию `0`, поэтому без явного тега `targetable = 4` у ракет/торпед перехватчик `interceptor = 4` ничего не перехватит. `coverage` — внешнее имя `coverageRange`.

> В `WeaponDef.cpp` `shield.*` теги задаются вложенной таблицей `shield = { radius = ..., power = ..., ... }`; Fallback-имена без точки (`shieldRadius`, `shieldPower`, `shieldPowerRegen`, `shieldRepulser`, `shieldInterceptType`, `shieldArmorType`, ...) равнозначны (`WeaponDef.cpp#L179-L258`, парсер `DefType` поддерживает пути с точкой). `rechargeDelay` — отдельный верхнеуровневый ключ.

## См. также

- [Типы оружия](weapon-types.md) · [Наведение](targeting-and-aiming.md) · [Урон](damage-and-armor.md) · [Перезарядка/точность](reload-burst-accuracy.md)
- [Снаряды: примеры CEG](../projectiles/custom-projectiles.md) · [Юниты: примеры](../units/examples.md) · [Справочник WeaponDef](../definitions/weapondefs/reference.md)
