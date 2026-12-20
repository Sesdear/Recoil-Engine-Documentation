# Характеристики, броня и категории

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE`. Полный список полей — [`UnitDef` reference](../definitions/unitdefs/reference.md); машинно-читаемый индекс — `inventory/unitdefs.json`.

Страница о том, как у юнита задаются здоровье, урон по классам брони, паралич и категории целей. Здесь вы найдёте практическую настройку `UnitDef`, `armor.txt` и `WeaponDef`, а технические подробности расчёта урона спрятаны в раскрывающемся блоке.

## Здоровье и живучесть

| Поле `UnitDef` | Смысл | Где читается |
|---|---|---|
| `health` (legacy `maxDamage`, по умолчанию 100) | Базовое максимальное здоровье; `<= 0` — ошибка загрузки | `UnitDef.cpp#L328` |
| `autoHeal` / `idleAutoHeal` / `idleTime` | Пассивная регенерация за кадр slow-update и дополнительная после простоя `idleTime` кадров (по умолчанию 10/600) | `Unit.cpp#L1179` |
| `hideDamage` | Скрывать здоровье вражеским наблюдателям (Lua `GetUnitHealth` вернёт `nil`) | `LuaSyncedRead.cpp#L4201` |
| `damageModifier` → `armoredMultiple`, `armorType` | Множитель входящего урона и индекс класса брони | `UnitDef.cpp#L474`, `Unit.cpp#L1420` |

Во время игры `health`/`maxHealth` могут меняться Lua (`Spring.SetUnitHealth`, `Spring.SetUnitMaxHealth`) и опытом (`AddExperience`); `recentDamage` (для `Killed`) затухает на 10% за кадр в `CUnit::UpdateState` ([`Unit.cpp#L754`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L754)). `Spring.SetUnitHealth` с таблицей умеет менять `health`, `capture`, `paralyze`, `build`; см. также `Spring.AddUnitDamage(unitID, damage, paralyze?, attackerID?, weaponDefID?, impulseX,Y,Z)`.

### Практический пример: здоровье из Lua

```lua
-- Synced-гаджет: лечит юнит до 50% и сообщает его состояние.
function gadget:UnitDamaged(unitID, unitDefID, teamID, damage)
    local health, maxHealth, paralyze, capture, build = Spring.GetUnitHealth(unitID)
    if not health then
        return
    end
    Spring.Echo(string.format("HP %.0f/%.0f paralyze=%.1f capture=%.1f build=%.2f",
        health, maxHealth, paralyze or 0, capture or 0, build or 1))
    if health < maxHealth * 0.5 then
        Spring.SetUnitHealth(unitID, { health = maxHealth * 0.5 })
    end
end
```

`Spring.SetUnitHealth(unitID, { health = value })` меняет только один параметр, не сбрасывая остальные; таблица с `capture`, `paralyze` или `build` работает так же.

## Броня и таблица урона

