# Опыт, ветеранство и статусы

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) для опыта/ветеранства и точечных состояний (оглушение, нейтралитет, маскировка и т. п.). Общей нативной системы баффов/дебаффов/статусов **нет** — `UNSUPPORTED`; Lua-паттерн статусов помечен `EXPERIMENTAL` (примеры не запускались). Смежные страницы: [../units/experience.md](../units/experience.md), [../units/veterancy.md](../units/veterancy.md).

## Опыт: формулы

```mermaid
flowchart TD
    DMG["CUnit::DoDamage:<br/>baseDamage > 0, не collision,<br/>attacker — враг"] --> MOD["experienceMod = 0.1 * unitExpMultiplier<br/>* (victim.power / attacker.power)<br/>* (paralyzer ? 0.1 : 1)<br/>* (stunned target ? 0 : 1)"]
    MOD --> FRAC["scaledDamage = max(0, baseDamage + min(0, health)) / maxHealth"]
    FRAC --> ADD["attacker->AddExperience(scaledExpMod * scaledDamage)"]
    ADD --> LIM["limExperience = experience / (experience + 1)"]
    LIM --> BON["power / reloadSpeed / maxHealth"]
    LIM --> GRADE{"expGrade != 0 и<br/>int(old/grade) != int(new/grade)?"}
    GRADE -->|да| CB["Callins:UnitExperience(unitID, unitDefID, team,<br/>experience, oldExperience)"]
```

### Начисление за урон

`CUnit::DoDamage` начисляет опыт атакующему после применения урона ([`Unit.cpp#L1391-L1450`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1391-L1450), `VERIFIED_SOURCE`):

- только если урон `baseDamage > 0`, это не урон от столкновений (`weaponDefID != -DAMAGE_COLLISION_OBJECT` и `!= -DAMAGE_COLLISION_GROUND`), есть `attacker != nullptr`, и атакующий **не союзник** жертве (`!teamHandler.Ally(allyteam, attacker->allyteam)`);
- `scaledExpMod = 0.1 * experienceMod * (power / attacker->power)` — здесь `power` — **сила жертвы**, `attacker->power` — сила атакующего; `experienceMod` начинается с `unitExpMultiplier`; для парализатора (`paralyzeDamageTime != 0`) в `ApplyDamage` умножается на `0.1`, а для уже оглушённой цели — на `(1 - IsStunned())` (т. е. за добивание оглушённого опыта нет) ([`Unit.cpp#L1348-L1374`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1348-L1374), `VERIFIED_SOURCE`);
- `scaledDamage = max(0, baseDamage + min(0, health)) / maxHealth` — доля фактически снятого здоровья (оверкилл не учитывается);
- `attacker->AddExperience(scaledExpMod * scaledDamage)`.

Поля `UnitDef.power` по умолчанию вычисляется из стоимости юнита (см. `UnitDef.cpp#L660-L670`) и затем масштабируется опытом. `power` **не является множителем урона**: оно используется в формуле опыта (соотношение сил жертвы и атакующего) и при расчёте приоритета цели для уже видимых врагов (делитель `targetPriority` в `GameHelper.cpp#L770-L772`) ([`Unit.cpp#L1443`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1443), [`GameHelper.cpp#L750-L775`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L750-L775), `VERIFIED_SOURCE`).

### `CUnit::AddExperience`

