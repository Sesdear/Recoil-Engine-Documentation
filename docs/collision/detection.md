# Обнаружение столкновений: `CCollisionHandler`, `TraceRay`, снаряды

Страница объясняет, как Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) проверяет попадания снарядов, лучей и мыши. Сначала — практическая работа с Lua-трассировкой и типичные ошибки, затем — подробности C++ (`DetectHit`, `CProjectileHandler`, `TraceRay`), скрытые в раскрывающихся блоках.

## Что это такое

Есть три близких, но разных механизма:

1. **`CCollisionHandler::DetectHit`** — геометрическая проверка пересечения отрезка/точки с `CollisionVolume` объекта (юнита, фичи, щита).
2. **`CProjectileHandler::CheckCollisions`** — покадровая проверка всех снарядов: получает кандидатов из `QuadField`, проверяет флаги оружия, юнитов, фичи, щиты и землю/воду, затем вызывает `Collision()`/`Explode()`.
3. **`TraceRay`** — мгновенная (hitscan) трассировка луча для лазеров, молний, проверки линии огня, наведения и GUI-выбора (`GuiTraceRay`).

## Зачем это нужно

- **Снаряды** должны взрываться о первого подходящего юнита/фичу, учитывать `collideFriendly`/`collideNeutral`/`collideFeature`, щиты и воду.
- **Hitscan-оружие** (`BeamLaser`, `LightningCannon`, `Rifle`) наносит урон мгновенно по результату `TraceRay`, а `HaveFreeLineOfFire` проверяет, не задевает ли выстрел союзников/рельеф.
- **Lua-скрипты** используют `Spring.TraceRayInDirection`/`TraceRayBetweenPositions` для поиска объектов на линии, а `TraceRayGroundInDirection`/`BetweenPositions` — для земли и воды.

## Практическая реализация: трассировка из Lua

### Шаг 1. Найдите объекты на линии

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

`TraceRayInDirection(pos, dir, maxLength, type)` и `TraceRayBetweenPositions(startXYZ, endXYZ, type)` возвращают **все** попадания (юниты и/или фичи) по лучу, отсортированные по дистанции, в виде таблицы `{hitLength, objectID, objectType}` (`objectType` — `"unit"` или `"feature"`). Параметр `type` обязателен: `"unit"`, `"feature"` или `"both"`; для `BetweenPositions` он передаётся 7-м аргументом. Луч не проверяет землю/воду и щиты; для юнитов учитываются LOS и `CSTATE_BIT_QUADMAPRAYS`, для фич — видимость. `TrajectoryCone`/`TestTrajectoryCone` в Lua не доступны напрямую.

`TraceRayGroundInDirection(posXYZ, dirXYZ, maxLength[, testWater=true])` и `TraceRayGroundBetweenPositions(startXYZ, endXYZ[, testWater=true])` используют `CGround::LineGroundWaterCol(pos, dir, maxLen, testWater, synced)` и возвращают `rayLength, x, y, z` либо ничего, если попадания нет (`-1`). У `BetweenPositions` нет параметра `maxLength` и значения по умолчанию.

### Шаг 2. Проверьте результат в игре

1. Запустите локальную игру, создайте юнит на пути луча (`/give ...`). Убедитесь, что юнит виден вашей команде (LOS), иначе `TraceRayInDirection` его не вернёт.
2. Вызовите пример выше из Lua-консоли/отладочного виджета. В выводе должны появиться дистанция, ID и тип объекта.
3. Для проверки рельефа направьте луч вниз (`dir = {0,-1,0}`): `len` должен быть положительным, а координаты `x,y,z` — лежать на поверхности. На воде `testWater=true` даёт пересечение с плоскостью `y=0`.

Статус примера — `PARTIAL` (иллюстрация API, не запускался в движке в рамках документации).

## `CCollisionHandler::DetectHit` (кратко)

`DetectHit(o, m, p0, p1, cq = nullptr, forceTrace = false)` (или перегрузка с явным `CollisionVolume* v`) проверяет пересечение отрезка `p0..p1` (или точки `p0`) с объёмом объекта `o` в его матрице трансформации `m`.

Порядок решений (`VERIFIED_SOURCE`):

