# Шейдеры Recoil Engine: архитектура и способы создания

Шейдер меняет отрисовку, например цвет поверхности. Для первого теста используйте явно заметный цвет: если он не изменился, сначала читайте ошибку компиляции и проверьте, применяется ли этот шейдер.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `Rendering/Shaders/*`, `Lua/LuaShaders.cpp`, `Rendering/Common/ModelDrawerState.cpp`, `cont/base/springcontent/shaders/**`, `doc/site/content/docs/guides/rendering/making-shaders.md`, changelog 2026-09; в рантайме движка примеры не запускались (`PARTIAL`).

Здесь объясняется, что такое шейдер в Recoil, как подключить собственный GLSL-шейдер к Lua VBO/VAO и UBO движка, как проверить его работу и какие ограничения есть у загрузчика. Технические детали движковых шейдеров вынесены в раскрывающийся блок в конце.

## Что это такое

**Шейдер** — программа для GPU, которая выполняется на этапах графического конвейера: вершинный (`vertex`), фрагментный (`fragment`), геометрический (`geometry`), тесселяционные (`tcs`/`tes`) или вычислительный (`compute`). В Recoil шейдеры пишутся на **GLSL** и собираются в **program object** (программу), которая получает на вход:

- вершины и атрибуты из VBO (`gl.GetVBO`/`gl.GetVAO`);
- текстуры (`sampler2D` и др.);
- **uniforms** — константы на кадр/объект/вызов отрисовки;
- **UBO** (Uniform Buffer Object) и **SSBO** (Shader Storage Buffer Object) — буферы с блочными данными (у движка есть готовые UBO/SSBO с матрицами, параметрами и данными моделей).

Пользователь создаёт шейдер через Lua-функцию `gl.CreateShader(shaderParams)` (в LuaUI/LuaRules) или подключает его к материалу модели (`Spring.UnitRendering.SetMaterial`). Движок для своих моделей/карты/воды/теней использует собственные шейдеры из `cont/base/springcontent/shaders/`.

## Зачем это нужно

- **Экранные эффекты**: виньетка, сканлайны, тонирование, цветокоррекция — проект [22-custom-shader](../projects/22-custom-shader.md) рисует такой оверлей в `DrawScreen`.
- **Нестандартная отрисовка моделей**: подсветка выбранных юнитов, запись в GBuffer, собственный расчёт освещения через Lua-материалы.
- **Вычисления на GPU**: compute-шейдеры и SSBO для задач, где важна параллельность.
- **Тюнинг движка**: шейдеры движка ищутся в `shaders/GLSL/...` через VFS, поэтому игра может переопределять их файлами в своём архиве.

## Как это работает

```mermaid
flowchart LR
    A["GLSL-исходник<br/>строка или VFS.LoadFile"] --> B["gl.CreateShader({vertex, fragment, uniforms})"]
    B --> C["shaderID (индекс) + raw GL program ID"]
    D["Вершины: VBO Define/Upload"] --> E["VAO: AttachVertexBuffer/Index/Instance"]
    F["UBO/SSBO движка:<br/>gl.GetEngineUniformBufferDef(0/1)"] --> A
    C --> G["Draw-фаза: gl.UseShader(shaderID)"]
    E --> G
    G --> H["gl.Uniform / textures / vao:DrawArrays или DrawElements или Submit"]
    H --> I["gl.UseShader(0), восстановить состояние"]
```

