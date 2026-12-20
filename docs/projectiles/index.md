# Снаряды: как `WeaponDef` определяет снаряд и визуал

Снаряд — отдельный игровой объект между выстрелом и попаданием. Видимый эффект и объект симуляции — не одно и то же. Если в игре пропал только след или вспышка, сначала проверяйте эффект и ресурсы, а не правила попадания.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`rts/Sim/Projectiles/*`, `WeaponProjectileFactory.cpp`, `ProjectileHandler.cpp`, `WeaponDef.cpp`). Здесь описаны снаряды оружия и прочие симулируемые/визуальные `CProjectile`-объекты Recoil Engine `2026.11.11`. Примеры согласованы с проектами [05-first-weapon-unit](../projects/05-first-weapon-unit.md) и [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md).

На этой странице вы увидите, как тип и теги `WeaponDef` превращаются в конкретный снаряд, как настроить его визуал и эффект попадания (CEG) и как проверить результат в игре. В конце — краткий обзор классов и карта остальных статей раздела.

## Что это такое

**Снаряд** — объект симуляции, который создаётся при выстреле (или через Lua) и живёт до попадания, истечения времени жизни или удаления. В Recoil есть:

- **оружийные снаряды** — наследники `CWeaponProjectile` (`CExplosiveProjectile`, `CLaserProjectile`, `CMissileProjectile`, `CTorpedoProjectile`, `CStarburstProjectile` и др.); их класс выбирается по `WeaponDef.weaponType`/`projectileType`;
- **прочие `CProjectile`** — обломки (`CPieceProjectile`), визуальные и служебные эффекты (`CExpGenSpawner`, дым, искры, вспышки), большая часть которых создаётся CEG или скриптами.

Снаряды делятся на **synced** (участвуют в симуляции и чексумме) и **unsynced** (визуальные эффекты, обновляются параллельно и не входят в чексумму). Все `CWeaponProjectile` — synced; для визуальных эффектов синхронность не нужна.

## Зачем это нужно

Один и тот же выстрел выглядит и ведёт себя по-разному в зависимости от `WeaponDef`:

- `pulse_cannon` из проекта 05 (`weaponType = "LaserCannon"`) создаёт `CLaserProjectile` — быстрый синий болт, летящий по прямой; его длина и цвет задаются `duration`, `thickness`, `rgbColor`.
- `tank_cannon` из проекта 06 (`weaponType = "Cannon"`) создаёт `CExplosiveProjectile` — баллистический снаряд с гравитацией и взрывом; его вид зависит от `size`, `stages`, `rgbColor`, а эффект попадания — от `explosionGenerator`.
- В `rts-starter` танки `aurora_tank`/`ember_tank` стреляют `aurora_cannon`/`ember_cannon` (`LaserCannon`), а в проектах [15-game-hud](../projects/15-game-hud.md) и [18-detection-system](../projects/18-detection-system.md) используются `hud_cannon` и `det_laser` того же типа.

Поменяв `weaponType` или визуальные теги в `WeaponDef`, вы меняете снаряд и его отображение без правки кода юнита или Lua-скриптов.

## Как это работает

```mermaid
flowchart TD
    A["WeaponDef в weapons/*.lua"] --> B["weaponType → projectileType"]
    B --> C["CWeapon::Fire → WeaponProjectileFactory::LoadProjectile"]
    C --> D["Класс снаряда: CExplosiveProjectile / CLaserProjectile / ..."]
    D --> E["CWeaponProjectile: owner, damages, target, ttl, cegID, textures"]
    E --> F["Update каждый кадр: движение, наведение, CEG-шлейф"]
    F --> G["Collision → Explode → CExplosionParams → урон + CEG"]
    G --> H["Delete"]
```

