# Culling, LOD, batching и instancing

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `UnitDrawer*`, `FeatureDrawer*`, `ModelDrawer*`, `LocalModel*`, `3DModelVAO*`, `LuaObjectMaterial.h`, `LuaObjectDrawer.cpp`, `Camera.cpp`.

Страница объясняет, как Recoil отбрасывает невидимые объекты, выбирает LOD и группирует отрисовку моделей. Здесь же ограничения: чего в движке нет (автоматического mesh-LOD, occlusion culling) и как этим пользоваться из Lua.

## Коротко

- **Frustum culling** есть: сфера объекта проверяется против плоскостей фрустума камеры.
- **Occlusion culling** нет; есть эвристики LOS/воды/отражений.
- **Геометрического LOD в файлах моделей нет**: LOD — runtime-механизм `Spring.UnitRendering` (display lists/материалы на LOD) + глобальные `LODScale*`.
- **Инстансинг/multi-draw** работает на GL4-пути (`S3DModelVAO`, `glMultiDrawElementsIndirect`); legacy GLSL и `luaDraw`/display lists рисуют по объекту.
- Сортировки alpha-объектов по глубине нет (кроме иконок/частиц в своих проходах).

## Frustum culling и видимость объектов

- Камера `CCamera::InView(pos, radius)` проверяет сферу против плоскостей фрустума (`inViewPlanesMask`; для shadow-камеры маска без near/far).
- `CUnitDrawerData::UpdateObjectDrawFlags` для каждого юнита (во время `Update`):
  - пропускает `noDraw`, юниты-иконки (`GetIsIcon()`), `IsInVoid()`;
  - проверяет LOS (`LOS_INLOS`) или full-view;
  - проверяет `cam->InView(unit->drawMidPos, unit->GetDrawRadius())` для типов камер:
    - `CAMTYPE_PLAYER` → ставит `SO_OPAQUE_FLAG` или `SO_ALPHAF_FLAG` (если `IsAlpha(u)`, т.е. `unit->IsCloaked()`); если юнит в воде — `SO_REFRAC_FLAG`;
    - `CAMTYPE_UWREFL` (если вода умеет reflection) → `ObjectVisibleReflection(drawMidPos, camPos, drawRadius)` (эвристика по высоте/рельефу) → `SO_REFLEC_FLAG`;
    - `CAMTYPE_SHADOW` (если `shadowGenBits & SHADOWGEN_BIT_MODEL`) → `SO_SHOPAQ_FLAG`/`SO_SHTRAN_FLAG` (alpha).
  - `drawFlag` копируется в `previousDrawFlag`; флаги используются при проходе `ShouldDrawOpaqueUnit`/`ShouldDrawAlphaUnit`/`ShouldDrawUnitShadow` и для `ModelUniformData::drawFlag` в SSBO.
- Feature-версия аналогична (`CFeatureDrawerData::UpdateObjectDrawFlags` / `IsAlpha`); reflection-culling использует `ObjectVisibleReflection`.
- Иконки: `UnitIconDist`, `UnitIconScaleUI`, `UnitIconFadeStart/Vanish`, `UnitIconsAsUI`, `UnitIconsHideWithUI`, `UnitIconsSortedByDepth`; выбор иконки по LOS/radar/prevLos/custom icon; при `camera->InView` юнит может рисоваться как иконка вместо модели (`DrawAsIconByDistance`). Это **не** LOD геометрии.
- Вода/reflection/refraction/тени имеют отдельные проходы; каждый проход заново собирает submission из объектов с соответствующими draw flags.

## Bounding volume для culling

- `LocalModel::UpdateBoundingVolume()`: для каждой части берутся 8 углов `piece.mins/maxs`, трансформируются текущей model-space матрицей (`GetModelSpaceTransform()`), объединяются в AABB (`boundingVolume`); `GetDrawRadius()` = bounding radius используется в `InView`/иконках/выделении. Пересчёт `needsBoundariesRecalc` запускается при изменении скриптовых трансформов.
- Для статических юнитов/фич `SetPieceTransform`/`bposeTransform` задают bind pose; для S3O/3DO движение частей — только скриптовые `pos/rot/scale`.

## LOD

