# Публичный OpenGL API (`gl`)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `LuaOpenGL.cpp`, `LuaShaders.cpp`, `LuaVBO.cpp`, `LuaVAO.cpp`, `LuaFBOs.cpp`, `LuaRBOs.cpp`, `LuaFonts.cpp`, `LuaTextures.cpp`; полный сгенерированный справочник — [docs/lua-api/namespaces/gl-01.md](../lua-api/namespaces/gl-01.md), [gl-02.md](../lua-api/namespaces/gl-02.md), [gl-03.md](../lua-api/namespaces/gl-03.md), [vao.md](../lua-api/namespaces/vao.md), [vbo.md](../lua-api/namespaces/vbo.md), [luafont.md](../lua-api/namespaces/luafont.md); константы — [docs/lua-api/constants/gl-01.md](../lua-api/constants/gl-01.md)…`gl-03.md`.

Страница даёт обзор Lua-интерфейса `gl.*`: правила использования, группы функций, минимальный рабочий пример и типичные ошибки. Точные сигнатуры и параметры — в сгенерированном справочнике.

## Правила использования

- `gl.*` функции доступны в LuaUI/LuaRules (unsynced draw), LuaGaia, LuaMenu/Intro (ограничения по handle); большинство GL-вызовов требуют активного draw call-in'а или создания display list (`CheckDrawingEnabled`: `"OpenGL calls can only be used in Draw() call-ins, or while creating display lists"`).
- Состояние GL глобальное для кадра; движок не откатывает произвольные изменения Lua автоматически (кроме обёрток `gl.ActiveFBO`, `gl.UnsafeState`, `gl.PushAttrib` и т. п.). Восстанавливайте shader (`gl.UseShader(0)`), FBO, VAO/VBO, blend/depth/cull/texture bindings.
- Контекст по умолчанию 3.0 compatibility (см. [index.md](index.md)); для GL4-функций проверяйте `Platform.glHaveGL4` и `Engine.FeatureSupport`/расширения `gl.HasExtension`.
- Lua-функции возвращают `nil`/`false` при ошибке; ошибки шейдеров читайте через `gl.GetShaderLog()`, GL-ошибки — `DebugGL`/`verifyGLState`.
- Справочник по константам `GL.*` — сгенерированные таблицы `docs/lua-api/constants/gl-*.md`.

## Группы функций

### Состояние и растровые состояния

`gl.ResetState()`, `gl.ResetMatrices()`, `gl.Viewport(x,y,w,h)`, `gl.Scissor(enable)` / `gl.Scissor(x,y,w,h)`, `gl.ColorMask(...)`, `gl.DepthMask(bool)`, `gl.DepthTest(bool|func)`, `gl.DepthClamp(bool)` (при `ARB_depth_clamp`), `gl.Culling(bool|mode)`, `gl.LogicOp(...)`, `gl.Fog(bool)`, `gl.Blending(bool|mode|src,dst)`, `gl.BlendEquation`, `gl.BlendFunc`, `gl.BlendEquationSeparate`/`BlendFuncSeparate` (при EXT), `gl.AlphaTest(bool|func,ref)`, `gl.AlphaToCoverage(bool)` (при `ARB_multisample`), `gl.Color(...)`, `gl.Material(table)`, `gl.LineStipple`, `gl.LineWidth`, `gl.PointSize`, `gl.PointSprite`, `gl.PointParameter`, `gl.PolygonMode`, `gl.PolygonOffset`, `gl.StencilTest/Mask/Func/Op` и Separate-варианты, `gl.Lighting(bool)`, `gl.ShadeModel(mode)`, `gl.Light(...)`, `gl.ClipPlane`, `gl.ClipDistance`, `gl.GetNumber(pname,count?)`, `gl.GetString(pname)`, `gl.HasExtension(ext)`, `gl.GetScreenViewTrans()`, `gl.GetViewSizes()`, `gl.GetViewRange()`, `gl.GetFixedState(param,toStr?)`, `gl.PushAttrib(mask?)`, `gl.PopAttrib()`, `gl.UnsafeState(state, func, ...)`.

