# Пространственные запросы: `CQuadField` и Lua API

Страница объясняет, как Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) быстро находит юнитов, фичи и снаряды в области карты. Сначала — практические Lua-запросы и их ограничения, затем — устройство `CQuadField` и полные таблицы функций.

## Что это такое

**`CQuadField`** — равномерный пространственный индекс (сетка квадов) по осям XZ. Мир делится на квадраты размером `quadFieldQuadSizeInElmos` (modrule, по умолчанию **128** эльмов), и каждый квад хранит списки юнитов, фич, снарядов и щитов. Запросы вроде «все юниты в радиусе 500» сначала берут несколько квадов, а затем фильтруют кандидатов.

`CQuadField` не является иерархическим BVH и не учитывает Y при разбиении: высокие и низкие объекты в одной колонке попадают в одни квады, а точная фильтрация по высоте/объёму выполняется в вызывающем коде.

## Зачем это нужно

Без индекса каждый снаряд каждый кадр перебирал бы все 32 000 юнитов. `CQuadField` позволяет:

- проверять столкновения снарядов только с объектами рядом (`GetUnitsAndFeaturesColVol`);
- строить путь и steering по ближайшим юнитам/препятствиям (`GetSolidsExact`, `GetUnitsExact`);
- отвечать на Lua-запросы `Spring.GetUnitsInSphere`/`GetUnitsInCylinder`/`GetFeaturesInSphere` и т.д.;
- проверять `MayHaveEnemyUnits` для ИИ по счётчикам юнитов в ячейках 4×4 квада.

## Практическая реализация

### Пример запроса из Lua

```lua
-- Юниты в цилиндре вокруг (1000, 1000), только свои
local myUnits = Spring.GetUnitsInCylinder(1000, 1000, 500, Spring.GetMyTeamID())

-- Фичи в сфере вокруг (1000, 100, 1000)
local feats = Spring.GetFeaturesInSphere(1000, 100, 1000, 500)
for _, fid in ipairs(feats) do
    local x, y, z = Spring.GetFeaturePosition(fid)
    Spring.Echo("feature", fid, x, y, z)
end

-- Враги в сфере (allegiance = -4, EnemyUnits)
local enemies = Spring.GetUnitsInSphere(1000, 100, 1000, 500, -4)
Spring.Echo("enemies:", #enemies)
```

Статус примера `PARTIAL` (иллюстрация API, не запускался в движке в рамках документации).

### Как проверить

1. Запустите локальную игру, создайте несколько юнитов в разных местах (`/give ...`) и фичу.
2. Вызовите пример из Lua-консоли/отладочного виджета. Число юнитов/фич должно соответствовать ожидаемому; `allegiance = Spring.GetMyTeamID()` вернёт только свои команды, `-4` — врагов.
3. Для проверки задержки обновления сдвиньте юнит и сразу запросите область: позиции в `QuadField` обновляются с частотой `unitQuadPositionUpdateRate` (по умолчанию 3 кадра), поэтому возможна кратковременная задержка (`PARTIAL` по актуальности).

### Общий паттерн Lua API

Все функции `Spring.Get*In*` находятся в `LuaSyncedRead`, кроме `Get*InScreenRectangle` (unsynced, требуют камеры и видимости). Общий паттерн: `allegiance` — необязательный последний аргумент (`AllUnits = -1`, `MyUnits = -2`, `AllyUnits = -3`, `EnemyUnits = -4`, либо `teamID >= 0`); для не-fullread Lua ошибки позиции юнитов добавляются к границам запроса (`ApplyPlanarTeamError`).