- В файлах моделей (S3O, 3DO, glTF, Assimp) **нет** геометрических LOD-уровней; загружается одна геометрия на piece.
- LOD реализован в runtime через Lua ObjectRendering:
  - `LuaObjectMaterialData::lodCount`/`currentLOD`/`lodLengths`; Lua-уровни LOD нумеруются **с 1** (`lodLevel = 1..lodCount`), внутри хранятся как `lodLevel - 1`.
  - `CalcCurrentLOD(objType, lodDist, lastLOD)`: `lpp = max(0, lodDist * GLOBAL_LOD_FACTORS[objType])`, где `lodDist = camera->ProjectedDistance(obj->pos)`, а `GLOBAL_LOD_FACTORS = LODScale* * camera->GetLPPScale()`; начиная с `lastLOD`, цикл уменьшает LOD, пока `lastLOD != 0 && lpp <= lodLengths[lastLOD]`, и возвращает получившийся индекс. По умолчанию `lodLengths[i] = -1` (новые уровни), поэтому цикл не срабатывает и выбирается `lastLOD` (изначально `lodCount - 1`, пока не вызван `SetMaterialLastLOD`); для одного LOD это 0. Пороги `SetLODLength`/`SetLODDistance` задают для уровня с бо́льшим индексом (более грубого): если `lpp` (elmo на пиксель) становится меньше или равен порогу этого уровня, выбирается более детальный уровень с меньшим индексом; при большом `lpp` (объект далеко/мелкий на экране) остаётся `lastLOD`.
  - `Spring.UnitRendering.SetLODCount/GetLODCount/SetLODLength/SetLODDistance/SetMaterialLastLOD` и Feature-аналоги; `SetLODDistance` масштабирует дистанцию с коэффициентом `0.0010786811520132682` (дистанция для 45° FOV и экрана 1024×768).
  - `SetPieceList(objectID, lodLevel, piece, displayListID?)` задаёт display list на piece для LOD (если 0/не задан — рисуется исходная геометрия piece).
  - `SetMaterial(objectID, lodLevel, materialName, ...)` задаёт материал на LOD (`opaque`/`alpha`/`opaque_reflect`/`alpha_reflect`/`shadow`); `SetMaterialLastLOD(objectID, materialName, lastLOD)` ограничивает последний используемый LOD для материала.
  - Глобальные LOD-множители: `LODScale`/`LODScaleShadow`/`LODScaleReflection`/`LODScaleRefraction` (default 1.0), умножаются на `camera->GetLPPScale()`; `UnitLodDist`/`AdvUnitShading` помечены deprecated (`CONFIG(...).deprecated(true)`).
  - `LuaObjectDrawer::SetObjectLOD` вызывает `LocalModel::SetLODCount`; `LocalModel::Draw()` при `luaMaterialData.Enabled()` вызывает `DrawPiecesLOD(currentLOD)` → `LocalModelPiece::DrawLOD(lod)`.
- Для GL4 model drawer LOD-материалы также обрабатываются через `LuaObjectDrawer` (custom materials идут после стандартных моделей, при `localModel.Draw()` в legacy-режиме).

Пример настройки двух LOD через Lua-материалы (иллюстративно):

```lua
local id = unitID
Spring.UnitRendering.SetLODCount(id, 2)
Spring.UnitRendering.SetLODDistance(id, 2, 800) -- дальний LOD
Spring.UnitRendering.SetMaterial(id, 1, "opaque", { shader = "S3O", texunit0 = "%" .. Spring.GetUnitDefID(id) .. ":0" })
Spring.UnitRendering.SetMaterial(id, 2, "opaque", { shader = "S3O", texunit0 = "%" .. Spring.GetUnitDefID(id) .. ":0" })
```

## Batching, инстансинг и multi-draw

### Два пути моделей

| Путь | Когда | Как рисует |
| --- | --- | --- |
| `MODEL_DRAWER_GL4` | `globalRendering->haveGL4` (и не forced legacy) | `S3DModelVAO` + SSBO трансформов + инстанс-буфер + `glMultiDrawElementsIndirect` |
| `MODEL_DRAWER_GLSL` (legacy) | если GL4 недоступен или Lua использует старый путь/display lists | per-object `glPushMatrix/glMultMatrixf`/FBO состояния; статические модели через `S3DModel::DrawStatic`; VBO-атрибуты legacy (`BindLegacyAttrVBOs`) |

Выбор: `CModelDrawerBase::SelectImplementation` проверяет `CanEnable()`/`IsLegacy()`/`IsValid()`; `ForceLegacyPath()` вызывается при использовании `luaDraw`/display lists (см. `CheckLegacyDrawing`). `PreferedDrawerTypeRef()`/`MTDrawerTypeRef()` позволяют переключать реализацию; `GL4` путь может быть отключён `ForceDisableGL4=1`.

### GL4 model drawer