Броня задаётся не отдельным полем `UnitDef`, а таблицей `ArmorDefs` из `armor.txt` ([`armordefs.lua#L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/armordefs.lua#L15)). `CDamageArrayHandler::Init` ([`DamageArrayHandler.cpp#L30`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DamageArrayHandler.cpp#L30)):

- Всегда есть индекс `0` — `default`.
- Для каждой категории (`tanks`, `infantry`, …) создаётся отдельный индекс; имена юнитов из её списка отображаются на этот индекс.
- **Имя юнита** сопоставляется с категориями `ArmorDefs`. В `UnitDef.cpp` `armorType = damageArrayHandler.GetTypeFromName(name)` — движок ищет имя юнита (в нижнем регистре) в карте категорий; если имя не найдено, возвращается `0` (`default`) ([`DamageArrayHandler.cpp#L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DamageArrayHandler.cpp#L90)). Явного входного ключа `armorType` в `UnitDef` нет: принадлежность к бронеклассу задаётся перечислением юнита в `armor.txt`/`ArmorDefs`. Lua-прокси `UnitDefs[id].armorType` возвращает уже числовой индекс ([`LuaUnitDefs.cpp#L734`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L734)).
- Порядок индексов зависит от отсортированных ключей таблицы `ArmorDefs` (`GetKeys` сортирует), поэтому не хардкодьте числовые индексы между модами.

Урон оружия хранится в `DamageArray`/`DynDamageArray` ([`rts/Sim/Misc/DamageArray.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DamageArray.h#L17)):

- `damages[i]` — урон по бронеклассу `i`; `SetDefaultDamage` заполняет все индексы значением по умолчанию. В `WeaponDef.cpp` таблица `damage` читается как `damage.default` + пары `имя_брони = значение`; переопределённые значения пишутся через `GetTypeFromName`.
- `paralyzeDamageTime` — длительность паралича (секунды), `impulseFactor`/`impulseBoost` — импульс, `craterMult`/`craterBoost` — кратеринг; `DynDamageArray` добавляет `dynDamageExp`, `dynDamageMin`, `dynDamageRange`, `dynDamageInverted`, `damageAreaOfEffect`, `craterAreaOfEffect`, `edgeEffectiveness`, `explosionSpeed`.

### Практический пример: класс брони и урон

Файл `armor.txt` в корне игры (TDF):

```ini
[tanks]
{
    battle_tank = 1;
    light_turret = 1;
}

[infantry]
{
    light_infantry = 1;
}
```

В имени секции `[tanks]` используется имя бронекласса, а ключи внутри — внутренние имена юнитов (`UnitDefs[id].name`). После этого в `WeaponDef` можно переопределить урон:

```lua
-- weapons/tank_cannon.lua (фрагмент)
damage = {
    default = 100, -- все остальные классы, включая неизвестные
    tanks   = 120, -- юниты из [tanks] в armor.txt
    infantry = 150,
}
```

Если имя бронекласса в `damage` неизвестно, `GetTypeFromName` вернёт `0`, и пара будет пропущена парсером (см. [weapondefs](../definitions/weapondefs/index.md)).

**Осторожно с фланкированием:** `flankingBonusMode`, `flankingBonusDir`, `flankingBonusMax/Min`, `flankingBonusMobilityAdd` настраиваются в `UnitDef` (значения по умолчанию из `ModInfo`: режим 1, max 1.9, min 0.9). Бонус меняет множитель урона в `DoDamage` до `armoredMultiple`; см. `CUnit::GetFlankingDamageBonus` ([`Unit.cpp#L1259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1259)). Замедление/ускорение восстановления направления задаётся `flankingBonusMobilityAdd` и доступно в Lua (`GetUnitFlanking`, `SetUnitFlanking`).

## Паралич (стан)

- `WeaponDef::paralyzer=true` выставляет `paralyzeDamageTime > 0` для таблицы урона; тогда урон идёт не в `health`, а в `paralyzeDamage` ([`Unit.cpp#L1347`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1347)).
- Максимум накопленного паралича ограничен, скорость распада зависит от `modInfo.paralyzeDeclineRate` (по умолчанию 40) и `modInfo.paralyzeOnMaxHealth` (по умолчанию `true`): в `SlowUpdate` `paralyzeDamage` уменьшается на `baseHealth * dt / paralyzeDeclineRate`.
- Если `paralyzeDamage >= baseHealth` (при `paralyzeOnMaxHealth` — `maxHealth`, иначе текущее `health`), вызывается `SetStunned(true)`. Оглушённый юнит не обновляет команды/оружие как обычно, не перезаряжает оружие (`UpdateState` увеличивает `reloadStatus`), но получает урон; `UnitStunned` уведомляет Lua. При спаде паралича `SetStunned(false)`, движение возобновляется.
- Lua: `Spring.GetUnitIsStunned` возвращает `stunned, paralyzeDamage`; `Spring.SetUnitHealth` с полем `paralyze` и `Spring.AddUnitDamage(..., paralyze)`.

Пример парализующего оружия:

```lua
-- weapons/stun_rifle.lua (иллюстративно)
return {
    stun_rifle = {
        name = "Stun Rifle",
        weaponType = "Rifle",
        range = 180,
        reloadTime = 1.5,
        paralyzer = true,
        paralyzeTime = 4,
        damage = { default = 40 },
    },
}
```

## Категории юнитов (`category` / `noChaseCategory`)

`UnitDef.category` — это строка категорий, разбираемая `CCategoryHandler` в битовую маску; `noChaseCategory` — категории, которые юнит не преследует. В Lua:

- `UnitDefs[id].springCategories` — набор категорий (биты) как таблица `имя = true`;
- `UnitDefs[id].modCategories` — исходные строки (в нижнем регистре), `CategorySetFromString`;
- `UnitDefs[id].noChaseCategories` — аналогично для `noChaseCategory`.

Пример:

```lua
-- units/battle_tank.lua (фрагмент)
category       = "tank ground heavy",
noChaseCategory = "air",
```

Эти же маски образуют `unit->category`, которую проверяют:

- `WeaponDef`-related `UnitDefWeapon::onlyTargetCat` / `badTargetCat` (destroyable из `UnitDef::ParseWeaponsTable`, см. `UnitDef.cpp#L756`);
- `CUnit::AttackUnit`/оружие `TestTarget` (`(target->category & onlyTargetCategory) == 0` → нельзя целиться; `badTargetCategory` понижает приоритет в `AutoTarget`, [`Weapon.cpp#L733`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L733));
- `noChaseCategory` — запрет преследования целей определённых категорий в `CMobileCAI`.

Категории не влияют на получаемый урон (это делают броня и `armorType`) — их используют для правил выбора целей.

## Производные параметры и проверки

- `UnitDefHandler::SanitizeUnitDefs()` очищает `wreckName`, если соответствующий `FeatureDef` не найден, и запрещает фабрикам `canAssist` (`UnitDefHandler.cpp#L195`).
- `UnitDef::ParseWeaponsTable` допускает до `MAX_WEAPONS_PER_UNIT = 32` оружий; пропуск первых позиций заполняется `NoWeapon`; `maxWeaponRange` и `maxCoverage` вычисляются там же.
- `maxThisUnit` ограничивает число юнитов данного типа на команду; `CanBuildUnit` проверяет это и лимит команды (`UnitHandler.cpp#L287`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Юнит получает урон `default`, хотя добавлен в категорию брони | В `armor.txt` секция не загружена, имя юнита внутри набрано с ошибкой или не совпадает с ключом `UnitDef` | Сверьте секции `armor.txt` и `UnitDefs[id].name`; проверьте `UnitDefs[id].armorType` (должен быть `> 0`) |
| Урон по классу из `damage` не применяется | В `damage` указано несуществующее имя бронекласса | Сверьте имена секций `armor.txt`; неизвестная пара молча пропускается |
| `maxDamage` в конфиге не сработал как ожидалось | Это legacy-имя; `health` имеет приоритет | Используйте `health` |
| `Spring.GetUnitHealth` вернул `nil` для врага | Включён `hideDamage` или юнит вне видимости | Для скрытого здоровья проверьте `hideDamage` и LOS |
| Юнит не оглушается от `paralyzer = true` | Не задан `paralyzeTime` или урон пришёл через `paralyzer = false` в API | Проверьте `paralyzeTime` и `Spring.GetUnitIsStunned` |
| Оружие не атакует цели нужной категории | `onlyTargetCategory`/`badTargetCategory` заданы в `UnitDef.weapons` строкой с ошибкой или не на тех юнитах | Проверьте строку категорий и `UnitDefs[id].weapons[i]` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Поток урона в `CUnit::DoDamage`** ([`Unit.cpp#L1391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1391)):

    1. `baseDamage = damages.Get(armorType)`. Для не-коллизионного урона положительный урон умножается на `curArmorMultiple` (фланкирующий бонус, `GetFlankingDamageBonus`) и на `armoredMultiple`.
    2. Вызывается `UnitPreDamaged(unitID, unitDefID, team, damage, paralyzer, weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)` → возвращает `newDamage, impulseMult`. Гаджет может изменить урон/импульс или вернуть нулевой урон.
    3. Вызывается `script->WorldHitByWeapon(dir, weaponDefID, baseDamage)` — Lua/COB callin `HitByWeapon(x, z, weaponDefID, damage)` может вернуть изменённый урон (`LuaUnitScript.cpp#L681`).
    4. `ApplyImpulse((impulse * impulseMult) / mass)`; затем `ApplyDamage`: при `paralyzeDamageTime == 0` уменьшается `health`, иначе копится `paralyzeDamage` (см. ниже). При положительном уроне атакующий получает опыт.
    5. `UnitDamaged(...)` (Lua) получает урон, `paralyzer`, `weaponDefID`, `projectileID`, `attackerID`; при `health <= 0` вызывается `KillUnit`.

    **Детали Health/armor:** `autoHeal`/`idleAutoHeal` читаются в `UnitDef.cpp` как значения в секунду, умноженные на `UNIT_SLOWUPDATE_RATE * INV_GAME_SPEED`; в `CUnit::SlowUpdate` начисляются `idleAutoHeal * (restTime > idleTime)` и `autoHeal`. `recentDamage` используется в `Killed` и затухает примерно на 10% за кадр. `Spring.SetUnitHealth` с таблицей принимает `health`, `capture`, `paralyze`, `build`; `Spring.AddUnitDamage` проходит через `DoDamage` с attackerID/weaponDefID и импульсом.

    **Пример гаджета `UnitPreDamaged`:**

    ```lua
    function gadget:UnitPreDamaged(unitID, unitDefID, unitTeam, damage, paralyzer,
                                    weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)
        if paralyzer then
            return damage * 1.25, 1.0
        end
        return damage, 1.0
    end
    ```

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Misc/DamageArrayHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DamageArrayHandler.cpp#L30) — индексы брони и `GetTypeFromName`.
    - [`rts/Sim/Units/Unit.cpp#L1391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1391) — `DoDamage`.
    - [`rts/Sim/Units/Unit.cpp#L1259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1259) — фланкирующий бонус.
    - [`rts/Sim/Units/UnitDef.cpp#L474`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L474) — `damageModifier`, `armorType`.
    - [`rts/Lua/LuaSyncedRead.cpp#L4201`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4201) — `hideDamage` в `GetUnitHealth`.
    - [`rts/Lua/LuaUnitDefs.cpp#L734`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L734) — экспорт `armorType`.
    - Примеры конфигураций на странице иллюстративные; одна и та же оговорка: проверены по исходникам, но не запускались отдельным runtime-логом.
    - [Lua callin `UnitPreDamaged`](../lua/unit-scripts.md) — если страница Lua API ещё не сгенерирована, см. `LuaHandleSynced.cpp#L1475`.

## Связанные материалы

- [Опыт и ветеранство](experience.md) · [Урон и броня оружия](../weapons/damage-and-armor.md) · [Смерть и обломки](wrecks-and-death.md)
- [Сгенерированный справочник UnitDef](../definitions/unitdefs/reference.md) · [Определения WeaponDef](../definitions/weapondefs/index.md)
- [Примеры для юнитов](examples.md) · [Жизненный цикл](lifecycle.md)

## Следующий шаг

Изучите [основы движения](movement-basics.md): скорость, ускорение, поворот и `MoveDef`.
