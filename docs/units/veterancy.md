# Ветеранство

**Статус:** `VERIFIED_SOURCE`. Термин «ветеранство» в Recoil Engine не является отдельной системой: ранги/уровни выводятся из опыта юнита (`experience`, `limExperience`) и правил `gamedata/modrules.lua` (`experience`), а также Lua-порогов (`Spring.SetExperienceGrade`). Материал по формуле опыта и бонусам — на [experience.md](experience.md).

## Что считается «уровнем»

- В `CUnit` хранятся два числа: `experience` (накопленный опыт, не ограничен) и `limExperience = experience / (experience + 1)` ∈ `[0, 1)` ([`Unit.cpp#L1513`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1513)). Именно `limExperience` используется во всех бонусах, чтобы эффект асимптотически насыщался.
- «Уровень» (grade) вычисляется как `int(experience / expGrade)`. При изменении целой части вызывается Lua-callin `UnitExperience(unitID, unitDefID, team, experience, oldExperience)` (`Unit.cpp#L1526-L1533`). Если `expGrade == 0` (значение по умолчанию в `ModInfo`, если не задано в `modrules.lua`), событие `UnitExperience` не генерируется. Гаджет/UI может рисовать звёздочки/шевроны по `experience` или по `UnitExperience`, а также использовать `COB.VETERAN_LEVEL` (см. ниже).
- Lua-функции: `Spring.GetUnitExperience(unitID)` → `experience, limXp` (`LuaSyncedRead.cpp#L4392`); `Spring.SetUnitExperience(unitID, xp)` (через `AddExperience(xp - experience)`); `Spring.SetExperienceGrade(expGrade, powerScale?, healthScale?, reloadScale?)` (`LuaSyncedCtrl.cpp#L7867`; параметры scales применяются только при включённом cheat).

## Бонусы, зависящие от опыта

| Эффект | Формула в коде | Где |
|---|---|---|
| `power` (используется для расчёта получаемого опыта и приоритета) | `unitDef->power * (1 + limExperience * modInfo.unitExpPowerScale)` | `Unit.cpp#L1537` |
| `maxHealth` | `max(0.1, unitDef->health * (1 + limExperience * modInfo.unitExpHealthScale))`, текущее здоровье масштабируется пропорционально | `Unit.cpp#L1540-L1543` |
| Скорость перезарядки | `reloadSpeed = 1 + limExperience * modInfo.unitExpReloadScale`; фактический интервал `reloadTime / reloadSpeed` | `Unit.cpp#L1539`, `Weapon.cpp#L503` |
| Точность оружия | `ExperienceErrorScale() = max(0, 1 - limExperience * weaponDef->ownerExpAccWeight)` — уменьшает `accuracy` и `sprayAngle` (при `ownerExpAccWeight > 0`; по умолчанию тег равен 0, то есть точность от опыта не растёт) | `Weapon.cpp#L1699`, `Weapon.cpp#L428` |
| Упреждение цели | `predictSpeedMod = 1 + (rand - 0.5) * 2 * ExperienceErrorScale()` (случайная ошибка упреждения уменьшается с опытом при `ownerExpAccWeight > 0`); `leadBonus` добавляет к `leadLimit` при расчёте `GetLeadVec` | `Weapon.cpp#L804`, `Weapon.cpp#L1677` |
| `UnitPreDamaged`/урон | получаемый урон не зависит от опыта напрямую; здоровье и `power` меняются, а атакующий получает опыт от доли снятого здоровья | `Unit.cpp#L1443` |

**Важно:** `ownerExpAccWeight` в `WeaponDef.cpp` по умолчанию `0.0f` ([`WeaponDef.cpp#L543`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L543)). Чтобы точность росла от опыта, мод должен явно задать `ownerExpAccWeight` (например `0.5`).

## `COB.VETERAN_LEVEL` и скрипты

- В COB/Lua unit scripts `GetUnitValue` поддерживает `VETERAN_LEVEL` (`COB.VETERAN_LEVEL = 32`): возвращает `int(100 * unit->experience)` — это не «номер уровня», а процент опыта ×100 от `experience` (см. `UnitScript.cpp#L1132` и `CobDefines.h#L48`). Для `100 * limExperience` используйте `Spring.GetUnitExperience` или Lua-скрипт (`GetUnitValue` не даёт `limExperience` напрямую).
- Удобный приём в Lua-скрипте юнита: `local xp, limXp = Spring.GetUnitExperience(unitID)`.
- `VETERAN_LEVEL` в `COB` — только чтение; изменять опыт из скрипта через `SetUnitValue` нельзя (нет соответствующего `SET`-кода).

## Гаджет-ранги (типичный паттерн)

```lua
-- Иллюстративный гаджет: показывает уровень по expGrade из modrules (не запускался).
local expGrade = tonumber(Spring.GetModOptions().expgrade) or 1000  -- пример

function gadget:UnitExperience(unitID, unitDefID, team, experience, oldExperience)
    local oldLevel = math.floor(oldExperience / expGrade) + 1
    local newLevel = math.floor(experience   / expGrade) + 1
    if newLevel > oldLevel then
        Spring.Echo("Unit " .. unitID .. " reached rank " .. newLevel)
        -- здесь можно выдать бонусы через Spring.SetUnitMaxHealth / SetUnitWeaponState
    end
end
```

## Ссылки

- [`rts/Sim/Units/Unit.cpp` — AddExperience](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1513)
- [`rts/Sim/Weapons/Weapon.cpp` — ExperienceErrorScale/GetLeadVec](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1677)
- [`rts/Sim/Misc/ModInfo.cpp` — defaults experience](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L91)
- [Опыт: формулы и выдача](experience.md)