- Глобальные буферы `S3DModelVAO`: vertex VBO (`SVertexData`, 80 байт), index VBO (`uint32`), instance VBO (`SInstanceData`, 16 байт).
- `ProcessVertices`/`ProcessIndicies` при загрузке модели добавляют вершины/индексы в глобальные массивы; индексы piece сдвигаются на `piece->vertIndex`; в конец индексов добавляются shatter-индексы; `CreateVAO` настраивает атрибуты:
  - 0 `pos` vec3, 1 `normal` vec3, 2 `sTangent` vec3, 3 `tTangent` vec3, 4 `texCoords` vec4 (uv0/uv1), 5 `bonesInfo` uvec3 (`boneIDsLow`, `boneWeights`, `boneIDsHigh` — 3 uint32), 15 `color` u8vec4 normalized (GL4 color attribute; `vertexAttribDivisor` 0);
  - instance attribute 6 `instData` uvec4, divisor 1.
- `SInstanceData`: `matOffset`, `uniOffset`, `info` (`paletteIndex[0:10]`, reserved[11:15], `numPieces[16:31]`), `bposeMatOffset`. В `ModelVertProgGL4.glsl`: `instData.x` — offset в Transform SSBO (для обычного режима — массив prev/curr матриц на каждый piece, для `MATMODE_ARRAY` — world transform), `instData.y` — offset в ModelUniformData SSBO, `instData.z & 0x7FF` — paletteIndex, `instData.w` — offset bind-pose блока.
- `AddToSubmission(unit/feature/model)` создаёт `SInstanceData` с `traIndex` (из `transformsUploader.GetElemOffset(unit/model)`), `paletteIndex`, `numPieces`, `uniIndex`, `bposeIndex`; одинаковые по `(indexStart,indexCount)` объекты группируются в `modelDataToInstance` и рисуются `glMultiDrawElementsIndirect`.
- Инстансы: `S3DModelVAO::Submit` использует `GL_DRAW_INDIRECT_BUFFER`/`glMultiDrawElementsIndirect` (поддерживается при `haveGL4`/`ARB_multi_draw_indirect`); `AddStaticInstance` — для статических ghost-зданий/иконок shape (`gl.UnitShape`, `gl.FeatureShape`, `DrawBuildIcons`) через `MATMODE_ARRAY`.
- Transform SSBO: `TransformsUploader` (`MATRIX_SSBO_BINDING_IDX=0`, начальный размер 65536 элементов, рост 16384), обновляется `TransformsUploader::Update` каждый кадр; `Transform` = `vec4 quat, vec4 trSc`; bind-pose хранится в слотах `traAlloc` модели (`ModelVertProgGL4.glsl` `transforms[instData.w + bID0]`). ModelUniformData SSBO binding = 1 (`ModelUniformsUploader`, 128 байт на объект).
- Opaque/alpha/reflection/shadow проходы каждого modelType (3DO/S3O/ASS) биндят texture пары и вызывают `smv.AddToSubmission`/`Submit`; объекты сортируются по textureType bin'ам (model drawer `ModelRenderContainer`); для GL4 `DrawOpaqueObjects` группирует объекты по `textureType` и рисует один `Submit` на bin.
- `UnitDrawerGL4::DrawGhostedBuildings` использует `AddStaticInstance` батчами по textureType; `UnitDrawerGL4::DrawOpaqueObjectsAux` (AI temp units) — `SubmitImmediately`; строящиеся юниты (`showNanoFrame`) рисуются отдельно через `DrawUnitModelBeingBuiltOpaque` (immediate submits/шейдеры стадий).
- Legacy GLSL путь рисует по одному объекту: `DrawUnitTrans` → `glPushMatrix; glMultMatrixf(unit->GetTransformMatrix())` → `localModel.Draw()` → per-piece `DrawLOD`/`DrawElements`.

### Lua VAO/VBO batching

- `LuaVAOImpl` поддерживает `AddUnitsToSubmission`, `AddFeaturesToSubmission`, `AddUnitDefsToSubmission`, `AddFeatureDefsToSubmission`, `RemoveFromSubmission`, `Submit()` — multi-draw через `glMultiDrawElementsIndirect` для Lua-шейдеров; использует engine `TransformsUploader`/`ModelUniformsUploader` SSBO offsets (см. `LuaVAOImpl.cpp`, `VBO:InstanceDataFromUnitIDs` и др., [lua-vbo-vao.md](lua-vbo-vao.md)).
- `VAO:AttachVertexBuffer/InstanceBuffer/IndexBuffer`, `DrawArrays`/`DrawElements` — обычные draw calls (с instanced-вариантами при `instanceCount > 0`).

