# Самолёты (Strafe Air)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`UnitDef.h`, `MoveTypeFactory.cpp`, `StrafeAirMoveType.cpp`, `AirCAI.cpp`, `BombDropper.cpp`). Про «винтокрылые»/гоншипы см. [unit-types-gunships-helicopters.md](unit-types-gunships-helicopters.md).

Самолёт — летающий юнит, который не может висеть на месте: он постоянно движется вперёд, разворачивается через крен/тангаж и атакует заходами. Страница описывает, как задать такой юнит в `UnitDef`/`WeaponDef`, чем отличаются истребители и бомбардировщики и как проверить полёт из Lua.

## Как определяется самолёт

`UnitDef::IsAirUnit()` = `pathType == -1 && canFly` (`UnitDef.h#L75`). `pathType` остаётся `-1`, так как `RequireMoveDef()` требует `!canFly`, поэтому `movementClass` для самолётов не ищется ([`UnitDef.cpp#L599`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L599)).

`IsStrafingAirUnit()` = `IsAirUnit() && !(IsBuilderUnit() || IsTransportUnit() || hoverAttack)` → `CStrafeAirMoveType` (`MoveTypeFactory.cpp#L44`). `CUnitLoader::NewCommandAI` для такого юнита создаёт `CAirCAI` (`UnitLoader.cpp#L44`). `IsFighterAirUnit()` = strafing + есть оружие 0 + оно не «бомбовое»; `IsBomberAirUnit()` = strafing + есть оружие 0 + оно бомбовое (`WeaponDef::IsAircraftWeapon()`: `TorpedoLauncher` или `Explosive` с `defInterceptType==8`, то есть `AircraftBomb`; [`WeaponDef.h#L32`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.h#L32)). Классификация влияет на `turnRadius` по умолчанию (бомбардировщикам удваивается, если `turnRadius == 500`, `UnitDef.cpp#L641-L646`), `canLoopbackAttack` и поведение `CAirCAI`.

```lua
local ud = UnitDefs[unitDefID]
if ud.isStrafingAirUnit then
    Spring.Echo(ud.name, "is a strafing aircraft; fighter:", ud.isFighterAirUnit, "bomber:", ud.isBomberAirUnit)
end
local move = Spring.GetUnitMoveTypeData(unitID)
Spring.Echo("aircraft state:", move.aircraftState, "wantedHeight:", move.wantedHeight)
```

## Полёт и посадка (`CStrafeAirMoveType`)

- Состояния `AAirMoveType::AircraftState`: `AIRCRAFT_LANDED`, `FLYING`, `LANDING`, `CRASHING`, `TAKEOFF`, `HOVERING`. Самолёт не может «висеть» как гоншип: `StopMoving` переводит в заход на посадку/круг, `StartMoving` — взлёт/полёт к цели; `CHoverAirMoveType` — отдельный класс.
- `speed` — крейсерская/максимальная скорость (элмо/с; `SetMaxSpeed`), `maxAcc`/`maxDec` — ускорение/торможение (по умолчанию 0.065, если не заданы, `UnitDef.cpp#L644`). `accRate`/`decRate` доступны Lua `GetUnitMoveTypeData` (`name="airplane"`, `maxAcc`, `maxDec`, `maxBank`, `maxPitch`, `turnRadius`, `wantedHeight`, `myGravity`, `maxAileron`, `maxElevator`, `maxRudder` — см. `LuaSyncedRead.cpp#L6220`).
- `myGravity` (по умолчанию 0.4) — доля гравитации карты, `crashDrag` (0.005; `1-crashDrag` используется как drag при крушении), `wingDrag` (0.07), `wingAngle` (0.08), `frontToSpeed` (0.1), `speedToFront` (0.07) — аэродинамика `UpdateAirPhysics` ([`StrafeAirMoveType.cpp#L1046`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1046)). `maxBank` (0.8), `maxPitch` (0.45), `turnRadius` (500) ограничивают манёвр; `maxAileron` (0.015), `maxElevator` (0.01), `maxRudder` (0.004) — скорости управляющих поверхностей (единицы в `UnitDef.cpp#L571-L575`).
- `wantedHeight` (`cruiseAltitude`) — желаемая высота над землёй. Поля/тега `canCrash` в `UnitDef` нет: `UnitDefs[id].canCrash` — устаревшая функция Lua-прокси, всегда возвращающая `false` (`LuaUnitDefs.cpp#L581`); крушение самолёта — состояние `AAirMoveType::CRASHING`, при котором используются CEG из `SFXTypes.crashExplosionGenerators` (`UnitDef.cpp#L725-L756`) и наносится урон при падении.
- **Топливо/атака:** `CAirCAI` управляет заходами; `canLoopbackAttack` (только для истребителей, [`StrafeAirMoveType.cpp#L386`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L386)) позволяет атаковать цель после пролёта с разворотом (loopback); `strafeToAttack`/`stopToAttack` наследуются в `CMobileCAI` (для strafing `CAirCAI`).
- `hoverAttack=false` обязателен для strafing; если поставить `hoverAttack=true`, юнит станет `CHoverAirMoveType` (гоншип), даже если это самолёт.
- `canSubmerge` позволяет нырять под воду (избегать радара/оружия); `useSmoothMesh`, `bankingAllowed`, `airStrafe`.

## Вооружение самолётов

- **Истребители:** `LaserCannon`, `BeamLaser`, `MissileLauncher`, `EmgCannon`; `turret=false` (`onlyForward=true`) заставляет оружие стрелять только вперёд по курсу; `onlyForward` также используется в `CStrafeAirMoveType` для согласования. `maxAngle`/`tolerance` задаёт конус. `canLoopbackAttack=true` — атака после прохода.
- **Бомбардировщики:** основное оружие — `AircraftBomb` (или `TorpedoLauncher` для торпед по воде). `CBombDropper` создаётся для `AircraftBomb` и `TorpedoLauncher` у летающего владельца без `submissile`. `CBombDropper`:
  - `onlyForward=true`, `doTargetGroundPos=true`, `noAutoTarget=true` (`BombDropper.cpp#L36-L42`);
  - `TestRange` проверяет, что самолёт выше цели и что цель попадёт в зону сброса с учётом `salvoSize`/`salvoDelay` и `owner->speed` (`BombDropper.cpp#L93-L116`);
  - `torpMoveRange = range * useTorps` — дополнительная дальность движения торпеды после приводнения;
  - `AircraftBomb` использует `ExplosiveProjectile` (`CExplosiveProjectile`), для `TorpedoLauncher` с воздуха — `TorpedoProjectile`.
- **`CAirCAI`:** `CanWeaponAutoTarget`/`IsValidTarget`, `ExecuteAreaAttack`, `ExecuteAttack` с заходами; `SetMaxSpeed`/`UpdateManeuver` у `CStrafeAirMoveType` (манёвры `MANEUVER_FLY_STRAIGHT`, `IMMELMAN`, `IMMELMAN_INV`; см. `StrafeAirMoveType.h`).

## Взлёт/посадка и `UnitDef`

- `canFly=true`; `canMove` обычно не нужен (но `canMove` + `speed>0` не даст `IsGroundUnit`, так как `!canFly` false).
- `airStrafe` (по умолчанию `true`), `bankingAllowed` (по умолчанию `true`), `useSmoothMesh` (по умолчанию `true`).
- `dlHoverFactor` (`airHoverFactor`, по умолчанию -1): `DontLand() { return dlHoverFactor >= 0.0f; }` (`UnitDef.h#L82`) — для `CStrafeAirMoveType` не используется так, как для гоншипов; `dontLand` выставляется из `GetAllowLanding` в `AAirMoveType`.
- Стоимость/время постройки, `maxThisUnit`; `factoryHeadingTakeoff` влияет на то, как фабрика сориентирует самолёт при вылете (используется в `CFactory`/`CStrafeAirMoveType`).
- `isBuilder`/`IsTransportUnit()` переводит летающий юнит в `CHoverAirMoveType` (см. [gunships](unit-types-gunships-helicopters.md)); для самолёта-заправщика/транспорта это уже не `CStrafeAirMoveType`.

## Пример (иллюстративно)

```lua
-- units/interceptor.lua (пример, не запускался)
local unitDef = {
    name          = "interceptor",
    objectName    = "interceptor.s3o",
    canFly        = true,
    hoverAttack   = false,       -- CStrafeAirMoveType + CAirCAI
    airStrafe     = true,
    bankingAllowed = true,
    canLoopbackAttack = true,    -- только для истребителя
    speed         = 360,         -- elmo/s
    maxAcc        = 0.09,
    maxDec        = 0.09,
    turnRadius    = 240,
    maxBank       = 0.9,
    maxPitch      = 0.5,
    wingDrag      = 0.07,
    wingAngle     = 0.08,
    frontToSpeed  = 0.1,
    speedToFront  = 0.07,
    myGravity     = 0.35,
    cruiseAltitude = 180,
    footprintX    = 2,
    footprintZ    = 2,
    health        = 380,
    metalCost     = 180,
    energyCost    = 500,
    buildTime     = 14,
    weapons = {
        [1] = { name = "interceptor_missile", maxAngleDif = 90 },
    },
}

return { interceptor = unitDef }
```

```lua
-- weapons/interceptor_missile.lua (иллюстративно; отдельный файл)
return {
    interceptor_missile = {
        name        = "Interceptor Missile",
        weaponType  = "MissileLauncher",
        turret      = false,            -- пуск по курсу носителя (onlyForward)
        range       = 700,
        weaponVelocity = 600,
        startvelocity = 20,
        weaponacceleration = 5,
        turnRate    = 30000,
        tracks      = true,
        flighttime  = 12,
        reloadTime  = 3,
        burst       = 2,
        burstRate   = 0.3,
        damage      = { default = 90, air = 120 },
        areaOfEffect = 12,
        fixedLauncher = false,
        manualfire  = false,
        trajectoryHeight = 0,
        soundStart  = "missile_launch",
    },
}
```

*Примечания:* `trajectoryHeight`, `wobble`, `dance`, `smokeTrail`, `texture2` — визуальные/траекторные теги; `tracks=true` требует `turnRate > 0`; `fixedLauncher` и `startvelocity` влияют на старт (`WeaponDef.cpp#L111-L124`). `turret` должен быть в `WeaponDef`, а не в `UnitDef.weapons`.

### Проверка в игре

1. Модель положите в `objects3d/` (или замените `objectName` на `starter_tank.s3o` из `rts-starter` для быстрого теста).
2. Создайте юнит `/cheat` + `/give interceptor`; он должен взлететь, лететь с заданной `cruiseAltitude` и атаковать цель заходом.
3. Проверьте `Spring.GetUnitMoveTypeData(unitID).name == "airplane"`, состояние `aircraftState` и высоту `wantedHeight`.
4. Если самолёт висит/останавливается — проверьте, что `hoverAttack=false` и нет `builder`/транспортных полей.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Самолёт ведёт себя как вертолёт (висит) | `hoverAttack=true` или юнит является строителем/транспортом | Установите `hoverAttack=false`, уберите `builder`/транспортные поля; проверьте `ud.isStrafingAirUnit` |
| `Couldn't find a MoveClass` | Указан `movementClass` при `canFly=true` (хотя обычно не требуется) | Уберите `movementClass`; `canFly=true` не требует `MoveDef` |
| Бомбардировщик не сбрасывает бомбы | Цель не в зоне сброса (проверка `TestRange`), `salvoSize`/`salvoDelay`/скорость не дают попасть | Проверьте `AircraftBomb`/`TorpedoLauncher`, `salvoSize`/`salvoDelay`, заход на цель |
| Ракета не наводится | `tracks=true` при `turnRate=0` | Задайте `turnRate > 0` и `tracks = true` |
| `turret=false` не стреляет вбок | Оружие с `turret=false` имеет `onlyForward` | Для стрельбы в конусе используйте `turret=true` в `WeaponDef` или `tolerance`/`maxAngle` |
| `turnRadius` не учитывается | У бомбардировщика с `turnRadius=500` значение удваивается автоматически | Задайте явный `turnRadius`, отличный от 500, если нужно точное значение |
| Самолёт не садится | `dontLand`/`GetAllowLanding`, или состояние не `LANDING` | Проверьте `Spring.GetUnitMoveTypeData().aircraftState`, `dontLand`; для `CStrafeAirMoveType` посадка через `LANDING`/`TAKEOFF` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `UnitDef::IsAirUnit()` = `pathType == -1 && canfly`; `RequireMoveDef()` = `canMove && speed > 0 && !canFly`, поэтому `pathType` для самолёта остаётся `-1` (`UnitDef.h#L75`, `UnitDef.cpp#L599`).
    - `IsStrafingAirUnit()` = `IsAirUnit() && !(IsBuilderUnit() || IsTransportUnit() || hoverAttack)` (`UnitDef.h#L76`); `MoveTypeFactory::GetMoveType` создаёт `CStrafeAirMoveType` (`MoveTypeFactory.cpp#L44`); `CUnitLoader::NewCommandAI` — `CAirCAI` (`UnitLoader.cpp#L44`).
    - `IsFighterAirUnit()`/`IsBomberAirUnit()` используют `WeaponDef::IsAircraftWeapon()` (`TorpedoLauncher` или `Explosive` с `defInterceptType==8`, `WeaponDef.h#L32`); для бомбардировщика при `turnRadius == 500` значение удваивается (`UnitDef.cpp#L641-L646`); `maxAcc` по умолчанию `0.065` для fighter/bomber (`UnitDef.cpp#L644`).
    - `CStrafeAirMoveType::UpdateAirPhysics` (`StrafeAirMoveType.cpp#L1046`) использует `wingDrag=0.07`, `wingAngle=0.08`, `frontToSpeed=0.1`, `speedToFront=0.07`, `myGravity=0.4`, `crashDrag=0.005`, `maxBank=0.8`, `maxPitch=0.45`, `turnRadius=500`, `maxAileron=0.015`, `maxElevator=0.01`, `maxRudder=0.004` (`UnitDef.cpp#L571-L575`). `canLoopbackAttack` проверяется в `StrafeAirMoveType.cpp#L386`.
    - `canCrash` в Lua-прокси — deprecated-функция `ReturnFalse` (`LuaUnitDefs.cpp#L581`); крушение — `AAirMoveType::CRASHING`, CEG из `SFXTypes.crashExplosionGenerators` (`UnitDef.cpp#L725-L756`).
    - `CBombDropper` (для `AircraftBomb` и `TorpedoLauncher` у летающего владельца без `submissile`): `onlyForward=true`, `doTargetGroundPos=true`, `noAutoTarget=true` (`BombDropper.cpp#L36-L42`); `TestRange` проверяет высоту/скорость/`salvoSize`/`salvoDelay` (`BombDropper.cpp#L93-L116`); `torpMoveRange = range * useTorps`.
    - `CAirCAI`: `CanWeaponAutoTarget`/`IsValidTarget`, `ExecuteAreaAttack`, `ExecuteAttack` с заходами; манёвры `CStrafeAirMoveType` — `MANEUVER_FLY_STRAIGHT`, `IMMELMAN`, `IMMELMAN_INV` (`StrafeAirMoveType.h`); `strafeToAttack`/`stopToAttack` наследуются из `CMobileCAI`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1046)
    - [`rts/Sim/Units/CommandAI/AirCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.cpp#L1)
    - [`rts/Sim/Weapons/BombDropper.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BombDropper.cpp#L80)
    - [`rts/Sim/Units/UnitDef.cpp#L641`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L641)
    - [`rts/Sim/Weapons/WeaponDef.h#L32`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.h#L32)
    - Примеры `interceptor`/`interceptor_missile` иллюстративные, не запускались; поля сверены с `UnitDef.cpp`/`WeaponDef.cpp`.

## Связанные материалы

- [Гоншипы и вертолёты](unit-types-gunships-helicopters.md) · [Движение](movement-basics.md) · [Осадная артиллерия](unit-types-siege-artillery.md)
- [Оружие: виды](../weapons/weapon-types.md) · [Оружие: наведение](../weapons/targeting-and-aiming.md) · [WeaponDefs](../definitions/weapondefs/index.md)
- [Анимации: call-in'ы оружия](../animations/events-callins.md) · [Примеры для юнитов](examples.md)

## Следующий шаг

Изучите [гоншипы и вертолёты](unit-types-gunships-helicopters.md).
