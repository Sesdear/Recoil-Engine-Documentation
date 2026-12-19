# Изменить здоровье юнита

**Статус:** `VERIFIED_SOURCE` для `Spring.SetUnitHealth`, `SetUnitMaxHealth`, `AddUnitDamage`, `GetUnitHealth`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Вылечить/ранить юнит, изменить максимальный запас HP, установить прогресс постройки или паралич.

## Контекст

- Только **synced** (`LuaRules`/гаджеты): `SetUnitHealth`, `SetUnitMaxHealth`, `AddUnitDamage` зарегистрированы в `LuaSyncedCtrl` ([`LuaSyncedCtrl.cpp#L2346`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2346)).
- `Spring.GetUnitHealth(unitID)` доступен и в `LuaUI` (с учётом LOS), но для вражеских юнитов с `hideDamage` значения могут быть `nil` ([`LuaSyncedRead.cpp#L4184`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4184)).

## Минимальный пример

```lua
-- LuaRules/Gadgets/heal_aura.lua
function gadget:GetInfo()
    return {
        name    = "Heal Tick",
        desc    = "Пример периодического восстановления здоровья юнитов",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local HEAL_PER_TICK = 25
local RADIUS = 300
local TICK_FRAMES = 30

function gadget:GameFrame(frame)
    if frame % TICK_FRAMES ~= 0 then
        return
    end
    -- В synced-контексте перебираем команды и их юнитов:
    for _, tID in ipairs(Spring.GetTeamList()) do
        local units = Spring.GetTeamUnits(tID) or {}
        for _, unitID in ipairs(units) do
            local health, maxHealth = Spring.GetUnitHealth(unitID)
            if health and maxHealth and health < maxHealth then
                -- Лечим не больше, чем до maxHealth
                Spring.SetUnitHealth(unitID, math.min(maxHealth, health + HEAL_PER_TICK))
            end
        end
    end
end
```

Более практичный вариант — лечить только союзников рядом с заданной точкой и не трогать Gaia:

```lua
local function HealAround(x, y, z, radius, amount, allyTeamID)
    local units = Spring.GetUnitsInCylinder(x, z, radius)
    for _, unitID in ipairs(units) do
        local unitAlly = Spring.GetUnitAllyTeam(unitID)
        if unitAlly == allyTeamID then
            local health, maxHealth = Spring.GetUnitHealth(unitID)
            if health and maxHealth and health < maxHealth then
                Spring.SetUnitHealth(unitID, math.min(maxHealth, health + amount))
            end
        end
    end
end
```

## Пояснение

### Установка здоровья

`Spring.SetUnitHealth(unitID, health)` ([`LuaSyncedCtrl.cpp#L2346`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2346)):

- Если передан `number`, значение ограничивается сверху `maxHealth` (`std::min`) — поднять HP выше максимума через число нельзя.
- Можно передать таблицу `SetUnitHealthAmounts` с любыми из полей:
  - `health` — новое здоровье;
  - `capture` — прогресс захвата;
  - `paralyze` — накопленный паралич (при превышении порога юнит оглушается, отрицательное значение снимает оглушение);
  - `build` — прогресс постройки `0..1` (при `>= 1.0` вызывается `FinishedBuilding`, иначе `TurnIntoNanoframe`).
- Таблица обновляет только переданные ключи; остальные поля не меняются ([`LuaSyncedCtrl.cpp#L2360`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2360)).

### Изменение максимального HP

```lua
local health, maxHealth = Spring.GetUnitHealth(unitID)
local newMax = maxHealth + 500
Spring.SetUnitMaxHealth(unitID, newMax)
Spring.SetUnitHealth(unitID, newMax) -- вылечить до нового максимума (если нужно)
```

`SetUnitMaxHealth` ограничивает новый максимум снизу значением `0.1f`, а текущее здоровье обрезается до нового максимума ([`LuaSyncedCtrl.cpp#L2409`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2409)). Чтобы поднять и максимум, и текущее HP, вызывайте функции именно в таком порядке.

### Нанесение урона

`Spring.AddUnitDamage(unitID, damage, paralyze?, attackerID?, weaponID?, impulseX?, impulseY?, impulseZ?)` ([`LuaSyncedCtrl.cpp#L4477`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4477)):

```lua
Spring.AddUnitDamage(unitID, 120, 0, attackerID, weaponDefID)
```

В отличие от прямого `SetUnitHealth`, урон проходит через обработку повреждений юнита (включая `UnitPreDamaged`/броню/эффекты, если они реализованы через него). `paralyze` — время паралича в кадрах (как в `WeaponDef`), `attackerID`/`weaponID` нужны для корректного учёта убийцы и статистики; можно передать `nil`/`-1`.

### Чтение состояния

`Spring.GetUnitHealth(unitID)` возвращает `health, maxHealth, paralyzeDamage, captureProgress, buildProgress` ([`LuaSyncedRead.cpp#L4184`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4184)). В LuaUI для скрытого врага первые три значения могут быть `nil` из-за `hideDamage`/decoy-логики; проверяйте `health ~= nil`.

## Ограничения

- `SetUnitHealth` только присваивает поле `health` (с ограничением сверху `maxHealth`) и не вызывает `KillUnit`/`UnitDestroyed`. Для гарантированной смерти используйте `Spring.AddUnitDamage` с достаточным уроном или `Spring.DestroyUnit` (см. [destroy-unit.md](destroy-unit.md)).
- `AddUnitDamage` и `SetUnitHealth` синхронны — вызывайте только из synced-кода в детерминированном порядке.
- Не изменяйте здоровье в `DrawScreen` LuaUI: эти функции там отсутствуют.

## Связанные разделы

- [../units/lifecycle.md](../units/lifecycle.md) · [../units/stats-armor-categories.md](../units/stats-armor-categories.md) · [../weapons/damage-and-armor.md](../weapons/damage-and-armor.md)
- [destroy-unit.md](destroy-unit.md) · [../lua-api/synced-control/spring-01.md](../lua-api/synced-control/spring-01.md)
