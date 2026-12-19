# Оружие не стреляет

Симптомы: юнит выбирает цель/подходит, но выстрелов нет; оружие «молчит»
после выстрела/перезарядки; снаряды не появляются.

## Причины по механике оружия

### 1. Ошибки в weaponDef

- Нет/неверный `weaponDef` у unitDef (`weapons = { "name" }`), ошибки
  загрузки defs → см. [game-wont-load.md](game-wont-load.md).
- `ReloadTime`/`reload` (в Lua-таблице пересчитывается в кадры/секунды —
  проверяйте фактическое значение через `WeaponDefs[id]`), `stockpile`,
  `commandFire`, `manualfire`, `canAttack`, `targetable`, `interceptor`.
- `stockpileTime` (в 2025.06 negatives запрещены; 0 = прогресс
  останавливается — для Lua-реализации), `burst`/`burstRate`, `salvoSize`,
  `windup` (добавлен 2025.01) — проверьте параметры salvo/перезарядки.
- `onlyTargetCategory`/`badTargetCategory`/`targetBorder`/`minRange` —
  цель может не подходить или быть слишком близко/далеко.
- `weaponType` (Cannon, BeamLaser, LightningCannon, MissileLauncher, ...)
  определяет логику наведения/снаряда; ошибки в `projectile`/`model`/
  `cegTag` могут проявляться как отсутствие видимых выстрелов (но
  симуляционное оружие может при этом работать).

### 2. Скрипт юнита (`AimWeapon`/`FireWeapon`)

- В COB/LUS оружие использует piece-имена (например, `aim`, `fire` в
  `QueryWeapon`/`AimWeapon`/`FireWeapon`); если piece не найден, скрипт
  может не выдавать события готовности (см. [missing-model-pieces.md](missing-model-pieces.md)).
- LUS: `AimWeapon(weaponNum, heading, pitch)` должен вернуть углы/готовность
  (или `AimWeapon1/...` для конкретного оружия) и `FireWeapon(weaponNum)`
  должен инициировать выстрел; ошибки Lua в script-callin'ах логируются (см.
  [lua-script-errors.md](lua-script-errors.md)).
- В 2025.06 `script:AimWeapon` теперь получает **unit-relative** heading/pitch
  вместо world-space — старые скрипты нужно адаптировать (changelog 2026.06);
  см. [../migration/from-spring.md](../migration/from-spring.md).
- С 2025.06 `BeamLaser`/`LightningCannon` передают реальный `projectileID` в
  callin'ы (ранее `-1`) — старые гаджеты, ожидавшие `-1`, могут вести себя
  иначе.

### 3. Управление огнём

- `fireState = HOLD_FIRE` (юнит не стреляет сам) — переключите
  `CMD.FIRE_STATE`/`Spring.SetUnitFireState`? (проверьте API) или проверьте
  `Spring.GetUnitStates`.
- `manualfire`/`commandFire`/`noAutoTarget` — требуется ручная команда
  (`CMD.MANUALFIRE`/`CMD.ATTACK`) или `Spring.UnitWeaponFire`.
- `Spring.UnitWeaponHoldFire`/`UnitWeaponFire` из Lua-гаджетов и
  `AllowCommand`/`AllowWeaponTarget` могут блокировать стрельбу.
- `Spring.SetUnitWeaponState`? — проверяйте актуальный API в
  [../lua-api/index.md](../lua-api/index.md); динамические изменения оружия
  могут сбрасывать/менять перезарядку.

### 4. Цель/видимость/линия огня

- Нет цели в LOS/радаре, цель вне `weaponRange` или ближе `minRange`;
  `GetUnitWeaponTarget`/`GetUnitWeaponHaveFreeLineOfFire` помогут проверить.
- `CWeapon::HaveFreeLineOfFire`/`TraceRay`: в 2026.09 исправлены ложные
  «свободные» линии при старте луча под землёй/в клифе — оружие переставало
  стрелять; на старых версиях возможен этот баг
  ([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L136-L145)).
- Юнит под `MoveCtrl`/скриптовым управлением, оглушён, или цель стала
  нейтральной/невалидной; в 2026.09 исправлены пропадающие attack-приказы
  после смерти авто-выбранной цели.
- Самолёты/ракеты: `interceptor`/`interceptType`, `targetable`, `crash`
  (см. `fireAtCrashing` modrule).

## Диагностика

```lua
local u = Spring.GetSelectedUnits()[1]
if u and Spring.ValidUnitID(u) then
    for w = 1, 4 do
        local ok, state = pcall(Spring.GetUnitWeaponState, u, w)
        if ok and state then
            Spring.Echo("weapon", w, "state:", state)
            Spring.Echo("target:", Spring.GetUnitWeaponTarget(u, w))
            Spring.Echo("LOF:", Spring.GetUnitWeaponHaveFreeLineOfFire(u, w))
        end
    end
end
```

- Проверьте `infolog.txt` на ошибки загрузки weaponDefs/скриптов и Lua
  ошибки; включите `LogSections` (в т.ч. `Sound`/`Model` для визуальных
  эффектов).
- Проверьте, что в игре действительно есть снаряд/CEG (для визуально
  «молчащего» оружия может не быть эффекта, но урон идёт — проверьте
  `UnitDamaged`/здоровье цели).
- Проверьте `WeaponDefs[weaponDefID]` в Lua на значения `reload`,
  `range`, `commandfire`, `manualfire`, `onlytargetcategory`.
- Проследите `Sim::Weapon::*` таймеры в `/debug`/Tracy: обновляется ли оружие
  вообще.

## Ограничения

- Конкретная причина зависит от def/скрипта/гаджетов игры; запуски не
  выполнялись (`PARTIAL`).
- Точные имена полей Lua `WeaponDefs` отличаются от ключей def-файла и могут
  иметь масштабирование (например, reload/range); см.
  [../weapons/weapon-definition-guide.md](../weapons/weapon-definition-guide.md)
  и [../file-formats/configuration.md](../file-formats/configuration.md).

## Связанные разделы

- [units-not-attacking.md](units-not-attacking.md),
  [missing-model-pieces.md](missing-model-pieces.md),
  [animations-not-working.md](animations-not-working.md)
- [../weapons/index.md](../weapons/index.md),
  [../weapons/weapon-types.md](../weapons/weapon-types.md),
  [../weapons/reload-burst-accuracy.md](../weapons/reload-burst-accuracy.md)
- [../configuration/modrules.md](../configuration/modrules.md)
- [../migration/from-spring.md](../migration/from-spring.md)

## Источники

`rts/Sim/Weapons/*`, `rts/Sim/Units/Scripts/LuaUnitScript.cpp`,
`rts/Lua/LuaSyncedRead.cpp`, `rts/Game/TraceRay.cpp`,
`doc/site/content/changelogs/changelog-2025-06.markdown`,
`doc/site/content/changelogs/changelog-2026-06.markdown`,
`doc/site/content/changelogs/changelog-2026-09.markdown`.
