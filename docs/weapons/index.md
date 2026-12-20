# Оружие: как добавить пушку юниту

Здесь важнее всего различить два файла: определение игрового оружия описывает его свойства, а определение юнита указывает, что именно он использует. Отсутствие связи между файлами не исправляется изменением чисел в определении.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`WeaponDef.h/.cpp`, `WeaponDefHandler.cpp`, `WeaponLoader.cpp`, `Weapon.h/.cpp`). Сгенерированный перечень 182 тегов — в [`../definitions/weapondefs/reference.md`](../definitions/weapondefs/reference.md) и `inventory/weapondefs.json` (данные `--list-def-tags` рантайма `2026.11.11` помечены `VERIFIED_RUNTIME`). Примеры на странице согласованы с проектами [`05-first-weapon-unit`](../projects/05-first-weapon-unit.md), [`06-tank-rotating-turret`](../projects/06-tank-rotating-turret.md) и шаблоном `rts-starter`.

На этой странице вы шаг за шагом опишете оружие в `WeaponDef`, подключите его к юниту в `UnitDef` и проверите выстрел в игре. Попутно разберём, какие слои участвуют в выстреле и какие параметры за что отвечают.

## Что это такое

Оружие в Recoil Engine разделено на три слоя:

| Слой | Что описывает | Где задаётся |
|---|---|---|
| **`WeaponDef`** | Тип оружия, дальность, урон, темп, точность, снаряд и визуал | `weapons/<name>.lua` (или `weapons/*.tdf`, либо таблица `gamedata/weapondefs.lua`) |
| **`CWeapon`** | Экземпляр оружия на конкретном юните: перезарядка, текущая цель, наведение | Создаётся движком при спавне юнита по `UnitDef.weapons` |
| **Снаряд** (`CWeaponProjectile`) | Летящий объект: болт, ракета, торпеда, взрыв и его визуал | Создаётся выстрелом по `WeaponDef.weaponType`; см. [Снаряды](../projectiles/index.md) |

Один юнит может иметь до 32 оружий (`MAX_WEAPONS_PER_UNIT = 32`); в Lua-скриптах и Lua API номера оружий **1-based** (`LUA_WEAPON_BASE_INDEX = 1`). У `WeaponDef` есть 130 полей Lua-прокси и 182 входных тега (`inventory/weapondefs.json`).

## Зачем это нужно

Без `WeaponDef` юнит с `canAttack = true` не сможет стрелять: движку нечего создавать в качестве оружия. В учебных проектах это видно на двух типах:

- статичная турель `gun_turret` из [проекта 05](../projects/05-first-weapon-unit.md) получает `weapons/pulse_cannon.lua` типа `LaserCannon` и стреляет синими импульсами по мишени `target_dummy`;
- танк `tank` из [проекта 06](../projects/06-tank-rotating-turret.md) использует `tank_cannon` типа `Cannon` — баллистический снаряд с гравитацией и областью поражения; в `rts-starter` танки фракций стреляют `aurora_cannon` и `ember_cannon` (тоже `LaserCannon`).

Один и тот же механизм позволяет менять дальность, скорострельность, урон по классам брони, тип снаряда и визуал, не трогая код юнита: достаточно изменить `WeaponDef` или список `weapons` в `UnitDef`.

## Как это работает

Упрощённая цепочка от файлов до выстрела:

```mermaid
flowchart LR
    A["weapons/pulse_cannon.lua"] --> B["WeaponDefs['pulse_cannon']"]
    C["units/gun_turret.lua: weapons = { ... }"] --> D["CUnit при спавне"]
    B --> E["CWeaponLoader::LoadWeapon по weaponType"]
    D --> E
    E --> F["Наведение и UpdateFire"]
    F --> G["WeaponProjectileFactory по projectileType"]
    G --> H["Collision → урон и взрыв"]
```