[`Unit.cpp#L1513-L1545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1513-L1545) (`VERIFIED_SOURCE`):

```text
AddExperience(exp):
    if exp == 0: return
    assert(experience + exp >= 0)
    oldExperience = experience
    oldMaxHealth  = maxHealth

    experience += exp
    limExperience = experience / (experience + 1)     // [0, 1)

    if globalUnitParams.expGrade != 0:
        oldGrade = int(oldExperience / expGrade)
        newGrade = int(experience    / expGrade)
        if oldGrade != newGrade:
            Callins:UnitExperience(unitID, unitDefID, team, experience, oldExperience)

    if expPowerScale > 0:   power       = unitDef->power  * (1 + limExperience * expPowerScale)
    if expReloadScale > 0:  reloadSpeed = 1 + limExperience * expReloadScale
    if expHealthScale > 0:
        maxHealth = max(0.1, unitDef->health * (1 + limExperience * expHealthScale))
        health *= maxHealth / oldMaxHealth             // сохраняет долю здоровья
```

Особенности:

- `limExperience = experience / (experience + 1)` — асимптота `1`; `experience = 0 → 0`, `1 → 0.5`, `3 → 0.75`, `9 → 0.9` (`VERIFIED_SOURCE`, арифметика формулы);
- `power`, `reloadSpeed`, `maxHealth` пересчитываются в `AddExperience`; при `expPowerScale == 0` / `expReloadScale == 0` / `expHealthScale == 0` соответствующий бонус не применяется (но старые значения не сбрасываются);
- `UnitExperience` вызывается **только** при `expGrade != 0` и изменении целого числа `experience / expGrade`; по умолчанию `expGrade = 0`, поэтому колбэк не срабатывает, пока мод не задаст ненулевой шаг через `modrules.lua` или `Spring.SetExperienceGrade`;
- `health` масштабируется пропорционально росту `maxHealth` (юнит «лечится» на разницу `maxHealth - oldMaxHealth` в процентах).

### Настройки `modrules.lua`

Секция `experience` ([`ModInfo.cpp#L90-L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L90-L96), [`ModInfo.cpp#L347-L356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L347-L356), `VERIFIED_SOURCE`):

| Ключ | Поле `GlobalUnitParams` | Default `ResetState` | Эффект |
|---|---|---|---|
| `experienceMult` | `expMultiplier` | `1.0` | Множитель получаемого опыта |
| `powerScale` | `expPowerScale` | `1.0` | `power = def.power * (1 + lim * scale)` |
| `healthScale` | `expHealthScale` | `0.7` | `maxHealth = max(0.1, def.health * (1 + lim * scale))` |
| `reloadScale` | `expReloadScale` | `0.4` | `reloadSpeed = 1 + lim * scale` (делитель перезарядки) |
| `experienceGrade` | `expGrade` | `0.0` | Шаг генерации `UnitExperience`; `0` — не генерировать |

```lua
-- gamedata/modrules.lua (иллюстративный фрагмент)
return {
    experience = {
        experienceMult = 1.0,
        powerScale = 1.0,
        healthScale = 0.7,
        reloadScale = 0.4,
        experienceGrade = 1000,  -- например, событие каждые 1000 опыта
    },
}
```

### Производные эффекты опыта

| Эффект | Формула / код | Где |
|---|---|---|
| Скорость перезарядки | `reloadStatus = frameNum + int(reloadTime / owner->reloadSpeed)`; `GetUnitWeaponState(...,"reloadTimeXP")` возвращает `(reloadTime / reloadSpeed)/GAME_SPEED` | [`Weapon.cpp#L497-L510`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L497-L510), [`LuaSyncedRead.cpp#L5230-L5245`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5230-L5245) (`VERIFIED_SOURCE`) |
| Точность/разброс | `ExperienceErrorScale() = max(0, 1 - limExperience * ownerExpAccWeight)`; `AccuracyExperience() = accuracy * scale`, `SprayAngleExperience() = sprayAngle * scale`; `ownerExpAccWeight` default `0.0` | [`Weapon.cpp#L1699-L1712`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1699-L1712), [`Weapon.h#L100-L101`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.h#L100-L101), [`WeaponDef.cpp#L138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L138) (`VERIFIED_SOURCE`; doc-комментарий тега говорит «but not sprayAngle», но код применяет масштаб и к `sprayAngle` — `PARTIAL`) |
| Ошибка упреждения | `predictSpeedMod = 1 + (rand - 0.5) * 2 * ExperienceErrorScale()`; `leadBonus = leadLimit + weaponDef->leadBonus * owner->experience` (используется **сырой** `experience`) | [`Weapon.cpp#L797`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L797), [`Weapon.cpp#L1690-L1695`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1690-L1695), [`WeaponDef.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L136) (`VERIFIED_SOURCE`) |
| Здоровье | `maxHealth` и пропорциональное `health` | [`Unit.cpp#L1541-L1544`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1541-L1544) (`VERIFIED_SOURCE`) |

### Lua API опыта

| API / Call-in | Поведение | Источник | Статус |
|---|---|---|---|
| `Spring.GetUnitExperience(unitID)` | Возвращает `experience, limExperience`; использует `ParseAllyUnit` — для врага/невидимого вернёт `nil` | [`LuaSyncedRead.cpp#L4392-L4408`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4392-L4408) | `VERIFIED_SOURCE` |
| `Spring.SetUnitExperience(unitID, xp)` | Устанавливает опыт через `AddExperience(max(0, xp) - experience)`; отрицательное значение зажимается в `0` (не ошибка) | [`LuaSyncedCtrl.cpp#L2800-L2817`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2800-L2817) | `VERIFIED_SOURCE` |
| `Spring.AddUnitExperience(unitID, delta)` | Прибавляет/вычитает `delta`, но итог не ниже `0` (`max(-experience, delta)`) | [`LuaSyncedCtrl.cpp#L2819-L2837`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2819-L2837) | `VERIFIED_SOURCE` |
| `Spring.SetExperienceGrade(expGrade [, powerScale, healthScale, reloadScale])` | Меняет `globalUnitParams.expGrade` (требует `FullCtrl`); остальные scale-аргументы применяются **только** при `gs->cheatEnabled` | [`LuaSyncedCtrl.cpp#L7860-L7886`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7860-L7886) | `VERIFIED_SOURCE` |
| `Callins:UnitExperience(unitID, unitDefID, unitTeam, experience, oldExperience)` | Вызывается из `AddExperience` при смене целой части `experience / expGrade`, если `expGrade != 0` | [`LuaHandle.cpp#L1506-L1539`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1506-L1539) | `VERIFIED_SOURCE` |
| `COB.VETERAN_LEVEL = 32` | В unit script `GetUnitValue(VETERAN_LEVEL)` возвращает `int(100 * experience)`; `SetUnitValue(VETERAN_LEVEL, param)` напрямую пишет `experience = param * 0.01` **без** пересчёта `limExperience`/бонусов через `AddExperience` (до следующего `AddExperience`) | [`UnitScript.cpp#L1113-L1116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1113-L1116), [`UnitScript.cpp#L1660-L1662`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1660-L1662), [`CobDefines.h#L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobDefines.h#L55) | `VERIFIED_SOURCE` |

> **Уточнение к существующим страницам:** [../units/veterancy.md](../units/veterancy.md) утверждает, что изменить опыт через `SetUnitValue` нельзя — в `2026.11.11` `SetUnitValue(VETERAN_LEVEL, param)` меняет `experience` напрямую (но не производные поля). [../units/experience.md](../units/experience.md) корректно отмечает, что `SetUnitExperience` зажимает отрицательные значения; `AddUnitExperience` также позволяет вычитать опыт до нуля.

## Ветеранство (ранги)

Отдельной системы рангов нет: «уровень» — это производная от `experience`:

- `limExperience` для бонусов;
- `int(experience / expGrade)` — ступень для `UnitExperience`;
- `COB.VETERAN_LEVEL` / `GetUnitValue` — процент опыта `int(100 * experience)`;
- UI может рисовать шевроны/звёзды по `limExperience` или по ступеням.

Пример обработки повышения:

```lua
-- Иллюстративно; не запускалось. LuaRules (synced).
local expGrade = 1000   -- должен совпадать с modrules.experience.experienceGrade
                        -- либо вызовите Spring.SetExperienceGrade(expGrade)

function UnitExperience(unitID, unitDefID, unitTeam, experience, oldExperience)
    local oldLevel = math.floor(oldExperience / expGrade)
    local newLevel = math.floor(experience   / expGrade)
    if newLevel > oldLevel then
        Spring.SetUnitRulesParam(unitID, "rank", newLevel)
        -- Дополнительные бонусы: будьте осторожны, AddExperience уже применил
        -- стандартные power/health/reload бонусы.
    end
end
```

Помните: `UnitExperience` не вызывается, пока `expGrade == 0` (default). Если меняете `expGrade` в рантайме через `SetExperienceGrade`, старые ступени пересчитаются только при следующем `AddExperience`.

## Статусы и эффекты: что нативно, что через Lua

### Нативные состояния и точечные эффекты

| Состояние / эффект | Нативная поддержка | API / примечание | Источник | Статус |
|---|---|---|---|---|
| Оглушение/паралич (EMP) | Да: `stunned`, `paralyzeDamage`, `paralyzeOnMaxHealth` (default `true`), `paralyzeDeclineRate` (default `40` с) | Урон с `paralyzeDamageTime != 0`; распад в `SlowUpdate`: `paralyzeDamage -= baseHealth * (UNIT_SLOWUPDATE_RATE/GAME_SPEED) * (1/paralyzeDeclineRate)`; `SetStunned` шлёт `UnitStunned(unitID, unitDefID, team, stunned)` | [`Unit.cpp#L1085-L1106`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1085-L1106), [`Unit.cpp#L1040-L1053`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1040-L1053), [`Unit.cpp#L166-L169`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L166-L169), [`ModInfo.cpp#L98-L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L98-L99) | `VERIFIED_SOURCE` |
| Управление оглушением из Lua | Да, через `SetUnitHealth` | `Spring.SetUnitHealth(unitID, {paralyze = value})`: `paralyzeDamage = max(0, value)`; если `value > ref` → `SetStunned(true)`; если `value < 0` → `SetStunned(false)`. **Нюанс:** `value == 0` не снимает `stunned` (нет ветки `< 0`), используйте отрицательное значение (например `-1`) | [`LuaSyncedCtrl.cpp#L2358-L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2358-L2405) | `VERIFIED_SOURCE` |
| Проверка оглушения | Да | `Spring.GetUnitIsStunned(unitID)` → `stunnedOrBuilt, stunned, beingBuilt`; требует видимости (`ParseInLosUnit`) | [`LuaSyncedRead.cpp#L4238-L4262`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4238-L4262) | `VERIFIED_SOURCE` |
| Нейтралитет | Да | `Spring.SetUnitNeutral(unitID, bool)` / `GetUnitNeutral(unitID)`; нейтральный юнит может принадлежать любому альянсу; автонаведение игнорирует нейтралов при `fireState < FIRESTATE_FIREATNEUTRAL` | [`LuaSyncedCtrl.cpp#L3606-L3621`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3606-L3621), [`LuaSyncedRead.cpp#L4147-L4163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4147-L4163), [`Weapon.cpp#L763-L769`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L763-L769) | `VERIFIED_SOURCE` |
| Маскировка / радарная и сонарная скрытность | Да (частично) | `SetUnitCloak`, `SetUnitStealth`, `SetUnitSonarStealth`; см. [cloaking-detection.md](cloaking-detection.md) | [`LuaSyncedCtrl.cpp#L3024-L3087`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3024-L3087) | `VERIFIED_SOURCE` |
| Броня/уязвимость | Да | `Spring.SetUnitArmored(unitID, armored?, armorMultiple?)`; `curArmorMultiple` умножает входящий урон; `armoredMultiple` по умолчанию 1.0 | [`LuaSyncedCtrl.cpp#L2840-L2865`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2840-L2865), [`Unit.cpp#L1408-L1425`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1408-L1425) | `VERIFIED_SOURCE` |
| Здоровье/лечение/урон | Да | `SetUnitHealth(unitID, health \| {health=...})`, `SetUnitMaxHealth`; `health` зажимается `maxHealth`, `maxHealth` — не ниже `0.1` | [`LuaSyncedCtrl.cpp#L2347-L2425`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2347-L2425) | `VERIFIED_SOURCE` |
| Параметры оружия/урона | Да | `SetUnitWeaponState`, `SetUnitWeaponDamages`, `SetUnitMaxRange` | [`LuaSyncedCtrl.cpp#L2444-L2770`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2444-L2770) | `VERIFIED_SOURCE` |
| Скорость строителя/фабрики | Да | `SetUnitBuildSpeed` (см. предупреждение о порядке аргументов в [../construction/buildpower-assist.md](../construction/buildpower-assist.md)) | [`LuaSyncedCtrl.cpp#L3277-L3324`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3277-L3324) | `VERIFIED_SOURCE` |
| Ресурсы/доход/расход | Да | `SetUnitResourcing`, `AddUnitResource`, `UseUnitResource`, `SetUnitCosts` | [`LuaSyncedCtrl.cpp#L189-L193`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L189-L193), [`LuaSyncedCtrl.cpp#L2230-L2270`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2230-L2270) | `VERIFIED_SOURCE` |
| Сенсоры | Да | `SetUnitSensorRadius` | [`LuaSyncedCtrl.cpp#L3964-L4009`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3964-L4009) | `VERIFIED_SOURCE` |
| Опыт | Да | `SetUnitExperience`, `AddUnitExperience`, `SetExperienceGrade` | [`LuaSyncedCtrl.cpp#L2800-L2837`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2800-L2837) | `VERIFIED_SOURCE` |
| Универсальные статусы (burn, poison, buff, debuff, slow и т. п.) | **Нет** | Храните в `UnitRulesParam` и применяйте эффекты в Lua | [`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35) | `UNSUPPORTED` (нативно); `EXPERIMENTAL` (Lua) |

### Пример: статус «горение» (DoT) через `UnitRulesParam`

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
local burning = {}   -- unitID -> { untilFrame = n, dps = 10, sourceTeam = teamID }

local function applyBurn(unitID, durationSeconds, dps)
    if not Spring.ValidUnitID(unitID) then return end
    local untilFrame = Spring.GetGameFrame() + math.floor(durationSeconds * Game.gameSpeed)
    burning[unitID] = { untilFrame = untilFrame, dps = dps }
    Spring.SetUnitRulesParam(unitID, "status_burn", 1)
    Spring.SetUnitRulesParam(unitID, "status_burn_until", untilFrame)
end

local function removeBurn(unitID)
    burning[unitID] = nil
    if Spring.ValidUnitID(unitID) then
        Spring.SetUnitRulesParam(unitID, "status_burn", nil)
        Spring.SetUnitRulesParam(unitID, "status_burn_until", nil)
    end
end

function GameFrame(frame)
    if frame % 30 ~= 0 then return end   -- раз в секунду
    for unitID, st in pairs(burning) do
        if not Spring.ValidUnitID(unitID) then
            burning[unitID] = nil
        elseif frame >= st.untilFrame then
            removeBurn(unitID)
        else
            -- Честный путь: урон через штатный DoDamage (учитывает броню/смерть/опыт).
            Spring.AddUnitDamage(unitID, st.dps, 0, -1, -1)
        end
    end
end

function UnitDestroyed(unitID, unitDefID, unitTeam)
    burning[unitID] = nil
end
```

Важные замечания к примеру:

- `Spring.AddUnitDamage(unitID, damage [, paralyze, attackerID, weaponID, impulseX, impulseY, impulseZ])` вызывает `unit->DoDamage` с `DamageArray`, учитывая `armorType`, `curArmorMultiple`, `UnitPreDamaged`, смерть и начисление опыта ([`LuaSyncedCtrl.cpp#L4477-L4511`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4477-L4511), `VERIFIED_SOURCE`). Это предпочтительнее прямого `SetUnitHealth` для DoT-урона.
- `Spring.SetUnitHealth(unitID, number)` только присваивает `health = min(maxHealth, value)` и не зажимает снизу; при `health < 0` `CUnit::SlowUpdate` убивает юнит с `DAMAGE_NEGATIVE_HEALTH` ([`LuaSyncedCtrl.cpp#L2365-L2366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2365-L2366), [`Unit.cpp#L1076-L1080`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1076-L1080), `VERIFIED_SOURCE`), но такой путь обходит обработку урона.
- Для немедленного уничтожения без урона есть `Spring.DestroyUnit(unitID [, selfDestruct, reclaimed, attackerID, recycleID])` ([`LuaSyncedCtrl.cpp#L1963-L1994`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1963-L1994), `VERIFIED_SOURCE`); функции `Spring.KillUnit` в Lua API нет.
- Сохраняйте состояние `burning` в `.slsf` через `Callins:Save`/`Load` (см. [missions-campaigns-save.md](missions-campaigns-save.md)); в `.ssf` Lua-таблица сохраняется автоматически.
- `GameFrame(frame)` приходит каждый симулированный кадр; проверка раз в 30 кадров = 1 с при `Game.gameSpeed = 30` ([`LuaConstGame.cpp#L45-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L45-L46), `VERIFIED_SOURCE`).
- Не используйте `os.time()`/`os.clock()` в synced-коде: это нарушит детерминизм и вызовет desync; используйте `Spring.GetGameFrame()`/`GameFrame(frame)`.

### Пример: статус «уязвимость» (armor debuff) с восстановлением

```lua
-- Иллюстративно; не запускалось.
local vulnerable = {}   -- unitID -> originalArmorMultiple

local function applyVulnerable(unitID, mult)
    if vulnerable[unitID] then return end
    local wasArmored, armoredMultiple = Spring.GetUnitArmored(unitID)
    vulnerable[unitID] = { armored = wasArmored, mult = armoredMultiple or 1.0 }
    Spring.SetUnitArmored(unitID, true, mult)   -- mult > 1 => больше входящего урона
end

local function removeVulnerable(unitID)
    local orig = vulnerable[unitID]
    if not orig then return end
    vulnerable[unitID] = nil
    Spring.SetUnitArmored(unitID, orig.armored, orig.mult)
end
```

`Spring.GetUnitArmored(unitID)` возвращает `armored, armorMultiple` (2 значения; требует видимости `ParseInLosUnit`) ([`LuaSyncedRead.cpp#L3802-L3818`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3802-L3818), `VERIFIED_SOURCE`). `SetUnitArmored(unitID, armored?, armorMultiple?)` при `armored=false` выставляет `curArmorMultiple = 1.0`, а `armoredMultiple` сохраняется; при `true` — `curArmorMultiple = armoredMultiple` ([`LuaSyncedCtrl.cpp#L2840-L2865`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2840-L2865), `VERIFIED_SOURCE`).

### Пример: оглушение из Lua

```lua
-- Иллюстративно; не запускалось.
-- Оглушить юнит на 5 секунд (paralyzeDamage выше refValue = maxHealth при paralyzeOnMaxHealth=true):
local health, maxHealth = Spring.GetUnitHealth(unitID)
Spring.SetUnitHealth(unitID, { paralyze = maxHealth * 1.01 })

-- Снять оглушение немедленно (0 не снимает stunned, нужно отрицательное значение):
Spring.SetUnitHealth(unitID, { paralyze = -1 })
```

Источник поведения `SetUnitHealth {paralyze=...}`: [`LuaSyncedCtrl.cpp#L2381-L2390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2381-L2390) (`VERIFIED_SOURCE`).

## Типичные ошибки и ограничения

| Ошибка / ограничение | Детали | Статус |
|---|---|---|
| Ожидать, что `power` увеличивает урон | `power` влияет на опыт и приоритет целей; урон масштабируется `armorType`/`curArmorMultiple`/`damages`, но не `power` | `VERIFIED_SOURCE` [`Unit.cpp#L1443`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1443), [`GameHelper.cpp#L770-L772`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L770-L772) |
| Ждать `UnitExperience` при стандартном `modrules.lua` | `experienceGrade` по умолчанию `0` → колбэк не вызывается; задайте ненулевой шаг | `VERIFIED_SOURCE` [`ModInfo.cpp#L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L95) |
| Использовать `SetExperienceGrade(1, 2, 3, 4)` для боевого баланса | Scale-параметры применятся только при включённых читах (`gs->cheatEnabled`); для штатной настройки используйте `modrules.lua` | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L7867-L7886`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7867-L7886) |
| Вызывать `GetUnitExperience` для врага | `ParseAllyUnit` вернёт `nil` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4399-L4408`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4399-L4408) |
| Снимать оглушение через `{paralyze=0}` | `0` не вызывает `SetStunned(false)` (только `< 0`); используйте отрицательное значение или ждите распада | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L2381-L2390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2381-L2390) |
| Ожидать нативные баффы/дебаффы | Общей системы статусов нет; храните в `UnitRulesParam`, эффекты применяйте через Lua-сеттеры и откатывайте вручную | `UNSUPPORTED` (нативно); `EXPERIMENTAL` (Lua) |
| Использовать `os.time`/`os.clock`/`math.random` в synced-статусах | Детерминизм обязателен; используйте `GameFrame(frame)`, `Spring.GetGameFrame()`, `Script.GetSyncedRandom`/`gsRNG` (проверьте API) | `VERIFIED_SOURCE` (требование синхронизации; конкретный RNG API — см. `inventory/lua-api.json`) |
| Считать `SetUnitValue(VETERAN_LEVEL)` эквивалентным `SetUnitExperience` | `SetUnitValue` пишет `experience` напрямую без пересчёта `limExperience`/`power`/`maxHealth`; используйте `Spring.SetUnitExperience`/`AddUnitExperience` | `VERIFIED_SOURCE` [`UnitScript.cpp#L1660-L1662`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1660-L1662) |

## Связанные разделы

- [index.md](index.md), [support-matrix.md](support-matrix.md).
- [../units/experience.md](../units/experience.md), [../units/veterancy.md](../units/veterancy.md) — существующие страницы по опыту/ветеранству.
- [cloaking-detection.md](cloaking-detection.md), [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md) — маскировка и видимость.
- [tech-tree-research-upgrades.md](tech-tree-research-upgrades.md) — улучшения через Lua.
- [missions-campaigns-save.md](missions-campaigns-save.md) — сохранение пользовательского состояния.
- [custom-commands-and-events.md](custom-commands-and-events.md) — события `UnitExperience`/`UnitStunned`.
