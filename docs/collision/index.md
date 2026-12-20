# Коллизии и объёмы столкновений

Модель, область выделения и объём столкновения могут отличаться. Например, декоративная антенна может быть видна, даже если основной объём столкновения остаётся вокруг корпуса. Проверяйте эти вещи по отдельности.

В этом разделе объясняется, как Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) определяет попадания снарядов и лучей, выделение объектов мышью и почему столкновения наземных юнитов устроены отдельно. Вы узнаете, что такое `collisionVolume`, как задать его юниту через `UnitDef`, как проверить результат в игре и где находятся технические подробности.

## Что это такое

**Коллизия** — проверка пересечения двух геометрических объектов. В Recoil Engine под «коллизией» понимаются две разные системы:

1. **Объёмы столкновений (3D).** У юнитов, фич и щитов есть `CollisionVolume` — одна из четырёх примитивных форм (сфера, эллипсоид, цилиндр, бокс). Она используется для попаданий снарядов, hitscan-лучей, наведения/избегания, щитов и выделения мышью. Реализация: `rts/Sim/Misc/CollisionHandler.*`, `CollisionVolume.*`, `QuadField.*`.
2. **Проходимость наземных юнитов (2D).** Блокировочная карта `GroundBlockingObjectMap` + `CMoveMath` + `CGroundMoveType` решают, может ли танк/корабль/ховер войти в клетку, кого он толкнёт или раздавит. Это отдельная система, описанная в [pathfinding/movemath.md](../pathfinding/movemath.md) и [movement/ground.md](../movement/ground.md).

Обе системы связаны через `CSolidObject`: у него есть `collisionVolume` и футпринт/блокировка, а наборы битов `physicalState`/`collidableStateBits` определяют, участвует ли объект в проверках. **Изменение `collisionVolume` не меняет футпринт пути, и наоборот.**

## Зачем это нужно

В RTS-игре объёмы столкновений нужны каждый кадр:

| Ситуация в игре | Какая система работает |
|---|---|
| Снаряд летит в танк и должен взорваться при касании | `CProjectileHandler` → `CQuadField` → `CCollisionHandler::DetectHit` |
| Лазерный выстрел мгновенно проверяет линию огня (`hitscan`) | `TraceRay` по квадам с `CSTATE_BIT_QUADMAPRAYS` |
| Игрок кликает по юниту мышью | `GuiTraceRay` с `selectionVolume` |
| Щит поглощает снаряд | `CPlasmaRepulser` с собственным сферическим объёмом |
| Танк не может проехать сквозь здание или другое препятствие | 2D-футпринт, `GroundBlockingObjectMap`, `CMoveMath` |

Типичная задача моддера — поправить хитбокс юнита, чтобы снаряды не пролетали «сквозь воздух» или не попадали в пустоту рядом с моделью. Для наземного движения при этом отдельно проверяют `footprintX`/`footprintZ` и `yardmap`.

## Как это работает

1. **Загрузка формы.** `SolidObjectDef::ParseCollisionVolume` читает из `UnitDef`/`FeatureDef` плоские теги `collisionVolumeType`, `collisionVolumeScales`, `collisionVolumeOffsets` и флаги `usePieceCollisionVolumes`, `useFootPrintCollisionVolume`. Если масштабы не заданы или равны `{1,1,1}`, при создании объекта объём заменяется сферой радиуса модели (`model->radius`).
2. **Пространственный индекс.** `CQuadField` делит мир на квады (по умолчанию 128×128 эльмов, только по XZ) и хранит списки юнитов, фич, снарядов и щитов. Снаряд или луч сначала получает список кандидатов из квадов, а не перебирает всю карту.
3. **Проверка.** `CCollisionHandler::DetectHit` по очереди применяет правила: объект в void → мимо; per-piece дерево → проверка объёмов деталей; `ignoreHits` → мимо; непрерывный тест отрезка (`Intersect`) или точечный (`Collision`). Для снарядов и `TraceRay` включён непрерывный тест.
4. **Фильтры.** Оружие имеет битовую маску `collisionFlags` (`collideEnemy`, `collideFriendly`, `collideFeature`, `collideNeutral`, `collideGround`, `collideCloaked`, ...). Для снарядов дополнительно проверяются `CSTATE_BIT_PROJECTILES`, `NONONTARGETS` и щиты. Подробности — в [detection.md](detection.md).

```mermaid
sequenceDiagram
    participant PH as CProjectileHandler
    participant QF as CQuadField
    participant CH as CCollisionHandler
    participant P as CProjectile
    PH->>QF: GetUnitsAndFeaturesColVol(pos, radius)
    QF-->>PH: units, features, repulsers
    PH->>CH: DetectHit(unit, transform, ppos0, ppos1)
    CH-->>PH: попадание + точка
    PH->>P: Collision(unit) → Explode
```

