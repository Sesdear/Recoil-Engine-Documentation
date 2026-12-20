# Поддерживаемые форматы моделей

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `2026.11.11`; фактические ограничения и ошибки — из исходников. В рантайме движка форматы не запускались (`PARTIAL` для визуальных особенностей).

Страница сравнивает форматы, которые Recoil умеет загружать: S3O, 3DO, glTF/GLB и Assimp-форматы из whitelist. Она поможет выбрать формат под задачу и понять ограничения каждого. Практическое подключение модели к юниту — в [models/index.md](index.md).

## Сводка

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
| FBX, STL, PLY, X, MD5, MS3D, GLTF через Assimp и т. д. | — | — | — | `UNSUPPORTED` (не в whitelist и/или импортер отключён) |

> В `rts/lib/CMakeLists.txt` для Assimp принудительно включены только импортеры `3DS`, `COLLADA`, `LWO`, `OBJ`, `BLEND`, остальные (`FBX`, `STL`, `PLY`, `GLTF`, `X`, ...) отключены. `IModelParser.cpp` дополнительно фильтрует список расширений `Assimp::Importer::GetExtensionList()` по whitelist `{"3ds","dae","lwo","obj","blend"}` (`CheckAssimpWhitelist`). Поэтому FBX/STL/DAE-подобные форматы вне whitelist движком не загружаются, даже если Assimp их умеет.

## Какой формат выбрать

| Задача | Рекомендация |
| --- | --- |
| Учебный проект, простая модель с частями, две текстуры | **S3O** (генерация через `tools/s3o` или экспорт; см. [s3o-spec.md](s3o-spec.md)) |
| Нужны повороты/масштабы частей, skinning, vertex color | **glTF/GLB** (`.glb` со встроенным буфером; см. [gltf.md](gltf.md)) |
| Модель из Blender | **glTF/GLB** (Z-up, без `+Y Up`; см. [blender-workflow.md](blender-workflow.md)) |
| Старый ассет Collada/OBJ/3DS/LWO/Blend | **Assimp** (только whitelist) |
| Совместимость со старыми TA-модами | **3DO** (устаревший путь) |

## S3O (`.s3o`)

- **Структура:** header + дерево pieces + вершины/нормали/UV/индексы + две текстуры. Подробно: [s3o-spec.md](s3o-spec.md).
- **Иерархия:** дерево pieces с именами и локальными смещениями; поворотов/масштабов/анимаций/skinning нет.
- **Текстуры:** `texture1`/`texture2` из header; поиск в VFS и `unittextures/`; `texture1` RGB + team color A, `texture2` R/G/A(opacity) ([s3o-texture-handler.md](../textures/s3o-texture-handler.md)).
- **Координаты:** Y-up, без преобразований в парсере.
- **Ограничения:** `primitiveType=1` (strips) имеет дефект `Trianglize`; `magic`/`version` не проверяются; нет bounds checks для большинства смещений; лимит 65534 pieces (пул 61440).
- **Инструменты:** [s3o-tools.md](s3o-tools.md) (`tools/s3o`, тесты).

## 3DO (`.3do`)

**Статус:** `VERIFIED_SOURCE` (кратко; полная спецификация 3DO в этом разделе не приводится).

- Бинарный формат TA 3DO: `_3DObject` (13 `int32`: signature, vertices, primitives, selection primitive, X/Y/Z from parent, offsets на имя/вершины/примитивы/sibling/child) и `_Primitive` (8 `int32`: palette, count, always0, offset indices, offset texture name, unknown). Все int32 читаются с `swabDWord` (little-endian на LE).
- Координаты вершин и смещения масштабируются `1/65536`, `z` инвертируется (`v.z = -v.z`, `offset.z = -offset.z`).
- Примитивы: треугольники/полигоны (число индексов), нормали вычисляются `CalcNormals()`, базовая плита (selection primitive / `IsBasePlate`) исключается, дублирующиеся по набору вершин грани заменяются последней.
- Текстуры: отдельный 3DO-атлас (`C3DOTextureHandler`), имена текстур из файла или `ta_color<PaletteEntry>`; `unittextures/tatex/teamtex.txt` определяет team-текстуры (к имени добавляется `00`, если не team-текстура).
- Иерархия: sibling/child дерево; имена piece переводятся в нижний регистр.
- Лимит pieces: общий пул `3840 * 16 = 61440`; `GetPrimitives` не проверяет границы буфера (как и 3DO loader в целом — только `pos + sizeof(_3DObject)`).
- `model.radius/height/relMidPos` всегда вычисляются из bounds (`CalcDrawRadius/Height/MidPos`), header с bounds отсутствует.

