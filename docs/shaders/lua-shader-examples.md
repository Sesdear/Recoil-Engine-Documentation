# Примеры Lua-шейдеров

??? info "Источники и проверка достоверности"

    **Статус:** примеры составлены по исходникам `2026.11.11` и официальным примерам движка (`gui_buildsquare_gl4.lua`, `gui_xray_shader.lua`, `making-shaders.md`); **в рантайме движка не запускались** (`PARTIAL`/`UNVERIFIED` для визуального результата). Проверяйте `gl.GetShaderLog()` и `Platform.glHaveGL4` в своей среде.

На странице — три рабочих шаблона Lua-шейдеров: legacy-совместимый экранный эффект, GL4-шейдер с UBO/SSBO/ModelsVBO и compute-шейдер с SSBO. Поддерживаемый учебный пример с VFS-загрузкой GLSL и переключением по клавише — в проекте [22-custom-shader](../projects/22-custom-shader.md).

## Общие требования

- `gl.CreateShader`/`gl.UseShader`/`gl.Uniform*` требуют draw call-in'а (`DrawScreen`, `DrawScreenEffects`, `DrawWorld`); вне draw-контекста используйте `gl.ActiveShader`.
- Для GL4-примеров проверяйте `Platform.glHaveGL4` и наличие нужных расширений; в headless `gl.*` отсутствует.
- Возврат `gl.CreateShader`: `shaderID` (внутренний индекс) и вторым значением сырой GL program ID; везде передавайте первый.
- Лог ошибок: `gl.GetShaderLog()` (очищается при каждом `gl.CreateShader`).

## Пример 1. Минимальный шейдер: оттенок экрана через `DrawScreenEffects`

Показывает компиляцию с проверкой ошибок, `uniformFloat` при создании, обновление униформы через `gl.Uniform` и восстановление состояния GL. Использует compatibility-профиль (контекст по умолчанию 3.0) и `gl.BeginEnd`; для core-контекста замените отрисовку на VAO/VBO (см. [../rendering/lua-vbo-vao.md](../rendering/lua-vbo-vao.md)).

```lua
local shader
local uniformLoc

local function createShader(vertexSrc, fragmentSrc, params)
    local id, glID = gl.CreateShader({
        vertex = vertexSrc,
        fragment = fragmentSrc,
        uniformFloat = params and params.uniformFloat,
        uniformInt = params and params.uniformInt,
    })
    if not id then
        Spring.Echo("Shader compile/link failed:\n" .. (gl.GetShaderLog() or ""))
        Spring.Echo("Подсказка: при пустом логе проверьте совпадение in/out между стадиями.")
        return nil
    end
    return id
end

function widget:Initialize()
    if not gl.CreateShader then return end
    shader = createShader([[
        #version 130
        varying vec2 vUV;
        void main() {
            vUV = (gl_Vertex.xy + 1.0) * 0.5;
            gl_Position = vec4(gl_Vertex.xyz, 1.0);
        }
    ]], [[
        #version 130
        uniform vec4 tint;
        varying vec2 vUV;
        void main() {
            float edge = smoothstep(0.35, 0.5, distance(vUV, vec2(0.5)));
            gl_FragColor = vec4(tint.rgb, tint.a * edge);
        }
    ]], {
        uniformFloat = { tint = { 1.0, 0.2, 0.0, 0.5 } },
    })
    if shader then
        uniformLoc = gl.GetUniformLocation(shader, "tint")
    end
end

function widget:DrawScreenEffects()
    if not shader then return end
    gl.UseShader(shader)
    gl.Uniform(uniformLoc, 1.0, 0.5, 0.0, 0.35)
    gl.DepthTest(false)
    gl.Blending(GL.SRC_ALPHA, GL.ONE_MINUS_SRC_ALPHA)
    gl.BeginEnd(GL.TRIANGLES, function()
        gl.Vertex(-1, -1, 0)
        gl.Vertex( 3, -1, 0)
        gl.Vertex(-1,  3, 0)
    end)
    gl.Blending(false)
    gl.DepthTest(true)
    gl.UseShader(0)
end

function widget:Shutdown()
    if shader then gl.DeleteShader(shader) end
end
```