1. Исходник шейдера либо создаётся в Lua строкой, либо читается из файла через `VFS.LoadFile("shaders/...")`.
2. Для GL4-шейдеров, которым нужны матрицы камеры/параметры движка, в исходник после `#version` подставляются определения `gl.GetEngineUniformBufferDef(0)` и `gl.GetEngineUniformBufferDef(1)`.
3. `gl.CreateShader` компилирует и линкует программу, применяет начальные значения uniforms и возвращает **внутренний индекс** `shaderID` (вторым значением — сырой GL program ID). При ошибке возвращается `nil`, текст пишется в `gl.GetShaderLog()`.
4. Геометрия подготавливается через `gl.GetVBO` (`Define`, `Upload`) и `gl.GetVAO` (`AttachVertexBuffer`, `AttachIndexBuffer`, `AttachInstanceBuffer`).
5. В draw call-in'е (`DrawScreen`, `DrawScreenEffects`, `DrawWorld` и т. п.) шейдер активируется `gl.UseShader(shaderID)`, обновляются uniforms, выставляются blend/depth/cull, выполняется отрисовка (`vao:DrawArrays`, `vao:DrawElements`, `vao:Submit`).
6. После отрисовки состояние восстанавливается: `gl.UseShader(0)`, исходные blend/depth/cull.

## Практическая реализация

### 1. Скопируйте учебный проект

В [22-custom-shader](../projects/22-custom-shader.md) уже готова структура:

```text
22-custom-shader/
├── LuaUI/Widgets/shader_overlay.lua   # создаёт шейдер/VBO/VAO и рисует в DrawScreen
├── shaders/overlay.vert.glsl          # #version 420, атрибуты 0 и 1
├── shaders/overlay.frag.glsl          # #version 420, u_time/u_intensity/u_tint
└── modinfo.lua
```

### 2. Создайте шейдер и геометрию

- Проверьте доступность GL API: `if not gl.CreateShader or not gl.GetVBO or not gl.GetVAO then ... end` (в headless `gl.*` отсутствует, при `LuaShaders=false` шейдеры недоступны).
- Загрузите исходники через `VFS.LoadFile(...)` (не забудьте проверить `nil`).
- Вызовите `gl.CreateShader` с `vertex`, `fragment`, при необходимости `uniformFloat`/`uniformInt`.
- Создайте VBO (`gl.GetVBO(GL.ARRAY_BUFFER, false)`), опишите атрибуты (`Define`) и загрузите вершины (`Upload`), создайте VAO и привяжите буфер (`AttachVertexBuffer`).

### 3. Нарисуйте и проверьте

- В `DrawScreen`/`DrawWorld` активируйте шейдер, обновите uniforms, настройте состояние и нарисуйте VAO.
- В конце верните `gl.UseShader(0)` и прежние состояния.
- Проверка: в `infolog.txt` должно появиться сообщение виджета о готовности; при ошибке компиляции/линковки выведите `gl.GetShaderLog()`. Пустой лог при `nil` чаще всего означает ошибку линковки (несовпадение `in/out` между стадиями).
- В headless-режиме проверяется только загрузка каркаса игры (лог `reports/runtime/examples/22-custom-shader.log`), сам рендер — `PARTIAL`.

### 4. Подключение UBO/SSBO движка к Lua VBO/VAO

Если шейдеру нужны матрицы камеры или данные моделей:

1. Проверьте `Platform.glHaveGL4` — без него `gl.GetEngineUniformBufferDef` не вернёт данных.
2. Вставьте UBO-блоки в исходник **после** строки `#version`:

   ```lua
   local uboDefs = gl.GetEngineUniformBufferDef(0) .. "\n" .. gl.GetEngineUniformBufferDef(1)
   local src = src:gsub("//__ENGINEUBO__", function() return uboDefs end)
   ```

3. Не передавайте `definitions`/`defines` одновременно с `#version` в исходнике — иначе `#define` окажется раньше `#version`.
4. Для отрисовки юнитов движка используйте `VBO:ModelsVBO()` (общий VBO моделей, 80 байт на вершину), `InstanceDataFromUnitIDs`, `VAO:AddUnitsToSubmission`/`Submit` и SSBO движка. Подробный пример — [lua-shader-examples.md](lua-shader-examples.md) и [rendering/lua-vbo-vao.md](../rendering/lua-vbo-vao.md).

## Пример кода

Ниже — рабочий каркас экранного шейдера из проекта 22, разбитый на части.

### Часть 1. Исходники GLSL