1. **Тип.** `weaponType` в `WeaponDef` определяет `projectileType` (например, `LaserCannon` → `WEAPON_LASER_PROJECTILE`, `Cannon` → `WEAPON_EXPLOSIVE_PROJECTILE`, `MissileLauncher` → `WEAPON_MISSILE_PROJECTILE`). Полная таблица — в [projectile-classes.md](projectile-classes.md).
2. **Создание.** При выстреле `CWeapon::Fire` → `CWeapon::FireImpl` → `WeaponProjectileFactory::LoadProjectile` создаёт нужный класс по `projectileType`. `Spring.SpawnProjectile(weaponDefID, params)` использует тот же фабричный метод.
3. **Инициализация.** `CWeaponProjectile` получает владельца/команду, `damages` (копию `DynDamageArray` оружия владельца или `weaponDef->damages`), цель (`target`/`targetPos`), `ttl`, `cegID` (из `params.cegID` или `cegTag`), текстуры `textures.1..4`, модель (`params.model`, иначе `weaponDef->LoadModel()`). Для hitscan-оружий (`BeamLaser`, `LargeBeamLaser`, `LightningCannon`) снаряд создаётся как визуальный: урон наносит само оружие, а `hitscan=true`, `checkCol=false`.
4. **Симуляция.** Каждый кадр `CProjectileHandler::Update` сначала проверяет коллизии (`CheckCollisions`), затем обновляет synced-снаряды последовательно, а unsynced — параллельно (`for_mt_chunk`). Synced-снаряды зарегистрированы в `QuadField`.
5. **Попадание и удаление.** При столкновении `CWeaponProjectile::Collision` вызывает `Explode`, который формирует `CExplosionParams` и передаёт его в `CGameHelper::Explosion`; после этого (если `noExplode` не оставляет снаряд лететь) вызывается `CProjectile::Collision()` → `Delete()`. Истёкший `ttl` или ручной `Spring.DeleteProjectile` также удаляют снаряд.

### Synced и unsynced

- **Synced projectiles** (`synced=true`): получают ID в `projectiles[true]`, регистрируются в `QuadField`, обновляются в одном потоке, участвуют в чексумме. Это все `CWeaponProjectile` (даже hitscan-визуалы `CBeamLaserProjectile`/`CLightningProjectile` помечены `CF_Synced`, но их `Update` только декоративный, а урон наносит оружие), `CPieceProjectile`, `CFireProjectile`, `CExpGenSpawner`.
- **Unsynced projectiles** (`synced=false`): получают ID в `projectiles[false]`, обновляются в `UpdateProjectilesImpl<false>` через `for_mt_chunk`, не входят в чексумму. Это визуальные эффекты (дым, искры, вспышки, CEG-спавнаблы). Lua `ProjectileCreated`/`ProjectileDestroyed` для unsynced-снарядов отправляются только при `PH_UNSYNCED_PROJECTILE_EVENTS == 1` (по умолчанию `0`).

## Практическая реализация

### 1. Выберите тип снаряда

Определите, что должен делать снаряд, и выберите `weaponType`:

| Задача | `weaponType` | Снаряд |
|---|---|---|
| Быстрый лазерный болт по прямой | `LaserCannon` | `CLaserProjectile` |
| Баллистический снаряд с гравитацией и AoE | `Cannon` | `CExplosiveProjectile` |
| Самонаводящаяся ракета с дымным шлейфом | `MissileLauncher` | `CMissileProjectile` |
| Торпеда (под водой) | `TorpedoLauncher` | `CTorpedoProjectile` |
| Луч с мгновенным уроном | `BeamLaser` | `CBeamLaserProjectile` (визуал) |
| Молния с мгновенным уроном | `LightningCannon` | `CLightningProjectile` (визуал) |

Полный список классов — [projectile-classes.md](projectile-classes.md).

### 2. Настройте визуал в `WeaponDef`

Для `pulse_cannon` (проект 05) добавьте/проверьте визуальные поля:

