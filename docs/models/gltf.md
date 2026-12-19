# glTF / GLB в Recoil

**Статус:** `VERIFIED_SOURCE` по `GLTFParser.cpp`, `GLTFModelAxisConversion.hpp`, `ModelUtils.cpp`, changelog 2026-09. В рантайме движка не проверялось (`PARTIAL`).

Исходники: [GLTFParser.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.h), [GLTFParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp), [GLTFModelAxisConversion.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFModelAxisConversion.hpp), [IModelParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp), [был guide](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/blender-gltf-import/_index.md).

## Что поддерживается

- Регистрация расширений: `gltf` и `glb` → `CGLTFParser` ([IModelParser.cpp:66-69](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L66-L69)).
- Библиотека: fastgltf (`fastgltf::Parser`, `GltfDataBuffer`), JSON — simdjson; submodule `rts/lib/fastgltf`.
- Опции fastgltf ([GLTFParser.cpp:428-432](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L428-L432)):
  `DontRequireValidAssetMember | GenerateMeshIndices`; `DecomposeNodeMatrices` закомментирован (см. ниже про матричные ноды).
- Категории: Buffers, BufferViews, Accessors, Images, Animations, Meshes, Skins, Nodes, Scenes, Asset. Наличие `Animations` в списке категорий **не означает** проигрывание анимаций: в парсере нет кода применения каналов анимаций.
- Сцена: используется `asset.defaultScene.value_or(0)`; `asset.scenes.empty()` → `content_error`. Создаётся пустой корневой piece с именем сцены и identity-трансформом; ноды сцены становятся дочерними pieces.

### Геометрия

`Impl::ReadGeometryData` ([GLTFParser.cpp:61-251](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L61-L251)):

- Примитив должен быть `fastgltf::PrimitiveType::Triangles`; любой другой тип (`Points`, `Lines`, `TriangleStrips`, `TriangleFans`, ...) → `content_error` с сообщением `A GLTF model has invalid primitive type ...`.
- Атрибуты (по имени, поддерживаются только перечисленные; остальные игнорируются):
  - `POSITION` → `pos`;
  - `NORMAL` → `normal` с нормализацией; отсутствие → `ModelUtils::CalculateNormals` (сглаженные по треугольникам нормали);
  - `TEXCOORD_0` → `texCoords[0]`, **V инвертируется** `1 - v`;
  - `TEXCOORD_1` → `texCoords[1]` (тоже `1 - v`); если `TEXCOORD_1` нет ни в одном примитиве, `texCoords[1] = texCoords[0]` для всех вершин модели;
  - `TANGENT` (vec4) → `sTangent = normalize(xyz)`, `tTangent = w * normalize(normal × sTangent)`; отсутствие → `ModelUtils::CalculateTangents` и **одно** предупреждение на модель (`GLTF model '...': mesh '...' primitive N has no TANGENT attribute, generating tangents from the UVs`);
  - `COLOR_0` (vec3/vec4 float) → `SVertexData::color` (RGBA8, clamp 0..1, VEC3 получает A=255); учитывается в `S3DModel::AddPrimitive(seenColor)` → Lua `model.vertexColor` (`none`/`partial`/`all`). Модельные шейдеры читают его как `layout(location = 15) in vec4 color`; у S3O/3DO/Assimp цвет всегда белый (changelog 2026-09);
  - `JOINTS_0/1`, `WEIGHTS_0/1` → до 8 влияний на вершину, отбор топ-4 (`vertex.SetBones`), нормализация весов; при отсутствии скиннинга кость = индекс ноды.
- Индексы: `prim.indicesAccessor` ожидается (при отсутствии fastgltf с `GenerateMeshIndices` должен сгенерировать). В коде стоит `assert(prim.indicesAccessor.has_value())` и `assert(accessor.bufferViewIndex.has_value())`.
- Несколько примитивов одного меша конкатенируются в один piece (vertices/indices).
- Атрибут `POSITION` должен быть первым в `prim.attributes` (размер массива вершин задаётся по `primAttIt == cbegin()`); это особенность реализации, которую стоит учитывать при генерации нестандартных файлов.
- Внешние буферы (`Options::LoadExternalBuffers`) в опциях не передаются; файл читается целиком в память (`CFileHandler`). Для `.gltf` с внешним `.bin` поведение зависит от fastgltf и в коде явно не включается — **не проверено** (`PARTIAL`); надёжный путь — `.glb` со встроенным буфером.