### Текстуры

`gl.Texture(image|texNum, image|enable)` (строки-ссылки: [texture-reference-strings.md](../textures/texture-reference-strings.md)), `gl.ActiveTexture(texNum, func, ...)`, `gl.CreateTexture(xsize, ysize, table?)`, `gl.CreateTexture(xsize, ysize, zsize, table?)`, `gl.ChangeTextureParams(texName, params)`, `gl.DeleteTexture(texName)`, `gl.TextureInfo(texName)`, `gl.CopyToTexture(...)`, `gl.CopyImageSubData(...)` (требует `GLAD_GL_ARB_copy_image`, changelog 2026-09), `gl.RenderToTexture(texName, func, ...)`, `gl.GenerateMipmap(texName)`, `gl.RenderEnvironmentFace(texName, face, x, y, z, skyOnly?, sunFree?)`, `gl.PublishTexture(name, texName?)`, `gl.SceneTargetToneMapMask(enable)`, `gl.BindImageTexture(unit, texID, level?, layer?, access?, format)`, `gl.TexEnv`/`MultiTexEnv`/`TexGen`/`MultiTexGen`.

Параметры `gl.CreateTexture` (таблица `Texture`):

| Параметр | Default | Назначение |
| --- | --- | --- |
| `format` | `GL_RGBA8` | Внутренний формат; `GL.RGBA`/`GL.ALPHA` устарели и трактуются как `GL_RGBA8` с предупреждением |
| `min_filter` / `mag_filter` | `GL_LINEAR` | Фильтры уменьшения/увеличения |
| `wrap_s` / `wrap_t` / `wrap_r` | `GL_REPEAT` | Режим повтора |
| `lodBias` | — | Смещение mipmap |
| `aniso` | — | Анизотропия |
| `samples` | — | Игнорирует значение, использует `globalRendering->msaaLevel` |
| `border`, `fbo`, `fboDepth`, `compareFunc` | — | Граница/FBO/сравнение для depth-текстур |

Имя возвращается как `"!N"` (локально для Lua handle).

### Атласы

`gl.CreateTextureAtlas(xsize, ysize, allocType?)`, `gl.AddAtlasTexture(texName, texOrRef, subName?)`, `gl.FinalizeTextureAtlas(texName)`, `gl.GetAtlasTexture(texName, subName)` → `x1,x2,y1,y2,pageNum` (5 значений), `gl.DeleteTextureAtlas`, `gl.GetEngineAtlasTextures("$explosions"|"$groundfx")` — см. [texture-atlases.md](../textures/texture-atlases.md).

### Шейдеры и uniforms

`gl.CreateShader(shaderParams)`, `gl.DeleteShader(id)`, `gl.UseShader(id)` (0 — отключить), `gl.ActiveShader(id, func, ...)`, `gl.GetShaderLog()`, `gl.GetActiveUniforms(id)`, `gl.GetUniformLocation(id, name)`, `gl.Uniform(loc, f1..f4)`, `gl.UniformFloat`, `gl.UniformInt`, `gl.UniformArray(loc, type, values)`, `gl.UniformMatrix(loc, matrixName|values)`, `gl.GetSubroutineIndex(id, shaderType, name)`, `gl.UniformSubroutine(shaderType, index)`, `gl.SetGeometryShaderParameter(id, key, value)`, `gl.SetTesselationShaderParameter(param, value)`, `gl.GetEngineUniformBufferDef(index)`, `gl.GetEngineModelUniformDataDef()`, `gl.GetEngineModelUniformDataSize()`, `gl.SetUnitBufferUniforms(unitID, values, offset?)`, `gl.SetFeatureBufferUniforms(...)`.

Кратко:

- `shaderParams`: строки/таблицы строк для `vertex`, `fragment`, `geometry`, `tcs`, `tes`, `compute`; `definitions`/`defines` — строки `#define` (препендятся до исходника, см. ограничение с `#version` в [shaders/index.md](../shaders/index.md)); `uniform`/`uniformInt`/`uniformFloat`/`uniformMatrix` — начальные значения; `geoInputType`, `geoOutputType`, `geoOutputVerts` для geometry shader.
- `gl.CreateShader` возвращает внутренний индекс (целое) и **вторым значением** сырой GL program ID; в `gl.UseShader`/`Uniform*`/`GetUniformLocation` передаётся именно первый (индекс), не сырой GL ID.
- При ошибке компиляции/линковки/валидации возвращается `nil`, текст ошибки — `gl.GetShaderLog()` (лог очищается при каждом `gl.CreateShader`).

Подробности: [shaders/index.md](../shaders/index.md), [shaders/glsl-ubo.md](../shaders/glsl-ubo.md), [shaders/lua-shader-examples.md](../shaders/lua-shader-examples.md).

### FBO, RBO, рендер в текстуру

`gl.CreateFBO(fboDesc)`, `gl.DeleteFBO(fbo)` («не удаляет прикреплённые объекты»), `gl.IsValidFBO(fbo, target?)`, `gl.ActiveFBO(fbo, func, ...)` / `gl.ActiveFBO(fbo, target, func, ...)` (bind → fn → restore), `gl.RawBindFBO(...)`, `gl.BlitFBO(...)`, `gl.ClearAttachmentFBO(target?, attachment, r?, g?, b?, a?)` (требует GL ≥ 3.0), `gl.CreateRBO(xsize, ysize, data)`, `gl.DeleteRBO(rbo)`; устаревшие `gl.RenderToTexture`/`gl.DeleteTextureFBO`. Детали структур `FBODescription`/`CreateRBOData` — в сгенерированном [gl-01.md](../lua-api/namespaces/gl-01.md)/[gl-02.md](../lua-api/namespaces/gl-02.md).

### VBO и VAO

`gl.GetVBO(bufferType?, freqUpdated?)` → объект `VBO`; `gl.GetVAO()` → объект `VAO`. Методы — [lua-vbo-vao.md](lua-vbo-vao.md) и [docs/lua-api/namespaces/vbo.md](../lua-api/namespaces/vbo.md), [vao.md](../lua-api/namespaces/vao.md).

### Матрицы и immediate mode

`gl.MatrixMode`, `gl.LoadIdentity`, `gl.LoadMatrix`, `gl.MultMatrix`, `gl.PushMatrix`, `gl.PopMatrix`, `gl.PushPopMatrix`, `gl.Translate`, `gl.Scale`, `gl.Rotate`, `gl.Ortho`, `gl.Frustum`, `gl.Billboard`, `gl.GetMatrixData`.

Immediate mode: `gl.BeginEnd(mode, func, ...)`, `gl.Vertex`, `gl.Normal`, `gl.TexCoord`, `gl.MultiTexCoord`, `gl.Color`, `gl.SecondaryColor`, `gl.FogCoord`, `gl.EdgeFlag`, `gl.Rect`, `gl.TexRect`, `gl.Shape(type, vertices)`, `gl.BeginText`/`gl.EndText`/`gl.Text`/`gl.GetTextWidth`/`gl.GetTextHeight`.

### Модели, объекты и миникарта

- Юниты/фичи: `gl.Unit(unitID, doRawDraw?, useLuaMat?, noLuaCall?, fullModel?)`, `gl.UnitRaw`, `gl.UnitTextures(unitID, push)`, `gl.UnitShape(unitDefID, teamID, rawState?, toScreen?, opaque?)`, `gl.UnitShapeTextures`, `gl.UnitMultMatrix`, `gl.UnitPiece(unitID, pieceID)`, `gl.UnitPieceMatrix`, `gl.UnitPieceMultMatrix`; аналогичные `gl.Feature*` функции; `gl.DrawListAtUnit`, `gl.DrawFuncAtUnit`, `gl.DrawGroundCircle`, `gl.DrawGroundQuad`.
- Миникарта: `gl.DrawMiniMap(defaultTransform?)`, `gl.DrawMiniMapIcons(left, top, right, bottom, iconSize, allyTeam?, fullView?, highlightSelected?, rotation?)` (changelog 2026-09), `gl.SlaveMiniMap(newMode)`, `gl.ConfigMiniMap(px,py,sx,sy)`, `gl.GetGlobalTexNames`, `gl.GetGlobalTexCoords`.