## Ограничения

- Нет автоматического mesh-LOD; настраивайте LOD через Lua display lists/материалы или уменьшайте геометрию.
- Нет occlusion culling (только frustum + LOS/water/reflection эвристики); `SO_OPACITY`/alpha проходы раздельные.
- Инстансинг работает только на GL4-пути и для стандартных моделей/Lua multi-draw; legacy путь и custom `luaDraw`/display lists — per-object.
- Сортировка объектов по глубине для alpha-проходов не выполняется (кроме иконок/частиц в своих проходах); порядок объектов — порядок обхода.
- `MaxDynamicModelLights`/FFP lights не используются в GL4-модельном шейдере.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| Модели рисуются по одной, инстансинг не работает | Legacy-путь: `ForceDisableGL4=1`, нет GL4 или включён `luaDraw`/display lists | Проверить `Platform.glHaveGL4`, конфиг и использование `SetUnitLuaDraw` |
| LOD не переключается | Не заданы `SetLODDistance`/`SetLODLength`, `SetLODCount`, или `lastLOD` не ограничен | Настроить пороги/материалы, проверить `GetLODCount` и `Debug` |
| LOD «залип» на дальнем | `lodLengths` по умолчанию -1 → выбирается `lastLOD` | Задать пороги для уровней с большим индексом |
| Объект мигает/пропадает у края экрана | Bounding volume не обновился после скриптовой анимации | Проверить `needsBoundariesRecalc`/`UpdateBoundingVolume`; для больших частей учесть bounding |
| Alpha-объекты мигают из-за порядка | Сортировки по глубине нет | Использовать отдельный проход/материал или принять порядок обхода |
| Иконка вместо модели на близком расстоянии | `UnitIconDist`/`UseDistToGroundForIcons`/LOS | Настроить `UnitIconDist`/`UnitIconsAsUI` |

## Связанные разделы

- [Пайплайн](pipeline.md)
- [Модели и pieces](../models/model-pieces.md)
- [Lua VBO/VAO](lua-vbo-vao.md)
- [Материалы](../materials/index.md)
- [Производительность](performance.md)
- [Камеры](cameras.md)

## Следующий шаг

Изучите, как настраивать тени и свет: [Свет, тени и динамические источники](lights-shadows.md).

??? note "Внутреннее устройство движка (C++)"
    - `CCamera::InView` (`Camera.cpp:46, 219-235`).
    - `CUnitDrawerData::UpdateObjectDrawFlags` (`UnitDrawerData.cpp:420-495`), `CFeatureDrawerData::UpdateObjectDrawFlags`.
    - `LocalModel::UpdateBoundingVolume` (`LocalModel.cpp:110-160`), `SetLODCount` (`LocalModel.cpp:40-47`), `Draw` (`LocalModel.cpp:24-47`), `DrawLOD` (`LocalModelPiece.cpp:278-297`).
    - `LuaObjectMaterial.h:153-164`, `LuaObjectRendering.cpp:140-225`, `LuaObjectDrawer.cpp:300-325`.
    - `CModelDrawerBase::SelectImplementation`, `ModelDrawer.h`, `3DModelVAO.cpp`, `LuaVAOImpl.cpp`.
    - `myGL.h:147-160` — `SInstanceData`.

??? info "Источники и проверка достоверности"
    - [UnitDrawerData.cpp:420-495](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Units/UnitDrawerData.cpp#L420-L495), [Camera.cpp:219-235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera.cpp#L219-L235), [LocalModel.cpp:110-160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModel.cpp#L110-L160).
    - [LuaObjectMaterial.h:153-164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectMaterial.h#L153-L164), [LuaObjectRendering.cpp:140-225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L140-L225), [LuaObjectDrawer.cpp:37-41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/LuaObjectDrawer.cpp#L37-L41), [LuaObjectDrawer.cpp:300-325](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/LuaObjectDrawer.cpp#L300-L325).
    - [myGL.h:147-160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/myGL.h#L147-L160), [3DModelVAO.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelVAO.cpp), [ModelDrawer.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawer.h).
    - Статус `VERIFIED_SOURCE`; пример Lua-фрагмента — иллюстративный (`DOCUMENTED`).

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Lua/LuaObjectRendering.cpp#L182-L225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L182-L225)
      - [rts/Rendering/Models/LocalModel.cpp#L24-L47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModel.cpp#L24-L47)
      - [rts/Rendering/Models/LocalModelPiece.cpp#L278-L297](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModelPiece.cpp#L278-L297)
