# glTF / GLB в Recoil

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `GLTFParser.cpp`, `GLTFModelAxisConversion.hpp`, `ModelUtils.cpp`, changelog 2026-09. В рантайме движка не проверялось (`PARTIAL`).

Страница описывает поддержку glTF 2.0 в Recoil: какие данные загружаются, как задать текстуры и метаданные, какие возможности glTF игнорируются. Практический маршрут экспорта из Blender — в [blender-workflow.md](blender-workflow.md).

## Быстрый старт

1. Экспортируйте модель из Blender в **`.glb`** (Z-up, без `+Y Up`, только треугольники; Normals/UV/Tangents по возможности включить).
2. Положите файл в `objects3d/model.glb`, текстуры — в `unittextures/`.
3. Создайте рядом метафайл `objects3d/model.lua`:

```lua
return {
    tex1 = "model_1.dds",
    tex2 = "model_2.dds",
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

4. В `UnitDef` укажите `objectname = "model.glb"`. В игре проверьте загрузку по `infolog.txt` (нет `[FATAL ERROR]: could not load model`), ориентацию и имена частей через `Spring.GetUnitPieceList(unitID)`.

## Что поддерживается

- Регистрация расширений: `gltf` и `glb` → `CGLTFParser`.
- Библиотека: fastgltf (`fastgltf::Parser`, `GltfDataBuffer`), JSON — simdjson; submodule `rts/lib/fastgltf`.
- Категории: Buffers, BufferViews, Accessors, Images, Animations, Meshes, Skins, Nodes, Scenes, Asset. Наличие `Animations` в списке категорий **не означает** проигрывание анимаций: в парсере нет кода применения каналов анимаций.
- Сцена: используется `asset.defaultScene.value_or(0)`; `asset.scenes.empty()` → `content_error`. Создаётся пустой корневой piece с именем сцены и identity-трансформом; ноды сцены становятся дочерними pieces.

### Геометрия

- Примитив должен быть `fastgltf::PrimitiveType::Triangles`; любой другой тип (`Points`, `Lines`, `TriangleStrips`, `TriangleFans`, ...) → `content_error` с сообщением `A GLTF model has invalid primitive type ...`.
- Поддерживаемые атрибуты (по имени; остальные игнорируются):
  - `POSITION` → позиция;
  - `NORMAL` → нормаль с нормализацией; при отсутствии движок считает сглаженные нормали (`ModelUtils::CalculateNormals`);
  - `TEXCOORD_0` → `texCoords[0]`, **V инвертируется** `1 - v`;
  - `TEXCOORD_1` → `texCoords[1]` (тоже `1 - v`); если `TEXCOORD_1` нет ни в одном примитиве, `texCoords[1] = texCoords[0]` для всех вершин модели;
  - `TANGENT` (vec4) → `sTangent = normalize(xyz)`, `tTangent = w * normalize(normal × sTangent)`; при отсутствии движок вызывает `ModelUtils::CalculateTangents` и пишет **одно** предупреждение на модель (`GLTF model '...': mesh '...' primitive N has no TANGENT attribute, generating tangents from the UVs`);
  - `COLOR_0` (vec3/vec4 float) → `SVertexData::color` (RGBA8, clamp 0..1, VEC3 получает A=255); учитывается в Lua `model.vertexColor` (`none`/`partial`/`all`). Модельные шейдеры читают его как `layout(location = 15) in vec4 color`; у S3O/3DO/Assimp цвет всегда белый (changelog 2026-09);
  - `JOINTS_0/1`, `WEIGHTS_0/1` → до 8 влияний на вершину, отбор топ-4 (`vertex.SetBones`), нормализация весов; при отсутствии скиннинга кость = индекс ноды.
- Несколько примитивов одного меша конкатенируются в один piece (vertices/indices).
- Внешние буферы (`.gltf` + `.bin`) в коде явно не включаются — **не проверено** (`PARTIAL`); надёжный путь — `.glb` со встроенным буфером.

### Узлы, pieces, skinning

- Каждая нода без skin (`node.skinIndex` отсутствует) → piece: `name = node.name`, `offset = translation` (в координатах движка), `scale = uniform scale`, `bakedTransform` = rest-rotation (translation/scale обнулены).
- `Transform` из TRS или матрицы (`TRStoTransform`/`MatrixToTransform`) требует равномерного масштаба (`assert(scale == (s,s,s))` в debug); в release при матрице/TRS берётся `scale.x`. Матрицы не декомпозируются опцией fastgltf, `MatrixToTransform` использует `CMatrix44f::DecomposeIntoTRS`.
- Ноды с skin исключаются из обычного дерева pieces и обрабатываются отдельно: вершины переводятся в model space через `modelTransforms`, затем:
  - если `allSkinnedMeshes.size() >= allBones.size()` — `ReparentCompleteMeshesToBones`;
  - иначе — `ReparentMeshesTrianglesToBones` (каждый треугольник привязывается к кости с наибольшим весом, вершины дублируются/дедуплицируются по pos/normal/bones).
- `GLTFPiece::nodeIndex` используется для замены индексов костей (node index → piece index) и получения `bakedTransform`/`bposeTransform`. `S3DModel::SetPieceMatrices()` рассчитывает bind-pose матрицы; `ModelUtils::ApplyModelProperties` пересчитывает bounds/radius/height/midpos.

### Текстуры и метаданные

- Изображения/материалы glTF парсер **не использует** (категория `Images` читается, но `FindTextures` их не смотрит).
- `Impl::FindTextures`: для `i in {0,1}` проверяется только `"unittextures/" + name` через `CFileHandler::FileExists`; если файла нет — текстура остаётся пустой. Прямой путь/имя из материала/изображения glTF не используются.
- Метаданные читаются из двух источников:
  1. **Scene extras** в самом glTF/GLB (`extras` у сцены): `tex1`, `tex2`, `midpos`, `mins`, `maxs`, `height`, `radius`, `fliptextures`, `invertteamcolor`, `s3ocompat` — через callback `ParseSceneExtra`;
  2. **Lua-метафайл**: сначала `<modelFilePath>.lua` (например `foo.glb.lua`), если нет — `<modelPath>/<modelBasename>.lua` (например `objects3d/foo.lua`); парсится `LuaParser` (VFS ZIP), должен вернуть таблицу. Те же ключи через `ModelUtils::GetModelParams`. Lua-значения перезаписывают extras (только реально присутствующие ключи).
- `fliptextures` (default false для glTF) и `invertteamcolor` (default false для glTF) передаются в `S3OTextureHandler::PreloadTexture(&model, flip, invertTeamColor)`; `invertTeamColor` инвертирует альфа-канал `texture1` (маску team color). Для Assimp defaults исторически `true`.
- `tex1`/`tex2` должны лежать в `unittextures/` (в отличие от S3O, где движок пробует и путь как есть).

### `s3ocompat` и оси

Определяется [GLTFModelAxisConversion.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFModelAxisConversion.hpp#L20-L47), применяется на границе парсера:

| Режим | Преобразование Blender Z-up `(x,y,z)` → engine Y-up |
| --- | --- |
| default (`s3ocompat=false`) | `(x, z, -y)` |
| `s3ocompat=true` | `(-x, z, y)` |

Преобразование применяется к вершинам, нормалям, тангентам, а также к `node.transform` (translation/rotation/quaternion conjugation/scale) и тем самым к piece offsets/rest rotations; синтетический корневой piece остаётся без поворота, поэтому оси анимаций BOS/LUS совпадают с S3O. `midpos/mins/maxs` из метаданных не преобразуются — задавайте их в координатах движка. В changelog `2026-09` указано, что у существующих моделей с `s3ocompat=true` поменялись оси Y/Z анимаций относительно предыдущих версий.

### Анимации, материалы, вершины

- Анимации: не поддерживаются (не применяются к pieces; нет обновления piece-трансформов из glTF-каналов). Динамика частей — через BOS/LUS скрипты и Lua ObjectRendering, как у S3O.
- Материалы/PBR: игнорируются; рендер использует модельные шейдеры и `texture1`/`texture2` в формате S3O-пары.
- `COLOR_0` доступен в вершинных шейдерах моделей (`layout(location = 15) in vec4 color`) и в `VBO:ModelsVBO()` как атрибут `color` (id 15, normalized u8vec4); для проверки наличия в Lua — `def.model.vertexColor` (`"none"|"partial"|"all"`).
- `TEXCOORD_1` доступен в шейдерах как `uv.zw` (атрибут `texCoords` vec4 в VBO моделей); шейдеры S3O обычно используют только `uv.xy`.

## Ошибки и лимиты

- Ошибки fastgltf (`loadGltf` вернул ошибку), пустой список сцен, неподдерживаемый primitiveType → `content_error`; в `CModelLoader::ParseModel` это приводит к dummy-модели и записи в `errors`. Текст ошибки glTF в `content_error` общий: `"Error loading GLTF file <path>"` (без деталей fastgltf).
- Лимит pieces — общий `MAX_PIECES_PER_MODEL`/пул 61440.
- Модели без нормалей/тангентов загружаются, но качество освещения/нормал-маппинга зависит от сгенерированных данных.
- Внешние `.bin`/изображения — `PARTIAL`/не проверено; используйте `.glb` или встроенные буферы.
- Анимации/материалы/камеры/свет из glTF игнорируются; не ждите PBR-рендера.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `A GLTF model has invalid primitive type` | Points/Lines/strips/fans вместо треугольников | Переэкспортировать как TRIANGLES |
| `Error loading GLTF file` | Ошибка fastgltf или пустой список сцен | Проверить валидность файла в валидаторе glTF/Blender; пересобрать `.glb` |
| Текстура пустая/красная | `tex1`/`tex2` не в `unittextures/` или не заданы | Задать метафайл `model.lua` или scene extras |
| Предупреждение `has no TANGENT attribute` | Нет тангентов | Включить экспорт Tangents или принять автогенерацию |
| Модель не двигается по анимации | glTF-анимации не проигрываются | Написать Lua Unit Script |
| Piece не найден скриптом | Синтетический корневой piece/лишние пустые ноды меняют иерархию | Проверить `Spring.GetUnitPieceList`; убрать лишние ноды |
| `assert(scale == (s,s,s))` в debug | Неравномерный масштаб ноды/матрицы | Использовать равномерный scale или запечь в вершины |
| Неверный facing после переноса из S3O | Неверный `s3ocompat` | `s3ocompat = true` для S3O-совместимой конвенции |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    Исходники: [GLTFParser.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.h), [GLTFParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp), [GLTFModelAxisConversion.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFModelAxisConversion.hpp), [IModelParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp), [ModelUtils.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelUtils.cpp), [был guide](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/blender-gltf-import/_index.md).

    - Опции fastgltf: `DontRequireValidAssetMember | GenerateMeshIndices`; `DecomposeNodeMatrices` закомментирован. Категории: Buffers, BufferViews, Accessors, Images, Animations, Meshes, Skins, Nodes, Scenes, Asset.
    - `Impl::ReadGeometryData`: `POSITION` должен быть первым в `prim.attributes` (размер массива вершин задаётся по `primAttIt == cbegin()`); индексы: `prim.indicesAccessor` ожидается (при отсутствии fastgltf с `GenerateMeshIndices` должен сгенерировать), в коде `assert(prim.indicesAccessor.has_value())` и `assert(accessor.bufferViewIndex.has_value())`.
    - Внешние буферы (`Options::LoadExternalBuffers`) в опциях не передаются; файл читается целиком в память (`CFileHandler`). Для `.gltf` с внешним `.bin` поведение зависит от fastgltf и в коде явно не включается — **не проверено** (`PARTIAL`); надёжный путь — `.glb` со встроенным буфером.
    - `Impl::FindTextures`: проверяется только `"unittextures/" + name` через `CFileHandler::FileExists`; в `GLTFParser.cpp:350-366`.
    - Метаданные: `ParseSceneExtra` (`GLTFParser.cpp:301-348`), загрузка Lua-метафайла (`GLTFParser.cpp:472-510`), `ModelUtils::GetModelParams` (`ModelUtils.cpp:301-326`).
    - `CGLTFParser::AllocPiece` использует `piecePool.resize(MAX_MODEL_OBJECTS * AVG_MODEL_PIECES)` (`GLTFParser.cpp:590-610`).

    Путь загрузки:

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

??? info "Источники и проверка достоверности"
    - Статус `VERIFIED_SOURCE` по `GLTFParser.cpp`, `GLTFModelAxisConversion.hpp`, `ModelUtils.cpp`, changelog 2026-09; визуальная проверка/рантайм — `PARTIAL`.
    - Ссылки: [GLTFParser.cpp:61-251](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L61-L251), [GLTFParser.cpp:350-366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L350-L366), [GLTFParser.cpp:428-432](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L428-L432), [GLTFParser.cpp:620-690](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L620-L690), [IModelParser.cpp:66-69](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L66-L69).
    - Учебные примеры с S3O/текстурами: `examples/templates/rts-starter`, [04-first-unit-model](../projects/04-first-unit-model.md); glTF-экспорт в этом окружении не проверялся.

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Rendering/Models/GLTFParser.cpp#L301-L348](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L301-L348)
      - [rts/Rendering/Models/GLTFParser.cpp#L472-L510](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L472-L510)
      - [rts/Rendering/Models/GLTFParser.cpp#L590-L610](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L590-L610)
      - [rts/Rendering/Models/ModelUtils.cpp#L301-L326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelUtils.cpp#L301-L326)

## Связанные разделы

- [Blender workflow](blender-workflow.md)
- [Форматы моделей](supported-formats.md)
- [Pieces](model-pieces.md)
- [Team color](../textures/team-color.md)
- [VBO/VAO (§ ModelsVBO)](../rendering/lua-vbo-vao.md)

## Следующий шаг

Разберитесь с иерархией и индексацией частей: [Pieces, иерархия, LOD и collision volumes](model-pieces.md).
