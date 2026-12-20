<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 22-custom-shader — пользовательский GLSL-шейдер в LuaUI

**Каталог проекта:** [`examples/projects/22-custom-shader/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/22-custom-shader/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): LuaUI-виджет
`shader_overlay.lua` создаёт полноэкранный шейдер `#version 420` через
`gl.CreateShader`, передаёт геометрию через VBO/VAO
(`gl.GetVBO`/`gl.GetVAO`), обновляет форму через `gl.Uniform` и рисует
экранный эффект (виньетка + сканлайны + бегущая волна) поверх кадра. `F9`
включает/отключает эффект.

## Назначение

- Показать рабочий современный путь Lua `gl` API Recoil:
  - загрузка GLSL-исходников из VFS через `VFS.LoadFile`;
  - `gl.CreateShader({ vertex=..., fragment=..., uniformFloat=... })`;
  - `gl.GetVBO(GL.ARRAY_BUFFER, false)` + `VBO:Define`/`VBO:Upload`;
  - `gl.GetVAO()` + `VAO:AttachVertexBuffer` + `VAO:DrawArrays`;
  - `gl.UseShader`, `gl.Uniform(name, value)`, `gl.Blending`,
    `gl.DepthTest`;
  - `gl.DeleteShader`, `VBO:Delete`, `VAO:Delete` в `Shutdown`.
- Показать ограничения и различия:
  - `gl.*` отсутствует в headless-сборке и при выключенном конфиге
    `LuaShaders`; в `2026.11.11` шейдеры создаются только если
    `LuaOpenGL::canUseShaders` (`LuaShaders`, default `true`,
    `headlessValue(false)`, `safemodeValue(false)`);
  - `gl.UseShader`/`gl.Uniform` требуют активного drawing-контекста
    (`DrawScreen`/`DrawWorld`), кроме `gl.ActiveShader` для не-draw вызовов;
  - `gl.GetVBO`/`gl.GetVAO` возвращают `nil`, если нужные GL-расширения
    (`GL_ARB_vertex_buffer_object`, `GL_ARB_vertex_array_object`,
    `GL_ARB_instanced_arrays`, `GL_ARB_draw_elements_base_vertex`,
    `GL_ARB_multi_draw_indirect` и др.) недоступны;
  - UBO движка (`gl.GetEngineUniformBufferDef`) доступны только при
    `Platform.glHaveGL4`; для экранного clip-space квада они не нужны.
- Сравнить с официальными примерами: `gui_xray_shader.lua` использует
  legacy-атрибуты `gl_Vertex`/`gl_NormalMatrix`/`gl_ModelViewMatrix` и
  `gl.BeginEnd`; `gui_buildsquare_gl4.lua` — `#version 420`, UBO и
  VAO/VBO. Данный проект повторяет современный путь второго примера, но без
  UBO и с экранным квадом.

## Требования

- Recoil Engine `2026.11.11` с графическим запуском (`spring`, не
  `spring-headless`), поддержкой GL4/GLSL 420 и включённым `LuaShaders`
  (по умолчанию `true`).
- Карта в `maps/`, полное имя игры — `Shader Overlay Demo 0.1.0`.
- `bash`, `zip`/`7z`, `luac`.

## Структура

```text
22-custom-shader/
├── modinfo.lua
├── gamedata/
│   └── modrules.lua                # constructionDecay = false
├── LuaRules/
│   ├── main.lua                    # synced entry (пустой список гаджетов)
│   └── draw.lua                    # unsynced entry
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── shader_overlay.lua      # виджет: загрузка GLSL, VBO/VAO, отрисовка
├── shaders/
│   ├── overlay.vert.glsl           # вершинный шейдер (#version 420)
│   └── overlay.frag.glsl           # фрагментный шейдер (#version 420)
├── pack.sh
└── README.md
```

Собственных UnitDef/моделей/текстур нет: проект рисует экранный оверлей в
любой карте. `gamedata/unitdefs.lua` не определяет юнитов; игра
загружается как минимальный каркас с LuaRules/LuaUI.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/22-custom-shader.sdz
./pack.sh sd7        # dist/22-custom-shader.sd7
```

```bash
cp dist/22-custom-shader.sdz "$DATA_DIR/games/"
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         --game "Shader Overlay Demo 0.1.0" --map "<имя карты>"
```

## Код шейдеров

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
	float radius = length(p);

	float vignette = smoothstep(0.55, 1.25, radius);
	float scan = 0.5 + 0.5 * sin(v_uv.y * 240.0 + u_time * 4.0);
	float sweep = 0.5 + 0.5 * sin(u_time * 1.3 - v_uv.x * 6.0);
	float pulse = mix(scan, sweep, 0.35);

	float alpha = (vignette * 0.35 + (1.0 - scan) * 0.05 + pulse * 0.03) * u_intensity;
	vec3 color = mix(u_tint.rgb, vec3(0.65, 1.0, 0.95), pulse * 0.25);
	fragColor = vec4(color, clamp(alpha, 0.0, 0.85));
}
```

## Объяснение реализации

### Виджет `LuaUI/Widgets/shader_overlay.lua`

1. `GetInfo` возвращает `name = "GLSL Overlay Demo"`, `layer = -100`
   (низкий слой), `enabled = true`.
2. `Initialize`:
   - читает `shader_overlay_enabled` (`Spring.GetConfigInt`), получает
     клавишу `F9` (`Spring.GetKeyCode("f9")`);
   - вызывает `InitGL()`:
     - проверяет наличие `gl.CreateShader`, `gl.GetVBO`, `gl.GetVAO`; при
       отсутствии — лог и `widgetHandler:RemoveWidget()`;
     - загружает исходники через `VFS.LoadFile("shaders/overlay.vert.glsl")` и
       `VFS.LoadFile("shaders/overlay.frag.glsl")`;
     - вызывает `gl.CreateShader({ vertex=..., fragment=...,
       uniformFloat = { u_time = 0.0, u_intensity = 0.65,
       u_tint = {0.25, 0.85, 0.95, 1.0} } })`. Функция возвращает два
       значения: Lua-индекс шейдера и сырой `GLuint` программы
       (`LuaShaders::CreateShader`); виджет сохраняет первое (индекс) в
       `shaderID`; при ошибке `nil`/`0` выводит `gl.GetShaderLog()`;
     - создаёт VBO `gl.GetVBO(GL.ARRAY_BUFFER, false)` (обновляется один раз),
       объявляет 4 вершины с атрибутами `{ id=0, name="a_pos", size=2 }` и
       `{ id=1, name="a_uv", size=2 }`, загружает interleaved-массив из
       4 вершин `(-1,-1,0,0), (1,-1,1,0), (-1,1,0,1), (1,1,1,1)`;
     - создаёт `gl.GetVAO()`, привязывает VBO через
       `vao:AttachVertexBuffer(vbo)`. При `nil` от VBO/VAO очищает ресурсы.
3. `Update(dt)` накапливает `elapsed` — время для `u_time`.
4. `DrawScreen(viewSizeX, viewSizeY)`:
   - если эффект выключен или ресурсы не созданы — выход;
   - `gl.UseShader(shaderID)` — активирует программу (обязательно перед
     `gl.Uniform`; `UseShader` проверяет drawing-контекст);
   - `gl.Uniform("u_time", elapsed)` и `gl.Uniform("u_intensity", intensity)`
     — строковое имя ищется в активной программе
     (`activeProgram`), затем вызывается `glUniform1f`; вектор `u_tint`
     задан при создании шейдера в `uniformFloat`;
   - `gl.DepthTest(false)`, `gl.Blending(GL.SRC_ALPHA,
     GL.ONE_MINUS_SRC_ALPHA)`;
   - `vao:DrawArrays(GL.TRIANGLE_STRIP, 4)` — 4 вершины VBO рисуются как
     `TRIANGLE_STRIP` (два треугольника на весь экран в clip-space);
   - `gl.UseShader(0)`, `gl.Blending(false)`, `gl.DepthTest(false)`,
     `gl.Color(1,1,1,1)` — возврат состояния.
5. `KeyPress(key, mods, isRepeat)`: по `F9` (без повтора) переключает
   `enabled`, сохраняет в `Spring.SetConfigInt("shader_overlay_enabled", ...)`
   и поглощает клавишу (`return true`).
6. `Shutdown`: `CleanupGL()` — `vao:Delete()`, `vbo:Delete()`,
   `gl.DeleteShader(shaderID)`.

### Почему не нужен UBO и `gl.BeginEnd`

Вершинный шейдер получает позицию уже в clip-space (`gl_Position =
vec4(a_pos, 0, 1)`), поэтому матрицы камеры/экрана из UBO движка не нужны.
Это позволяет использовать `#version 420` без `gl.GetEngineUniformBufferDef`
и `//__ENGINEUNIFORMBUFFERDEFS__`. Для сравнения: `gui_buildsquare_gl4.lua`
рисует мировую геометрию и подставляет UBO-определения
`gl.GetEngineUniformBufferDef(0..1)`, а `gui_xray_shader.lua` полагается на
compatibility-атрибуты `gl_Vertex`/`gl_ModelViewMatrix` через
`gl.BeginEnd`.

```mermaid
flowchart LR
  A["shaders/overlay.*.glsl<br/>(VFS.LoadFile)"] --> S["gl.CreateShader<br/>#version 420"]
  V["Массив вершин<br/>4 × (x,y,u,v)"] --> VB["gl.GetVBO<br/>Define + Upload"]
  VB --> VA["gl.GetVAO<br/>AttachVertexBuffer"]
  S --> D["DrawScreen:<br/>UseShader + Uniform + DrawArrays"]
  VA --> D
  U["Update(dt): elapsed"] --> D
  D --> O["Экранный эффект:<br/>виньетка + сканлайны + волна"]
```

## Ожидаемый результат

- В `infolog.txt`/stdout: `[shader-overlay] initialized: GLSL overlay ready
  (F9 toggles)`; при отсутствии GL API/расширений/ошибке компиляции —
  сообщение `[shader-overlay] ...` и удаление виджета через
  `widgetHandler:RemoveWidget()`.
- Поверх игрового экрана виден полупрозрачный эффект: затемнение по краям
  (виньетка), тонкие горизонтальные сканлайны и плавно бегущая волна
  бирюзового оттенка; эффект анимирован по времени.
- `F9` скрывает/показывает эффект; состояние сохраняется в конфиге
  `shader_overlay_enabled`. При выключенном эффекте `DrawScreen` не делает
  GL-вызовов.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/22-custom-shader.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1);
