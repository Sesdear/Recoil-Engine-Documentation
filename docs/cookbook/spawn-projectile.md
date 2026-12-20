# Создать снаряд через Lua API

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Spring.SpawnProjectile`, `ProjectileParams`, `DeleteProjectile`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Запустить снаряд из synced-кода без участия `Weapon` (скриптовая способность, ловушка, эффект, нестандартная баллистика).

## Контекст

- `Spring.SpawnProjectile(weaponDefID, params)` и `Spring.DeleteProjectile(projectileID)` находятся в `LuaSyncedCtrl` — только **synced** `LuaRules`/`LuaGaia` ([`LuaSyncedCtrl.cpp#L7514`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7514)).
- Снаряд использует `WeaponDef` для урона/визуала/типа; `weaponDefID` должен существовать в `WeaponDefs`. Класс поведения определяется `WeaponDef::projectileType` (например, `LaserCannon` → `CLaserProjectile`).
- Параметры `ProjectileParams` разбираются из Lua-таблицы (`ParseProjectileParams`), ключи чувствительны к регистру ([`LuaSyncedCtrl.cpp#L458`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L458)).
- Единицы `speed` и `gravity` — **элмо за кадр** и **элмо/кадр²** (движок прибавляет `speed` к позиции каждый кадр), а не элмо/с. `ttl` — в кадрах. `cegtag` требует полного имени с префиксом `custom:`, без него будет создан стандартный генератор.

## Минимальный пример

```lua
-- LuaRules/Gadgets/spawn_projectile_example.lua
function gadget:GetInfo()
    return {
        name    = "Spawn Projectile Example",
        desc    = "Запускает снаряд pulse_cannon из позиции юнита в точку",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local WEAPON_DEF_NAME = "pulse_cannon"

local function FindWeaponDefID(name)
    for weaponDefID, wd in pairs(WeaponDefs) do
        if wd.name == name then
            return weaponDefID
        end
    end
    return nil
end

function gadget:Initialize()
    gadgetHandler:AddChatAction("launch", function(cmd, line, words, playerID)
        local ownerID = tonumber(words[1])
        local targetX = tonumber(words[2])
        local targetY = tonumber(words[3])
        local targetZ = tonumber(words[4])
        if not (ownerID and targetX and targetY and targetZ) then
            Spring.Echo("[launch] usage: /luarules launch <unitID> <x> <y> <z>")
            return true
        end

        local weaponDefID = FindWeaponDefID(WEAPON_DEF_NAME)
        if not weaponDefID then
            Spring.Echo("[launch] weapon def not found:", WEAPON_DEF_NAME)
            return true
        end

        -- старт из середины юнита (midPos = true)
        local px, py, pz = Spring.GetUnitPosition(ownerID, true)
        if not px then
            Spring.Echo("[launch] invalid unitID", ownerID)
            return true
        end

        local dx, dy, dz = targetX - px, targetY - py, targetZ - pz
        local len = math.sqrt(dx * dx + dy * dy + dz * dz)
        if len < 0.001 then
            Spring.Echo("[launch] target equals source")
            return true
        end
        dx, dy, dz = dx / len, dy / len, dz / len
        local speed = 20 -- элмо за кадр (600 элмо/с при 30 Гц)

        local teamID = Spring.GetUnitTeam(ownerID)
        local proID = Spring.SpawnProjectile(weaponDefID, {
            pos        = { px, py, pz },
            ["end"]    = { targetX, targetY, targetZ },
            speed      = { dx * speed, dy * speed, dz * speed },
            owner      = ownerID,
            team       = teamID,
            gravity    = 0,
            tracking   = 0,
            maxRange   = 1000,
            startAlpha = 1.0,
            endAlpha   = 0.0,
        })

        Spring.Echo("[launch] spawned projectile", tostring(proID), "from unit", ownerID)
        return true
    end, " <unitID> <x> <y> <z>: запустить снаряд")
end
```

Команда `/luarules launch <unitID> <x> <y> <z>` находит `WeaponDef` `pulse_cannon` (из [урока 03](../tutorials/03-first-weapon.md)), берёт середину юнита, вычисляет единичный вектор к цели и создаёт снаряд со скоростью 20 элмо/кадр, без гравитации и наведения. `Spring.Echo` выводит ID созданного снаряда или `nil` при ошибке.

## Проверка результата

