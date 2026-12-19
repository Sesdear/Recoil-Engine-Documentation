# Обнаружение столкновений: `CCollisionHandler`, `TraceRay`, снаряды

Источники: `rts/Sim/Misc/CollisionHandler.cpp/.h`, `rts/Game/TraceRay.cpp/.h`, `rts/Sim/Projectiles/ProjectileHandler.cpp`, `WeaponProjectile.cpp`, `PlasmaRepulser.cpp`, `WeaponDef.cpp`, `LuaSyncedRead.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## `CCollisionHandler::DetectHit`

Сигнатура: `DetectHit(o, m, p0, p1, cq = nullptr, forceTrace = false)` или с явным `CollisionVolume* v`. Проверяет пересечение отрезка `p0..p1` (или точки `p0`) с объёмом объекта `o` в его матрице трансформации `m` ([CollisionHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.h#L89-L163)).

Порядок решений (`VERIFIED_SOURCE`, [CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L26-L74)):

1. Если `o->IsInVoid()` → `false`.
2. Если `v->DefaultToPieceTree()` → `IntersectPieceTree` (тест по bounding box модели, затем по `collisionVolume` каждой видимой детали; ближайшее попадание; `cq->SetHitPiece`).
3. Если `v->IgnoreHits()` → `false`.
4. Если `forceTrace || v->UseContHitTest()` → `Intersect` (непрерывный тест отрезка).
5. Иначе → `Collision` (дискретный тест точки `p0`).

### Дискретный тест (`Collision`)

- Early-out по сфере: если расстояние от центра объёма (`GetWorldSpacePos`) до точки больше `boundingRadius` — мимо ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L88-L106)).
- `defaultToFootPrint`: проверка клетки блокировочной карты (`ObjectInCell`), с отказом для неблокирующих/воздушных объектов.
- Иначе точка переводится в локальное пространство объёма (через `InvertAffine`, с учётом `relMidPos` и `offsets`) и проверяется:
  - sphere: `|p|² <= h.x²`;
  - ellipsoid: `(x/hx)² + (y/hy)² + (z/hz)² <= 1`;
  - cylinder: проекция вдоль primaryAxis `< h[axis]` и сумма квадратов двух других координат `<= 1`;
  - box: `|x|<hx && |y|<hy && |z|<hz` ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L142-L199)).
- При попадании `CollisionQuery` получает `b0 = CQ_POINT_IN_VOL`, `t0=0`, `p0=p` ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L108-L112)).

### Непрерывный тест (`Intersect`)

- Луч/отрезок переводится в локальные координаты; ранний отказ по AABB `[-halfScales, +halfScales]` ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L356-L406)).
- Ellipsoid/Sphere: перевод в единичную сферу (`p * HIScales`), квадратное уравнение; Sphere — частный случай ellipsoid ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L408-L503)).
- Cylinder: квадратное уравнение для боковой поверхности в unit-cylinder space + проверка торцов (end-caps) [CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L505-L691).
- Box: slab-тест по трём осям ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L693-L802)).
- Если точка `p0` уже внутри объёма, возвращается `true` с `CQ_POINT_IN_VOL` (`InsideHit()`); иначе заполняются ingress/egress точки `p0/p1`, `t0/t1`, флаги `b0/b1` (`CQ_POINT_ON_RAY`), `SwapParams()` и `Transform(m)` возвращают мировые координаты ([CollisionHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.h#L16-L87), [CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L400-L404)).
- `CollisionQuery::GetHitPosDist(pos,dir)` возвращает проекцию расстояния вдоль луча; для inside-hit возвращает 0 ([CollisionHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.h#L61-L67)).

`MouseHit` использует только непрерывный тест (`Intersect`), без ветки DISC; учитывает `DefaultToPieceTree` и `IgnoreHits` ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L202-L225)). `PrintStats` выводит счётчики дискретных/непрерывных тестов ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L19-L22)).

## Столкновения снарядов (`CProjectileHandler`)

Порядок в `CProjectileHandler::CheckCollisions()` ([ProjectileHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L648-L657)):

1. `CheckUnitFeatureCollisions(true)` — изменяет симуляцию.
2. `CheckUnitFeatureCollisions(false)` — unsynced-снаряды.
3. `CheckGroundCollisions(true)`.
4. `CheckGroundCollisions(false)`.

Для каждого снаряда с `checkCol && !deleteMe` (`synced`-проход):

```text
ppos0 = p->pos
ppos1 = p->pos + p->speed
quadField.GetUnitsAndFeaturesColVol(p->pos, p->speed.w + p->radius, units, features, &repulsers)
CheckShieldCollisions(p, repulsers)
CheckUnitCollisions(p, units)
CheckFeatureCollisions(p, features)
```

Внутри (`VERIFIED_SOURCE`, [ProjectileHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L391-L646)):

- **Флаги**: `CheckProjectileCollisionFlags(p, unit)` проверяет `collisionFlags * p->weapon` (только weapon-снаряды); `NONONTARGETS` → только цель `GetTargetObject() == u`; `NOCLOAKED`/`NONEUTRALS`; `NOFIREBASES` (транспорт-платформа владельца); `NOFRIENDLIES`/`NOENEMIES` по `teamHandler.AlliedAllyTeams`. Свой владелец всегда игнорируется.
- **Юниты**: пропуск если `!unit->HasCollidableStateBit(CSTATE_BIT_PROJECTILES)`; `DetectHit(unit, transform, ppos0, ppos1, &cq)`; если `cq.GetHitPiece()` — запоминается `SetLastHitPiece`; если не `InsideHit()` — позиция снаряда переносится в точку попадания на время вызова `p->Collision(unit)`, затем возвращается `ppos0`; `break` после первого попадания.
- **Фичи**: аналогично, но пропуск по `NOFEATURES` и `CSTATE_BIT_PROJECTILES`.
- **Щиты (`CPlasmaRepulser`)**: только для `p->weapon`; ранний выход если `interceptedByShieldType == 0`; `repulser->CanIntercept(interceptType, projAllyTeam)` проверяет `shieldInterceptType & interceptType`, `smartShield` (не блокирует союзников) и активность; из-за движения щита начало отрезка слегка сдвигается назад (`rppos0 = ppos0 + (ppos0-ppos1)*GetDeltaDist()`) — хак в коде; если `cq.InsideHit() && repulser->IgnoreInteriorHit(wpro)` — попадание игнорируется (для `exteriorShield`); иначе `repulser->IncomingProjectile(wpro, hitPos)` решает, поглощён/отражён ли снаряд ([ProjectileHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L515-L567), [PlasmaRepulser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/PlasmaRepulser.cpp#L122-L151)).
- **Земля/вода**: если `NOGROUND` — пропуск; если запланирован bounce — пропуск; `gy = CGround::GetHeightReal(x,z)`, `belowGround = pos.y < gy`, `insideWater = pos.y <= CGround::GetWaterLevel(x,z)` (0); если ни `belowGround`, ни (`insideWater && !ignoreWater`) — пропуск; при `belowGround` позиция выставляется на пересечение с ground-треугольником (`LineGroundCol` от `preFrameTra` до `pos`) или на `gy`; затем `p->Collision()` ([ProjectileHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L595-L646)).
- При `p->Collision(...)` вызывается `CWeaponProjectile::Explode(...)` (взрыв, урон/кратер), см. [physics/projectile-ballistics.md](../physics/projectile-ballistics.md) и [maps/terrain-deformation.md](../maps/terrain-deformation.md).

```mermaid
sequenceDiagram
    participant PH as CProjectileHandler
    participant QF as QuadField
    participant CH as CCollisionHandler
    participant P as CProjectile
    PH->>QF: GetUnitsAndFeaturesColVol(pos, speed.w+radius)
    QF-->>PH: units, features, repulsers
    PH->>CH: DetectHit(shield, ...)
    PH->>CH: DetectHit(unit, ..., ppos0..ppos1)
    CH-->>PH: CollisionQuery (hit / inside)
    PH->>P: Collision(unit/feature/ground)
    P->>P: Explode / damage / crater
