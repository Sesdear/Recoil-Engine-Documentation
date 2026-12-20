# Основы движения

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`UnitDef.cpp`, `MoveDefHandler.cpp`, `MoveTypeFactory.cpp`, `GroundMoveType.cpp`, `MoveMath/*.cpp`). Подробности физики пути и коллизий — в [разделе «Движение»](../movement/index.md), здесь — прикладная картина для `UnitDef` и `MoveDef`.

Страница объясняет, как задать юниту движение: какие поля `UnitDef` отвечают за скорость и поворот, зачем нужен `MoveDef`, как выбрать наземный, воздушный или водный тип движения и как проверить поведение из Lua.

## Коротко для разработчика

- **Скорость** `speed` задаётся в элмо/с. **Ускорение** `maxAcc`/`maxDec` — в элмо/кадр². **Поворот** `turnRate` — в единицах 1/65536 оборота за кадр.
- Если `canMove = true`, `speed > 0` и `canFly = false`, юниту **обязателен** `movementClass` — имя `MoveDef`. Если `MoveDef` с таким именем нет, определение не загрузится (`content_error`).
- Если `canFly = true`, `movementClass` не нужен: движок выбирает `CStrafeAirMoveType` для самолётов или `CHoverAirMoveType` для гоншипов, вертолётов, летающих строителей/транспортов.
- Если юнит неподвижный (`canMove = false` или `speed = 0` без `canFly`), он получает `CStaticMoveType` — здание или турель.

## Практическая реализация: наземный юнит

### 1. Опишите `MoveDef`

В проектах на основе `rts-starter` можно переопределить `gamedata/movedefs.lua` и вернуть массив таблиц:

```lua
-- gamedata/movedefs.lua (фрагмент; формат шаблона rts-starter)
return {
    {
        name          = "ground_small",
        footprintx    = 2,
        footprintz    = 2,
        maxslope      = 30,
        maxwaterdepth = 12,
        speedmodclass = 0, -- 0 = Tank; 1 = KBot, 2 = Hover, 3 = Ship
        crushstrength = 0,
    },
}
```

Если вы не переопределяете `movedefs.lua`, базовый загрузчик читает `gamedata/moveinfo.tdf` (секции `class0`, `class1`, …). Подробный формат и значения по умолчанию — в [MoveDefs](../definitions/movedefs/index.md) и [`reference.md`](../definitions/movedefs/reference.md).

### 2. Подключите `MoveDef` к юниту

```lua
-- units/scout_tank.lua (фрагмент)
local unitDef = {
    name          = "scout_tank",
    objectName    = "starter_tank.s3o",
    canMove       = true,
    speed         = 96,          -- элмо/с
    rSpeed        = 48,          -- задний ход, элмо/с
    maxAcc        = 0.18,        -- элмо/кадр^2
    maxDec        = 0.22,
    turnRate      = 3200,        -- 1/65536 оборота за кадр
    turnInPlace   = true,
    movementClass = "ground_small",
    footprintX    = 2,
    footprintZ    = 2,
}
return { scout_tank = unitDef }
```

После запуска матча проверьте параметры движения из synced-гаджета:

```lua
function gadget:GameStart()
    local unitID = Spring.CreateUnit("scout_tank", 1000, 0, 1000, "south", 0, false, true)
    if not unitID then return end

    local data = Spring.GetUnitMoveTypeData(unitID)
    Spring.Echo("move type:", data.name, "maxSpeed:", data.maxSpeed, "turnRate:", data.turnRate)

    Spring.GiveOrderToUnit(unitID, CMD.MOVE, { 1400, 0, 1200 }, 0)
end
```

Ожидаемый результат: в логе `move type: ground`, юнит разгоняется до заданной скорости и разворачивается с учётом `maxAcc`/`turnRate`. Если `data.name` равен `static`, проверьте, что `canMove = true` и `speed > 0`; если загрузчик ругается на `MoveClass`, сверьте имя `movementClass` с `name` в `MoveDef`.

### 3. Особые случаи

- **Воздушный юнит:** `canFly = true`, `hoverAttack = false` (самолёт), `cruiseAltitude = 180`, без `movementClass`.
- **Гоншип/вертолёт:** `canFly = true`, `hoverAttack = true`, `cruiseAltitude = 120`, `maxAcc = 0.35`, `turnRate = 2200`.
- **Корабль:** `canMove = true`, `canFly = false`, `movementClass = "Ship3"` (у `MoveDef` `speedModClass = 3`, `minWaterDepth`).
- **Подлодка:** `MoveDef` с `speedModClass = 3` и `subMarine = true`; `canSubmerge` у юнита для этого **не используется** (он только для авиации).