```lua
-- weapons/pulse_cannon.lua (фрагмент)
return {
    pulse_cannon = {
        name           = "Pulse Cannon",
        weaponType     = "LaserCannon",
        range          = 360,
        reloadTime     = 1.0,
        weaponVelocity = 700,

        duration       = 0.04,             -- визуальная длина болта
        thickness      = 2.0,              -- толщина луча
        coreThickness  = 0.25,             -- доля внутреннего ядра (цвет rgbColor2)
        rgbColor       = { 0.35, 0.75, 1.0 },
        rgbColor2      = { 0.9, 0.98, 1.0 },

        explosionGenerator = "custom:pulse_cannon_hit", -- имя с префиксом custom:
        -- cegTag = "pulse_cannon_trail", -- шлейф каждый кадр; имя БЕЗ префикса
    },
}
```

Для `tank_cannon` (проект 06) тот же принцип, но поля другие: `size`, `stages`, `sizeDecay`, `alphaDecay`, `separation`, `noGap` (для 2D-спрайта `Cannon`), `explosionGenerator` для взрыва и `smokeTrail` для ракет.

### 3. Создайте эффект попадания (CEG) в `effects/`

`explosionGenerator` ссылается на имя **с префиксом** `custom:`; само определение CEG лежит в `effects/<имя>.lua` (подробнее — [damage-explosions.md](damage-explosions.md)). Например, `effects/pulse_cannon_hit.lua`:

```lua
-- effects/pulse_cannon_hit.lua (иллюстративно; поля сверены с GetMemberInfo, в движке не запускалось)
return {
    pulse_cannon_hit = {
        heatcloud = {
            class = "heatcloud",
            count = 1,
            air = true, ground = true, water = true, underwater = true,
            properties = {
                heat = 1, maxheat = 1, heatFalloff = 0.05,
                size = 20, sizeGrowth = 3, sizemod = 0, sizemodmod = 0.5,
                texture = "explo",
            },
        },
        smoke = {
            class = "smoke",
            count = 4,
            air = true, ground = true, water = true, underwater = true,
            properties = { color = 0.6, size = 8, startSize = 1, sizeExpansion = 0.3, ageSpeed = 0.02 },
        },
        groundflash = {
            ttl = 8, circleAlpha = 0.3, circleGrowth = 0.5,
            flashAlpha = 0.6, flashSize = 60, color = { 0.4, 0.8, 1.0 },
        },
    },
}
```

### 4. Проверьте в игре

1. Запустите игру с проектом 05 (или своей турелью `gun_turret` с `pulse_cannon`) и спавньте мишень (`/spawntarget` в проекте 05).
2. Включите наблюдение за снарядами из synced-гаджета:

```lua
-- LuaRules/Gadgets/projectile_check.lua (иллюстративно)
local function findWeaponDef(name)
    for id, wd in pairs(WeaponDefs) do
        if wd.name == name then return id end
    end
end

function gadget:Initialize()
    local id = findWeaponDef("pulse_cannon")
    if id then Script.SetWatchProjectile(id, true) end
end

function gadget:ProjectileCreated(proID, proOwnerID, weaponDefID)
    local x, y, z = Spring.GetProjectilePosition(proID)
    local vx, vy, vz, speed = Spring.GetProjectileVelocity(proID)
    Spring.Echo(string.format("[projectile_check] id=%d owner=%d def=%s pos=(%.0f,%.0f,%.0f) speed=%.0f",
        proID, proOwnerID, tostring(weaponDefID), x or 0, y or 0, z or 0, speed or 0))
end
```

3. Ожидаемый результат: при каждом выстреле в логе появляется строка `projectile_check`; болт летит в сторону мишени, при попадании срабатывает `pulse_cannon_hit` (вспышка, дым, наземная вспышка), здоровье мишени падает. В `infolog.txt` нет ошибок Lua и сообщений о неизвестных тегах `WeaponDef`.
4. Проверить тип снаряда вручную можно через `Spring.GetProjectileType(proID)` (два boolean: `weapon`, `piece`) и `Spring.GetProjectileDefID(proID)` (WeaponDefID).

## Пример кода

Пример разделён на три части: описание оружия, его эффект попадания и гаджет проверки.