| Функция Lua | Параметры | Реализация / фильтр | Статус |
|---|---|---|---|
| `Spring.GetUnitsInRectangle(xmin, zmin, xmax, zmax[, allegiance])` | XZ-прямоугольник | `GetUnitsExact(mins,maxs)` (XZ, любая высота), затем фильтр по `unit->pos.x/z` и видимости/team | `VERIFIED_SOURCE` |
| `Spring.GetUnitsInBox(xmin, ymin, zmin, xmax, ymax, zmax[, allegiance])` | AABB | Broad-phase `GetUnitsExact` по XZ-проекции, затем точная проверка `AABB.Contains(unit->pos)` (учитывает Y) | `VERIFIED_SOURCE` |
| `Spring.GetUnitsInCylinder(x, z, radius[, allegiance])` | вертикальный цилиндр | Broad-phase квадрат `x±r, z±r`, фильтр `SqDistance2D <= r²` (по `unit->pos`) | `VERIFIED_SOURCE` |
| `Spring.GetUnitsInSphere(x, y, z, radius[, allegiance])` | сфера | Broad-phase XZ-квадрат (Y не ограничивается), фильтр `pos.SqDistance(center) <= r²` | `VERIFIED_SOURCE` |
| `Spring.GetUnitsInPlanes(planes[, allegiance])` | массив плоскостей `{nx,ny,nz,d}` | **Не использует QuadField**: перебор юнитов по командам, для каждой плоскости `nx*x+ny*y+nz*z+d - unit.radius <= 0` | `VERIFIED_SOURCE` |
| `Spring.GetFeaturesInRectangle(xmin, zmin, xmax, zmax)` | XZ-прямоугольник | `GetFeaturesExact` (XZ) + фильтр видимости фич | `VERIFIED_SOURCE` |
| `Spring.GetFeaturesInSphere(x, y, z, radius)` | сфера | `GetFeaturesExact(pos, rad, spherical=true)` (учитывает радиус фичи) | `VERIFIED_SOURCE` |
| `Spring.GetFeaturesInCylinder(x, z, radius[, allegiance])` | цилиндр | `GetFeaturesExact(pos, rad, spherical=false)`; `allegiance` объявлен, но не используется | `PARTIAL` (неиспользуемый параметр) |
| `Spring.GetProjectilesInSphere(x, y, z, radius[, excludeWeaponProjectiles[, excludePieceProjectiles]])` | сфера | `GetProjectilesExact(pos, radius)` + фильтр synced/видимости/типов | `VERIFIED_SOURCE` |
| `Spring.GetUnitsInScreenRectangle(left, top, right, bottom[, allegiance])` | экранные пиксели | `readMap->GridVisibility` + проекция `camera->CalcViewPortCoordinates(unit->drawPos)` в прямоугольник и `z ∈ [0,1]`; unsynced | `VERIFIED_SOURCE` |
| `Spring.GetFeaturesInScreenRectangle(left, top, right, bottom)` | экранные пиксели | Аналогично для видимых фич; unsynced | `VERIFIED_SOURCE` |
| `Spring.GetUnitSeparation(unitID1, unitID2[, flat[, subtractRadii]])` | дистанция между `midPos` | 3D или 2D (`flat=true`); для не-союзных используется error-позиция; при `subtractRadii` вычитаются `radius` обоих (не меньше 0) | `VERIFIED_SOURCE` |
| `Spring.GetGroundBlocked(x, z[, x2, z2])` | блокировочная карта | `"feature"`/`"unit"` и ID первого заблокированного объекта в области (с учётом видимости) | `VERIFIED_SOURCE` |

### Важные нюансы Lua-запросов

- В запросах по сфере/цилиндру Lua фильтрация идёт по **центру** юнита (`unit->pos`), без учёта `unit->radius`; в отличие от C++ `CQuadField::GetUnitsExact(pos, radius, spherical)`, который проверяет `radius + u->radius`.
- `GetUnitsInBox` вызывает broad-phase с `mins/maxs` по XZ, затем точную проверку AABB по `unit->pos`.
- В Lua нет `GetFeaturesInBox`, `GetFeaturesInPlanes`, `GetUnitsInCylinder` с диапазоном Y; комбинируйте `GetUnitsInBox`/`GetUnitsInPlanes` с Lua-фильтром по `GetUnitPosition`.
- `GetUnitsInRectangle` и `GetFeaturesInRectangle` фильтруют по `pos.x/z`, поэтому объекты на любой высоте попадают в результат.
- `QuadField` обновляется для юнитов/фич/снарядов/репульсоров через `MovedUnit`, `MovedFeature` и т.д.; позиции юнитов обновляются с частотой `unitQuadPositionUpdateRate` (modrule, по умолчанию 3 кадра) в `UnitHandler`.

## Пример кода

```lua
-- Все юниты и фичи в радиусе 500 эльмов вокруг (1000, 1000), только свои
local myUnits = Spring.GetUnitsInCylinder(1000, 1000, 500, Spring.GetMyTeamID())
local feats = Spring.GetFeaturesInSphere(1000, 100, 1000, 500)
for _, fid in ipairs(feats) do
    local x, y, z = Spring.GetFeaturePosition(fid)
    Spring.Echo("feature", fid, x, y, z)
end

-- Проверить, есть ли враги в сфере (allegiance = -4, EnemyUnits)
local enemies = Spring.GetUnitsInSphere(1000, 100, 1000, 500, -4)
```

## Описание параметров