Примечания:

- `gl.UseShader`/`gl.Uniform` требуют draw call-in'а; вне его оборачивайте обновление униформы в `gl.ActiveShader(shader, function() gl.Uniform(...) end)`.
- `gl.CreateShader` в 2026.11.11 возвращает `id, glProgramID`; используйте первый (`shader`). `gl.GetShaderLog()` очищается при каждом вызове `gl.CreateShader`.
- В `#version 130` compatibility-профиля доступны `gl_Vertex`/`gl_FragColor`; если вы пишете `#version 430 core`, используйте `in/out`, VAO/VBO и не передавайте `definitions` вместе с `#version` в строке исходника (см. [index.md](index.md)).

## Пример 2. GL4-шейдер для подсветки выбранных юнитов (UBO + SSBO + ModelsVBO)

Показывает связку движковых ресурсов: `VBO:ModelsVBO()`, `VBO:InstanceDataFromUnitIDs`, `gl.GetEngineUniformBufferDef(0/1)`, UBO/SSBO движка, `VAO:AddUnitsToSubmission`/`Submit` и `gl.SetUnitBufferUniforms`. Упрощение: обрабатывается основная кость `bID0` (S3O/3DO/статические модели), полный skinning с весами — в `ModelVertProgGL4.glsl`. Требует `Platform.glHaveGL4`.