1. **Загрузка определений.** `gamedata/defs.lua` загружает таблицу `weaponDefs`. Штатный `gamedata/weapondefs.lua` читает `gamedata/weapondefs_pre.lua` (если есть), затем `weapons/*.tdf`, затем `weapons/*.lua` (Lua-файлы перекрывают TDF), затем `gamedata/weapondefs_post.lua`.
2. **Привязка к юниту.** В `UnitDef` перечисляются имена оружий: `weapons = { { name = "pulse_cannon" } }`. Строка `"pulse_cannon"` тоже допустима, если не нужны параметры `UnitDefWeapon`. Поле `turret = true` задаётся **в `WeaponDef`**, а не в `UnitDef.weapons`.
3. **Создание экземпляра.** При спавне юнита `CWeaponLoader` выбирает класс `CWeapon` по `weaponType` (например, `"LaserCannon"` → `CLaserCannon`, `"Cannon"` → `CCannon`) и инициализирует перезарядку, точность, боезапас и дальность.
4. **Выстрел.** В цикле симуляции оружие проверяет цель, при необходимости вызывает скрипт наведения `AimWeapon`, проверяет ресурсы и готовность, списывает стоимость выстрела, вызывает `FireWeapon` и создаёт снаряды. По команде `CMD.ATTACK` или автоматически юнит выбирает цель и стреляет, когда она в секторе и в пределах `range`.

### Важно про загрузку

- Если вы кладёте файл в `weapons/pulse_cannon.lua` (как в проекте 05), его подхватит штатный `gamedata/weapondefs.lua` из basecontent.
- Если игра **переопределяет** `gamedata/weapondefs.lua` собственной таблицей (как `examples/templates/rts-starter/gamedata/weapondefs.lua`), то `weapons/*.lua` автоматически не сканируются: перечислите все `WeaponDef` в этой таблице.
- `gamedata/weapondefs_post.lua` дополнительно обрабатывает встроенные `ud.weapondefs` из `UnitDef` (они получают имена `<unitName>_<weaponName>`), конвертирует устаревшие теги и удаляет их. В новых конфигурациях используйте актуальные имена (`weaponType`, `reloadTime`, `weaponVelocity`, `burst`, `burstRate`, `areaOfEffect`, `damage = { default = ... }`).

## Практическая реализация

### 1. Создайте `weapons/pulse_cannon.lua`

В корне игры создайте каталог `weapons/` и файл `pulse_cannon.lua`. Он должен вернуть таблицу вида `{ [имяОружия] = { ... } }`, как в проекте 05:

```lua
-- weapons/pulse_cannon.lua
return {
    pulse_cannon = {
        name           = "Pulse Cannon", -- отображаемое имя
        weaponType     = "LaserCannon",  -- тип: класс оружия и снаряда

        range          = 360,            -- дальность наведения, элмо
        reloadTime     = 1.0,            -- секунд между выстрелами
        weaponVelocity = 700,            -- скорость болта, элмо/с
        duration       = 0.04,           -- визуальная длина болта

        damage         = { default = 30 }, -- урон по умолчанию
        areaOfEffect   = 0,              -- диаметр области урона

        turret         = true,           -- наводится независимо от корпуса
        tolerance      = 5000,           -- угол для turret = false (16-бит. ед.)
        targetMoveError = 0.1,           -- ошибка по движущейся цели
        avoidFeature   = false,          -- не избегать фич на пути

        rgbColor       = { 0.35, 0.75, 1.0 }, -- цвет болта
    },
}
```

Почему выбраны такие поля:

- `weaponType = "LaserCannon"` — небаллистический лазерный болт; он не падает под гравитацией и подходит для простой турели.
- `turret = true` позволяет наводиться в любую сторону независимо от поворота корпуса; `tolerance` при этом не ограничивает сектор.
- `duration` влияет только на визуальную длину болта и не меняет урон (см. [Визуал снарядов](../projectiles/visuals.md)).
- `damage = { default = 30 }` — обязательная таблица; просто число здесь не подойдёт.

### 2. Подключите оружие к юниту

В `units/gun_turret.lua` (или в вашем `UnitDef`) перечислите оружие в `weapons`:

```lua
-- units/gun_turret.lua (фрагмент)
return {
    gun_turret = {
        name        = "gun_turret",
        objectname  = "gun_turret.s3o",
        script      = "none.lua",
        health      = 500,
        canmove     = false,
        canattack   = true,
        firestate   = 2, -- FIREATWILL (ключи def-файлов нечувствительны к регистру)

        weapons = {
            { name = "pulse_cannon" }, -- имя ключа из weapons/pulse_cannon.lua
        },

        explodeAs      = "noweapon",
        selfDestructAs = "noweapon",
    },
}
```

Для танка с вращающейся башней из проекта 06 оружие привязывается с ограничением сектора:

```lua
weapons = {
    { name = "tank_cannon", maxAngleDif = 360, mainDir = { 0, 0, 1 } },
},
```

`maxAngleDif` (в градусах, полный угол сектора) и `mainDir` — параметры `UnitDefWeapon`, а не `WeaponDef`. `turret = true` по-прежнему указывается в `WeaponDef` (`weapons/tank_cannon.lua`).

