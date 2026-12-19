# Гоншипы и вертолёты (Hover Air)

**Статус:** `VERIFIED_SOURCE` (`UnitDef.h`, `MoveTypeFactory.cpp`, `HoverAirMoveType.cpp`, `MobileCAI.cpp`).

## Отличие от самолётов

`IsHoveringAirUnit()` = `IsAirUnit() && (IsBuilderUnit() || IsTransportUnit() || hoverAttack)` (`UnitDef.h#L77`). Такой юнит использует `CHoverAirMoveType` (`MoveTypeFactory.cpp#L50`) и `CMobileCAI` (не `CAirCAI`, см. `UnitLoader.cpp#L44`), то есть ведёт себя как «летающая наземная единица»: может останавливаться, висеть, летать вокруг цели и садиться (если разрешено).

- `canFly=true`, `hoverAttack=true` — ключевой флаг для боевых гоншипов; для летающих строителей/транспортов `hoverAttack` не обязателен, они попадают сюда по `IsBuilderUnit() || IsTransportUnit()`.
- `CStrafeAirMoveType` vs `CHoverAirMoveType` выбирается в `MoveTypeFactory::GetMoveType`.

## Поведение `CHoverAirMoveType`

- Состояния те же (`AAirMoveType::AircraftState`); `CHoverAirMoveType` имеет `flyState`: `FLY_CRUISING`, `FLY_CIRCLING`, `FLY_ATTACKING`, `FLY_LANDING` (`HoverAirMoveType.h#L68`).
- **Высота:** `wantedHeight` (`cruiseAltitude`, по умолчанию из `UnitDef.wantedHeight`; в `CHoverAirMoveType` к нему добавляется случайный джиттер `0..5` в конструкторе, `HoverAirMoveType.cpp#L148`), `orgWantedHeight` — исходная. `SetWantedAltitude` меняет высоту (используется транспортами при погрузке/выгрузке). `canSubmerge`, `useSmoothMesh`, `floatOnWater`.
- **Движение:** `UpdateHovering`, `UpdateFlying`, `UpdateCircling`, `UpdateLanding`, `UpdateTakeoff`; приказ `CMD_MOVE`/`StartMoving(pos, radius[, speed])`; `StopMoving` плавно тормозит/переходит в висение; `KeepPointingTo` (для атаки/охраны) заставляет кружить/держать дистанцию. `maxDrift` ограничивает боковой снос при висении; `bankingAllowed`, `airStrafe` (по умолчанию `true`) — боковое смещение при развороте.
- **Параметры `UnitDef`:** `turnRate` (вход в 1/65536 об/кадр, читается через `UnitDef.cpp`), `maxAcc`/`maxDec` (в `UnitDef.cpp#L458` default `0.5`, если не заданы; `CHoverAirMoveType` использует `accRate`/`decRate`), `cruiseAltitude` (`wantedHeight`), `airHoverFactor` (`dlHoverFactor`, по умолчанию `-1`): `DontLand() = (dlHoverFactor >= 0)`; при `<0` юнит может садиться, при `>=0` — не садится. `bankingAllowed` (по умолчанию true); `airStrafe` (true).
- **Садка/взлёт:** `CanLandAt`, `Takeoff`, `Land`, `UpdateLanding`; `AAirMoveType::UpdateLanded`/`canSubmerge`. `Spring.GetUnitMoveTypeData(unitID)` возвращает таблицу с `name="gunship"`, `aircraftState` (`landed`/`flying`/`landing`/`crashing`/`takeoff`/`hovering`), `flyState`, `wantedHeight`, `bankingAllowed`, `currentBank`, `currentPitch`, `turnRate`, `accRate`, `decRate`, `altitudeRate`, `maxDrift`, `dontLand` (см. `LuaSyncedRead.cpp`, реализация `GetUnitMoveTypeData` для `CHoverAirMoveType`).
- **Оружие:** `hoverAttack=true` позволяет оружию с `turret=true` (и даже `onlyForward`) стрелять по целям в движении; `CMobileCAI` автоматически генерирует цель и может останавливаться (`stopToAttack`) или смещаться (`strafeToAttack`). Для гоншипов часто ставят `turret=true`/`maxAngleDif=360` или `onlyForward=true` с `maxAngle` > 0.
- **Транспорт/строитель:** летающий транспорт использует `CHoverAirMoveType` и `CMobileCAI`; `isFirePlatform` не обязателен для полёта, но определяет, стреляют ли пассажиры; `holdSteady` привязывает их к piece.