### Формы `CollisionVolume`

| Тип | Enum | Параметры | Примечание |
|---|---|---|---|
| Эллипсоид | `COLVOL_TYPE_ELLIPSOID = 0` | `scales` x/y/z — полные длины осей; `offsets` — смещение от `midPos` | Если все оси равны, конвертируется в сферу; слишком вытянутые оси ограничиваются (минимум 2% от максимальной) |
| Цилиндр | `COLVOL_TYPE_CYLINDER = 1` | `scales` + `primaryAxis` (`X`/`Y`/`Z`) | Для `collisionVolumeType` ось задаётся последней буквой: `cylX`, `cylY`, `cylZ`; вторичные оси выравниваются по максимуму |
| Бокс | `COLVOL_TYPE_BOX = 2` | `scales` (x/y/z) + `offsets` | AABB в локальных осях объекта |
| Сфера | `COLVOL_TYPE_SPHERE = 3` | радиус = половина максимальной оси | Тип по умолчанию; `scales` — полный диаметр (`InitSphere(radius)` передаёт `ones * radius * 2`), а `InitDefault` берёт `model->radius` |

Важно: `scales` — это **полные размеры осей**, а не полуоси. `offsets` задаются в осях объекта (object space) и прибавляются к `midPos`; ось X в object-space инвертирована относительно world-space (`WORLD_TO_OBJECT_SPACE = {-1,1,1}`). Если все три масштаба равны `{1,1,1}` (в том числе после клампа снизу), объём становится сферой по модели.

## Практическая реализация

Допустим, у нас есть танк `units/my_tank.lua` (или учебный танк из проекта `06-tank-rotating-turret`). Нужно задать ему цилиндрический хитбокс высотой 80 и диаметром 40 эльмов, центр которого поднят на 10 эльмов над `midPos`.

### Шаг 1. Добавьте теги в `UnitDef`

В таблице юнита (файл `units/my_tank.lua` или `gamedata/unitdefs.lua` вашего мода) укажите плоские теги:

```lua
local unitDef = {
    -- ... остальные поля юнита (objectname, health, canmove, ...)

    collisionVolumeType    = "cylY",        -- цилиндр вдоль оси Y
    collisionVolumeScales  = { 40, 80, 40 }, -- диаметр 40, высота 80 (полные длины осей)
    collisionVolumeOffsets = { 0, 10, 0 },   -- центр на 10 эльмов выше midPos

    -- selectionVolume* при отсутствии наследуются от collisionVolume*
    usePieceCollisionVolumes = false,
    useFootPrintCollisionVolume = false,
}
```

> Тег называется именно `collisionVolumeScales` (множественное число). Сингулярного `collisionVolumeScale` движок не читает — если написать его, масштабы останутся `{0,0,0}` и объём станет сферой по модели.

В старых примерах и некоторых шаблонах используется нижний регистр (`collisionvolumetype`, `collisionvolumescales`): LuaParser приводит ключи к нижнему регистру, поэтому оба варианта работают. Официальные теги в исходниках — camelCase.

### Шаг 2. Запустите и создайте юнит

Запустите локальную игру, включите чит-консоль (`/cheat`) и создайте юнит командой `/give my_tank` (или именем вашего `UnitDef`). Убедитесь, что юнит появился и не выдаёт ошибок загрузки в `infolog.txt`.

### Шаг 3. Проверьте объём из Lua

В unsynced-виджете или через консоль (если у вас есть отладочный виджет) выберите юнит и выполните код ниже. `Spring.GetUnitCollisionVolumeData` требует, чтобы юнит был виден (LOS) управляющей команде; иначе вернёт `nil`.

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    local sx, sy, sz, ox, oy, oz, vType, tType, axis, ignoreHits =
        Spring.GetUnitCollisionVolumeData(unitID)
    if sx then
        Spring.Echo(("vol type=%d cont=%d axis=%d scales=%g,%g,%g offsets=%g,%g,%g ignore=%s")
            :format(vType, tType, axis, sx, sy, sz, ox, oy, oz, tostring(ignoreHits)))
    else
        Spring.Echo("Объём недоступен: юнит вне LOS или не существует")
    end
