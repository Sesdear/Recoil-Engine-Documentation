# Оружие не стреляет

Симптомы: юнит выбирает цель/подходит, но выстрелов нет; оружие «молчит»
после выстрела/перезарядки; снаряды не появляются. Страница разбирает причины
по механике оружия и даёт проверенные рецепты диагностики для Recoil Engine
**2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). API и
сообщения сверены с pinned-исходниками (`LuaSyncedRead.cpp`,
`LuaSyncedCtrl.cpp`, `Command.h`); запуски в этом окружении не выполнялись
(`PARTIAL`).

## Быстрая проверка

1. **Есть ли оружие у юнита:** `weapons = { "weapon_name" }` в unitDef и
   корректный `WeaponDefs["weapon_name"]`. Ошибки defs прерывают загрузку
   ([game-wont-load.md](game-wont-load.md)).
2. **Состояние огня:** `fireState` не `HOLD_FIRE` (0). Проверьте
   `Spring.GetUnitStates(unitID)`; переключение — только командой
   `CMD.FIRE_STATE` (см. рецепт ниже).
3. **Цель и линия огня:** есть ли валидная цель и свободна ли линия огня
   (`Spring.GetUnitWeaponTarget`, `Spring.GetUnitWeaponCanFire`,
   `Spring.GetUnitWeaponHaveFreeLineOfFire`).
4. **Скрипт юнита:** `AimWeapon`/`FireWeapon`/`QueryWeapon` в COB/LUS
   корректно вызываются и возвращают готовность.
5. **Блокировки:** `AllowCommand`, `AllowWeaponTarget`, `manualfire`,
   `commandFire`, `Spring.UnitWeaponHoldFire`.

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
- `weaponType` (`Cannon`, `BeamLaser`, `LightningCannon`, `MissileLauncher`,
  ...) определяет логику наведения/снаряда; ошибки в `projectile`/`model`/
  `cegTag` могут проявляться как отсутствие видимых выстрелов (но
  симуляционное оружие может при этом работать).

### 2. Скрипт юнита (`AimWeapon`/`FireWeapon`)

- В COB/LUS оружие использует piece-имена (например, `aim`, `fire` в
  `QueryWeapon`/`AimWeapon`/`FireWeapon`); если piece не найден, скрипт
  может не выдавать события готовности (см. [missing-model-pieces.md](missing-model-pieces.md)).
- LUS: `AimWeapon(weaponNum, heading, pitch)` должен вернуть углы/готовность
  (или `AimWeapon1/...` для конкретного оружия) и `FireWeapon(weaponNum)`
  должен инициировать выстрел; ошибки Lua в script-callout'ах логируются (см.
  [lua-script-errors.md](lua-script-errors.md)).