1. Запустите матч с гаджетом и юнитом/оружием `pulse_cannon`; узнайте `unitID` и координаты цели (координаты можно взять из HUD/отладочного вывода; например, цель недалеко от юнита).
2. Выполните `/luarules launch <unitID> <x> <y> <z>`, где координаты — мировые элмо в пределах карты.
3. Ожидаемо в логе появится `[launch] spawned projectile <id> from unit <unitID>` с числовым ID; при неизвестном ID юнита — `[launch] invalid unitID`; при совпадении цели и источника — `[launch] target equals source`; при отсутствии `pulse_cannon` — `[launch] weapon def not found: pulse_cannon`.
4. Снаряд визуально/по симуляции должен двигаться к цели со скоростью `20` элмо/кадр; при `WeaponDef` типа `LaserCannon` он ведёт себя как лазерный снаряд (визуал/урон из `WeaponDef`).
5. Если вернулся ID `4294967295`, значит `WeaponDef::projectileType` не поддерживается фабрикой (см. ограничения).

## Пояснение

### `ProjectileParams`

| Поле | Тип | По умолчанию | Назначение |
|---|---|---|---|
| `pos` | `{x,y,z}` | `{0,0,0}` | начальная позиция снаряда (элмо) |
| `speed` | `{vx,vy,vz}` | `{0,0,0}` | вектор скорости (**элмо/кадр**); движок прибавляет его к позиции каждый кадр |
| `end` | `{x,y,z}` | `{0,0,0}` | целевая точка (для hitscan/самонаводящихся/end-ориентированных снарядов) |
| `spread`, `error` | `{x,y,z}` | `{0,0,0}` | разброс/ошибка |
| `owner` | `UnitID` | нет владельца (`-1u`) | юнит-владелец (для статистики/эффектов/наследования оружия) |
| `team` | `TeamID` | `GaiaTeamID` | команда |
| `weapon` | `integer` | нет (`-1u`) | номер оружия владельца, 1-based (внутри вычитается `LUA_WEAPON_BASE_INDEX`) |
| `ttl` | `number` (float → int) | `0` | время жизни в кадрах (`int`) |
| `gravity` | `number` | `0` | гравитация (**элмо/кадр²**); `0` — без гравитации |
| `tracking` | `number` | `0` | степень/скорость самонаведения (`0` — без наведения) |
| `maxRange` | `number` | `0` | максимальная дальность (используется, например, Starburst) |
| `upTime` | `number` | `-1` | время набора/подъёма (для некоторых классов; отрицательное — из `WeaponDef`) |
| `startAlpha`, `endAlpha` | `number` | `0`, `1` | прозрачность (для beam/laser) |
| `model` | `string` | модель `WeaponDef` | модель для снаряда (загружается `modelLoader.LoadModel`) |
| `cegtag` | `string` | не задан | имя CEG-шлейфа; парсер вызывает `LoadGeneratorID` **как есть**, поэтому указывайте полное имя `custom:<tag>` |

Парсер `ParseProjectileParams` читает только перечисленные имена; таблицы и числа/строки с неизвестными ключами игнорируются (без ошибки). Ключи чувствительны к регистру (`maxRange`, `startAlpha`, `endAlpha`, `cegtag` и т. д.). `Spring.SpawnProjectile` возвращает `ProjectileID`; при невалидном `weaponDefID` не возвращает значений (`nil`), а для неподдерживаемого `WeaponDef::projectileType` фабрика возвращает `-1u`, что в Lua приходит числом `4294967295` ([`LuaSyncedCtrl.cpp#L7523`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7523)).

### Управление снарядом

```lua
local px, py, pz = Spring.GetProjectilePosition(proID)
Spring.SetProjectileVelocity(proID, vx, vy, vz)
Spring.SetProjectileTarget(proID, targetUnitID, ProjectileTargetType.unit) -- объект-цель
-- или Spring.SetProjectileTarget(proID, x, y, z) -- целевая точка (4 аргумента)
Spring.SetProjectileCEG(proID, "my_trail_ceg")
Spring.DeleteProjectile(proID) -- удалить без взрыва
```