## Отличие от `CStrafeAirMoveType` при выборе

| Свойство | `CStrafeAirMoveType` (самолёт) | `CHoverAirMoveType` (гоншип/вертолёт) |
|---|---|---|
| `hoverAttack` | `false` (иначе станет hover) | `true` (или строитель/транспорт) |
| Остановка в воздухе | Нет (только заход/посадка) | Да (`StopMoving`, висение) |
| `CAirCAI` / `CMobileCAI` | `CAirCAI` | `CMobileCAI` |
| `canLoopbackAttack` | Только для истребителей (`CStrafeAirMoveType`) | Не используется |
| `dlHoverFactor` | Не ключевой (dontLand from AAirMoveType) | `<0` — может садиться; `>=0` — не садится/парит |
| `wantedHeight` | `cruiseAltitude`, высота полёта | `cruiseAltitude` + джиттер; меняется при транспортировке |
| Оружие | Обычно `onlyForward=true`, стрельба по курсу | Может стрелять из `turret=true` в любом направлении |

## Пример (иллюстративно)

```lua
-- units/gunship.lua (не запускался)
local unitDef = {
    name          = "gunship",
    objectName    = "gunship.s3o",
    canFly        = true,
    hoverAttack   = true,        -- CHoverAirMoveType + CMobileCAI
    airStrafe     = true,
    bankingAllowed = true,
    cruiseAltitude = 120,        -- wantedHeight
    airHoverFactor = -1,         -- dlHoverFactor: разрешить посадку
    speed         = 110,
    maxAcc        = 0.35,
    maxDec        = 0.35,
    turnRate      = 2200,
    footprintX    = 2,
    footprintZ    = 2,
    health        = 700,
    metalCost     = 260,
    energyCost    = 180,
    buildTime     = 16,
    weapons = {
        [1] = { name = "gunship_rockets", maxAngleDif = 360 },
        [2] = { name = "gunship_chain", maxAngleDif = 200 },
    },
    customParams = { role = "gunship" },
}
return { gunship = unitDef }
```

```lua
-- weapons/gunship_rockets.lua (иллюстративно; отдельный файл)
return {
    gunship_rockets = {
        name        = "Gunship Rockets",
        weaponType  = "MissileLauncher",
        turret      = true,
        range       = 360,
        weaponVelocity = 280,
        startvelocity = 15,
        weaponacceleration = 4,
        turnRate    = 22000,
        tracks      = true,
        flighttime  = 6,
        reloadTime  = 2.4,
        burst       = 4,
        burstRate   = 0.15,
        sprayAngle  = 150,
        damage      = { default = 35, heavy = 45 },
        areaOfEffect = 16,
        smokeTrail  = true,
        smokePeriod = 2,
        smokeTime   = 60,
        smokeSize   = 7,
        texture2    = "smoketrail",   -- правильный ключ для текстуры шлейфа
        model       = "",
        rgbColor    = { 0.9, 0.9, 0.2 },
    },
    gunship_chain = {
        name        = "Gunship Chain Gun",
        weaponType  = "Rifle",
        turret      = true,
        range       = 260,
        reloadTime  = 0.5,
        damage      = { default = 18 },
    },
}
```

*Примечания:* `turret = true` находится в `WeaponDef`, а не в `UnitDef.weapons`; `maxAngleDif` — полный угол сектора в градусах в `UnitDefWeapon`. Ключи `texture1..4`/`textures.1..4` (в коде `WeaponDef.cpp`) — правильные теги визуала; поля `textures = { ... }` в `WeaponDef` нет.

## Ссылки

- [`rts/Sim/MoveTypes/HoverAirMoveType.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L140)
- [`rts/Sim/MoveTypes/AAirMoveType.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.h#L13)
- [`rts/Sim/Units/UnitDef.h#L75-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L75)
- [Самолёты](unit-types-aircraft.md) · [Транспорт](transports.md) · [Движение](movement-basics.md)
