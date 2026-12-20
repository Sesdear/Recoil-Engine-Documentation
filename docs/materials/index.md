# Материалы (Lua ObjectRendering)

Материал определяет, как поверхность выглядит при отрисовке; текстура — только одно из его входных изображений. Сначала проверьте модель с обычным материалом, потом меняйте его настройки.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `LuaMaterial.*`, `LuaObjectMaterial.h`, `LuaObjectRendering.cpp`, `LuaObjectDrawer.cpp`, `ModelDrawerState.cpp`; примеры не запускались в движке (`DOCUMENTED`).

Здесь объясняется, что в Recoil называется «материалом», как через Lua назначить юниту или фиче свой шейдер, текстуры и uniforms и как проверить результат. API `Spring.UnitRendering`/`Spring.FeatureRendering` разобрано с фактическими сигнатурами и известными особенностями версии `2026.11.11`.

## Что это такое

В Recoil нет PBR-ассет-пайплайна и полноценной системы материалов в файлах моделей: S3O хранит только две текстуры, материалы glTF/Assimp игнорируются. **Материал** здесь — это runtime-набор состояния рендера для конкретного юнита/фичи, задаваемый через Lua API `Spring.UnitRendering` / `Spring.FeatureRendering`:

- выбор шейдера (встроенный engine-шейдер `"3DO"`, `"S3O"`, `"ASS"` или пользовательский shader program, созданный `gl.CreateShader`);
- два прохода: forward (`standard`) и deferred (`deferred`), для каждого свой shader/uniforms;
- текстуры по текстурным юнитам (`texunit0..N`, `texunits`, структура `LuaMatTexture`);
- uniforms (float/int/matrix) + автоматически подставляемые engine-uniforms;
- display lists (`prelist`/`postlist`);
- состояние: `culling`, `usecamera`, `order`, `uuid`;
- LOD-уровни: `SetLODCount`, материалы на каждый LOD, `lastLOD`, display lists piece-level (`SetPieceList`) и material-level (`SetMaterialDisplayLists`);
- per-object uniforms и team color (`SetDeferredMaterialUniform`/`SetForwardMaterialUniform`);
- material bins — группировка объектов с одинаковым материалом для минимизации переключений состояния.

## Зачем это нужно

- **Подсветить выбранных юнитов** своим цветом или контуром поверх стандартной модели.
- **Сделать нестандартный эффект**: полупрозрачная модель, свечение, кастомное смешивание текстур, запись данных в GBuffer для deferred-шейдера.
- **Переопределить отрисовку объекта** через `uuid`/`DrawMaterial` или полностью через `SetUnitLuaDraw` + `DrawUnit`.
- **Упростить сцену на большом числе объектов**: одинаковые материалы объединяются в один bin и рисуются пакетом.

Пример из практики: в RTS нужно подсветить выбранный танк оранжевым, не меняя его текстуры. Для этого создаётся шейдер с uniform `tint`, назначается материал `"opaque"` на LOD 1 и обновляется per-object uniform `tint` при выделении.

## Как это работает

```mermaid
flowchart LR
    A["gl.CreateShader"] --> B["Таблица материала: shader, texunits, order, culling"]
    B --> C["UnitRendering.SetLODCount(unitID, N)"]
    C --> D["SetMaterial(unitID, lod, 'opaque', matTable)"]
    D --> E["LuaMatBin: объекты с одинаковым материалом"]
    E --> F["DrawOpaque/DrawAlpha/DrawDeferred pass"]
    F --> G["Шейдер + textures + engine uniforms + per-object uniforms"]
```