- `Spring.GetProjectilePosition` — synced-read ([`LuaSyncedRead.cpp#L7426`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7426)).
- `Spring.DeleteProjectile` удаляет снаряд «тихо», без взрыва ([`LuaSyncedCtrl.cpp#L7536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7536)).
- `Spring.SetProjectileTarget(proID, targetID, targetType)` работает только для `weapon`-снарядов (`pro->weapon`); `targetType` — числовой `ProjectileTargetType` (`ProjectileTargetType.unit` = 117 (`'u'`), `.feature` = 102 (`'f'`), `.projectile` = 112 (`'p'`)); четырёхаргументная форма `SetProjectileTarget(proID, x, y, z)` задаёт целевую точку ([`LuaSyncedCtrl.cpp#L5705`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5705), [`LuaSyncedCtrl.cpp#L5731`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5731)).
- `Spring.SetProjectileCEG(proID, nameOrID)` работает только для `weapon`/`piece` снарядов: строка трактуется как custom CEG без префикса (`LoadCustomGeneratorID` добавляет `custom:`), число — готовый ID; применяется только если `GetGenerator(cegID) != nullptr` ([`LuaSyncedCtrl.cpp#L5974`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5974)).
- Для отслеживания созданного снаряда можно использовать `ProjectileCreated`/`Script.SetWatchProjectile` (см. [shot-event.md](shot-event.md)) или вернуть `ProjectileID` из своей функции и обновлять его в `GameFrame`.
- В примере не передаётся `weapon`, поэтому `ownerID`/`teamID` используются для владельца/команды; если передать `weapon` (1-based) и валидного `owner`, `CWeaponProjectile` наследует `damages`/`range`/`collisionFlags` оружия владельца.

### Выбор `WeaponDef`

Тип поведения снаряда определяется классом, создаваемым `WeaponProjectileFactory::LoadProjectile(params)` по `WeaponDef::type` (а точнее `weaponDef->projectileType`). Например, `LaserCannon` создаёт `CLaserProjectile`, `Cannon` — `CCannonProjectile`; визуал/урон берутся из выбранного `WeaponDef`. Если нужен чисто визуальный объект без урона, создайте отдельный `WeaponDef` с `damage = { default = 0 }` и `noExplode = true` (или используйте CEG/`gl`-эффект). Для типов без `projectileType` (например, `Shield`, `Rifle`, `Melee`, `NoWeapon`) фабрика возвращает `-1u` (`4294967295` в Lua).

??? note "Внутреннее устройство движка (C++): SpawnProjectile и ProjectileParams"
    - `ParseProjectileParams` (`LuaSyncedCtrl.cpp` L458–L525): устанавливает `params.teamID = teamHandler.GaiaTeamID()`; перебирает пары таблицы. Для табличных значений разбирает `pos`, `end`, `speed`, `spread`, `error` через `ParseFloatArray(..., 3)`; для чисел — `owner`, `weapon` (`value - LUA_WEAPON_BASE_INDEX`), `team`, `ttl`, `gravity`, `tracking`, `maxRange`, `upTime`, `startAlpha`, `endAlpha`; для строк — `model` (`modelLoader.LoadModel`) и `cegtag` (`explGenHandler.LoadGeneratorID`, без добавления `custom:`). Неизвестные ключи игнорируются; нестроковые ключи таблицы (`!lua_israwstring`) пропускаются.
    - `Spring.SpawnProjectile` (`LuaSyncedCtrl.cpp` L7514–L7534): `GetWeaponDefByID(luaL_checkint(L, 1))`; при `nullptr` возвращает 0 значений; `ParseProjectileParams(L, params, 2, __func__)`; `WeaponProjectileFactory::LoadProjectile(params)`; push ID (для `-1u` получается `4294967295`). `WeaponProjectileFactory::LoadProjectile` (`WeaponProjectileFactory.cpp` L19–L76) выбирает класс по `weaponDef->projectileType`, для неизвестного типа возвращает `-1u`.
    - `ProjectileParams` (`rts/Sim/Projectiles/ProjectileParams.h`): поля `pos/end/speed/spread/error` (float3), `target`, `owner`, `model`, `weaponDef`, `ownerID/teamID/weaponNum/cegID` (`-1u`), `ttl = 0`, `gravity = 0`, `tracking = 0`, `maxRange = 0`, `upTime = -1`, `startAlpha = 0`, `endAlpha = 1`.
    - `CProjectile::Update` (`Projectile.cpp` L149–L157): при отсутствии `luaMoveCtrl` выполняет `SetVelocityAndSpeed(speed + UpVector * mygravity)` и `SetPosition(pos + speed)` — отсюда единицы `speed` (элмо/кадр) и `gravity` (элмо/кадр²). `CWeaponProjectile` (`WeaponProjectile.cpp` L49–L55) инициализируется `params.pos`, `params.speed`, `params.owner`, `params.weaponDef`.
    - `SetProjectileTarget` (`LuaSyncedCtrl.cpp` L5731–L5805): `ParseProjectile` + `if (!pro->weapon) return 0;`; при 3 аргументах `(id, type)` — `luaL_checkint` targetType и `case 'u'/'f'/'p'` (unit/feature/projectile); при 4 аргументах `(x,y,z)` — `SetTargetPos`. `ProjectileTargetType` поля в `LuaSyncedCtrl.cpp` L5705–L5710: `feature=102`, `projectile=112`, `unit=117`.
    - `SetProjectileCEG` (`L7847/L5974`): для строки `LoadCustomGeneratorID`, для числа `luaL_checknumber`; проверяет `GetGenerator(cegID) != nullptr` и только тогда вызывает `proj->SetCustomExpGenID(cegID)`; возвращает `cegID`.
    - `DeleteProjectile` (`LuaSyncedCtrl.cpp` L7536–L7550): `ParseProjectile` (проверяет контроль ally team), `proj->Delete()` (без взрыва).
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `nil` вместо ID | Невалидный `weaponDefID` (нет такого `WeaponDef`/передано имя строкой) | Передавайте **числовой** `WeaponDefID` из `WeaponDefs`; имя строкой не принимается |
| ID `4294967295` | `WeaponDef::projectileType` не поддерживается фабрикой (`Shield`, `Rifle`, `Melee`, `NoWeapon` и т. п.) | Используйте `WeaponDef` с поддерживаемым типом (`LaserCannon`, `Cannon`, `MissileLauncher`, ...) |
| Снаряд летит слишком быстро/мгновенно | `speed` задан в элмо/с, а движок ожидает элмо/кадр | Делите желаемую скорость в элмо/с на 30 (или задавайте в элмо/кадр); для `gravity` — элмо/кадр² |
| CEG-шлейф не работает / предупреждение | `cegtag` без префикса `custom:` | Указывайте полное имя `"custom:<tag>"`; строка без префикса создаёт стандартный генератор |
| `SetProjectileTarget` ничего не делает | Снаряд не является weapon-снарядом (`pro->weapon == false`) или неверный `targetType` | Проверьте тип снаряда/цель; используйте `ProjectileTargetType.unit` (117), `.feature` (102), `.projectile` (112) или `(proID, x, y, z)` |
| `SetProjectileTarget(proID, {x,y,z})` не работает | Позиционная форма принимает 4 аргумента `(proID, x, y, z)`, а не таблицу | Вызывайте `Spring.SetProjectileTarget(proID, x, y, z)` |
| `SetProjectileCEG` не применяет CEG | Имя без `custom:`/несуществующий CEG или снаряд не `weapon`/`piece` | Используйте `"my_trail_ceg"` (без префикса — функция сама добавит `custom:`) и проверьте наличие CEG в `gamedata/explosions/`/`effects/` |
| Ошибка в LuaUI при вызове `SpawnProjectile` | Функция доступна только в synced | Отправьте запрос из LuaUI в synced-гаджет через `Spring.SendLuaRulesMsg` |

## Ограничения

- Не вызывайте `Spring.SpawnProjectile` из LuaUI/unsynced — функции там нет.
- Создание снарядов влияет на симуляцию и должно быть детерминированным: не используйте `os.time`/`math.random` (кроме synced `math.random` движка) в расчётах, если результат влияет на состояние.
- Слишком большое количество снарядов замедляет симуляцию и рендер; ограничивайте их число и удаляйте ненужные (`DeleteProjectile`).
- `cegtag` должен быть полным именем с префиксом `custom:<name>` (парсер вызывает `LoadGeneratorID`, а не `LoadCustomGeneratorID`); пустая строка/неизвестное имя создают стандартный генератор или невалидный ID.
- `params`-ключи чувствительны к регистру (`maxRange`, `startAlpha`, `endAlpha`, `cegtag` — именно так, как в `ParseProjectileParams`).
- `SetProjectileTarget` работает только с weapon-снарядами; для управления позицией/скоростью любого synced-снаряда используйте `SetProjectilePosition`/`SetProjectileVelocity`/`DeleteProjectile`.

## Связанные разделы

- [../projectiles/custom-projectiles.md](../projectiles/custom-projectiles.md) · [../projectiles/lifecycle.md](../projectiles/lifecycle.md) · [../projectiles/visuals.md](../projectiles/visuals.md)
- [shot-event.md](shot-event.md) · [visual-effect.md](visual-effect.md) · [../weapons/custom-logic.md](../weapons/custom-logic.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaSyncedCtrl.cpp` L458–L525, L5705–L5805, L5974–L5997, L7514–L7550; `rts/Sim/Projectiles/ProjectileParams.h`; `rts/Sim/Projectiles/Projectile.cpp` L149–L157; `rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp` L49–L55; `rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileFactory.cpp` L19–L76; `rts/Lua/LuaSyncedRead.cpp` L7426+.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
