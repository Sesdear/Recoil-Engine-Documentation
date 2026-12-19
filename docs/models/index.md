# Модели и пайплайн загрузки

**Статус:** `VERIFIED_SOURCE` по исходникам `2026.11.11`; инструменты S3O — `VERIFIED_TEST`.

## Обзор

Recoil загружает модели через единый загрузчик `CModelLoader` (`modelLoader`) и парсеры, реализующие `IModelParser`:

| Формат | Расширения | Парсер | Статус |
| --- | --- | --- | --- |
| S3O | `.s3o` | `CS3OParser` | `VERIFIED_SOURCE` |
| 3DO | `.3do` | `C3DOParser` | `VERIFIED_SOURCE` |
| glTF / GLB | `.gltf`, `.glb` | `CGLTFParser` (fastgltf) | `VERIFIED_SOURCE` |
| Assimp (whitelist) | `3ds`, `dae`, `lwo`, `obj`, `blend` (если расширение присутствует в списке Assimp) | `CAssParser` | `VERIFIED_SOURCE` |

Источники: [IModelParser.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.h), [IModelParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp), [WorldDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp), [3DModel.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModel.hpp). Детали форматов: [supported-formats.md](supported-formats.md), [s3o-spec.md](s3o-spec.md), [gltf.md](gltf.md).

## Инициализация и жизненный цикл

```mermaid
flowchart TD
    A["CWorldDrawer::InitPre"] --> B["LuaObjectDrawer::Init, S3DModelVAO::Init, modelLoader.Init"]
    B --> C["RegisterModelFormats: 3do, s3o, gltf, glb + Assimp whitelist"]
    C --> D["LoadDummyModel(models[0])"]
    D --> E["CWorldDrawer::InitPost: PreloadModels?"]
    E -->|да| F["PreloadModel для UnitDef/FeatureDef/WeaponDef"]
    F --> G["ThreadPool / синхронно LoadModel(name, preload=true)"]
    E -->|нет| H["Ленивая загрузка через def.LoadModel()"]
    G --> I["FillModel → ParseModel → parser->Load"]
    H --> I
    I --> J["PostProcessGeometry: per-piece PostProcess, CreateShatterPieces, S3DModelVAO ProcessVertices/Indicies"]
    J --> K["Upload: S3DModelVAO UploadVBOs, S3OTextureHandler LoadTexture, CheckPieceNormals"]
```

Источники: [WorldDrawer.cpp:58-160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L58-L160), [IModelParser.cpp:55-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L55-L110).

- `modelLoader.Init()` регистрирует парсеры и создаёт dummy-модель в `models[0]`; валидные ID моделей начинаются с 1 ([IModelParser.cpp:155-167](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L155-L167)).
- `RegisterModelFormats` добавляет `"3do"`, `"s3o"`, `"gltf"`, `"glb"`, затем расширения Assimp (нижний регистр), прошедшие whitelist; дубликаты расширений не добавляются ([IModelParser.cpp:57-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L57-L99)).
- `PreloadModels` (default `true`) загружает модели всех `UnitDef`, `FeatureDef`, `WeaponDef` в `CWorldDrawer::InitPost`; при `ThreadPool::HasThreads()` `PreloadModel` запускает `LoadModel(name, true)` в пуле потоков ([IModelParser.cpp:208-235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L208-L235)). В конце `InitPost` вызывается `DrainPreloadFutures(0)`, `UploadVBOs()` и `LogErrors()`.
- `LoadModel` понижает имя в нижний регистр, ищет/создаёт запись в кэше, при необходимости заполняет модель, ждёт `LOADED` на condition variable, затем (если `preload=false`) вызывает `Upload(model)` ([IModelParser.cpp:284-326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L284-L326)).

## Поиск файла и кэширование

`CModelLoader::FindModelPath(name)` ([IModelParser.cpp:217-247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L217-L247)):

1. Пустое имя → пустая строка.
2. Если у имени нет расширения — перебирает зарегистрированные парсеры по порядку (`3do`, `s3o`, `gltf`, `glb`, затем Assimp-расширения) и проверяет `name + "." + ext` в `SPRING_VFS_ZIP`.
3. Если `name` существует в VFS — вернуть его.
4. Если в имени уже есть `objects3d/` — вернуть как есть.
5. Иначе рекурсивно искать `"objects3d/" + name`.

`GetCachedModel` нормализует ключ, отбрасывая префикс `objects3d/`, и хранит два ключа: полный путь с расширением и имя без расширения (оба в нижнем регистре). При исчерпании `MAX_MODEL_OBJECTS = 3840` возвращает `models[0]` (dummy) и логирует ошибку ([IModelParser.cpp:328-365](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L328-L365), [3DModelDefs.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelDefs.hpp)).

## Ошибки загрузки и dummy-модель

`ParseModel` ([IModelParser.cpp:402-435](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L402-L435)):