1. Материал применяется только к объектам `units`/`features` (ObjectRendering); для terrain/water/projectiles используются другие механизмы.
2. Сначала обязательно задайте число LOD через `SetLODCount(objectID, lodCount)`: без этого `LuaObjectMaterialData::Enabled()` возвращает `false` и бины не формируются.
3. Затем для нужного LOD и типа (`"opaque"`, `"alpha"`, `"opaque_reflect"`, `"alpha_reflect"`, `"shadow"`) назначается таблица или `MatRef`, полученный из `GetMaterial`.
4. Движок парсит таблицу, объединяет одинаковые материалы в `LuaMatBin` и при отрисовке выставляет шейдер/текстуры/uniforms. Встроенные движковые шейдеры не принимают пользовательские uniforms — для своих uniform'ов нужен собственный шейдер.
5. По умолчанию модели рисуются стандартным forward-путём; если включён `AllowDeferredModelRendering`, материалы могут писать в GBuffer и шейдиться в `DrawUnitsPostDeferred`/`DrawFeaturesPostDeferred`.

## Практическая реализация

1. **Где выполнять код.** `SetMaterial`/`SetLODCount` обычно вызываются из unsynced LuaUI (например, при выделении или в `UnitCreated` LuaRules unsynced); сам шейдер и таблица материала создаются один раз.
2. **Создайте шейдер.** Для Lua-материалов используется legacy-совместимый GLSL (например, `#version 120`) с встроенными `gl_Vertex`, `gl_Normal`, `gl_MultiTexCoord0`, `gl_ModelViewMatrix`, `gl_ProjectionMatrix` — так же, как в `ModelVertProg.glsl`. Не используйте `layout(location=...)` из GL4 `ModelsVBO` в Lua-материалах.
3. **Подготовьте таблицу материала** с ключами `shader`, `texunit0`/`texunit1`, `order`, `culling` (см. таблицу параметров ниже).
4. **Назначьте материал:** `SetLODCount(unitID, 1)` → `SetMaterial(unitID, 1, "opaque", matTable)`.
5. **Проверка в игре:** включите `DebugGL`/проверьте `infolog.txt` на предупреждения `incorrect key`/`unused uniform`; вызовите `Spring.UnitRendering.Debug(unitID)` — в лог выведется дамп LOD, материалов и бинов. Визуально проверьте цвет/текстуру на выделенном юните.

## Пример кода

Разобранный пример кастомного материала. Части кода можно вставлять в widget `Initialize` и обработчик выделения.

### Часть 1. Шейдер

```lua
-- В widget:Initialize()
local shader = gl.CreateShader({
    vertex = [[
        #version 120
        varying vec2 vUV;
        void main() {
            // В legacy-пути моделей (Lua-материалы всегда идут через него):
            // gl_ModelViewMatrix содержит модельную матрицу (включая piece/unit transform),
            // gl_ProjectionMatrix — projection * view.
            gl_Position = gl_ProjectionMatrix * (gl_ModelViewMatrix * gl_Vertex);
            vUV = gl_MultiTexCoord0.st;
        }
    ]],
    fragment = [[
        #version 120
        uniform sampler2D colorTex;
        uniform vec4 tint;
        varying vec2 vUV;
        void main() {
            gl_FragColor = texture2D(colorTex, vUV) * tint;
        }
    ]],
    uniformInt = { colorTex = 0 },
    uniformFloat = { tint = {1.0, 0.8, 0.5, 1.0} },
})
if not shader then
    Spring.Echo("Shader error:\n" .. gl.GetShaderLog())
    return
end
```

`gl.CreateShader` возвращает внутренний индекс шейдера (и вторым значением сырой GL ID). В `SetMaterial` передаётся именно этот индекс. `uniformInt = { colorTex = 0 }` привязывает сэмплер к texture unit 0.

### Часть 2. Таблица материала и назначение на юнит

```lua
-- Для конкретного юнита (обычно в UnitCreated/RenderUnitCreated или по команде)
local unitID = Spring.GetSelectedUnits()[1]
local matTable = {
    shader = shader,
    texunit0 = "%" .. Spring.GetUnitDefID(unitID) .. ":0",
    order = 10,
    culling = GL.BACK,
}
Spring.UnitRendering.SetLODCount(unitID, 1)
Spring.UnitRendering.SetMaterial(unitID, 1, "opaque", matTable)
```

