# Ограничения физики

Страница честно перечисляет, чего в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) **нет** или что работает ограниченно, и показывает, как обойти ограничения средствами Lua. Если вы ожидаете rigid-body движок, ragdoll или плавание по Архимеду — прочитайте эту страницу до начала проектирования механик.

## Что это такое

«Физика» Recoil Engine — это набор специализированных кинематических и эвристических симуляций (MoveType-контроллеры, интегрирование снарядов, drag/гравитация фич, импульсы), а не универсальный решатель твёрдых тел. Здесь собраны ограничения, которые чаще всего приводят к переделке геймплея или патчу C++.

## Зачем это нужно

Зная границы, проще выбрать реалистичный путь:

- для свободного полёта с вращением использовать `MoveCtrl` (+ Lua-коллизии), а не искать rigid body;
- для плавания/локальных уровней воды — Lua-логику движения, а не `SetWaterParams`;
- для тоннелей/мостов — Lua-имитацию или патч C++, а не хитрости heightmap.

## Чего нет нативно

| Возможность | Статус | Доказательство/причина | Что делать |
|---|---|---|---|
| Полноценный rigid-body движок (вращение тел от ударов, инерция, угловой момент) | `UNSUPPORTED` | Нет angular velocity/инерции у `CWorldObject`/`CSolidObject`; `ApplyImpulse` только `speed += impulse`; поворот юнитов — `heading`/`dirVectors` от MoveType | Lua-симуляция через `MoveCtrl.SetRotationVelocity`/`SetPhysics`, либо кастомный C++ |
| Ragdoll / сочленения / верёвки / ткани | `UNSUPPORTED` | Нет constraint solver; части модели двигаются скриптами (`COB`/Lua), не физикой | Анимации скриптами/`LuaRenderable`, Lua-цепочки на `SetFeaturePhysics`/`MoveCtrl` (дорого) |
| Выпуклые/произвольные меши для столкновений | `UNSUPPORTED` | `CollisionVolume` — только sphere/ellipsoid/cylinder/box; per-piece объёмы — тоже примитивы | Разбить модель на несколько piece-объёмов (`usePieceCollisionVolumes`, `SetUnitPieceCollisionVolumeData`) или Lua-проверки |
| Buoyancy/гидродинамика (Архимед, течение, локальные уровни воды) | `UNSUPPORTED` | Вода — плоскость `y=0`; юниты следуют `waterline`; фичи тонут/плавают двоично (`floating`) | Lua-логика вертикальной скорости/`MoveCtrl`; визуальный `SetWaterParams` не меняет физику |
| Гравитация к точкам/планетам, произвольное направление | `UNSUPPORTED` | Гравитация всегда `UpVector * mapInfo->map.gravity` (`-Y`) | В `ScriptMoveType` можно задать только множитель `gravityFactor`; произвольное поле — Lua-интегрирование через `MoveCtrl.SetVelocity` каждый кадр |
| Глобальный `Spring.SetGravity` | `UNSUPPORTED` | В API нет; есть только `MoveCtrl.SetGravity` и `SetProjectileGravity` | `MoveCtrl` для юнитов, `SetProjectileGravity` для снарядов; для карты — `mapinfo.gravity`/modrule `forcedMapGravityStrength` |
| Столкновения тел с деформацией/отскоком как в физическом движке | `PARTIAL` | Есть упрощённый `UpdateSkid` (импульсы, полу-упругий удар 0.5, отражение 1.8, урон по `minCollisionSpeed`), но только для `GroundMoveType` и при `allowUnitCollisionDamage` для урона; без вращения | Lua-обработчики `UnitCollision`/`UnitPreDamaged`; подстроить modrules |
| Настоящие упругие столкновения юнитов | `PARTIAL` | Формула в `CheckCollisionSkid` намеренно не сохраняет импульс (комментарий: чтобы не взрывать симуляцию в толпе), скорость сближения делится на 2 | Lua-коррекция скоростей; понимать, что это эвристика |
| Физика юнитов вне MoveType (свободный полёт с вращением) | `PARTIAL` | `ScriptMoveType` интегрирует только поступательную скорость + `rot`/`rotVel` (Euler-скорость вращения без инерции/коллизий), `trackSlope`/`trackGround`/`trackLimits`, но не сталкивается с юнитами/террейном как тело | `MoveCtrl` + Lua-коллизии; или `canFly` MoveType |
| Аэродинамика (подъёмная сила, сваливание) | `PARTIAL` | `CStrafeAirMoveType` — эвристический контроллер (bank/pitch/aileron/elevator/rudder, `turnRadius`, `myGravity`), не CFD/rigid-body; `HoverAirMoveType` просто следует `wantedHeight` | Подстройка `MoveCtrl.SetAirMoveTypeData`/UnitDef-тегов; Lua-автопилот на `MoveCtrl` |
| Столкновение произвольных снарядов с рельефом (тоннели, overhangs) | `UNSUPPORTED` | `CGround::LineGroundCol` и `GetHeightReal` — только одна heightmap-поверхность | См. [maps/custom-terrain.md](../maps/custom-terrain.md); 3D-препятствия только через `collisionVolume` юнитов/фич |
| Вращение фич от импульса/удара | `UNSUPPORTED` | `CFeature` физика только поступательная (`speed` + drag/gravity); ориентация меняется скриптом/`SetFeatureRotation` | Lua-анимация/`SetFeatureRotation` |
| Настоящие тросы/транспортные физические связи | `UNSUPPORTED` | Транспорт прикрепляет юнит (`Attach`/`Detach`), `Drop` запускает `FALLING` с `fallSpeed`; троса нет | Lua-логика `MoveCtrl` |

