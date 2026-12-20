# `CMoveMath`: проходимость и стоимость клеток

Страница описывает правила проходимости и стоимости клеток для наземных юнитов в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Сначала — практическая проверка и основные таблицы, затем — формулы глубины, блокировки, футпринта и ограничения.

## Что это такое

`CMoveMath` — набор статических функций, отвечающих на два вопроса:

1. «Какова скорость юнита с данным `MoveDef` на клетке `(x,z)`?» — `GetPosSpeedMod`.
2. «Какие объекты/клетки блокируют футпринт?» — `BlockTypes`, `IsNonBlocking`, `CrushResistant`, `RangeIsBlocked`, `TestMoveSquareRange`, `DoRawSearch`.

`GetPosSpeedMod` **не проверяет объекты/блокировочную карту** — только рельеф (`maxHeightMap`, `slopeMap`, `typeMap`). Объекты проверяются отдельно через `GroundBlockingObjectMap`.

## Зачем это нужно

- `CGroundMoveType::ChangeSpeed` умножает максимальную скорость на `GetPosSpeedMod` — юнит замедляется на склонах, в воде и на типах местности;
- pathfinding (HAPFS/QTPFS) использует эти же стоимости для оценки узлов/клеток;
- `IsNonBlocking` и `CrushResistant` определяют, может ли юнит проехать сквозь объект, толкнуть его или раздавить;
- `TestMoveSquareRange`/`DoRawSearch` проверяют, помещается ли футпринт и можно ли идти напрямую.

## Практическая проверка

```lua
-- Проверить тип местности, скорость и застройку в точке (иллюстрация, PARTIAL)
local x, z = 1024, 1024
local ix, iz, typeIdx, name, metalExtraction, hardness,
      tankSpeed, kbotSpeed, hoverSpeed, shipSpeed, receiveTracks = Spring.GetGroundInfo(x, z)
Spring.Echo(("type=%d %s tank=%s kbot=%s hover=%s ship=%s hardness=%s")
    :format(typeIdx, tostring(name), tostring(tankSpeed), tostring(kbotSpeed),
            tostring(hoverSpeed), tostring(shipSpeed), tostring(hardness)))
Spring.Echo("height:", Spring.GetGroundHeight(x, z), "blocked:", Spring.GetGroundBlocked(x, z))
```

Проверка в игре:

1. Запустите карту с разными типами местности/водой и создайте юнит с нужным `MoveDef`.
2. Сравните скорость на разных клетках (визуально или читая `Spring.GetUnitMoveTypeData(unitID).currentSpeed`) — она должна падать на уклонах/в воде согласно `maxSlope`, `maxWaterDepth`, `terrainTypes[].moveSpeeds`.
3. Поставьте здание/юнит на пути: `Spring.GetGroundBlocked(x, z)` вернёт объект, если он блокирует клетку. Если юнит-цель можно раздавить (`crushable = true`, `crushResistance <= crushStrength`), он не должен блокировать путь.

## `GetPosSpeedMod`: скорость на клетке

`CMoveMath::GetPosSpeedMod(moveDef, xSquare, zSquare[, moveDir])`:

- Границы: `xSquare >= mapDims.mapx || zSquare >= mapDims.mapy` → `0.0f`.
- Высота берётся из `maxHeightMapSynced[x + z*mapx]` (**полная** клеточная сетка), а уклон и тип местности — из `slopeMap`/`typeMap` половинного разрешения: `hmapIdx = (x>>1) + (z>>1)*hmapx`. `hmapx = mapx/2`, `hmapy = mapy/2`.
- `tt = mapInfo->terrainTypes[typeMap[hmapIdx]]`; итоговый множитель = `SpeedMod(moveDef, height, slope) * tt.{tank,kbot,hover,ship}Speed`.
- Направленная версия (`moveDir` — единичный вектор XZ) использует `centerNormals2DSynced[x + z*mapx]`; `dirSlopeMod = -moveDir.dot(sqrNormal)` (положительно для подъёма, отрицательно для спуска). `dirSlopeMod` учитывается только при `MoveDef.allowDirectionalPathing` (HAPFS; в QTPFS флаг снимается).

