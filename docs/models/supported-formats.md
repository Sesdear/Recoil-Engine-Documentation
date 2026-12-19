# Поддерживаемые форматы моделей

**Статус:** `VERIFIED_SOURCE` по `2026.11.11`; фактические ограничения и ошибки — из исходников. В рантайме движка форматы не запускались (`PARTIAL` для визуальных особенностей).

Регистрация парсеров: [IModelParser.cpp:57-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L57-L99). Загрузка/кэш/dummy-модель: [models/index.md](index.md).

| Формат | Расширения | Парсер | Библиотека | Статус |
| --- | --- | --- | --- | --- |
| S3O | `s3o` | `CS3OParser` | собственная | `VERIFIED_SOURCE` |
| 3DO | `3do` | `C3DOParser` | собственная | `VERIFIED_SOURCE` |
| glTF 2.0 | `gltf`, `glb` | `CGLTFParser` | fastgltf + simdjson | `VERIFIED_SOURCE` |
| Assimp: 3DS | `3ds` | `CAssParser` | Assimp | `VERIFIED_SOURCE` (зарегистрирован, импортер включён в сборке) |
| Assimp: Collada | `dae` | `CAssParser` | Assimp | `VERIFIED_SOURCE` |
| Assimp: LightWave | `lwo` | `CAssParser` | Assimp | `VERIFIED_SOURCE` |
| Assimp: Wavefront OBJ | `obj` | `CAssParser` | Assimp | `VERIFIED_SOURCE` |
| Assimp: Blender | `blend` | `CAssParser` | Assimp | `VERIFIED_SOURCE` |
| FBX, STL, PLY, X, MD5, MS3D, GLTF через Assimp и т.д. | — | — | — | `UNSUPPORTED` (не в whitelist и/или импортер отключён) |

> В `rts/lib/CMakeLists.txt` для Assimp принудительно включены только импортеры `3DS`, `COLLADA`, `LWO`, `OBJ`, `BLEND`, остальные (`FBX`, `STL`, `PLY`, `GLTF`, `X`, ...) отключены ([rts/lib/CMakeLists.txt:151-175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L151-L175)). `IModelParser.cpp` дополнительно фильтрует список расширений `Assimp::Importer::GetExtensionList()` по whitelist `{"3ds","dae","lwo","obj","blend"}` (`CheckAssimpWhitelist`, [IModelParser.cpp:48-55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L48-L55)). Поэтому FBX/STL/DAE-подобные форматы вне whitelist движком не загружаются, даже если Assimp их умеет.

## S3O (`.s3o`)

- **Структура:** header + дерево pieces + вершины/нормали/UV/индексы + две текстуры. Подробно: [s3o-spec.md](s3o-spec.md).
- **Иерархия:** дерево pieces с именами и локальными смещениями; поворотов/масштабов/анимаций/skinning нет.
- **Текстуры:** `texture1`/`texture2` из header; поиск в VFS и `unittextures/`; `texture1` RGB + team color A, `texture2` R/G/A(opacity) ([s3o-texture-handler.md](../textures/s3o-texture-handler.md)).
- **Координаты:** Y-up, без преобразований в парсере.
- **Ограничения:** `primitiveType=1` (strips) имеет дефект `Trianglize`; `magic`/`version` не проверяются; нет bounds checks для большинства смещений; лимит 65534 pieces (пул 61440).
- **Инструменты:** [s3o-tools.md](s3o-tools.md) (`tools/s3o`, тесты).

## 3DO (`.3do`)

**Статус:** `VERIFIED_SOURCE` (кратко; полная спецификация 3DO в этом разделе не приводится). Исходники: [3DOParser.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DOParser.h), [3DOParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DOParser.cpp).

