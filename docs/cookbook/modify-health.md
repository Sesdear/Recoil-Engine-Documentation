# Изменить здоровье юнита

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Spring.SetUnitHealth`, `SetUnitMaxHealth`, `AddUnitDamage`, `GetUnitHealth`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Вылечить/ранить юнит, изменить максимальный запас HP, установить прогресс постройки или паралич.

## Контекст

- Только **synced** (`LuaRules`/гаджеты): `SetUnitHealth`, `SetUnitMaxHealth`, `AddUnitDamage` зарегистрированы в `LuaSyncedCtrl` ([`LuaSyncedCtrl.cpp#L2346`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2346)).
- `Spring.GetUnitHealth(unitID)` доступен и в `LuaUI` (с учётом LOS), но для вражеских юнитов с `hideDamage` значения могут быть `nil` ([`LuaSyncedRead.cpp#L4184`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4184)).
- В synced `LuaRules` у `GetUnitHealth` полные данные; в LuaUI для скрытого врага первые три значения могут отсутствовать, а `captureProgress`/`buildProgress` возвращаются.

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

Каждые 30 кадров (1 секунда при 30 Гц) гаджет перебирает команды и их юнитов, читает текущее и максимальное здоровье и лечит раненых на 25 HP, не превышая `maxHealth`. Второй вариант лечит только союзников рядом с точкой:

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

`HealAround` использует пространственную выборку `GetUnitsInCylinder` вместо полного перебора и проверяет `GetUnitAllyTeam`, чтобы лечить только нужную сторону. Параметр `y` в сигнатуре оставлен для совместимости с координатами точки, но `GetUnitsInCylinder` работает в 2D по X/Z.

## Проверка результата

1. Запустите матч с гаджетом, создайте юнит и повредите его (например, уроном от другого юнита или временным вызовом `Spring.AddUnitDamage(unitID, 100)`).
2. Каждую секунду в synced-контексте здоровье раненого юнита должно расти на 25 HP до `maxHealth`. Проверьте через HUD/`Spring.GetUnitHealth` или наблюдаемую полоску HP.
3. Для `HealAround` временно вызовите функцию из synced-гаджета с координатами базы и `allyTeamID`; юниты союзной команды в радиусе 300 должны восстановиться, враги — нет.
4. У юнита с полным здоровьем значение не меняется; для `nil`/несуществующего `unitID` цикл не должен падать.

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

`SetUnitMaxHealth` ограничивает новый максимум снизу значением `0.1f`, а текущее здоровье обрезается до нового максимума ([`LuaSyncedCtrl.cpp#L2409`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2409)). Чтобы поднять и максимум, и текущее HP, вызывайте функции именно в таком порядке: сначала `SetUnitMaxHealth`, затем `SetUnitHealth`. При понижении максимума текущее здоровье автоматически уменьшится до нового предела.

### Нанесение урона

`Spring.AddUnitDamage(unitID, damage, paralyze?, attackerID?, weaponID?, impulseX?, impulseY?, impulseZ?)` ([`LuaSyncedCtrl.cpp#L4477`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4477)):

```lua
Spring.AddUnitDamage(unitID, 120, 0, attackerID, weaponDefID)
```

В отличие от прямого `SetUnitHealth`, урон проходит через обработку повреждений юнита (включая `UnitPreDamaged`/броню/эффекты, если они реализованы через него). `paralyze` — время паралича в кадрах (как в `WeaponDef`), `attackerID`/`weaponID` нужны для корректного учёта убийцы и статистики; можно передать `nil`/`-1`.

### Чтение состояния

`Spring.GetUnitHealth(unitID)` возвращает `health, maxHealth, paralyzeDamage, captureProgress, buildProgress` ([`LuaSyncedRead.cpp#L4184`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4184)). В LuaUI для скрытого врага первые три значения могут быть `nil` из-за `hideDamage`/decoy-логики; проверяйте `health ~= nil`.

