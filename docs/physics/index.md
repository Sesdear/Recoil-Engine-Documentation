# Физика и движение в Recoil Engine

Обзор «физической» модели Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Исходники: `rts/Sim/Objects/*`, `rts/Sim/MoveTypes/*`, `rts/Sim/Projectiles/*`, `rts/Sim/Weapons/*`, `rts/Map/Ground.*`, `rts/Lua/LuaSyncedCtrl.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`.

## Главный вывод

**В движке нет универсального физического движка (rigid body / ragdoll / constraints solver).** Вместо этого используется набор специализированных симуляций:

| Область | Модель | Где реализовано |
|---|---|---|
| Юниты | Кинематические MoveType-контроллеры (`GroundMoveType`, `AAirMoveType` и наследники, `StaticMoveType`, `ScriptMoveType`) с ускорением, торможением, поворотом, гравитацией по типу движения | [MoveTypes](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L23-L60) |
| Снаряды | Простое интегрирование Эйлера: `speed += gravity; pos += speed` + собственные апдейты типа снаряда (наведение, ускорение, TTL) | [Projectile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L149-L157) |
| Фичи | Падение с гравитацией и drag, трение о землю, движение по воде, `MoveCtrl` | [Feature.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L560-L648) |
| Столкновения | 4 примитива `CollisionVolume`, луч/отрезок `CCollisionHandler`, 2D-блокировка/`QuadField`; без расчёта угловых моментов и деформации тел | [CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L26-L74) |
| Импульсы | Взрыв/удар добавляет вектор к скорости (`ApplyImpulse`), притяжение к нормали земли на земле; масса влияет на деление импульса | [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1475-L1492) |
| Вода/воздух | Постоянные плотности `atmosphere.fluidDensity` / `water.fluidDensity`; drag упрощённый (сфера эквивалентного радиуса по массе) | [SolidObject.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L335-L374) |

Следствия: нет настоящих твёрдых тел с вращением при ударе, нет суставов/верёвок/тканей, нет столкновений произвольных мешей, нет buoyancy-модели (есть лишь жёстко заданная скорость/плавучесть и `floating` у фич). Всё, что выходит за эти рамки, требует Lua-логики или изменений C++.

## Гравитация: источники и масштаб

- В `mapinfo.lua` поле `gravity` задаётся в **эльмах/с²** и хранится как `-gravity / GAME_SPEED²` (эльмы/кадр²); `GAME_SPEED = 30` ([MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L101-L103), [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L48-L53)). По умолчанию `130.0`.
- Modrule `system.forcedMapGravityStrength` может принудительно переопределить гравитацию карты (задаётся в `gamedata/modrules.lua`, в эльмах/с²) ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L204-L205), [ModInfo.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.h#L240-L241)).
- `Game.gravity` в Lua — read-only (`-mapInfo->map.gravity * GAME_SPEED²`), ([LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L115-L116)).
- **Нативной глобальной функции `Spring.SetGravity` нет** — это `UNSUPPORTED`. Гравитацию отдельного юнита можно менять только в `ScriptMoveType` через `Spring.MoveCtrl.SetGravity(unitID, factor)` (множитель к `mapInfo->map.gravity`, используется при `extrapolate=true`) ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L543-L557), [ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L124)). У снарядов — `Spring.SetProjectileGravity(projID, g)` (переопределяет `mygravity`, эльмы/кадр²) ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5911-L5926)).
- У оружия `myGravity` переопределяет гравитацию карты для баллистики/ракет; `0` — использовать карту ([WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L120), [Cannon.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L32-L38)). Подробнее — [projectile-ballistics.md](projectile-ballistics.md).

## Базовые уравнения и представление состояния

- `CWorldObject` хранит `pos` (низ объекта) и `speed` (`float4`, xyz — эльмы/кадр, w — модуль) ([WorldObject.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/WorldObject.h#L43-L55), [WorldObject.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/WorldObject.h#L86-L91)).
- Дискретное время: 1 кадр = 1/30 с (`GAME_SPEED`); все ускорения и гравитация в коде — в эльмах/кадр², скорости — эльмы/кадр.
- `CSolidObject::UpdatePhysicalState` определяет `ONGROUND/INWATER/UNDERWATER/UNDERGROUND/INAIR/INVOID` по позиции, воде `y=0` и радиусу ([SolidObject.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L108-L153)).
- Drag `GetDragAccelerationVec(atmoDensity, waterDensity, dragCoeff, frictionCoeff)`:
  - при скорости < 0.5 эльма/с возвращает полную остановку;
  - оценивает радиус как сферу из массы при плотности материала 8000 кг/м³, площадь сечения `πr²`;
  - квадратичный drag по воздуху/воде + трение по земле; `dragScales` — маски `(x,y,z)` для воздуха/воды/земли ([SolidObject.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L335-L395), [SolidObject.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L249)).
- `UnitDef` задаёт коэффициенты `atmosphericDragCoefficient` (1.0), `groundFrictionCoefficient` (0.01), `rollingResistanceCoefficient` (0.05), `mass`, `minCollisionSpeed` (1.0), `slideTolerance` (0.0 — отключено) ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L433-L438)). `VERIFIED_SOURCE`.

## Типы движения (`MoveType`)