### 3. Проверьте в игре

1. Запустите локальный матч с вашим модом (в проекте 05 нужны две команды или Gaia-мишень — см. его гаджет `weapon_demo.lua`).
2. Если используете проект 05, гаджет сам спавнит `gun_turret` и `target_dummy`, отдаёт приказ `Spring.GiveOrderToUnit(turretID, CMD.ATTACK, { targetID }, 0)` и пишет статус в лог.
3. Вручную: включите `/cheat`, создайте турель и вражескую мишень (в проекте 05 — чат-командой `/spawntarget`), затем проверьте состояние оружия:

```lua
-- можно вызвать из synced-гаджета или консоли /luarules
local reload = Spring.GetUnitWeaponState(turretID, 1, "reloadTime")
local range  = Spring.GetUnitWeaponState(turretID, 1, "range")
Spring.Echo("reloadTime=" .. tostring(reload) .. " range=" .. tostring(range))
```

Ожидаемый результат: турель стреляет синими болтами в сторону мишени, здоровье `target_dummy` уменьшается, в `infolog.txt` нет строк об неизвестном типе оружия (`unknown weapon-type`) или ошибок Lua. В Lua-консоли доступно `WeaponDefs` с вашим определением; при запуске с `--list-def-tags` в выводе есть использованные вами теги.

## Пример кода

Ниже — тот же пример, разбитый на части и дополненный проверкой через гаджет.

### Часть 1. `WeaponDef` — `weapons/pulse_cannon.lua`

```lua
-- weapons/pulse_cannon.lua (согласовано с проектом 05-first-weapon-unit)
return {
    pulse_cannon = {
        name           = "Pulse Cannon",
        weaponType     = "LaserCannon",

        range          = 360,
        reloadTime     = 1.0,
        weaponVelocity = 700,
        duration       = 0.04,

        damage         = { default = 30 },
        areaOfEffect   = 0,

        turret         = true,
        tolerance      = 5000,
        targetMoveError = 0.1,
        avoidFeature   = false,

        rgbColor       = { 0.35, 0.75, 1.0 },
    },
}
```

Здесь задано всё необходимое для первого выстрела: тип, дальность, темп, скорость, урон и внешний вид. Название таблицы `pulse_cannon` — техническое имя, по которому оружие ищут `UnitDef` и Lua.

### Часть 2. `UnitDef` — подключение к турели

```lua
-- units/gun_turret.lua (фрагмент; полный файл — в проекте 05)
return {
    gun_turret = {
        name        = "gun_turret",
        objectname  = "gun_turret.s3o",
        script      = "none.lua",
        health      = 500,
        canmove     = false,
        canattack   = true,
        firestate   = 2, -- FIREATWILL

        weapons = {
            { name = "pulse_cannon" },
        },

        explodeas      = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

`weapons` связывает юнит с `WeaponDef` по имени. Если имя не совпадёт с ключом таблицы (`"pulse_cannon"`), движок не найдёт определение и оружие не появится.

### Часть 3. Проверка из synced-гаджета

```lua
-- LuaRules/Gadgets/weapon_check.lua (иллюстративно; в проекте 05 эту роль выполняет weapon_demo.lua)
local LOG = "[weapon_check]"
local turretID, targetID

function gadget:GameStart()
    local team, enemyTeam
    local gaia = Spring.GetGaiaTeamID()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia then
            if not team then
                team = teamID
            elseif not enemyTeam then
                enemyTeam = teamID
                break
            end
        end
    end
    if not team or not enemyTeam then
        Spring.Echo(LOG, "нужны две не-Gaia команды или Gaia-мишень")
        return
    end

    local x, _, z = Spring.GetTeamStartPosition(team)
    x, z = (x or Game.mapSizeX * 0.5) - 96, z or Game.mapSizeZ * 0.5
    local ex, ez = (x or 0) + 220, z

    turretID = Spring.CreateUnit("gun_turret", x, Spring.GetGroundHeight(x, z), z, 0, team, false, true)
    targetID = Spring.CreateUnit("target_dummy", ex, Spring.GetGroundHeight(ex, ez), ez, 0, enemyTeam, false, true)
    if turretID and targetID then
        Spring.GiveOrderToUnit(turretID, CMD.ATTACK, { targetID }, 0)
    end
end

