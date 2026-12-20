# Опыт (experience)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`Unit.cpp`, `ModInfo.cpp`, `Weapon.cpp`, `LuaSyncedRead.cpp`, `LuaSyncedCtrl.cpp`).

Опыт — числовая характеристика конкретного юнита, которая растёт за нанесённый врагу урон и даёт бонусы к здоровью, `power`, перезарядке и (если мод включил) точности. Страница описывает, как начисляется опыт, какие бонусы он даёт и как управлять им из Lua.

## Модель

- `experience` — накопленное значение (float, может быть большим).
- `limExperience = experience / (experience + 1)` — нормированная величина [0, 1), используемая во всех формулах бонусов (`CUnit::AddExperience`, [`Unit.cpp#L1513`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1513)). `experience = 0` → `lim=0`; 1 → 0.5; 3 → 0.75; 9 → 0.9.
- Максимальный `limExperience` не задан; баланс держится на `modInfo` коэффициентах опыта.

## Как начисляется опыт

В `CUnit::DoDamage` ([`Unit.cpp#L1441-L1448`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1441)) после применения урона по врагу:

```text
scaledExpMod = 0.1 * modInfo.unitExpMultiplier * (victim.power / attacker.power)
scaledDamage = max(0, baseDamage + min(0, health)) / maxHealth
attacker->AddExperience(scaledExpMod * scaledDamage)
```

где `power` берётся у жертвы и атакующего (`unitDef->power`, по умолчанию `max(металл + энергия/60, ...)`; при `power < 0.001` зажимается до `0.001`, `UnitDef.cpp#L660-L670`), `baseDamage` — урон после `UnitPreDamaged`/`HitByWeapon`/множителей брони, `health` — здоровье жертвы **после** урона (поэтому оверкилл не учитывается). Опыт получает только атакующий, если он есть и не союзник жертве.

Особенности:

- Параличащий урон (`paralyzer`): `experienceMod *= 0.1`, и опыт за оглушённую цель дополнительно умножается на `(1 - IsStunned())`, то есть за добивание уже оглушённой цели опыта нет (`Unit.cpp#L1349-L1369`).
- Урон от столкновений (`DAMAGE_COLLISION_*`) не даёт опыта (проверка `!isCollision`).
- Самоурон/урон союзникам не даёт опыта (проверка `!Ally(...)`).
- Восстановление здоровья (отрицательный `baseDamage`) опыта не даёт.
- Атакующий может быть без владельца (стихийный урон/скрипт) — опыт не начисляется.

## Бонусы опыта