| Класс | Когда назначается | Кратко |
|---|---|---|
| `CGroundMoveType` | `IsGroundUnit()` (`pathType != -1 && !canFly`) — танки, боты, корабли, ховеры (по MoveDef speedModClass) | Следует по пути, ускорение/торможение/поворот, skid, падение, столкновения/толкание, terrain speed mod; см. [movement/ground.md](../movement/ground.md) |
| `CStrafeAirMoveType` | `IsStrafingAirUnit()`: самолёты (`!builder && !transport && !hoverAttack`) | Аэродинамичная модель с креном/тангажом, `turnRadius`, `myGravity`; см. [movement/air.md](../movement/air.md) |
| `CHoverAirMoveType` | `IsHoveringAirUnit()`: builders/transports/`hoverAttack` | Ганшип/витолёт: зависание, взлёт/посадка, `wantedHeight`, `airStrafe`; см. [movement/hover.md](../movement/hover.md) |
| `CStaticMoveType` | иммобильные юниты (`IsImmobileUnit()`, без `canFly` и `speed<=0`) | Держит юнит на земле/воде, поддерживает транспорт; см. [movement/movetypes.md](../movement/movetypes.md) |
| `CScriptMoveType` | при `MoveCtrl.Enable(unitID)` | Полный Lua-контроль позиции/скорости/ускорения; см. [movement/script-move.md](../movement/script-move.md) |

Фабрика: `MoveTypeFactory::GetMoveType` и `GetScriptMoveType` ([MoveTypeFactory.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L23-L60)). Подробнее — [movement/index.md](../movement/index.md).

## Импульсы и урон

- При `CUnit::DoDamage(..., impulse, ...)`: вызывается `UnitPreDamaged` (Lua может отменить/изменить `impulseMult`); затем `script->WorldHitByWeapon` и `ApplyImpulse((impulse * impulseMult) / mass)` ([Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1400-L1427)).
- `CUnit::ApplyImpulse`: если юнит в транспорте — передаёт импульс транспорту с пересчётом по массе; на земле проецирует импульс на нормаль земли (убирает компоненту «в землю»); если `moveType->CanApplyImpulse(modImpulse)` разрешает — добавляет к скорости (`CSolidObject::ApplyImpulse` → `speed += impulse`) ([Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1475-L1492), [SolidObject.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L135)).
- `Spring.AddUnitImpulse(unitID, x, y, z)` ограничивает компоненты `[-MAX_EXPLOSION_IMPULSE, +MAX_EXPLOSION_IMPULSE]` (`1e4`) и вызывает `ApplyImpulse` ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4514-L4536), [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L134-L137)).
- Взрывы: `param.impulseBoost/impulseFactor` влияют на импульс, `expSpeed` — скорость распространения урона; при расстоянии `< expSpeed * DIRECT_EXPLOSION_DAMAGE_SPEED_SCALE` урон применяется сразу, иначе откладывается по кольцевому буферу кадров ([GameHelper.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L120-L173), [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L139-L143)).
- `Spring.SetUnitMass` / `SetFeatureMass` меняют массу (clamp к `MINIMUM_MASS..MAXIMUM_MASS` в `SetMass`) ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4159-L4168), [SolidObject.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L216-L221)).

## Прямое управление «физикой» из Lua

| Функция | Что делает | Ограничения |
|---|---|---|
| `Spring.SetUnitPhysics(unitID, posX,posY,posZ, velX,velY,velZ, rotX,rotY,rotZ[, dragX,dragY,dragZ])` | Устанавливает позицию (`ForcedMove`), скорость, ориентацию (Euler PYR), `dragScales` (clamp 0..1) | Не меняет MoveType; обычный MoveType на следующем апдейте может перезаписать скорость/позицию. `VERIFIED_SOURCE` [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4137-L4157), [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L786-L817) |
| `Spring.SetFeaturePhysics(...)` | То же для фичи | У фичи есть собственная физика (drag+gravity), см. ниже |
| `Spring.SetUnitVelocity(unitID, vx,vy,vz)` | Задаёт скорость (компоненты clamp `±MAX_UNIT_SPEED=1000`) | MoveType может перезаписать; для полного контроля используйте `MoveCtrl`/`SetGroundMoveTypeData` |
| `Spring.SetUnitPosition`, `SetUnitRotation`, `SetUnitDirection`, `SetUnitHeadingAndUpDir` | Позиция/ориентация | Позиция 2D ставится на ground/water; см. [movement/script-move.md](../movement/script-move.md) |
| `Spring.MoveCtrl.Enable(unitID)` + `SetPhysics/SetPosition/SetVelocity/SetGravity/SetWindFactor/SetDrag/SetExtrapolate/SetLimits` | Полный scripted-контроль: `CScriptMoveType` сам интегрирует скорость, гравитацию, ветер, drag, ограничения | Работает только пока включён MoveCtrl; см. [movement/script-move.md](../movement/script-move.md) |
| `Spring.SetProjectilePosition/Velocity/MoveControl/Gravity` | Прямое управление снарядом | `SetProjectileMoveControl` доступен только weapon/piece-снарядам; позицию/скорость можно менять и без него, но движок продолжит интегрировать. `VERIFIED_SOURCE` [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5623-L5688), [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5911-L5926) |

## Разделы

- [falling-and-gravity.md](falling-and-gravity.md) — падение, гравитация юнитов/фич/авиации, контролируемый сброс, collision damage.
- [projectile-ballistics.md](projectile-ballistics.md) — баллистика Cannon, ракеты, торпеды, Starburst, лазеры, бомбы, интегрирование.
- [limitations.md](limitations.md) — чего нет (rigid body, ragdoll, buoyancy, вращение от ударов, произвольные меши) и что делать вместо этого.
- [movement/index.md](../movement/index.md) — MoveType и параметры движения.
- [collision/index.md](../collision/index.md) — объёмы и обнаружение столкновений.