```lua
local shader, vao, vertVBO, idxVBO, instVBO
local MAX_UNITS = 2048

local vsBody = [[
layout(location = 0) in vec3 pos;
layout(location = 5) in uvec3 bonesInfo; // x: boneIDsLow, y: boneWeights, z: boneIDsHigh
layout(location = 6) in uvec4 instData;  // x:matOffset, y:uniOffset, z:palette/numPieces, w:bposeMatOffset

//__ENGINE_UBO__

struct Transform { vec4 quat; vec4 trSc; };
layout(std140, binding = 0) readonly buffer TransformBuffer {
    Transform transforms[];
};

vec3 RotateByQuaternion(vec4 q, vec3 v) {
    return 2.0 * dot(q.xyz, v) * q.xyz + (q.w * q.w - dot(q.xyz, q.xyz)) * v + 2.0 * q.w * cross(q.xyz, v);
}
vec4 ApplyTransform(Transform tra, vec4 v) {
    return vec4(RotateByQuaternion(tra.quat, v.xyz * tra.trSc.w) + tra.trSc.xyz * v.w, v.w);
}
Transform LerpTra(Transform a, Transform b, float t) {
    // SLERP для кватернионов здесь опущен: используем нормализованный lerp (для подсветки приемлемо)
    vec4 q = normalize(mix(a.quat, b.quat, t));
    return Transform(q, mix(a.trSc, b.trSc, t));
}
uint UnpackByte(uint packedValue, uint byteNum) {
    return (packedValue >> (8u * byteNum)) & 0xFFu;
}

flat out uint vUniOffset;

void main() {
    uint bID0 = UnpackByte(bonesInfo.x, 0u) + (UnpackByte(bonesInfo.z, 0u) << 8u);

    // Анимация piece (prev/curr) + мировой трансформ (prev/curr)
    Transform pieceTx = LerpTra(
        transforms[instData.x + 2u * (1u + bID0) + 0u],
        transforms[instData.x + 2u * (1u + bID0) + 1u],
        timeInfo.w
    );
    vec4 modelPos = ApplyTransform(pieceTx, vec4(pos, 1.0));

    Transform worldTx = LerpTra(
        transforms[instData.x + 0u],
        transforms[instData.x + 1u],
        timeInfo.w
    );
    vec4 worldPos = ApplyTransform(worldTx, modelPos);

    vUniOffset = instData.y;
    gl_Position = cameraViewProj * worldPos;
}
]]

local fsBody = [[
struct ModelUniformData {
    uint composite1; uint composite2; uint unused4; uint unused5;
    float maxHealth; float health; float unused6; float unused7;
    vec4 drawPos; vec4 speed; vec4 userDefined[4];
};
layout(std140, binding = 1) readonly buffer ModelUniformDataArray {
    ModelUniformData data[];
};

flat in uint vUniOffset;
out vec4 fragColor;

void main() {
    vec4 c = data[vUniOffset].userDefined[0];
    fragColor = (c.a > 0.0) ? c : vec4(1.0, 0.85, 0.2, 0.45);
}
]]

local function getUniformDefs()
    if not Platform.glHaveGL4 then return nil end
    return gl.GetEngineUniformBufferDef(0) .. "\n" .. gl.GetEngineUniformBufferDef(1)
end

function widget:Initialize()
    if not Platform.glHaveGL4 then return end
    local uboDefs = getUniformDefs()
    if not uboDefs then return end

    local vs = vsBody:gsub("//__ENGINE_UBO__", function() return uboDefs end)
    -- #version первой строкой в каждом исходнике; definitions не передаём
    local shaderID, glProgramID = gl.CreateShader({
        vertex = "#version 430 core\n" .. vs,
        fragment = "#version 430 core\n" .. fsBody,
    })
    if not shaderID then
        Spring.Echo("Model highlight shader failed:\n" .. (gl.GetShaderLog() or ""))
        return
    end
    shader = shaderID

    vertVBO = gl.GetVBO(GL.ARRAY_BUFFER, false)
    vertVBO:ModelsVBO()
    idxVBO = gl.GetVBO(GL.ELEMENT_ARRAY_BUFFER, false)
    idxVBO:ModelsVBO()

    instVBO = gl.GetVBO(GL.ARRAY_BUFFER, true)
    instVBO:Define(MAX_UNITS, {
        { id = 6, name = "instData", type = GL.UNSIGNED_INT, size = 4 },
    })

    vao = gl.GetVAO()
    if not vao then return end
    vao:AttachVertexBuffer(vertVBO)
    vao:AttachIndexBuffer(idxVBO)
    vao:AttachInstanceBuffer(instVBO)
end

function widget:DrawWorld()
    if not (Platform.glHaveGL4 and vao and shader) then return end
    local selected = Spring.GetSelectedUnits()
    local n = math.min(#selected, MAX_UNITS)
    if n == 0 then return end
    local ids = {}
    for i = 1, n do
        local id = selected[i]
        ids[i] = id
        -- userDefined[0] = vec4(r,g,b,a); можно задать свой цвет по состоянию юнита
        gl.SetUnitBufferUniforms(id, { 1.0, 0.6, 0.1, 0.5 }, 0)
    end

    instVBO:InstanceDataFromUnitIDs(ids, 6, 0)
    vao:ClearSubmission()
    vao:AddUnitsToSubmission(ids)

    gl.UseShader(shader)
    gl.DepthTest(GL.LEQUAL)
    gl.Blending(GL.SRC_ALPHA, GL.ONE_MINUS_SRC_ALPHA)
    gl.Culling(false)
    vao:Submit()
    gl.Culling(true)
    gl.Blending(false)
    gl.DepthTest(true)
    gl.UseShader(0)
end

function widget:Shutdown()
    if shader then gl.DeleteShader(shader) end
    if vao then vao:Delete() end
    if instVBO then instVBO:Delete() end
    if idxVBO then idxVBO:Delete() end
    if vertVBO then vertVBO:Delete() end
end
```

Примечания и ограничения:

- `ModelsVBO()` доступен только при GL4; без `Platform.glHaveGL4` вернёт ошибку Lua. Проверяйте также, что `gl.GetEngineUniformBufferDef` существует.
- `gl.CreateShader` не переносит `#version`; здесь `#version 430 core` добавляется первой строкой, а UBO-блоки подставляются через `gsub` **после** неё. Не добавляйте `definitions = "#define ..."` одновременно с `#version` в исходнике — `#define` окажется раньше `#version`.
- `AddUnitsToSubmission` + `Submit` требуют привязанного индексного VBO (`idxVBO:ModelsVBO()`), а `instVBO` должен иметь атрибут `type = GL.UNSIGNED_INT, size = 4` (location 6). `Submit` не включает blending/depth — состояния выставлены в `DrawWorld`.
- Для glTF со skinning (несколько весов) этот упрощённый шейдер не подходит — используйте полную логику `ModelVertProgGL4.glsl` (SLERP + веса + `bonesInfo`).
- Цвет по умолчанию: если `userDefined[0].a == 0`, фрагмент использует жёлтый; это позволяет не настраивать uniform для каждого юнита.
- `gl.SetUnitBufferUniforms` пишет в CPU-хранилище `ModelUniformsUploader`, выгрузка в SSBO происходит в `CGame::UpdateUnsynced` до `Draw`; если менять цвет в `DrawWorld`, он применится со следующего кадра (для мгновенного изменения в том же кадре задавайте значения в `Update`/`GameFrame`).
- `timeInfo.w` — интерполяция кадра; `cameraViewProj` — из UBO движка (binding 0).
- Если `VAO:Submit` ничего не рисует: проверьте `Platform.glHaveGL4`, наличие `GL_ARB_multi_draw_indirect`, что `AddUnitsToSubmission` вернул команды (непустой список ID), и что модель юнита загружена/имеет `indxCount > 0`.

## Пример 3. Compute-шейдер + SSBO (только GL 4.3+)

Не проверялся в рантайме; демонстрирует `compute` в `gl.CreateShader`, `VBO` с `GL.SHADER_STORAGE_BUFFER`, `BindBufferRange`, `gl.DispatchCompute`, `gl.MemoryBarrier` и чтение результата через `VBO:Download(..., forceGPURead=true)`. Требуется поддержка compute shader и `GL_SHADER_STORAGE_BUFFER` (на практике GL4/4.3+).

```lua
local shader, ssbo
local COUNT = 16

local function init()
    if not gl.CreateShader or not gl.GetVBO then return false end

    local id = gl.CreateShader({
        compute = [[
            #version 430 core
            layout(std430, binding = 7) buffer Data {
                vec4 values[];
            };
            void main() {
                uint i = gl_GlobalInvocationID.x;
                if (i < 16u) values[i] += vec4(1.0, 0.0, 0.0, 0.0);
            }
        ]],
    })
    if not id then
        Spring.Echo("Compute shader failed:\n" .. (gl.GetShaderLog() or ""))
        return false
    end
    shader = id

    ssbo = gl.GetVBO(GL.SHADER_STORAGE_BUFFER, false)
    if not ssbo then return false end
    ssbo:Define(COUNT, {
        { id = 0, type = GL.FLOAT_VEC4, size = 1 },
    })
    local data = {}
    for i = 1, COUNT do
        data[#data + 1] = i
        data[#data + 1] = 0
        data[#data + 1] = 0
        data[#data + 1] = 1
    end
    ssbo:Upload(data)
    return true
end

function widget:Initialize()
    ready = init()
end

function widget:DrawWorld()
    if not ready then return end
    -- binding index для SSBO должен быть в [4, GL_MAX_SHADER_STORAGE_BUFFER_BINDINGS); берём 7
    if ssbo:BindBufferRange(7) < 0 then return end
    gl.UseShader(shader)
    gl.DispatchCompute(1, 1, 1, GL.SHADER_STORAGE_BARRIER_BIT)
    gl.UseShader(0)
    local out = ssbo:Download(0, 0, COUNT, true)
    -- out — плоский массив чисел: COUNT * 4 float; первая компонента каждого vec4 увеличилась на 1
end
```

Примечания:

- `Define` для `GL.SHADER_STORAGE_BUFFER` допускает только `GL_FLOAT_VEC4`/`GL_INT_VEC4`/`GL_UNSIGNED_INT_VEC4`/`GL_FLOAT_MAT4`; раскладка считается как std140 (массивы vec4 выравниваются на 16 байт — совпадает со std430 для vec4).
- `gl.DispatchCompute` проверяет `GL_MAX_COMPUTE_WORK_GROUP_COUNT`; `barriers` — битовая маска для `glMemoryBarrier`; `VBO:Download(..., forceGPURead=true)` читает из GPU, т. к. обычный `Download` возвращает shadow-копию на CPU (она не обновляется compute-шейдером).
- Не используйте binding 0/1, занятые движковыми Transform/ModelUniformData SSBO, если ваш шейдер работает с моделями движка.

## Проверка и отладка

- Всегда проверяйте результат `gl.CreateShader` и печатайте `gl.GetShaderLog()`.
- Проверяйте `Platform.glHaveGL4`, `Platform.glslVersionNum`, наличие `gl.GetVBO`/`gl.GetVAO`.
- Для примера 2 проверьте, что `gl.SetUnitBufferUniforms` возвращает >0 и что в `DrawWorld` выбранные юниты не пусты.
- Учебный проект [22-custom-shader](../projects/22-custom-shader.md) проверен в headless на загрузку каркаса; визуальный рендер не проверялся (`PARTIAL`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| Шейдер `nil` | Ошибка компиляции/линковки; пустой лог — несовпадение `in/out` | Вывести `gl.GetShaderLog()`; сверить varyings и `#version` |
| Ошибка `#version` при `definitions` | `#version` должна быть первой строкой; `definitions` не смешивать | Использовать `gsub` после `#version` |
| `ModelsVBO()` ошибка | Нет GL4 или `ForceDisableGL4=1` | Проверить `Platform.glHaveGL4` |
| Ничего не рисуется в `DrawWorld` | Не активирован шейдер, пустой submission, нет индексного VBO, неверные состояния blend/depth | Проверить порядок вызовов и `Submit` |
| `gl.SetUnitBufferUniforms` возвращает 0 | Пустой массив/offset >= 16/объект не в Uploader | Исправить данные и объект |
| Цвет меняется с задержкой в кадр | Запись в CPU-хранилище в `DrawWorld` | Задавать в `Update`/`GameFrame` |
| Compute ничего не меняет | `Download` без `forceGPURead=true` или неверный binding/барьер | Использовать `forceGPURead=true`, проверить binding 4..max и барьер |
| В примере 1 шейдер не компилируется на core-контексте | Используются `gl_Vertex`/`gl_FragColor`/`gl_BeginEnd` | Использовать VAO/VBO и `#version 430 core` (см. проект 22) |

## Связанные разделы

- [Шейдеры: архитектура и загрузчик](index.md)
- [GLSL UBO/SSBO](glsl-ubo.md)
- [OpenGL API](../rendering/opengl-api.md)
- [Lua VBO/VAO](../rendering/lua-vbo-vao.md)
- [Проект 22: пользовательский шейдер](../projects/22-custom-shader.md)

## Следующий шаг

Вернитесь к архитектуре и рекомендациям: [Шейдеры Recoil Engine](index.md) или изучите [OpenGL API](../rendering/opengl-api.md).

??? info "Источники и проверка достоверности"
    - [LuaShaders.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaShaders.cpp), [LuaVBO.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBO.cpp), [LuaVAO.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAO.cpp), [LuaOpenGL.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp)
    - [ModelVertProgGL4.glsl](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelVertProgGL4.glsl), [ModelsMemStorageDefs.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelsMemStorageDefs.h)
    - Официальные примеры: `cont/examples/Widgets/gui_buildsquare_gl4.lua`, `gui_xray_shader.lua`; руководство `doc/site/content/docs/guides/rendering/making-shaders.md`.
    - Учебный проект [22-custom-shader](../projects/22-custom-shader.md) и `reports/runtime/examples/22-custom-shader.log`.
    - Статус: `VERIFIED_SOURCE` по API, примеры `PARTIAL`/`UNVERIFIED` в рантайме.