`texunit0 = "%<unitDefID>:0"` — ссылочная строка на `texture1` модели этого `UnitDef` (см. [texture-reference-strings.md](../textures/texture-reference-strings.md)); текстуры биндятся автоматически, вызывать `gl.Texture` не нужно.

### Часть 3. Обновление per-object uniform

```lua
-- Обновление per-object uniform (например, подсветка выбранного юнита)
Spring.UnitRendering.SetForwardMaterialUniform(unitID, "opaque", 1, "tint", GL.FLOAT_VEC4, {1.0, 0.2, 0.2, 1.0})
```

Аргументы: `(objectID, materialName, lodLevel, uniformName, uniformType, uniformData)`. Второй аргумент — **имя материала** (`"opaque"`), третий — LOD (1-based).

### Часть 4. Проверка и отладка

```lua
-- В консоли LuaUI или из отладочного виджета
Spring.UnitRendering.Debug(unitID)
-- В логе ищем строки о LOD/материалах/бинах и предупреждения парсера
```

## Описание параметров

### API `Spring.UnitRendering` / `Spring.FeatureRendering`

Обе таблицы реализуют один и тот же `LuaObjectRenderingImpl` с `objType` (`LUAOBJ_UNIT`/`LUAOBJ_FEATURE`); имена методов совпадают. Сгенерированный справочник: [docs/lua-api/namespaces/spring-unitrendering.md](../lua-api/namespaces/spring-unitrendering.md), [spring-featurerendering.md](../lua-api/namespaces/spring-featurerendering.md).

| Функция | Параметры | Назначение |
| --- | --- | --- |
| `SetLODCount(objectID, lodCount)` | `lodCount` 1..1024 (clamp) | задать число LOD-уровней |
| `GetLODCount(objectID)` | — | `lodCount, currentLOD` |
| `SetLODLength(objectID, lodLevel, length)` | `lodLevel` 1-based | порог length-per-pixel |
| `SetLODDistance(objectID, lodLevel, lodDist)` | `lodLevel` 1-based | порог расстояния (масштабируется под 45° FOV) |
| `SetMaterial(objectID, lodLevel, materialName, matRefOrTable)` | `materialName` ∈ `"opaque"`, `"alpha"`, `"opaque_reflect"`, `"alpha_reflect"`, `"shadow"`; `lodLevel` 1-based; четвёртый аргумент — userdata `MatRef` из `GetMaterial` или Lua-таблица материала | установить материал на LOD |
| `GetMaterial(objectID, materialName, materialTable)` | **внимание:** фактический код парсит аргументы как `(materialName, materialTable)` — сигнатура в doc-блоке/инвентаре может отличаться | получить `MatRef` (с ref-count) |
| `SetMaterialLastLOD(objectID, materialName, lastLOD)` | `lastLOD` 1-based | последний LOD, использующий материал |
| `SetMaterialDisplayLists(objectID, lodLevel, materialName, preListID, postListID)` | списки из `gl.CreateList` | display lists до/после материала |
| `SetPieceList(objectID, lodLevel, piece, displayListID?)` | `lodLevel`/`piece` 1-based; без 4-го аргумента сбрасывает | display list на piece для LOD |
| `SetDeferredMaterialUniform(objectID, materialName, lodLevel, uniformName, uniformType, uniformData)` | `uniformType` — GL-константа (`GL.FLOAT`, `GL.FLOAT_VEC3`, `GL.FLOAT_MAT4`/`GL_FLOAT_MAT4`, ...), данные — массив чисел (реализация `SetMaterialUniform`) | per-object uniform для deferred pass; второй аргумент — имя материала, а не LOD |
| `SetForwardMaterialUniform(...)` | то же | per-object uniform для forward pass |
| `ClearDeferredMaterialUniform(objectID, materialName, lodLevel, "$obj"\|"$all"\|uniformName)` | **фактическая ошибка:** в коде вызывает `ClearMaterialUniform(..., LUASHADER_PASS_FWD)`, а `ClearForwardMaterialUniform` — `LUASHADER_PASS_DFR` (проходы перепутаны) | очистить per-object uniform (`$obj`, `$all` или имя uniform) |
| `SetUnitLuaDraw(unitID, enable)` / `SetFeatureLuaDraw(featureID, enable)` / `SetProjectileLuaDraw(projectileID, enable)` | bool | отключить стандартную отрисовку и получать `DrawUnit`/`DrawFeature`/`DrawProjectile` callin (если он возвращает `true` — отрисовка Lua) |
| `Debug(objectID)` | — | дамп LOD/материалов/бинов в лог |

