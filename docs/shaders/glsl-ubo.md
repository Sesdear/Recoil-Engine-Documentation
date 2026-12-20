# GLSL: UBO, SSBO и встроенные униформы движка

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по [UniformConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/UniformConstants.h), [UniformConstants.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/UniformConstants.cpp), [ModelsMemStorageDefs.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelsMemStorageDefs.h), [ModelsDataUploader.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ModelsDataUploader.h), [LuaShaders.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaShaders.cpp), [ModelVertProgGL4.glsl](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelVertProgGL4.glsl). В рантайме не проверялось (`PARTIAL`).

Справочник по глобальным буферам движка, доступным Lua-шейдерам: какие UBO/SSBO существуют, их binding'и, поля и как подставить определения в свой GLSL. Полезен при написании GL4-шейдеров с матрицами камеры, параметрами мира и данными моделей.

## Быстрый старт

```lua
local uboDefs = gl.GetEngineUniformBufferDef(0) .. "\n" .. gl.GetEngineUniformBufferDef(1)
-- подставить в исходник после #version вместо маркера //##UBO##
```

Проверьте `Platform.glHaveGL4` перед вызовом: без него `gl.GetEngineUniformBufferDef` не вернёт данных.

## Доступность

- `UniformConstants::Supported()` требует `VBO::IsSupported(GL_UNIFORM_BUFFER)` и `GL_ARB_shading_language_420pack`; на практике нужен GL4-контекст (`Platform.glHaveGL4`). Без поддержки `gl.GetEngineUniformBufferDef(index)` возвращает 0 значений, а `UniformConstants::Bind()`/`Update()` — no-op.
- `gl.GetEngineUniformBufferDef(0)` → `layout(std140, binding = 0) uniform UniformMatricesBuffer { ... };`
- `gl.GetEngineUniformBufferDef(1)` → `layout(std140, binding = 1) uniform UniformParamsBuffer { ... };`
- Значения обновляются раз в кадр в `CGame::UpdateUnsynced` (`UniformConstants::Update()`) и биндятся в `CGame::Draw` (`UniformConstants::Bind()`), поэтому шейдеры видят актуальные матрицы/параметры без ручной привязки UBO.

> Имя GLSL-блока не обязано совпадать с C++ именем: в `ModelVertProgGL4.glsl` блок binding 0 назван `UniformMatrixBuffer`, а `gl.GetEngineUniformBufferDef(0)` возвращает `UniformMatricesBuffer`. Важны `std140`, `binding` и порядок/типы полей — обращение к членам идёт по глобальным именам (`cameraViewProj`, `teamColor[...]` и т. п.).

## UBO 0 — `UniformMatricesBuffer` (binding 0)

Только `mat4`:

| Поле | Что содержит |
| --- | --- |
| `screenView`, `screenProj`, `screenViewProj` | экранные матрицы (`globalRendering->screen*`) для UI/2D |
| `cameraView`, `cameraProj`, `cameraViewProj` | матрицы основной камеры игрока (`CAMTYPE_PLAYER`) |
| `cameraBillboardView` | `cameraView * camera->GetBillBoardMatrix()` для билбордов (верхние 3×3 можно обнулить в шейдере) |
| `cameraViewInv`, `cameraProjInv`, `cameraViewProjInv` | обратные матрицы камеры |
| `shadowView`, `shadowProj`, `shadowViewProj` | матрицы shadow-камеры (`SHADOWMAT_TYPE_DRAWING`) |
| `reflectionView`, `reflectionProj`, `reflectionViewProj` | матрицы камеры отражений (`CAMTYPE_UWREFL`/`CopyStateReflect`) |
| `orthoProj01` | ортопроекция `[0,1]` (`ClipOrthoProj01`) |
| `mmDrawView`, `mmDrawProj`, `mmDrawViewProj` | матрицы миникарты для Draw |
| `mmDrawIMMView`, `mmDrawIMMProj`, `mmDrawIMMViewProj` | матрицы миникарты (heightmap → MM) |
| `mmDrawDimView`, `mmDrawDimProj`, `mmDrawDimViewProj` | матрицы размеров миникарты |