## Ключевые параметры

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `canMove` | bool | `false` | Разрешить движение | `canMove = true` |
| `speed` | number | `0` | Максимальная скорость в элмо/с (legacy `maxVelocity` в элмо/кадр) | `speed = 96` |
| `rSpeed` | number | `0` | Масса заднего хода, элмо/с (legacy `maxReverseVelocity`) | `rSpeed = 48` |
| `maxAcc` | number | `0.5` (legacy `acceleration`) | Ускорение, элмо/кадр² | `maxAcc = 0.18` |
| `maxDec` | number | = `maxAcc` (legacy `brakeRate`) | Торможение, элмо/кадр² | `maxDec = 0.22` |
| `turnRate` | number | `0` | Поворот, 1/65536 оборота за кадр | `turnRate = 3200` |
| `turnInPlace` | bool | `true` | Можно ли разворачиваться на месте | `turnInPlace = false` |
| `turnInPlaceSpeedLimit` | number | вычисляется из `turnRate` и `speed` | Минимальная скорость при повороте (`turnInPlace=false`) | `turnInPlaceSpeedLimit = 20` |
| `turnInPlaceAngleLimit` | number | `0` | Угол (градусы), до которого разрешено снижение скорости | `turnInPlaceAngleLimit = 15` |
| `movementClass` | string | — | Имя `MoveDef`; обязателен для наземных/водных юнитов | `movementClass = "ground_small"` |
| `canFly` | bool | `false` | Летающий юнит (не требует `MoveDef`) | `canFly = true` |
| `hoverAttack` | bool | `false` | Для `canFly`: режим гоншипа/вертолёта вместо самолёта | `hoverAttack = true` |
| `cruiseAltitude` | number | `0` | Желаемая высота полёта (в Lua `wantedHeight`) | `cruiseAltitude = 180` |
| `canSubmerge` | bool | `false` | Ныряющий самолёт; работает только при `canFly=true` | `canSubmerge = true` |
| `slideTolerance` | number | `0` | Послабление допустимого уклона (0 — выключено) | `slideTolerance = 0.2` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Couldn't find a MoveClass named ...` | `canMove=true` и `speed>0`, но `movementClass` не найден | Сверьте имя с `MoveDef.name` (в нижнем регистре); добавьте класс в `movedefs.lua`/`moveinfo.tdf` |
| Юнит не двигается, `GetUnitMoveTypeData().name == "static"` | `canMove` не включён или `speed <= 0` без `canFly` | Задайте `canMove = true`, `speed > 0` и `movementClass` |
| Юнит двигается по прямой, но не поворачивает | `turnRate = 0` (фактически ограничивается до 1) или мал `turnRate` | Увеличьте `turnRate`; помните о единицах 1/65536 |
| Корабль застревает у берега | `MoveDef.minWaterDepth` слишком мал или `speedModClass` не Ship | Проверьте `speedModClass = 3` и `minWaterDepth` (отрицательное значение — глубина) |
| Самолёт ведёт себя как гоншип (зависает) | `hoverAttack = true` или юнит является строителем/транспортом | Для самолёта ставьте `hoverAttack = false` и не задавайте `builder`/транспортные поля |
| `maxSlope` в `UnitDef` не влияет на движение пехоты/танка | Наклон местности берётся из `MoveDef.maxSlope`; `UnitDef.maxSlope` только для `maxHeightDif` зданий | Настройте `maxSlope` в `MoveDef` (в градусах на входе) |

## Полезные Lua-функции