> **Внимание к фактическим сигнатурам:** в `LuaObjectRendering.cpp` `GetMaterial` читает аргумент 1 как `materialName`, а аргумент 2 как таблицу материала (а не `objectID, lodLevel, materialName`), а `SetDeferredMaterialUniform`/`SetForwardMaterialUniform` читают `(objectID, materialName, lodLevel, uniformName, uniformType, uniformData)`. В `Clear*MaterialUniform` перепутаны FWD/DFR проходы — это баг реализации `2026.11.11` (`VERIFIED_SOURCE`).

### Формат таблицы материала (`LuaMaterial::Parse`)

`SetMaterial` принимает Lua-таблицу; ключи (регистр не важен, `StringToLower`):

| Ключ | Тип | По умолчанию | Назначение | Пример |
| --- | --- | --- | --- | --- |
| `shader` / `standardShader` / `deferredShader` | число или строка | — | число — индекс custom shader program (из `gl.CreateShader` того же Lua handle) → `LUASHADER_GL`; строка `"3DO"`, `"S3O"`, `"ASS"` → engine shader; иное → `LUASHADER_NONE` | `shader = shaderID` |
| `uniforms` / `standardUniforms` / `deferredUniforms` | table | — | таблицы uniform name → значение/массив (int/float/matrix); для custom shader. Engine-shader не принимает custom uniforms (warning в `Validate`) | `standardUniforms = { tint = {1,0,0,1} }` |
| `texunitN` или `texunits = {[0]=..., ...}` | string или table | — | строка-ссылка на текстуру (`%id:0`, `$...`, `!N`, `*N`, `:qualifiers:file`) или таблица `{tex = "...", enable = true}`; максимум `MAX_TEXTURE_UNITS` | `texunit0 = "%5:0"` |
| `prelist`, `postlist` | number | — | ID display list из `gl.CreateList` | `prelist = listID` |
| `uuid` | number | — | уникальный числовой ID; при `uuid >= 0` включается `DrawMaterial(materialUUID, drawMode)` callin (если вернуть `true`, движок пропускает стандартную отрисовку бина) | `uuid = 42` |
| `order` | number | `0` | сортировка бинов | `order = 10` |
| `culling` | GLenum | — | `GL.FRONT`, `GL.BACK`, `0` = выключить culling (`GL_CULL_FACE`) | `culling = GL.BACK` |
| `usecamera` | bool | `true` | `false` — при отрисовке сбрасывает modelview матрицу (`glPushMatrix; glLoadIdentity`) для экранных материалов | `usecamera = false` |

### Автоматические engine-uniforms

`LuaMatUniforms::AutoLink` ищет в пользовательском шейдере uniform'ы с именами (CamelCase или camelCase):

