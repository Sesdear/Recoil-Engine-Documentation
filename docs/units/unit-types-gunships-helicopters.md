# Гоншипы и вертолёты (Hover Air)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`UnitDef.h`, `MoveTypeFactory.cpp`, `HoverAirMoveType.cpp`, `MobileCAI.cpp`).

Гоншип или вертолёт — летающий юнит, который может висеть на месте, останавливаться и садиться (в отличие от самолёта). Страница объясняет, как включить hover-режим полёта в `UnitDef`, какие поля управляют высотой и поведением и чем этот класс отличается от `CStrafeAirMoveType`.

## Отличие от самолётов

`IsHoveringAirUnit()` = `IsAirUnit() && (IsBuilderUnit() || IsTransportUnit() || hoverAttack)` (`UnitDef.h#L77`). Такой юнит использует `CHoverAirMoveType` (`MoveTypeFactory.cpp#L50`) и `CMobileCAI` (не `CAirCAI`, см. `UnitLoader.cpp#L44`), то есть ведёт себя как «летающая наземная единица»: может останавливаться, висеть, летать вокруг цели и садиться (если разрешено).

- `canFly=true`, `hoverAttack=true` — ключевой флаг для боевых гоншипов; для летающих строителей/транспортов `hoverAttack` не обязателен, они попадают сюда по `IsBuilderUnit() || IsTransportUnit()`.
- `CStrafeAirMoveType` vs `CHoverAirMoveType` выбирается в `MoveTypeFactory::GetMoveType`.

Проверка из Lua:

```lua
local ud = UnitDefs[unitDefID]
if ud.isHoveringAirUnit then
    local move = Spring.GetUnitMoveTypeData(unitID)
    Spring.Echo(ud.name, "moveType:", move.name, "aircraftState:", move.aircraftState, "flyState:", move.flyState)
end
```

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

### Проверка в игре

1. Используйте существующую модель (например, `starter_tank.s3o` из `rts-starter` или свою) и создайте юнит `/cheat` + `/give gunship`.
2. Убедитесь, что юнит висит на месте после `CMD.MOVE`/`CMD.STOP`, а `GetUnitMoveTypeData(unitID).name` равно `"gunship"`, `aircraftState` — `landed`/`hovering`/`flying`.
3. Проверьте, что ракеты наводятся и стреляют в движении (`hoverAttack=true`, `turret=true` в `WeaponDef`).
4. Если юнит не садится — проверьте `airHoverFactor` (`<0` разрешает), `dontLand` и `CanLandAt`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Гоншип не может остановиться/висит | `hoverAttack=false`, и юнит не строитель/транспорт | Включите `hoverAttack=true`; проверьте `ud.isHoveringAirUnit` |
| `airHoverFactor` не запрещает посадку | Значение `<0` разрешает посадку; `>=0` — запрещает | Установите `airHoverFactor = 0` (или больше) для запрета посадки |
| Оружие не стреляет вбок | `turret=true` не задан в `WeaponDef` или `maxAngleDif` мал | Проверьте `WeaponDefs[id].turret` и `UnitDefs[id].weapons[i].maxAngleDif` |
| `maxAcc`/`maxDec` ведут себя неожиданно | По умолчанию для `UnitDef` — 0.5, если не заданы | Задайте явные значения; проверьте `GetUnitMoveTypeData().accRate/decRate` |
| `cruiseAltitude` «прыгает» | `CHoverAirMoveType` добавляет случайный джиттер `0..5` | Учитывайте это при отладке; `orgWantedHeight` хранит исходную высоту |
| Транспорт не выпускает пассажиров | См. [transports.md](transports.md); для воздуха требуется `TransportDrop`, `isFirePlatform`/`holdSteady` | Проверьте callin'ы и `transportUnloadMethod` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `UnitDef::IsHoveringAirUnit()` = `IsAirUnit() && (IsBuilderUnit() || IsTransportUnit() || hoverAttack)` (`UnitDef.h#L77`); `MoveTypeFactory::GetMoveType` выделяет `CHoverAirMoveType` (`MoveTypeFactory.cpp#L50`), `CUnitLoader::NewCommandAI` — `CMobileCAI` (`UnitLoader.cpp#L44`).
    - `CHoverAirMoveType` (`HoverAirMoveType.cpp#L140`): `wantedHeight = unitDef->wantedHeight` + `rand() % 5` в конструкторе (`orgWantedHeight` — исходная); состояния `flyState` — `FLY_CRUISING`, `FLY_CIRCLING`, `FLY_ATTACKING`, `FLY_LANDING` (`HoverAirMoveType.h#L68`); методы `UpdateHovering`/`UpdateFlying`/`UpdateCircling`/`UpdateLanding`/`UpdateTakeoff`/`CanLandAt`/`Takeoff`/`Land`; `SetWantedAltitude` используется транспортами.
    - `dlHoverFactor` (`airHoverFactor`, default `-1`) → `DontLand() = (dlHoverFactor >= 0)` (`UnitDef.h#L82`); `airStrafe` (default `true`), `bankingAllowed` (true), `useSmoothMesh` (true), `maxDrift` (в `CHoverAirMoveType`); `maxAcc`/`maxDec` по умолчанию `0.5` в `UnitDef.cpp#L458`.
    - `GetUnitMoveTypeData` для gunship (`LuaSyncedRead.cpp`): `name="gunship"`, `aircraftState`, `flyState`, `wantedHeight`, `bankingAllowed`, `currentBank`, `currentPitch`, `turnRate`, `accRate`, `decRate`, `altitudeRate`, `maxDrift`, `dontLand`.
    - Оружие: `hoverAttack=true` разрешает стрельбу в движении через `CMobileCAI` (`stopToAttack`/`strafeToAttack` — `MobileCAI.cpp`); `turret=true` — тег `WeaponDef`; `onlyForward` — при `turret=false`.
    - `isFirePlatform`/`holdSteady` влияют только на пассажиров транспорта и не требуются для полёта.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L140)
    - [`rts/Sim/MoveTypes/AAirMoveType.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.h#L13)
    - [`rts/Sim/Units/UnitDef.h#L75-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L75)
    - [Самолёты](unit-types-aircraft.md) · [Транспорт](transports.md) · [Движение](movement-basics.md)
    - Примеры `gunship`/`gunship_rockets` иллюстративные, не запускались; поля сверены с `UnitDef.cpp`/`WeaponDef.cpp`.

## Связанные материалы

- [Самолёты](unit-types-aircraft.md) · [Транспорт](transports.md) · [Движение](movement-basics.md)
- [Оружие: виды](../weapons/weapon-types.md) · [WeaponDefs](../definitions/weapondefs/index.md) · [GetUnitMoveTypeData в Lua API](../lua-api/index.md)
- [Примеры для юнитов](examples.md) · [Анимации: call-in'ы](../animations/events-callins.md)

## Следующий шаг

Изучите [морские юниты](unit-types-naval.md) или [подводные лодки](unit-types-submarines.md).
