# Шейдеры Recoil Engine: архитектура и способы создания

**Статус:** `VERIFIED_SOURCE` по `Rendering/Shaders/*`, `Lua/LuaShaders.cpp`, `Rendering/Common/ModelDrawerState.cpp`, `cont/base/springcontent/shaders/**`, `doc/site/content/docs/guides/rendering/making-shaders.md`, changelog 2026-09; в рантайме движка примеры не запускались (`PARTIAL`).

## Общая архитектура

- **`CShaderHandler`** (`shaderHandler`) — реестр программ по классу (`poClass`, например `"[ModelDrawer]"`) и имени; создаёт `GLSLProgramObject` и `GLSLShaderObject` ([ShaderHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/ShaderHandler.cpp)).
- **`Shader::IProgramObject` / `GLSLProgramObject`** — слинкованная программа: шейдерные объекты (`IShaderObject`), униформы (`UniformState`), флаги (`ShaderFlags`), кэш, перезагрузка (`Reload`/`RecompileIfNeeded`), `SetFlag`/`SetUniform*` ([Shader.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.h)).
- **`Shader::IShaderObject` / `GLSLShaderObject`** — отдельная стадия (vertex/fragment/geometry/tcs/tes/compute): хранит исходник, исходные и изменяемые `#define`-строки, компилирует объект ([Shader.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp)).
- **GLSL обязателен:** `haveGLSL` требует `GL_SHADING_LANGUAGE_VERSION`, `GL_ARB_vertex_shader`, `GL_ARB_fragment_shader` и OpenGL 2.0 (`GLAD_GL_VERSION_2_0`) ([GlobalRendering.cpp:911-917](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L911-L917)). В `shaders/ARB/` остаются legacy-файлы ARB-программ (`ARBProgramObject`), но основной путь движка (модели, карта, вода, тени, декали, info-textures) — GLSL.
- **GL4-возможности** (model drawer, UBO/SSBO, `glMultiDrawElementsIndirect`): `haveGL4 = GL_ARB_multi_draw_indirect && GL_ARB_uniform_buffer_object && GL_ARB_shader_storage_buffer_object && CheckShaderGL4() && !ForceDisableGL4` ([GlobalRendering.cpp:972-976, 1977-2046](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L972-L976)). Проверять в Lua: `Platform.glHaveGL4`; контекст по умолчанию — 3.0 compatibility, поэтому для `#version 430 core`/SSBO нужен GL4-контекст (см. [rendering/index.md](../rendering/index.md)).

## Каталог шейдеров движка

`cont/base/springcontent/shaders/`:

- `GLSL/*.glsl` — основные шейдеры: `ModelVertProgGL4.glsl`/`ModelFragProgGL4.glsl`, `ModelVertProg.glsl`/`ModelFragProg.glsl` (legacy GLSL), `ShadowGen*Prog*.glsl`, `SMF*.glsl`, `BumpWater*.glsl`, `GroundDecals*.glsl`, `ModernSky*.glsl`, `ProjFX*.glsl`, `NanoParticle*.glsl`, `DisplayFS.glsl` + `DisplayCurves.glsl`, `SceneDepthCopyFS.glsl`, `MiniMap*.glsl`, `Icons*.glsl`, `Shapes*.glsl`, `Grass*.glsl`, `CubeMap*.glsl`, `FullscreenTriangle*.glsl` и др. (55 файлов в `2026.11.11`).
- `GLSL/*.lua` — Lua-контейнеры шейдеров: `groundDecals.lua`, `infoHeight.lua`, `infoLOS.lua`, `infoMetal.lua`, `infoPath.lua`.
- `ARB/*.fp`/`*.vp` — legacy ARB fragment/vertex programs (вода и др.), подключаемые через `ARBProgramObject`.
- Шейдеры ищутся как `shaders/<fileName>` через `CFileHandler` (по умолчанию `SPRING_VFS_RAW_FIRST`: raw FS/PWD, затем VFS-архивы игры/базы) ([Shader.cpp:117-142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp#L117-L142)). Поэтому игру/карту можно переопределять файлы `shaders/GLSL/...`, если движок читает их через `CFileHandler`.

## Движковый загрузчик GLSL (`Shader.cpp`)

### Обработка `#version`, `#define` и `#include`

- `GLSLShaderObject::CompileShaderObject()` **извлекает строку `#version ...`** из исходника и из definitions; версия из definitions перекрывает версию исходника. Затем собирает единый текст: `#version` первой строкой, затем определения (`rawDefStrs + "\n" + modDefStrs`), затем `#line 1` и исходник ([Shader.cpp:170-213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp#L170-L213)). Благодаря этому в `.glsl` движка `#version` может находиться в тексте, а `definitions`/флаги корректно оказываются после неё.
- **`#include` не поддерживается**: препроцессора/склейки файлов в загрузчике нет (кроме ручной конкатенации, как в `SceneTarget.cpp` для `DisplayCurves.glsl + DisplayFS.glsl`). Используйте `definitions`/`#define` или склейку строк на Lua/C++ стороне.
- `IShaderObject::GetShaderSource()`: если строка `fileName` содержит `void main()`, она трактуется как inline-исходник, иначе читается файл `shaders/<fileName>`.
- **Флаги:** `IProgramObject::SetFlag(key, value)` / `ShaderFlags`; при компиляции флаги превращаются в `#define`:
  - bool-флаги (bitFlags) — `#define NAME` (проверять через `#ifdef`);
  - int-флаги — `#define NAME <int>`;
  - float-флаги — `#define NAME <float>` ([ShaderStates.h:226-245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/ShaderStates.h#L226-L245)).
  Пример из движка: `ModelDrawerState.cpp` задаёт `USE_SHADOWS`, `DEFERRED_MODE`, `GBUFFER_*_IDX`, `MATMODE_STATIC`, `MATMODE_ARRAY`.
- **Кэш:** `UseShaderCache=true` (default) — кэш скомпилированных программ по хэшу исходников/definitions/флагов **в памяти процесса** (`shaderHandler->GetShaderCache()`, не на диске). При смене флагов/`Reload` программа берётся из кэша, если хэш совпал, иначе компилируется заново ([Shader.cpp:638-647](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp#L638-L647)). Перезагрузка с диска — `Reload(true, ...)`/`RecompileIfNeeded`.
- `LoadFromLua(filename)` (`shaders/*.lua` контейнеры) описан ниже.

## Lua-контейнеры шейдеров движка (`Shader::LoadFromLua`)

`Shader::LoadFromLua` ([LuaShaderContainer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/LuaShaderContainer.cpp)) исполняет `.lua`-файл как Lua-таблицу (с доступом к `Spring.GetConfigInt/Float/String`, `Spring.GetLosViewColors`, `Spring.GetSelectedUnitsCount`, `VFS`), поля:

| Поле | Тип | Смысл |
| --- | --- | --- |
| `definitions` | string / string[] | `#define`-строки (можно вычислять через `Spring.GetConfigInt`) |
| `vertex`, `tcs`, `tes`, `geometry`, `fragment`, `compute` | string / string[] | исходники стадий (конкатенируются) |
| `textures` | `{ [unit] = "<tex-ref>" }` | авто-привязка текстур через `AddTextureBinding` (ссылочные строки — [textures/texture-reference-strings.md](../textures/texture-reference-strings.md)); биндятся при `Enable`/`UnbindTextures` |
| `uniform`, `uniformFloat` | `{ name = number\|number[] }` | начальные float-униформы (`uniformFloat` — явный float) |
| `uniformInt` | `{ name = int\|int[] }` | int/sampler-униформы |
| `uniformMatrix` | `{ name = {...} }` | матрицы 2×2/3×3/4×4 (только квадратные) |

- Здесь работают правила движкового загрузчика: `#version` переносится наверх, поэтому в `infoHeight.lua`/`infoLOS.lua` `#version 130` стоит внутри `vertex`/`fragment`, а `definitions` — отдельно.
- Пример контейнера ([infoHeight.lua](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/infoHeight.lua)):

```lua
local highQuality = Spring.GetConfigInt("HighResInfoTexture")
return {
    definitions = { highQuality and "#define HIGH_QUALITY" or "" },
    vertex = [[
        #version 130
        varying vec2 texCoord;
        void main() {
            texCoord = gl_MultiTexCoord0.st;
            gl_Position = vec4(gl_Vertex.xyz, 1.0);
        }
    ]],
    fragment = [[
        #version 130
        uniform sampler2D tex0;
        varying vec2 texCoord;
        void main() { gl_FragColor = texture2D(tex0, texCoord); }
    ]],
    uniformInt = { tex0 = 0 },
    textures = { [0] = "$info:height" },
}
```

- `groundDecals.lua` — пример контейнера без inline-кода: `return { vertex = VFS.LoadFile("shaders/GLSL/GroundDecalsVertProg.glsl"), fragment = VFS.LoadFile("shaders/GLSL/GroundDecalsFragProg.glsl") }` (changelog 2025-06: движок перешёл на загрузку `groundDecals.lua` вместо прямых путей к `.glsl` и разрешил VFS-функции в Lua-шейдерах).

## Lua API: `gl.CreateShader`

`gl.CreateShader(shaderParams)` ([LuaShaders.cpp:627-780](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaShaders.cpp#L627-L780)):

| Ключ `shaderParams` | Значение | Примечание |
| --- | --- | --- |
| `vertex`, `fragment`, `geometry`, `tcs`, `tes` | string или string[] | графическая программа; можно опустить отдельные стадии (нет пустого shader-объекта) |
| `compute` | string или string[] | compute-программа; **нельзя** смешивать с графическими стадиями в одном `gl.CreateShader` (вернёт `nil`) |
| `definitions` / `defines` | string или string[] | обе опции добавляются в общий список definitions (строки `#define`) |
| `geoInputType`, `geoOutputType`, `geoOutputVerts` | GL-константа / int | параметры geometry shader (`GL_GEOMETRY_INPUT_TYPE_EXT`, `GL_GEOMETRY_OUTPUT_TYPE_EXT`, `GL_GEOMETRY_VERTICES_OUT_EXT`) — применяются перед линковкой |
| `uniform` | `{ [name] = value }` | «смешанная» таблица: тип определяется по фактическому типу активной униформы (auto-detect) |
| `uniformFloat`, `uniformInt`, `uniformMatrix` | `{ [name] = value }` | явные типы; значения: число, массив 2–4 (vecN) или длинный массив (1D array через `glUniform1fv/iv`); для matrix — 4/9/16 floats |

- **Возврат:** при успехе — `shaderID` (внутренний индекс) и **вторым значением** сырой GL program ID; в `gl.UseShader`, `gl.DeleteShader`, `gl.GetUniformLocation` и т.д. передаётся именно `shaderID` (индекс), не сырой ID. При ошибке компиляции/линковки/валидации возвращается `nil` (без значений) и заполняется `gl.GetShaderLog()`. Лог очищается в начале каждого `gl.CreateShader` (changelog 2026-09).
- **Проверка активных униформов:** `FillActiveUniforms` собирает `glGetActiveUniform` (имена без `[0]`), `ParseUniformSetupTables` применяет таблицы сразу при создании (программа временно биндится), причём тип значения автокорректируется по типу униформы (sampler → int, vec/float → float, matN → matrix). Неактивные/неизвестные имена пропускаются (предупреждение в лог только при `DebugGL`/`DebugGL-errors`).
- **Ограничение `#version`:** в отличие от движкового `Shader.cpp`, `LuaShaders::CompileObject` **не переносит `#version`** и подаёт `definitions` отдельными строками **перед** исходниками ([LuaShaders.cpp:409-435](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaShaders.cpp#L409-L435)). Поэтому:
  - либо `#version` должна быть первой строкой каждого исходника, а `definitions`/`defines` не передавайте (или они должны начинаться с `#version`, если вы хотите задать версию через definitions и не писать её в исходниках);
  - если в исходнике есть `#version` и при этом переданы `definitions`, `#define` окажется раньше `#version` → ошибка компиляции.
  - Рекомендуемый шаблон для движковых UBO/SSBO: подставлять `gl.GetEngineUniformBufferDef(0/1)` в исходник через `gsub` после `#version` (как в `cont/examples/Widgets/gui_buildsquare_gl4.lua` и guide «Making your own shaders»).
- **Униформы и состояние:** `gl.UseShader(shaderID)` (только в draw call-in'ах; 0 — отключить) возвращает `true/false`; `gl.ActiveShader(shaderID, func, ...)` временно биндит шейдер, вызывает `func` и восстанавливает программу — работает в т.ч. вне draw call-in'ов, при этом внутри `func` `gl.Uniform*` разрешены (счётчик `activeShaderDepth`). `gl.GetUniformLocation(id, name)` возвращает/кэширует location (или -1); `gl.Uniform*` принимают как location, так и имя строкой. Полный список: [opengl-api.md](../rendering/opengl-api.md), [gl-01.md](../lua-api/namespaces/gl-01.md)…[gl-03.md](../lua-api/namespaces/gl-03.md).
- **Движковые униформы:** `gl.GetEngineUniformBufferDef(index)` (0/1, только при `Platform.glHaveGL4`) возвращает готовый GLSL-блок UBO движка; `gl.GetEngineModelUniformDataDef()` — GLSL-блок `ModelUniformData` (SSBO binding 1; один элемент — для индексации массива по `instData.y` см. [glsl-ubo.md](glsl-ubo.md)); `gl.GetEngineModelUniformDataSize()` — размер SSBO в элементах и байтах; `gl.SetUnitBufferUniforms`/`SetFeatureBufferUniforms` — запись до 16 float в `userDefined` конкретного юнита/фичи. Подробно — [glsl-ubo.md](glsl-ubo.md).
- **Вычислительные шейдеры:** `gl.CreateShader({ compute = "..." })`; запуск `gl.DispatchCompute(nx, ny, nz, barriers?)` (проверяет `GL_MAX_COMPUTE_WORK_GROUP_COUNT`), барьер `gl.MemoryBarrier(barriers?)`. `gl.UseShader`/`ActiveShader` биндят compute-программу как обычную GL program. Требуется контекст с compute shader (GL 4.3+ / ARB_compute_shader — проверяйте расширения/`Platform.glHave*`).

## Рекомендации по написанию шейдеров

1. **Версии GLSL:** движковые шейдеры обычно используют `#version 130` (legacy совместимый профиль) или `#version 430 core` для GL4-моделей/теней. Пишите минимальную версию, соответствующую используемым возможностям (UBO — 140+/420, SSBO/`layout(binding)` для SSBO — 430 или extension).
2. **`#version` и definitions:** для `gl.CreateShader` придерживайтесь шаблона «`#version` первой строкой исходника + подстановка UBO в `//##UBO##` через `gsub`», не смешивая `#version` в исходнике с `definitions` в таблице. Для `.lua`-контейнеров движка (`LoadFromLua`) и `.glsl` движка допустимо разделять `definitions` и `#version` в исходнике.
3. **`#include` нет:** используйте `gl.GetEngineUniformBufferDef(0/1)`, `gl.GetEngineModelUniformDataDef()` или собственную склейку строк/`VFS.LoadFile`.
4. **Проверка ошибок:** `if not shader then Spring.Echo("Shader log:\n" .. (gl.GetShaderLog() or "")) end`; пустой лог при `nil` чаще всего означает ошибку линковки (несовпадение `in/out` между стадиями).
5. **Совместимость:** проверяйте `Platform.glHaveGL4`, `Platform.glslVersionNum`/`glVersionNum`, наличие функций (`if gl.GetVAO then ...`) и расширений (`gl.HasExtension`). Не полагайтесь на `gl.GetEngineUniformBufferDef` без `Platform.glHaveGL4` — функция вернёт 0 значений.
6. **Производительность:** кэшируйте `gl.GetUniformLocation` и шейдеры; на стороне движка `UseShaderCache` ускоряет перезагрузку; избегайте пересоздания шейдеров в `Draw*` каждом кадре.

## Связанные разделы

- [GLSL UBO и SSBO движка](glsl-ubo.md)
- [Примеры Lua-шейдеров](lua-shader-examples.md)
- [OpenGL API](../rendering/opengl-api.md)
- [Lua VBO/VAO](../rendering/lua-vbo-vao.md)
- [Материалы](../materials/index.md)