end
```

Ожидаемый вывод для примера выше: `vol type=1 cont=1 axis=1 scales=40,80,40 offsets=0,10,0 ignore=false` (тип `1` — цилиндр, `cont=1` — непрерывный тест, `axis=1` — Y).

### Шаг 4 (по желанию). Измените объём в runtime

Если нужно поменять размеры без перезапуска игры, используйте `Spring.SetUnitCollisionVolumeData`:

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    -- scales 60x100x60, offsets 0,0,0, vType=1 (cylinder), tType=1 (continuous), axis=1 (Y)
    Spring.SetUnitCollisionVolumeData(unitID, 60, 100, 60, 0, 0, 0, 1, 1, 1)
end
```

Параметры: `vType` — `0` ellipsoid, `1` cylinder, `2` box, `3` sphere; `tType` — `0` дискретный тест точки, `1` непрерывный тест отрезка; `axis` — `0` X, `1` Y, `2` Z.

## Пример кода

Полный пример для synced-гаджета: при создании выбранного типа юнита выставляем цилиндрический хитбокс и пишем отладочную строку. Это иллюстрация (`PARTIAL`, не запускалась в движке в рамках документации).

```lua
-- LuaRules/Gadgets/example_hitbox.lua
local gadget = gadget or {}

local TARGET_UNIT = "my_tank" -- внутреннее имя UnitDef

local function applyHitbox(unitID, unitDefID)
    local def = UnitDefs[unitDefID]
    if not def or def.name ~= TARGET_UNIT then
        return
    end
    -- цилиндр вдоль Y: диаметр 40, высота 80, подъём центра на 10
    Spring.SetUnitCollisionVolumeData(unitID, 40, 80, 40, 0, 10, 0, 1, 1, 1)
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
    applyHitbox(unitID, unitDefID)
end

return gadget
```

`UnitCreated` — синхронизированный call-in; `SetUnitCollisionVolumeData` также synced, поэтому изменения у всех игроков одинаковы. Для теста выберите юнит и вызовите `GetUnitCollisionVolumeData` из unsynced-виджета — значения должны совпасть с заданными. Если юнит создаётся сразу с нужным объёмом, проще задать теги в `UnitDef` (шаг 1), а не вызывать API.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `collisionVolumeType` | string | `""` → сфера | Первая буква: `e` ellipsoid, `c` cylinder, `b` box, `s` sphere; последняя буква — ось цилиндра `X`/`Y`/`Z` | `collisionVolumeType = "cylY"` |
| `collisionVolumeScales` | float3 | `{0,0,0}` → кламп к `{1,1,1}` → сфера по модели | Полные длины осей объёма в эльмах | `collisionVolumeScales = {40, 80, 40}` |
| `collisionVolumeOffsets` | float3 | `{0,0,0}` | Смещение центра объёма от `midPos` в осях объекта | `collisionVolumeOffsets = {0, 10, 0}` |
| `usePieceCollisionVolumes` | bool | `false` | Проверять объёмы деталей модели вместо общего объёма (основной объём получает `ignoreHits`) | `usePieceCollisionVolumes = true` |
| `useFootPrintCollisionVolume` | bool | `false` | Заменить объём боксом футпринта (`xsize*8 × height × zsize*8`) | `useFootPrintCollisionVolume = true` |
| `selectionVolumeType/Scales/Offsets` | string/float3 | наследуются от `collisionVolume*` | Отдельный объём для выбора мышью и GUI | `selectionVolumeType = "box"` |
| `SetUnitCollisionVolumeData` | 9 аргументов | — | Runtime-изменение объёма юнита | `SetUnitCollisionVolumeData(id, 60, 100, 60, 0, 0, 0, 1, 1, 1)` |
| `SetUnitPieceCollisionVolumeData` | 9–11 аргументов | — | Объём конкретной детали модели (1-based индекс), всегда `CONT` | `SetUnitPieceCollisionVolumeData(id, 1, true, 20, 20, 20, 0, 0, 0)` |