### Списки, запросы, изображения, debug

- Display lists: `gl.CreateList(func, ...)`, `gl.CallList(id)`, `gl.DeleteList(id)`, `gl.Flush()`, `gl.Finish()`.
- Чтение/сохранение: `gl.ReadPixels(x,y,w,h,format?)`, `gl.SaveImage(x,y,w,h,filename, options?)`.
- Запросы: `gl.CreateQuery(target?)`, `gl.DeleteQuery(q)`, `gl.RunQuery(q, func, ...)`, `gl.QueryCounter(q)` (запись `GL.TIMESTAMP`), `gl.GetQuery(q, blocking?)`, `gl.GetQueryDelta(startQ, endQ, blocking?)`; targets: `GL.SAMPLES_PASSED` (default), `GL.ANY_SAMPLES_PASSED`, `GL.ANY_SAMPLES_PASSED_CONSERVATIVE`, `GL.PRIMITIVES_GENERATED`, `GL.TIME_ELAPSED`, `GL.TIMESTAMP` (если поддерживаются).
- Compute: `gl.DispatchCompute(nx, ny, nz, barriers?)`, `gl.MemoryBarrier(barriers?)` (компьютные шейдеры через `gl.CreateShader({compute=...})`).
- Debug: `gl.ObjectLabel(type, id, label)`, `gl.PushDebugGroup(id, message, sourceIsThirdParty?)`, `gl.PopDebugGroup()` (при `KHR_debug`).
- Информация о сцене: `gl.GetShadowMapParams()`, `gl.GetAtmosphere(...)`, `gl.GetSun(...)`, `gl.GetWaterRendering(key)`, `gl.GetMapRendering(key)` — см. [lights-shadows.md](lights-shadows.md), [water-sky-fog.md](water-sky-fog.md).
- Шрифты: `gl.LoadFont`, `gl.DeleteFont`, `gl.AddFallbackFont`, `gl.ClearFallbackFonts`, `LuaFont` методы (`gl.Text` и др.) — [luafont.md](../lua-api/namespaces/luafont.md).

## Минимальный пример: треугольник через VAO/VBO + шейдер

```lua
-- widget:Initialize()
local shader = gl.CreateShader({
    vertex = [[
        #version 130
        in vec4 pos;
        in vec3 color;
        out vec3 vColor;
        uniform mat4 viewProjection;
        void main() {
            vColor = color;
            gl_Position = viewProjection * pos;
        }
    ]],
    fragment = [[
        #version 130
        in vec3 vColor;
        out vec4 fragColor;
        void main() { fragColor = vec4(vColor, 1.0); }
    ]],
})
if not shader then Spring.Echo(gl.GetShaderLog()); return end

local vbo = gl.GetVBO(GL.ARRAY_BUFFER, false)
vbo:Define(3, {
    { id = 0, name = "pos", size = 4 },
    { id = 1, name = "color", type = GL.UNSIGNED_BYTE, normalized = true, size = 3 },
})
vbo:Upload({
    0, 0, 0, 1,   255, 0, 0,
    1, 0, 0, 1,   0, 255, 0,
    0, 0, 1, 1,   0, 0, 255,
})
local vao = gl.GetVAO()
vao:AttachVertexBuffer(vbo)

-- widget:DrawWorld()
gl.UseShader(shader)
gl.UniformMatrix(gl.GetUniformLocation(shader, "viewProjection"), "camera") -- см. именованные матрицы
vao:DrawArrays(GL.TRIANGLES, 3)
gl.UseShader(0)
```