```

## `TraceRay` (hitscan, наведение, избегание)

`TraceRay::TraceRay(pos, dir, traceLength, traceFlags, owner/allyTeam, hitUnit, hitFeature, hitColQuery)` ([TraceRay.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L193-L331)):

- Флаги трактуются как «не сканировать»: `NOENEMIES`, `NOFRIENDLIES`, `NOFEATURES`, `NONEUTRALS`, `NOGROUND`, `NOCLOAKED` (см. таблицу в [collision/index.md](index.md)).
- Нулевое направление → возвращает `-1`.
- `quadField.GetQuadsOnRay(pos, dir, traceLength)` — broad-phase по квадам.
- Для фич (если не `NOFEATURES`) и юнитов (если сканируется хоть один класс) проверяется `CSTATE_BIT_QUADMAPRAYS`; для юнитов — фильтр `owner`, `allyteam`/нейтрал/заклакированность; используется `CCollisionHandler::DetectHit(..., forceTrace=true)`; берётся ближайшее попадание, `traceLength` уменьшается.
- **Юниты имеют приоритет над фичами**: если попал юнит, `hitFeature = nullptr`.
- Земля (если не `NOGROUND`): `CGround::LineGroundCol(pos, pos + dir*traceLength)`; если `groundLength >= 0 && groundLength < traceLength`, то длина обрезается и `hitUnit/hitFeature` сбрасываются; `groundLength == 0` означает старт под землёй/на поверхности в направлении внутрь и блокирует луч ([TraceRay.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L315-L327)).
- Возвращает итоговую длину (исходную, если попаданий нет). Щиты в `TraceRay` не входят — отдельно `TraceRayShields` собирает ближайшие пересечения с `CPlasmaRepulser` (сфера щита) и сортирует по расстоянию ([TraceRay.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L334-L370)).
- `GuiTraceRay` (мышь/экран) использует `selectionVolume`, `noSelect`, LOS/радар/туман, иконки-сферы `iconRadius`, воду (`ignoreWater`), `selectThroughGround`; даёт приоритет юнитам внутри фабрики над самой фабрикой ([TraceRay.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L373-L526)).
- `TestCone` и `TestTrajectoryCone` используются оружием для `HaveFreeLineOfFire` (проверка союзников/нейтралов/фич в конусе/параболе); `TestTrajectoryCone` может давать false negatives (комментарий в коде) ([TraceRay.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L86-L183), [TraceRay.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L529-L661)).

Использование в оружии: `CBeamLaser`, `CLightningCannon`, `CRifle` вызывают `TraceRay` в `Fire`, `CWeapon::HaveFreeLineOfFire` — комбинацию `TraceRay`/`TestCone`, `Cannon` — `TestTrajectoryCone`/`TrajectoryGroundCol` ([BeamLaser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BeamLaser.cpp#L319-L362), [Weapon.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1135-L1175), [Cannon.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L60-L108)). `VERIFIED_SOURCE`.

## Lua-трассировка

### `Spring.TraceRayInDirection` / `Spring.TraceRayBetweenPositions`

- Возвращает **все** попадания (юниты и/или фичи) по лучу, отсортированные по дистанции: массив `{hitLength, objectID, objectType}`; `objectType` — `"unit"` или `"feature"` ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9310-L9443)).
- Параметр `type` (обязательный для InDirection; для BetweenPositions — 7-й аргумент) должен быть `"unit"`, `"feature"` или `"both"` ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9310-L9317), [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9420-L9442)).
- Проверяет `CSTATE_BIT_QUADMAPRAYS`, для юнитов — `LuaUtils::IsUnitInLos`, для фич — `IsFeatureVisible`; использует `DetectHit(..., forceTrace=true)`; **не проверяет землю/воду и щиты**.
- `TraceRayInDirection(..., maxLength = 999999, type)`; `TraceRayBetweenPositions(startX,startY,startZ,endX,endY,endZ,type)` (без `maxLength` и без default).

### `Spring.TraceRayGroundInDirection` / `TraceRayGroundBetweenPositions`

- Используют `CGround::LineGroundWaterCol(pos, dir, maxLen, testWater, synced)`; возвращают `rayLength, x, y, z` либо ничего, если попадания нет (`-1`) ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9445-L9518)).
- InDirection: `posXYZ, dirXYZ, maxLength=999999[, testWater=true]`; BetweenPositions: `startXYZ, endXYZ[, testWater=true]`.

### Пример

```lua
-- Все юниты и фичи на линии огня от (0,100,0) в направлении +X на 2000 эльмов
local hits = Spring.TraceRayInDirection(0, 100, 0, 1, 0, 0, 2000, "both")
for i, hit in ipairs(hits) do
    local dist, id, kind = hit[1], hit[2], hit[3]
    Spring.Echo(("%d: %s #%d at %.1f"):format(i, kind, id, dist))