- `./pack.sh sdz` создал `dist/22-custom-shader.sdz` (9 файлов, включая
  `shaders/overlay.vert.glsl`, `shaders/overlay.frag.glsl`,
  `shader_overlay.lua`);
- синтаксис GLSL и порядок `#version`/атрибутов проверены вручную;
  компилятор GLSL движка в рамках подготовки не запускался;
- API сверен с исходниками: `rts/Lua/LuaShaders.cpp` (`CreateShader`
  возвращает индекс и raw program, `UseShader`, `Uniform`,
  `CheckDrawingEnabled`, `LuaShaders` config), `rts/Lua/LuaVBO.cpp`
  (`GetVBO`, `VBO:Define/Upload/Delete`, проверка расширений),
  `rts/Lua/LuaVAO.cpp` (`GetVAO`, `DrawArrays`, проверка расширений),
  `rts/Lua/LuaOpenGL.cpp` (регистрация `LuaShaders`, `LuaVBOs`,
  `LuaVAOs`, `ResetGLState`, `EnableDrawScreenCommon`), а также официальные
  примеры `cont/examples/Widgets/gui_buildsquare_gl4.lua` и
  `cont/examples/Widgets/gui_xray_shader.lua` и руководство
  `doc/site/content/docs/guides/rendering/making-shaders.md`.