### Формулы по классам

| Класс | Условие непроходимости | Множитель скорости |
|---|---|---|
| `Tank`, `KBot` | `slope > maxSlope` или `-height > depth` (`depth = maxWaterDepth`) → `0` | `1/(1 + slope*slopeMod) * (height<0 ? waterDamageCost : 1) * GetDepthMod(height) * tt.tankSpeed/kbotSpeed` |
| `Tank`, `KBot` (направленный) | те же условия | `1/(1 + max(0, slope*dirSlopeMod)*slopeMod) * ...` — спуск не ускоряет |
| `Hover` | на воде (`height<0`): `noHoverWaterMove ? 0 : 1`; на суше: `slope > maxSlope → 0` | `1/(1 + slope*slopeMod)` (или `max(0, slope*dirSlopeMod)` для направленного) |
| `Ship` | `-height < depth` (`depth = minWaterDepth`) → `0` | `1` (уклон не учитывается); направленный: `height >= 0` или (`dirSlopeMod >= 0 && -height < depth`) → `0` |

Дополнительно:

- `maxSlope` в `MoveDef` хранится как `1 - cos(clamp(deg, 0, 60) * 1.5)`, т.е. диапазон `[0, 1]` (60° → `1 - cos(90°) = 1`). `slopeMap` также хранит `1 - cos(угла)` (или аналогично нормализованный уклон).
- `slopeMod` по умолчанию `4/(maxSlope + 0.001)`: при `maxSlope ≈ 1` → ~4.0; при `maxSlope ≈ 0` (очень малый угол) → ~4000.
- `waterDamageCost` и `noHoverWaterMove` задаются один раз при загрузке `MoveDef`'ов по `mapInfo->water.damage`: `waterDamageCost = damage >= 1e3 ? 0 : 1/(1 + damage*0.1)`, `noHoverWaterMove = damage >= 1e4`.

### `GetDepthMod`

`MoveDef::GetDepthMod(height)`:

```text
if (height > -minHeight) return 1.0        // minHeight default 0 → для height >= 0
if (height < -maxHeight) return 0.0        // maxHeight default FLT_MAX
depth = -height
scale = clamp(a*depth^2 + b*depth + c, 0.01, maxScale)
return 1.0 / scale
```

Где `a = quadraticCoeff` (0), `b = linearCoeff` (0.1 или legacy `depthMod`), `c = constantCoeff` (1.0), `maxScale = maxScale` (`FLT_MAX`), `minHeight = 0`, `maxHeight = FLT_MAX`. Если `scale < 1` — ускорение (например, при `b = 0.1` глубина 5 даёт `scale = 1.5` → замедление `0.667`); `minScale = 0.01` ограничивает ускорение сверху `100×`.

## `BlockTypes` и блокировочная карта

`CMoveMath::BlockTypes`:

| Бит | Значение | Когда выставляется (`ObjectBlockType`) |
|---:|---|---|
| `BLOCK_NONE = 0` | не блокирует | `IsNonBlocking` true; иммобильный, но crushable (не `CrushResistant`) |
| `BLOCK_MOVING = 1` | движущийся юнит | `u->IsMoving()` |
| `BLOCK_MOBILE = 2` | простаивающий мобильный | `u->IsIdle()` |
| `BLOCK_MOBILE_BUSY = 4` | занятый (с приказами), неподвижный | не idle, не push-resistant |
| `BLOCK_STRUCTURE = 8` | статическое препятствие | immobile и `CrushResistant`, либо push-resistant неподвижный юнит |
| `BLOCK_IMPASSABLE = 24` (`16\|8`) | рельеф/граница непроходимы | возвращает `IsBlocked`, если `GetPosSpeedMod == 0`; также выход за границы карты |

`ObjectBlockType`:

- `IsNonBlocking(collidee, collider)` → `BLOCK_NONE`.
- `collidee->immobile`: `CrushResistant(*colliderMD, collidee) ? BLOCK_STRUCTURE : BLOCK_NONE` (то, что можно раздавить, не блокирует).
- мобильный: `IsMoving()` → `BLOCK_MOVING`; иначе `moveType->IsPushResistant()` → `BLOCK_STRUCTURE`; иначе `IsIdle()` → `BLOCK_MOBILE`, иначе `BLOCK_MOBILE_BUSY`.

