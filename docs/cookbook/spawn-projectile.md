# Создать снаряд через Lua API

**Статус:** `VERIFIED_SOURCE` для `Spring.SpawnProjectile`, `ProjectileParams`, `DeleteProjectile`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Запустить снаряд из synced-кода без участия `Weapon` (скриптовая способность, ловушка, эффект, нестандартная баллистика).

## Контекст

- `Spring.SpawnProjectile(weaponDefID, params)` и `Spring.DeleteProjectile(projectileID)` находятся в `LuaSyncedCtrl` — только **synced** `LuaRules`/`LuaGaia` ([`LuaSyncedCtrl.cpp#L7514`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7514)).
- Снаряд использует `WeaponDef` для урона/визуала/типа; `weaponDefID` должен существовать в `WeaponDefs`.
- Параметры `ProjectileParams` разбираются из Lua-таблицы (`ParseProjectileParams`), ключи чувствительны к регистру ([`LuaSyncedCtrl.cpp#L458`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L458)).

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
        local speed = 600

        local teamID = Spring.GetUnitTeam(ownerID)
        local proID = Spring.SpawnProjectile(weaponDefID, {
            pos        = { px, py, pz },
            ["end"]   = { targetX, targetY, targetZ },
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

## Пояснение

### `ProjectileParams`

| Поле | Тип | Назначение |
|---|---|---|
| `pos` | `{x,y,z}` | начальная позиция снаряда (elmos) |
| `speed` | `{vx,vy,vz}` | вектор скорости (elmos/с; для `LaserCannon` и др. в движке используется как скорость) |
| `end` | `{x,y,z}` | целевая точка (для самонаводящихся/beam/end-ориентированных снарядов) |
| `spread`, `error` | `{x,y,z}` | разброс/ошибка |
| `owner` | `UnitID` | юнит-владелец (для статистики/эффектов) |
| `team` | `TeamID` | команда; по умолчанию Gaia |
| `ttl` | `number` | время жизни (в кадрах симуляции; `0` — значение по умолчанию класса) |
| `gravity` | `number` | гравитация (elmos/с²; `0` — без гравитации) |
| `tracking` | `number` | степень самонаведения (`0` — без наведения) |
| `maxRange` | `number` | максимальная дальность |
| `upTime` | `number` | время набора скорости/подъёма (для некоторых классов) |
| `startAlpha`, `endAlpha` | `number` | прозрачность (для beam/laser) |
| `model` | `string` | модель для piece-снарядов (имя в VFS) |
| `cegtag` | `string` | имя custom CEG **без префикса** (движок добавит `custom:`) |
| `weapon` | `integer` | номер оружия (внутренний, `1..n`) |

Парсер принимает только эти имена; неизвестные ключи молча игнорируются (кроме таблиц/чисел/строк, которые не совпали). `Spring.SpawnProjectile` возвращает `ProjectileID` или `nil`, если `weaponDefID` не найден ([`LuaSyncedCtrl.cpp#L7523`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7523)).

### Управление снарядом

```lua
local px, py, pz = Spring.GetProjectilePosition(proID)
Spring.SetProjectileVelocity(proID, vx, vy, vz)
Spring.SetProjectileTarget(proID, targetUnitID, ProjectileTargetType.UNIT) -- или {x,y,z}
Spring.SetProjectileCEG(proID, "my_trail_ceg")
Spring.DeleteProjectile(proID) -- удалить без взрыва
```

- `Spring.GetProjectilePosition` — synced-read ([`LuaSyncedRead.cpp#L7426`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7426)).
- `Spring.DeleteProjectile` удаляет снаряд «тихо», без взрыва ([`LuaSyncedCtrl.cpp#L7536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7536)).
- Для отслеживания созданного снаряда можно использовать `ProjectileCreated`/`Script.SetWatchProjectile` (см. [shot-event.md](shot-event.md)) или вернуть `ProjectileID` из своей функции и обновлять его в `GameFrame`.

### Выбор `WeaponDef`

Тип поведения снаряда определяется классом, создаваемым `WeaponProjectileFactory::LoadProjectile(params)` по `WeaponDef::type`. Например, `LaserCannon` создаёт `CLaserProjectile`, `Cannon` — `CCannonProjectile`; визуал/урон берутся из выбранного `WeaponDef`. Если нужен чисто визуальный объект без урона, создайте отдельный `WeaponDef` с `damage = { default = 0 }` и `noExplode = true` (или используйте CEG/`gl`-эффект).

## Ограничения

- Не вызывайте `Spring.SpawnProjectile` из LuaUI/unsynced — функции там нет.
- Создание снарядов влияет на симуляцию и должно быть детерминированным: не используйте `os.time`/`math.random` (кроме synced `math.random` движка) в расчётах, если результат влияет на состояние.
- Слишком большое количество снарядов замедляет симуляцию и рендер; ограничивайте их число и удаляйте ненужные (`DeleteProjectile`).
- `cegtag` должен ссылаться на существующий custom CEG (`custom:<name>`), иначе `explGenHandler.LoadGeneratorID` вернёт недействительный ID; пустая строка использует стандартный визуал `WeaponDef`.
- `params`-ключи чувствительны к регистру (`maxRange`, `startAlpha`, `endAlpha`, `cegtag` — именно так, как в `ParseProjectileParams`).

## Связанные разделы

- [../projectiles/custom-projectiles.md](../projectiles/custom-projectiles.md) · [../projectiles/lifecycle.md](../projectiles/lifecycle.md) · [../projectiles/visuals.md](../projectiles/visuals.md)
- [shot-event.md](shot-event.md) · [visual-effect.md](visual-effect.md) · [../weapons/custom-logic.md](../weapons/custom-logic.md)