Не проверялось: компиляция шейдера в OpenGL-драйвере, фактический рендер
эффекта, поведение blend/depth-состояния в рантайме, отображение на разных
разрешениях/GPU, работоспособность на GL < 4.2 (при `#version 420` шейдер не
скомпилируется и виджет отключится с логом `gl.GetShaderLog()`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
./pack.sh sdz
7z l dist/22-custom-shader.sdz | head -30
```

## Ограничения и риски

- Требуется GPU/драйвер с GLSL 420; на старых/урезанных драйверах виджет
  отключится (в лог попадёт ошибка компиляции). При необходимости
  адаптируйте `#version` и синтаксис под доступный GL.
- В `spring-headless` `gl.*` отсутствует; эффект не рисуется, но сам
  каркас игры загрузится.
- Экранный квад рисуется в clip-space и перекрывает всю область вида, включая
  UI; эффект намеренно полупрозрачный. `gl.Blending(false)` в конце
  возвращает базовое состояние, но при нестандартных хуках других виджетов
  стоит проверять порядок слоёв (`layer = -100`).
- При перезагрузке виджета ресурсы освобождаются в `Shutdown`; при
  некорректном завершении процесса GPU-ресурсы освободит контекст движка.
- Нет проверки `Platform.glHaveGL4`/`Platform.glslVersionNum` перед
  созданием шейдера — используется фактический результат
  `gl.CreateShader`.

## Источники

- [`rts/Lua/LuaShaders.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaShaders.cpp) — `CreateShader`, `UseShader`, `Uniform`, `GetShaderLog`, `LuaShaders` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaVBO.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBO.cpp) — `GetVBO`, `Define`, `Upload`, `Delete`, проверка расширений (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaVAO.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAO.cpp) — `GetVAO`, `AttachVertexBuffer`, `DrawArrays`, `Delete` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaOpenGL.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp) — регистрация `LuaShaders`/`LuaVBOs`/`LuaVAOs`, `LuaShaders` config, `EnableDrawScreenCommon` (`VERIFIED_SOURCE`).
- [`cont/examples/Widgets/gui_buildsquare_gl4.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/gui_buildsquare_gl4.lua) — пример GL4 VAO/VBO/шейдера (`DOCUMENTED`).
- [`cont/examples/Widgets/gui_xray_shader.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/gui_xray_shader.lua) — пример legacy-шейдера (`DOCUMENTED`).
- [`doc/site/content/docs/guides/rendering/making-shaders.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/rendering/making-shaders.md) — руководство по шейдерам и UBO (`DOCUMENTED`).
- [`doc/site/content/docs/guides/rendering/lua-vbo-vao/_index.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/rendering/lua-vbo-vao/_index.md) — описание VBO/VAO API (`DOCUMENTED`).

См. также [файл о шейдерах и шрифтах](../file-formats/shaders-and-fonts.md)
и [CLI движка](../getting-started/cli.md).

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/draw.lua`"

    ```lua
    -- Unsynced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/draw.lua).
    -- Обязательна для инициализации split-обработчика LuaRules.
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaRules/main.lua`"

    ```lua
    -- Synced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/main.lua).
    -- Обработчик гаджетов берём из basecontent (VFS.BASE -> springcontent.sdz).
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaUI/Widgets/shader_overlay.lua`"

    ```lua
    -- Виджет пользовательского GLSL-шейдера.
    -- Использует современные VAO/VBO (gl.GetVBO/gl.GetVAO) и gl.CreateShader
    -- с #version 420. Шейдеры лежат в shaders/overlay.vert.glsl и
    -- shaders/overlay.frag.glsl и загружаются через VFS.LoadFile.
    --
    -- Ограничения:
    --   * gl.* отсутствует в headless-сборке и при выключенном LuaShaders;
    --   * gl.UseShader/gl.Uniform допустимы только в Draw*-callin (или в
    --     gl.ActiveShader для не-draw контекста);
    --   * gl.GetVBO/gl.GetVAO требуют поддержки GL_ARB_vertex_buffer_object,
    --     GL_ARB_vertex_array_object и др. (возвращают nil при отсутствии).
    -- F9 скрывает/показывает эффект; состояние хранится в конфиге.

    function widget:GetInfo()
        return {
            name = "GLSL Overlay Demo",
            desc = "Полноэкранный шейдерный оверлей на GLSL 420 (F9 — вкл/выкл).",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = -100,
            enabled = true,
        }
    end

    local CONFIG_KEY = "shader_overlay_enabled"
    local VERT_PATH = "shaders/overlay.vert.glsl"
    local FRAG_PATH = "shaders/overlay.frag.glsl"

    local enabled = true
    local elapsed = 0
    local intensity = 0.65
    local toggleKey = nil

    local shaderID = nil
    local vbo = nil
    local vao = nil

    local function Goodbye(reason)
        Spring.Echo("[shader-overlay] " .. reason)
        if widgetHandler and widgetHandler.RemoveWidget then
            widgetHandler:RemoveWidget()
        end
    end

    local function CleanupGL()
        if vao then
            vao:Delete()
            vao = nil
        end
        if vbo then
            vbo:Delete()
            vbo = nil
        end
        if shaderID then
            gl.DeleteShader(shaderID)
            shaderID = nil
        end
    end

    local function InitGL()
        if not gl.CreateShader or not gl.GetVBO or not gl.GetVAO then
            return false, "GL API недоступен (headless/LuaShaders=false?)"
        end

        local vertSrc = VFS.LoadFile(VERT_PATH)
        local fragSrc = VFS.LoadFile(FRAG_PATH)
        if not vertSrc or not fragSrc then
            return false, "не удалось прочитать GLSL-файлы через VFS.LoadFile"
        end

        shaderID = gl.CreateShader({
            vertex = vertSrc,
            fragment = fragSrc,
            uniformFloat = {
                u_time = 0.0,
                u_intensity = intensity,
                u_tint = { 0.25, 0.85, 0.95, 1.0 },
            },
        })
        if not shaderID then
            return false, "компиляция/линковка шейдера не удалась: " .. tostring(gl.GetShaderLog())
        end

        -- Полноэкранный quad: 4 вершины, атрибут 0 = clip-space позиция (vec2),
        -- атрибут 1 = UV (vec2). Формат interleaved: x y u v на вершину.
        vbo = gl.GetVBO(GL.ARRAY_BUFFER, false)
        if not vbo then
            CleanupGL()
            return false, "gl.GetVBO вернул nil"
        end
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
        if not vao then
            CleanupGL()
            return false, "gl.GetVAO вернул nil"
        end
        vao:AttachVertexBuffer(vbo)
        return true
    end

    function widget:Initialize()
        enabled = Spring.GetConfigInt(CONFIG_KEY, 1) ~= 0
        toggleKey = Spring.GetKeyCode("f9")

        local ok, err = InitGL()
        if not ok then
            CleanupGL()
            Goodbye(err)
            return
        end
        Spring.Echo("[shader-overlay] initialized: GLSL overlay ready (F9 toggles)")
    end

    function widget:Shutdown()
        CleanupGL()
        Spring.Echo("[shader-overlay] shutdown")
    end

    function widget:KeyPress(key, mods, isRepeat)
        if key == toggleKey and not isRepeat then
            enabled = not enabled
            Spring.SetConfigInt(CONFIG_KEY, enabled and 1 or 0)
            Spring.Echo("[shader-overlay] effect " .. (enabled and "enabled" or "disabled"))
            return true
        end
        return false
    end

    function widget:Update(dt)
        elapsed = elapsed + (dt or 0)
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        if not enabled or not shaderID or not vao then
            return
        end

        -- GL-состояние: прозрачное наложение поверх кадра, без depth-теста.
        gl.UseShader(shaderID)
        gl.Uniform("u_time", elapsed)
        gl.Uniform("u_intensity", intensity)
        gl.DepthTest(false)
        gl.Blending(GL.SRC_ALPHA, GL.ONE_MINUS_SRC_ALPHA)

        vao:DrawArrays(GL.TRIANGLE_STRIP, 4)

        gl.UseShader(0)
        gl.Blending(false)
        gl.DepthTest(false)
        gl.Color(1.0, 1.0, 1.0, 1.0)
    end
    ```

??? example "`LuaUI/main.lua`"

    ```lua
    --------------------------------------------------------------------------------
    -- Точка входа LuaUI шаблона RTS Starter.
    -- Адаптировано из RecoilExampleMod и basecontent:
    --   rts/Lua/LuaUI.cpp
    --   cont/base/springcontent/LuaHandler/handler.lua
    -- Виджеты находятся в LuaUI/Widgets/*.lua.
    --------------------------------------------------------------------------------

    LUA_NAME    = Script.GetName()
    LUA_DIRNAME = Script.GetName() .. "/"
    LUA_VERSION = Script.GetName() .. " v1.0"

    _G[("%s_DIRNAME"):format(LUA_NAME:upper())] = LUA_DIRNAME
    _G[("%s_VERSION"):format(LUA_NAME:upper())] = LUA_VERSION

    VFS.DEF_MODE = VFS.RAW_FIRST

    if Spring.SetLogSectionFilterLevel then
        Spring.SetLogSectionFilterLevel(LUA_NAME, "info")
    else
        local origSpringLog = Spring.Log
        Spring.Log = function(name, level, ...)
            if type(level) == "string" and level == "info" then
                Spring.Echo(("[%s]"):format(name), ...)
            else
                origSpringLog(name, level, ...)
            end
        end
    end

    VFS.Include("LuaHandler/Utilities/utils.lua", nil, VFS.DEF_MODE)
    include "LuaHandler/handler.lua"

    Spring.Log(LUA_NAME, "info", LUA_VERSION .. " (" .. _VERSION .. ")")
    ```

??? example "`gamedata/modrules.lua`"

    ```lua
    return {
        construction = {
            constructionDecay = false,
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    local modinfo = {
        name        = "Shader Overlay Demo",
        shortname   = "SHADER",
        game        = "Shader Overlay Demo",
        shortgame   = "SHADER",
        description = "Пользовательский GLSL-шейдер в LuaUI-виджете: VAO/VBO, gl.CreateShader, gl.Uniform.",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/22-custom-shader/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/22-custom-shader/LuaRules/main.lua)
    - [`LuaUI/Widgets/shader_overlay.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/22-custom-shader/LuaUI/Widgets/shader_overlay.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/22-custom-shader/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/22-custom-shader/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/22-custom-shader/gamedata/modrules.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/22-custom-shader/modinfo.lua)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/22-custom-shader/pack.sh)
    - [`shaders/overlay.frag.glsl`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/22-custom-shader/shaders/overlay.frag.glsl)
    - [`shaders/overlay.vert.glsl`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/22-custom-shader/shaders/overlay.vert.glsl)

<div class="lesson-nav" markdown>

[← 21-tech-tree — технологическое дерево](21-tech-tree.md){ .md-button }

[Далее: 23-simple-game-ai — простой игровой AI (Lua AI) →](23-simple-game-ai.md){ .md-button .md-button--primary .lesson-next }

</div>