Полный разбор всех полей, включая объёмы фич, щиты и чтение данных, — в [volumes.md](volumes.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Снаряды пролетают сквозь юнита или попадают в пустоту | Масштабы не читаются: опечатка в теге, сингулярный `collisionVolumeScale`, форма не совпадает с моделью | Выполните `GetUnitCollisionVolumeData`; сверьте теги с `collisionVolumeType`/`collisionVolumeScales`; при необходимости задайте `collisionVolumeOffsets` |
| Сфера вместо цилиндра/бокса | В `collisionVolumeType` первая буква не из `e/c/b/s`, либо все `scales` равны `{1,1,1}`, либо использована подтаблица `collisionVolume = { type = "..." }` | Используйте плоские теги и корректные буквы; подтабличный синтаксис в этой версии ломается (см. ниже) |
| Изменения в `UnitDef` не видны после запуска | `UnitDefs` загружаются один раз при старте игры/карты | Перезапустите игру после правки определений или меняйте объём в runtime через `SetUnitCollisionVolumeData` |
| `GetUnitCollisionVolumeData` возвращает `nil` | Юнит вне LOS, не существует или вызван из неподходящего контекста | Убедитесь, что юнит виден вашей команде; вызывайте из разрешённого контекста LuaAPI |
| Хитбокс поправлен, но танк всё равно проходит сквозь здание/застревает | Перепутаны 3D-коллизии и 2D-футпринт | Настройте `footprintX`/`footprintZ`, `yardmap` и `MoveDef`; см. [movement/ground.md](../movement/ground.md) |
| Луч `TraceRay` не попадает в цель | `TraceRayInDirection`/`BetweenPositions` в Lua не проверяют воду/щиты, требуют `CSTATE_BIT_QUADMAPRAYS` и LOS для юнитов | Проверьте видимость юнита и флаги коллидируемости; для земли используйте `TraceRayGround*` |
| `SetUnitSelectionVolumeData` не влияет на снаряды | `selectionVolume` используется только для выбора мышью/GUI и радара-иконок | Для попаданий меняйте `collisionVolume`/`SetUnitCollisionVolumeData` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Порядок `CCollisionHandler::DetectHit`:**

    1. Если `o->IsInVoid()` → `false`.
    2. Если `v->DefaultToPieceTree()` → `IntersectPieceTree`: тест по bounding box модели, затем по `collisionVolume` каждой видимой детали; выбирается ближайшее попадание, `cq->SetHitPiece`.
    3. Если `v->IgnoreHits()` → `false`.
    4. Если `forceTrace || v->UseContHitTest()` → `Intersect` (непрерывный тест отрезка).
    5. Иначе → `Collision` (дискретный тест точки `p0`).

    **Свойства `CollisionVolume`:**

    - `volumeAxes[0]` — primary axis, `volumeAxes[1..2]` — вторичные; порядок вторичных фиксирован для X/Y/Z.
    - `scales`/`offsets` хранятся как `fullAxisScales`/`axisOffsets`; `halfAxisScales = fullAxisScales * 0.5`; `GetWorldSpacePos = midPos + objectSpace(offsets)`.
    - `useContHitTest`: `true` — непрерывный тест отрезка, `false` — дискретный тест точки. Для определений через `SolidObjectDef` всегда ставится `CONT`; Lua может выбрать `tType` 0/1.
    - `ignoreHits=true` — `DetectHit` сразу возвращает `false` (кроме `defaultToPieceTree`, который проверяется раньше).
    - `defaultToPieceTree=true` — проверяются объёмы видимых деталей (`IntersectPieceTree`).
    - `defaultToFootPrint=true` — для дискретного теста проверяется `GroundBlockingObjectMap`; если объект не `IsBlocking()` или в воздухе — попадания нет.
    - Владелец объёма «в void» (`IsInVoid()`) не участвует в `DetectHit`/`MouseHit`.

    **Флаги коллизий оружия (`WeaponDef.collisionFlags`):**

    | Бит | Значение | Тег `WeaponDef` (по умолчанию) |
    |---|---|---|
    | `NOENEMIES` (1) | не сталкиваться с врагами | `collideEnemy` (true) |
    | `NOFRIENDLIES` (2) | не сталкиваться с союзниками | `collideFriendly` (true) |
    | `NOFEATURES` (4) | не сталкиваться с фичами | `collideFeature` (true) |
    | `NONEUTRALS` (8) | не сталкиваться с нейтралами | `collideNeutral` (true) |
    | `NOFIREBASES` (16) | игнорировать fire platform/transport | `collideFireBase` (false) |
    | `NONONTARGETS` (32) | сталкиваться только с целью | `collideNonTarget` (true) |
    | `NOGROUND` (64) | не сталкиваться с землёй/водой | `collideGround` (true) |
    | `NOCLOAKED` (128) | не сталкиваться с заклакированными | `collideCloaked` (true) |

    `NOUNITS = NOENEMIES | NOFRIENDLIES | NONEUTRALS`. Теги `avoid*` (`avoidFriendly` true, `avoidFeature` true, `avoidNeutral` false, `avoidGround` true, `avoidCloaked` false) формируют `avoidFlags` оружия при загрузке и используются в `TraceRay`/`TestCone`.

    **Состояния объектов:** `CSolidObject` хранит `PhysicalState` (`ONGROUND`, `INWATER`, `UNDERWATER`, `UNDERGROUND`, `INAIR`, `INVOID`, `MOVING`, `FLYING`, `FALLING`, `SKIDDING`, `CRASHING`, `BLOCKING`) и `CollidableState`: `CSTATE_BIT_SOLIDOBJECTS`, `CSTATE_BIT_PROJECTILES`, `CSTATE_BIT_QUADMAPRAYS`. `DetectHit` сам эти биты не проверяет — это делают вызывающие (`ProjectileHandler`, `TraceRay`, движение). `IsInVoid()` наступает при `SetVoidState` и отключает все три бита.

    **Ограничения и баги pinned commit:**

    - `UNSUPPORTED`: полноценной физики твёрдых тел (rigid bodies, вращательные импульсы, ragdoll, выпуклые меши) нет.
    - `UNSUPPORTED`: столкновения юнитов друг с другом — не `CCollisionHandler`, а 2D-логика `GroundMoveType` (`SAT`, окружности, pushing, crush) и `QuadField`.
    - `PARTIAL`: подтабличный синтаксис `collisionVolume = { type = "...", ... }` читает `type/axis` через `GetInt`; строковые значения в этой версии не работают.
    - `VERIFIED_SOURCE`: terrain-коллизии снарядов/трасс — только heightmap (`CGround::LineGroundCol`, `GetHeightReal`) и плоскость воды `y=0`; collision-мешей рельефа нет.

??? info "Источники и проверка достоверности"

    Основные файлы: `rts/Sim/Misc/CollisionHandler.*`, `CollisionVolume.*`, `QuadField.*`, `rts/Sim/Objects/SolidObject*`, `rts/Sim/Projectiles/ProjectileHandler.cpp`, `rts/Game/TraceRay.*`, `rts/Lua/LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`, `LuaUtils.cpp`.

    Ключевые ссылки pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [CollisionVolume.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.h#L20-L159) и [CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L57-L236) — формы, масштабы, оси, `useContHitTest`.
    - [CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L26-L74) — порядок `DetectHit`; [строки 261–331](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L261-L331) — `IntersectPieceTree`.
    - [SolidObjectDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObjectDef.cpp#L99-L150) — разбор `collisionVolume*`/`selectionVolume*`.
    - [SolidObject.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L63-L93), [SolidObject.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L167-L185) — состояния и `IsInVoid`.
    - [WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L349-L357) и [TraceRay.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.h#L16-L28) — флаги коллизий оружия.
    - [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5949-L5957), [LuaUtils.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L881-L913) — чтение/запись параметров объёма.
    - [Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L10-L65) — только heightmap-коллизии террейна.

    Достоверность: архитектура и значения полей — `VERIFIED_SOURCE` по коду pinned commit. Примеры конфигурации и Lua-фрагменты — `PARTIAL` (иллюстрация API, не запускались в рамках документации).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedCtrl.cpp#L3387-L3402`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3387-L3402)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L3889-L3924`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3889-L3924)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L609-L655`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L609-L655)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L118-L139`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L118-L139)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L214-L215`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L214-L215)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L54-L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L54-L55)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L54-L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L54-L73)
    - [`rts/Sim/Misc/CollisionVolume.cpp#L117-L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L117-L136)
    - [`rts/Sim/Misc/CollisionVolume.cpp#L232-L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L232-L236)
    - [`rts/Sim/Misc/CollisionVolume.cpp#L57-L228`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L57-L228)
    - [`rts/Sim/Misc/CollisionVolume.cpp#L99-L142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L99-L142)
    - [`rts/Sim/Misc/CollisionVolume.h#L138-L159`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.h#L138-L159)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L48-L61`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L48-L61)
    - [`rts/Sim/Weapons/WeaponLoader.cpp#L188-L194`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L188-L194)

## Связанные материалы

- [volumes.md](volumes.md) — полный формат `collisionVolume`, объёмы фич, щиты, чтение и изменение из Lua.
- [detection.md](detection.md) — `CCollisionHandler::DetectHit`, столкновения снарядов, `TraceRay` и Lua-трассировка.
- [spatial-queries.md](spatial-queries.md) — `CQuadField` и запросы областей (`GetUnitsInSphere` и др.).
- [physics/index.md](../physics/index.md) — импульсы, гравитация и ограничения физики.
- [movement/ground.md](../movement/ground.md) и [pathfinding/movemath.md](../pathfinding/movemath.md) — 2D-проходимость и столкновения наземных юнитов.
- [weapons/interceptors-and-shields.md](../weapons/interceptors-and-shields.md) — щиты и перехват снарядов.

## Следующий шаг

[Перейти к разделу «Физика и движение» →](../physics/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Анимации](../animations/index.md){ .md-button }

[Далее: Физика →](../physics/index.md){ .md-button .md-button--primary .lesson-next }

</div>