`shaders/overlay.vert.glsl`:

```glsl
#version 420
layout(location = 0) in vec2 a_pos;
layout(location = 1) in vec2 a_uv;
out vec2 v_uv;
void main() {
    v_uv = a_uv;
    gl_Position = vec4(a_pos, 0.0, 1.0);
}
```

`shaders/overlay.frag.glsl`:

```glsl
#version 420
in vec2 v_uv;
out vec4 fragColor;
uniform float u_time;
uniform float u_intensity;
uniform vec4 u_tint;
void main() {
    vec2 p = v_uv * 2.0 - 1.0;
    float vignette = smoothstep(0.55, 1.25, length(p));
    float scan = 0.5 + 0.5 * sin(v_uv.y * 240.0 + u_time * 4.0);
    float alpha = (vignette * 0.35 + (1.0 - scan) * 0.05) * u_intensity;
    fragColor = vec4(mix(u_tint.rgb, vec3(0.65, 1.0, 0.95), 0.25), clamp(alpha, 0.0, 0.85));
}
```

### Часть 2. Создание шейдера и геометрии

```lua
local shaderID, vbo, vao

local function InitGL()
    if not gl.CreateShader or not gl.GetVBO or not gl.GetVAO then
        return false, "GL API недоступен (headless/LuaShaders=false?)"
    end
    local vertSrc = VFS.LoadFile("shaders/overlay.vert.glsl")
    local fragSrc = VFS.LoadFile("shaders/overlay.frag.glsl")
    if not vertSrc or not fragSrc then
        return false, "не удалось прочитать GLSL-файлы"
    end

    shaderID = gl.CreateShader({
        vertex = vertSrc,
        fragment = fragSrc,
        uniformFloat = {
            u_time = 0.0,
            u_intensity = 0.65,
            u_tint = { 0.25, 0.85, 0.95, 1.0 },
        },
    })
    if not shaderID then
        return false, "шейдер не собрался: " .. tostring(gl.GetShaderLog())
    end

    vbo = gl.GetVBO(GL.ARRAY_BUFFER, false)
    vbo:Define(4, {
        { id = 0, name = "a_pos", size = 2 },
        { id = 1, name = "a_uv", size = 2 },
    })
    vbo:Upload({
        -1.0, -1.0, 0.0, 0.0,
         1.0, -1.0, 1.0, 0.0,
        -1.0,  1.0, 0.0, 1.0,
         1.0,  1.0, 1.0, 1.0,
    })
    vao = gl.GetVAO()
    vao:AttachVertexBuffer(vbo)
    return true
end
```

### Часть 3. Отрисовка и очистка

```lua
function widget:Initialize()
    local ok, err = InitGL()
    if not ok then
        Spring.Echo(err)
        widgetHandler:RemoveWidget()
    end
end

function widget:DrawScreen(viewSizeX, viewSizeY)
    if not shaderID then return end
    gl.UseShader(shaderID)
    gl.Uniform("u_time", Spring.GetGameSeconds() or 0)
    gl.Uniform("u_intensity", 0.65)
    gl.DepthTest(false)
    gl.Blending(GL.SRC_ALPHA, GL.ONE_MINUS_SRC_ALPHA)
    vao:DrawArrays(GL.TRIANGLE_STRIP, 4)
    gl.UseShader(0)
    gl.Blending(false)
    gl.DepthTest(true)
end

function widget:Shutdown()
    if vao then vao:Delete() end
    if vbo then vbo:Delete() end
    if shaderID then gl.DeleteShader(shaderID) end
end
```

Полный виджет с переключением по `F9`, конфигом и пояснениями — в проекте [22-custom-shader](../projects/22-custom-shader.md).

## Описание параметров

### Таблица `shaderParams` для `gl.CreateShader`

