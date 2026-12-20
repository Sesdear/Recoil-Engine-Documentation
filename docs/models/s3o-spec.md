# S3O — спецификация бинарного формата

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (структуры, смещения и парсер сверены с исходниками `2026.11.11`, offsetof/sizeof проверены компиляцией C++; инструменты и roundtrip проверены `VERIFIED_TEST`).

Страница описывает бинарный формат S3O: заголовок, дерево частей, вершины, примитивы и текстуры. Она нужна тем, кто пишет свой экспортёр/валидатор или разбирает проблемы загрузки S3O. Для обычного подключения модели к юниту достаточно [models/index.md](index.md) и готовых [S3O-инструментов](s3o-tools.md).

## Быстрый практический чек-лист

- [ ] Файл начинается с `magic = "Spring unit\0"`, `version = 0`, `collisionData = 0`.
- [ ] `rootPiece` — один корень; имена частей уникальны, непусты, без NUL, короткие ASCII/UTF-8.
- [ ] `primitiveType = 0` (треугольники); strips (`1`) и quads (`2`) преобразованы в треугольники до экспорта.
- [ ] Нормали единичные, без NaN/Inf; UV один набор; координаты Y-up (модель стоит на `Y=0`).
- [ ] `texture1` (RGB диффуз + A маска team color) и `texture2` (R glow, G reflectivity, A opacity) — относительные имена, находящиеся в VFS или `unittextures/`.
- [ ] `radius`/`height` либо заданы, либо `<= 0.01` для авторасчёта; `midpos` задан осознанно (не пересчитывается).
- [ ] Валидация: `python3 tools/s3o/s3o_tool.py validate model.s3o --strict`; затем проверка в игре (`/give <unit>`).
- [ ] `model.s3o` лежит в `objects3d/`, текстуры — в `unittextures/`; в `UnitDef` задано `objectname = "model.s3o"`.

## Назначение и место в пайплайне

S3O — собственный бинарный формат статической геометрии Recoil/Spring. Файл содержит:

- общий bounding-ориентир (`radius`, `height`, `midpos`), который может быть переопределён расчётом по вершинам;
- дерево pieces (частей) с именами и локальными смещениями относительно родителя;
- вершины (позиция, нормаль, UV), индексы и тип примитивов для каждой части;
- имена двух текстур (`texture1`, `texture2`).

В S3O **нет** поворотов, масштабов, skinning, анимаций, встраиваемых материалов, per-vertex color, набора из нескольких UV-каналов, collision data, tangent/bitangent, LOD-геометрии. Всё это либо вычисляется движком, либо задаётся вне S3O: в `UnitDef`/`FeatureDef` (`objectName`), Lua-скриптах, метаданных glTF/Assimp или через Lua API.

## Общие свойства