Примечания: именованные матрицы (`"view"`, `"projection"`, `"viewprojection"`, `"viewinverse"`, `"projectioninverse"`, `"viewprojectioninverse"`, `"billboard"`, `"shadow"`, устаревшие `"camera"`, `"camprj"`, `"caminv"`, `"camprjinv"`) принимаются `gl.UniformMatrix`; `viewProjection` можно также взять из UBO (`gl.GetEngineUniformBufferDef(0)` → `cameraViewProj`) — см. [shaders/lua-shader-examples.md](../shaders/lua-shader-examples.md).

## Ограничения и типичные ошибки

| Проблема | Причина/решение |
| --- | --- |
| `OpenGL calls can only be used in Draw() call-ins...` | вызов `gl.*` из Initialize/Update; перенесите в `DrawWorld`/`DrawScreen`/`DrawGenesis` |
| Шейдер `nil`, лог пуст | ошибка линковки (несовпадение `in/out` блоков) — проверьте varyings; `gl.GetShaderLog()` может быть пуст |
| `gl.CreateShader` с `definitions` и `#version` в исходнике | `definitions` препендятся до исходника, а `#version` должен быть первым — см. [shaders/index.md](../shaders/index.md) |
| `gl.Uniform*` не действует | shader не активен (`gl.UseShader`), неверный location, или вызов вне draw; проверяйте `gl.GetUniformLocation >= 0` |
| Текстура не видна в шейдере | не задан sampler uniform (`uniformInt = {tex = 0}` / `gl.GetUniformLocation` + `gl.UniformInt`), либо текстура не привязана к нужному unit (`gl.Texture(tex, unit)`) |
| После Lua-отрисовки пропал UI/мир | не восстановлены shader=0, blending/depth/cull/FBO/VAO; используйте `gl.ActiveFBO`, `gl.PushPopMatrix`, `gl.UseShader(0)` |
| `gl.CreateQuery`/GL4-функции недоступны | нет расширения/контекста; проверяйте `Platform.glHaveGL4`/`gl.HasExtension`; часть функций регистрируется условно в `LuaOpenGL::PushEntries` |

## Связанные разделы

- [Архитектура рендеринга](index.md)
- [Пайплайн](pipeline.md)
- [Lua VBO/VAO](lua-vbo-vao.md)
- [Шейдеры](../shaders/index.md)
- [Lua-shader примеры](../shaders/lua-shader-examples.md)
- [Сгенерированный справочник gl](../lua-api/namespaces/gl-01.md)

## Следующий шаг

Освойте VBO/VAO и модели движка: [Lua VBO/VAO](lua-vbo-vao.md).

??? info "Источники и проверка достоверности"
    - [LuaOpenGL.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp) — регистрация функций, `CheckDrawingEnabled`, `LuaOpenGL::PushEntries` (`LuaOpenGL.cpp:340-562`), `CreateTexture` (`LuaOpenGL.cpp:4352-4433`), `GetSun`/`GetAtmosphere`/`GetWaterRendering` (`LuaOpenGL.cpp:7392-7714`), `RenderEnvironmentFace` (`LuaOpenGL.cpp:4805-4870`), `GetAtlasTexture` (`LuaOpenGL.cpp:5407-5606`).
    - [LuaShaders.cpp:748-770](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaShaders.cpp#L748-L770), [LuaOpenGLUtils.cpp:144-190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGLUtils.cpp#L144-L190).
    - Полный сгенерированный справочник: [gl-01.md](../lua-api/namespaces/gl-01.md), [gl-02.md](../lua-api/namespaces/gl-02.md), [gl-03.md](../lua-api/namespaces/gl-03.md), [vao.md](../lua-api/namespaces/vao.md), [vbo.md](../lua-api/namespaces/vbo.md), [luafont.md](../lua-api/namespaces/luafont.md).
    - Статус `VERIFIED_SOURCE`.

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Lua/LuaOpenGL.cpp#L340-L562](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L340-L562)
      - [rts/Lua/LuaOpenGL.cpp#L4352-L4433](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L4352-L4433)
      - [rts/Lua/LuaOpenGL.cpp#L522-L532](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L522-L532)