## UBO 1 — `UniformParamsBuffer` (binding 1)

| Поле | Тип | Содержимое (по `UpdateParamsImpl`) |
| --- | --- | --- |
| `rndVec3` | `vec3` | случайный вектор, новый каждый draw-кадр (`guRNG.NextVector()`) |
| `renderCaps` | `uint` | бит 0 = `supportClipSpaceControl`; остальные биты зарезервированы/0 |
| `timeInfo` | `vec4` | `x` = `gs->frameNum` (сим-кадр), `y` = `drawSeconds` (время рендера в секундах), `z` = интерполированное unsynced-время симуляции `(LuaSimFrame + timeOffset)/GAME_SPEED`, `w` = `timeOffset` (доля интерполяции кадра 0..1) |
| `viewGeometry` | `vec4` | `viewSizeX, viewSizeY, viewPosX, viewPosY` |
| `mapSize` | `vec4` | `mapx, mapy, pwr2mapx, pwr2mapy`, умноженные на `SQUARE_SIZE` (8) — размер мира в elmo |
| `mapHeight` | `vec4` | `minCur, maxCur, minInit, maxInit` высоты карты |
| `fogColor` | `vec4` | цвет тумана `sky->fogColor.rgb, 1` (fallback `0.7,0.7,0.8,1`) |
| `fogParams` | `vec4` | `fogStart*far, fogEnd*far, 0, 1/(fogEnd*far - fogStart*far)` — для линейного тумана: `fogFactor = clamp((fogParams.y - dist) * fogParams.w, 0, 1)` |
| `sunDir` | `vec4` | `sky->GetLight()->GetLightDir()`: `xyz` — направление, `w` — интенсивность |
| `sunAmbientModel`, `sunAmbientMap` | `vec4` | ambient для моделей / карты |
| `sunDiffuseModel`, `sunDiffuseMap` | `vec4` | diffuse для моделей / карты |
| `sunSpecularModel`, `sunSpecularMap` | `vec4` | `xyz` — specular-цвет, `w` — `specularExponent` |
| `shadowDensity` | `vec4` | `x` = `groundShadowDensity`, `y` = `modelShadowDensity`, `z/w` = 0 |
| `windInfo` | `vec4` | `xyz` — текущий вектор ветра, `w` — сила ветра |
| `mouseScreenPos` | `vec2` | позиция курсора в экранных координатах (перевёрнутая по Y под GL) |
| `mouseStatus` | `uint` | биты: 0 LMB, 1 MMB, 2 RMB, 3 offscreen, 4 mmbScroll, 5 locked |
| `mouseUnused` | `uint` | 0 |
| `mouseWorldPos` | `vec4` | `xyz` — точка под курсором (юнит/фича/террейн), `w=1` если валидна, `0` если вне карты/дальности |
| `teamColor[2048]` | `vec4[2048]` | `[0..254]` — цвета команд (RGBA /255), `[255]` зарезервирован, `[256..2047]` — кастомная палитра (`MAX_CUSTOM_COLORS = 1792`, `CCustomColorPalette`) |

## `ModelUniformData` (SSBO binding 1)

