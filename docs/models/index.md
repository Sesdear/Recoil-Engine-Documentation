# Модели и пайплайн загрузки

Чтобы увидеть свою модель, сначала подключите одну простую модель к уже работающему юниту. Проверьте имя и расширение в `objectName`, наличие файла в `objects3d/` и первую ошибку в `infolog.txt`. Текстуры и анимацию добавляйте после того, как модель появилась.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по исходникам `2026.11.11`; инструменты S3O — `VERIFIED_TEST`.

Эта страница объясняет, как Recoil находит и загружает 3D-модели, как подключить модель к юниту или фиче и как проверить результат в игре. Здесь же собраны сведения о поддерживаемых форматах и ссылки на подробные технические статьи раздела.

## Что это такое

**Модель** (3D-модель, `S3DModel` в движке) — файл с геометрией, разбитой на **pieces** (части), и ссылками на текстуры. Для юнита модель задаёт его внешний вид: корпус, башню, ствол, антенну и т. п. Анимацией этих частей занимаются [Unit Scripts](../animations/index.md), а не сам файл модели.

В Recoil одну и ту же модель можно описать одним из поддерживаемых форматов:

| Формат | Расширения | Когда использовать |
| --- | --- | --- |
| **S3O** | `.s3o` | Классический формат Recoil/Spring: простая иерархия частей, две текстуры, без поворотов и skinning. Основной путь для учебных примеров и большинства RTS-моделей. |
| **3DO** | `.3do` | Старый формат TA; поддерживается для совместимости. |
| **glTF / GLB** | `.gltf`, `.glb` | Современный экспорт из Blender: TRS-иерархия, skinning, vertex color (`COLOR_0`), два UV-канала. |
| **Assimp (whitelist)** | `.3ds`, `.dae`, `.lwo`, `.obj`, `.blend` | Импорт старых ассетов; доступны только перечисленные расширения. |

## Зачем это нужно

Без модели юнит либо не загрузится корректно (движок подставит пустую dummy-модель и запишет ошибку), либо будет невидимым/непонятным на карте. Модель также определяет:

- габариты и центр (`radius`, `height`, `midpos`), которые влияют на выделение, тени и камеру;
- имена частей, к которым обращается скрипт юнита (`piece("turret")`, `piece("barrel")`);
- пару текстур (`texture1`, `texture2`), включая маску team color и прозрачность.

Например, в учебном танке `starter_tank.s3o` из шаблона `rts-starter` модель задаёт форму корпуса и башни, а `UnitDef` связывает её с юнитом `aurora_tank` через поле `objectname`.

## Как это работает

Упрощённая последовательность для пользователя:

1. Файл модели кладётся в каталог игры `objects3d/` (путь ищется в VFS игры и basecontent).
2. В определении юнита (`units/<name>.lua`) указывается `objectName = "<файл>"` (ключи def-таблиц регистронезависимы, поэтому в примерах встречается и `objectname`); у фичи (`features/<name>.lua`) — `object = "<файл>"`. Расширение можно не писать, если оно однозначно.
3. При старте игры (или лениво при первом обращении) движок выбирает парсер по расширению, читает геометрию и дерево частей, загружает текстуры из `unittextures/` или по указанному имени.
4. В игре модель рисуется движковым шейдером (`S3O`/`ASS`/`3DO`) или пользовательским материалом; скрипт юнита управляет частями по именам.

```mermaid
flowchart TD
    A["UnitDef.objectName / FeatureDef.object"] --> B["CModelLoader::FindModelPath: objects3d/ + расширение"]
    B --> C["Парсер по расширению: S3O / 3DO / glTF / Assimp"]
    C --> D["Геометрия, pieces, bounds, текстуры"]
    D --> E["Upload: VBO/VAO и S3OTextureHandler"]
    E --> F["Отрисовка модели и доступ к pieces из Lua"]
```

## Практическая реализация

### 1. Подготовьте файлы

Скопируйте готовую модель и её текстуру из шаблона `rts-starter` (или создайте свои):

| Откуда | Куда в игре | Назначение |
| --- | --- | --- |
| `examples/templates/rts-starter/objects3d/starter_tank.s3o` | `objects3d/starter_tank.s3o` | Геометрия юнита |
| `examples/templates/rts-starter/unittextures/starter_unit.tga` | `unittextures/starter_unit.tga` | Диффуз и маска team color |

Готовая структура папки игры:

```text
minimal-game.sdd/
├── units/light_turret.lua
├── objects3d/starter_tank.s3o
└── unittextures/starter_unit.tga
```

> Текстура ищется по имени, записанному внутри S3O (в `texture1`/`texture2`), сначала как путь из VFS, затем как `unittextures/<имя>`. Не переименовывайте текстуру отдельно от модели.

### 2. Подключите модель к юниту

В `units/light_turret.lua` укажите `objectName` (или `objectname` — ключи регистронезависимы). Полный минимальный пример:

```lua
return {
    light_turret = {
        name = "Light Turret",
        description = "My first unit",
        objectname = "starter_tank.s3o", -- файл из objects3d/
        script = "none.lua",             -- без анимаций: NullUnitScript

        health = 450,
        metalcost = 90,
        energycost = 60,
        buildtime = 120,

        canmove = false,
        canattack = false,
        footprintx = 2,
        footprintz = 2,
        sightdistance = 380,

        explodeas = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

Что здесь важно:

- `objectName`/`objectname` — имя файла в `objects3d/`; движок сам попробует зарегистрированные расширения (`3do`, `s3o`, `gltf`, `glb`, затем Assimp-форматы), если расширение не указано.
- `script = "none.lua"` сообщает движку, что COB-скрипта нет; будет использован `NullUnitScript`. Для анимаций см. [animations/index.md](../animations/index.md).
- Для **фичи** используется поле `object` (например, `starter_rock.s3o` в `gamedata/featuredefs.lua`).

### 3. Проверьте в игре

1. Соберите игру (или положите папку `.sdd` в `games/`).
2. Запустите локальный матч и выполните в чате `/cheat`, затем `/give light_turret`.
3. Ожидаемый результат: на карте появляется модель `starter_tank.s3o`; юнит можно выделить; в `infolog.txt` нет строк `[FATAL ERROR]: could not load model ...` и `could not load primary texture`.

Проверка имён частей из Lua (в синхронизированном гаджете или через `/luarules` консоль):

```lua
function gadget:UnitCreated(unitID, unitDefID)
    local pieces = Spring.GetUnitPieceList(unitID)
    Spring.Echo("pieces:", pieces and table.concat(pieces, ", ") or "none")