- `Spring.GetUnitMoveTypeData(unitID)` — таблица с `name` (`ground`/`gunship`/`airplane`/`static`/`script`), скоростями, waypoint'ами, состоянием самолёта (`aircraftState`, `flyState`, `wantedHeight`, `dontLand`, …). Для ground-типа возвращает `maxSpeed`, `maxReverseSpeed`, `wantedSpeed`, `currentSpeed`, `accRate`, `decRate`, `turnRate`, `currwaypoint*`, `nextwaypoint*`, `goalRadius`.
- `Spring.SetUnitMoveGoal(unitID, x, y, z, radius?, speed?, moveRaw?)` — прямой goal для moveType (обходит очередь команд); `Spring.SetUnitLandGoal`, `Spring.ClearUnitGoal`, `Spring.GetUnitMaxWantedSpeed`.
- `Spring.MoveCtrl.*` — полный контроль позиции/скорости (см. [Lua API](../lua-api/index.md) и `LuaSyncedMoveCtrl.cpp`).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Выбор типа движения.** `MoveTypeFactory::GetMoveType(unit, ud)` ([`MoveTypeFactory.cpp#L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L26)):

    | Условие | `AMoveType` | `moveDef` |
    |---|---|---|
    | `ud->IsGroundUnit()` (`pathType != -1 && !canFly`) | `CGroundMoveType` | обязателен `MoveDef` по `pathType` |
    | `ud->IsAirUnit()` и `IsStrafingAirUnit()` | `CStrafeAirMoveType` | `nullptr` |
    | `ud->IsAirUnit()` и не strafing (строитель, транспорт, `hoverAttack`) | `CHoverAirMoveType` | `nullptr` |
    | `IsImmobileUnit()` (`pathType == -1 && !canFly && speed <= 0`) | `CStaticMoveType` | `nullptr` |
    | через `Spring.MoveCtrl` / Lua | `CScriptMoveType` | — |

    `UnitDef::RequireMoveDef()` = `canMove && speed > 0 && !canFly` (`UnitDef.h#L84`); именно для таких юнитов `UnitDef.cpp#L599` ищет `movementClass` в `MoveDefHandler` и заполняет `pathType`. Если `movementClass` не найден — `content_error` при загрузке. У воздушных юнитов `canFly=true` и `movementClass` не требуется.

    **Наземное движение (`CGroundMoveType`).**

    - `speed` (`UnitDef`) — максимальная скорость в элмо/с; внутри `AMoveType` преобразуется в `maxSpeed = speed / GAME_SPEED` (элмо/кадр; `GAME_SPEED = 30`). `rSpeed` — макс. скорость заднего хода (`maxReverseSpeed`).
    - `maxAcc`/`maxDec` (legacy `acceleration`/`brakeRate`) — ускорение и торможение в **элмо/кадр²**; в `GroundMoveType` это `accRate`/`decRate` (`GroundMoveType.cpp#L522-L524`). `maxDec` по умолчанию равен `maxAcc`.
    - `turnRate` — скорость поворота в единицах `SPRING_CIRCLE_DIVS = 65536` (полный оборот) за кадр. В `CGroundMoveType` ограничивается `[1, 32767]` и используется в `ChangeHeading`; при `turnRate == 0` фактически становится 1 (очень медленный поворот). `turnAccel = turnRate * (0.333` или `0.033` для кораблей`)` моделирует инерцию разворота (`GroundMoveType.cpp#L520`).
    - `turnInPlace` (по умолчанию `true`): при `true` юнит может разворачиваться на месте; `turnInPlaceSpeedLimit` ограничивает минимальную скорость в повороте при `turnInPlace=false` (вычисляется из `turnRate`, `speed`, `SQUARE_SIZE`, либо задаётся явно), `turnInPlaceAngleLimit` — угол (в градусах), до которого разрешено снижение скорости в повороте (`GroundMoveType.cpp#L1326-L1358`, `UnitDef.cpp#L528-L536`). В `UnitDef` эти поля читаются как `float`/`bool`; `turnInPlaceAngleLimit` сравнивается с `reqTurnAngle` в градусах.
    - `slideTolerance`: при `> 0` умножает допустимый уклон `MoveDef::maxSlope` (иначе 0 отключает послабление) — `GroundMoveType.cpp#L3243`.
    - `minCollisionSpeed`, `rollingResistanceCoefficient`, `groundFrictionCoefficient`, `atmosphericDragCoefficient`, `pushResistant`, `upright`, `upDirSmoothing`, `separationDistance` влияют на физику/коллизии (см. `UnitDef.cpp#L425-L456`).
    - `CGroundMoveType::Update`/ECS-системы (`GroundMoveSystem`, `GeneralMoveSystem`, `UnitTrapCheckSystem`) обрабатывают путь и коллизии; `CUnitHandler::UpdateUnitMoveTypes()` вызывается в начале тика юнитов (`UnitHandler.cpp#L436`).

    **Скорость на местности и вода.** `CMoveMath::GetPosSpeedMod` умножает максимальную скорость на:

    - `GroundSpeedMod` (`Tank`/`KBot`): `1 / (1 + slope * slopeMod)` для уклона в [0..1], где `slopeMod` по умолчанию `4 / (maxSlope + 0.001)` ([`MoveDefHandler.cpp#L273-L284`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L273)); также умножается на `GetDepthMod(height)` и `waterDamageCost` (если клетка под водой и карта наносит урон воде). При `slope > maxSlope` или глубине больше `MoveDef::depth` (`maxWaterDepth`) скорость 0 — клетка непроходима (`GroundMoveMath.cpp#L12`).
    - `HoverSpeedMod`: над водой скорость 1 (если карта не запрещает движение по воде), на суше `1/(1+slope*slopeMod)`, блок при `slope > maxSlope`.
    - `ShipSpeedMod`: корабль не может выйти на сушу; `depth = minWaterDepth`; клетка проходима при `-height >= depth` (над водой — нет).
    - `GetDepthMod(height)`: для `height > -minHeight` возвращает 1; ниже `-maxHeight` — 0; иначе `1 / clamp(a*depth² + b*depth + c, 0.01, maxScale)`, `depth = -height` ([`MoveDefHandler.cpp#L744`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L744)). Коэффициенты задаются в `depthModParams` (`minHeight`, `maxHeight`, `maxScale`, `quadraticCoeff`, `linearCoeff`, `constantCoeff`); legacy `depthMod` задаёт `linearCoeff`.

    **Важно о `maxSlope`:** в `MoveDef::MoveDef` значение из конфига (градусы) преобразуется функцией `DegreesToMaxSlope`: `deg = clamp(input, 0, 60) * 1.5`, затем хранится `1 - cos(deg * DEG_TO_RAD)`. То есть в рантайме `MoveDef.maxSlope` — не градусы, а число в [0, 1] (0…~0.5·π после множителя 1.5), а входное значение > 60 фактически ограничено 60. Для Lua `UnitDefs[id].moveDef.maxSlope` возвращает именно это внутреннее значение (`LuaUnitDefs.cpp#L460`). Значения по умолчанию: 60° для Tank/KBot, 15° для Hover; для Ship поле не используется.

    **`MoveDef` (кратко).** `MoveDef` читается из `gamedata/moveinfo.tdf` (`MoveDefHandler::Init`, [`MoveDefHandler.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L120)). Ключевые поля:

    - `name` (обязателен для поиска по `movementClass`), `speedModClass` (0 Tank, 1 KBot, 2 Hover, 3 Ship; если не задан — угадывается по подстрокам имени `tank`/`hover`/`ship`/`boat`, иначе KBot), `footprintX/Z` (в клетках; внутри масштабируются `SPRING_FOOTPRINT_SCALE` и приводятся к нечётной ширине), `height`, `maxWaterDepth`, `minWaterDepth`, `waterline`, `subMarine`, `maxSlope`, `slopeMod`, `crushStrength`, `avoidMobilesOnPath`, `allowTerrainCollisions`, `allowDirectionalPathing`, `allowRawMovement`, `preferShortestPath`, `heatMapping`, `flowMapping`, `heatMod`, `flowMod`, `heatProduced`, `speedModMults.mobileIdleMult/mobileBusyMult/mobileMoveMult`, `depthModParams.*`, `overrideUnitWaterline`.
    - `MoveDef::FloatOnWater()` = `speedModClass == Hover || speedModClass == Ship`; `followGround` = `Tank || KBot` (`MoveDefHandler.cpp#L286-L289`).
    - `speedModClass` определяет, какие множители скорости из `MapInfo::TerrainType` применяются (`tankSpeed`, `kbotSpeed`, `hoverSpeed`, `shipSpeed`) и выбор формул `MoveMath`.

    Полный перечень 33 ключей и Lua-полей `moveDef` — в [`../definitions/movedefs/index.md`](../definitions/movedefs/index.md) и `inventory/movedefs.json`.

    **Воздушное движение.** Разделение определяется `UnitDef::IsStrafingAirUnit()` / `IsHoveringAirUnit()` (`UnitDef.h#L76-L77`):

    - **Strafe (самолёты, бомбардировщики, перехватчики):** `canFly=true`, `hoverAttack=false` (и не строитель/не транспорт). `CStrafeAirMoveType` — самолёт не может остановиться в воздухе; движется вперёд, разворачивается через крен/тангаж/рыскание, выполняет заходы. Основные поля `UnitDef`: `maxBank`, `maxPitch`, `turnRadius`, `wingDrag`, `wingAngle`, `frontToSpeed`, `speedToFront`, `maxAileron`, `maxElevator`, `maxRudder`, `myGravity` (0.4 по умолчанию), `crashDrag` (0.005), `canLoopbackAttack` (только для истребителей), `canCrash`, `maxAcc` (для самолётов по умолчанию 0.065, если не задан). `speed` и `maxAcc` используются как скорость/ускорение; `wantedHeight` (`cruiseAltitude`) — желаемая высота. `CStrafeAirMoveType` переключает `Activate`/`Deactivate` при взлёте/посадке и вызывает `StartMoving`/`StopMoving` только при обнулении скорости.
    - **Hover (вертолёты/гоншипы, летающие строители, транспорты, `hoverAttack=true`):** `CHoverAirMoveType` может висеть, останавливаться и садиться (если `airHoverFactor`/`dlHoverFactor < 0` и `dontLand` не мешает). Поля: `hoverAttack` (включает hover-режим для не-строителей/не-транспортов), `airStrafe`, `bankingAllowed`, `cruiseAltitude` (`wantedHeight`), `turnRate` (скорость поворота), `maxAcc`/`maxDec` (по умолчанию 0.5, если не заданы), `ai`/`altitude` параметры. `hoverAttack=true` также означает, что юнит может стрелять без захода (см. `CAirCAI`).
    - **`canFly` и `hoverAttack`:** `canFly=true` и `hoverAttack=false` у строителя или транспорта всё равно даёт `CHoverAirMoveType` (см. `IsHoveringAirUnit`), даже без `hoverAttack`.
    - `canSubmerge` (только при `canFly`) позволяет самолёту нырять под воду для укрытия от радара/оружия (влияет на `AAirMoveType::canSubmerge`); не путать с подлодками (`MoveDef::subMarine`).
    - `UnitDef::bankingAllowed` влияет на визуальный крен в `CHoverAirMoveType`; `useSmoothMesh` — использовать сглаженную сетку высот.

    **Специальные режимы.**

    - **Подлодки:** `MoveDef::subMarine` (ключ `subMarine`) и `speedModClass=Ship`; `canSubmerge` у юнита — отдельный флаг для воздуха. `MoveDef::isSubmarine` влияет на `hasUnderwaterCollision`, воду/сонар и коллизии с надводными объектами (`MoveMath.cpp#L244-L266`).
    - **Скриптовое движение:** `CScriptMoveType` создаётся через `Spring.MoveCtrl.Enable(unitID)`; `LuaSyncedMoveCtrl` меняет скорость/позицию в обход обычного `AMoveType`. В `CUnit::PreInit` создаётся штатный `moveType`; `EnableScriptMoveType` сохраняет старый (`prevMoveType`).
    - **Транспорт:** переносимый юнит не использует собственный `moveType` для позиции — её задаёт `CUnit::UpdateTransportees()` каждый кадр после анимации (`UnitHandler::UpdatePostAnimation` → `UpdateTransportees`). См. [transports.md](transports.md).
    - **Статика:** `CStaticMoveType` не двигает юнит, но получает команды (например, фабрики/здания) и участвует в `GetMoveType`-запросах.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/MoveTypes/MoveDefHandler.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L31)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L505)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L81)
    - [`rts/Sim/Units/UnitDef.cpp` (обработка `speed`, `maxAcc`, `turnRate`, `movementClass`)](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L446)
    - Пример `MoveDef` совпадает с `examples/templates/rts-starter/gamedata/movedefs.lua`; учебный UnitDef-фрагмент иллюстративный и отдельным запуском не проверялся.

## Связанные материалы

- [MoveDefs: определения](../definitions/movedefs/index.md) · [Справочник MoveDef](../definitions/movedefs/reference.md)
- [Движение: полный раздел](../movement/index.md) · [Pathfinding](../pathfinding/index.md) · [Физика](../physics/index.md)
- [Танки](unit-types-tanks.md) · [Самолёты](unit-types-aircraft.md) · [Гоншипы](unit-types-gunships-helicopters.md) · [Корабли](unit-types-naval.md) · [Подлодки](unit-types-submarines.md)
- [Команды](commands.md) · [Транспорт](transports.md)

## Следующий шаг

Перейдите к [командам и `CommandAI`](commands.md), чтобы управлять движением и атаками юнитов из Lua и фабрик.