end

-- Пересечение с рельефом/водой
local len, x, y, z = Spring.TraceRayGroundInDirection(0, 500, 0, 0, -1, 0, 1000, true)
if len then Spring.Echo("Ground hit at", x, y, z) end
```

Статус примера `PARTIAL` (иллюстрация API, не запускался).

## Типичные ошибки и ограничения

- `DetectHit` с `UseContHitTest() == false` проверяет **только точку `p0`** — быстро пролетающий снаряд/луч может «протуннелировать». Для надёжных попаданий используйте непрерывный тест (`tType=1`/`forceTrace=true`), который по умолчанию включён для объёмов из UnitDef/FeatureDef ([CollisionHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.h#L36-L39), [CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L66-L71)).
- При `collisionVolume` в виде сферы/бокса `DetectHit` не знает о форме модели; неточные объёмы дают промахи/попадания «в воздух». Per-piece объёмы (`usePieceCollisionVolumes`) точнее, но дороже ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L274-L308)).
- `TraceRay` не тестирует воду отдельно от земли: `LineGroundCol` только terrain; вода проверяется в `CheckGroundCollisions` для снарядов (`py <= GetWaterLevel`) и в `GuiTraceRay`/`TraceRayGround*` ([TraceRay.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L315-L327), [ProjectileHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L624-L645)).
- `TraceRayInDirection`/`BetweenPositions` в Lua возвращает юнитов только в LOS и не проверяет `CSTATE_BIT_PROJECTILES`; для скрытых/невидимых объектов попаданий не будет ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9330-L9365)).
- `NOFIREBASES`/`NONONTARGETS` в `TraceRay` не участвуют (комментарий в `TraceRay.h`: «ignored by raytraces»); они применяются в `CheckProjectileCollisionFlags` ([TraceRay.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.h#L18-L25), [ProjectileHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L400-L417)).
- `VERIFIED_SOURCE`: `CheckUnitCollisions` прекращает проверку после первого юнита из списка квадов; порядок юнитов в квадах не гарантирует выбор ближайшего при нескольких пересечениях в одном кадре (в отличие от `TraceRay`, который сравнивает расстояния) ([ProjectileHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L446-L472)).