## glTF / GLB (`.gltf`, `.glb`)

**Статус:** `VERIFIED_SOURCE`; подробности и ограничения — [gltf.md](gltf.md).

- Парсер `CGLTFParser`, библиотека fastgltf + simdjson.
- Только `TRIANGLES`-примитивы; вершины: `POSITION`, `NORMAL`, `TEXCOORD_0`, `TEXCOORD_1`, `TANGENT`, `COLOR_0`, `JOINTS_0/1`, `WEIGHTS_0/1`; skinning поддерживается (с эвристикой распределения по костям).
- Материалы/изображения/анимации не применяются: текстуры задаются метаданными `tex1`/`tex2` (scene extras или `.lua` рядом с моделью) и ищутся в `unittextures/`; встроенные анимации не проигрываются.
- Координаты: из Z-up (Blender) в Y-up: по умолчанию `(x,z,-y)`, при `s3ocompat=true` — `(-x,z,y)`.
- Модель получает `MODELTYPE_ASS` (`model.type = MODELTYPE_ASS; // Revise?`), `vertexColor` в Lua = `none|partial|all`.
- Ошибки парсера — `content_error` → dummy-модель + запись в `errors`.

## Assimp-форматы (`.3ds`, `.dae`, `.lwo`, `.obj`, `.blend`)

**Статус:** `VERIFIED_SOURCE`.

### Постобработка Assimp

`ASS_POSTPROCESS_OPTIONS`: `RemoveComponent`, `FindInvalidData`, `CalcTangentSpace`, `GenSmoothNormals`, `Triangulate`, `GenUVCoords`, `SortByPType`, `JoinIdenticalVertices`, `LimitBoneWeights`, `SplitLargeMeshes`. `ASS_IMPORTER_OPTIONS` удаляет камеры, свет, текстуры, анимации и материалы (`AI_CONFIG_PP_RVC_FLAGS`). `SplitLargeMeshes` лимитируется `glslMaxRecommendedVertices` / `glslMaxRecommendedIndices`.

### Pieces и метаданные

- Каждая нода сцены → piece с именем ноды; пустое имя корня → `"$$root$$"`; лишние безымянные/служебные узлы становятся пустыми pieces.
- `<model>.lua` или `<basename>.lua` (если первый не найден) — Lua-таблица метаданных; ошибки парсинга/отсутствие — только лог, используются defaults.
- Поддерживаемые ключи модели: `tex1`, `tex2`, `mins`, `maxs`, `midpos`, `radius`, `height`, `fliptextures` (default **true** для совместимости), `invertteamcolor` (default **true**), `s3ocompat` (default false), `nodenamesfromids` (только `.dae`; swap `id`/`name` в `<node ...>` до Assimp), `pieces` (вложенная таблица piece-метаданных), `parent` внутри piece-таблицы.
- Piece-метаданные: `offset`/`offsetx/y/z`, `rotate`/`rotatex/y/z` (градусы, pre-script baked rotation), `scale`/`scalex/y/z`; поддерживается только равномерный масштаб (неравномерный логируется предупреждением, используется `scale.x`), `parent` переопределяет родителя.
- `BuildPieceHierarchy` применяет `parent` из метаданных; piece без родителя подвешивается к корню; затем `FlattenPieceTree`.

### Координаты, текстуры, skinning

- `aiVectorToFloat3` возвращает `(x,y,z)` без преобразования (комментарий: внутренние координаты Assimp совпадают с движковыми с точностью до handedness); `aiMatrixToMatrix` транспонирует row-major RH → column-major LH. При `s3ocompat=true` корневой piece получает поворот 180° вокруг Y; по умолчанию поворота нет.
- Материалы/текстуры Assimp **не используются для рендера**; текстуры ищутся в таком порядке:
  1. regex-поиск в `unittextures/`: `<modelName>.*`, затем `<modelName>1.*` и `<modelName>2.*`;
  2. в папке модели: `tex1.*`, `tex2.*`, `diffuse.*`, `glow.*`;
  3. текстура первой material-сцены (типы `SPECULAR`, `UNKNOWN`, `DIFFUSE`) → в `tex1`;
  4. `tex1`/`tex2` из Lua-метафайла (высший приоритет).
  Поиск также очищает префикс `//..`, пробует `file`, `unittextures/file`, `modelPath/file`.