| Uniform | Тип | Значение |
| --- | --- | --- |
| `ViewMatrix`/`viewMatrix`, `ProjectionMatrix`/`projMatrix`, `ViewProjectionMatrix`/`viprMatrix` | `mat4` | матрицы активной камеры |
| `ViewMatrixInverse`/`viewMatrixInv`, `ProjectionMatrixInverse`/`projMatrixInv`, `ViewProjectionMatrixInverse`/`viprMatrixInv` | `mat4` | обратные матрицы |
| `ShadowMatrix`/`shadowMatrix`, `ShadowParams`/`shadowParams` | `mat4`, `vec4` | shadow-матрица и параметры |
| `CameraPos`/`camPos`, `CameraDir`/`camDir`, `SunDir`/`sunDir` | `vec3` | позиция/направление камеры, направление солнца |
| `RndVec`/`rndVec` | `vec3` | случайный вектор (guRNG) на кадр |
| `SimFrame`/`simFrame`, `VisFrame`/`visFrame` (`DrawFrame`) | `int` | synced frame / draw frame |
| `TeamColor`/`teamColor` | `vec4` | цвет команды (alpha — `teamCol.a`) |

Дополнительные алиасы имён (см. `GetEngineNameUniformPairs`): `Camera` → `viewMatrix`, `ViewProjMatrix`/`ViPrMatrix` → `viprMatrix`, `ViewMatrixInv`/`ProjMatrixInv`/`ViPrMatrixInv`, `Shadow` → `shadowMatrix`, `SunPos` → `sunDir`, `DrawFrame` → `visFrame`.

`LuaMatUniforms::Validate` проверяет типы активных uniform'ов, совпадающих с engine-set; engine shaders не должны получать пользовательские uniforms.

## Deferred и forward прохождение

- По умолчанию `AllowDeferredModelRendering = false`; при `true` (и валидном GBuffer) `LuaObjectDrawer::Update` создаёт/обновляет GBuffer (`GeometryBuffer`: norm/diff/spec/emit/misc/color/depth), затем в `CModelDrawerBase::DrawImpl` перед forward-проходом вызывается `LuaObjectDrawer::DrawDeferredPass(lot)`:
  - binding FBO GBuffer, `game->SetDrawMode(gameDeferredDraw)`, очистка при `bufferClearFlags`, отрисовка opaque pass в GBuffer, затем `DrawUnitsPostDeferred`/`DrawFeaturesPostDeferred` callin (если `notifyEventFlags`), возврат viewport.
- В deferred pass кастомный материал должен предоставить deferred shader (`shader = ...` или `deferredShader`); GBuffer-аттачи доступны Lua-шейдерам как `$model_gbuffer_normtex/difftex/spectex/emittex/misctex/zvaltex` (MISCTEX — пользовательские данные). `ModelGBufferHDREmissive` (default false) переводит emissive-аттач в RGBA16F при активном `SceneTarget=hdr`.
- `Spring.SetDrawModelsDeferred(unitsDeferred, featuresDeferred, unitsForward?, featuresForward?)` включает/выключает проходы; `Spring.UnitRendering.SetMaterialLastLOD(objectID, materialName, lastLOD)` / `Spring.FeatureRendering.SetMaterialLastLOD(...)` управляют последним LOD для материала.
- Сортировка бинов (`LuaMaterial::Compare`) сравнивает order, shaders FWD/DFR, textures, useCamera, culling, pre/post lists, uniforms — одинаковые материалы объединяются в один `LuaMatBin`, что снижает стоимость переключений.

## Отличия от PBR и ограничения

