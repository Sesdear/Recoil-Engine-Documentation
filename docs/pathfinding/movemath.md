# `CMoveMath`: проходимость и стоимость клеток

Источники: `rts/Sim/MoveTypes/MoveMath/MoveMath.*`, `GroundMoveMath.cpp`, `HoverMoveMath.cpp`, `ShipMoveMath.cpp`, `rts/Sim/MoveTypes/MoveDefHandler.*`, `rts/Map/ReadMap.*`, `rts/Map/MapInfo.*`, `rts/Sim/Misc/ModInfo.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

`CMoveMath` — набор статических функций, отвечающих на два вопроса: «какова скорость юнита с данным `MoveDef` на клетке (x,z)?» и «какие объекты/клетки блокируют футпринт?». Статус обзора `VERIFIED_SOURCE`.

## `GetPosSpeedMod`: скорость на клетке

`CMoveMath::GetPosSpeedMod(moveDef, xSquare, zSquare[, moveDir])` ([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L80-L142)):

- Границы: `xSquare >= mapDims.mapx || zSquare >= mapDims.mapy` → `0.0f`.
- Высота берётся из `maxHeightMapSynced[x + z*mapx]` (**полная** клеточная сетка), а уклон и тип местности — из `slopeMap`/`typeMap` половинного разрешения: `hmapIdx = (x>>1) + (z>>1)*hmapx`. `hmapx = mapx/2`, `hmapy = mapy/2`.
- `tt = mapInfo->terrainTypes[typeMap[hmapIdx]]`; итоговый множитель = `SpeedMod(moveDef, height, slope) * tt.{tank,kbot,hover,ship}Speed` ([MapInfo.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.h#L50-L60), [ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L171-L176)).
- Направленная версия (`moveDir` — единичный вектор XZ) использует `centerNormals2DSynced[x + z*mapx]`; `dirSlopeMod = -moveDir.dot(sqrNormal)` (положительно для подъёма, отрицательно для спуска) ([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L122-L137)). `dirSlopeMod` учитывается только при `MoveDef.allowDirectionalPathing` (HAPFS; в QTPFS флаг снимается) ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L514-L520), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L169-L176)).

### Формулы по классам

| Класс | Условие непроходимости | Множитель скорости | Источник |
|---|---|---|---|
| `Tank`, `KBot` | `slope > maxSlope` или `-height > depth` (`depth = maxWaterDepth`) → `0` | `1/(1 + slope*slopeMod) * (height<0 ? waterDamageCost : 1) * GetDepthMod(height) * tt.tankSpeed/kbotSpeed` | [GroundMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L29) |
| `Tank`, `KBot` (направленный) | те же условия | `1/(1 + max(0, slope*dirSlopeMod)*slopeMod) * ...` — спуск не ускоряет | [GroundMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L31-L53) |
| `Hover` | на воде (`height<0`): `noHoverWaterMove`? `0 : 1`; на суше: `slope > maxSlope → 0` | `1/(1 + slope*slopeMod)` (или `max(0, slope*dirSlopeMod)` для направленного) | [HoverMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/HoverMoveMath.cpp#L12-L38) |
| `Ship` | `-height < depth` (`depth = minWaterDepth`) → `0` | `1` (уклон не учитывается); направленный: `height >= 0` или (`dirSlopeMod >= 0 && -height < depth`) → `0` | [ShipMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp#L11-L29) |

- `maxSlope` в `MoveDef` хранится как `1 - cos(clamp(deg, 0, 60) * 1.5)`, т.е. диапазон `[0, 1]` (60° → `1 - cos(90°) = 1`). `slopeMap` также хранит `1 - cos(угла)` (или аналогично нормализованный уклон) ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L84-L95), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L760-L780)).
- `slopeMod` по умолчанию `4/(maxSlope + 0.001)`: при `maxSlope≈1` → ~4.0; при `maxSlope≈0` (очень малый угол) → ~4000 ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L273-L284)).
- `waterDamageCost` и `noHoverWaterMove` задаются один раз при загрузке MoveDef'ов по `mapInfo->water.damage`: `waterDamageCost = damage >= 1e3 ? 0 : 1/(1 + damage*0.1)`, `noHoverWaterMove = damage >= 1e4` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L158-L163), [MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L18-L19)).

### `GetDepthMod`

`MoveDef::GetDepthMod(height)` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L744-L771)):

```text
if (height > -minHeight) return 1.0        // minHeight default 0 → для height >= 0
if (height < -maxHeight) return 0.0        // maxHeight default FLT_MAX
depth = -height
scale = clamp(a*depth^2 + b*depth + c, 0.01, maxScale)
return 1.0 / scale
```

Где `a = quadraticCoeff` (0), `b = linearCoeff` (0.1 или legacy `depthMod`), `c = constantCoeff` (1.0), `maxScale = maxScale` (`FLT_MAX`), `minHeight`=0, `maxHeight`=`FLT_MAX`. Если `scale < 1` — ускорение (например, при `b=0.1` глубина 5 даёт `scale=1.5` → замедление `0.667`); `minScale=0.01` ограничивает ускорение сверху `100×` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L219-L234), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L744-L771)).

## `BlockTypes` и блокировочная карта

`CMoveMath::BlockTypes` ([MoveMath.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.h#L62-L70)):

| Бит | Значение | Когда выставляется (`ObjectBlockType`) |
|---:|---|---|
| `BLOCK_NONE = 0` | не блокирует | `IsNonBlocking` true; иммобильный, но crushable (не `CrushResistant`) |
| `BLOCK_MOVING = 1` | движущийся юнит | `u->IsMoving()` |
| `BLOCK_MOBILE = 2` | простаивающий мобильный | `u->IsIdle()` |
| `BLOCK_MOBILE_BUSY = 4` | занятый (с приказами), неподвижный | не idle, не push-resistant |
| `BLOCK_STRUCTURE = 8` | статическое препятствие | immobile и `CrushResistant`, либо push-resistant неподвижный юнит |
| `BLOCK_IMPASSABLE = 24` (`16\|8`) | рельеф/граница непроходимы | возвращает `IsBlocked`, если `GetPosSpeedMod == 0`; также выход за границы карты |

`ObjectBlockType` ([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L295-L320)):

- `IsNonBlocking(collidee, collider)` → `BLOCK_NONE`.
- `collidee->immobile`: `CrushResistant(*colliderMD, collidee) ? BLOCK_STRUCTURE : BLOCK_NONE` (то, что можно раздавить, не блокирует).
- мобильный: `IsMoving()` → `BLOCK_MOVING`; иначе `moveType->IsPushResistant()` → `BLOCK_STRUCTURE`; иначе `IsIdle()` → `BLOCK_MOBILE`, иначе `BLOCK_MOBILE_BUSY`.

`CrushResistant` = `!HasCollidableStateBit(CSTATE_BIT_SOLIDOBJECTS)` → `false`; `!crushable` → `true`; `crushResistance > colliderMD.crushStrength` → `true`; иначе `false` ([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L209-L218)).

### `IsNonBlocking`: вода, подлодки, высота

([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L220-L293)):

- Всегда не блокирует: сам collider, нет `CSTATE_BIT_SOLIDOBJECTS`, вне границ карты (`!pos.IsInBounds()`), `!IsBlocking()`.
- Если `!collider->IsHeightChecksEnabled()` (например, `overrideUnitWaterline=false`):
  - collider — подлодка (`moveDef->isSubmarine`): блокирует только если collidee не под водой и не подлодка (`return (!collidee->IsUnderWater() && !collideeIsSub)`);
  - collider — амфибия (`followGround`): блокирует всё (`return false`);
  - иначе (Hover/Ship): блокируют только подводные/подлодки (`IsUnderWater() || collideeIsSub`).
- Если height checks включены и оба в воде: если `collider.pos.y + colliderHeight < collidee.pos.y` или наоборот — не блокирует (проход под/над). `colliderHeight` = `moveDef->height` или `fabs(unit->height)`. Иначе блокирует.
- Вне воды — всегда блокирует (если прошли предыдущие проверки).

Комментарий в коде отмечает, что возможны клиппинги (`PARTIAL`): для полной 3D-точности нужна высота юнита-владельца, но path-estimator может работать без него (виртуальный `CheckCollisionQuery` с `moveDef`).

## Футпринт и проверки клеток

- Футпринт `MoveDef`: `xsize/zsize` — нечётные размеры в клетках heightmap, `xsizeh = xsize>>1`, `zsizeh = zsize>>1`; центр клетки — единственная центральная клетка. `CalcFootPrintMinExteriorRadius`/`MaxInteriorRadius`/`AxisStretchFactor` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L308-L322), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L736-L741)).
- `IsBlockedNoSpeedModCheck(moveDef, x, z, collider, thread)` вызывает `RangeIsBlocked(x-xsizeh..x+xsizeh, z-zsizeh..z+zsizeh)` (шаг 2 клетки по `FOOTPRINT_XSTEP/ZSTEP`), т.е. проверяется каждая вторая клетка футпринта; коллизии с объектами берутся из `GroundBlockingObjectMap` ([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L144-L207), [MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L21-L22), [MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L340-L393)).
- `IsBlocked(moveDef, x, z, collider)` = `GetPosSpeedMod(...) == 0 ? BLOCK_IMPASSABLE : IsBlockedNoSpeedModCheck(...)` ([MoveMath.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.h#L123-L140)).
- `MoveDef::TestMoveSquareRange(collider, rangeMins, rangeMaxs, testMoveDir, testTerrain=true, testObjects=true, centerOnly=false, ...)`:
  - Проходит все клетки футпринта (`x++`, `z++`) — проверка terrain (с directional при `allowDirectionalPathing`): каждый `speedMod > 0`, иначе провал; возвращает `minSpeedMod` через указатель.
  - Если `testTerrain` не задан, проверяет только объекты; если `testObjects` — `RangeIsBlocked` должен не содержать `BLOCK_STRUCTURE` (мобильные юниты не блокируют).
  - Возвращает `true`, если клетка (с учётом футпринта) проходима; `maxBlockBit` — накопленные биты ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L624-L683)).
- `MoveDef::DoRawSearch` (используется HAPFS raw path и `CanSetNextWayPoint` в GroundMoveType): двойной проход Брезенхэма от старта к цели и от цели к старту, проверяет `GetPosSpeedMod > modInfo.pfRawMoveSpeedThreshold` (default 0) и объекты (при `testObjects`), учитывает `goalRadius`, `exitOnly`-зоны (нельзя входить в exit-only, если не начал в ней) ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L351-L590)).
- `MoveDef::TestMoveSquare` (одиночная клетка) — обёртка над `TestMoveSquareRange`; вызывается в `CGroundMoveType` для проверки цели/застревания ([MoveDefHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L60-L84), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L985), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2543-L2548)).
- `TestMovePositionForObjects`: проверяет `RangeIsBlockedTempNum` без `BLOCK_STRUCTURE`, а также `RangeHasExitOnly` (если collider не в exit-only) ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L685-L716)).

### Exit-only зоны (factory yardmap)

- `ObjectCollisionMapHelper`/`RangeHasExitOnly` проверяют клетки yardmap фабрик, помеченные как exit-only: юнит, находящийся в такой зоне, может из неё выйти, но не может войти в неё снаружи ([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L488-L494), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L565-L576), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L718-L733)).
- QTPFS `QTNode::UpdateExitOnly` дробит узлы на границе exit-only/обычных клеток ([QTPFS/Node.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.cpp#L625-L657)).

## Где `CMoveMath` используется

- `CGroundMoveType::ChangeSpeed` — множитель скорости (`GetPosSpeedMod(*md, owner->pos, flatFrontDir)`) ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1310-L1322)).
- `CGroundMoveType::HandleObjectCollisions`/`GetObstacleAvoidanceDir`/`HandleFeatureCollisions` — `IsNonBlocking`, `CrushResistant` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1910-L1914), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2841-L2842), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3040-L3045)).
- HAPFS `CPathEstimator`/`CPathFinder` — `GetPosSpeedMod`/`SquareIsBlocked`/`RangeIsBlocked` при расчёте стоимости вершин и блоков ([HAPFS/PathEstimator.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathEstimator.cpp#L486-L502), [HAPFS/PathFinder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathFinder.cpp#L380-L412)).
- QTPFS `NodeLayer`/`QTNode::Update` — средняя стоимость узла по `GetPosSpeedMod`, блокировки, water/exit-only ([QTPFS/NodeLayer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/NodeLayer.cpp#L40-L48), [QTPFS/Node.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.cpp#L598-L621)).

## Ограничения и тонкости

- `GetPosSpeedMod` не проверяет объекты/блокировочную карту — только рельеф (`maxHeightMap`, `slopeMap`, `typeMap`). Это подчёркнуто комментарием в `MoveDef::DoRawSearch` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L531-L533)).
- `GetPosSpeedMod` использует `maxHeightMap` (максимум по углам клетки), а не `centerHeightMap`; поэтому «реальная» высота под юнитом и проходимость клетки могут немного различаться (`PARTIAL`, по коду).
- `TypeMap`/`slopeMap` имеют половинное разрешение относительно клеток heightmap: две соседние клетки могут использовать один и тот же уклон/тип (`VERIFIED_SOURCE` по индексации `x>>1`/`hmapx`).
- `Hover` на воде полностью игнорирует уклон/глубину (кроме `noHoverWaterMove` при `water.damage >= 1e4`); `Ship` игнорирует уклон и глубину кроме `minWaterDepth`; `Tank/KBot` могут иметь `depth = maxWaterDepth` и `depthModParams`.
- `waterDamageCost`/`noHoverWaterMove` — статические глобальные переменные, вычисляются один раз при `MoveDefHandler::Init`; изменение `mapInfo.water.damage` во время игры не пересчитывает их (`PARTIAL` — `mapInfo` обычно статичен, но `SetWaterParams` меняет визуал, не эти поля).
- `CrushResistant` учитывает `CSTATE_BIT_SOLIDOBJECTS`: объект, у которого отключены коллизии (например, `SetUnitBlocking(..., false, ...)`), не блокирует путь и может быть раздавлен (`VERIFIED_SOURCE`).
- `TestMoveSquareRange` проверяет **каждую** клетку футпринта (`x++,z++`), в то время как `ObjectBlockType`-проверки в `RangeIsBlocked*`/`IsBlockedNoSpeedModCheckDiff` идут с шагом 2 клетки (`FOOTPRINT_XSTEP=2`) — это может давать разные результаты для промежуточных клеток (`VERIFIED_SOURCE` по коду, `PARTIAL` по последствиям для нечётных футпринтов).
- `allowDirectionalPathing` влияет только на скорость/стоимость в HAPFS; в QTPFS он принудительно выключен, поэтому `GetPosSpeedMod` без `moveDir` (`allowDirectionalPathing` игнорируется QTPFS).
