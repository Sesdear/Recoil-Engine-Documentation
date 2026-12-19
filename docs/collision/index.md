# Коллизии и объёмы столкновений

Обзор подсистемы коллизий Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Основные файлы: `rts/Sim/Misc/CollisionHandler.*`, `CollisionVolume.*`, `QuadField.*`, `rts/Sim/Objects/SolidObject*`, `rts/Sim/Projectiles/ProjectileHandler.cpp`, `rts/Game/TraceRay.*`.

## Две разные «коллизии»

1. **Коллизии тел/снарядов/трасс с объёмами юнитов и фич** — `CCollisionHandler` + `CollisionVolume` (3D-формы: сфера, эллипсоид, цилиндр, бокс). Используются для попаданий снарядов, hitscan-трасс, наведения/избегания, щитов, выделения мышью.
2. **Проходимость и столкновения движения наземных юнитов** — 2D-блокировочная карта `GroundBlockingObjectMap` + `CMoveMath` + `CGroundMoveType` (footprint, yardmap, crush, pushing). Это отдельная система, описанная в [pathfinding/movemath.md](../pathfinding/movemath.md) и [movement/ground.md](../movement/ground.md).

Обе системы связаны через `CSolidObject` (`collisionVolume`, `blocking`, `physicalState`, `collidableStateBits`).

## Быстрая карта подсистемы

| Компонент | Назначение | Страница |
|---|---|---|
| `CollisionVolume` | Геометрия объёма и параметры hit-test (DISC/CONT, ignoreHits, piece tree, footprint) | [volumes.md](volumes.md) |
| `CCollisionHandler` | Точечный (`Collision`) и непрерывный (`Intersect`) тест луча/отрезка против формы | [detection.md](detection.md) |
| `TraceRay` | Луч по QuadField: юниты/фичи/земля, щиты, GUI-выбор | [detection.md](detection.md) |
| `CQuadField` | Пространственный индекс: квады 128×128 эльмов (по умолчанию) | [spatial-queries.md](spatial-queries.md) |
| Lua API | Запросы областей, `TraceRay*`, изменение/чтение `collisionVolume` | [volumes.md](volumes.md), [detection.md](detection.md), [spatial-queries.md](spatial-queries.md) |

## Формы столкновений (`CollisionVolume`)

Статус `VERIFIED_SOURCE` ([CollisionVolume.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.h#L20-L159), [CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L57-L228)):

| Тип | Enum | Параметры | Примечание |
|---|---|---|---|
| Эллипсоид | `COLVOL_TYPE_ELLIPSOID = 0` | `scales` x/y/z — полные длины осей; `offsets` — смещение от `midPos` в осях объекта | Если все оси равны, конвертируется в сферу; слишком вытянутые оси ограничиваются (минимум 2% от максимальной) |
| Цилиндр | `COLVOL_TYPE_CYLINDER = 1` | `scales` + `primaryAxis` (`X`/`Y`/`Z`); вторичные оси автоматически равны друг другу по максимуму | Для `collisionVolumeType` ось задаётся последней буквой: `cylX`, `cylY`, `cylZ` |
| Бокс | `COLVOL_TYPE_BOX = 2` | `scales` (x/y/z) + `offsets` | AABB в локальных осях объекта |
| Сфера | `COLVOL_TYPE_SPHERE = 3` | радиус = половина максимальной оси; `FixTypeAndScale` делает оси равными | Тип по умолчанию; для задания радиуса `scales = {r,r,r}` (полная длина = 2r? нет: `fullAxisScales` — полная длина, `halfAxisScales = full/2`; для сферы `InitSphere(radius)` передаёт `ones * radius * 2`, т.е. `scales` = диаметр). На практике `InitDefault` берёт `model->radius` и вызывает `InitSphere(radius)` |

Важные свойства (`VERIFIED_SOURCE`):

- `volumeAxes[0]` — primary axis, `volumeAxes[1..2]` — вторичные; для primary X/Y/Z порядок вторичных фиксирован ([CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L117-L136)).
- `scales` и `offsets` хранятся как `fullAxisScales`/`axisOffsets`; `halfAxisScales = fullAxisScales * 0.5`; смещение применяется в системах координат объекта (`GetWorldSpacePos = midPos + objectSpace(offsets)`) ([CollisionVolume.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.h#L138-L159), [CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L232-L236)).
- `useContHitTest`: `true` — непрерывный тест отрезка (ray/segment), `false` — дискретный тест точки (`Collision`). Для определений через `SolidObjectDef` всегда ставится `CONT`; Lua может выбрать `tType` 0/1 ([CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L99-L142), [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3889-L3924)).
- `ignoreHits=true` — `CCollisionHandler::DetectHit` сразу возвращает `false` (кроме случая `defaultToPieceTree`, который проверяется раньше и игнорирует `ignoreHits`) ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L54-L73)).
- `defaultToPieceTree=true` — вместо общего объёма проверяются `collisionVolume` каждой видимой детали модели (`LocalModelPiece`), см. `IntersectPieceTree` ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L261-L331)).
- `defaultToFootPrint=true` — для дискретного теста проверяется блокировочная карта (`CollisionFootPrint`): клетка должна быть занята этим объектом в `GroundBlockingObjectMap`; если объект не `IsBlocking()` или находится в воздухе — попадания нет ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L118-L139)).
- Владелец объёма «в void» (`IsInVoid()`) не участвует в проверках `DetectHit`/`MouseHit` ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L54-L55), [CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L214-L215)).