## Частичные/неочевидные ограничения

- **`allowGroundUnitGravity` по умолчанию `false`**: `UnitDef.myGravity` (дефолт `0.4`) у наземных юнитов не влияет на обычное движение, пока modrule не включён; при этом в `UpdateSkid` и `UpdateControlledDrop` всегда используется `mapInfo->map.gravity`.
- **`fallSpeed`/`unitFallSpeed`** влияют только на контролируемый сброс (`CUnit::Drop` → `UpdateControlledDrop`); это не общая гравитация падения юнита (`PARTIAL`).
- **`MoveCtrl` не отменяет ограничения карты/воды**: `ScriptMoveType` сам по себе не проверяет ground collision (кроме `trackGround`), но `SetUnitPosition` 2D ставит на поверхность; `noBlocking` убирает объект из `GroundBlockingObjectMap`.
- **`Spring.SetUnitPhysics`/`SetUnitVelocity`** не переключают контроллер: обычный MoveType перезапишет скорость/позицию в следующем кадре; для устойчивого управления нужен `MoveCtrl` или `SetGroundMoveTypeData`/`SetAirMoveTypeData` (`PARTIAL`).
- **Drag** — упрощённая квадратичная модель со сферой по массе (плотность 8000 кг/м³) и порогом остановки 0.5 эльма/с; она не зависит от реальной формы/ориентации; `dragScales` можно менять через `SetUnitPhysics` (`VERIFIED_SOURCE` по коду, но точность модели — эвристика).
- **Импульс на земле** проецируется через нормаль земли, а `CanApplyImpulse` у некоторых MoveType может отклонить импульс (например, `CGroundMoveType::CanApplyImpulse` проверяет `pushResistance`/состояние); `VERIFIED_SOURCE`.
- **Транспортируемые юниты** не имеют собственной физики, пока прикреплены; импульс передаётся транспорту пропорционально массам.
- **Снаряды без подшагов**: `CProjectile::Update` делает один шаг на кадр; на очень высокой скорости возможны артефакты, хотя коллизии проверяются по отрезку `ppos0..ppos1`.

## Как реализовать «свою физику» без патча C++