### Часть 1. `WeaponDef` — `weapons/pulse_cannon.lua`

```lua
-- weapons/pulse_cannon.lua (база — проект 05-first-weapon-unit; добавлены визуальные поля и CEG)
return {
    pulse_cannon = {
        name           = "Pulse Cannon",
        weaponType     = "LaserCannon",      -- → CLaserProjectile

        range          = 360,
        reloadTime     = 1.0,
        weaponVelocity = 700,                -- элмо/с
        duration       = 0.04,               -- визуальная длина болта

        damage         = { default = 30 },
        areaOfEffect   = 0,

        turret         = true,
        tolerance      = 5000,
        targetMoveError = 0.1,
        avoidFeature   = false,

        thickness      = 2.0,
        coreThickness  = 0.25,
        rgbColor       = { 0.35, 0.75, 1.0 },
        rgbColor2      = { 0.9, 0.98, 1.0 },
        explosionGenerator = "custom:pulse_cannon_hit",
    },
}
```

`weaponType = "LaserCannon"` выбирает класс `CLaserProjectile` и подключает лазерные визуальные теги (`duration`, `thickness`, `coreThickness`, `rgbColor2`). `explosionGenerator` задаёт CEG, который проиграется при попадании: префикс `custom:` обязателен.

### Часть 2. CEG — `effects/pulse_cannon_hit.lua`

```lua
-- effects/pulse_cannon_hit.lua (иллюстративно)
return {
    pulse_cannon_hit = {
        heatcloud = {
            class = "heatcloud",
            count = 1,
            air = true, ground = true, water = true, underwater = true,
            properties = {
                heat = 1, maxheat = 1, heatFalloff = 0.05,
                size = 20, sizeGrowth = 3, sizemod = 0, sizemodmod = 0.5,
                texture = "explo",
            },
        },
        smoke = {
            class = "smoke",
            count = 4,
            air = true, ground = true, water = true, underwater = true,
            properties = { color = 0.6, size = 8, startSize = 1, sizeExpansion = 0.3, ageSpeed = 0.02 },
        },
        groundflash = {
            ttl = 8, circleAlpha = 0.3, circleGrowth = 0.5,
            flashAlpha = 0.6, flashSize = 60, color = { 0.4, 0.8, 1.0 },
        },
    },
}
```

Имя таблицы (`pulse_cannon_hit`) совпадает с частью после `custom:` в `explosionGenerator`. Флаги `air/ground/water/underwater` определяют, на каких поверхностях/высотах сработает эффект; `groundflash` создаёт наземную вспышку при взрыве на земле. Формат CEG подробно разобран в [damage-explosions.md](damage-explosions.md).

### Часть 3. Проверка — `LuaRules/Gadgets/projectile_check.lua`

```lua
-- LuaRules/Gadgets/projectile_check.lua (synced; иллюстративно)
local WEAPON_NAME = "pulse_cannon"

function gadget:Initialize()
    for id, wd in pairs(WeaponDefs) do
        if wd.name == WEAPON_NAME then
            Script.SetWatchProjectile(id, true)
        end
    end
end

function gadget:ProjectileCreated(proID, proOwnerID, weaponDefID)
    local x, y, z = Spring.GetProjectilePosition(proID)
    local _, _, _, speed = Spring.GetProjectileVelocity(proID)
    local isWeapon, isPiece = Spring.GetProjectileType(proID)
    Spring.Echo(string.format("[projectile_check] id=%d def=%s weapon=%s pos=(%.0f,%.0f,%.0f) speed=%.0f",
        proID, tostring(weaponDefID), tostring(isWeapon), x or 0, y or 0, z or 0, speed or 0))
end
```

Гаджет включает watch для `pulse_cannon` и печатает параметры каждого созданного снаряда. `ProjectileCreated` приходит только для synced-снарядов и только при включённом watch (`Script.SetWatchProjectile(id, true)` или `Script.SetWatchWeapon(id, true)`).

## Описание параметров