- Нет металличности/шероховатости/нормал-карт как встроенных свойств; модель освещается fixed-function/GLSL-модельным шейдером (Blinn-Phong + reflection/glow из `texture2`). PBR-подобное поведение можно сделать только собственным shader program + материалами.
- Материалы glTF/Assimp не импортируются; S3O-пара текстур имеет фиксированную семантику каналов.
- Материалы применяются только к units/features (ObjectRendering), не к terrain/water/projectiles.
- LOD-материалы и display lists требуют `SetLODCount`; без него `LuaObjectMaterialData::Enabled()` false и бины не формируются.
- Ошибки в Lua-таблицах материалов обычно логируются (`incorrect key`, `unused uniform`) и не прерывают игру; проверяйте лог.
- При использовании `SetUnitLuaDraw` движок не рисует стандартную модель; callin `DrawUnit(unitID, drawMode)` должен вернуть `true`, чтобы подавить стандартную отрисовку; не забывайте `gl.UseShader(0)`/восстановление состояния.
- **Путь отрисовки Lua-материалов — legacy GLSL** (`CUnitDrawerGLSL::DrawUnitTrans`, `glPushMatrix/glMultMatrixf` и фиксированные массивы `glVertexPointer/glNormalPointer/glTexCoordPointer`): в шейдере используйте встроенные `gl_Vertex`, `gl_Normal`, `gl_MultiTexCoord0`, `gl_ModelViewMatrix` (модельная матрица) и `gl_ProjectionMatrix` (projection × view), как в движковом `ModelVertProg.glsl`. Атрибуты `layout(location=0..6)` из `ModelsVBO`/GL4-пути здесь не привязываются автоматически; глобальные UBO/SSBO движка (`gl.GetEngineUniformBufferDef`, `gl.GetEngineModelUniformDataDef`) при этом доступны, если контекст GL4 (проверяйте `Platform.glHaveGL4`), но для GL4-шейдеров с `ModelsVBO` используйте [../shaders/lua-shader-examples.md](../shaders/lua-shader-examples.md), а не Lua-материалы.
- В примере используется GLSL 1.20 compatibility (как в `ModelVertProg.glsl`); `#version 130` тоже работает в compatibility-профиле, но `gl_*` built-ins могут быть недоступны в core-контексте.
- Пользовательские шейдеры не обязаны иметь `teamColor` uniform; per-object `tint` задаётся через `Set*MaterialUniform` (не забывайте о перепутанных `Clear*` в 2026.11.11).
- Для кастомной отрисовки без material-пайплайна используйте `SetUnitLuaDraw` + callin `DrawUnit` и `gl.Unit`/`gl.UnitRaw`/`gl.UnitPiece*`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| Материал вообще не применяется | Не вызван `SetLODCount` или неверный `lodLevel` (нумерация 1-based) | Вызвать `SetLODCount(unitID, N)` до `SetMaterial`; проверить `Spring.UnitRendering.GetLODCount(unitID)` |
| Шейдер не компилируется | Ошибка GLSL или пустой `gl.GetShaderLog()` при ошибке линковки | Проверить `if not shader then Spring.Echo(gl.GetShaderLog()) end` и совпадение `varying`/`in/out` |
| В логе `unused uniform`/`incorrect key` | Опечатка в ключе таблицы материала или uniform не используется | Сверить ключи с таблицей; для engine-шейдера убрать custom uniforms |
| Uniform не меняется | Передан не тот pass/LOD/имя материала или `Clear*` перепутан | Для forward — `SetForwardMaterialUniform`; помнить о баге `Clear*`; проверять `Debug(unitID)` |
| Текстура в шейдере чёрная | Не задан sampler (`uniformInt`) или не указан `texunit0` | Задать `uniformInt = { colorTex = 0 }` и `texunit0 = "%id:0"` |
| `GetMaterial` возвращает ошибку | Фактическая сигнатура `(materialName, materialTable)`, а не `(objectID, lod, name)` | Передавать имя материала строкой и таблицу вторым аргументом |
| Deferred-материал не рисуется | Не включён `AllowDeferredModelRendering` или нет deferred shader | Включить конфиг, задать `deferredShader`/`shader`; проверить GBuffer |
| После Lua Draw пропал UI | Не восстановили состояние GL | Вернуть `gl.UseShader(0)`, blend/depth/FBO/VAO |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    Ключевые классы:

    - `LuaMaterial` — распарсенный материал (`shaders[2]`, `uniforms[2]`, `textures[MAX_TEXTURE_UNITS]`, `preList`/`postList`, `uuid`, `order`, `cullingMode`, `useCamera`, `type`).
    - `LuaMatBin : LuaMaterial` — разделяемый ref-counted экземпляр с списками units/features; `LuaMatHandler` хранит bins по типам (`LUAMAT_ALPHA`, `LUAMAT_OPAQUE`, `LUAMAT_ALPHA_REFLECT`, `LUAMAT_OPAQUE_REFLECT`, `LUAMAT_SHADOW`) и возвращает `LuaMatRef`.
    - `LuaObjectMaterialData` / `LuaObjectMaterial` / `LuaObjectLODMaterial` — на каждый объект: LOD count/current LOD/lengths и массив материалов по 5 типам и LOD'ам; `preDisplayList`/`postDisplayList` и `LuaMatRef`.
    - `LuaObjectDrawer` — собирает bins во время `Update` (добавляет объекты в материал при проходе draw flags), рисует батчи, управляет deferred/forward, LOD-факторами и вызовами `DrawMaterial`.

    `LuaMaterial::Parse` читает ключи без учёта регистра; для `shader`/`uniforms` поддерживает префиксы `standard`/`deferred` (иначе forward). `LuaMatUniforms::AutoLink` ищет CamelCase/camelCase-имена движковых uniform'ов; `Validate` проверяет типы активных uniform'ов и предупреждает о пользовательских uniform'ах у непользовательского шейдера.

    Deferred-путь: `LuaObjectDrawer::DrawDeferredPass(lot)` биндит `GeometryBuffer`, выставляет `gameDeferredDraw`, очищает буферы и рисует opaque pass в GBuffer; затем вызывает `DrawUnitsPostDeferred`/`DrawFeaturesPostDeferred`. GBuffer-аттачи (`$model_gbuffer_*`) доступны Lua-шейдерам как ссылочные строки.

    `SetUnitLuaDraw` выставляет флаг `luaDraw`; в `CModelDrawerBase` для такого объекта стандартный путь заменяется вызовом `DrawUnit(unitID, drawMode)`, а `return true` подавляет стандартную отрисовку.