| Параметр | Где | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|---|
| `quadFieldQuadSizeInElmos` | modrule `system` | int | `128` | Размер квада в эльмах; степень двойки, clamp `[8, 1024]`, должен делить размеры карты | `quadFieldQuadSizeInElmos = 256` |
| `unitQuadPositionUpdateRate` | modrule `system` | int | `3` | Частота обновления позиций юнитов в QuadField (кадры) | `unitQuadPositionUpdateRate = 2` |
| `allegiance` | Lua-запросы | int | `-1` (AllUnits) | Фильтр команд: `-1` все, `-2` свои, `-3` союзники, `-4` враги, `>=0` команда | `Spring.GetUnitsInCylinder(x, z, r, -4)` |
| `radius` | Lua-запросы | number | — | Радиус области в эльмах (для сфер/цилиндров) | `r = 500` |
| `spherical` | C++ `GetUnitsExact` | bool | — | `true` — 3D-сфера, `false` — 2D-цилиндр | — |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Запрос в сфере/цилиндре не находит юнита у границы радиуса | Lua-фильтр сравнивает расстояние до **центра** юнита без `unit->radius` | Увеличьте радиус на размер юнита или добавьте проверку `radius + unitRadius` вручную |
| Объект «перескочил» в запросе после движения | Позиция в `QuadField` обновляется раз в `unitQuadPositionUpdateRate` кадров (по умолчанию 3) | Учитывайте задержку или запрашивайте шире; для точных коллизий используйте `TraceRay`/коллизии |
| `GetUnitsInBox` медленнее/неточнее ожидаемого | Broad-phase по XZ-проекции, точная проверка `AABB.Contains(unit->pos)` | Проверяйте Y-диапазон; помните, что `GetUnitsInRectangle` вообще не фильтрует по высоте |
| `GetFeaturesInCylinder` игнорирует `allegiance` | Параметр объявлен для совместимости, но фичи не принадлежат командам | Не передавайте/не полагайтесь на фильтр команды для фич |
| `GetUnitsInPlanes` тормозит на больших армиях | Функция не использует QuadField, перебирает все команды | Для частых проверок используйте сферу/цилиндр/бокс или Lua-фильтр после пространственного запроса |
| `GetUnitsInScreenRectangle` недоступна в synced-гаджете | Функции `*InScreenRectangle` — unsynced (требуют камеры/видимости) | Вызывайте из LuaUI/unsynced-виджета |
| Запросы не видят скрытых юнитов | Lua-запросы фильтруют по видимости (LOS/radar) и команде | Убедитесь, что юнит видим и проходит фильтр `allegiance` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Квад и запросы:** `CQuadField` делит мир на квады `quadFieldQuadSizeInElmos` (modrule, default 128; требуется степень двойки и делимость размеров карты, clamp `[8,1024]`). `CQuadField::BASE_QUAD_SIZE = 128`. `Quad` хранит `units` (все юниты), `teamUnits[allyTeam]`, `features`, `projectiles`, `repulsers`. Дополнительно `allyTeamCellUnits` — счётчики юнитов по ячейкам 4×4 квада и альянсам для `MayHaveEnemyUnits`.

    `QuadFieldQuery` — RAII-обёртка с указателями на временные векторы (`units`, `features`, `projectiles`, `solids`, `quads`), возвращаемые в пул в деструкторе; `threadOwner` — индекс потока.

    **Функции C++:**

    | Функция | Что делает |
    |---|---|
    | `GetQuads(pos, radius)`, `GetQuadsRectangle(mins,maxs)` | Собирает индексы квадов, пересекающих область (XZ; Y не учитывается) |
    | `GetQuadsOnRay(start,dir,length)`, `GetQuadsOnWideRay(...)` | Квады вдоль луча (расширенный — для радара/ширины) |
    | `GetUnits(pos,radius)` | Все юниты в квадах без точной проверки расстояния (broad-phase) |
    | `GetUnitsExact(pos,radius,spherical)` | Точная проверка `dist(pos, pos_u) < radius + u->radius`; `spherical=true` — 3D, `false` — 2D (цилиндр) |
    | `GetUnitsExact(mins,maxs)` | Прямоугольник XZ, бесконечный по Y; проверяет `unit->pos.x/z` |
    | `GetFeaturesExact(...)` | Аналогично для фич (радиус + `f->radius`) |
    | `GetProjectilesExact(pos,radius)` / `(mins,maxs)` | Синхронизированные снаряды по `p->pos` и `p->radius` |
    | `GetSolidsExact(pos,radius,physicalStateBits,collisionStateBits)` | Юниты+фичи с фильтром битов физсостояния/коллизий; `radius + o->radius` |
    | `NoSolidsExact(...)` | Ранний `false` при любом подходящем solid в радиусе |
    | `GetUnitsAndFeaturesColVol(pos,radius,units,features,repulsers)` | Оптимизировано для снарядов: использует `collisionVolume.GetBoundingRadius()` и `GetWorldSpacePos`; возвращает репульсоры по `weaponMuzzlePos` |

    **Lua-реализация:** запросы `Get*In*` используют эти C++-функции; `GetUnitsInCylinder`/`GetUnitsInSphere` фильтруют по `unit->pos` (без радиуса), `GetUnitsInBox` — по `AABB.Contains(unit->pos)`, `GetUnitsInPlanes` перебирает `unitHandler.GetUnitsByTeam` без QuadField, `GetUnitsInScreenRectangle` — `GridVisibility` + `CalcViewPortCoordinates`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [QuadField.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L89-L292), [QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L74-L1081) — устройство и функции.
    - [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L143-L145), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L235-L236) — размер квада и частота обновления позиций.
    - [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2986-L3653) — запросы области и `GetUnitSeparation`.
    - [LuaUnsyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2594-L2728) — экранные прямоугольники.
    - [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8020-L8068) — `GetGroundBlocked`.

    Статус: устройство и фильтры — `VERIFIED_SOURCE`; пример — `PARTIAL` (иллюстрация API, не запускался).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedRead.cpp#L2986-L3157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2986-L3157)
    - [`rts/Lua/LuaSyncedRead.cpp#L2988-L3029`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2988-L3029)
    - [`rts/Lua/LuaSyncedRead.cpp#L3034-L3075`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3034-L3075)
    - [`rts/Lua/LuaSyncedRead.cpp#L3053-L3068`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3053-L3068)
    - [`rts/Lua/LuaSyncedRead.cpp#L3079-L3115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3079-L3115)
    - [`rts/Lua/LuaSyncedRead.cpp#L3098-L3100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3098-L3100)
    - [`rts/Lua/LuaSyncedRead.cpp#L3120-L3157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3120-L3157)
    - [`rts/Lua/LuaSyncedRead.cpp#L3160-L3255`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3160-L3255)
    - [`rts/Lua/LuaSyncedRead.cpp#L3242-L3253`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3242-L3253)
    - [`rts/Lua/LuaSyncedRead.cpp#L3467-L3488`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3467-L3488)
    - [`rts/Lua/LuaSyncedRead.cpp#L3493-L3513`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3493-L3513)
    - [`rts/Lua/LuaSyncedRead.cpp#L3517-L3537`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3517-L3537)
    - [`rts/Lua/LuaSyncedRead.cpp#L3518-L3535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3518-L3535)
    - [`rts/Lua/LuaSyncedRead.cpp#L3632-L3653`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3632-L3653)
    - [`rts/Lua/LuaSyncedRead.cpp#L5983-L6021`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5983-L6021)
    - [`rts/Lua/LuaUnsyncedRead.cpp#L2594-L2675`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2594-L2675)
    - [`rts/Lua/LuaUnsyncedRead.cpp#L2679-L2728`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2679-L2728)
    - [`rts/Sim/Misc/ModInfo.cpp#L407-L423`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L407-L423)
    - [`rts/Sim/Misc/QuadField.cpp#L1015-L1081`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L1015-L1081)
    - [`rts/Sim/Misc/QuadField.cpp#L703-L724`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L703-L724)
    - [`rts/Sim/Misc/QuadField.cpp#L726-L757`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L726-L757)
    - [`rts/Sim/Misc/QuadField.cpp#L74-L89`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L74-L89)
    - [`rts/Sim/Misc/QuadField.cpp#L743-L752`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L743-L752)
    - [`rts/Sim/Misc/QuadField.cpp#L759-L788`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L759-L788)
    - [`rts/Sim/Misc/QuadField.cpp#L791-L852`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L791-L852)
    - [`rts/Sim/Misc/QuadField.cpp#L856-L907`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L856-L907)
    - [`rts/Sim/Misc/QuadField.cpp#L911-L962`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L911-L962)
    - [`rts/Sim/Misc/QuadField.cpp#L965-L1011`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L965-L1011)
    - [`rts/Sim/Misc/QuadField.h#L149-L154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L149-L154)
    - [`rts/Sim/Misc/QuadField.h#L156-L170`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L156-L170)
    - [`rts/Sim/Misc/QuadField.h#L180-L218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L180-L218)
    - [`rts/Sim/Misc/QuadField.h#L248-L255`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L248-L255)
    - [`rts/Sim/Misc/QuadField.h#L277-L292`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L277-L292)
    - [`rts/Sim/Misc/QuadField.h#L89-L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L89-L92)
    - [`rts/Sim/Misc/QuadField.h#L91-L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h#L91-L92)
    - [`rts/Sim/Units/UnitHandler.cpp#L397`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L397)

## Связанные материалы

- [collision/index.md](index.md) — обзор подсистемы коллизий.
- [detection.md](detection.md) — `DetectHit`, `TraceRay` и столкновения снарядов.
- [volumes.md](volumes.md) — `collisionVolume` и его влияние на broad-phase.
- [pathfinding/movemath.md](../pathfinding/movemath.md) — `IsNonBlocking`/`CrushResistant` и блокировочная карта.

## Следующий шаг

[Вернуться к обзору коллизий →](index.md)