Теги `WeaponDef`, влияющие на снаряд и визуал (значения по умолчанию — из `WeaponDef.cpp`):

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `weaponType` | string | `"Cannon"` | Выбирает класс снаряда и поведение | `weaponType = "LaserCannon"` |
| `weaponVelocity` | number | `0` (мин. `0.01`) | Скорость снаряда, элмо/с (внутр. `projectilespeed`) | `weaponVelocity = 700` |
| `flighttime` | number | `0` | Время жизни/топливо, сек | `flighttime = 10` |
| `duration` | number | `0.05` | Визуальная длина болта `LaserCannon` (доля от `speed*GAME_SPEED`); для `Flame` берётся из `flameGfxTime` | `duration = 0.04` |
| `thickness` | number | `2.0` | Толщина луча `LaserCannon`/`BeamLaser`/`LightningCannon` | `thickness = 2.0` |
| `coreThickness` | number | `0.25` | Толщина внутреннего ядра (цвет `rgbColor2`) | `coreThickness = 0.25` |
| `hardstop` | bool | `false` | `LaserCannon`: останавливать болт на максимальной дальности | `hardstop = true` |
| `falloffRate` | number | `0.5` | Скорость затухания болта без `hardstop` (доля за кадр, не менее 0.2) | `falloffRate = 0.5` |
| `model` | string | `""` | 3D-модель снаряда из `objects3d/`; при наличии заменяет 2D-спрайт | `model = "missile.s3o"` |
| `size` | number | вычисляется из урона/радиуса; у `EmgCannon` `3` | Размер 2D-спрайта | `size = 3` |
| `rgbColor` | float3 | `{1, 0.5, 0}` | Цвет спрайта без модели | `rgbColor = {0.35, 0.75, 1.0}` |
| `rgbColor2` | float3 | `{1, 1, 1}` | Цвет внутреннего ядра (`BeamLaser`, `LaserCannon`) | `rgbColor2 = {0.9, 0.98, 1.0}` |
| `intensity` | number | `0.9` (у `Cannon` `0.2`) | Прозрачность спрайта (меньше — плотнее; `0` — невидим) | `intensity = 0.4` |
| `textures.1` (`texture1`) | string | `""` | Основная текстура спрайта/луча; по умолчанию берётся атласная для типа | `texture1 = "laser"` |
| `textures.2` (`texture2`) | string | `""` | Концы луча (Laser/Beam) или дымный шлейф (Missile/Starburst) | `texture2 = "smoketrail"` |
| `textures.3` (`texture3`) | string | `""` | Вспышка `BeamLaser` / выхлоп `largeBeamLaser` / выхлоп `Starburst` | `texture3 = "beamlaserflare"` |
| `textures.4` (`texture4`) | string | `""` | Вспышка `largeBeamLaser` | `texture4 = "largeflare"` |
| `cegTag` | string | `""` | CEG-шлейф каждый кадр; имя **без** префикса (`custom:` добавит движок) | `cegTag = "pulse_cannon_trail"` |
| `explosionGenerator` | string | `""` | CEG при попадании; имя **с** префиксом (`custom:...`) | `explosionGenerator = "custom:pulse_cannon_hit"` |
| `bounceExplosionGenerator` | string | `""` | CEG при отскоке; имя **с** префиксом | `bounceExplosionGenerator = "custom:bounce_hit"` |
| `smokeTrail` | bool | `false` | Дымный шлейф ракеты (`MissileLauncher`) | `smokeTrail = true` |
| `smokePeriod` | int | `1` | Кадров между вершинами шлейфа | `smokePeriod = 1` |
| `smokeTime` | int | `2 * GAME_SPEED` | Время жизни дыма, кадры | `smokeTime = 60` |
| `smokeSize` | number | `7.0` | Размер дыма | `smokeSize = 7` |
| `smokeColor` | number | `0.65` | Яркость дыма | `smokeColor = 0.65` |
| `areaOfEffect` | number | `8.0` | Диаметр области урона; внутри масштабируется в радиус и влияет на размер взрыва | `areaOfEffect = 16` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `explosionGenerator` не даёт эффекта | Указано имя без `custom:` — движок создаёт стандартный генератор, а не ваш CEG | Писать `explosionGenerator = "custom:my_effect"` |
| `cegTag` не работает / создаёт не тот эффект | Указан с префиксом `custom:`; движок сам добавляет `custom:` | Писать `cegTag = "my_trail"` без префикса |
| Снаряд невидим | `model` не найден или `intensity = 0` / текстура отсутствует | Проверить `objects3d/`, `texture1`, `intensity`; смотреть лог загрузки модели |
| Снаряд другого класса, чем ожидалось | Неверный `weaponType` | Сверить таблицу классов в [projectile-classes.md](projectile-classes.md) |
| `duration` не растягивает болт | Для `Cannon`/`MissileLauncher` тег не имеет эффекта; он для `LaserCannon` | Использовать `size`/`stages` для `Cannon` или `duration` с `LaserCannon` |
| `ProjectileCreated` не вызывается | Не включён watch (`Script.SetWatchProjectile(id, true)`) или снаряд unsynced | Включить watch для нужного `WeaponDefID`; помнить, что событие только для synced `weapon`/`piece` |
| `Spring.SpawnProjectile` вернул `4294967295` | У `WeaponDef` тип без `projectileType` (`Shield`, `Rifle`, `Melee`, `NoWeapon`) | Использовать тип с projectile-классом; см. [custom-projectiles.md](custom-projectiles.md) |
| Урон hitscan-оружия не зависит от снаряда | У `BeamLaser`/`LightningCannon` урон наносит оружие, а снаряд только визуальный | Настраивать урон через `WeaponDef.damage`, а не скорость снаряда |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Иерархия классов.**

    ```mermaid
    classDiagram
        CWorldObject <|-- CExpGenSpawnable
        CExpGenSpawnable <|-- CProjectile
        CExpGenSpawnable <|-- CGroundFlash
        CProjectile <|-- CWeaponProjectile
        CProjectile <|-- CPieceProjectile
        CProjectile <|-- CFireProjectile
        CProjectile <|-- CExpGenSpawner
        CProjectile <|-- CSimpleParticleSystem
        CWeaponProjectile <|-- CExplosiveProjectile
        CWeaponProjectile <|-- CLaserProjectile
        CWeaponProjectile <|-- CBeamLaserProjectile
        CWeaponProjectile <|-- CMissileProjectile
        CWeaponProjectile <|-- CTorpedoProjectile
        CWeaponProjectile <|-- CStarburstProjectile
        CWeaponProjectile <|-- CEmgProjectile
        CWeaponProjectile <|-- CFlameProjectile
        CWeaponProjectile <|-- CFireBallProjectile
        CWeaponProjectile <|-- CLightningProjectile
        CWeaponProjectile <|-- CLargeBeamLaserProjectile
    ```

    - `CExpGenSpawnable` (`rts/Sim/Projectiles/ExpGenSpawnable.h`) — общий предок для `CProjectile` и `CGroundFlash`: хранит `pos`, `speed` (float4: xyz + w), `rotParams`, `animParams1..4`, `useAirLos`, `alwaysVisible`; выделяется из `projMemPool`. Для CEG-спавна зарегистрировано 13 классов-спавнаблов (`InitSpawnables`).
    - `CProjectile` (`Projectile.h#L26`) — базовый снаряд: `pos`, `speed`, `dir`, `mygravity`, `myrange`, `synced`, `weapon`, `piece`, `hitscan`, `checkCol`, `ignoreWater`, `deleteMe`, `luaMoveCtrl`, `luaDraw`, `cegID`, `ownerID`/`teamID`/`allyteamID`, `projectileType`, `collisionFlags`, `castShadow`, `drawRadius`, `validTextures[0..4]`. Флаги `weapon`/`piece` различают боевые снаряды и отстреливаемые детали; для них `ProjectileHandler` не делает авто-коллизии земли/юнитов, если `hitscan`/`checkCol=false`.
    - `CWeaponProjectile` (`WeaponProjectiles/WeaponProjectile.h`) — снаряд оружия: `weaponDef`, `damages` (`DynDamageArray`, ref-counted), `target`, `targetPos`, `startPos`, `ttl`, `weaponNum`, `targeted`, `bounced`, `bounceParams`. Всегда `synced=true` (`CF_Synced`).
    - `CGroundFlash` — наземные вспышки (CEG/сейсмика), не `CProjectile`, но `CExpGenSpawnable` в `projMemPool`.

    **Ключевые исходники:**

    - `rts/Sim/Projectiles/Projectile.h/.cpp` — база `CProjectile`.
    - `rts/Sim/Projectiles/ProjectileHandler.h/.cpp` — реестр, обновление, коллизии (`CheckCollisions` → `CheckUnitFeatureCollisions` → `CheckShieldCollisions`/`CheckUnitCollisions`/`CheckFeatureCollisions`, `CheckGroundCollisions`).
    - `rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileFactory.cpp` — создание по `WeaponDef::projectileType` ([`#L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileFactory.cpp#L19)).
    - `rts/Sim/Projectiles/ExplosionGenerator.cpp` — CEG и стандартные взрывы.
    - `rts/Sim/Projectiles/ProjectileParams.h` — параметры создания.
    - `rts/Game/GameHelper.cpp` — `CGameHelper::Explosion` (`#L251`).
    - `rts/Lua/LuaSyncedCtrl.cpp` — `Spring.SpawnProjectile` (`#L7521`), `Spring.SpawnExplosion` (`#L7698`), `Spring.SpawnCEG` (`#L7773`).

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileFactory.cpp#L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileFactory.cpp#L19) — выбор класса по `projectileType`.
    - Статус: `VERIFIED_SOURCE`; примеры `pulse_cannon` и `tank_cannon` согласованы с проектами [05-first-weapon-unit](../projects/05-first-weapon-unit.md) и [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md), `hud_cannon`/`det_laser` — с [15-game-hud](../projects/15-game-hud.md) и [18-detection-system](../projects/18-detection-system.md). Примеры CEG и gadget-проверки иллюстративны и не запускались в движке.

## Карта раздела

| Тема | Страница |
|---|---|
| Классы снарядов и их поведение | [projectile-classes.md](projectile-classes.md) |
| Создание, обновление, коллизии, удаление | [lifecycle.md](lifecycle.md) |
| Урон взрыва, `CExplosionParams`, CEG | [damage-explosions.md](damage-explosions.md) |
| Перехват и щиты со стороны снаряда | [interceptors.md](interceptors.md) |
| Lua: `SpawnProjectile`, `SpawnExplosion`, `SpawnCEG`, гаджеты | [custom-projectiles.md](custom-projectiles.md) |
| Визуал: `cegTag`, текстуры, шлейфы, анимация | [visuals.md](visuals.md) |

## Связанные материалы

- [Оружие: как добавить пушку юниту](../weapons/index.md) · [Как составить WeaponDef](../weapons/weapon-definition-guide.md) · [Типы оружия](../weapons/weapon-types.md)
- [Урон и броня](../weapons/damage-and-armor.md) · [Перехватчики и щиты](../weapons/interceptors-and-shields.md)
- [Справочник WeaponDefs](../definitions/weapondefs/reference.md) · [Lua API](../lua-api/api-index/index.md)
- Проекты: [05-first-weapon-unit](../projects/05-first-weapon-unit.md), [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md), [15-game-hud](../projects/15-game-hud.md), [18-detection-system](../projects/18-detection-system.md)

## Следующий шаг

Создайте объект окружения — камень, дерево или обломок — в разделе [Features](../features/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Оружие](../weapons/index.md){ .md-button }

[Далее: Features →](../features/index.md){ .md-button .md-button--primary .lesson-next }

</div>
