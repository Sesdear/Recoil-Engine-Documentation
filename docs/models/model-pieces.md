# Pieces, иерархия, LOD и collision volumes

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `3DModel.hpp`, `3DModelPiece.*`, `LocalModel*`, `LuaSyncedRead/Ctrl.cpp`, `LuaObjectRendering.cpp`, `LuaObjectDrawer.cpp`.

Страница объясняет, из чего состоит модель на уровне движка: **pieces** (части), их иерархия и индексация, доступ из Lua, collision volumes, LOD и материалы. Она нужна, если вы пишете Lua-скрипт, работаете с частями модели или настраиваете отрисовку/LOD.

## Что такое piece

**Piece** (часть модели) — узел иерархии модели с собственными вершинами/индексами и локальным смещением относительно родителя. В `S3DModel` после загрузки части лежат в плоском списке `pieceObjects`, корень всегда `pieceObjects[0]` (`S3DModel::GetRootPieceIndex() == 0`), а также связаны указателями `parent`/`children`.

### Порядок в `pieceObjects` (FlattenPieceTree)

DFS pre-order: корень, затем поддерево первого ребёнка целиком, затем второго и т. д. Этот порядок используется для индексации pieces в Lua (индексы Lua 1-based: `pieceIndex = flatIndex + 1`), для `boneIDs` в VBO/SSBO и для `S3DModelVAO` buffers.

Пример: `base → turret → {barrel, antenna}` даёт `[base, turret, barrel, antenna]`.

### Данные, которые хранит piece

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
- Assimp/glTF: piece может иметь `bakedTransform` (rest-поворот/масштаб) и `scale`; `ComposeTransform` применяет порядок `T * R_baked * R_script * S`.
- В рантайме у каждого объекта/юнита создаётся `LocalModel` (`LocalModelPiece` на каждый кусок): скриптовые `pos/rot/scale`, интерполяция `prevModelSpaceTra`/`modelSpaceTra`, видимость `scriptSetVisible`, блокировка анимаций (`blockScriptAnims`) при `SetUnitPieceMatrix`.
- `Scale` в S3O отсутствует; если модель в S3O должна быть больше/меньше, масштабируйте вершины и смещения.

### Точка выстрела/испускания (`GetEmitPos`, `GetEmitDir`)

Базовая реализация `S3DModelPiece`:

- `GetEmitPos()`: 0 вершин или 1 вершина → `(0,0,0)`; иначе позиция вершины 0.
- `GetEmitDir()`: 0 вершин → `FwdVector (0,0,1)`; 1 вершина → позиция вершины 0; иначе `vertex[1] - vertex[0]`.
- 3DO переопределяет `emitPos/emitDir` при парсинге.

## Имена и обращение к pieces из Lua

Lua-индексы pieces **1-based**. `Spring.GetUnitPieceInfo` возвращает таблицу с полями:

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
| `Spring.SetUnitPieceParent(unitID, AlteredPiece, ParentPiece)` | переподчинение в рантайме; root менять нельзя; ошибки — Lua error |
| `Spring.SetUnitPieceMatrix(unitID, pieceNum, matrix[16])` | локальная (parent-relative) матрица; при ненулевой rot/trans части блокируются script-анимации до передачи нулевой матрицы; Feature-аналог `SetFeaturePieceMatrix` |
| `Spring.SetUnitPieceVisible(unitID, pieceIndex, visible)` | видимость piece; Feature-аналог |
| `Spring.SetUnitPieceCollisionVolumeData(...)`, `SetFeaturePieceCollisionVolumeData(...)` | переопределение collision volume piece (см. ниже) |
| `Spring.SetUnitNanoPieces(builderID, pieces)` / `GetUnitNanoPieces(unitID)` | pieces, из которых строятся nano particles |
| `Spring.SetPieceProjectileParams(projID, ...)` / `GetPieceProjectileParams` | параметры piece-снарядов (shatter/flying pieces) |
| `Spring.GetUnitLastAttackedPiece(unitID)`, `GetFeatureLastAttackedPiece(featureID)`, `GetPieceProjectileName(projID)` | диагностика/идентификация piece |

Не путайте `GetUnitPieceInfo` (статические данные формы) с `GetUnitPiecePosition` (текущая мировая позиция local piece с учётом анимации) и `gl.UnitPiece*` (рендер piece в OpenGL).