1. **Юнит**: `Spring.MoveCtrl.Enable(unitID)` → каждый кадр (в `GameFrame`/`Update` гаджета) управляйте скоростью/позицией/поворотом через `MoveCtrl.SetVelocity/SetPosition/SetRotation` или `MoveCtrl.SetPhysics`; для гравитации/интегрирования включите `SetExtrapolate(true)`, `SetGravity(factor)`, `SetDrag(...)`, `SetTrackGround`/`SetTrackLimits`/`SetCollideStop`. Помните: `CScriptMoveType` не проверяет столкновения с другими юнитами/террейном, кроме `trackGround`/`trackLimits`; коллизии нужно проверять в Lua (`Spring.GetUnitsInCylinder`, `GetGroundHeight`, `TraceRay*`) или оставить обычный MoveType.
2. **Фича**: `Spring.SetFeatureMoveCtrl(featureID, true, vx,vy,vz, ax,ay,az)` — интегрирование позиции с постоянным ускорением каждый кадр; либо `SetFeaturePhysics` + `SetFeatureVelocity` и маски осей для частичного отключения физики.
3. **Снаряд**: `Spring.SpawnProjectile(weaponDefID, {...})` + `SetProjectileMoveControl(projID, true)` + каждый кадр `SetProjectilePosition/Velocity`; либо `SpawnProjectile` с `gravity` и `SetProjectileGravity`.
4. **Столкновения** для кастомной физики: `Spring.TraceRayInDirection/BetweenPositions` (юниты/фичи, LOS-фильтр), `TraceRayGroundInDirection/BetweenPositions` (земля/вода), `GetUnitsInSphere/Cylinder/Box`, `GetUnitCollisionVolumeData`, `GetFeatureCollisionVolumeData`.

Это Lua-абстракции (`PARTIAL`), а не нативная поддержка физического движка; производительность и синхронизация полностью на стороне Lua-кода.

## Пример кода

Мини-пример «своей физики» для юнита: гравитация + остановка на земле через `MoveCtrl` (иллюстрация, `PARTIAL`):

```lua
-- LuaRules/Gadgets/custom_gravity.lua
local gadget = gadget or {}
local tracked = {}

function gadget:Initialize()
    for _, unitID in ipairs(Spring.GetAllUnits()) do
        tracked[unitID] = true
    end
end

function gadget:UnitCreated(unitID)
    tracked[unitID] = true
end

function gadget:UnitDestroyed(unitID)
    tracked[unitID] = nil
end

function gadget:GameFrame()
    for unitID in pairs(tracked) do
        if not Spring.MoveCtrl.IsEnabled(unitID) then
            Spring.MoveCtrl.Enable(unitID)
            Spring.MoveCtrl.SetExtrapolate(unitID, true)
            Spring.MoveCtrl.SetGravity(unitID, 1.0)
            Spring.MoveCtrl.SetTrackGround(unitID, true)
            Spring.MoveCtrl.SetCollideStop(unitID, true)
        end
    end
end

return gadget
```