- если парсер для расширения не найден — `LoadDummyModel`, затем `content_error`;
- исключения `content_error` из `parser->Load` перехватываются: модель заменяется dummy-моделью (`MODELTYPE_3DO`, 1 пустая часть, `CollisionVolume` с size `-UpVector`), а пара `(имя, причина)` складывается в `errors`;
- превышение `MAX_PIECES_PER_MODEL = 65534` (`Engine.maxPiecesPerModel`) также приводит к dummy-модели и `content_error`;
- `LogErrors()` печатает `[FATAL ERROR]: could not load model ...` и бросает `content_error`, если список ошибок не пуст; вызывается в `CWorldDrawer::Update` каждый новый sim-frame и в `InitPost` при preload. В не-preload режиме ошибки проявятся при первом обновлении.
- `std::bad_alloc` из пула pieces (61440 pieces) и другие исключения, не являющиеся `content_error`, в `ParseModel` не перехватываются.

Dummy-модель использует `g3DOParser.AllocPiece()`; `LoadDummyModel` не выставляет `textureType` (остаётся `-1`), но 3DO-ветка рендера не использует `textureType` для выбора текстуры (3DO-атлас).

## Структура `S3DModel` и постобработка

`S3DModel` ([3DModel.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModel.hpp)):

| Поле | Смысл |
| --- | --- |
| `name`, `texs[2]` | имя файла (как передано/найдено) и пути двух текстур |
| `pieceObjects` | плоский список частей, `pieceObjects[0]` — корень (`GetRootPieceIndex() == 0`) |
| `numPieces` | число частей; также счётчик во время парсинга |
| `type` | `MODELTYPE_3DO=0`, `MODELTYPE_S3O=1`, `MODELTYPE_ASS=2` (`MODELTYPE_CNT=3`) |
| `textureType` | индекс пары текстур в `CS3OTextureHandler` (для 3DO `0`) |
| `radius`, `height`, `mins`, `maxs`, `relMidPos` | параметры отрисовки/коллизии |
| `loadStatus` | `NOTLOADED` → `LOADING` → `LOADED`; синхронизация потоков |
| `uploaded` | были ли загружены текстуры/GPU-ресурсы |
| `numPrimitives`, `numVertexColorPrimitives` | статистика authored `COLOR_0` (только glTF) для Lua `model.vertexColor` (`none`/`partial`/`all`) |
| `indxStart`, `indxCount` | диапазон индексов модели в глобальном index VBO |

`PostProcessGeometry` ([IModelParser.cpp:440-462](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L440-L462)): для каждой части вызываются `PostProcessGeometry(pieceIndex)` (3DO конвертирует примитивы; базовая реализация выставляет `boneIDsLow/High` на piece index по умолчанию) и `CreateShatterPieces()` (разбиение на 2 варианта × до 10 shatter-частей для flying pieces), затем `S3DModelVAO::ProcessVertices/ProcessIndicies` копируют вершины/индексы в глобальные CPU-буферы и расставляют глобальные offsets.

`Upload` ([IModelParser.cpp:462-490](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L462-L490)): `UploadVBOs()`, `textureHandlerS3O.LoadTexture(model)` для не-3DO, освобождение shatter-индексов, `CheckPieceNormals` (debug-лог о нормалях `<0.5`) для не-3DO.

## Связанные Lua API (фактические имена)

В `2026.11.11` **нет** функций `Spring.GetUnitModel*`/`Spring.GetPieceList`. Реально зарегистрированы (см. [docs/lua-api](../lua-api/index.md)):

- Модель: `Spring.GetModelRootPiece(modelName)`, `Spring.GetModelPieceList(modelName)`, `Spring.GetModelPieceMap(modelName)` — [LuaSyncedRead.cpp:8721-8769](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8721-L8769).
- Объект: `Spring.GetUnitRootPiece`, `GetUnitPieceList`, `GetUnitPieceMap`, `GetUnitPieceInfo`, `GetUnitPiecePosDir`, `GetUnitPiecePosition`, `GetUnitPieceDirection`, `GetUnitPieceMatrix` (и аналогичные `GetFeature*`) — [LuaSyncedRead.cpp:8774-9120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8774-L9120).
- Управление: `Spring.SetUnitPieceParent`, `SetUnitPieceMatrix`, `SetUnitPieceVisible`, `SetUnitPieceCollisionVolumeData` (и Feature-аналоги), `SetPieceProjectileParams` — [LuaSyncedCtrl.cpp:3829-3965](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3829-L3965).
- Предзагрузка/текстуры: `Spring.PreloadUnitDefModel`, `Spring.PreloadFeatureDefModel`, `Spring.LoadModelTextures(modelName)`.
- `UnitDef`/`FeatureDef` Lua: `def.modelname`, `def.modelpath`, `def.modeltype`, `def.model` (таблица bounds/mid/texs/vertexColor; загружает модель при обращении) — [LuaUtils.cpp:767-846](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L767-L846), [LuaUnitDefs.cpp:598-623](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L598-L623).

## Документы раздела

- [S3O — спецификация](s3o-spec.md)
- [S3O-инструменты](s3o-tools.md)
- [Руководство по редактору S3O](s3o-editor-guide.md)
- [Поддерживаемые форматы](supported-formats.md)
- [Blender workflow](blender-workflow.md)
- [Pieces и иерархия](model-pieces.md)
- [glTF/GLB](gltf.md)