## Collision volumes и bounding

- **Модель (`S3DModel`)**: `mins/maxs` — объединение `piece->goffset + piece->mins/maxs` по всем pieces; `CalcDrawRadius = |maxs-mins|/2`, `CalcDrawHeight = maxs.y - mins.y`, `CalcDrawMidPos = (maxs+mins)/2`.
- **Piece (S3O/3DO)**: `SetMinMaxExtends()` считает локальный AABB по вершинам; затем создаётся `CollisionVolume('b','z', piece->maxs - piece->mins, (piece->maxs + piece->mins) * 0.5f)` — box с размерами и центром локального AABB. В S3O collision data не сериализуется (`collisionData` = 0).
- **LocalModel** (рантайм): `UpdateBoundingVolume()` берёт 8 углов `piece->mins/maxs`, трансформирует их текущей модель-пространственной матрицей piece и строит общий `boundingVolume` (`GetDrawRadius()` используется для culling/иконок/выделения).
- **Lua-переопределение**: `Spring.SetUnitPieceCollisionVolumeData(unitID, pieceIndex, enable, scaleX, scaleY, scaleZ, offsetX, offsetY, offsetZ, volumeType?, primaryAxis?)`; чтение — `Spring.GetUnitPieceCollisionVolumeData(unitID, pieceIndex)` (1-based индекс; возвращает scale/offset/volumeType/testType/primaryAxis/disabled). Типы: `COLVOL_TYPE_DISABLED=-1`, `ELLIPSOID=0`, `CYLINDER=1`, `BOX=2`, `SPHERE=3`; оси `X=0,Y=1,Z=2`. Для feature-версии `SetFeaturePieceCollisionVolumeData` порядок аргументов в C++ отличается (Axis, volumeType, primaryAxis — см. сигнатуру в Lua API).
- **Модельные/юнитовые collision volumes**: `UnitDef`/`FeatureDef` и `Spring.SetUnitCollisionVolumeData` задают collision volume объекта отдельно от piece collision volumes; модель влияет на `radius/height/midpos` и `LocalModel` bounds.

Пример настройки collision volume части из synced-кода (при необходимости увеличить зону попадания башни):

```lua
local pieceIndex = Spring.GetUnitPieceMap(unitID).turret
local volType = Spring.GetUnitPieceCollisionVolumeData(unitID, pieceIndex)
Spring.SetUnitPieceCollisionVolumeData(unitID, pieceIndex,
    true,                   -- enable
    1.2, 1.2, 1.2,          -- scale XYZ
    0, 4, 0,                -- offset XYZ
    2,                      -- volumeType: 2 = BOX
    nil)                    -- primaryAxis (по умолчанию не задан)
```

## LOD (Level of Detail)

В S3O/3DO/glTF/Assimp **нет** встроенных уровней геометрии модели. LOD в Recoil — это runtime-механизм Lua ObjectRendering поверх одного `LocalModel`:

- `LocalModel::SetLODCount(count)` (вызывается из `LuaObjectDrawer::SetObjectLOD` при `Spring.UnitRendering.SetLODCount(objectID, lodCount)` / `FeatureRendering.SetLODCount`) создаёт `lodCount` уровней; `lodCount` ограничен `min(1024, arg)`.
- `Spring.UnitRendering.SetLODLength(objectID, lodLevel, length)` — порог в length-per-pixel (во внутренней метрике `CalcCurrentLOD`: цикл уменьшает `lastLOD`, пока `lastLOD != 0 && lodDist * globalLODFactor <= lodLengths[lastLOD]`; по умолчанию `lodLengths = -1`, поэтому остаётся `lastLOD = lodCount-1`); `SetLODDistance` пересчитывает расстояние с коэффициентом `0.0010786811520132682f` (45° FOV, 1024×768). `lodLevel` в Lua 1-based.
- `Spring.UnitRendering.SetPieceList(objectID, lodLevel, piece, displayListID?)` — задаёт display list для piece на уровне LOD (без списка рисуется оригинальная геометрия); Feature-аналог есть.
- `Spring.UnitRendering.GetLODCount(objectID)` → `lodCount, currentLOD`.
- Материалы на LOD: `SetMaterial(objectID, lodLevel, materialName, matRef/table)`, `SetMaterialLastLOD`, `SetMaterialDisplayLists` (см. [materials/index.md](../materials/index.md)).
- Глобальные множители LOD: `LODScale`, `LODScaleShadow`, `LODScaleReflection`, `LODScaleRefraction` (default 1.0) читаются в `LuaObjectDrawer::ReadLODScales` ([LuaObjectDrawer.cpp:37-41, 300-325](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/LuaObjectDrawer.cpp#L37-L41)).
- Отдельно от LOD есть переключение модель/иконка по расстоянию и экрану (`UnitIconDist`, `UnitIconsAsUI`, `UnitIconScaleUI` и др.); иконки — не LOD геометрии модели.

## Материалы и отрисовка

- По умолчанию объект рисуется стандартным шейдером движка (GL4 или legacy GLSL), выбор — по `model.type` (`3DO`/`S3O`/`ASS`) через `CModelDrawerHelper`. Для S3O/ASS текстуры — пара из `S3OTextureHandler` (`S3O`/`ASS` shader helper), для 3DO — 3DO-атлас.
- Кастомные материалы задаются через `Spring.UnitRendering.SetMaterial`/`FeatureRendering.SetMaterial` по имени типа (`"opaque"`, `"alpha"`, `"opaque_reflect"`, `"alpha_reflect"`, `"shadow"`), LOD и material table; см. [materials/index.md](../materials/index.md).
- Для кастомной отрисовки используется `Spring.UnitRendering.SetUnitLuaDraw(unitID, true)` (и Feature/Projectile варианты) + callin `DrawUnit`/`DrawFeature`; движок пропускает стандартную модель, Lua может вызвать `gl.Unit`, `gl.UnitRaw`, `gl.UnitPiece*`, `gl.UnitShape` и т. п.
- При `AllowDeferredModelRendering` (default false) и активном GBuffer модели могут рисоваться в deferred pass с GBuffer-аттачами; см. [rendering/pipeline.md](../rendering/pipeline.md).

## Диагностика

- `Spring.UnitRendering.Debug(objectID)` / `Spring.FeatureRendering.Debug(objectID)` — печатает LOD/материалы/бины в лог.
- `Spring.GetUnitPieceInfo` и `Spring.GetUnitPieceList` — статические имена/локальные bounds/offset.
- Для S3O — [s3o-tools.md](s3o-tools.md) (`info`, `validate`), для glTF — проверка `model.vertexColor` и логов `GLTF model ... has no TANGENT`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `piece("turret")` не найден | Имя части другое или ноды glTF дали лишний корень | Вывести `Spring.GetUnitPieceList(unitID)` и `Spring.GetUnitPieceMap(unitID)` |
| Часть вращается вокруг не той точки | Геометрия смещена от origin части | Сделать pivot отдельной частью с offset; вершины относительно origin |
| `SetUnitPieceMatrix` «заморозил» анимацию | Ненулевая матрица блокирует script-анимации | Передать нулевую матрицу, чтобы вернуть управление скрипту |
| LOD не переключается | Не вызван `SetLODCount`, не заданы пороги, или `lastLOD` указывает на последний уровень | Вызвать `SetLODCount`, `SetLODLength`/`SetLODDistance`, проверить `GetLODCount` |
| Collision volume не изменился | Передан неверный `pieceIndex` (нужен 1-based) или `enable=false` | Проверить `GetUnitPieceCollisionVolumeData` и `GetUnitPieceMap` |
| `GetUnitPiecePosition` вернул не то, что ожидалось | Это позиция в пространстве модели, а не мира | Для мировой позиции и направления использовать `GetUnitPiecePosDir` |
| `GetUnitPieceInfo().empty` = nil | Фактическое поле называется `isEmpty` | Использовать `isEmpty` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `S3DModelPiece` (`original`) — исходная геометрия/иерархия: `name`, `parent`, `children`, `offset`, `mins`/`maxs`, `GetEmitPos()/GetEmitDir()`, `HasGeometryData()`.
    - `LocalModel` — контейнер экземпляра модели: `std::vector<LocalModelPiece> pieces`, `GetRoot()`, `UpdateBoundingVolume()`; `LocalModel::CreateLocalModelPieces` обходит дерево `S3DModelPiece` рекурсивно, создавая `LocalModelPiece` (корень первым) с `lModelPieceIndex = scriptPieceIndex = pieces.size() - 1`.
    - `LocalModelPiece` — изменяемое состояние части: `original`, `parent`, `children`, `pos`, `rot`, `scale`, `collisionVolume`, `lodDispLists`, `scriptSetVisible`, `dirty`, индексы.
    - `CUnitScript` — `rootPiece`, `std::vector<LocalModelPiece*> pieces`, `SafeGetPiece(scriptIndex)`, `anims`.
    - `LocalModel::SetLODCount` / `LuaObjectDrawer::SetObjectLOD` (`LuaObjectRendering.cpp:140-165`, `LocalModel.cpp:40-47`), `CalcCurrentLOD` (`LuaObjectRendering.cpp:167-215`, `LuaObjectMaterial.h:115-150`), `LocalModel::Draw()` → `DrawPiecesLOD(currentLOD)` → `LocalModelPiece::DrawLOD(lod)` (`LocalModel.cpp:24-47`, `LocalModelPiece.cpp:278-297`).
    - `LuaObjectDrawer::Debug` (`LuaObjectRendering.cpp:700-760`) печатает LOD/материалы/бины.
    - `SetUnitPieceParent` (`LuaSyncedCtrl.cpp:3829-3868`) проверяет root; `SetUnitPieceCollisionVolumeData` (`LuaSyncedCtrl.cpp:3889-3930`) и `GetSolidObjectPieceInfoHelper` (`LuaSyncedRead.cpp:8824-8889`).
    - `LocalModel::UpdateBoundingVolume` (`LocalModel.cpp:110-160`), `ComposeTransform` (`3DModelPiece.cpp:193-211`), `GetEmitPos/Dir` (`3DModelPiece.cpp:65-80`), `FlattenPieceTree` (`3DModel.cpp:96-120`).

??? info "Источники и проверка достоверности"
    - [3DModel.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModel.hpp), [3DModelPiece.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelPiece.hpp), [3DModelPiece.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelPiece.cpp), [3DModel.cpp:96-120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModel.cpp#L96-L120).
    - [LocalModel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModel.cpp), [LocalModelPiece.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModelPiece.cpp), [LuaSyncedRead.cpp:8824-8889](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8824-L8889), [LuaSyncedCtrl.cpp:3829-3965](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3829-L3965).
    - [S3OParser.cpp:152-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L152-L166) — вычисление AABB/collision volume части.
    - Статус `VERIFIED_SOURCE`; пример Lua-фрагмента — иллюстративный (`DOCUMENTED`).

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Lua/LuaObjectMaterial.h#L115-L150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectMaterial.h#L115-L150)
      - [rts/Lua/LuaObjectRendering.cpp#L140-L165](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L140-L165)
      - [rts/Lua/LuaObjectRendering.cpp#L167-L215](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L167-L215)
      - [rts/Lua/LuaObjectRendering.cpp#L700-L760](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L700-L760)
      - [rts/Lua/LuaSyncedCtrl.cpp#L3829-L3868](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3829-L3868)
      - [rts/Lua/LuaSyncedCtrl.cpp#L3889-L3930](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3889-L3930)
      - [rts/Rendering/Models/3DModelPiece.cpp#L193-L211](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelPiece.cpp#L193-L211)
      - [rts/Rendering/Models/3DModelPiece.cpp#L65-L80](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelPiece.cpp#L65-L80)
      - [rts/Rendering/Models/LocalModel.cpp#L110-L160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModel.cpp#L110-L160)
      - [rts/Rendering/Models/LocalModel.cpp#L40-L47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModel.cpp#L40-L47)

## Связанные разделы

- [Модели и пайплайн](index.md)
- [S3O — спецификация](s3o-spec.md)
- [Форматы моделей](supported-formats.md)
- [glTF/GLB](gltf.md)
- [Материалы](../materials/index.md)
- [Culling, LOD, instancing](../rendering/culling-lod-instancing.md)
- [Анимации: части модели](../animations/model-pieces.md)

## Следующий шаг

Настройте анимацию частей в Lua-скрипте — [Анимации и Unit Scripts](../animations/index.md).