### Узлы, pieces, skinning

- Каждая нода без skin (`node.skinIndex` отсутствует) → piece: `name = node.name`, `offset = translation` (в координатах движка), `scale = uniform scale`, `bakedTransform` = rest-rotation (translation/scale обнулены) ([GLTFParser.cpp:620-690](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L620-L690)).
- `Transform` из TRS или матрицы: `TRStoTransform`/`MatrixToTransform` требуют равномерного масштаба (`assert(scale == (s,s,s))` в debug); в release при матрице/TRS берётся `scale.x`. Матрицы не декомпозируются опцией fastgltf, `MatrixToTransform` использует `CMatrix44f::DecomposeIntoTRS`.
- Ноды с skin исключаются из обычного дерева pieces и обрабатываются отдельно: читаются `allSkinnedMeshes`, вершины переводятся в model space через `modelTransforms`; затем:
  - если `allSkinnedMeshes.size() >= allBones.size()` — `ReparentCompleteMeshesToBones`;
  - иначе — `ReparentMeshesTrianglesToBones` (каждый треугольник привязывается к кости с наибольшим весом, вершины дублируются/дедуплицируются по pos/normal/bones).
- `GLTFPiece::nodeIndex` используется для замены индексов костей (node index → piece index) и для получения `bakedTransform`/`bposeTransform`. `S3DModel::SetPieceMatrices()` рассчитывает bind-pose матрицы; `ModelUtils::ApplyModelProperties` пересчитывает bounds/radius/height/midpos.

### Текстуры и метаданные