## Флаги коллизий оружия

В `WeaponDef` есть битовая маска `collisionFlags` (`rts/Game/TraceRay.h`), собираемая из тегов `WeaponDef` ([WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L349-L357), [TraceRay.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.h#L16-L28)):

| Бит | Значение | Тег `WeaponDef` (по умолчанию) |
|---|---|---|
| `NOENEMIES` (1) | не сталкиваться с врагами | `collideEnemy` (true) |
| `NOFRIENDLIES` (2) | не сталкиваться с союзниками | `collideFriendly` (true) |
| `NOFEATURES` (4) | не сталкиваться с фичами | `collideFeature` (true) |
| `NONEUTRALS` (8) | не сталкиваться с нейтралами | `collideNeutral` (true) |
| `NOFIREBASES` (16) | игнорировать fire platform/transport | `collideFireBase` (false — по умолчанию сталкивается) |
| `NONONTARGETS` (32) | сталкиваться только с целью | `collideNonTarget` (true) |
| `NOGROUND` (64) | не сталкиваться с землёй/водой | `collideGround` (true) |
| `NOCLOAKED` (128) | не сталкиваться с заклакированными | `collideCloaked` (true) |

`NOUNITS = NOENEMIES | NOFRIENDLIES | NONEUTRALS`. Теги `avoid*` (`avoidFriendly` true, `avoidFeature` true, `avoidNeutral` false, `avoidGround` true, `avoidCloaked` false) формируют `avoidFlags` оружия при загрузке и используются в `TraceRay`/`TestCone` для проверки свободной линии огня ([WeaponLoader.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L188-L194), [WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L48-L61)).

## Состояния объектов, влияющие на коллизии

`CSolidObject` хранит два набора битов (`VERIFIED_SOURCE`, [SolidObject.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L63-L93)):

- `PhysicalState`: `ONGROUND`, `INWATER`, `UNDERWATER`, `UNDERGROUND`, `INAIR`, `INVOID`, `MOVING`, `FLYING`, `FALLING`, `SKIDDING`, `CRASHING`, `BLOCKING`.
- `CollidableState`: `CSTATE_BIT_SOLIDOBJECTS` (коллизии с другими объектами/блокировка), `CSTATE_BIT_PROJECTILES` (коллизии снарядов), `CSTATE_BIT_QUADMAPRAYS` (трассы/лучи).

`DetectHit` сам не проверяет эти биты — это делают вызывающие (`ProjectileHandler` проверяет `CSTATE_BIT_PROJECTILES`, `TraceRay` — `CSTATE_BIT_QUADMAPRAYS`, движение — `SOLIDOBJECTS`). `Spring.SetUnitBlocking`/`SetFeatureBlocking` позволяют менять соответствующие биты и `crushable`/`blockHeightChanges` ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L609-L655), [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3387-L3402)). `IsInVoid()` наступает при `SetVoidState` (объект за пределами/в void) и отключает все три бита ([SolidObject.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L167-L185)).

## Ограничения

- `UNSUPPORTED`: полноценной физики твёрдых тел (rigid bodies, вращательные импульсы, ragdoll, выпуклые меши произвольной формы) нет. Формы — только 4 примитива; mesh-коллизии только через per-piece объёмы (обычно сферы/боксы), задаваемые в модели/Lua.
- `UNSUPPORTED`: столкновения юнитов друг с другом — это не `CCollisionHandler`, а упрощённая 2D-логика `GroundMoveType` (SAT/окружности, pushing, crush) и `QuadField`. См. [movement/ground.md](../movement/ground.md).
- `PARTIAL`: подтабличный синтаксис `collisionVolume = { type = "...", ... }` в `SolidObjectDef` читает `type/axis` через `GetInt`, поэтому строковые значения в этой версии не работают как ожидается (см. [volumes.md](volumes.md)).
- `VERIFIED_SOURCE`: terrain-коллизии снарядов/трасс — только heightmap (`CGround::LineGroundCol`, `GetHeightReal`) и плоскость воды `y=0`; отдельных collision-мешей рельефа нет ([Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L10-L65)).