- Вершины: нормали/тангенты/bitangent (bitangent инвертируется `-1` для LH→RH), UV0 и UV1, до 4 весов; отсутствующие нормали → `(0,1,0)`; учитываются skinning-bones.
- Skinning: если есть bones, меши (имена мешей) становятся псевдо-pieces; при `numMeshes >= numBones` меши распределяются целиком, иначе по треугольникам; иерархия костей/мешей строится по метаданным.
- Общий лимит pieces и текстуры — как у остальных форматов. Lua-метафайл не поддерживает `model` поля `vertexColor` и не загружает per-vertex color в Assimp (`SVertexData::color` остаётся белым).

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

## Типичные ошибки

| Симптом | Причина | Как исправить |
| --- | --- | --- |
| `content_error` при загрузке `.fbx`/`.stl`/`.ply` | Формат не в whitelist/импортер отключён | Пересохранить в glTF/GLB, S3O или whitelist-формат |
| `glTF` модель без текстур | Материалы/images glTF игнорируются | Указать `tex1`/`tex2` в метафайле или extras |
| 3DO-текстуры не видны | Имя не найдено в 3DO-атласе/teamtex | Проверить имена текстур и `unittextures/tatex/teamtex.txt` |
| Assimp-модель перевёрнута/нет team color | Defaults `fliptextures=true`, `invertteamcolor=true` | Явно задать `false` в метафайле |
| У Assimp-модели пропал цвет вершин | Assimp не загружает per-vertex color | Использовать glTF с `COLOR_0` |
| Модель не проигрывает анимацию | Встроенные анимации не поддерживаются | Скрипт LUS/COB |

## Связанные разделы

- [Модели и пайплайн](index.md)
- [S3O — спецификация](s3o-spec.md)
- [S3O-инструменты](s3o-tools.md)
- [glTF/GLB](gltf.md)
- [Blender workflow](blender-workflow.md)
- [Pieces](model-pieces.md)

## Следующий шаг

Выберите формат и подключите модель по инструкции [models/index.md](index.md).

??? info "Источники и проверка достоверности"
    - Регистрация парсеров: [IModelParser.cpp:57-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L57-L99), [IModelParser.cpp:48-55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L48-L55); лимиты — [3DModelDefs.hpp:6-9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelDefs.hpp#L6-L9); загрузка/кэш/dummy — [models/index.md](index.md).
    - Assimp: [rts/lib/CMakeLists.txt:151-175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L151-L175), [AssParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L51-L71), [AssParser.cpp:192-260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L192-L260), [AssParser.cpp:505-550](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L505-L550), [AssParser.cpp:597-614](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L597-L614), [AssParser.cpp:807-830](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L807-L830), [AssParser.cpp:1053-1100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L1053-L1100), [AssParser.cpp:1130-1185](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L1130-L1185), [AssIO.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssIO.cpp), [AssParser.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.h).
    - 3DO: [3DOParser.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DOParser.h), [3DOParser.cpp:86-103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DOParser.cpp#L86-L103), [3DOParser.cpp:174-208](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DOParser.cpp#L174-L208), [3DOParser.cpp:112-170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DOParser.cpp#L112-L170), [3DOParser.cpp:346-367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DOParser.cpp#L346-L367).
    - glTF: [GLTFParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp), [rts/CMakeLists.txt:87-90](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L87-L90).
    - Статус: `VERIFIED_SOURCE` по исходникам `2026.11.11`; визуальные особенности/рантайм — `PARTIAL`.

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Rendering/Models/AssParser.cpp#L51-L63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L51-L63)
      - [rts/Rendering/Models/AssParser.cpp#L520-L545](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L520-L545)
      - [rts/Rendering/Models/AssParser.cpp#L610-L614](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L610-L614)
      - [rts/Rendering/Models/AssParser.cpp#L65-L71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L65-L71)
      - [rts/Rendering/Models/AssParser.cpp#L80-L95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L80-L95)
