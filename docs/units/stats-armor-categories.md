# Характеристики, броня и категории

**Статус:** `VERIFIED_SOURCE`. Полный список полей — [`UnitDef` reference](../definitions/unitdefs/reference.md); машинно-читаемый индекс — `inventory/unitdefs.json`.

## Здоровье и живучесть

| Поле `UnitDef` | Смысл | Где читается |
|---|---|---|
| `health` (legacy `maxDamage`, по умолчанию 100) | Базовое максимальное здоровье; `<= 0` — ошибка загрузки | `UnitDef.cpp#L328` |
| `autoHeal` / `idleAutoHeal` / `idleTime` | Пассивная регенерация за кадр slow-update и дополнительная после простоя `idleTime` кадров (по умолчанию 10/600) | `Unit.cpp#L1179` |
| `hideDamage` | Скрывать здоровье вражеским наблюдателям (Lua `GetUnitHealth` вернёт `nil`) | `LuaSyncedRead.cpp#L4201` |
| `damageModifier` → `armoredMultiple`, `armorType` | Множитель входящего урона и индекс класса брони | `UnitDef.cpp#L474`, `Unit.cpp#L1420` |

Во время игры `health`/`maxHealth` могут меняться Lua (`Spring.SetUnitHealth`, `SetUnitMaxHealth`) и опытом (`AddExperience`); `recentDamage` (для `Killed`) затухает на 10% за кадр в `CUnit::UpdateState` ([`Unit.cpp#L754`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L754)). `Spring.SetUnitHealth` с таблицей умеет менять `health`, `capture`, `paralyze`, `build`; см. также `Spring.AddUnitDamage(unitID, damage, paralyze?, attackerID?, weaponDefID?, impulseX,Y,Z)`.

## Броня и таблица урона

