# Пространственные запросы: `CQuadField` и Lua API

Источники: `rts/Sim/Misc/QuadField.h/.cpp`, `rts/Lua/LuaSyncedRead.cpp`, `LuaUnsyncedRead.cpp`, `LuaUtils.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## `CQuadField`: устройство индекса

- Мир делится на квады размером `quadFieldQuadSizeInElmos` (modrule, по умолчанию **128** эльмов; требуется степень двойки и делимость размеров карты; clamp `[8,1024]`) ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L143-L145), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L407-L423), [QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L74-L89)). `CQuadField::BASE_QUAD_SIZE = 128`.
- `Quad` хранит `units` (все юниты), `teamUnits[allyTeam]` (для быстрых запросов по альянсам), `features`, `projectiles`, `repulsers` ([QuadField.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L180-L218)).
- `QuadFieldQuery` — RAII-обёртка с указателями на временные векторы (`units`, `features`, `projectiles`, `solids`, `quads`), которые возвращаются в пул в деструкторе; `threadOwner` — индекс потока ([QuadField.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L277-L292)).
- Дополнительно `allyTeamCellUnits` — счётчики юнитов по ячейкам 4×4 квада и альянсам для `MayHaveEnemyUnits` (грубая проверка «есть ли враги рядом» для ИИ/поиска целей) ([QuadField.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L149-L154), [QuadField.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L248-L255)).

### Функции C++

| Функция | Что делает | Источник |
|---|---|---|
| `GetQuads(pos, radius)`, `GetQuadsRectangle(mins,maxs)` | Собирает индексы квадов, пересекающих область (XZ; Y не учитывается) | `VERIFIED_SOURCE` [QuadField.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L89-L92) |
| `GetQuadsOnRay(start,dir,length)`, `GetQuadsOnWideRay(...)` | Квады вдоль луча (расширенный — для радара/ширины) | `VERIFIED_SOURCE` [QuadField.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L91-L92) |
| `GetUnits(pos,radius)` | Все юниты в квадах без точной проверки расстояния (точка `u->pos`; используется как broad-phase) | `VERIFIED_SOURCE` [QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L703-L724) |
| `GetUnitsExact(pos,radius,spherical)` | Точная проверка `dist(pos, pos_u) < radius + u->radius`; `spherical=true` — 3D, `false` — 2D (цилиндр) | `VERIFIED_SOURCE` [QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L726-L757) |
| `GetUnitsExact(mins,maxs)` | Прямоугольник XZ, бесконечный по Y; проверяет `unit->pos.x/z` | `VERIFIED_SOURCE` [QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L759-L788) |
| `GetFeaturesExact(...)` | Аналогично для фич (радиус + `f->radius`) | `VERIFIED_SOURCE` [QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L791-L852) |
| `GetProjectilesExact(pos,radius)` / `(mins,maxs)` | Синхронизированные снаряды по `p->pos` и `p->radius` | `VERIFIED_SOURCE` [QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L856-L907) |
| `GetSolidsExact(pos,radius,physicalStateBits,collisionStateBits)` | Юниты+фичи с фильтром битов физсостояния/коллизий; `radius + o->radius` | `VERIFIED_SOURCE` [QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L911-L962) |
| `NoSolidsExact(...)` | Ранний `false` при любом подходящем solid в радиусе | `VERIFIED_SOURCE` [QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L965-L1011) |
| `GetUnitsAndFeaturesColVol(pos,radius,units,features,repulsers)` | Оптимизировано для снарядов: использует `collisionVolume.GetBoundingRadius()` и `GetWorldSpacePos`; возвращает репульсоры по `weaponMuzzlePos` | `VERIFIED_SOURCE` [QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L1015-L1081) |

`CQuadField` не является универсальным пространственным индексом для произвольных форм: это равномерная сетка XZ; она не учитывает Y в разбиении, поэтому высокие/низкие объекты в одной колонке попадают в одни квады, а точная фильтрация по Y/объёму выполняется в вызывающем коде.

## Lua API запросов области

Все функции `Spring.Get*In*` находятся в `LuaSyncedRead`, кроме `Get*InScreenRectangle` (unsynced, требуют камеры и видимости). Общий паттерн: `allegiance` — необязательный последний аргумент (`AllUnits=-1`, `MyUnits=-2`, `AllyUnits=-3`, `EnemyUnits=-4`, либо teamID >= 0); для не-fullread Lua ошибки позиции юнитов добавляются к границам запроса (`ApplyPlanarTeamError`) ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2986-L3157)).

| Функция Lua | Параметры | Реализация / фильтр | Статус |
|---|---|---|---|
| `Spring.GetUnitsInRectangle(xmin, zmin, xmax, zmax[, allegiance])` | XZ-прямоугольник | `GetUnitsExact(mins,maxs)` (XZ, любая высота), затем фильтр по `unit->pos.x/z` и видимости/team | `VERIFIED_SOURCE` [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2988-L3029) |
| `Spring.GetUnitsInBox(xmin, ymin, zmin, xmax, ymax, zmax[, allegiance])` | AABB | Broad-phase `GetUnitsExact` по XZ-проекции, затем точная проверка `AABB.Contains(unit->pos)` (учитывает Y) | `VERIFIED_SOURCE` [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3034-L3075) |
| `Spring.GetUnitsInCylinder(x, z, radius[, allegiance])` | вертикальный цилиндр | Broad-phase квадрат `x±r,z±r`, фильтр `SqDistance2D <= r²` (по `unit->pos`) | `VERIFIED_SOURCE` [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3079-L3115) |
| `Spring.GetUnitsInSphere(x, y, z, radius[, allegiance])` | сфера | Broad-phase XZ-квадрат (Y не ограничивается в broad-phase), фильтр `pos.SqDistance(center) <= r²` | `VERIFIED_SOURCE` [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3120-L3157) |
| `Spring.GetUnitsInPlanes(planes[, allegiance])` | массив плоскостей `{nx,ny,nz,d}` | **Не использует QuadField**: проходит по спискам команд (`unitHandler.GetUnitsByTeam`), для каждой плоскости `nx*x+ny*y+nz*z+d - unit.radius <= 0` (нормали смотрят в разрешённое полупространство) | `VERIFIED_SOURCE` [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3160-L3255) |
| `Spring.GetFeaturesInRectangle(xmin, zmin, xmax, zmax)` | XZ-прямоугольник | `GetFeaturesExact` (XZ) + фильтр видимости фич | `VERIFIED_SOURCE` [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3467-L3488) |
| `Spring.GetFeaturesInSphere(x, y, z, radius)` | сфера | `GetFeaturesExact(pos, rad, spherical=true)` (учитывает радиус фичи) | `VERIFIED_SOURCE` [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3493-L3513) |
| `Spring.GetFeaturesInCylinder(x, z, radius[, allegiance])` | цилиндр | `GetFeaturesExact(pos, rad, spherical=false)`; аргумент allegiance в сигнатуре объявлен, но в реализации не используется | `PARTIAL` (неиспользуемый параметр) [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3517-L3537) |
| `Spring.GetProjectilesInSphere(x, y, z, radius[, excludeWeaponProjectiles[, excludePieceProjectiles]])` | сфера | `GetProjectilesExact(pos, radius)` + фильтр synced/видимости/типов | `VERIFIED_SOURCE` [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3632-L3653) |
| `Spring.GetUnitsInScreenRectangle(left, top, right, bottom[, allegiance])` | экранные пиксели | `readMap->GridVisibility` (видимые для камеры юниты) + проекция `camera->CalcViewPortCoordinates(unit->drawPos)` в прямоугольник и `z ∈ [0,1]`; unsynced | `VERIFIED_SOURCE` [LuaUnsyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2594-L2675) |
| `Spring.GetFeaturesInScreenRectangle(left, top, right, bottom)` | экранные пиксели | Аналогично для видимых фич; unsynced | `VERIFIED_SOURCE` [LuaUnsyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2679-L2728) |
| `Spring.GetUnitSeparation(unitID1, unitID2[, flat[, subtractRadii]])` | дистанция между `midPos` | 3D или 2D (`flat=true`) расстояние; для не-союзных используется error-позиция; при `subtractRadii` вычитаются `radius` обоих (не меньше 0) | `VERIFIED_SOURCE` [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5983-L6021) |
| `Spring.GetGroundBlocked(x,z[,x2,z2])` | блокировочная карта | Возвращает `"feature"`/`"unit"` и ID первого заблокированного объекта в области (с учётом видимости) | `VERIFIED_SOURCE` [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8020-L8068) |

Примечания (`VERIFIED_SOURCE` по коду):

- В запросах по сфере/цилиндру Lua фильтрация идёт по **центру** юнита (`unit->pos`), без учёта `unit->radius`; в отличие от C++ `CQuadField::GetUnitsExact(pos,radius,spherical)`, который проверяет `radius + u->radius` ([QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L743-L752), [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3098-L3100)).
- `GetUnitsInBox` вызывает broad-phase с `mins/maxs` по XZ, поэтому заметно быстрее, но точная проверка AABB использует `unit->pos` ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3053-L3068)).
- В Lua нет `GetFeaturesInBox`, `GetFeaturesInPlanes`, `GetUnitsInCylinder` с диапазоном Y; при необходимости комбинируйте `GetUnitsInBox`/`GetUnitsInPlanes` с Lua-фильтром по `GetUnitPosition`.
- `GetUnitsInRectangle` и `GetFeaturesInRectangle` фильтруют по `pos.x/z`, поэтому объекты на любой высоте попадают в результат.
- `QuadField` обновляется для юнитов/фич/снарядов/репульсоров через `MovedUnit`, `MovedFeature` и т.д.; позиции юнитов в квадах обновляются с частотой `unitQuadPositionUpdateRate` (modrule, по умолчанию 3 кадра) в `UnitHandler` ([QuadField.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L156-L170), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L235-L236), [UnitHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L397)). Отсюда возможна задержка пространственных запросов относительно фактической позиции движущегося юнита (`PARTIAL` по актуальности).

## Пример

```lua
-- Юниты и фичи в радиусе 500 эльмов вокруг (1000, 1000), только свои
local myUnits = Spring.GetUnitsInCylinder(1000, 1000, 500, Spring.GetMyTeamID())
local feats = Spring.GetFeaturesInSphere(1000, 100, 1000, 500)
for _, fid in ipairs(feats) do
    local x, y, z = Spring.GetFeaturePosition(fid)
    Spring.Echo("feature", fid, x, y, z)
end

-- Проверить, есть ли враги в сфере (allegiance = -4, EnemyUnits)
local enemies = Spring.GetUnitsInSphere(1000, 100, 1000, 500, -4)
```

Статус примера `PARTIAL` (иллюстрация API, не запускался).

## Ограничения

- `QuadField` — равномерная XZ-сетка, а не иерархический BVH; на карте с огромным числом юнитов в одном квадрате запросы становятся дорогими (`PARTIAL` — архитектурное следствие, подтверждено `Quad`-векторами).
- `GetUnitsIn*` в Lua не учитывают радиусы юнитов (кроме `GetUnitsInBox`? нет, box тоже только центр), поэтому для точной проверки столкновений используйте коллизии/`TraceRay` или вручную добавляйте `unit->radius` в Lua.
- `GetUnitsInPlanes` не индексируется и перебирает все команды — дорого на больших армиях ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3242-L3253)).
- `GetFeaturesInCylinder` в реализации игнорирует `allegiance`/фильтр по команде (фичи не принадлежат командам; параметр остаётся для совместимости) ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3518-L3535)).