??? note "Внутреннее устройство движка (C++): SetUnitHealth, SetUnitMaxHealth, AddUnitDamage"
    - `SetUnitHealth` (`LuaSyncedCtrl.cpp` L2358–L2410): при `number` — `unit->health = std::min(unit->maxHealth, value)`; при таблице перебирает строковые ключи `health`, `capture`, `paralyze`, `build`. Для `paralyze` вычисляет `argValue`, `refValue = modInfo.paralyzeOnMaxHealth ? maxHealth : health`, пишет `paralyzeDamage = max(0, argValue)`; если значение > `refValue` — `SetStunned(true)`, если `argValue < 0` — `SetStunned(false)`. Для `build`: `buildProgress = value`; при `>= 1.0` — `FinishedBuilding(false)`, иначе `TurnIntoNanoframe()`. Неизвестные ключи/нечисловые значения пропускаются.
    - `SetUnitMaxHealth` (`L2409–L2425`): `unit->maxHealth = std::max(0.1f, luaL_checkfloat(L, 2)); unit->health = std::min(unit->maxHealth, unit->health);`.
    - `AddUnitDamage` (`L4478–L4515`): `ParseDamageParams` читает `damage, paralyze, attacker, weaponDefID, impulse`; создаёт `DamageArray damages; damages.Set(unit->armorType, damage); if (paralyze) damages.paralyzeDamageTime = paralyze; unit->DoDamage(damages, impulse, attacker, weaponDefID, -1)`.
    - `GetUnitHealth` (`LuaSyncedRead.cpp` L4192–L4227): для `ud->hideDamage && enemyUnit` выталкивает три `nil`, иначе `health/maxHealth/paralyzeDamage` (для decoy масштабирует по `decoyDef->health / ud->health`), затем всегда `captureProgress` и `buildProgress`; возвращает 5 значений.
    - Примечание источника: `SetUnitHealth` с `build` не отрисует возврат в нанофрейм корректно, если кастомный шейдерный фреймворк игры не поддерживает это (комментарий `LuaSyncedCtrl.cpp` L2349–L2350).
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Здоровье не поднимается выше максимума | `SetUnitHealth` с числом обрезает значение по `maxHealth` | Сначала увеличьте `SetUnitMaxHealth`, затем установите `health` |
| После уменьшения максимума текущее HP «прыгает» | `SetUnitMaxHealth` автоматически обрезает `health` до нового максимума | Учитывайте это при изменении максимума; при необходимости восстановите здоровье после |
| `SetUnitHealth` не убивает юнит | Присваивание `health` не вызывает `KillUnit`/`UnitDestroyed` | Используйте `Spring.AddUnitDamage` с достаточным уроном или `Spring.DestroyUnit` |
| Урон не учитывает броню/эффекты | Использован `SetUnitHealth` вместо `AddUnitDamage` | Для штатного урона используйте `AddUnitDamage` |
| В LuaUI `health` равен `nil` | Враг скрыт `hideDamage`/decoy-логикой или вне LOS | Проверяйте `health ~= nil`; для точной логики используйте synced-гаджет |
| Ошибка при вызове из `DrawScreen` | `SetUnitHealth`/`AddUnitDamage` недоступны в LuaUI | Перенесите изменение в synced-гаджет; из UI отправьте `SendLuaRulesMsg` |

## Ограничения

- `SetUnitHealth` только присваивает поле `health` (с ограничением сверху `maxHealth`) и не вызывает `KillUnit`/`UnitDestroyed`. Для гарантированной смерти используйте `Spring.AddUnitDamage` с достаточным уроном или `Spring.DestroyUnit` (см. [destroy-unit.md](destroy-unit.md)).
- `AddUnitDamage` и `SetUnitHealth` синхронны — вызывайте только из synced-кода в детерминированном порядке.
- Не изменяйте здоровье в `DrawScreen` LuaUI: эти функции там отсутствуют.
- Возврат в нанофрейм через `SetUnitHealth({ build = ... })` зависит от поддержки кастомного шейдерного фреймворка игры.

## Связанные разделы

- [../units/lifecycle.md](../units/lifecycle.md) · [../units/stats-armor-categories.md](../units/stats-armor-categories.md) · [../weapons/damage-and-armor.md](../weapons/damage-and-armor.md)
- [destroy-unit.md](destroy-unit.md) · [../lua-api/synced-control/spring-01.md](../lua-api/synced-control/spring-01.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaSyncedCtrl.cpp` L2338–L2425, L4477–L4515; `rts/Lua/LuaSyncedRead.cpp` L4184–L4227.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