Броня задаётся не отдельным полем `UnitDef`, а таблицей `ArmorDefs` из `armor.txt` ([`armordefs.lua#L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/armordefs.lua#L15)). `CDamageArrayHandler::Init` ([`DamageArrayHandler.cpp#L30`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DamageArrayHandler.cpp#L30)):

- Всегда есть индекс `0` — `default`.
- Для каждой категории (`tanks`, `infantry`, …) создаётся отдельный индекс; имена юнитов из её списка отображаются на этот индекс.
- **Имя юнита** сопоставляется с категориями `ArmorDefs`. В `UnitDef.cpp` `armorType = damageArrayHandler.GetTypeFromName(name)` — движок ищет имя юнита (в нижнем регистре) в карте категорий; если имя не найдено, возвращается `0` (`default`) ([`DamageArrayHandler.cpp#L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DamageArrayHandler.cpp#L90)). Явного входного ключа `armorType` в `UnitDef` нет: принадлежность к бронеклассу задаётся перечислением юнита в `armor.txt`/`ArmorDefs`. Lua-прокси `UnitDefs[id].armorType` возвращает уже числовой индекс ([`LuaUnitDefs.cpp#L734`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L734)).
- Порядок индексов зависит от отсортированных ключей таблицы `ArmorDefs` (`GetKeys` сортирует), поэтому не хардкодьте числовые индексы между модами.

Урон оружия хранится в `DamageArray`/`DynDamageArray` ([`rts/Sim/Misc/DamageArray.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DamageArray.h#L17)):

- `damages[i]` — урон по бронеклассу `i`; `SetDefaultDamage` заполняет все индексы значением по умолчанию. В `WeaponDef.cpp` таблица `damage` читается как `damage.default` + пары `имя_брони = значение`; переопределённые значения пишутся через `GetTypeFromName`.
- `paralyzeDamageTime` — длительность паралича (секунды), `impulseFactor`/`impulseBoost` — импульс, `craterMult`/`craterBoost` — кратеринг; `DynDamageArray` добавляет `dynDamageExp`, `dynDamageMin`, `dynDamageRange`, `dynDamageInverted`, `damageAreaOfEffect`, `craterAreaOfEffect`, `edgeEffectiveness`, `explosionSpeed`.

Поток урона в `CUnit::DoDamage` ([`Unit.cpp#L1391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1391)):

1. `baseDamage = damages.Get(armorType)`. Для не-коллизионного урона положительный урон умножается на `curArmorMultiple` (фланкирующий бонус, `GetFlankingDamageBonus`) и на `armoredMultiple`.
2. Вызывается `UnitPreDamaged(unitID, unitDefID, team, damage, paralyzer, weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)` → возвращает `newDamage, impulseMult`. Гаджет может изменить урон/импульс или вернуть нулевой урон.
3. Вызывается `script->WorldHitByWeapon(dir, weaponDefID, baseDamage)` — Lua/COB callin `HitByWeapon(x, z, weaponDefID, damage)` может вернуть изменённый урон (`LuaUnitScript.cpp#L681`).
4. `ApplyImpulse((impulse * impulseMult) / mass)`; затем `ApplyDamage`: при `paralyzeDamageTime == 0` уменьшается `health`, иначе копится `paralyzeDamage` (см. ниже). При положительном уроне атакующий получает опыт.
5. `UnitDamaged(...)` (Lua) получает урон, `paralyzer`, `weaponDefID`, `projectileID`, `attackerID`; при `health <= 0` вызывается `KillUnit`.

**Осторожно с фланкированием:** `flankingBonusMode`, `flankingBonusDir`, `flankingBonusMax/Min`, `flankingBonusMobilityAdd` настраиваются в `UnitDef` (значения по умолчанию из `ModInfo`: режим 1, max 1.9, min 0.9). Бонус меняет множитель урона в `DoDamage` до `armoredMultiple`; см. `CUnit::GetFlankingDamageBonus` ([`Unit.cpp#L1259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1259)). Замедление/ускорение восстановления направления задаётся `flankingBonusMobilityAdd` и доступно в Lua (`GetUnitFlanking`, `SetUnitFlanking`).

## Паралич (стан)

- `WeaponDef::paralyzer=true` выставляет `paralyzeDamageTime > 0` для таблицы урона; тогда урон идёт не в `health`, а в `paralyzeDamage` ([`Unit.cpp#L1347`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1347)).
- Максимум накопленного паралича ограничен, скорость распада зависит от `modInfo.paralyzeDeclineRate` (по умолчанию 40) и `modInfo.paralyzeOnMaxHealth` (по умолчанию `true`): в `SlowUpdate` `paralyzeDamage` уменьшается на `baseHealth * dt / paralyzeDeclineRate`.
- Если `paralyzeDamage >= baseHealth` (при `paralyzeOnMaxHealth` — `maxHealth`, иначе текущее `health`), вызывается `SetStunned(true)`. Оглушённый юнит не обновляет команды/оружие как обычно, не перезаряжает оружие (`UpdateState` увеличивает `reloadStatus`), но получает урон; `UnitStunned` уведомляет Lua. При спаде паралича `SetStunned(false)`, движение возобновляется.
- Lua: `Spring.GetUnitIsStunned` возвращает `stunned, paralyzeDamage`; `Spring.SetUnitHealth` с полем `paralyze` и `Spring.AddUnitDamage(..., paralyze)`.

## Категории юнитов (`category` / `noChaseCategory`)

`UnitDef.category` — это строка категорий, разбираемая `CCategoryHandler` в битовую маску; `noChaseCategory` — категории, которые юнит не преследует. В Lua:

- `UnitDefs[id].springCategories` — набор категорий (биты) как таблица `имя = true`;
- `UnitDefs[id].modCategories` — исходные строки (в нижнем регистре), `CategorySetFromString`;
- `UnitDefs[id].noChaseCategories` — аналогично для `noChaseCategory`.

Эти же маски образуют `unit->category`, которую проверяют:

- `WeaponDef`-related `UnitDefWeapon::onlyTargetCat` / `badTargetCat` (destroyable из `UnitDef::ParseWeaponsTable`, см. `UnitDef.cpp#L756`);
- `CUnit::AttackUnit`/оружие `TestTarget` (`(target->category & onlyTargetCategory) == 0` → нельзя целиться; `badTargetCategory` понижает приоритет в `AutoTarget`, [`Weapon.cpp#L733`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L733));
- `noChaseCategory` — запрет преследования целей определённых категорий в `CMobileCAI`.

Категории не влияют на получаемый урон (это делают броня и `armorType`) — их используют для правил выбора целей.

## Производные параметры и проверки

- `UnitDefHandler::SanitizeUnitDefs()` очищает `wreckName`, если соответствующий `FeatureDef` не найден, и запрещает фабрикам `canAssist` (`UnitDefHandler.cpp#L195`).
- `UnitDef::ParseWeaponsTable` допускает до `MAX_WEAPONS_PER_UNIT = 32` оружий; пропуск первых позиций заполняется `NoWeapon`; `maxWeaponRange` и `maxCoverage` вычисляются там же.
- `maxThisUnit` ограничивает число юнитов данного типа на команду; `CanBuildUnit` проверяет это и лимит команды (`UnitHandler.cpp#L287`).

## Связанные страницы

- [Опыт и ветеранство](experience.md) · [Урон и броня оружия](../weapons/damage-and-armor.md) · [Смерть и обломки](wrecks-and-death.md)
- [Lua callin `UnitPreDamaged`](../lua/unit-scripts.md) — если страница Lua API ещё не сгенерирована, см. `LuaHandleSynced.cpp#L1475`.
- [Сгенерированный справочник UnitDef](../definitions/unitdefs/reference.md)
