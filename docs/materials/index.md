# Материалы (Lua ObjectRendering)

**Статус:** `VERIFIED_SOURCE` по `LuaMaterial.*`, `LuaObjectMaterial.h`, `LuaObjectRendering.cpp`, `LuaObjectDrawer.cpp`, `ModelDrawerState.cpp`; примеры не запускались в движке (`DOCUMENTED`).

## Что такое «материал» в Recoil

В Recoil нет PBR-ассет-пайплайна и полноценной системы материалов в файлах моделей (S3O хранит только две текстуры; материалы glTF/Assimp игнорируются). «Материал» — это runtime-набор состояния рендера для юнитов/фич через Lua API `Spring.UnitRendering` / `Spring.FeatureRendering`:

- выбор шейдера (встроенный engine-шейдер `"3DO"`, `"S3O"`, `"ASS"` или пользовательский shader program, созданный `gl.CreateShader`);
- два прохода: forward (`standard`) и deferred (`deferred`), для каждого свой shader/uniforms;
- текстуры по текстурным юнитам (`texunit0..N`, `texunits`);
- uniforms (float/int/matrix) + автоматически подставляемые engine-uniforms;
- display lists (`prelist`/`postlist`);
- состояние: `culling`, `usecamera`, `order`, `uuid`;
- LOD-уровни (`SetLODCount`, материалы на каждый LOD), `lastLOD`, display lists piece-level (`SetPieceList`) и material-level (`SetMaterialDisplayLists`);
- per-object uniforms и team color (`SetDeferredMaterialUniform`/`SetForwardMaterialUniform`);
- material bins — группировка объектов с одинаковым материалом для минимизации переключений состояния (сортировка по стоимости смены шейдера/текстур/uniforms).

Ключевые классы:

- `LuaMaterial` — распарсенный материал (shaders[2], uniforms[2], textures[MAX_TEXTURE_UNITS], preList/postList, uuid, order, cullingMode, useCamera, type) ([LuaMaterial.h:305-370](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMaterial.h#L305-L370)).
- `LuaMatBin : LuaMaterial` — разделяемый ref-counted экземпляр с списками units/features; `LuaMatHandler` хранит bins по типам (`LUAMAT_ALPHA`, `LUAMAT_OPAQUE`, `LUAMAT_ALPHA_REFLECT`, `LUAMAT_OPAQUE_REFLECT`, `LUAMAT_SHADOW`) и возвращает `LuaMatRef` ([LuaMaterial.h:372-440](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMaterial.h#L372-L440)).
- `LuaObjectMaterialData` / `LuaObjectMaterial` / `LuaObjectLODMaterial` — на каждый объект: LOD count/current LOD/lengths и массив материалов по 5 типам и LOD'ам; `preDisplayList`/`postDisplayList` и `LuaMatRef` ([LuaObjectMaterial.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectMaterial.h)).
- `LuaObjectDrawer` — собирает bins во время Update (добавляет объекты в материал при проходе draw flags), рисует батчи, управляет deferred/forward, LOD-факторами и вызовами `DrawMaterial` ([LuaObjectDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/LuaObjectDrawer.cpp)).

## API `Spring.UnitRendering` / `Spring.FeatureRendering`

Обе таблицы реализуют один и тот же `LuaObjectRenderingImpl` с `objType` (`LUAOBJ_UNIT`/`LUAOBJ_FEATURE`); имена методов совпадают ([LuaObjectRendering.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp), сгенерированный справочник: [docs/lua-api/namespaces/spring-unitrendering.md](../lua-api/namespaces/spring-unitrendering.md), [spring-featurerendering.md](../lua-api/namespaces/spring-featurerendering.md)).

| Функция | Параметры | Назначение |
| --- | --- | --- |
| `SetLODCount(objectID, lodCount)` | `lodCount` 1..1024 (clamp) | задать число LOD-уровней |
| `GetLODCount(objectID)` | — | `lodCount, currentLOD` |
| `SetLODLength(objectID, lodLevel, length)` | `lodLevel` 1-based | порог length-per-pixel |
| `SetLODDistance(objectID, lodLevel, lodDist)` | `lodLevel` 1-based | порог расстояния (масштабируется под 45° FOV) |
| `SetMaterial(objectID, lodLevel, materialName, matRefOrTable)` | `materialName` ∈ `"opaque"`, `"alpha"`, `"opaque_reflect"`, `"alpha_reflect"`, `"shadow"`; `lodLevel` 1-based; четвёртый аргумент — userdata `MatRef` из `GetMaterial` или Lua-таблица материала | установить материал на LOD |
| `GetMaterial(objectID, materialName, materialTable)` | обратите внимание: фактический код парсит аргументы как `(materialName, materialTable)`! Сигнатура в doc-блоке/инвентаре может отличаться от фактической — см. ниже | получить `MatRef` (с ref-count) |
| `SetMaterialLastLOD(objectID, materialName, lastLOD)` | `lastLOD` 1-based | последний LOD, использующий материал |
| `SetMaterialDisplayLists(objectID, lodLevel, materialName, preListID, postListID)` | списки из `gl.CreateList` | display lists до/после материала |
| `SetPieceList(objectID, lodLevel, piece, displayListID?)` | `lodLevel`/`piece` 1-based; без 4-го аргумента сбрасывает | display list на piece для LOD |
| `SetDeferredMaterialUniform(objectID, materialName, lodLevel, uniformName, uniformType, uniformData)` | `uniformType` — GL-константа (`GL.FLOAT`, `GL.FLOAT_VEC3`, `GL_FLOAT_MAT4`, ...), данные — массив чисел | per-object uniform для deferred pass; второй аргумент — имя материала, а не LOD (см. код `SetMaterialUniform`) |
| `SetForwardMaterialUniform(...)` | то же | per-object uniform для forward pass |
| `ClearDeferredMaterialUniform(objectID, materialName, lodLevel, "$obj"|"$all"|uniformName)` | **фактическая ошибка:** `ClearDeferredMaterialUniform` в коде вызывает `ClearMaterialUniform(..., LUASHADER_PASS_FWD)`, а `ClearForwardMaterialUniform` — `LUASHADER_PASS_DFR` (перепутаны проходы!) | очистить per-object uniform |
| `SetUnitLuaDraw(unitID, enable)` / `SetFeatureLuaDraw(featureID, enable)` / `SetProjectileLuaDraw(projectileID, enable)` | bool | отключить стандартную отрисовку и получать `DrawUnit`/`DrawFeature`/`DrawProjectile` callin (если он возвращает true — отрисовка Lua) |
| `Debug(objectID)` | — | дамп LOD/материалов/бинов в лог |

> **Внимание к фактическим сигнатурам:** в `LuaObjectRendering.cpp` `GetMaterial` читает аргумент 1 как `materialName` и аргумент 2 как таблицу материала (а не `objectID, lodLevel, materialName`), а `SetDeferredMaterialUniform`/`SetForwardMaterialUniform` читают `(objectID, materialName, lodLevel, uniformName, uniformType, uniformData)` — сверяйтесь с C++ и сгенерированным справочником. В `Clear*MaterialUniform` перепутаны FWD/DFR проходы — это баг реализации `2026.11.11` (`VERIFIED_SOURCE`).

### Формат таблицы материала (`LuaMaterial::Parse`)

`SetMaterial` принимает Lua-таблицу; ключи (регистр не важен, `StringToLower`) ([LuaMaterial.cpp:229-330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMaterial.cpp#L229-L330)):

| Ключ | Значение |
| --- | --- |
| `shader` / `standardShader` / `deferredShader` | число — индекс custom shader program (из `gl.CreateShader` того же Lua handle) → `LUASHADER_GL`; строка `"3DO"`, `"S3O"`, `"ASS"` → engine shader; иное → `LUASHADER_NONE` |
| `uniforms` / `standardUniforms` / `deferredUniforms` | таблицы uniform name → значение/массив (int/float/matrix); для custom shader. engine-shader не принимает custom uniforms (warning в `Validate`) |
| `texunitN` (N — номер юнита) или `texunits = {[0]=..., ...}` | строка-ссылка на текстуру (`%id:0`, `$...`, `!N`, `*N`, `:qualifiers:file`) или таблица `{tex = "...", enable = true}`; максимум `MAX_TEXTURE_UNITS` |
| `prelist`, `postlist` | ID display list из `gl.CreateList` |
| `uuid` | уникальный числовой ID; при `uuid >= 0` включается `DrawMaterial(materialUUID, drawMode)` callin (если вернуть `true`, движок пропускает стандартную отрисовку бина) |
| `order` | сортировка бинов (по умолчанию 0) |
| `culling` | GLenum (`GL.FRONT`, `GL.BACK`, 0 = выключить culling); при `0` отключает `GL_CULL_FACE` |
| `usecamera` | bool (default true): false — при отрисовке сбрасывает modelview матрицу (`glPushMatrix; glLoadIdentity`) для экранных материалов |

Текстуры (`LuaMatTexture`) автоматически биндятся на нужные texture units; префикс `gl.Texture` не требуется.

### Автоматические engine-uniforms

`LuaMatUniforms::AutoLink` ищет в пользовательском шейдере uniform'ы с именами (CamelCase или camelCase) ([LuaMaterial.cpp:570-650](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMaterial.cpp#L570-L650)):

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

### Пример: кастомный материал для юнита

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

-- Обновление per-object uniform (например, подсветка выбранного юнита)
Spring.UnitRendering.SetForwardMaterialUniform(unitID, "opaque", 1, "tint", GL.FLOAT_VEC4, {1.0, 0.2, 0.2, 1.0})
```

Примечания:

- **Путь отрисовки Lua-материалов — legacy GLSL** (`CUnitDrawerGLSL::DrawUnitTrans`, `glPushMatrix/glMultMatrixf` и фиксированные массивы `glVertexPointer/glNormalPointer/glTexCoordPointer`): в шейдере используйте встроенные `gl_Vertex`, `gl_Normal`, `gl_MultiTexCoord0`, `gl_ModelViewMatrix` (модельная матрица) и `gl_ProjectionMatrix` (projection × view), как в движковом `ModelVertProg.glsl`. Атрибуты `layout(location=0..6)` из `ModelsVBO`/GL4-пути здесь не привязываются автоматически; глобальные UBO/SSBO движка (`gl.GetEngineUniformBufferDef`, `gl.GetEngineModelUniformDataDef`) при этом доступны, если контекст GL4 (проверяйте `Platform.glHaveGL4`), но для GL4-шейдеров с `ModelsVBO` используйте [../shaders/lua-shader-examples.md](../shaders/lua-shader-examples.md), а не Lua-материалы.
- В примере используется GLSL 1.20 compatibility (как в `ModelVertProg.glsl`); `#version 130` тоже работает в compatibility-профиле, но `gl_*` built-ins могут быть недоступны в core-контексте.
- `gl.CreateShader` возвращает внутренний индекс (и вторым значением сырой GL ID); в `SetMaterial` передаётся именно этот индекс.
- Пользовательские шейдеры не обязаны иметь `teamColor` uniform; пери-object `tint` задаётся через `Set*MaterialUniform` (не забывайте о перепутанных `Clear*` в 2026.11.11).
- Для кастомной отрисовки без material-пайплайна используйте `SetUnitLuaDraw` + callin `DrawUnit` и `gl.Unit`/`gl.UnitRaw`/`gl.UnitPiece*`.

## Deferred и forward прохождение

- По умолчанию `AllowDeferredModelRendering = false`; при `true` (и валидном GBuffer) `LuaObjectDrawer::Update` создаёт/обновляет GBuffer (`GeometryBuffer`: norm/diff/spec/emit/misc/color/depth), затем в `CModelDrawerBase::DrawImpl` перед forward-проходом вызывается `LuaObjectDrawer::DrawDeferredPass(lot)`:
  - binding FBO GBuffer, `game->SetDrawMode(gameDeferredDraw)`, очистка при `bufferClearFlags`, отрисовка opaque pass в GBuffer, затем `DrawUnitsPostDeferred`/`DrawFeaturesPostDeferred` callin (если `notifyEventFlags`), возврат viewport.
- В deferred pass кастомный материал должен предоставить deferred shader (`shader = ...` или `deferredShader`); GBuffer-аттачи доступны Lua-шейдерам как `$model_gbuffer_normtex/difftex/spectex/emittex/misctex/zvaltex` (MISCTEX — пользовательские данные). `ModelGBufferHDREmissive` (default false) переводит emissive-аттач в RGBA16F при активном `SceneTarget=hdr`.
- `Spring.SetDrawModelsDeferred(unitsDeferred, featuresDeferred, unitsForward?, featuresForward?)` включает/выключает проходы; `Spring.UnitRendering.SetMaterialLastLOD(objectID, materialName, lastLOD)` / `Spring.FeatureRendering.SetMaterialLastLOD(...)` управляют последним LOD для материала.
- Сортировка бинов (`LuaMaterial::Compare`) сравнивает order, shaders FWD/DFR, textures, useCamera, culling, pre/post lists, uniforms — одинаковые материалы объединяются в один `LuaMatBin`, что снижает стоимость переключений.

## Отличия от PBR и ограничения

- Нет металличности/шероховатости/нормал-карт как встроенных свойств; модель освещается fixed-function/GLSL-модельным шейдером (Blinn-Phong + reflection/glow из `texture2`). PBR-подобное поведение можно сделать только собственным shader program + материалами.
- Материалы glTF/Assimp не импортируются; S3O-пара текстур имеет фиксированную семантику каналов.
- Материалы применяются только к units/features (ObjectRendering), не к terrain/water/projectiles (для них другие API/шейдеры).
- LOD-материалы и display lists требуют `SetLODCount`; без него `LuaObjectMaterialData::Enabled()` false и бины не формируются.
- Ошибки в Lua-таблицах материалов обычно логируются (`incorrect key`, `unused uniform`) и не прерывают игру; проверяйте лог.
- При использовании `SetUnitLuaDraw` движок не рисует стандартную модель; callin `DrawUnit(unitID, drawMode)` должен вернуть `true`, чтобы подавить стандартную отрисовку; не забывайте `gl.UseShader(0)`/восстановление состояния.

## Связанные разделы

- [Pieces и LOD](../models/model-pieces.md)
- [Рендеринг: пайплайн](../rendering/pipeline.md)
- [Шейдеры](../shaders/index.md)
- [OpenGL API](../rendering/opengl-api.md)
- [Текстуры: ссылочные строки](../textures/texture-reference-strings.md)
- [Lua API: Spring.UnitRendering](../lua-api/namespaces/spring-unitrendering.md)