`CrushResistant` = `!HasCollidableStateBit(CSTATE_BIT_SOLIDOBJECTS)` → `false`; `!crushable` → `true`; `crushResistance > colliderMD.crushStrength` → `true`; иначе `false`.

### `IsNonBlocking`: вода, подлодки, высота

- Всегда не блокирует: сам collider, нет `CSTATE_BIT_SOLIDOBJECTS`, вне границ карты (`!pos.IsInBounds()`), `!IsBlocking()`.
- Если `!collider->IsHeightChecksEnabled()` (например, `overrideUnitWaterline = false`):
  - collider — подлодка (`moveDef->isSubmarine`): блокирует только если collidee не под водой и не подлодка (`return (!collidee->IsUnderWater() && !collideeIsSub)`);
  - collider — амфибия (`followGround`): блокирует всё (`return false`);
  - иначе (Hover/Ship): блокируют только подводные/подлодки (`IsUnderWater() || collideeIsSub`).
- Если height checks включены и оба в воде: если `collider.pos.y + colliderHeight < collidee.pos.y` или наоборот — не блокирует (проход под/над). `colliderHeight` = `moveDef->height` или `fabs(unit->height)`. Иначе блокирует.
- Вне воды — всегда блокирует (если прошли предыдущие проверки).

Комментарий в коде отмечает, что возможны клиппинги (`PARTIAL`): для полной 3D-точности нужна высота юнита-владельца, но path-estimator может работать без него (виртуальный `CheckCollisionQuery` с `moveDef`).

## Футпринт и проверки клеток

- Футпринт `MoveDef`: `xsize/zsize` — нечётные размеры в клетках heightmap, `xsizeh = xsize>>1`, `zsizeh = zsize>>1`; центр клетки — единственная центральная клетка. `CalcFootPrintMinExteriorRadius`/`MaxInteriorRadius`/`AxisStretchFactor`.
- `IsBlockedNoSpeedModCheck(moveDef, x, z, collider, thread)` вызывает `RangeIsBlocked(x - xsizeh .. x + xsizeh, z - zsizeh .. z + zsizeh)` (шаг 2 клетки по `FOOTPRINT_XSTEP/ZSTEP`), т.е. проверяется каждая вторая клетка футпринта; коллизии с объектами берутся из `GroundBlockingObjectMap`.
- `IsBlocked(moveDef, x, z, collider)` = `GetPosSpeedMod(...) == 0 ? BLOCK_IMPASSABLE : IsBlockedNoSpeedModCheck(...)`.
- `MoveDef::TestMoveSquareRange(collider, rangeMins, rangeMaxs, testMoveDir, testTerrain = true, testObjects = true, centerOnly = false, ...)`:
  - Проходит все клетки футпринта (`x++`, `z++`) — проверка terrain (с directional при `allowDirectionalPathing`): каждый `speedMod > 0`, иначе провал; возвращает `minSpeedMod` через указатель.
  - Если `testTerrain` не задан, проверяет только объекты; если `testObjects` — `RangeIsBlocked` должен не содержать `BLOCK_STRUCTURE` (мобильные юниты не блокируют).
  - Возвращает `true`, если клетка (с учётом футпринта) проходима; `maxBlockBit` — накопленные биты.
- `MoveDef::DoRawSearch` (используется HAPFS raw path и `CanSetNextWayPoint` в `GroundMoveType`): двойной проход Брезенхэма от старта к цели и от цели к старту, проверяет `GetPosSpeedMod > modInfo.pfRawMoveSpeedThreshold` (default `0`) и объекты (при `testObjects`), учитывает `goalRadius`, `exitOnly`-зоны (нельзя входить в exit-only, если не начал в ней).
- `MoveDef::TestMoveSquare` (одиночная клетка) — обёртка над `TestMoveSquareRange`; вызывается в `CGroundMoveType` для проверки цели/застревания.
- `TestMovePositionForObjects`: проверяет `RangeIsBlockedTempNum` без `BLOCK_STRUCTURE`, а также `RangeHasExitOnly` (если collider не в exit-only).