Per-unit/feature SSBO `layout(std140, binding = 1) readonly buffer ModelUniformData` — 128 байт на объект, `alignas(16)` ([ModelsMemStorageDefs.h:6-51](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelsMemStorageDefs.h#L6-L51)). Определение для шейдера возвращает `gl.GetEngineModelUniformDataDef()` (параметр `index` в C++ игнорируется; всегда binding 1). Сгенерированный GLSL:

```glsl
layout(std140, binding = 1) readonly buffer ModelUniformData {
    uint composite1;   // union с struct { uint8 drawFlag; uint8 unused1; uint16 id; }
    uint composite2;   // union с struct { uint8 teamID; uint8 unused2; uint16 unused3; }
    uint unused4;
    uint unused5;
    float maxHealth;
    float health;
    float unused6;
    float unused7;
    vec4 drawPos;      // float4 drawPos (world space)
    vec4 speed;        // float4 speed
    vec4 userDefined[4]; // float userDefined[16] в C++ (std140-массив из 4 vec4)
};
```

- `composite1`: в little-endian `drawFlag` — младшие 8 бит (`& 0xFF`), `id` — биты 16..31 (`>> 16`); `composite2`: `teamID` — младшие 8 бит. Для обычного чтения полей в шейдере используйте `maxHealth`, `health`, `drawPos`, `speed`, `userDefined`.
- **Важно про массив в SSBO:** `gl.GetEngineModelUniformDataDef()` возвращает GLSL-блок **одного** элемента `ModelUniformData` (`readonly buffer ModelUniformData { ... };`, binding 1), тогда как в GPU-буфере лежит массив таких 128-байтовых записей. Чтобы читать запись по смещению `instData.y` (`SInstanceData::uniOffset`), объявите в шейдере структуру и SSBO-массив с тем же `std140`-layout (128 байт на элемент):

```glsl
struct ModelUniformData {
    uint composite1;
    uint composite2;
    uint unused4;
    uint unused5;
    float maxHealth;
    float health;
    float unused6;
    float unused7;
    vec4 drawPos;
    vec4 speed;
    vec4 userDefined[4];
};
layout(std140, binding = 1) readonly buffer ModelUniformDataArray {
    ModelUniformData data[];
};
// в шейдере: data[instData.y].userDefined[0], data[instData.y].health и т.д.
```

  (Сгенерированный `gl.GetEngineModelUniformDataDef()` текст можно использовать как справку по полям/типам, но не как готовое объявление массива.)
- Запись `userDefined` из Lua: `gl.SetUnitBufferUniforms(unitID, values, offset?)` / `gl.SetFeatureBufferUniforms(featureID, values, offset?)` — до 16 float; значения копируются в `userDefined[offset..]`, возвращается число записанных float (0, если пусто). В шейдере это `userDefined[0..3]` (`vec4`): например `gl.SetUnitBufferUniforms(id, {r,g,b,a}, 0)` → `data[uniOffset].userDefined[0] = vec4(r,g,b,a)`. Работает для юнитов/фич, присутствующих в `ModelUniformsUploader`; для `UnitDef`/`FeatureDef` offset `uniOffset` не используется. Запись меняет CPU-хранилище, а на GPU оно попадает в ближайшем `modelUniformsUploader.Update()` в `CGame::UpdateUnsynced` (до `Draw`), поэтому задавайте значения до начала draw-кадра (например, в `GameFrame`/`Update`), а не внутри `DrawWorld` в том же кадре; между кадрами возможна задержка в 1 кадр.
- Смещение конкретного объекта в SSBO передаётся в шейдер через `SInstanceData::uniOffset` (`instData.y` в `ModelVertProgGL4.glsl`), а для ручного Lua-доступа размер буфера даёт `gl.GetEngineModelUniformDataSize()` → `sizeInElems, sizeInElems * 128`.
- SSBO движка пересоздаётся/растёт (`ELEM_COUNT0 = 4096`, шаг 2048 элементов) и обновляется `ModelUniformsUploader::Update()` каждый кадр; в GLSL-шейдере, запущенном через `VAO:Submit`, `instData.y` из `InstanceDataFrom*` уже содержит корректный offset.

## `TransformBuffer` (SSBO binding 0)

SSBO трансформов (`TransformsUploader`, binding 0) не имеет Lua-хелпера для GLSL-определения; в движковых шейдерах используется так ([ModelVertProgGL4.glsl:88-94](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelVertProgGL4.glsl#L88-L94)):

```glsl
struct Transform {
    vec4 quat;  // кватернион (x,y,z,w)
    vec4 trSc;  // xyz = translation, w = uniform scale
};
layout(std140, binding = 0) readonly buffer TransformBuffer {
    Transform transforms[];
};
```

- Размер элемента — 32 байта; начальный размер буфера — `65536` элементов (`1 << 16`), шаг роста — `16384` ([ModelsDataUploader.h:52-53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ModelsDataUploader.h#L52-L53)).
- В `ModelVertProgGL4.glsl` для обычного режима (`MATMODE_NORMAL`) по `instData.x` лежат пары prev/curr трансформов для каждого piece (`transforms[instData.x + 2*(1+bone)]`), для `MATMODE_ARRAY` — мировая матрица по `instData.x + 0/1`, а bind-pose всегда по `instData.w + bone`. Для собственного шейдера проще всего использовать `InstanceDataFromUnitIDs` и читать `transforms[instData.w + ...]` как bind-pose (как в `GetModelSpaceVertex` при `matrixMode == STATIC/ARRAY`).

## Ограничения и ошибки

| Симптом | Причина |
| --- | --- |
| `gl.GetEngineUniformBufferDef` возвращает `nil`/0 значений | нет `Platform.glHaveGL4` или `UniformConstants::Supported()==false` |
| UBO-поля «съезжают»/мусор | неверный `layout(std140)`/`binding`, не совпали типы (например, `vec3+uint` вместо `vec4`), или блок объявлен с именем экземпляра и обращение не через поля |
| `teamColor` чёрный у части команд | используется `teamID` вместо `paletteIndex` (11 бит из `instData.z & 0x7FF`; 256..2047 — custom palette) |
| `gl.SetUnitBufferUniforms` возвращает 0 | пустой массив или offset >= 16 |
| `ModelUniformData` не обновляется | SSBO binding 1 занят вашим же буфером (`VBO:BindBufferRange(1, ...)`), не переопределяйте зарезервированные binding 0/1 для модельных шейдеров |

## Типичные ошибки

| Ошибка | Как исправить |
| --- | --- |
| Вставка UBO до `#version` | Всегда вставлять блоки UBO после строки `#version` |
| Использование `gl.GetEngineModelUniformDataDef()` как массива | Объявить структуру + `data[]` с тем же std140-layout |
| Ожидание мгновенного обновления `userDefined` в том же `DrawWorld` | Задавать значения в `Update`/`GameFrame`; обновление на GPU — в `UpdateUnsynced` |
| Переопределение binding 0/1 своими UBO/SSBO | Использовать другие binding'и (например, 4–15) |
| Неверная раскладка полей ModelUniformData | Сверяться с таблицей выше; сохранять порядок и типы |

## Связанные разделы

- [Шейдеры: архитектура](index.md)
- [Примеры Lua-шейдеров](lua-shader-examples.md)
- [Lua VBO/VAO](../rendering/lua-vbo-vao.md)
- [Свет и тени](../rendering/lights-shadows.md)
- [OpenGL API](../rendering/opengl-api.md)

## Следующий шаг

Практические примеры шейдеров: [Примеры Lua-шейдеров](lua-shader-examples.md).

??? info "Источники и проверка достоверности"
    - [UniformConstants.cpp:110-114, 242-260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/UniformConstants.cpp#L110-L260), [UniformConstants.h:92](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/UniformConstants.h#L92)
    - [ModelsMemStorageDefs.h:6-51](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelsMemStorageDefs.h#L6-L51), [ModelsDataUploader.h:52-53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ModelsDataUploader.h#L52-L53)
    - [ModelVertProgGL4.glsl:88-94](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelVertProgGL4.glsl#L88-L94)
    - [LuaShaders.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaShaders.cpp) — `GetEngineUniformBufferDef`, `GetEngineModelUniformDataDef`, `SetUnitBufferUniforms`
    - Статус `VERIFIED_SOURCE`; в рантайме не проверялось (`PARTIAL`).

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Rendering/UniformConstants.cpp#L110-L114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/UniformConstants.cpp#L110-L114)