| Ключ | Тип | По умолчанию | Назначение | Пример использования |
| --- | --- | --- | --- | --- |
| `vertex`, `fragment`, `geometry`, `tcs`, `tes` | string или string[] | — | Исходники стадий графической программы; можно опустить отдельные стадии | `vertex = vsSrc, fragment = fsSrc` |
| `compute` | string или string[] | — | Compute-шейдер; **нельзя** смешивать с графическими стадиями в одном вызове (вернёт `nil`) | `compute = csSrc` |
| `definitions` / `defines` | string или string[] | — | Строки `#define`, добавляются в общий список definitions | `definitions = { "#define USE_FOG" }` |
| `geoInputType`, `geoOutputType`, `geoOutputVerts` | GL-константа / int | — | Параметры geometry shader (`GL_GEOMETRY_INPUT_TYPE_EXT`, `GL_GEOMETRY_OUTPUT_TYPE_EXT`, `GL_GEOMETRY_VERTICES_OUT_EXT`), применяются до линковки | `geoInputType = GL.TRIANGLES` |
| `uniform` | table `{name=value}` | — | «Смешанная» таблица: тип определяется по фактическому типу активной униформы (auto-detect) | `uniform = { opacity = 0.5 }` |
| `uniformFloat`, `uniformInt`, `uniformMatrix` | table | — | Явные типы; значения: число, массив 2–4 (vecN) или длинный массив (1D array через `glUniform1fv/iv`); для matrix — 4/9/16 floats | `uniformInt = { tex = 0 }`, `uniformFloat = { tint = {1,0,0,1} }` |

Возврат: при успехе — `shaderID` (внутренний индекс) и **вторым значением** сырой GL program ID; в `gl.UseShader`, `gl.DeleteShader`, `gl.GetUniformLocation` и т. д. передаётся именно `shaderID`. При ошибке возвращается `nil` (без значений) и заполняется `gl.GetShaderLog()`; лог очищается в начале каждого `gl.CreateShader`.

### Типы и особенности

| Параметр/функция | Назначение | Пример |
| --- | --- | --- |
| `gl.UseShader(id)` | Активировать программу (0 — отключить); только в draw call-in'ах | `gl.UseShader(shaderID)` |
| `gl.ActiveShader(id, func, ...)` | Временно забиндить шейдер и вызвать `func`; работает вне draw call-in'ов, внутри разрешены `gl.Uniform*` | `gl.ActiveShader(id, function() gl.Uniform(...) end)` |
| `gl.GetUniformLocation(id, name)` | Вернуть/закэшировать location (или -1) | `local loc = gl.GetUniformLocation(id, "tint")` |
| `gl.Uniform(nameOrLoc, ...)` | Задать uniform по имени или location | `gl.Uniform("u_time", t)` |
| `gl.GetShaderLog()` | Текст ошибки компиляции/линковки/валидации | `Spring.Echo(gl.GetShaderLog())` |
| `gl.DeleteShader(id)` | Удалить программу | в `Shutdown` |
| `gl.GetEngineUniformBufferDef(0/1)` | GLSL-блок UBO движка (только при `Platform.glHaveGL4`) | `ubo0 .. ubo1` |
| `gl.GetEngineModelUniformDataDef()` | GLSL-блок `ModelUniformData` (SSBO binding 1) | подставить в шейдер |
| `gl.SetUnitBufferUniforms(id, values, offset?)` | Записать до 16 float в `userDefined` юнита | `{1,0.6,0.1,1}` |

## Рекомендации и ограничения