??? info "Источники и проверка достоверности"
    - [LuaMaterial.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMaterial.h), [LuaMaterial.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMaterial.cpp) — структура материала, парсер, `AutoLink`, `Validate`, `Compare`.
    - [LuaObjectMaterial.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectMaterial.h) — LOD-данные и ref-count.
    - [LuaObjectRendering.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp) — реализация `Spring.UnitRendering`/`FeatureRendering`; фактические сигнатуры и перепутанные `Clear*`.
    - [LuaObjectDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/LuaObjectDrawer.cpp) — bins, deferred GBuffer, отрисовка.
    - [ModelDrawerState.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawerState.cpp) — team color/alpha-проходы для legacy и GL4 путей.
    - Сгенерированный справочник: [spring-unitrendering.md](../lua-api/namespaces/spring-unitrendering.md), [spring-featurerendering.md](../lua-api/namespaces/spring-featurerendering.md).
    - Статус: `VERIFIED_SOURCE` по коду; примеры помечены `DOCUMENTED` (в рантайме не запускались).

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Lua/LuaMaterial.cpp#L229-L330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMaterial.cpp#L229-L330)
      - [rts/Lua/LuaMaterial.cpp#L570-L650](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMaterial.cpp#L570-L650)
      - [rts/Lua/LuaMaterial.h#L305-L370](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMaterial.h#L305-L370)
      - [rts/Lua/LuaMaterial.h#L372-L440](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMaterial.h#L372-L440)

## Связанные материалы

- [Pieces и LOD](../models/model-pieces.md)
- [Рендеринг: пайплайн](../rendering/pipeline.md)
- [Шейдеры](../shaders/index.md)
- [OpenGL API](../rendering/opengl-api.md)
- [Текстуры: ссылочные строки](../textures/texture-reference-strings.md)
- [Lua API: Spring.UnitRendering](../lua-api/namespaces/spring-unitrendering.md)

## Следующий шаг

Настройте анимацию частей юнита с помощью Lua Unit Script — переходите к разделу [Анимации](../animations/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Текстуры](../textures/index.md){ .md-button }

[Далее: Анимации →](../animations/index.md){ .md-button .md-button--primary .lesson-next }

</div>