- С 2026.06 `script:AimWeapon` получает **unit-relative** heading/pitch вместо
  world-space — старые скрипты нужно адаптировать
  ([`changelog-2026-06.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-06.markdown#L15));
  см. [../migration/from-spring.md](../migration/from-spring.md).
- С 2025.06 `BeamLaser`/`LightningCannon` передают реальный `projectileID` в
  callin'ы (ранее `-1`) — старые гаджеты, ожидавшие `-1`, могут вести себя
  иначе.

### 3. Управление огнём

- **`fireState = HOLD_FIRE`** (0): юнит не стреляет сам. Прочитайте состояние
  через `Spring.GetUnitStates(unitID)` (поле `firestate` таблицы) или
  `Spring.GetUnitStates(unitID, false, false, false)` (3 числа:
  `fireState, moveState, autorepairlevel`). Смена состояния — командой
  `Spring.GiveOrderToUnit(unitID, CMD.FIRE_STATE, { value }, 0)`
  (`CMD.FIRE_STATE = 45`; значения `0` Hold Fire, `1` Return Fire,
  `2` Fire at Will, `3` Fire at Neutral; константы
  `CMD.FIRESTATE_HOLDFIRE`/`RETURNFIRE`/`FIREATWILL`/`FIREATNEUTRAL`).
  **Функции `Spring.SetUnitFireState` в API 2026.11.11 нет** — не ищите её в
  справочнике; см. рецепт ниже.
- `manualfire`/`commandFire`/`noAutoTarget`: требуется ручная команда
  (`CMD.MANUALFIRE`/`CMD.ATTACK`) или `Spring.UnitWeaponFire`.
- `Spring.UnitWeaponHoldFire`/`UnitWeaponFire` из Lua-гаджетов и
  `AllowCommand`/`AllowWeaponTarget` могут блокировать стрельбу.
- **`Spring.SetUnitWeaponState(unitID, weaponNum, key, value)`** (или таблица
  `{ key = value, ... }`) позволяет менять параметры оружия на лету:
  `reloadFrame`/`reloadState`, `reloadTime` (в секундах, минимум 1 кадр),
  `range`, `aimReady`, `forceAim`, `burst`/`burstRate`, `windup` и др.
  Динамические изменения делайте из synced-кода (например, synced-гаджета
  `LuaRules`) и учитывайте, что сброс `reloadFrame`/`aimReady` меняет момент
  следующего выстрела.

### 4. Цель, видимость и линия огня

- Нет цели в LOS/радаре, цель вне `weaponRange` или ближе `minRange`;
  `Spring.GetUnitWeaponTarget` и `Spring.GetUnitWeaponHaveFreeLineOfFire`
  помогут проверить (вторая функция требует `targetID` или координаты
  источника/цели — см. раздел диагностики).
- `CWeapon::HaveFreeLineOfFire`/`TraceRay`: в 2026.09 исправлены ложные
  «свободные» линии при старте луча под землёй/в клифе — оружие переставало
  стрелять; на старых версиях возможен этот баг
  ([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L136-L145)).
- Юнит под `MoveCtrl`/скриптовым управлением, оглушён, или цель стала
  нейтральной/невалидной; в 2026.09 исправлены пропадающие attack-приказы
  после смерти авто-выбранной цели.
- Самолёты/ракеты: `interceptor`/`interceptType`, `targetable`, `crash`
  (см. `fireAtCrashing` modrule).

## Управление огнём из Lua: проверенный рецепт

**Чтение состояния** (можно выполнять из unsynced-контекста, например
`LuaUI` или unsynced-части `/luaui`/отладочного виджета, где доступны
`Spring.GetSelectedUnits` и `LuaSyncedRead`):

```lua
-- Unsynced Lua (LuaUI/виджет или unsynced-консоль)
local unitID = Spring.GetSelectedUnits()[1]
if unitID and Spring.ValidUnitID(unitID) then
    local states = Spring.GetUnitStates(unitID) -- таблица: firestate, movestate, ...
    Spring.Echo("firestate =", states.firestate,
        "(0=Hold Fire, 1=Return Fire, 2=Fire at Will, 3=Fire at Neutral)")
end
```

**Смена состояния огня.** `Spring.GiveOrderToUnit` доступна в двух вариантах: synced-версия в `LuaRules`/`LuaGaia` (synced) и unsynced-версия в `LuaUI`/unsynced-контекстах, которая отправляет команду по сети ([`LuaUnsyncedCtrl.cpp#L3596-L3628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3596-L3628)). Поэтому сменить `fireState` можно и из виджета, и из synced-гаджета; ниже — пример из synced-гаджета, удобный для синхронной логики и валидации:

```lua
-- Synced-гаджет LuaRules: включить Fire at Will для выбранного/переданного юнита
local function setFireAtWill(unitID)
    if not unitID or not Spring.ValidUnitID(unitID) then return false end
    -- CMD.FIRE_STATE = 45; CMD.FIRESTATE_FIREATWILL = 2
    return Spring.GiveOrderToUnit(unitID, CMD.FIRE_STATE, { CMD.FIRESTATE_FIREATWILL }, 0)
    -- Из LuaUI тоже можно: unsynced-версия отправит команду по сети.
end

-- Пример: применить к юниту, переданному из UI через Spring.SendLuaRulesMsg
function gadget:RecvLuaMsg(msg, playerID)
    local unitID = tonumber(msg)
    if unitID then
        setFireAtWill(unitID)
    end
end
```

`Spring.GiveOrderToUnit` возвращает `boolean`: `true`, если команда передана
в `CCommandAI` (ложь — если юнит не подконтролен). Внутри команда может быть
отклонена `AllowCommand`/`CanChangeFireState`, поэтому после смены проверьте
фактическое состояние через `Spring.GetUnitStates`. Для `Return Fire`/`Hold
Fire` подставьте `CMD.FIRESTATE_RETURNFIRE` (1) или `CMD.FIRESTATE_HOLDFIRE`
(0).

**Изменение параметров оружия** (synced-код):

```lua
-- Synced-гаджет LuaRules: ускорить перезарядку первого оружия юнита
local unitID = ... -- известный UnitID
local weaponNum = 1
Spring.SetUnitWeaponState(unitID, weaponNum, "reloadTime", 2.0) -- секунды (мин. 1 кадр)
-- или немедленно сбросить перезарядку:
Spring.SetUnitWeaponState(unitID, weaponNum, "reloadFrame", 0)
```

## Диагностика

Запустите проверку из unsynced Lua (например, временный виджет
`LuaUI/widgets/weapon_probe.lua` или отладочный вызов из виджета):

```lua
local function probeUnit(u)
    if not Spring.ValidUnitID(u) then return end
    local st = Spring.GetUnitStates(u)
    Spring.Echo("unit", u, "firestate=", st.firestate, "movestate=", st.movestate)

    for w = 1, 4 do
        -- Legacy-вызов без имени состояния возвращает 5 значений:
        -- angleGood, reloadReady, reloadFrame, salvoLeft, numStockpiled
        local ok, angleGood, reloadReady, reloadFrame, salvoLeft, stockpiled =
            pcall(Spring.GetUnitWeaponState, u, w)
        if not ok then
            Spring.Echo("weapon", w, "error:", angleGood)
        else
            Spring.Echo("weapon", w,
                "angleGood=", angleGood, "reloadReady=", reloadReady,
                "reloadFrame=", reloadFrame, "salvoLeft=", salvoLeft,
                "stockpiled=", stockpiled,
                "canFire=", Spring.GetUnitWeaponCanFire(u, w))

            local targetType, isUserTarget, targetID = Spring.GetUnitWeaponTarget(u, w)
            Spring.Echo("  targetType=", targetType, "isUserTarget=", isUserTarget,
                "target=", targetID)
            if targetType == 1 and targetID then -- 1 = Target_Unit
                Spring.Echo("  freeLineOfFire=",
                    Spring.GetUnitWeaponHaveFreeLineOfFire(u, w, targetID))
            end
        end
    end
end

local u = Spring.GetSelectedUnits()[1]
if u then probeUnit(u) end
```

Пояснения к проверкам:

- `Spring.GetUnitWeaponState(u, w)` без третьего аргумента возвращает 5
  значений (`angleGood`, `reloadReady`, `reloadFrame`, `salvoLeft`,
  `numStockpiled`). С именем состояния (`"reloadFrame"`, `"range"`,
  `"burst"` и т.д.) возвращается одно число.
- `Spring.GetUnitWeaponHaveFreeLineOfFire(u, w, targetID)` требует `targetID`
  (или координаты источника/цели в других перегрузках); вызов с двумя
  аргументами возвращает `nil`/ничего.
- `Spring.GetUnitWeaponCanFire(u, w)` проверяет готовность оружия к выстрелу
  с учётом угла/цели/направления.
- `Spring.GetUnitWeaponTarget(u, w)` возвращает тип цели (0 none, 1 unit,
  2 position, 3 projectile), `isUserTarget` и ID/координаты.

Дополнительно:

- Проверьте `infolog.txt` на ошибки загрузки `WeaponDefs`/скриптов и Lua
  ошибки; включите `LogSections` (в т.ч. `Sound`/`Model` для визуальных
  эффектов).
- Проверьте, что в игре действительно есть снаряд/CEG (для визуально
  «молчащего» оружия может не быть эффекта, но урон идёт — проверьте
  `UnitDamaged`/здоровье цели).
- Проверьте `WeaponDefs[weaponDefID]` в Lua на значения `reload`, `range`,
  `commandfire`, `manualfire`, `onlytargetcategory`.
- Проследите `Sim::Weapon::*` таймеры в `/debug`/Tracy: обновляется ли оружие
  вообще.
- Проверьте блокировки: `AllowCommand`/`AllowWeaponTarget` в synced-гаджетах,
  `manualfire`/`commandFire`, `Spring.UnitWeaponHoldFire`.

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Юнит стоит рядом с врагом и не стреляет | `firestate = 0` (Hold Fire) | Прочитайте `Spring.GetUnitStates(u).firestate`; отправьте `CMD.FIRE_STATE` с `{CMD.FIRESTATE_FIREATWILL}` |
| Ошибка `attempt to call a nil value` для `Spring.SetUnitFireState` | Такой функции нет в API 2026.11.11 | Используйте `Spring.GiveOrderToUnit(u, CMD.FIRE_STATE, {value}, 0)` |
| Команда смены огня не сработала из виджета | Нет контроля над юнитом, `AllowCommand` отклонил команду или команда отправлена до готовности матча | Проверьте `Spring.ValidUnitID`, права/`AllowCommand`, `CMD.FIRE_STATE` и параметры; в `LuaUI` доступна unsynced-версия `Spring.GiveOrderToUnit`, которая отправляет команду по сети |
| Оружие не наводится/не стреляет после обновления | `AimWeapon` с 2026.06 получает unit-relative углы | Адаптируйте unit script под новые углы |
| Нет видимых выстрелов, но урон проходит | Нет `projectile`/`model`/`cegTag` или неверный `weaponType` | Проверьте визуальные теги weaponDef и наличие CEG/снаряда |
| `GetUnitWeaponHaveFreeLineOfFire(u, w)` возвращает nil | Функции нужен `targetID` или координаты | Передайте `targetID`: `GetUnitWeaponHaveFreeLineOfFire(u, w, targetId)` |
| Диагностика в synced-гаджете падает на `GetSelectedUnits` | `Spring.GetSelectedUnits` доступна только в unsynced read | Запускайте чтение из UI/unsynced или берите unitID из `Spring.GetAllUnits()` |
| `manualfire`/`commandFire` не стреляет сам | Оружие требует ручной команды | Выдайте `CMD.MANUALFIRE`/`CMD.ATTACK` или `Spring.UnitWeaponFire` |
| Цель не подходит | `onlyTargetCategory`/`badTargetCategory`/`targetBorder`/`minRange` | Сверьте категории цели и дистанцию с weaponDef |
| Оружие не стреляет на старой версии под уклоном/клифом | Баг `HaveFreeLineOfFire`/`TraceRay` | Обновитесь до 2026.09+ |

??? note "Внутреннее устройство движка (C++)"
    - Состояние огня хранится в `CUnit::fireState`; команда
      `CMD_FIRE_STATE` (ID 45) обрабатывается в
      `CCommandAI::ExecuteStateCommand`, `FIRESTATE_HOLDFIRE=0`,
      `FIRESTATE_RETURNFIRE=1`, `FIRESTATE_FIREATWILL=2`,
      `FIRESTATE_FIREATNEUTRAL=3`
      (`rts/Sim/Units/CommandAI/Command.h`, `CommandAI.cpp`).
    - `Spring.GetUnitStates` возвращает таблицу с ключами `firestate`,
      `movestate`, `autorepairlevel` (или несколько значений при
      `retTable=false`)
      ([`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3696-L3795)).
    - `Spring.SetUnitWeaponState` обрабатывается `SetSingleUnitWeaponState`
      ([`LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2483-L2631));
      `Spring.GetUnitWeaponState` —
      [`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5191-L5305).
    - `Spring.GetUnitWeaponHaveFreeLineOfFire` требует 3, 5, 6 или 8
      аргументов (`targetID`, `srcPos`, `srcPos+targetID`,
      `srcPos+tgtPos`), иначе возвращает 0 значений
      ([`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5687-L5745)).
    - `AimWeapon`/`FireWeapon` вызываются из `CWeapon::Update`/`Fire`
      (`rts/Sim/Weapons/Weapon.cpp`); `Spring.GetSelectedUnits` находится в
      `LuaUnsyncedRead.cpp`; `Spring.GiveOrderToUnit` зарегистрирована в `LuaSyncedCtrl.cpp`
      (synced) и `LuaUnsyncedCtrl.cpp` (unsynced/LuaUI).

## Ограничения

- Конкретная причина зависит от def/скрипта/гаджетов игры; запуски в этом
  окружении не выполнялись (`PARTIAL`).
- Точные имена полей Lua `WeaponDefs` отличаются от ключей def-файла и могут
  иметь масштабирование (например, reload/range); см.
  [../weapons/weapon-definition-guide.md](../weapons/weapon-definition-guide.md)
  и [../file-formats/configuration.md](../file-formats/configuration.md).
- `Spring.SetUnitWeaponState` меняет состояние оружия в симуляции: вызывайте
  его детерминированно из synced-кода, иначе возможен desync.

## Связанные разделы

- [units-not-attacking.md](units-not-attacking.md),
  [missing-model-pieces.md](missing-model-pieces.md),
  [animations-not-working.md](animations-not-working.md)
- [../weapons/index.md](../weapons/index.md),
  [../weapons/weapon-types.md](../weapons/weapon-types.md),
  [../weapons/reload-burst-accuracy.md](../weapons/reload-burst-accuracy.md)
- [../configuration/modrules.md](../configuration/modrules.md)
- [../migration/from-spring.md](../migration/from-spring.md)

??? info "Источники и проверка достоверности"
    - `rts/Sim/Weapons/*`, `rts/Sim/Units/Scripts/LuaUnitScript.cpp`,
      `rts/Lua/LuaSyncedRead.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`,
      `rts/Sim/Units/CommandAI/Command.h`, `rts/Game/TraceRay.cpp`,
      `doc/site/content/changelogs/changelog-2025-06.markdown`,
      `doc/site/content/changelogs/changelog-2026-06.markdown`,
      `doc/site/content/changelogs/changelog-2026-09.markdown`.
    - Проверено по исходникам (`VERIFIED_SOURCE`): `CMD.FIRE_STATE = 45`,
      `Spring.GetUnitStates`, `Spring.SetUnitWeaponState`,
      `Spring.GetUnitWeaponState`, `Spring.GetUnitWeaponCanFire`,
      `Spring.GetUnitWeaponHaveFreeLineOfFire`; функции
      `Spring.SetUnitFireState` в `inventory/lua-api.json` и `LuaSyncedCtrl.cpp`
      нет. Запуски в runtime не выполнялись (`PARTIAL`).

## Следующий шаг

Если цель не выбирается или юнит не подходит к врагу, переходите к
[units-not-attacking.md](units-not-attacking.md).