1. **Версии GLSL.** Движковые шейдеры обычно используют `#version 130` (legacy совместимый профиль) или `#version 430 core` для GL4-моделей/теней. Пишите минимальную версию, соответствующую используемым возможностям (UBO — 140+/420, SSBO/`layout(binding)` для SSBO — 430 или extension).
2. **`#version` и definitions.** Для `gl.CreateShader` придерживайтесь шаблона «`#version` первой строкой исходника + подстановка UBO в маркер через `gsub`», не смешивая `#version` в исходнике с `definitions` в таблице. Для `.lua`-контейнеров движка (`LoadFromLua`) и `.glsl` движка допустимо разделять `definitions` и `#version` в исходнике.
3. **`#include` нет.** Используйте `gl.GetEngineUniformBufferDef(0/1)`, `gl.GetEngineModelUniformDataDef()` или собственную склейку строк/`VFS.LoadFile`.
4. **Проверка ошибок.** `if not shader then Spring.Echo("Shader log:\n" .. (gl.GetShaderLog() or "")) end`; пустой лог при `nil` чаще всего означает ошибку линковки (несовпадение `in/out` между стадиями).
5. **Совместимость.** Проверяйте `Platform.glHaveGL4`, `Platform.glslVersionNum`/`glVersionNum`, наличие функций (`if gl.GetVAO then ...`) и расширений (`gl.HasExtension`). Не полагайтесь на `gl.GetEngineUniformBufferDef` без `Platform.glHaveGL4` — функция вернёт 0 значений.
6. **Производительность.** Кэшируйте `gl.GetUniformLocation` и шейдеры; на стороне движка `UseShaderCache` ускоряет перезагрузку; избегайте пересоздания шейдеров в `Draw*` каждом кадре.
7. **Контекст.** По умолчанию контекст `3.0 compatibility` (`GLContextMajorVersion=3`, `ForceCoreContext=0`); `#version 420/430 core` требует GL4-возможностей, а built-ins вроде `gl_Vertex`/`gl_FragColor` доступны только в compatibility-профиле.
8. **Compute.** `gl.CreateShader({ compute = "..." })`, запуск `gl.DispatchCompute(nx, ny, nz, barriers?)` (проверяет `GL_MAX_COMPUTE_WORK_GROUP_COUNT`), барьер `gl.MemoryBarrier(barriers?)`. Требуется контекст с compute shader (GL 4.3+ / ARB_compute_shader).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `gl.CreateShader` вернул `nil`, лог пуст | Ошибка линковки (несовпадение `in/out`/`varying`), или нет стадий | Проверить `gl.GetShaderLog()`; убедиться, что `vertex` и `fragment` согласованы |
| Ошибка компиляции «`#version` must occur first» | Переданы `definitions` вместе с `#version` в исходнике | Ставить `#version` первой строкой; UBO подставлять после неё; `definitions` не смешивать |
| `gl.UseShader`/`gl.Uniform` не работают | Вызов вне draw call-in'а | Перенести в `Draw*` или использовать `gl.ActiveShader` для вне-draw обновления |
| `gl.GetEngineUniformBufferDef` вернул 0 значений | Нет `Platform.glHaveGL4` или `UniformConstants::Supported()==false` | Проверить `Platform.glHaveGL4`; предусмотреть fallback без UBO |
| `VBO:ModelsVBO()` падает | Нет GL4 (`S3DModelVAO::IsValid() == false`) | Использовать при `Platform.glHaveGL4`; иначе legacy/VAO |
| Шейдер не видит текстуру | Не задан sampler uniform или текстура не привязана к нужному unit | `uniformInt = { tex = 0 }`, `gl.Texture(tex, 0)` |
| UI/мир пропадает после Lua-отрисовки | Не восстановлено GL-состояние | `gl.UseShader(0)`, вернуть blend/depth/cull/FBO |
| Ошибка при `#include` | Загрузчик не поддерживает препроцессорные include | Склеить строки в Lua или вставить нужный код напрямую |
| Шейдер работает на одной машине и падает на другой | Используется слишком новая версия/расширение | Проверять версии/расширения, писать fallback |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Общая архитектура**

    - **`CShaderHandler`** (`shaderHandler`) — реестр программ по классу (`poClass`, например `"[ModelDrawer]"`) и имени; создаёт `GLSLProgramObject` и `GLSLShaderObject`.
    - **`Shader::IProgramObject` / `GLSLProgramObject`** — слинкованная программа: шейдерные объекты (`IShaderObject`), униформы (`UniformState`), флаги (`ShaderFlags`), кэш, перезагрузка (`Reload`/`RecompileIfNeeded`), `SetFlag`/`SetUniform*`.
    - **`Shader::IShaderObject` / `GLSLShaderObject`** — отдельная стадия (vertex/fragment/geometry/tcs/tes/compute): хранит исходник, исходные и изменяемые `#define`-строки, компилирует объект.
    - **GLSL обязателен:** `haveGLSL` требует `GL_SHADING_LANGUAGE_VERSION`, `GL_ARB_vertex_shader`, `GL_ARB_fragment_shader` и OpenGL 2.0 (`GLAD_GL_VERSION_2_0`). В `shaders/ARB/` остаются legacy-файлы ARB-программ (`ARBProgramObject`), но основной путь движка (модели, карта, вода, тени, декали, info-textures) — GLSL.
    - **GL4-возможности** (model drawer, UBO/SSBO, `glMultiDrawElementsIndirect`): `haveGL4 = GL_ARB_multi_draw_indirect && GL_ARB_uniform_buffer_object && GL_ARB_shader_storage_buffer_object && CheckShaderGL4() && !ForceDisableGL4`. Проверять в Lua: `Platform.glHaveGL4`; контекст по умолчанию — 3.0 compatibility, поэтому для `#version 430 core`/SSBO нужен GL4-контекст (см. [rendering/index.md](../rendering/index.md)).

    **Каталог шейдеров движка**

    `cont/base/springcontent/shaders/`:

    - `GLSL/*.glsl` — основные шейдеры: `ModelVertProgGL4.glsl`/`ModelFragProgGL4.glsl`, `ModelVertProg.glsl`/`ModelFragProg.glsl` (legacy GLSL), `ShadowGen*Prog*.glsl`, `SMF*.glsl`, `BumpWater*.glsl`, `GroundDecals*.glsl`, `ModernSky*.glsl`, `ProjFX*.glsl`, `NanoParticle*.glsl`, `DisplayFS.glsl` + `DisplayCurves.glsl`, `SceneDepthCopyFS.glsl`, `MiniMap*.glsl`, `Icons*.glsl`, `Shapes*.glsl`, `Grass*.glsl`, `CubeMap*.glsl`, `FullscreenTriangle*.glsl` и др. (55 файлов в `2026.11.11`).
    - `GLSL/*.lua` — Lua-контейнеры шейдеров: `groundDecals.lua`, `infoHeight.lua`, `infoLOS.lua`, `infoMetal.lua`, `infoPath.lua`.
    - `ARB/*.fp`/`*.vp` — legacy ARB fragment/vertex programs (вода и др.), подключаемые через `ARBProgramObject`.
    - Шейдеры ищутся как `shaders/<fileName>` через `CFileHandler` (по умолчанию `SPRING_VFS_RAW_FIRST`: raw FS/PWD, затем VFS-архивы игры/базы). Поэтому игру/карту можно переопределять файлы `shaders/GLSL/...`, если движок читает их через `CFileHandler`.

    **Движковый загрузчик GLSL (`Shader.cpp`)**

    - `GLSLShaderObject::CompileShaderObject()` **извлекает строку `#version ...`** из исходника и из definitions; версия из definitions перекрывает версию исходника. Затем собирает единый текст: `#version` первой строкой, затем определения (`rawDefStrs + "\n" + modDefStrs`), затем `#line 1` и исходник. Благодаря этому в `.glsl` движка `#version` может находиться в тексте, а `definitions`/флаги корректно оказываются после неё.
    - **`#include` не поддерживается**: препроцессора/склейки файлов в загрузчике нет (кроме ручной конкатенации, как в `SceneTarget.cpp` для `DisplayCurves.glsl + DisplayFS.glsl`). Используйте `definitions`/`#define` или склейку строк на Lua/C++ стороне.
    - `IShaderObject::GetShaderSource()`: если строка `fileName` содержит `void main()`, она трактуется как inline-исходник, иначе читается файл `shaders/<fileName>`.
    - **Флаги:** `IProgramObject::SetFlag(key, value)` / `ShaderFlags`; при компиляции флаги превращаются в `#define`: bool-флаги (bitFlags) — `#define NAME` (проверять через `#ifdef`); int-флаги — `#define NAME <int>`; float-флаги — `#define NAME <float>`. Пример из движка: `ModelDrawerState.cpp` задаёт `USE_SHADOWS`, `DEFERRED_MODE`, `GBUFFER_*_IDX`, `MATMODE_STATIC`, `MATMODE_ARRAY`.
    - **Кэш:** `UseShaderCache=true` (default) — кэш скомпилированных программ по хэшу исходников/definitions/флагов **в памяти процесса** (`shaderHandler->GetShaderCache()`, не на диске). При смене флагов/`Reload` программа берётся из кэша, если хэш совпал, иначе компилируется заново. Перезагрузка с диска — `Reload(true, ...)`/`RecompileIfNeeded`.
    - `LoadFromLua(filename)` (`shaders/*.lua` контейнеры) описан ниже.

    **Lua-контейнеры шейдеров движка (`Shader::LoadFromLua`)**

    `Shader::LoadFromLua` исполняет `.lua`-файл как Lua-таблицу (с доступом к `Spring.GetConfigInt/Float/String`, `Spring.GetLosViewColors`, `Spring.GetSelectedUnitsCount`, `VFS`), поля:

    | Поле | Тип | Смысл |
    | --- | --- | --- |
    | `definitions` | string / string[] | `#define`-строки (можно вычислять через `Spring.GetConfigInt`) |
    | `vertex`, `tcs`, `tes`, `geometry`, `fragment`, `compute` | string / string[] | исходники стадий (конкатенируются) |
    | `textures` | `{ [unit] = "<tex-ref>" }` | авто-привязка текстур через `AddTextureBinding` (ссылочные строки — [textures/texture-reference-strings.md](../textures/texture-reference-strings.md)); биндятся при `Enable`/`UnbindTextures` |
    | `uniform`, `uniformFloat` | `{ name = number\|number[] }` | начальные float-униформы (`uniformFloat` — явный float) |
    | `uniformInt` | `{ name = int\|int[] }` | int/sampler-униформы |
    | `uniformMatrix` | `{ name = {...} }` | матрицы 2×2/3×3/4×4 (только квадратные) |

    Здесь работают правила движкового загрузчика: `#version` переносится наверх, поэтому в `infoHeight.lua`/`infoLOS.lua` `#version 130` стоит внутри `vertex`/`fragment`, а `definitions` — отдельно.

    Пример контейнера (`infoHeight.lua`):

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

    `groundDecals.lua` — пример контейнера без inline-кода: `return { vertex = VFS.LoadFile("shaders/GLSL/GroundDecalsVertProg.glsl"), fragment = VFS.LoadFile("shaders/GLSL/GroundDecalsFragProg.glsl") }` (changelog 2025-06: движок перешёл на загрузку `groundDecals.lua` вместо прямых путей к `.glsl` и разрешил VFS-функции в Lua-шейдерах).

    **Внутренности `gl.CreateShader` (`LuaShaders.cpp`)**

    - **Проверка активных униформов:** `FillActiveUniforms` собирает `glGetActiveUniform` (имена без `[0]`), `ParseUniformSetupTables` применяет таблицы сразу при создании (программа временно биндится), причём тип значения автокорректируется по типу униформы (sampler → int, vec/float → float, matN → matrix). Неактивные/неизвестные имена пропускаются (предупреждение в лог только при `DebugGL`/`DebugGL-errors`).
    - **Ограничение `#version`:** в отличие от движкового `Shader.cpp`, `LuaShaders::CompileObject` **не переносит `#version`** и подаёт `definitions` отдельными строками **перед** исходниками. Поэтому: либо `#version` должна быть первой строкой каждого исходника, а `definitions`/`defines` не передавайте (или они должны начинаться с `#version`, если вы хотите задать версию через definitions и не писать её в исходниках); если в исходнике есть `#version` и при этом переданы `definitions`, `#define` окажется раньше `#version` → ошибка компиляции.
    - **Униформы и состояние:** `gl.UseShader(shaderID)` (только в draw call-in'ах; 0 — отключить) возвращает `true/false`; `gl.ActiveShader(shaderID, func, ...)` временно биндит шейдер, вызывает `func` и восстанавливает программу — работает в т. ч. вне draw call-in'ов, при этом внутри `func` `gl.Uniform*` разрешены (счётчик `activeShaderDepth`). `gl.GetUniformLocation(id, name)` возвращает/кэширует location (или -1); `gl.Uniform*` принимают как location, так и имя строкой.
    - **Движковые униформы:** `gl.GetEngineUniformBufferDef(index)` (0/1, только при `Platform.glHaveGL4`) возвращает готовый GLSL-блок UBO движка; `gl.GetEngineModelUniformDataDef()` — GLSL-блок `ModelUniformData` (SSBO binding 1; один элемент — для индексации массива по `instData.y` см. [glsl-ubo.md](glsl-ubo.md)); `gl.GetEngineModelUniformDataSize()` — размер SSBO в элементах и байтах; `gl.SetUnitBufferUniforms`/`SetFeatureBufferUniforms` — запись до 16 float в `userDefined` конкретного юнита/фичи.

??? info "Источники и проверка достоверности"
    - [ShaderHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/ShaderHandler.cpp), [Shader.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.h), [Shader.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp) — архитектура, `#version`/definitions, кэш, reload.
    - [LuaShaderContainer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/LuaShaderContainer.cpp) — Lua-контейнеры движка.
    - [LuaShaders.cpp:627-780](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaShaders.cpp#L627-L780), [LuaShaders.cpp:409-435](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaShaders.cpp#L409-L435) — `gl.CreateShader`, униформы, ограничения `#version`.
    - [GlobalRendering.cpp:911-917](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L911-L917), [GlobalRendering.cpp:972-976](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L972-L976) — требования GLSL/GL4.
    - [Shader.cpp:170-213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp#L170-L213), [Shader.cpp:638-647](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp#L638-L647), [Shader.cpp:117-142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp#L117-L142) — компиляция, кэш, поиск файлов.
    - [ModelDrawerState.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawerState.cpp) — примеры `SetFlag`/`#define`.
    - [ModelFragProgGL4.glsl](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelFragProgGL4.glsl), [infoHeight.lua](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/infoHeight.lua) — примеры движковых шейдеров.
    - Учебный проект [22-custom-shader](../projects/22-custom-shader.md), `shaders/overlay.*.glsl`, `LuaUI/Widgets/shader_overlay.lua`; `reports/runtime/examples/22-custom-shader.log` (headless — только загрузка).

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Rendering/Shaders/ShaderStates.h#L226-L245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/ShaderStates.h#L226-L245)

## Связанные разделы

- [GLSL UBO и SSBO движка](glsl-ubo.md)
- [Примеры Lua-шейдеров](lua-shader-examples.md)
- [OpenGL API](../rendering/opengl-api.md)
- [Сгенерированный справочник gl-01](../lua-api/namespaces/gl-01.md), [gl-03](../lua-api/namespaces/gl-03.md)
- [Lua VBO/VAO](../rendering/lua-vbo-vao.md)
- [Материалы](../materials/index.md)
- [Проект 22: пользовательский шейдер](../projects/22-custom-shader.md)

## Следующий шаг

Разберитесь со встроенными UBO/SSBO движка и ограничениями — откройте [GLSL UBO и SSBO](glsl-ubo.md); после шейдеров переходите к разделу [Звук](../audio/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Рендеринг](../rendering/index.md){ .md-button }

[Далее: Звук →](../audio/index.md){ .md-button .md-button--primary .lesson-next }

</div>