end
```

Для отладки модели в проекте [04-first-unit-model](../projects/04-first-unit-model.md) есть готовый S3O из двух частей (`base`, `top`), а в [07-animated-unit](../projects/07-animated-unit.md) — модель с частями `base`, `rotor`, `arm`, `tip`.

### 4. Если модель не появилась

| Симптом | Причина | Как исправить / проверить |
| --- | --- | --- |
| `[FATAL ERROR]: could not load model ...` | Файла нет, неверное имя/расширение, ошибка парсера | Проверить путь `objects3d/<имя>` и лог; для S3O — `python3 tools/s3o/s3o_tool.py validate model.s3o --strict` |
| Модель есть, но красная | Не найдена `texture1` | Положить текстуру в `unittextures/` или указать корректное имя внутри S3O |
| Модель чёрная/без деталей | Не найдена `texture2` (подставляется чёрный dummy с непрозрачностью) | Задать `texture2` или учесть fallback |
| Юнит невидим/проваливается | Неверный `midpos`/bounds или модель далеко от origin | Проверить `radius`, `height`, `midpos` в S3O или метаданных glTF |
| Скрипт не находит часть | Имя piece не совпадает с `piece("...")` | Сверить `Spring.GetUnitPieceList(unitID)` и имена в модели |
| Модель «смотрит» не туда | Оси/экспорт (для S3O — Y-up; для glTF — конвертация Z-up) | См. [supported-formats.md](supported-formats.md), [gltf.md](gltf.md), [blender-workflow.md](blender-workflow.md) |

## Пример кода

Полноценный пример — проект [04-first-unit-model](../projects/04-first-unit-model.md): S3O-модель из двух pieces, TGA-текстура с маской team color, `UnitDef` с `objectname` и гаджет, который печатает имена pieces и размеры модели в лог.

Ключевая часть `UnitDef` проекта 04:

```lua
model_unit = {
    name        = "model_unit",
    description = "Демонстрационный юнит с процедурной S3O-моделью из двух pieces.",
    objectname  = "model_unit.s3o",
    script      = "none.lua",
    health      = 420,
    metalcost   = 70,
    energycost  = 30,
    buildtime   = 8,
    canmove     = false,
    canattack   = false,
    collisionvolumetype    = "box",
    collisionvolumescales  = "30 26 36",
    collisionvolumeoffsets = "0 13 0",
    explodeas      = "noweapon",
    selfdestructas = "noweapon",
}
```

Замечание: `radius`/`height` в raw `UnitDef` не задаются — `UnitDefs[id].radius` и `.height` в Lua читают уже загруженную модель. Для S3O размеры берутся из заголовка (`radius`, `height`), а если они `<= 0.01`, вычисляются по bounds; `midpos` всегда берётся из заголовка.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
| --- | --- | --- | --- | --- |
| `objectName` / `objectname` (UnitDef) | string | не задано (определение юнита не загрузится без модели) | Имя файла модели в `objects3d/` | `objectName = "starter_tank.s3o"` |
| `object` (FeatureDef) | string | `""` | Имя файла модели фичи | `object = "starter_rock.s3o"` |
| `script` (UnitDef) | string | `<unitName>.cob` | Имя скрипта в `scripts/`; `"none.lua"` отключает COB | `script = "tank.lua"` |
| `texture1` (S3O header) | string | `""` | Диффуз (RGB) + маска team color (A) | `texture1 = "starter_unit.tga"` |
| `texture2` (S3O header) | string | `""` | Self-illumination (R), reflectivity (G), 1-bit opacity (A) | `texture2 = "starter_unit2.tga"` |
| `radius`, `height` (S3O header) | float | `0` → авторасчёт по bounds | Габариты модели для коллизии/отрисовки | `radius = 25.04`, `height = 26.0` |
| `midx`, `midy`, `midz` (S3O header) | float | `0` | Середина collision sphere относительно origin; не пересчитывается | `midx = 0, midy = 13, midz = 0` |
| `tex1`, `tex2` (glTF/Assimp meta) | string | `""` | Имена текстур в `unittextures/` (glTF — только там) | `tex1 = "myunit_1.dds"` |
| `s3ocompat` (glTF/Assimp meta) | bool | `false` | Конвенция осей при переносе из S3O | `s3ocompat = true` |
| `fliptextures` (Assimp/glTF meta) | bool | `true` для Assimp, `false` для glTF | Перевернуть текстуру по Y | `fliptextures = false` |
| `invertteamcolor` (Assimp/glTF meta) | bool | `true` для Assimp, `false` для glTF | Инвертировать alpha-маску team color в `tex1` | `invertteamcolor = false` |

## Доступные форматы и документы раздела

| Формат | Расширения | Парсер | Статус |
| --- | --- | --- | --- |
| S3O | `.s3o` | `CS3OParser` | `VERIFIED_SOURCE` |
| 3DO | `.3do` | `C3DOParser` | `VERIFIED_SOURCE` |
| glTF / GLB | `.gltf`, `.glb` | `CGLTFParser` (fastgltf) | `VERIFIED_SOURCE` |
| Assimp (whitelist) | `3ds`, `dae`, `lwo`, `obj`, `blend` (если расширение присутствует в списке Assimp) | `CAssParser` | `VERIFIED_SOURCE` |

Подробные материалы:

- [S3O — спецификация](s3o-spec.md) — бинарный формат и практический чек-лист.
- [S3O-инструменты](s3o-tools.md) — Python/C++ валидаторы и конвертеры.
- [Руководство по редактору S3O](s3o-editor-guide.md) — если нужно написать свой редактор.
- [Поддерживаемые форматы](supported-formats.md) — сравнение S3O/3DO/glTF/Assimp.
- [Blender workflow](blender-workflow.md) — экспорт glTF из Blender.
- [Pieces и иерархия](model-pieces.md) — части, LOD, collision volumes.
- [glTF/GLB](gltf.md) — детали парсера glTF.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `could not load model` | Имя файла или путь в `objects3d/` неверны | Проверить регистр имени и наличие файла в VFS; запустить валидатор S3O |
| Модель заменилась на пустую (dummy) | Ошибка парсера `content_error`, превышен лимит pieces | Посмотреть причину в `[FATAL ERROR]` логе; проверить размеры/лимиты |
| `glTF ... invalid primitive type` | В glTF есть `Points`, `Lines`, strips/fans вместо треугольников | Переэкспортировать только `TRIANGLES` |
| Текстура не подхватилась | Для glTF имя указано путём, а не именем в `unittextures/` | Указать `tex1 = "file.dds"` в метафайле/extras |
| Модель «зеркальная» после переноса S3O → glTF | Не выставлен `s3ocompat` | См. [gltf.md](gltf.md) и [blender-workflow.md](blender-workflow.md) |
| Анимация не двигает part | Имя piece не совпадает или скрипт не подключён | Проверить `Spring.GetUnitPieceList` и [animations/index.md](../animations/index.md) |
| LOD не работает | В файле модели нет LOD; это runtime-механизм Lua | Настроить `Spring.UnitRendering` см. [model-pieces.md](model-pieces.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    Recoil загружает модели через единый загрузчик `CModelLoader` (`modelLoader`) и парсеры, реализующие `IModelParser`.

    **Инициализация и жизненный цикл**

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

    - `modelLoader.Init()` регистрирует парсеры и создаёт dummy-модель в `models[0]`; валидные ID моделей начинаются с 1.
    - `RegisterModelFormats` добавляет `"3do"`, `"s3o"`, `"gltf"`, `"glb"`, затем расширения Assimp (нижний регистр), прошедшие whitelist; дубликаты расширений не добавляются.
    - `PreloadModels` (default `true`) загружает модели всех `UnitDef`, `FeatureDef`, `WeaponDef` в `CWorldDrawer::InitPost`; при `ThreadPool::HasThreads()` `PreloadModel` запускает `LoadModel(name, true)` в пуле потоков. В конце `InitPost` вызываются `DrainPreloadFutures(0)`, `UploadVBOs()` и `LogErrors()`.
    - `LoadModel` понижает имя в нижний регистр, ищет/создаёт запись в кэше, при необходимости заполняет модель, ждёт `LOADED` на condition variable, затем (если `preload=false`) вызывает `Upload(model)`.

    **Поиск файла и кэширование**

    `CModelLoader::FindModelPath(name)`:

    1. Пустое имя → пустая строка.
    2. Если у имени нет расширения — перебирает зарегистрированные парсеры по порядку (`3do`, `s3o`, `gltf`, `glb`, затем Assimp-расширения) и проверяет `name + "." + ext` в `SPRING_VFS_ZIP`.
    3. Если `name` существует в VFS — вернуть его.
    4. Если в имени уже есть `objects3d/` — вернуть как есть.
    5. Иначе рекурсивно искать `"objects3d/" + name`.

    `GetCachedModel` нормализует ключ, отбрасывая префикс `objects3d/`, и хранит два ключа: полный путь с расширением и имя без расширения (оба в нижнем регистре). При исчерпании `MAX_MODEL_OBJECTS = 3840` возвращает `models[0]` (dummy) и логирует ошибку.

    **Ошибки загрузки и dummy-модель**

    `ParseModel`:

    - если парсер для расширения не найден — `LoadDummyModel`, затем `content_error`;
    - исключения `content_error` из `parser->Load` перехватываются: модель заменяется dummy-моделью (`MODELTYPE_3DO`, 1 пустая часть, `CollisionVolume` с size `-UpVector`), а пара `(имя, причина)` складывается в `errors`;
    - превышение `MAX_PIECES_PER_MODEL = 65534` (`Engine.maxPiecesPerModel`) также приводит к dummy-модели и `content_error`;
    - `LogErrors()` печатает `[FATAL ERROR]: could not load model ...` и бросает `content_error`, если список ошибок не пуст; вызывается в `CWorldDrawer::Update` каждый новый sim-frame и в `InitPost` при preload. В не-preload режиме ошибки проявятся при первом обновлении;
    - `std::bad_alloc` из пула pieces (61440 pieces) и другие исключения, не являющиеся `content_error`, в `ParseModel` не перехватываются.

    Dummy-модель использует `g3DOParser.AllocPiece()`; `LoadDummyModel` не выставляет `textureType` (остаётся `-1`), но 3DO-ветка рендера не использует `textureType` для выбора текстуры (3DO-атлас).

    **Структура `S3DModel` и постобработка**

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

    `PostProcessGeometry`: для каждой части вызываются `PostProcessGeometry(pieceIndex)` (3DO конвертирует примитивы; базовая реализация выставляет `boneIDsLow/High` на piece index по умолчанию) и `CreateShatterPieces()` (разбиение на 2 варианта × до 10 shatter-частей для flying pieces), затем `S3DModelVAO::ProcessVertices/ProcessIndicies` копируют вершины/индексы в глобальные CPU-буферы и расставляют глобальные offsets.

    `Upload`: `UploadVBOs()`, `textureHandlerS3O.LoadTexture(model)` для не-3DO, освобождение shatter-индексов, `CheckPieceNormals` (debug-лог о нормалях `<0.5`) для не-3DO.

    **Связанные Lua API (фактические имена)**

    В `2026.11.11` **нет** функций `Spring.GetUnitModel*`/`Spring.GetPieceList`. Реально зарегистрированы (см. [docs/lua-api](../lua-api/index.md)):

    - Модель: `Spring.GetModelRootPiece(modelName)`, `Spring.GetModelPieceList(modelName)`, `Spring.GetModelPieceMap(modelName)`.
    - Объект: `Spring.GetUnitRootPiece`, `GetUnitPieceList`, `GetUnitPieceMap`, `GetUnitPieceInfo`, `GetUnitPiecePosDir`, `GetUnitPiecePosition`, `GetUnitPieceDirection`, `GetUnitPieceMatrix` (и аналогичные `GetFeature*`).
    - Управление: `Spring.SetUnitPieceParent`, `SetUnitPieceMatrix`, `SetUnitPieceVisible`, `SetUnitPieceCollisionVolumeData` (и Feature-аналоги), `SetPieceProjectileParams`.
    - Предзагрузка/текстуры: `Spring.PreloadUnitDefModel`, `Spring.PreloadFeatureDefModel`, `Spring.LoadModelTextures(modelName)`.
    - `UnitDef`/`FeatureDef` Lua: `def.modelname`, `def.modelpath`, `def.modeltype`, `def.model` (таблица bounds/mid/texs/vertexColor; загружает модель при обращении).

??? info "Источники и проверка достоверности"
    - [IModelParser.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.h), [IModelParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp) — регистрация форматов, `FindModelPath`, `GetCachedModel`, `PreloadModel`, `LoadModel`, `ParseModel`, `PostProcessGeometry`, `Upload`.
    - [WorldDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L58-L160) — инициализация загрузчика и порядок preload.
    - [IModelParser.cpp:55-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L55-L110), [IModelParser.cpp:284-326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L284-L326), [IModelParser.cpp:402-435](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L402-L435) — детали кэша и ошибок.
    - [IModelParser.cpp:440-462](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L440-L462), [IModelParser.cpp:462-490](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L462-L490) — постобработка и upload.
    - [3DModel.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModel.hpp), [3DModelDefs.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelDefs.hpp) — структура `S3DModel` и лимиты.
    - [LuaSyncedRead.cpp:8721-8769](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8721-L8769), [LuaSyncedRead.cpp:8774-9120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8774-L9120), [LuaSyncedCtrl.cpp:3829-3965](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3829-L3965), [LuaUtils.cpp:767-846](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L767-L846), [LuaUnitDefs.cpp:598-623](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L598-L623) — Lua API.
    - [UnitDef.cpp:649](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L649), [FeatureDefHandler.cpp:122](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L122) — `objectName`/`object`.
    - Учебные примеры: `examples/templates/rts-starter` (S3O-ассеты и `UnitDef`), [04-first-unit-model](../projects/04-first-unit-model.md), [07-animated-unit](../projects/07-animated-unit.md).

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Rendering/Models/IModelParser.cpp#L155-L167](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L155-L167)
      - [rts/Rendering/Models/IModelParser.cpp#L208-L235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L208-L235)
      - [rts/Rendering/Models/IModelParser.cpp#L217-L247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L217-L247)
      - [rts/Rendering/Models/IModelParser.cpp#L328-L365](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L328-L365)
      - [rts/Rendering/Models/IModelParser.cpp#L57-L99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L57-L99)

## Связанные материалы

- [Определения юнитов](../definitions/index.md) — где задаётся `objectName`/`objectname`.
- [Текстуры](../textures/index.md) — как подключить `texture1`/`texture2` и team color.
- [Материалы](../materials/index.md) — пользовательские шейдеры для моделей.
- [Анимации](../animations/index.md) — скрипты частей.
- [S3O — спецификация](s3o-spec.md), [S3O-инструменты](s3o-tools.md).
- [04-first-unit-model](../projects/04-first-unit-model.md) · [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md).

## Следующий шаг

Научитесь подключать текстуры и настраивать team color — переходите к разделу [Текстуры](../textures/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Определения](../definitions/index.md){ .md-button }

[Далее: Текстуры →](../textures/index.md){ .md-button .md-button--primary .lesson-next }

</div>