- Бинарный формат TA 3DO: `_3DObject` (13 `int32`: signature, vertices, primitives, selection primitive, X/Y/Z from parent, offsets на имя/вершины/примитивы/sibling/child) и `_Primitive` (8 `int32`: palette, count, always0, offset indices, offset texture name, unknown). Все int32 читаются с `swabDWord` (little-endian на LE).
- Координаты вершин и смещения масштабируются `1/65536`, `z` инвертируется (`v.z = -v.z`, `offset.z = -offset.z`) ([3DOParser.cpp:86-103, 174-208, 346-367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DOParser.cpp#L86-L103)).
- Примитивы: треугольники/полигоны (число индексов), нормали вычисляются `CalcNormals()`, базовая плита (selection primitive / `IsBasePlate`) исключается, дублирующиеся по набору вершин грани заменяются последней.
- Текстуры: отдельный 3DO-атлас (`C3DOTextureHandler`), имена текстур из файла или `ta_color<PaletteEntry>`; `unittextures/tatex/teamtex.txt` определяет team-текстуры (к имени добавляется `00`, если не team-текстура); см. [3DOParser.cpp:112-170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DOParser.cpp#L112-L170).
- Иерархия: sibling/child дерево; имена piece переводятся в нижний регистр.
- Лимит pieces: общий пул `3840 * 16 = 61440`; `GetPrimitives` не проверяет границы буфера (как и 3DO loader в целом — только `pos + sizeof(_3DObject)`).
- `model.radius/height/relMidPos` всегда вычисляются из bounds (`CalcDrawRadius/Height/MidPos`), header с bounds отсутствует.

## glTF / GLB (`.gltf`, `.glb`)

**Статус:** `VERIFIED_SOURCE`; подробности и ограничения — [gltf.md](gltf.md).

- Парсер `CGLTFParser`, библиотека fastgltf + simdjson ([GLTFParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp), [rts/CMakeLists.txt:87-90](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L87-L90)).
- Только `TRIANGLES`-примитивы; вершины: `POSITION`, `NORMAL`, `TEXCOORD_0`, `TEXCOORD_1`, `TANGENT`, `COLOR_0`, `JOINTS_0/1`, `WEIGHTS_0/1`; skinning поддерживается (с эвристикой распределения по костям).
- Материалы/изображения/анимации не применяются: текстуры задаются метаданными `tex1`/`tex2` (scene extras или `.lua` рядом с моделью) и ищутся в `unittextures/`; встроенные анимации не проигрываются.
- Координаты: из Z-up (Blender) в Y-up: по умолчанию `(x,z,-y)`, при `s3ocompat=true` — `(-x,z,y)`.
- Модель получает `MODELTYPE_ASS` (`model.type = MODELTYPE_ASS; // Revise?`), `vertexColor` в Lua = `none|partial|all`.
- Ошибки парсера — `content_error` → dummy-модель + запись в `errors`.

## Assimp-форматы (`.3ds`, `.dae`, `.lwo`, `.obj`, `.blend`)

**Статус:** `VERIFIED_SOURCE`. Исходники: [AssParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp), [AssIO.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssIO.cpp), [AssParser.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.h).

### Постобработка Assimp

`ASS_POSTPROCESS_OPTIONS` ([AssParser.cpp:51-63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L51-L63)): `RemoveComponent`, `FindInvalidData`, `CalcTangentSpace`, `GenSmoothNormals`, `Triangulate`, `GenUVCoords`, `SortByPType`, `JoinIdenticalVertices`, `LimitBoneWeights`, `SplitLargeMeshes`. `ASS_IMPORTER_OPTIONS` удаляет камеры, свет, текстуры, анимации и материалы (`AI_CONFIG_PP_RVC_FLAGS`) ([AssParser.cpp:65-71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L65-L71)). `SplitLargeMeshes` лимитируется `glslMaxRecommendedVertices` / `glslMaxRecommendedIndices` ([AssParser.cpp:505-550](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L505-L550)).

### Pieces и метаданные

- Каждая нода сцены → piece с именем ноды; пустое имя корня → `"$$root$$"`; лишние безымянные/служебные узлы становятся пустыми pieces.
- `<model>.lua` или `<basename>.lua` (если первый не найден) — Lua-таблица метаданных; ошибки парсинга/отсутствие — только лог, используются defaults ([AssParser.cpp:520-545](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L520-L545)).
- Поддерживаемые ключи модели: `tex1`, `tex2`, `mins`, `maxs`, `midpos`, `radius`, `height`, `fliptextures` (default **true** для совместимости), `invertteamcolor` (default **true**), `s3ocompat` (default false), `nodenamesfromids` (только `.dae`; swap `id`/`name` в `<node ...>` до Assimp), `pieces` (вложенная таблица piece-метаданных), `parent` внутри piece-таблицы.
- Piece-метаданные: `offset`/`offsetx/y/z`, `rotate`/`rotatex/y/z` (градусы, pre-script baked rotation), `scale`/`scalex/y/z`; поддерживается только равномерный масштаб (неравномерный логируется предупреждением, используется `scale.x`), `parent` переопределяет родителя ([AssParser.cpp:192-260, 807-830](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L192-L260)).
- `BuildPieceHierarchy` применяет `parent` из метаданных; piece без родителя подвешивается к корню; затем `FlattenPieceTree` ([AssParser.cpp:1053-1100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L1053-L1100)).

### Координаты, текстуры, skinning

- `aiVectorToFloat3` возвращает `(x,y,z)` без преобразования (комментарий: внутренние координаты Assimp совпадают с движковыми с точностью до handedness); `aiMatrixToMatrix` транспонирует row-major RH → column-major LH ([AssParser.cpp:80-95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L80-L95)). При `s3ocompat=true` корневой piece получает поворот 180° вокруг Y ([AssParser.cpp:610-614](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L610-L614)).
- Материалы/текстуры Assimp **не используются для рендера**; текстуры ищутся в таком порядке ([AssParser.cpp:1130-1185](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L1130-L1185)):
  1. regex-поиск в `unittextures/`: `<modelName>.*`, затем `<modelName>1.*` и `<modelName>2.*`;
  2. в папке модели: `tex1.*`, `tex2.*`, `diffuse.*`, `glow.*`;
  3. текстура первой material-сцены (типы `SPECULAR`, `UNKNOWN`, `DIFFUSE`) → в `tex1`;
  4. `tex1`/`tex2` из Lua-метафайла (высший приоритет).
  Поиск также очищает префикс `//..`, пробует `file`, `unittextures/file`, `modelPath/file`.
- Вершины: нормали/тангенты/bitangent (bitangent инвертируется `-1` для LH→RH), UV0 и UV1, до 4 весов; отсутствующие нормали → `(0,1,0)`; учитываются skinning-bones.
- Skinning: если есть bones, меши (имена мешей) становятся псевдо-pieces; при `numMeshes >= numBones` меши распределяются целиком, иначе по треугольникам; иерархия костей/мешей строится по метаданным.
- Общий лимит pieces и текстуры — как у остальных форматов. Lua-метафайл не поддерживает `model` поля `vertexColor` и не загружает per-vertex color в Assimp (в `AssParser` `SVertexData::color` остаётся белым).

## Сводная таблица особенностей

| Возможность | S3O | 3DO | glTF/GLB | Assimp (whitelist) |
| --- | --- | --- | --- | --- |
| Дерево pieces | да | да (sibling/child) | да (scene/nodes) | да (nodes + метаданные) |
| Повороты/масштаб pieces | нет | нет | да (TRS/matrix, только uniform scale в release) | rotate/scale из метаданных/нод |
| Нормали | явные; NaN/zero | вычисляются | NORMAL или генерируются | GenSmoothNormals |
| UV | один набор | через атлас 3DO | TEXCOORD_0/1 | UV0/UV1 |
| Tangents | вычисляются движком | вычисляются | TANGENT или генерируются | CalcTangentSpace |
| Vertex color | нет | нет | COLOR_0 (VEC3/VEC4), Lua `model.vertexColor` | нет |
| Skinning | нет | нет | да | да |
| Встроенные анимации | нет | нет | не проигрываются | не импортируются (`RemoveComponent`) |
| Текстуры | header tex1/tex2 | 3DO atlas/teamtex | meta `tex1/tex2` в `unittextures/` | regex/материал/meta; default flip/invert |
| `radius/height/midpos` fallback | header (midpos не fallback) | всегда bounds | meta + bounds | meta + bounds |
| Тип модели (`ModelType`) | `S3O` | `3DO` | `ASS` | `ASS` |

## Связанные разделы

- [Модели и пайплайн](index.md)
- [S3O — спецификация](s3o-spec.md)
- [S3O-инструменты](s3o-tools.md)
- [glTF/GLB](gltf.md)
- [Blender workflow](blender-workflow.md)
- [Pieces](model-pieces.md)