### Exit-only зоны (factory yardmap)

- `ObjectCollisionMapHelper`/`RangeHasExitOnly` проверяют клетки yardmap фабрик, помеченные как exit-only: юнит, находящийся в такой зоне, может из неё выйти, но не может войти в неё снаружи.
- QTPFS `QTNode::UpdateExitOnly` дробит узлы на границе exit-only/обычных клеток.

## Где `CMoveMath` используется

- `CGroundMoveType::ChangeSpeed` — множитель скорости (`GetPosSpeedMod(*md, owner->pos, flatFrontDir)`).
- `CGroundMoveType::HandleObjectCollisions`/`GetObstacleAvoidanceDir`/`HandleFeatureCollisions` — `IsNonBlocking`, `CrushResistant`.
- HAPFS `CPathEstimator`/`CPathFinder` — `GetPosSpeedMod`/`SquareIsBlocked`/`RangeIsBlocked` при расчёте стоимости вершин и блоков.
- QTPFS `NodeLayer`/`QTNode::Update` — средняя стоимость узла по `GetPosSpeedMod`, блокировки, water/exit-only.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Юнит замедляется/не проходит, хотя клетка выглядит ровной | `GetPosSpeedMod` использует `maxHeightMap` (максимум по 4 углам клетки) и half-res `slopeMap`/`typeMap` | Учитывайте, что высота/уклон могут отличаться от `GetGroundHeight` в центре; проверьте `GetGroundInfo` (тип, скорости) |
| Тип местности действует на соседнюю клетку | `typeMap`/`slopeMap` половинного разрешения: две соседние клетки heightmap используют один и тот же тип/уклон | Размещайте смену типа с учётом half-res сетки (16 эльмов) |
| Ховер тонет/не идёт по воде после настройки воды | `waterDamageCost`/`noHoverWaterMove` вычисляются один раз при загрузке `MoveDef` по `mapInfo.water.damage`; `SetWaterParams` их не пересчитывает | Задайте `water.damage` в `mapinfo.lua` до старта; либо меняйте `MoveDef`/патчьте поведение |
| `TestMoveSquareRange` пропускает узкую преграду | Проверки объектов в `RangeIsBlocked` идут с шагом 2 клетки (`FOOTPRINT_XSTEP = 2`), а terrain — по каждой клетке | Учитывайте для нечётных футпринтов; проверяйте `GetGroundBlocked` вручную |
| `allowDirectionalPathing = true` не влияет | QTPFS снимает флаг, а `GetPosSpeedMod` без `moveDir` не учитывает направление | Используйте HAPFS и передавайте `moveDir` |
| `GetPosSpeedMod` вернул `0` за пределами карты | Границы проверяются в начале функции | Проверяйте координаты `x < mapx`, `z < mapy`; вне карты клетка непроходима |
| `CrushResistant` ведёт себя странно | Учитывает `CSTATE_BIT_SOLIDOBJECTS`, `crushable` и `crushResistance > crushStrength` | Проверьте `SetUnitBlocking`/`crushResistance` и `MoveDef.crushStrength` |

## Ограничения и тонкости