1. Если `o->IsInVoid()` → `false`.
2. Если `v->DefaultToPieceTree()` → `IntersectPieceTree` (bounding box модели, затем `collisionVolume` каждой видимой детали; ближайшее попадание; `cq->SetHitPiece`).
3. Если `v->IgnoreHits()` → `false`.
4. Если `forceTrace || v->UseContHitTest()` → `Intersect` (непрерывный тест отрезка).
5. Иначе → `Collision` (дискретный тест точки `p0`).

**Дискретный тест** проверяет только точку `p0`: сначала early-out по сфере `boundingRadius`, затем `defaultToFootPrint` (клетка `GroundBlockingObjectMap`) или локальные координаты и форму (sphere/ellipsoid/cylinder/box). **Непрерывный тест** переводит отрезок в локальные координаты, делает early-out по AABB `[-halfScales, +halfScales]` и решает уравнение для эллипсоида/сферы, цилиндра (боковая поверхность + торцы) или slab-тест для бокса; если `p0` уже внутри — возвращает `true` с `CQ_POINT_IN_VOL`. `MouseHit` использует только `Intersect`, без ветки DISC, с учётом `DefaultToPieceTree` и `IgnoreHits`. `PrintStats` выводит счётчики дискретных/непрерывных тестов.

Полные формулы и разбор `CollisionQuery`/`GetHitPosDist` — в разделе [«Технические подробности»](#технические-подробности).

## Столкновения снарядов и `TraceRay` (кратко)

`CProjectileHandler::CheckCollisions()` выполняется в порядке: `CheckUnitFeatureCollisions(true)` (synced), `CheckUnitFeatureCollisions(false)` (unsynced), `CheckGroundCollisions(true)`, `CheckGroundCollisions(false)`. Для каждого снаряда с `checkCol && !deleteMe` в synced-проходе:

1. `quadField.GetUnitsAndFeaturesColVol(p->pos, p->speed.w + p->radius, units, features, &repulsers)`.
2. `CheckShieldCollisions(p, repulsers)` — только для weapon-снарядов; `CPlasmaRepulser::CanIntercept(interceptType, projAllyTeam)` проверяет `shieldInterceptType & interceptType`, `smartShield` и активность; `IncomingProjectile(wpro, hitPos)` решает, поглощён/отражён ли снаряд.
3. `CheckUnitCollisions(p, units)` — пропуск при `!CSTATE_BIT_PROJECTILES`, проверка флагов (`collisionFlags * p->weapon`), `DetectHit`, вызов `p->Collision(unit)` — при попадании цикл `break` после первого юнита.
4. `CheckFeatureCollisions(p, features)` — аналогично с `NOFEATURES` и `CSTATE_BIT_PROJECTILES`.
5. `CheckGroundCollisions(p)` — при `NOGROUND` пропуск; `gy = CGround::GetHeightReal(x,z)`, `belowGround = pos.y < gy`, `insideWater = pos.y <= 0`; при попадании позиция ставится на пересечение с ground-треугольником (`LineGroundCol`) или на `gy`, затем `p->Collision()`.

> `VERIFIED_SOURCE`: `CheckUnitCollisions` прекращает проверку после первого юнита из списка квадов; порядок юнитов в квадах не гарантирует выбор ближайшего при нескольких пересечениях в одном кадре (в отличие от `TraceRay`, который сравнивает расстояния).

`TraceRay::TraceRay(pos, dir, traceLength, traceFlags, owner/allyTeam, hitUnit, hitFeature, hitColQuery)`:

- Флаги трактуются как «не сканировать»: `NOENEMIES`, `NOFRIENDLIES`, `NOFEATURES`, `NONEUTRALS`, `NOGROUND`, `NOCLOAKED`.
- Нулевое направление → `-1`.
- `quadField.GetQuadsOnRay(pos, dir, traceLength)` — broad-phase по квадам.
- Для фич (если не `NOFEATURES`) и юнитов проверяется `CSTATE_BIT_QUADMAPRAYS`; для юнитов — фильтр `owner`, `allyteam`/нейтрал/заклакированность; используется `DetectHit(..., forceTrace=true)`; берётся ближайшее попадание, `traceLength` уменьшается.
- **Юниты имеют приоритет над фичами**: если попал юнит, `hitFeature = nullptr`.
- Земля (если не `NOGROUND`): `CGround::LineGroundCol(pos, pos + dir*traceLength)`; если `groundLength >= 0 && groundLength < traceLength`, длина обрезается, `hitUnit/hitFeature` сбрасываются; `groundLength == 0` (старт под землёй/на поверхности внутрь) блокирует луч.
- Возвращает итоговую длину (исходную, если попаданий нет). Щиты в `TraceRay` не входят — отдельно `TraceRayShields` собирает ближайшие пересечения с `CPlasmaRepulser` (сфера щита) и сортирует по расстоянию.
- `GuiTraceRay` (мышь/экран) использует `selectionVolume`, `noSelect`, LOS/радар/туман, иконки-сферы `iconRadius`, воду (`ignoreWater`), `selectThroughGround`; даёт приоритет юнитам внутри фабрики над самой фабрикой.
- `TestCone` и `TestTrajectoryCone` используются оружием для `HaveFreeLineOfFire`; `TestTrajectoryCone` может давать false negatives (комментарий в коде). `NOFIREBASES`/`NONONTARGETS` в `TraceRay` не участвуют (только в `CheckProjectileCollisionFlags`).

## Пример кода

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

## Типичные ошибки и ограничения

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Быстрый снаряд «протуннелировал» цель | `DetectHit` с `UseContHitTest() == false` проверяет **только точку `p0`**; для надёжных попаданий нужен непрерывный тест (`tType=1`/`forceTrace=true`, по умолчанию включён для объёмов из `UnitDef`/`FeatureDef`) | Проверьте `GetUnitCollisionVolumeData` (`testType`), при необходимости задайте `tType = 1` через `SetUnitCollisionVolumeData` |
| Снаряд попадает «в воздух»/пролетает сквозь | Объём — сфера/бокс, не совпадающий с формой модели; per-piece объёмы точнее, но дороже | Подберите `collisionVolumeType/Scales/Offsets` или включите `usePieceCollisionVolumes` |
| `TraceRay` не видит воду/щиты | `TraceRay` не тестирует воду отдельно от земли: `LineGroundCol` только terrain; вода проверяется в `CheckGroundCollisions` для снарядов и в `GuiTraceRay`/`TraceRayGround*`; щиты — отдельно `TraceRayShields` | Для земли/воды используйте `TraceRayGround*`; для щитов — логику щита/`TraceRayInDirection` не подходит |
| Lua `TraceRayInDirection` не возвращает юнита | Нужны LOS и `CSTATE_BIT_QUADMAPRAYS`; скрытые/невидимые объекты не попадают | Проверьте видимость; при необходимости используйте `TraceRayGround*` или запросы областей |
| `NOFIREBASES`/`NONONTARGETS` не действуют в `TraceRay` | Они «ignored by raytraces», применяются только в `CheckProjectileCollisionFlags` | Не рассчитывайте на них для hitscan; для снарядов они работают |
| В одном кадре при нескольких юнитах взрывается «не тот» | `CheckUnitCollisions` берёт первого из списка квадов и делает `break` | Учитывайте порядок; для точного выбора ближайшего используйте `TraceRay` или Lua-проверки |
| `GetUnitCollisionVolumeData`/`TraceRayInDirection` возвращают пусто из-за контекста | Разные функции доступны в разных контекстах (`LuaSyncedRead`/`LuaSyncedCtrl`) | Сверьтесь с `docs/lua-api/` и вызывайте из подходящего Lua-контекста |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **`CCollisionHandler::DetectHit`:** сигнатура принимает `CSolidObject* o`, матрицу `m`, точки `p0`/`p1`, опциональный `CollisionQuery* cq`, `forceTrace`. Сначала проверяется `IsInVoid()`, затем `DefaultToPieceTree()` → `IntersectPieceTree` (общий bounding box `localModel.GetBoundingVolume()`, затем видимые `LocalModelPiece::GetCollisionVolume()`, ближайшее попадание, `cq->SetHitPiece`), затем `IgnoreHits()`, затем `forceTrace || UseContHitTest()` → `Intersect`, иначе `Collision`.

    **Дискретный `Collision`:** early-out по сфере (`GetWorldSpacePos` и `boundingRadius`); при `defaultToFootPrint` — `CollisionFootPrint`/`ObjectInCell` (объект должен быть `IsBlocking()` и не в воздухе); иначе точка переводится в локальное пространство объёма через `InvertAffine` с учётом `relMidPos` и `offsets` и проверяются формы: sphere `|p|² <= h.x²`; ellipsoid `(x/hx)² + (y/hy)² + (z/hz)² <= 1`; cylinder — проекция вдоль `primaryAxis < h[axis]` и сумма квадратов двух других координат `<= 1`; box — `|x|<hx && |y|<hy && |z|<hz`. При попадании `CollisionQuery` получает `b0 = CQ_POINT_IN_VOL`, `t0 = 0`, `p0 = p`.

    **Непрерывный `Intersect`:** луч/отрезок переводится в локальные координаты, early-out по AABB; ellipsoid/sphere — перевод в единичную сферу (`p * HIScales`) и квадратное уравнение; cylinder — квадратное уравнение боковой поверхности + проверка торцов; box — slab-тест по трём осям. Если `p0` уже внутри — `InsideHit()`/`CQ_POINT_IN_VOL`; иначе заполняются ingress/egress точки `p0/p1`, `t0/t1`, флаги `b0/b1` (`CQ_POINT_ON_RAY`), `SwapParams()` и `Transform(m)`. `CollisionQuery::GetHitPosDist(pos, dir)` возвращает проекцию расстояния вдоль луча; для inside-hit — `0`.

    **Флаги снаряда (`CheckProjectileCollisionFlags`):** `collisionFlags * p->weapon`; `NONONTARGETS` → только цель `GetTargetObject() == u`; `NOCLOAKED`/`NONEUTRALS`; `NOFIREBASES` (транспорт-платформа владельца); `NOFRIENDLIES`/`NOENEMIES` по `teamHandler.AlliedAllyTeams`; свой владелец всегда игнорируется.

    **Щиты (`CPlasmaRepulser`):** только для `p->weapon`; ранний выход при `interceptedByShieldType == 0`; `CanIntercept` проверяет `shieldInterceptType & interceptType`, `smartShield` (не блокирует союзников) и активность; из-за движения щита начало отрезка сдвигается назад (`rppos0 = ppos0 + (ppos0 - ppos1) * GetDeltaDist()`); если `cq.InsideHit() && repulser->IgnoreInteriorHit(wpro)` — попадание игнорируется (для `exteriorShield`); иначе `IncomingProjectile(wpro, hitPos)`.

    **Земля/вода:** при `NOGROUND` или запланированном bounce — пропуск; `gy = CGround::GetHeightReal(x,z)`, `belowGround = pos.y < gy`, `insideWater = pos.y <= CGround::GetWaterLevel(x,z)` (=0); если ни `belowGround`, ни (`insideWater && !ignoreWater`) — пропуск; при `belowGround` позиция выставляется на пересечение с ground-треугольником (`LineGroundCol` от `preFrameTra` до `pos`) или на `gy`, затем `p->Collision()`.

    **`TraceRay`:** `TraceRay(pos, dir, traceLength, traceFlags, owner/allyTeam, hitUnit, hitFeature, hitColQuery)`; нулевое направление → `-1`; `GetQuadsOnRay`; проверка `CSTATE_BIT_QUADMAPRAYS`; для фич и юнитов `DetectHit(..., forceTrace=true)`; юниты приоритетнее фич (`hitFeature = nullptr`); земля `LineGroundCol`; `TraceRayShields` отдельно. `GuiTraceRay` использует `selectionVolume`, `noSelect`, LOS/радар/туман, `iconRadius`, `ignoreWater`, `selectThroughGround`. `TestCone`/`TestTrajectoryCone` — проверка свободной линии огня; в `TestTrajectoryCone` возможны false negatives.

    **Использование в оружии:** `CBeamLaser`, `CLightningCannon`, `CRifle` вызывают `TraceRay` в `Fire`; `CWeapon::HaveFreeLineOfFire` — комбинацию `TraceRay`/`TestCone`; `Cannon` — `TestTrajectoryCone`/`TrajectoryGroundCol`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [CollisionHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.h#L16-L163), [CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L19-L802) — `DetectHit`, `Collision`, `Intersect`, `MouseHit`, `IntersectPieceTree`.
    - [ProjectileHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L391-L657) — проверка столкновений снарядов.
    - [PlasmaRepulser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/PlasmaRepulser.cpp#L122-L151) — перехват щитом.
    - [TraceRay.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.h#L16-L28), [TraceRay.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L86-L661) — `TraceRay`, `TraceRayShields`, `GuiTraceRay`, `TestCone`.
    - [BeamLaser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BeamLaser.cpp#L319-L362), [Weapon.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1135-L1175), [Cannon.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L60-L108) — применение в оружии.
    - [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9310-L9518) — `TraceRayInDirection`, `TraceRayBetweenPositions`, `TraceRayGround*`.
    - [WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L349-L357) — `collisionFlags`.

    Статус: логика и ограничения — `VERIFIED_SOURCE`; Lua-пример — `PARTIAL` (иллюстрация API, не запускался).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Game/TraceRay.cpp#L193-L331`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L193-L331)
    - [`rts/Game/TraceRay.cpp#L315-L327`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L315-L327)
    - [`rts/Game/TraceRay.cpp#L334-L370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L334-L370)
    - [`rts/Game/TraceRay.cpp#L373-L526`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L373-L526)
    - [`rts/Game/TraceRay.cpp#L529-L661`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L529-L661)
    - [`rts/Game/TraceRay.cpp#L86-L183`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L86-L183)
    - [`rts/Game/TraceRay.h#L18-L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.h#L18-L25)
    - [`rts/Lua/LuaSyncedRead.cpp#L9310-L9317`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9310-L9317)
    - [`rts/Lua/LuaSyncedRead.cpp#L9310-L9443`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9310-L9443)
    - [`rts/Lua/LuaSyncedRead.cpp#L9330-L9365`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9330-L9365)
    - [`rts/Lua/LuaSyncedRead.cpp#L9420-L9442`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9420-L9442)
    - [`rts/Lua/LuaSyncedRead.cpp#L9445-L9518`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9445-L9518)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L108-L112`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L108-L112)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L142-L199`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L142-L199)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L19-L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L19-L22)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L202-L225`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L202-L225)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L26-L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L26-L74)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L274-L308`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L274-L308)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L356-L406`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L356-L406)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L400-L404`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L400-L404)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L408-L503`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L408-L503)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L505-L691`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L505-L691)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L66-L71`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L66-L71)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L693-L802`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L693-L802)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L88-L106`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L88-L106)
    - [`rts/Sim/Misc/CollisionHandler.h#L16-L87`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.h#L16-L87)
    - [`rts/Sim/Misc/CollisionHandler.h#L36-L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.h#L36-L39)
    - [`rts/Sim/Misc/CollisionHandler.h#L61-L67`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.h#L61-L67)
    - [`rts/Sim/Misc/CollisionHandler.h#L89-L163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.h#L89-L163)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L391-L646`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L391-L646)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L400-L417`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L400-L417)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L446-L472`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L446-L472)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L515-L567`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L515-L567)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L595-L646`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L595-L646)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L624-L645`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L624-L645)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L648-L657`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L648-L657)

## Связанные материалы

- [collision/index.md](index.md) — обзор коллизий, форм и флагов оружия.
- [volumes.md](volumes.md) — `collisionVolume`, `selectionVolume`, объёмы деталей и щитов.
- [spatial-queries.md](spatial-queries.md) — `CQuadField` и запросы областей.
- [physics/projectile-ballistics.md](../physics/projectile-ballistics.md) — баллистика и взрывы снарядов.
- [maps/terrain-deformation.md](../maps/terrain-deformation.md#взрывы-и-кратеры) — кратеры от взрывов.
- [weapons/interceptors-and-shields.md](../weapons/interceptors-and-shields.md) — щиты и перехват.

## Следующий шаг

[Пространственные запросы и `CQuadField` →](spatial-queries.md)