Коэффициенты берутся из `gamedata/modrules.lua` секции `[modrules]` → `experience` (`CModInfo::Init`, [`ModInfo.cpp#L348-L356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L348)):

| Ключ `modrules.lua` | Поле `ModInfo` | Значение по умолчанию (`ModInfo::ResetState`) | Эффект |
|---|---|---|---|
| `experienceMult` | `unitExpMultiplier` | `1.0` | множитель получаемого опыта |
| `powerScale` | `unitExpPowerScale` | `1.0` | `power = def.power * (1 + lim * scale)` |
| `healthScale` | `unitExpHealthScale` | `0.7` | `maxHealth = def.health * (1 + lim * scale)` |
| `reloadScale` | `unitExpReloadScale` | `0.4` | `reloadSpeed = 1 + lim * scale` (делитель времени перезарядки) |
| `experienceGrade` | `unitExpGrade` | `0.0` | шаг уровня для callin `UnitExperience` (0 = отключено) |

Значения по умолчанию заданы в `CModInfo::ResetState` (`ModInfo.cpp#L81-L87`): `unitExpMultiplier=1.0`, `unitExpPowerScale=1.0`, `unitExpHealthScale=0.7`, `unitExpReloadScale=0.4`, `unitExpGrade=0.0`. В `modrules.lua` (секция `experience`, ключи `experienceMult`, `powerScale`, `healthScale`, `reloadScale`, `experienceGrade`) их можно переопределить; `CModInfo::Init` читает их из файла (`ModInfo.cpp#L348-L356`).

Пример настройки в `gamedata/modrules.lua`:

```lua
return {
    experience = {
        experienceMult  = 1.0,
        powerScale      = 1.0,
        healthScale     = 0.7,
        reloadScale     = 0.4,
        experienceGrade = 1000, -- включить событие UnitExperience каждые 1000 опыта
    },
}
```

Дополнительно от опыта зависят (см. [veterancy.md](veterancy.md)):

- `WeaponDef::ownerExpAccWeight` — уменьшение неточности (`ExperienceErrorScale()`).
- `WeaponDef::leadBonus` — добавка к пределу упреждения (`leadLimit + leadBonus * owner.experience`).
- `Weapon.cpp#L804` — `predictSpeedMod` (ошибка оценки скорости цели в `SlowUpdate`).

## События и Lua

- `UnitExperience(unitID, unitDefID, team, experience, oldExperience)` — вызывается в `AddExperience` при смене `floor(experience / expGrade)`, если `expGrade != 0`. `LuaHandle.cpp#L1506`.
- `Spring.GetUnitExperience(unitID)` → `experience, limXp` (`LuaSyncedRead.cpp#L4392`).
- `Spring.SetUnitExperience(unitID, experience)` (`LuaSyncedCtrl.cpp#L2808-L2817`) вызывает `AddExperience(max(0, experience) - unit->experience)` — устанавливает точное значение (отрицательное зажимается в 0), пересчитывает `limExperience`, `power`, `reloadSpeed`, `maxHealth`/`health`; если `expGrade != 0` и изменилась целая часть `experience / expGrade`, вызывается `UnitExperience`. `AddExperience` содержит `assert(experience + exp >= 0)`, поэтому уменьшение до неотрицательного значения безопасно. `Spring.AddUnitExperience(unitID, delta)` (`LuaSyncedCtrl.cpp#L2827-L2837`) передаёт `max(-unit->experience, delta)`, чтобы итог не стал отрицательным.
- `Spring.SetExperienceGrade(expGrade, powerScale?, healthScale?, reloadScale?)` — меняет `globalUnitParams` (только при `FullCtrl`, т.е. для гаджетов с нужными правами). В обычном режиме (без cheat) можно менять только `expGrade`.
- `COB.VETERAN_LEVEL` — `int(100 * experience)` (не `lim`), см. `UnitScript.cpp#L1132`.
- В Lua unit script: `Spring.GetUnitExperience(unitID)`.

## Иллюстративный гаджет: бонус к здоровью при повышении

```lua
-- Не запускался в движке; демонстрирует вызов API.
function gadget:UnitExperience(unitID, unitDefID, team, exp, oldExp)
    local _, limXp = Spring.GetUnitExperience(unitID)
    -- Пример собственного бонуса: +10% maxHealth на каждом рубеже limXp 0.5
    if limXp >= 0.5 and oldExp / (oldExp + 1) < 0.5 then
        local health, maxHealth = Spring.GetUnitHealth(unitID)
        Spring.SetUnitMaxHealth(unitID, maxHealth * 1.1)
    end
end
```

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `UnitExperience` не вызывается | `experienceGrade`/`expGrade` равен 0 по умолчанию | Задайте `experience.experienceGrade` в `modrules.lua` или `Spring.SetExperienceGrade(...)` |
| Опыт не растёт | Юнит не наносит урон, урон союзникам/по себе, урон от столкновений или по уже оглушённой цели | Проверьте `attackerID`/`UnitPreDamaged` и `IsStunned`; учтите множитель `0.1` для парализатора |
| `Spring.SetUnitExperience(unitID, -1)` обнуляет опыт | Отрицательное значение зажимается в 0 | Передавайте неотрицательное число; для снятия опыта используйте безопасное уменьшение |
| Точность не растёт с опытом | `WeaponDef.ownerExpAccWeight` по умолчанию `0` | Задайте `ownerExpAccWeight` в `WeaponDef` (например, `0.5`) |
| `SetExperienceGrade` частично не действует | Масштабы (`powerScale`/`healthScale`/`reloadScale`) меняются только при `FullCtrl`/cheat | В обычном режиме меняйте только `expGrade` или используйте гаджет с правами |
| Здоровье прыгает при опыте | `AddExperience` пересчитывает `maxHealth` и масштабирует текущее здоровье | Учитывайте это в обработчиках `UnitExperience`/лечении |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **`AddExperience`** ([`Unit.cpp#L1513`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1513)) обновляет `experience`, `limExperience`, `power`, `reloadSpeed`, `maxHealth` и пропорционально текущее `health`; при `expGrade != 0` и изменении целой части `experience / expGrade` вызывает `UnitExperience`. Формулы `power`/`maxHealth`/`reloadSpeed` — в таблице бонусов выше и в [veterancy.md](veterancy.md).

    **Начисление в `DoDamage`:** `scaledExpMod = 0.1 * experienceMod * (power / attacker->power)`, где `power` — `UnitDef`-поле жертвы (с дефолтом из `metalCost + energyCost/60` и клампом `1e-3`); `scaledDamage = max(0, baseDamage + min(0, health)) / maxHealth`. Для парализатора `experienceMod *= 0.1`, а при добивании оглушённой цели дополнительно `(1 - IsStunned())` (`Unit.cpp#L1349-L1369`). Коллизионный урон (`DAMAGE_COLLISION_*`) не даёт опыта (`!isCollision`); союзный/собственный урон — проверка `!Ally(...)`; отрицательный `baseDamage` (лечение) опыта не даёт; без атакующего — не начисляется.

    **`ModInfo`:** `CModInfo::ResetState` (`ModInfo.cpp#L81-L87`) задаёт `unitExpMultiplier=1.0`, `unitExpPowerScale=1.0`, `unitExpHealthScale=0.7`, `unitExpReloadScale=0.4`, `unitExpGrade=0.0`; `CModInfo::Init` читает секцию `experience` (`ModInfo.cpp#L348-L356`). `WeaponDef::ownerExpAccWeight` (по умолчанию `0.0f`, `WeaponDef.cpp#L543`) управляет `ExperienceErrorScale()`; `leadBonus` используется в `Weapon.cpp#L1677`; `predictSpeedMod` — `Weapon.cpp#L804`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Unit.cpp#L1391` — `DoDamage` и начисление опыта](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1391)
    - [`rts/Sim/Units/Unit.cpp#L1513` — `AddExperience`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1513)
    - [`rts/Sim/Misc/ModInfo.cpp#L348` — парсинг секции `experience`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L348)
    - [`rts/Sim/Weapons/Weapon.cpp#L1677` — `leadBonus`/`ExperienceErrorScale`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1677)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L2808`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2808) — `SetUnitExperience`/`AddUnitExperience`.
    - Гаджет-пример и `modrules.lua`-фрагмент иллюстративные; имена API и ключей сверены с исходниками.

## Связанные материалы

- [Ветеранство](veterancy.md) · [Характеристики и броня](stats-armor-categories.md) · [Оружие: перезарядка и точность](../weapons/reload-burst-accuracy.md)
- [ModRules](../configuration/modrules.md) · [Сгенерированный справочник UnitDef](../definitions/unitdefs/reference.md) · [Примеры для юнитов](examples.md)

## Следующий шаг

Изучите [ветеранство и ранги](veterancy.md).
