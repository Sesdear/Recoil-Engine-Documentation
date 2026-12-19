# Pieces, иерархия, LOD и collision volumes

**Статус:** `VERIFIED_SOURCE` по `3DModel.hpp`, `3DModelPiece.*`, `LocalModel*`, `LuaSyncedRead/Ctrl.cpp`, `LuaObjectRendering.cpp`, `LuaObjectDrawer.cpp`.

## Piece (часть) модели

Piece — узел иерархии модели с собственными вершинами/индексами и локальным смещением относительно родителя. В S3DModel после загрузки части лежат в плоском списке `pieceObjects`, корень всегда `pieceObjects[0]` (`S3DModel::GetRootPieceIndex() == 0`), а также связаны указателями `parent`/`children` ([3DModel.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModel.hpp), [3DModelPiece.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelPiece.hpp)).

### Порядок в `pieceObjects` (FlattenPieceTree)

DFS pre-order: корень, затем поддерево первого ребёнка целиком, затем второго и т.д. ([3DModel.cpp:96-120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModel.cpp#L96-L120)). Этот порядок используется для индексации pieces в Lua (индексы Lua 1-based: `pieceIndex = flatIndex + 1`), для `boneIDs` в VBO/SSBO и для `S3DModelVAO` buffers.

Пример (из [s3o-tools.md](s3o-tools.md)): `base → turret → {barrel, antenna}` даёт `[base, turret, barrel, antenna]`.

### Данные, которые хранит S3DModelPiece

| Поле | Назначение |
| --- | --- |
| `name` | имя piece (для S3O — из NUL-строки; для Assimp/glTF — имя ноды) |
| `children`, `parent` | иерархия |
| `offset` | локальное смещение относительно родителя |
| `goffset` | суммарное смещение в model space (у S3O/3DO считается при парсинге как сумма `offset`; у Assimp/glTF учитываются rest-трансформы через `SetPieceMatrices`) |
| `scale` | равномерный масштаб (только Assimp/glTF; S3O = 1) |
| `bakedTransform` | baked rest-поворот (Assimp/glTF; у S3O отсутствует) |
| `bposeTransform` | bind-pose трансформ, включая baked rotations; заполняется `S3DModel::SetPieceMatrices()` |
| `mins`, `maxs` | локальный AABB геометрии piece |
| `colvol` | collision volume piece (вычисляется/переопределяется) |
| `vertices`, `indices` | геометрия piece (для 3DO индексы собираются в `PostProcessGeometry`) |
| `shatterParts`, `shatterIndices` | до 2 вариантов × до 10 частей для shatter/flying pieces |
| `vertIndex`, `indxStart`, `indxCount` | диапазоны в глобальных VBO |

### Локальные и глобальные координаты, преобразования

- S3O/3DO: у piece есть только перенос. `goffset = piece->offset + parent->goffset`, глобальные матрицы — переносы.
- Assimp/glTF: piece может иметь `bakedTransform` (rest-поворот/масштаб) и `scale`; `ComposeTransform` применяет порядок `T * R_baked * R_script * S` ([3DModelPiece.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelPiece.hpp), [3DModelPiece.cpp:193-211](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelPiece.cpp#L193-L211)).
- В рантайме у каждого объекта/юнита создаётся `LocalModel` (`LocalModelPiece` на каждый кусок): скриптовые `pos/rot/scale`, интерполяция `prevModelSpaceTra`/`modelSpaceTra`, видимость `scriptSetVisible`, блокировка анимаций (`blockScriptAnims`) при `SetUnitPieceMatrix` ([LocalModel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModel.cpp), [LocalModelPiece.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModelPiece.cpp)).
- `Scale` в S3O отсутствует; если модель в S3O должна быть больше/меньше, масштабируйте вершины и смещения.

### Точка выстрела/испускания (`GetEmitPos`, `GetEmitDir`)

Базовая реализация `S3DModelPiece` ([3DModelPiece.cpp:65-80](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelPiece.cpp#L65-L80)):

- `GetEmitPos()`: 0 вершин или 1 вершина → `(0,0,0)`; иначе позиция вершины 0.
- `GetEmitDir()`: 0 вершин → `FwdVector (0,0,1)`; 1 вершина → позиция вершины 0; иначе `vertex[1] - vertex[0]`.
- 3DO переопределяет `emitPos/emitDir` при парсинге.

## Имена и обращение к pieces из Lua

Lua-индексы pieces **1-based**. `Spring.GetUnitPieceInfo` возвращает таблицу с полями (реализация `GetSolidObjectPieceInfoHelper`, [LuaSyncedRead.cpp:8824-8889](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8824-L8889)):

| Поле | Смысл |
| --- | --- |
| `name` | имя piece |
| `parent` | имя родителя или `"[null]"` для корня |
| `children` | массив имён детей |
| `isEmpty` | `!HasGeometryData()` (в комментарии-классе ошибочно указано `empty`; фактически код кладёт `isEmpty`) |
| `min`, `max` | локальные `mins/maxs` piece |
| `offset` | локальный `offset` piece (не глобальная позиция!) |

Основные функции (Lua API сгенерирован в [docs/lua-api/namespaces/spring.md](../lua-api/namespaces/spring.md)):

| Функция | Назначение |
| --- | --- |
| `Spring.GetModelRootPiece(modelName)` / `GetModelPieceList(modelName)` / `GetModelPieceMap(modelName)` | индексация pieces модели по имени файла/модели |
| `Spring.GetUnitRootPiece(unitID)`, `GetUnitPieceList`, `GetUnitPieceMap`, `GetUnitPieceInfo`, `GetUnitPiecePosDir`, `GetUnitPiecePosition`, `GetUnitPieceDirection`, `GetUnitPieceMatrix` | доступ к pieces юнита |
| `Spring.GetFeatureRootPiece`, `GetFeaturePieceList/Map/Info/PosDir/Position/Direction/Matrix` | аналогично для features |
| `Spring.SetUnitPieceParent(unitID, AlteredPiece, ParentPiece)` | переподчинение в рантайме; root менять нельзя; ошибки — Lua error ([LuaSyncedCtrl.cpp:3829-3868](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3829-L3868)) |
| `Spring.SetUnitPieceMatrix(unitID, pieceNum, matrix[16])` | локальная (parent-relative) матрица; при ненулевой rot/trans части блокируются script-анимации до передачи нулевой матрицы; Feature-аналог `SetFeaturePieceMatrix` |
| `Spring.SetUnitPieceVisible(unitID, pieceIndex, visible)` | видимость piece; Feature-аналог |
| `Spring.SetUnitPieceCollisionVolumeData(...)`, `SetFeaturePieceCollisionVolumeData(...)` | переопределение collision volume piece (см. ниже) |
| `Spring.SetUnitNanoPieces(builderID, pieces)` / `GetUnitNanoPieces(unitID)` | pieces, из которых строятся nano particles |
| `Spring.SetPieceProjectileParams(projID, ...)` / `GetPieceProjectileParams` | параметры piece-снарядов (shatter/flying pieces) |
| `Spring.GetUnitLastAttackedPiece(unitID)`, `GetFeatureLastAttackedPiece(featureID)`, `GetPieceProjectileName(projID)` | диагностика/идентификация piece |

Не путайте `GetUnitPieceInfo` (статические данные формы) с `GetUnitPiecePosition` (текущая мировая позиция local piece с учётом анимации) и `gl.UnitPiece*` (рендер piece в OpenGL).

## Collision volumes и bounding

- **Модель (`S3DModel`)**: `mins/maxs` — объединение `piece->goffset + piece->mins/maxs` по всем pieces; `CalcDrawRadius = |maxs-mins|/2`, `CalcDrawHeight = maxs.y - mins.y`, `CalcDrawMidPos = (maxs+mins)/2` ([3DModel.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModel.hpp), [S3OParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp)).
- **Piece (S3O/3DO)**: `SetMinMaxExtends()` считает локальный AABB по вершинам; затем создаётся `CollisionVolume('b','z', piece->maxs - piece->mins, (piece->maxs + piece->mins) * 0.5f)` — box с размерами и центром локального AABB ([S3OParser.cpp:152-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L152-L166)). В S3O collision data не сериализуется (`collisionData` = 0).
- **LocalModel** (рантайм): `UpdateBoundingVolume()` берёт 8 углов `piece->mins/maxs`, трансформирует их текущей модель-пространственной матрицей piece и строит общий `boundingVolume` (`GetDrawRadius()` используется для culling/иконок/выделения) ([LocalModel.cpp:110-160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModel.cpp#L110-L160)).
- **Lua-переопределение**: `Spring.SetUnitPieceCollisionVolumeData(unitID, pieceIndex, enable, scaleX, scaleY, scaleZ, offsetX, offsetY, offsetZ, volumeType?, primaryAxis?)`; чтение — `Spring.GetUnitPieceCollisionVolumeData(unitID, pieceIndex)` (1-based индекс; возвращает scale/offset/volumeType/testType/primaryAxis/disabled). Типы: `COLVOL_TYPE_DISABLED=-1`, `ELLIPSOID=0`, `CYLINDER=1`, `BOX=2`, `SPHERE=3`; оси `X=0,Y=1,Z=2` (см. комментарий в [LuaSyncedCtrl.cpp:3889-3930](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3889-L3930)). Для feature-версии `SetFeaturePieceCollisionVolumeData` порядок аргументов в C++ отличается (Axis, volumeType, primaryAxis — см. сигнатуру в Lua API).
- **Модельные/юнитовые collision volumes**: `UnitDef`/`FeatureDef` и `Spring.SetUnitCollisionVolumeData` задают collision volume объекта отдельно от piece collision volumes; модель влияет на `radius/height/midpos` и `LocalModel` bounds.

## LOD (Level of Detail)

В S3O/3DO/glTF/Assimp **нет** встроенных уровней геометрии модели. LOD в Recoil — это runtime-механизм Lua ObjectRendering поверх одного `LocalModel`:

- `LocalModel::SetLODCount(count)` (вызывается из `LuaObjectDrawer::SetObjectLOD` при `Spring.UnitRendering.SetLODCount(objectID, lodCount)` / `FeatureRendering.SetLODCount`) создаёт `lodCount` уровней; `lodCount` ограничен `min(1024, arg)` в `LuaObjectRendering.cpp` ([LuaObjectRendering.cpp:140-165](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L140-L165), [LocalModel.cpp:40-47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModel.cpp#L40-L47)).
- `Spring.UnitRendering.SetLODLength(objectID, lodLevel, length)` — порог в length-per-pixel (во внутренней метрике `CalcCurrentLOD`: цикл уменьшает `lastLOD`, пока `lastLOD != 0 && lodDist * globalLODFactor <= lodLengths[lastLOD]`; по умолчанию `lodLengths = -1`, поэтому остаётся `lastLOD = lodCount-1`); `SetLODDistance` пересчитывает расстояние с коэффициентом `0.0010786811520132682f` (45° FOV, 1024×768) ([LuaObjectRendering.cpp:167-215](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L167-L215), [LuaObjectMaterial.h:115-150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectMaterial.h#L115-L150)). `lodLevel` в Lua 1-based.
- `Spring.UnitRendering.SetPieceList(objectID, lodLevel, piece, displayListID?)` — задаёт display list для piece на уровне LOD (без списка рисуется оригинальная геометрия); Feature-аналог есть.
- `Spring.UnitRendering.GetLODCount(objectID)` → `lodCount, currentLOD`.
- Материалы на LOD: `SetMaterial(objectID, lodLevel, materialName, matRef/table)`, `SetMaterialLastLOD`, `SetMaterialDisplayLists` (см. [materials/index.md](../materials/index.md)).
- Глобальные множители LOD: `LODScale`, `LODScaleShadow`, `LODScaleReflection`, `LODScaleRefraction` (default 1.0) читаются в `LuaObjectDrawer::ReadLODScales` ([LuaObjectDrawer.cpp:37-41, 300-325](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/LuaObjectDrawer.cpp#L37-L41)).
- Отдельно от LOD есть переключение модель/иконка по расстоянию и экрану (`UnitIconDist`, `UnitIconsAsUI`, `UnitIconScaleUI` и др.); иконки — не LOD геометрии модели.

## Материалы и отрисовка

- По умолчанию объект рисуется стандартным шейдером движка (GL4 или legacy GLSL), выбор — по `model.type` (`3DO`/`S3O`/`ASS`) через `CModelDrawerHelper`. Для S3O/ASS текстуры — пара из `S3OTextureHandler` (`S3O`/`ASS` shader helper), для 3DO — 3DO-атлас.
- Кастомные материалы задаются через `Spring.UnitRendering.SetMaterial`/`FeatureRendering.SetMaterial` по имени типа (`"opaque"`, `"alpha"`, `"opaque_reflect"`, `"alpha_reflect"`, `"shadow"`), LOD и material table; см. [materials/index.md](../materials/index.md).
- Для кастомной отрисовки используется `Spring.UnitRendering.SetUnitLuaDraw(unitID, true)` (и Feature/Projectile варианты) + callin `DrawUnit`/`DrawFeature`; движок пропускает стандартную модель, Lua может вызвать `gl.Unit`, `gl.UnitRaw`, `gl.UnitPiece*`, `gl.UnitShape` и т.п.
- При `AllowDeferredModelRendering` (default false) и активном GBuffer модели могут рисоваться в deferred pass с GBuffer-аттачами; см. [rendering/pipeline.md](../rendering/pipeline.md).

## Диагностика

- `Spring.UnitRendering.Debug(objectID)` / `Spring.FeatureRendering.Debug(objectID)` — печатает LOD/материалы/бины в лог ([LuaObjectRendering.cpp:700-760](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L700-L760)).
- `Spring.GetUnitPieceInfo` и `Spring.GetUnitPieceList` — статические имена/локальные bounds/offset.
- Для S3O — [s3o-tools.md](s3o-tools.md) (`info`, `validate`), для glTF — проверка `model.vertexColor` и логов `GLTF model ... has no TANGENT`.

## Связанные разделы

- [Модели и пайплайн](index.md)
- [S3O — спецификация](s3o-spec.md)
- [Форматы моделей](supported-formats.md)
- [glTF/GLB](gltf.md)
- [Материалы](../materials/index.md)
- [Culling, LOD, instancing](../rendering/culling-lod-instancing.md)