| Свойство | Значение | Статус |
| --- | --- | --- |
| Порядок байт | little-endian; на big-endian вызывается `swap()` для целых/float | `VERIFIED_SOURCE` ([byteorder.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/byteorder.h#L21-L127)) |
| Выравнивание структур | естественное для `int`/`float` (4 байта), `#pragma pack` отсутствует; все поля 4-байтовые, padding отсутствует | `VERIFIED_SOURCE` + `VERIFIED_TEST` (offsetof) |
| `sizeof(Piece)` | 52 байта (13 × 4) | `VERIFIED_TEST` |
| `sizeof(Vertex)` | 32 байта (8 × 4) | `VERIFIED_TEST` |
| `sizeof(S3OHeader)` | 52 байта (`char[12]` + 10 × 4) | `VERIFIED_TEST` |
| Строки | NUL-terminated байтовые строки в любом месте файла; адресуются 32-битными смещениями от начала файла | `VERIFIED_SOURCE` |
| Массив children | таблица 32-битных смещений на структуры `Piece` | `VERIFIED_SOURCE` |
| `magic` | 12 байт: `"Spring unit\0"` | `VERIFIED_SOURCE`; **парсер движка magic не проверяет** ([S3OParser.cpp:55-64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L55-L64)) |
| `version` | 0 (документировано в `s3o.h`); парсер движка значение не проверяет | `VERIFIED_SOURCE` |

> **Важно:** движок читает `Piece*` и `Vertex*` прямо из буфера файла (`reinterpret_cast`) и на big-endian мутирует буфер через `swap()`. На little-endian `swab*InPlace` — no-op. Наш `tools/s3o/s3o.py` и `s3o_reader.cpp` читают little-endian переносимо, без мутаций и с проверками границ.

## `S3OHeader` — 52 байта

| Offset | Size | C-тип | Поле | Смысл |
| ---: | ---: | --- | --- | --- |
| 0 | 12 | `char[12]` | `magic` | `"Spring unit\0"`; движок не валидирует |
| 12 | 4 | `int32` | `version` | 0; движок не валидирует |
| 16 | 4 | `float` | `radius` | Радиус коллизионной сферы; если `<= 0.01f`, движок считает `CalcDrawRadius()` по bounds |
| 20 | 4 | `float` | `height` | Высота модели; если `<= 0.01f`, движок считает `CalcDrawHeight()` |
| 24 | 4 | `float` | `midx` | X середины collision sphere относительно origin (модельные координаты) |
| 28 | 4 | `float` | `midy` | Y середины |
| 32 | 4 | `float` | `midz` | Z середины |
| 36 | 4 | `int32` | `rootPiece` | Смещение от начала файла до корневой `Piece` |
| 40 | 4 | `int32` | `collisionData` | Должен быть 0; движок не читает и не проверяет |
| 44 | 4 | `int32` | `texture1` | Смещение на NUL-terminated имя первой текстуры; 0 = пустая строка |
| 48 | 4 | `int32` | `texture2` | Смещение на NUL-terminated имя второй текстуры; 0 = пустая строка |

Код: [s3o.h:69-96](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/s3o.h#L69-L96). `midx/midy/midz` присваиваются `model.relMidPos` без fallback ([S3OParser.cpp:76-83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L76-L83)).

## `Piece` — 52 байта

| Offset | Size | C-тип | Поле | Смысл |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | `int32` | `name` | Смещение на NUL-terminated имя части |
| 4 | 4 | `int32` | `numchildren` | Число дочерних частей |
| 8 | 4 | `int32` | `children` | Смещение на таблицу `numchildren` × `int32` смещений на `Piece` |
| 12 | 4 | `int32` | `numVertices` | Число вершин |
| 16 | 4 | `int32` | `vertices` | Смещение на массив `Vertex[numVertices]` |
| 20 | 4 | `int32` | `vertexType` | Зарезервировано, 0; движок поле не использует |
| 24 | 4 | `int32` | `primitiveType` | 0 = triangles, 1 = triangle strip, 2 = quads; иное значение не преобразуется |
| 28 | 4 | `int32` | `vertexTableSize` | Число индексов |
| 32 | 4 | `int32` | `vertexTable` | Смещение на массив `uint32[vertexTableSize]` |
| 36 | 4 | `int32` | `collisionData` | Должен быть 0; движок не использует |
| 40 | 4 | `float` | `xoffset` | X-смещение относительно родителя, в модельных единицах (elmo) |
| 44 | 4 | `float` | `yoffset` | Y-смещение относительно родителя |
| 48 | 4 | `float` | `zoffset` | Z-смещение относительно родителя |

Код: [s3o.h:10-49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/s3o.h#L10-L49), чтение: [S3OParser.cpp:104-182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L104-L182).

- Имя читается как C-строка по смещению; движок не проверяет границы и NUL.
- `goffset = offset + parent->goffset` — накопленное смещение в model space; вращения/масштаба в S3O нет ([S3OParser.cpp:152-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L152-L166)).
- `FlattenPieceTree` кладёт части в `pieceObjects` в DFS pre-order (корень первым), см. [3DModel.cpp:96-120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModel.cpp#L96-L120).
- `player->primType` инициализируется `primitiveType`; для `0/1/2` затем вызывается `Trianglize()`.

## `Vertex` — 32 байта

| Offset | Size | C-тип | Поле | Смысл |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | `float` | `xpos` | Позиция X относительно origin части |
| 4 | 4 | `float` | `ypos` | Позиция Y |
| 8 | 4 | `float` | `zpos` | Позиция Z |
| 12 | 4 | `float` | `xnormal` | Нормаль X (локальная для части) |
| 16 | 4 | `float` | `ynormal` | Нормаль Y |
| 20 | 4 | `float` | `znormal` | Нормаль Z |
| 24 | 4 | `float` | `texu` | U-координата |
| 28 | 4 | `float` | `texv` | V-координата |

Код: [s3o.h:52-67](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/s3o.h#L52-L67). При загрузке ([S3OParser.cpp:134-151](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L134-L151)):

- если все компоненты нормали конечны (`float3::CheckNaNs()` здесь возвращает `true` для отсутствия NaN/Inf — [float3.h:784-786](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/float3.h#L784-L786)), нормаль нормализуется `SafeANormalize()`; нулевой вектор остаётся нулевым;
- если есть NaN/Inf — нормаль заменяется на `ZeroVector`;
- UV копируются в **оба** канала `SVertexData::texCoords[0]` и `texCoords[1]` — у S3O один UV-набор;
- tangent/bitangent в файле нет: `ModelUtils::CalculateTangents` вычисляет их из позиций и UV после триангуляции (нулевые/дегенеративные UV дают нулевые тангенты);
- отсутствует per-vertex color: `SVertexData::color` остаётся белым (`255,255,255,255`).

## Примитивы и алгоритм `Trianglize`

Константы: [S3OParser.h:13-17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.h#L13-L17).

| `primitiveType` | Значение | Ожидаемые индексы | Поведение движка |
| ---: | --- | --- | --- |
| 0 | `S3O_PRIMTYPE_TRIANGLES` | длина кратна 3 | индексы используются как есть; неполный треугольник отсекается GPU |
| 1 | `S3O_PRIMTYPE_TRIANGLE_STRIP` | strip; маркер конца `0xFFFFFFFF` (`-1U`) | конвертируется в список треугольников (см. дефект ниже) |
| 2 | `S3O_PRIMTYPE_QUADS` | длина кратна 4 | каждый quad `(a,b,c,d)` → `(a,b,c), (a,c,d)`; если длина не кратна 4 — `indices.clear()` |
| иное | — | — | `Trianglize()` ничего не делает; `primType` остаётся неизвестным, индексы рисуются как `GL_TRIANGLES` |

Исходный код `SS3OPiece::Trianglize` — [S3OParser.cpp:197-254](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L197-L254). Для quads:

```text
[a0,a1,a2,a3, b0,b1,b2,b3] -> [a0,a1,a2, a0,a2,a3, b0,b1,b2, b0,b2,b3]
```

### Дефект triangle strips в 2026.11.11

??? warning "Дефект Trianglize для strips"
    В ветке `S3O_PRIMTYPE_TRIANGLE_STRIP` код буквально делает:

    ```cpp
    decltype(indices) newIndices;
    newIndices.resize(indices.size() * 3); // заполняет 3*n нулями!
    for (size_t i = 0; (i + 2) < indices.size(); ++i) {
        if (indices[i + 0] == -1 || indices[i + 1] == -1 || indices[i + 2] == -1) continue;
        newIndices.push_back(indices[i + 0]);
        newIndices.push_back(indices[i + 1]);
        newIndices.push_back(indices[i + 2]);
    }
    ```

    Следствия (`VERIFIED_SOURCE`):

    1. В начало списка попадает `3 * N` нулевых индексов (ссылки на вершину 0), создавая паразитные треугольники.
    2. Треугольники генерируются без чередования порядка обхода (winding), хотя strip по определению меняет ориентацию через один треугольник; после конверсии часть треугольников обращена назад.
    3. Маркер `0xFFFFFFFF` (`-1`) допустим только для strips; окно из трёх индексов, содержащее маркер, пропускается.
    4. При `indices.size() < 3` геометрия очищается и тип становится `TRIANGLES`.

    Наш `tools/s3o/s3o.py` предоставляет `triangulate_indices(..., engine_compat=True)` для воспроизведения этого поведения и по умолчанию корректный алгоритм (чередование winding, разбиение по `0xFFFFFFFF`). Валидатор выдаёт предупреждение `strip_engine_bug` для любого `primitiveType = 1`. **Практическая рекомендация:** храните в S3O только `primitiveType = 0` (треугольники) или конвертируйте strips/quads в треугольники до экспорта.

## Координатная система, UV, текстуры, team color

- Движок использует Y-up (`UpVector = (0,1,0)`, `FwdVector = (0,0,1)` — [float3.h:885-887](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/float3.h#L885-L887)). `CS3OParser` **не выполняет** никаких преобразований осей: вершины, нормали и смещения попадают в модель как записаны (с точностью до нормализации нормалей). S3O-модели создаются в Y-up.
- Winding: движок включает `GL_CULL_FACE` с `GL_BACK` для непрозрачных моделей ([ModelDrawerState.cpp:49-50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawerState.cpp#L49-L50)); порядок обхода вершин (CCW для лицевой стороны в принятой в движке системе) определяется соглашением модели/инструмента. Проверяйте на реальной модели в игре.
- UV не преобразуются парсером. Для DDS-файлов загрузчик `nv_dds` по умолчанию переворачивает изображение (кроме путей, содержащих `unitpics`) — [Bitmap.cpp:1229-1260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1229-L1260); для остальных форматов используется DevIL с `IL_ORIGIN_UPPER_LEFT`. Это влияет на визуальную ориентацию V, сами UV в S3O не меняются.
- `texture1` (RGB + A) — диффузный цвет (RGB) и маска team color (A); `texture2` (R, G, A) — self-illumination (R), reflectivity (G), 1-bit opacity (A >= 0.5). Подробнее: [team-color.md](../textures/team-color.md), [s3o-texture-handler.md](../textures/s3o-texture-handler.md). В шейдере `mix(diffuse, teamColor, tex1.a)`, `alpha = teamCol.a * (tex2.a >= 0.5)` ([ModelFragProgGL4.glsl](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelFragProgGL4.glsl#L101-L114)).
- `CS3OParser` вызывает `textureHandlerS3O.PreloadTexture(&model, false, false)` — `invertAxis=false`, `invertAlpha=false` ([S3OParser.cpp:70-74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L70-L74)). Опции `fliptextures`/`invertteamcolor` относятся к метаданным Assimp/glTF, а не к S3O.
- Пути текстур: движок сначала пытается открыть строку как есть, затем `"unittextures/" + имя` ([S3OTextureHandler.cpp:165-172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L165-L172)). Отсутствующая `tex1` заменяется красным dummy-пикселем, отсутствующая `tex2` — чёрным dummy с A=1 (непрозрачным), см. [S3OTextureHandler.cpp:165-188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L165-L188).

## Алгоритм загрузки (`CS3OParser::Load` + `LoadPiece`)

```text
CS3OParser::Load(model, name)
 ├─ CFileHandler(name) → если нет файла: content_error
 ├─ если size < sizeof(S3OHeader) (52): content_error "corrupted header"
 ├─ memcpy header; header.swap()
 ├─ model.name/type=MODELTYPE_S3O/numPieces=0
 ├─ model.texs[0/1] = header.texture1/2 ? (char*)&fileBuf[offset] : ""
 ├─ model.mins/maxs = DEF_MIN_SIZE/DEF_MAX_SIZE
 ├─ textureHandlerS3O.PreloadTexture(&model, invertAxis=false, invertAlpha=false)
 ├─ root = LoadPiece(model, nullptr, fileBuf, header.rootPiece)
 ├─ model.FlattenPieceTree(root)          // DFS pre-order, root=pieceObjects[0]
 ├─ model.radius = header.radius <= 0.01 ? CalcDrawRadius() : header.radius
 ├─ model.height = header.height <= 0.01 ? CalcDrawHeight() : header.height
 └─ model.relMidPos = (header.midx, header.midy, header.midz)
```

`LoadPiece` ([S3OParser.cpp:104-182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L104-L182)):

1. Проверяет только `offset + sizeof(Piece) <= buf.size()`, иначе `content_error "[S3OParser] corrupted piece for model-file ..."`.
2. `model->numPieces++`, аллокация `SS3OPiece` из пула (`AllocPiece`).
3. Читает `offset`, `primType`, `name`, `parent`; назначает `parentModel`.
4. Читает вершины count'ом `numVertices` (если `> 0`), swap каждого `Vertex`, нормализация/ZeroVector, UV в два канала.
5. Читает индексы `vertexTableSize` (если `> 0`), каждый `swabDWord`.
6. Вычисляет `goffset`, `Trianglize()`, `SetVertexTangents()`, `SetMinMaxExtends()`, обновляет `model.mins/maxs`, создаёт локальный `CollisionVolume('b','z', maxs-mins, (maxs+mins)/2)`.
7. Рекурсивно загружает `numchildren` дочерних частей по смещениям из таблицы.

`AllocPiece` ([S3OParser.cpp:85-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L85-L102)): пул общий на все S3O-модели, лениво аллоцируется размером `MAX_MODEL_OBJECTS * AVG_MODEL_PIECES = 3840 * 16 = 61440`; при исчерпании бросает `std::bad_alloc` (не `content_error`, поэтому не перехватывается в `CModelLoader::ParseModel`).

`CModelLoader::ParseModel` после `parser->Load()` проверяет `model.numPieces > MAX_PIECES_PER_MODEL` (65534) и при превышении заменяет модель dummy-моделью и добавляет `content_error` ([IModelParser.cpp:402-435](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L402-L435)). `MAX_MODEL_OBJECTS = 3840`, `MAX_PIECES_PER_MODEL = 65535 - 1`, `AVG_MODEL_PIECES = 16` ([3DModelDefs.hpp:6-9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelDefs.hpp#L6-L9), `Engine.maxPiecesPerModel`).

### Обработка повреждённых файлов: что реально проверяет движок

| Ситуация | Поведение движка (`2026.11.11`) | Поведение `tools/s3o` |
| --- | --- | --- |
| размер < 52 | `content_error` «corrupted header» | `S3OParseError` |
| неверный `magic`/`version`/`collisionData` | **не проверяется**; `magic`/`version` игнорируются, `collisionData` не используется | валидатор: ошибка/предупреждение |
| `rootPiece` или смещение piece вне файла | проверка `(offset + 52) > size`; отрицательный offset может пройти арифметику и привести к UB (выход за буфер) | ошибка границ |
| `numVertices`/`vertexTableSize`/`numchildren` < 0 | не проверяется; преобразование в `size_t`/большие размеры → `bad_alloc`/падение | ошибка |
| смещения вершин/индексов/children/name/texture вне файла | **нет проверки границ** (кроме piece header); чтение за пределами `std::vector` = UB/аварийный доступ | ошибка границ |
| строка без NUL | чтение до случайного NUL/за пределы буфера | ошибка `unterminated string` |
| цикл/повторное использование offset piece | бесконечная рекурсия/повторная загрузка (swap in-place на big-endian усугубляет) | ошибка «cycle or shared piece» |
| > 65534 pieces | проверка в `CModelLoader::ParseModel` после загрузки; dummy-модель + ошибка | ошибка валидатора/ридера |
| > 61440 pieces суммарно | `AllocPiece` бросает `std::bad_alloc` | предупреждение `piece_pool` |
| strip `primitiveType=1` | см. дефект `Trianglize` | предупреждение `strip_engine_bug` |
| `radius/height <= 0.01` | fallback по bounds | `info` `radius_fallback`/`height_fallback` |

## Что хранится в S3O, а что — вне файла

| Данные | Где задаются |
| --- | --- |
| Вершины, нормали, UV, индексы, primitiveType | S3O (`Piece` + `Vertex`) |
| Имена частей и дерево parent/child | S3O (`Piece.name`, `children`) |
| Локальные смещения частей (`offset`) | S3O (`xoffset/yoffset/zoffset`); поворотов/масштабов нет |
| `radius`, `height`, `midpos` | S3O header; `radius/height` могут быть пересчитаны, `midpos` — нет |
| Имена двух текстур | S3O header (`texture1`, `texture2`), загружаются из VFS / `unittextures/` |
| Выбор файла модели для юнита/фичи | `UnitDef`/`FeatureDef` поле `objectName` → `SolidObjectDef::modelName` ([UnitDef.cpp:649](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L649)); Lua `UnitDefs[id].modelname/modelpath/model` — read-only |
| Метаданные `tex1/tex2/midpos/radius/fliptextures/invertteamcolor/s3ocompat` | Не для S3O: читаются из `.lua`/extras для Assimp/glTF (`ModelUtils::GetModelParams` [ModelUtils.cpp:301-326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelUtils.cpp#L301-L326)) |
| Вращение/масштаб частей, анимации, skinning | Только glTF/Assimp (Assimp — baked rotation/scale, glTF — TRS + skinning); S3O не поддерживает |
| Collision volume частей | Не в S3O: вычисляется как локальный AABB (`CollisionVolume`), переопределяется в runtime через Lua (`Spring.SetUnitPieceCollisionVolumeData`) |
| per-vertex color (COLOR_0) | Только glTF; S3O всегда белый (`255,255,255,255`) |
| Материалы, произвольные шейдеры, LOD | Lua ObjectRendering (`Spring.UnitRendering`/`FeatureRendering`), см. [materials/index.md](../materials/index.md), [model-pieces.md](model-pieces.md) |

### Про `s3ocompat` и форматы, отличные от S3O

`s3ocompat` не является полем S3O. Это булев параметр метаданных моделей glTF/GLB и Assimp:

- **glTF/GLB** ([GLTFModelAxisConversion.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFModelAxisConversion.hpp#L20-L47)): исходные координаты Blender Z-up конвертируются в Y-up:
  - по умолчанию: `(x, y, z) -> (x, z, -y)`;
  - `s3ocompat = true`: `(x, y, z) -> (-x, z, y)`.
  Конверсия применяется к вершинам, нормалям, тангентам, смещениям/поворотам узлов. В changelog 2026-09 отмечено, что у существующих glTF-моделей с `s3ocompat=true` поменялись оси Y/Z анимаций — проверяйте скрипты. `midpos/mins/maxs` из метаданных интерпретируются уже в координатах движка и не конвертируются.
- **Assimp**: при `s3ocompat = true` корневая часть получает поворот на 180° вокруг Y (`CQuaternion(0, 1, 0, 0)`), см. [AssParser.cpp:610-614](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L610-L614); по умолчанию поворота нет. В changelog 2025-06 это описано как экспериментальный right-handed/left-handed flip.
- Для S3O никакой конверсии осей нет.

## Ограничения и рекомендации

- Пишите `version = 0`, `collisionData = 0` в header и piece, `vertexType = 0`, `primitiveType = 0` (треугольники), имена частей — уникальные, непустые, без NUL, короткие ASCII/UTF-8.
- `texture1`/`texture2` — относительные имена, которые движок найдёт в VFS или в `unittextures/`; для team color корректно задайте альфа-канал `texture1` и 1-bit opacity в `texture2`.
- Не полагайтесь на strip/quads в текущей версии движка без проверки; используйте инструмент `triangulate_indices` или конвертер.
- Проверяйте модель `python3 tools/s3o/s3o_tool.py validate model.s3o --strict` и C++ читателем `s3o_reader`.
- В S3O хранится только `name/offset/geometry/textures/bounds`; редактору и пайплайну для поворотов/масштабов/анимаций нужен либо запечённый в вершины результат, либо glTF/Assimp.

## Типичные ошибки

| Ошибка | Последствие | Как исправить |
| --- | --- | --- |
| `primitiveType = 1` (strip) | Паразитные нулевые треугольники и неверный winding из-за дефекта `Trianglize` | Конвертировать в triangles (`primitiveType = 0`) |
| `midpos` не задан | Центр модели/камера/иконки смещены (не пересчитывается) | Задать `midx/midy/midz` |
| Пустой `texture2` | Чёрный dummy с A=1 (модель без свечения/отражений, но непрозрачная) | Указать `texture2`, если нужны glow/reflectivity |
| Неверные нормали/NaN | Тёмное или некорректное освещение, `bad_normals` | Пересчитать нормали; валидировать |
| `magic`/`version` неверны | Движок не заметит, но сторонние инструменты/валидатор сообщат | Исправить заголовок |
| Файл повреждён/смещения вне файла | UB или падение движка | Проверить строгим ридером/валидатором до запуска |
| Слишком много pieces | Пул 61440/лимит 65534 → `bad_alloc`/dummy | Уменьшить число частей |

## Связанные материалы

- [Модели и пайплайн загрузки](index.md)
- [S3O-инструменты](s3o-tools.md)
- [Руководство по редактору S3O](s3o-editor-guide.md)
- [Форматы моделей](supported-formats.md)
- [Модели и pieces](model-pieces.md)
- [S3O Texture Handler](../textures/s3o-texture-handler.md)
- [Team color](../textures/team-color.md)

## Следующий шаг

Проверьте и сконвертируйте модель готовыми инструментами — [S3O-инструменты](s3o-tools.md).

??? info "Источники и проверка достоверности"
    Формат описан по исходникам [s3o.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/s3o.h), [S3OParser.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.h), [S3OParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp), [S3OTextureHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp), [3DModel.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModel.hpp), [3DModelPiece.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelPiece.cpp), [ModelUtils.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelUtils.cpp), [IModelParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp), [ModelFragProgGL4.glsl](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelFragProgGL4.glsl).

    - `VERIFIED_SOURCE`: `s3o.h`, `S3OParser.cpp`, `3DModel*.cpp/hpp`, `ModelUtils.cpp`, `IModelParser.cpp`, `S3OTextureHandler.cpp`, `ModelFragProgGL4.glsl`.
    - `VERIFIED_TEST`: размеры/смещения (`tools/s3o/s3o.py`, `tests/test_s3o.py`, компиляция layout-проверки `g++`), roundtrip и повреждённые файлы; `s3o_reader` скомпилирован `g++ -std=c++20 -O2 -Wall -Wextra` и запущен на сгенерированном файле и реальном `fir_tree_large.s3o` из `cont/base/springcontent/objects3d`.
    - Не проверялось в рантайме движка: визуальный рендер сгенерированного куба и ориентация UV/winding в конкретной игре (`PARTIAL`).