- Изображения/материалы glTF парсер **не использует** (категория `Images` читается, но `FindTextures` их не смотрит).
- `Impl::FindTextures` ([GLTFParser.cpp:350-366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L350-L366)): для `i in {0,1}`, если в `optionalModelParams.texs[i]` задано имя, проверяется только `"unittextures/" + name` через `CFileHandler::FileExists`; если файла нет — текстура остаётся пустой. Прямой путь/имя из материала/изображения glTF не используются.
- Метаданные читаются из двух источников:
  1. **Scene extras** в самом glTF/GLB (`extras` у сцены): `tex1`, `tex2`, `midpos`, `mins`, `maxs`, `height`, `radius`, `fliptextures`, `invertteamcolor`, `s3ocompat` — через callback `ParseSceneExtra` ([GLTFParser.cpp:301-348](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L301-L348)).
  2. **Lua-метафайл**: сначала `<modelFilePath>.lua` (например `foo.glb.lua`), если нет — `<modelPath>/<modelBasename>.lua` (например `objects3d/foo.lua`); парсится `LuaParser` (VFS ZIP), должен вернуть таблицу. Те же ключи через `ModelUtils::GetModelParams` ([GLTFParser.cpp:472-510](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L472-L510), [ModelUtils.cpp:301-326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelUtils.cpp#L301-L326)). Lua-значения перезаписывают extras (только реально присутствующие ключи).
- `fliptextures` (default false для glTF) и `invertteamcolor` (default false для glTF) передаются в `S3OTextureHandler::PreloadTexture(&model, flip, invertTeamColor)`; `invertTeamColor` инвертирует альфа-канал `texture1` (маску team color). Для Assimp defaults исторически `true`.
- `tex1`/`tex2` должны лежать в `unittextures/` (в отличие от S3O, где движок пробует и путь как есть).

Пример `.lua` метафайла рядом с `objects3d/myunit.glb` (`objects3d/myunit.lua`):

```lua
return {
    tex1 = "myunit_1.dds",
    tex2 = "myunit_2.dds",
    s3ocompat = false,
    invertteamcolor = false,
    fliptextures = false,
    -- Необязательные переопределения (координаты движка, не Blender!):
    -- midpos = {0, 10, 0},
    -- mins = {-5, 0, -5},
    -- maxs = {5, 20, 5},
    -- radius = 12,
    -- height = 20,
}
```

### `s3ocompat` и оси

Determined by [GLTFModelAxisConversion.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFModelAxisConversion.hpp#L20-L47), вызывается на границе парсера:

| Режим | Преобразование Blender Z-up `(x,y,z)` → engine Y-up |
| --- | --- |
| default (`s3ocompat=false`) | `(x, z, -y)` |
| `s3ocompat=true` | `(-x, z, y)` |

Преобразование применяется к `pos`, `normal`, `sTangent`, `tTangent` вершин, к `node.transform` (translation/rotation/quaternion conjugation/scale) и тем самым к piece offsets/rest rotations; синтетический корневой piece остаётся без поворота, поэтому оси анимаций BOS/LUS совпадают с S3O. `midpos/mins/maxs` из метаданных не преобразуются — задавайте их в координатах движка. В changelog `2026-09` указано, что у существующих моделей с `s3ocompat=true` поменялись оси Y/Z анимаций относительно предыдущих версий.

### Анимации, материалы, вершины

- Анимации: не поддерживаются (не применяются к pieces; нет обновления piece-трансформов из glTF-каналов). Динамика частей — через BOS/LUS скрипты и Lua ObjectRendering, как у S3O.
- Материалы/PBR: игнорируются; рендер использует модельные шейдеры и `texture1`/`texture2` в формате S3O-пары.
- `COLOR_0` доступен в вершинных шейдерах моделей (`layout(location = 15) in vec4 color`) и в `VBO:ModelsVBO()` как атрибут `color` (id 15, normalized u8vec4); для проверки наличия в Lua — `def.model.vertexColor` (`"none"|"partial"|"all"`).
- `TEXCOORD_1` доступен в шейдерах как `uv.zw` (атрибут `texCoords` vec4 в VBO моделей); шейдеры S3O обычно используют только `uv.xy`.

## Ошибки и лимиты

- Ошибки fastgltf (`loadGltf` вернул ошибку), пустой список сцен, неподдерживаемый primitiveType → `content_error`; в `CModelLoader::ParseModel` это приводит к dummy-модели и записи в `errors`. Текст ошибки glTF в `content_error` общий: `"Error loading GLTF file <path>"` (без деталей fastgltf).
- Лимит pieces — общий `MAX_PIECES_PER_MODEL`/пул 61440 (`CGLTFParser::AllocPiece` использует `piecePool.resize(MAX_MODEL_OBJECTS * AVG_MODEL_PIECES)`), см. [GLTFParser.cpp:590-610](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L590-L610).
- Модели без нормалей/тангентов загружаются, но качество освещения/нормал-маппинга зависит от сгенерированных данных.
- Внешние `.bin`/изображения — `PARTIAL`/не проверено; используйте `.glb` или встроенные буферы.
- Анимации/материалы/камеры/свет из glTF игнорируются; не ждите PBR-рендера.

## Mermaid: путь загрузки

```mermaid
flowchart LR
    F["objects3d/model.glb"] --> B["CFileHandler → bytes"]
    B --> P["fastgltf::Parser.loadGltf(basePath)"]
    P --> S["default scene"]
    S --> R["AllocRootEmptyPiece (identity)"]
    R --> N["LoadPiece: nodes → pieces (TRS + ToEngineSpace)"]
    N --> G["ReadGeometryData: primitives/attributes"]
    G --> K["skin? Reparent*ToBones : иерархия nodes"]
    M["scene extras + model.lua"] --> T["FindTextures → unittextures/tex1,tex2"]
    M --> X["s3ocompat / flip / invertTeamColor"]
    K --> A["ApplyModelProperties (bounds/radius/height/midpos)"]
```

## Связанные разделы

- [Blender workflow](blender-workflow.md)
- [Форматы моделей](supported-formats.md)
- [Pieces](model-pieces.md)
- [Team color](../textures/team-color.md)
- [VBO/VAO (§ ModelsVBO)](../rendering/lua-vbo-vao.md)