Такой гаджет переводит все юниты на скриптовый контроллер с гравитацией карты и остановкой у земли. Для реальной игры ограничьте список нужными юнитами: `MoveCtrl` отключает обычное движение/столкновения и может быть дорогим при большой армии.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Юнит «зависает» после `MoveCtrl.Enable` | `SetExtrapolate(true)`/`SetVelocity` не заданы или `MoveCtrl` не отключает обычные приказы | Для штатного движения не включайте `MoveCtrl`; для кастомного — управляйте скоростью/позицией каждый кадр |
| `AddUnitImpulse` не подбрасывает юнит | Импульс делится на массу; на земле проецируется на нормаль; `CanApplyImpulse` может отклонить | Увеличьте импульс/уменьшите массу; проверьте `pushResistant` и `allowUnitCollisionDamage` |
| После `SetUnitPosition` в 3D юнит падает обратно | Обычный MoveType прижимает к земле/воде | Используйте `MoveCtrl` или `canFly` MoveType |
| Вода ведёт себя не как локальный водоём | Вода — плоскость `y=0`, buoyancy нет | Lua-логика `MoveCtrl` или визуальные эффекты; см. [maps/custom-terrain.md](../maps/custom-terrain.md) |
| Снаряд на огромной скорости не попадает | Нет подшагов, один шаг Эйлера на кадр | Снизьте скорость/увеличьте радиус; проверяйте траекторию в Lua |
| `SetFeatureMoveCtrl(..., true, ...)` не двигает фичу | Неверные аргументы/маски или конфликт с обычной физикой | Сверьтесь с `docs/lua-api/` и примером выше |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Почему нет rigid body.** `CWorldObject` хранит только `pos` и `speed` (`float4`), без угловой скорости/тензора инерции. `CSolidObject::ApplyImpulse` делает `speed += impulse`; `CUnit::ApplyImpulse` делит импульс на массу, передаёт в транспорт и проецирует на нормаль земли, затем проверяет `moveType->CanApplyImpulse`. Поворот юнита задаётся `heading`/`dirVectors` MoveType, а не физикой.

    **Столкновения юнитов.** `CGroundMoveType::UpdateSkid`/`CheckCollisionSkid` используют 2D-окружности/футпринты, делят скорость сближения пополам и отражают статичные препятствия с коэффициентом 1.8; вращения нет. Урон включается modrule `allowUnitCollisionDamage`, для фич урон наносится всегда.

    **`CScriptMoveType`.** Интегрирует `velVec` с `gravVec`, `wind`, `relVel`, `drag` и `rot += rotVel` (Euler), проверяет `trackGround` (`GetHeightReal + groundOffset`) и `CheckLimits` (AABB), но не выполняет коллизий с другими объектами/террейном.

    **Фичи.** `CFeature::UpdateVelocity` — только поступательная скорость с гравитацией/drag; ориентация меняется скриптом/`SetFeatureRotation`.

    **Авиация.** `CStrafeAirMoveType` и `CHoverAirMoveType` — пропорциональные эвристики (`wingDrag`, `maxAileron/Elevator/Rudder`, `wantedHeight`, `altitudeRate`), без реальной аэродинамики и угловой инерции; часть проверок `maxBank`/`maxPitch` в коде закомментирована.

    **Террейн.** `CGround::LineGroundCol`/`GetHeightReal` работают только с одной heightmap-поверхностью; локальных уровней воды и overhang-поверхностей нет.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [SolidObject.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L63-L93), [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1475-L1492) — состояния и `ApplyImpulse`.
    - [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1511-L1803) — skid и столкновения.
    - [ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L193) — `CScriptMoveType`.
    - [Feature.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L560-L648) — физика фич.
    - [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1046-L1191), [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L796-L880) — авиация.
    - [Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L10-L65) — одна heightmap-поверхность.

    Статус: перечень ограничений и причины — `VERIFIED_SOURCE`; оценка «PARTIAL» в таблицах отражает эвристический характер механик; примеры — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedCtrl.cpp#L4137-L4157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4137-L4157)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L619-L635`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L619-L635)
    - [`rts/Sim/Misc/ModInfo.cpp#L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L39)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1653-L1681`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1653-L1681)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1658`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1658)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1736-L1748`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1736-L1748)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L526-L527`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L526-L527)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L684-L712`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L684-L712)
    - [`rts/Sim/MoveTypes/GroundMoveType.h#L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.h#L79)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L126-L193`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L126-L193)
    - [`rts/Sim/Objects/SolidObject.cpp#L335-L374`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L335-L374)
    - [`rts/Sim/Projectiles/Projectile.cpp#L149-L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L149-L157)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L583-L592`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L583-L592)
    - [`rts/Sim/Units/Unit.cpp#L1475-L1482`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1475-L1482)
    - [`rts/Sim/Units/Unit.cpp#L643-L658`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L643-L658)

## Связанные материалы

- [index.md](index.md) — обзор физики.
- [falling-and-gravity.md](falling-and-gravity.md) — гравитация, падение и `MoveCtrl`.
- [projectile-ballistics.md](projectile-ballistics.md) — баллистика и снаряды.
- [../movement/script-move.md](../movement/script-move.md) — полный API `Spring.MoveCtrl`.
- [../maps/custom-terrain.md](../maps/custom-terrain.md) — тоннели, мосты и локальные водоёмы.
- [../collision/index.md](../collision/index.md) — какие формы столкновений доступны.

## Следующий шаг

[Вернуться к разделу «Физика» →](index.md)