function gadget:GameFrame(frame)
    if frame % 150 ~= 0 or not turretID or not targetID then return end
    local range = Spring.GetUnitWeaponState(turretID, 1, "range")
    local th, thMax = Spring.GetUnitHealth(targetID)
    Spring.Echo(string.format("%s range=%.0f targetHP=%.0f/%.0f", LOG, range or -1, th or 0, thMax or 0))
end
```

Гаджет создаёт турель и мишень на разных командах, отдаёт приказ атаки и раз в 5 секунд печатает дальность и здоровье мишени. Так вы убедитесь, что оружие загрузилось и реально наносит урон.

## Описание параметров

Ключевые теги `WeaponDef` (полный список — в [справочнике](../definitions/weapondefs/reference.md)):

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `weaponType` | string | `"Cannon"` | Тип: выбирает класс `CWeapon`, тип снаряда и поведение | `weaponType = "LaserCannon"` |
| `name` | string | `"Weapon"` | Отображаемое имя (`description` в C++) | `name = "Pulse Cannon"` |
| `range` | number | `10` | Максимальная дальность наведения, элмо | `range = 360` |
| `weaponVelocity` | number | `0` (мин. `0.01`) | Максимальная скорость снаряда, элмо/с (внутр. `projectilespeed`) | `weaponVelocity = 700` |
| `reloadTime` | number | `1` | Секунд между началами очередей | `reloadTime = 1.0` |
| `burst` | int | `1` | Выстрелов в очереди | `burst = 3` |
| `burstRate` | number | `0.1` | Секунд между выстрелами очереди | `burstRate = 0.15` |
| `windup` | number | `0` | Задержка перед первым выстрелом очереди, сек | `windup = 0.3` |
| `projectiles` | int | `1` | Снарядов за один выстрел | `projectiles = 2` |
| `damage` | table | `{ default = 1 }` | Урон по классам брони; обязательна таблица с ключом `default` | `damage = { default = 30, heavy = 45 }` |
| `areaOfEffect` | number | `8` | Диаметр области урона в `WeaponDef`, элмо (внутри умножается на 0.5) | `areaOfEffect = 16` |
| `turret` | bool | `false` | Наводится ли оружие независимо от корпуса | `turret = true` |
| `tolerance` | number | `3000` | Угол наведения для `turret = false` (16-битные единицы, 65536 = 2π) | `tolerance = 5000` |
| `accuracy` | number | `0` | Неточность очереди (16-битные единицы) | `accuracy = 80` |
| `sprayAngle` | number | `0` | Неточность отдельных снарядов (16-битные единицы) | `sprayAngle = 60` |
| `soundStart` | string | `""` | Звук выстрела | `soundStart = "pulse_cannon_fire"` |
| `customParams` | table | `{}` | Произвольные строковые пары для гаджетов | `customParams = { role = "turret" }` |

Дополнительные соглашения:

- `accuracy`, `sprayAngle`, `movingAccuracy` задают **неточность**, а не точность; углы переводятся через `sin(x * π / 0xafff)`. Подробнее — [Перезарядка, бурсты и точность](reload-burst-accuracy.md).
- Если `turret = false` и тип не `StarburstLauncher`, оружие стреляет только вперёд/в конус `tolerance` (`maxAngle`); при `turret = true` сектор задаётся `maxAngleDif`/`mainDir` в таблице оружия юнита.
- `manualfire = true` (`commandfire`) отключает автонаведение и требует ручного выстрела; юниту нужно `canManualFire` (или `canDGun`).
- Скриптовые call-in'ы (`AimWeapon`, `FireWeapon`, `EndBurst`, `Shot`, `QueryWeapon`, `AimFromWeapon`, `BlockShot`, `TargetWeight`, `AimShield`) описаны в [Скриптовая логика оружия](custom-logic.md) и [Анимации: события и call-in'ы](../animations/events-callins.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| В логе `unknown weapon-type` или юнит не стреляет, как будто оружия нет | Опечатка в `weaponType`; регистр важен (`"Cannon"`, `"LaserCannon"`, `"BeamLaser"` и т. д.) | Сверить с [типами оружия](weapon-types.md); при ошибке движок создаёт `CNoWeapon` |
| Юнит с `canattack = true` не стреляет | В `UnitDef` нет списка `weapons` или имя не совпадает с ключом `WeaponDef` | Проверить `weapons = { { name = "pulse_cannon" } }` и ключ в `weapons/pulse_cannon.lua` |
| `damage = 50` не работает / урон странный | `damage` должен быть таблицей, а не числом | Использовать `damage = { default = 50 }` |
| `heavy = 100` в `damage` не меняет урон по тяжёлым юнитам | В `armor.txt`/`ArmorDefs` нет класса `heavy` (или это имя юнита в нижнем регистре) | Пара с неизвестным именем молча пропускается; проверить классы брони в [Урон, броня, AoE](damage-and-armor.md) |
| Турель не стреляет, хотя цель рядом | `turret = false` ограничивает сектор `tolerance`; или цель вне `range`; или нет линии огня (`avoid*`) | Проверить `turret`, `tolerance`, `range`, `avoidFriendly`/`avoidFeature`/`avoidGround` и `fireState` юнита |
| `manualfire = true`, но нет ручного выстрела | У юнита нет `canManualFire`/`canDGun` или не отдан `CMD.MANUALFIRE` | Включить `canManualFire` в `UnitDef` или убрать `manualfire` |
| В логе предупреждения о тегах `WeaponDef` | Устаревшие ключи (`color1`, `isShield`, `cylinderTargetting` и т. п.) | Использовать `rgbColor`, `weaponType = "Shield"`, `cylinderTargeting`; см. [Как составить WeaponDef](weapon-definition-guide.md) |
| `--list-def-tags` или Lua не видят новое оружие | Игра переопределяет `gamedata/weapondefs.lua` и не загружает `weapons/*.lua` | Перенести определение в `gamedata/weapondefs.lua` игры или вернуть загрузку `weapons/*.lua` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Загрузка определений.** `gamedata/defs.lua` загружает `weaponDefs` ([`defs.lua#L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs.lua#L41)). `gamedata/weapondefs.lua` читает:

    1. `gamedata/weapondefs_pre.lua` (если есть);
    2. `weapons/*.tdf` — TDF-секции `[weaponName] { ... }`;
    3. `weapons/*.lua` — возвращают `{ [weaponName] = weaponDef }` и перекрывают TDF;
    4. `gamedata/weapondefs_post.lua` — обрабатывает встроенные `ud.weapondefs` (имена `<unitName>_<wdName>`), legacy-теги и `BackwardCompability`: определяет `weaponType` по старым `rendertype`/`dropped`/`vlaunch`/`beamlaser`, переименовывает `LightingCannon` → `LightningCannon`, преобразует reload/burst для старых бомб, удаляет legacy-ключи.

    `CWeaponDefHandler::Init` ([`WeaponDefHandler.cpp#L21`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDefHandler.cpp#L21)) создаёт `WeaponDef` для каждого ключа и заполняет `weaponDefIDs`. `WeaponDef::WeaponDef(const LuaTable&, name, id)` создаёт описание из `WeaponDefs[name]` ([`WeaponDef.cpp#L317`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L317)). `NOWEAPON` (имя `noweapon`, регистронезависимо) помечается `isNulled = true` и даёт `CNoWeapon` ([`WeaponDef.cpp#L569`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L569)). После загрузки неизвестные теги репортятся `WeaponDefs.ReportUnknownTags` (см. `DefinitionTag.cpp`).

    **Классы `CWeapon`.** `CCannon`, `CLaserCannon`, `CBeamLaser`, `CMissileLauncher`, `CTorpedoLauncher`, `CStarburstLauncher`, `CBombDropper`, `CFlameThrower`, `CLightningCannon`, `CMeleeWeapon`, `CDGunWeapon`, `CEmgCannon`, `CRifle`, `CPlasmaRepulser`, `CNoWeapon`. Экземпляр создаётся `CWeaponLoader::LoadWeapons`/`InitWeapon` ([`WeaponLoader.cpp#L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L52)).

    **Жизненный цикл `CWeapon`.** `CWeapon::Init` ([`Weapon.cpp#L1248`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1248)) находит piece'ы `QueryWeapon`/`AimFromWeapon`, вызывает `UpdateWeaponVectors`, регистрирует перехватчик в `interceptHandler`, при `stockpile` — `AddStockpileWeapon`, при `isShield` — назначает `owner->shieldWeapon` (выбирается самый большой радиус).

    Каждый кадр `CUnitHandler::UpdateUnitWeapons` → `CUnit::UpdateWeapons` → `CWeapon::Update`:

    1. Если нет цели и нет `salvoLeft`/`stockpile` — выход.
    2. `fastAutoRetargeting` — немедленный ретаргет при смерти цели; `UpdateInterceptTarget` для перехватчиков; обновление `currentTargetPos` (с упреждением); `UpdateStockpile`; `UpdateAim` (скрипт `AimWeapon`, если пора); `UpdateFire` (проверка `CanFire`, `TryTarget`, ресурсов, `BlockShot`, списание ресурсов, установка `reloadStatus`, `salvoLeft`, `salvoWindup`, `FireWeapon`); `UpdateSalvo` (выстрелы внутри очереди, `Shot`, `Fire`, `EndBurst`).
    3. Раз в `UNIT_SLOWUPDATE_RATE` (15 кадров) `CWeapon::SlowUpdate` обновляет ошибку наведения, векторы, вызывает `HoldIfTargetInvalid`, копирует цель `slavedTo` или владельца, ищет новую цель (`AutoTarget`) или обновляет перехват; `predictSpeedMod` зависит от опыта (`Weapon.cpp#L793-L827`).

    **Точность.** `accuracy`/`sprayAngle` преобразуются через `sin(x * π / 0xafff)` ([`WeaponDef.cpp#L129`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L129)). `range` — максимальная дистанция наведения (элмо); `GetRange2D(boost, ydiff)`/`GetShapedWeaponRange` учитывают `heightmod`, `cylinderTargeting`, `targetBorder`.

??? info "Источники и проверка достоверности"
    - Статус страницы: `VERIFIED_SOURCE` по исходникам Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
    - [`cont/base/springcontent/gamedata/defs.lua#L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs.lua#L41) — загрузка `weaponDefs`.
    - [`rts/Sim/Weapons/WeaponDef.cpp#L317`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L317) — конструктор `WeaponDef`; [`WeaponDef.cpp#L129`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L129) — `AccuracyToSin`; [`WeaponDef.cpp#L569`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L569) — `NOWEAPON` и `isNulled`.
    - [`rts/Sim/Weapons/WeaponDefHandler.cpp#L21`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDefHandler.cpp#L21) — `CWeaponDefHandler::Init`.
    - [`rts/Sim/Weapons/WeaponLoader.cpp#L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L52) — `CWeaponLoader::InitWeapon`.
    - [`rts/Sim/Weapons/Weapon.cpp#L1248`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1248) — `CWeapon::Init`.
    - Учебные проекты: [05-first-weapon-unit](../projects/05-first-weapon-unit.md), [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md), [15-game-hud](../projects/15-game-hud.md), [18-detection-system](../projects/18-detection-system.md).
    - Перечень тегов: [Справочник WeaponDefs](../definitions/weapondefs/reference.md), `inventory/weapondefs.json`.
    - Пример `weapons/pulse_cannon.lua` и `units/gun_turret.lua` согласован с проектом [05-first-weapon-unit](../projects/05-first-weapon-unit.md); gadget-проверка иллюстративна и не запускалась в движке.

## Карта раздела

| Тема | Страница |
|---|---|
| Реальные типы оружия, классы, снаряды | [weapon-types.md](weapon-types.md) |
| Выбор цели, наведение, `AimWeapon`, упреждение | [targeting-and-aiming.md](targeting-and-aiming.md) |
| Урон, броня, AoE, динамический урон, паралич | [damage-and-armor.md](damage-and-armor.md) |
| Перезарядка, очереди/бурст, точность, stockpile | [reload-burst-accuracy.md](reload-burst-accuracy.md) |
| Перехватчики и щиты | [interceptors-and-shields.md](interceptors-and-shields.md) |
| Скриптовая и Lua-логика оружия | [custom-logic.md](custom-logic.md) |
| Как составить `WeaponDef` | [weapon-definition-guide.md](weapon-definition-guide.md) |
| Примеры конфигураций | [examples.md](examples.md) |

## Связанные материалы

- [Снаряды и их визуал](../projectiles/index.md) — что происходит после выстрела.
- [Юниты](../units/index.md) — `weapons`, `canAttack`, `canManualFire`, команды атаки.
- [Анимации оружия и call-in'ы](../animations/events-callins.md) — `AimWeapon`, `FireWeapon`, `QueryWeapon`.
- [Определения WeaponDef](../definitions/weapondefs/index.md) и [сгенерированный справочник](../definitions/weapondefs/reference.md).
- Проекты: [05-first-weapon-unit](../projects/05-first-weapon-unit.md), [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md).

## Следующий шаг

Научитесь управлять тем, что происходит после выстрела, — переходите к разделу [Снаряды](../projectiles/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Юниты](../units/index.md){ .md-button }

[Далее: Снаряды →](../projectiles/index.md){ .md-button .md-button--primary .lesson-next }

</div>