- `GetPosSpeedMod` не проверяет объекты/блокировочную карту — только рельеф (`maxHeightMap`, `slopeMap`, `typeMap`). Это подчёркнуто комментарием в `MoveDef::DoRawSearch`.
- `GetPosSpeedMod` использует `maxHeightMap` (максимум по углам клетки), а не `centerHeightMap`; поэтому «реальная» высота под юнитом и проходимость клетки могут немного различаться (`PARTIAL`, по коду).
- `TypeMap`/`slopeMap` имеют половинное разрешение относительно клеток heightmap: две соседние клетки могут использовать один и тот же уклон/тип (`VERIFIED_SOURCE` по индексации `x>>1`/`hmapx`).
- `Hover` на воде полностью игнорирует уклон/глубину (кроме `noHoverWaterMove` при `water.damage >= 1e4`); `Ship` игнорирует уклон и глубину кроме `minWaterDepth`; `Tank/KBot` могут иметь `depth = maxWaterDepth` и `depthModParams`.
- `waterDamageCost`/`noHoverWaterMove` — статические глобальные переменные, вычисляются один раз при `MoveDefHandler::Init`; изменение `mapInfo.water.damage` во время игры не пересчитывает их (`PARTIAL`).
- `CrushResistant` учитывает `CSTATE_BIT_SOLIDOBJECTS`: объект, у которого отключены коллизии (например, `SetUnitBlocking(..., false, ...)`), не блокирует путь и может быть раздавлен (`VERIFIED_SOURCE`).
- `TestMoveSquareRange` проверяет **каждую** клетку футпринта, в то время как `ObjectBlockType`-проверки в `RangeIsBlocked*`/`IsBlockedNoSpeedModCheckDiff` идут с шагом 2 клетки (`FOOTPRINT_XSTEP = 2`) — это может давать разные результаты для промежуточных клеток (`VERIFIED_SOURCE` по коду, `PARTIAL` по последствиям).
- `allowDirectionalPathing` влияет только на скорость/стоимость в HAPFS; в QTPFS он принудительно выключен.

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Файлы:** `rts/Sim/MoveTypes/MoveMath/MoveMath.*`, `GroundMoveMath.cpp`, `HoverMoveMath.cpp`, `ShipMoveMath.cpp`, `rts/Sim/MoveTypes/MoveDefHandler.*`, `rts/Map/ReadMap.*`, `MapInfo.*`, `rts/Sim/Misc/ModInfo.cpp`.

    **`GetPosSpeedMod` (`MoveMath.cpp#L80-L142`):** проверка границ, `height = maxHeightMapSynced[x + z*mapx]`, `hmapIdx = (x>>1) + (z>>1)*hmapx`, `slope = slopeMap[hmapIdx]`, `type = mapInfo->terrainTypes[typeMap[hmapIdx]]`, вызов `SpeedMod` + множитель `tt.*Speed`. Directional: `sqrNormal = centerNormals2DSynced[x + z*mapx]` (xy), `dirSlopeMod = -moveDir.dot(sqrNormal)`.

    **`GetDepthMod` (`MoveDefHandler.cpp#L744-L771`):** `if (height > -minHeight) return 1; if (height < -maxHeight) return 0; depth = -height; scale = clamp(a*depth² + b*depth + c, 0.01f, maxScale); return 1/scale;`.

    **`BlockTypes` (`MoveMath.h#L62-L70`), `ObjectBlockType` (`MoveMath.cpp#L295-L320`):** `BLOCK_NONE=0`, `BLOCK_MOVING=1`, `BLOCK_MOBILE=2`, `BLOCK_MOBILE_BUSY=4`, `BLOCK_STRUCTURE=8`, `BLOCK_IMPASSABLE=24 (16|8)`. `ObjectBlockType` проверяет `IsNonBlocking`, `immobile`/`CrushResistant`, `IsMoving`, `IsPushResistant`, `IsIdle`.

    **`CrushResistant` (`MoveMath.cpp#L209-L218`):** `!CSTATE_BIT_SOLIDOBJECTS` → false; `!crushable` → true; `crushResistance > colliderMD.crushStrength` → true; иначе false.

    **`IsNonBlocking` (`MoveMath.cpp#L220-L293`):** сам collider/`CSTATE_BIT_SOLIDOBJECTS`/`IsInBounds`/`IsBlocking`; `!IsHeightChecksEnabled()` → логика submarine/followGround/IsUnderWater/isSub; height checks → сравнение `pos.y + height` при обоих в воде; вне воды блокирует.

    **`RangeIsBlocked`/`IsBlockedNoSpeedModCheck` (`MoveMath.cpp#L144-L207`, `#L340-L393`):** шаг `FOOTPRINT_XSTEP=2`/`FOOTPRINT_ZSTEP=2`; `GroundBlockingObjectMap`.

    **`MoveDef` (`MoveDefHandler.cpp#L308-L322`, `#L624-L733`):** `xsize = xsizeDef * SPRING_FOOTPRINT_SCALE`, приведение к нечётному, `xsizeh = xsize>>1`; `CalcFootPrintMinExteriorRadius`; `TestMoveSquareRange` (terrain по каждой клетке, объекты с шагом 2); `DoRawSearch` (двойной Брезенхэм, `pfRawMoveSpeedThreshold`, `goalRadius`, exit-only); `TestMovePositionForObjects` (`RangeIsBlockedTempNum` без `BLOCK_STRUCTURE`, `RangeHasExitOnly`).

    **Exit-only:** `ObjectCollisionMapHelper`/`RangeHasExitOnly` (`MoveMath.cpp#L488-L494`, `MoveDefHandler.cpp#L565-L576`, `#L718-L733`); QTPFS `QTNode::UpdateExitOnly` (`Node.cpp#L625-L657`).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Sim/MoveTypes/MoveMath/MoveMath.*`, `GroundMoveMath.cpp`, `HoverMoveMath.cpp`, `ShipMoveMath.cpp`, `rts/Sim/MoveTypes/MoveDefHandler.*`, `rts/Map/ReadMap.*`, `rts/Map/MapInfo.*`, `rts/Sim/Misc/ModInfo.cpp`, `rts/Sim/Path/HAPFS/PathEstimator.cpp`, `PathFinder.cpp`, `rts/Sim/Path/QTPFS/NodeLayer.cpp`, `Node.cpp`.

    Ключевые ссылки: [MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L80-L393), [MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L488-L494), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L308-L771), [GroundMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L53), [HoverMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/HoverMoveMath.cpp#L12-L38), [ShipMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp#L11-L29), [MapInfo.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.h#L50-L60), [ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L171-L176).

    Статус: формулы и поведение — `VERIFIED_SOURCE`; пример — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Map/ReadMap.cpp#L760-L780`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L760-L780)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1310-L1322`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1310-L1322)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1910-L1914`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1910-L1914)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L2543-L2548`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2543-L2548)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L2841-L2842`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2841-L2842)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L3040-L3045`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3040-L3045)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L985`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L985)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L158-L163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L158-L163)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L169-L176`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L169-L176)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L219-L234`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L219-L234)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L273-L284`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L273-L284)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L308-L322`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L308-L322)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L351-L590`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L351-L590)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L514-L520`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L514-L520)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L531-L533`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L531-L533)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L565-L576`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L565-L576)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L624-L683`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L624-L683)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L685-L716`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L685-L716)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L718-L733`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L718-L733)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L736-L741`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L736-L741)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L744-L771`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L744-L771)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L84-L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L84-L95)
    - [`rts/Sim/MoveTypes/MoveDefHandler.h#L60-L84`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L60-L84)
    - [`rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L29)
    - [`rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L31-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L31-L53)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L122-L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L122-L137)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L144-L207`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L144-L207)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L18-L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L18-L19)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L209-L218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L209-L218)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L21-L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L21-L22)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L220-L293`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L220-L293)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L295-L320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L295-L320)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L340-L393`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L340-L393)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L80-L142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L80-L142)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.h#L123-L140`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.h#L123-L140)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.h#L62-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.h#L62-L70)
    - [`rts/Sim/Path/HAPFS/PathEstimator.cpp#L486-L502`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathEstimator.cpp#L486-L502)
    - [`rts/Sim/Path/HAPFS/PathFinder.cpp#L380-L412`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathFinder.cpp#L380-L412)
    - [`rts/Sim/Path/QTPFS/Node.cpp#L598-L621`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.cpp#L598-L621)
    - [`rts/Sim/Path/QTPFS/Node.cpp#L625-L657`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.cpp#L625-L657)
    - [`rts/Sim/Path/QTPFS/NodeLayer.cpp#L40-L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/NodeLayer.cpp#L40-L48)

## Связанные материалы

- [index.md](index.md) — обзор pathfinding.
- [algorithms.md](algorithms.md) — как стоимости используются в HAPFS/QTPFS.
- [performance.md](performance.md) — производительность.
- [movement/ground.md](../movement/ground.md) — как `CMoveMath` влияет на скорость и столкновения.
- [movement/naval-submarine.md](../movement/naval-submarine.md) — водные правила.

## Следующий шаг

[Производительность pathfinding →](performance.md)
