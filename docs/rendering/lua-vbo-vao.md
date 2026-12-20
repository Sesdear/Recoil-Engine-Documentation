# Lua VBO/VAO и рендер моделей движка

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по [LuaVBO.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBO.cpp), [LuaVBOImpl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp), [LuaVAO.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAO.cpp), [LuaVAOImpl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp), [3DModelVAO.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelVAO.cpp), [VertexData.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/VertexData.hpp), [myGL.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/myGL.h), changelog 2026-09. В рантайме не проверялось (`PARTIAL`).

Страница описывает Lua API для буферов (`VBO`) и вершинных массивов (`VAO`), включая доступ к глобальному VBO моделей движка (`ModelsVBO`), инстанс-данным и multi-draw submission. Это основа для собственных GL4-шейдеров, работающих с геометрией движка.

## Требования и получение объектов

- `gl.GetVBO(bufferType?, freqUpdated?)` возвращает объект `VBO` или `nil`, если тип буфера не поддерживается. `bufferType`: `GL.ARRAY_BUFFER` (default), `GL.ELEMENT_ARRAY_BUFFER`, `GL.UNIFORM_BUFFER` или `GL.SHADER_STORAGE_BUFFER`. В C++ `freqUpdated` по умолчанию `false` (`GL_STATIC_DRAW`), doc-аннотация указывает `true` — задавайте явно, если важна частота обновления.
- `gl.GetVAO()` возвращает объект `VAO` или `nil`, если нет `GL_ARB_vertex_buffer_object`, `GL_ARB_vertex_array_object`, `GL_ARB_instanced_arrays`, `GL_ARB_draw_elements_base_vertex` или `GL_ARB_multi_draw_indirect`.
- Пользовательские объекты привязаны к Lua-handle и удаляются при его выгрузке; явно вызывайте `vbo:Delete()`/`vao:Delete()` при необходимости. Вызовы `gl.*` — только в draw call-in'ах (см. [opengl-api.md](opengl-api.md)).
- Ограничения размеров: `UBO_SAFE_SIZE_BYTES = 16 КБ` (иначе Lua error для `GL.UNIFORM_BUFFER`), общий `BUFFER_SANE_LIMIT_BYTES = 16 МБ`. Максимум 16 вершинных атрибутов (id 0..15) для `GL.ARRAY_BUFFER`.

## `VBO`

### `VBO:Define(elementsCount, attribs)`

Задаёт размер (число элементов) и раскладку; вызывается один раз (повторный вызов — Lua error «VBO definition is immutable»). `attribs`:

- число `N` — эквивалент `N` атрибутов `vec4` (`attr0..attr{N-1}`, тип `GL_FLOAT`, size 4);
- таблица определений: `{ id = <0..15>, name = "<имя>", type = <GL type>, size = <1..4>, normalized = <bool> }`; если `id` не указан, берётся порядковый номер. Для `GL.ARRAY_BUFFER` допустимы `GL_BYTE`, `GL_UNSIGNED_BYTE`, `GL_SHORT`, `GL_UNSIGNED_SHORT`, `GL_INT`, `GL_UNSIGNED_INT`, `GL_FLOAT`. Для `GL.UNIFORM_BUFFER`/`GL.SHADER_STORAGE_BUFFER` — только `GL_FLOAT_VEC4`, `GL_INT_VEC4`, `GL_UNSIGNED_INT_VEC4`, `GL_FLOAT_MAT4` (выравнивание std140-подобное, массивы выравниваются на 16 байт).
- Для `GL.ELEMENT_ARRAY_BUFFER` `attribs` — тип индексов: `GL.UNSIGNED_BYTE` (`primitiveRestartIndex=0xff`), `GL.UNSIGNED_SHORT` (default, `0xffff`) или `GL.UNSIGNED_INT` (`0xffffff`, меньше `2^32-1` из-за ограничений Lua-чисел).
- Поля `ARRAY_BUFFER` упаковываются подряд, выравнивая каждое поле по его размеру; `elemSizeInBytes` = суммарный размер записи. `Define` сразу выделяет GL-буфер и shadow-копию в RAM.

### `VBO:Upload(data, attributeIndex?, elemOffset?, luaStartIndex?, luaFinishIndex?)`

Загружает плоский массив чисел. `attributeIndex = -1` (default) означает, что `data` содержит все атрибуты последовательно (для каждой записи — все атрибуты в порядке id); при указанном `attributeIndex` данные пишутся только в этот атрибут. `elemOffset` — элемент назначения (default 0), `luaStartIndex`/`luaFinishIndex` — срез входной таблицы (default 1/`#data`). Фактически возвращает число записанных байт, несмотря на несколько возвращаемых значений в doc-аннотации. Автоматически конвертирует Lua-числа в целочисленные типы атрибутов (`GL_UNSIGNED_BYTE` и т. п.).

### Остальные методы

| Метод | Назначение |
| --- | --- |
| `VBO:Download(attr?, elemOffset?, elemCount?, forceGPURead?)` | Возвращает таблицу чисел из shadow-RAM (или из GPU через `MapBuffer`, если `forceGPURead=true`); при указанном `attr` — только этот атрибут |
| `VBO:Clear()` | Зануляет содержимое GL-буфера (`glClearBufferData`) |
| `VBO:GetBufferSize()` | Возвращает `elementsCount`, `bufferSizeInBytes`, фактический размер GL-буфера |
| `VBO:GetID()` | Сырой GL buffer ID |
| `VBO:CopyTo(destVBO, copySizeInBytes)` | GPU-копирование в другой VBO (и копия shadow-буфера) |
| `VBO:BindBufferRange(index, elemOffset?, elemCount?, target?)` / `UnbindBufferRange(...)` | Привязка диапазона элементов к binding point (для UBO `index` от 6 до `GL_MAX_UNIFORM_BUFFER_BINDINGS-1`, для SSBO — от 4 до `GL_MAX_SHADER_STORAGE_BUFFER_BINDINGS-1`); offset/count — в элементах, не в байтах; возвращает binding index или -1. `target` по умолчанию определяется типом буфера |
| `VBO:DumpDefinition(...)` | Отладочный вывод раскладки в лог |
| `VBO:Delete()` | Освобождает буфер (если VBO ему принадлежит) и shadow-память |

Подробные подписи — [docs/lua-api/namespaces/vbo.md](../lua-api/namespaces/vbo.md).

### Инстанс-данные для моделей движка

Для VBO с `GL.ARRAY_BUFFER` и атрибутом `type = GL.UNSIGNED_INT, size = 4` доступны функции, заполняющие массив `SInstanceData` (16 байт):

```lua
local vbo = gl.GetVBO(GL.ARRAY_BUFFER, true)
vbo:Define(maxInstances, {
    { id = 0, type = GL.UNSIGNED_INT, size = 4 }, -- SInstanceData: matOffset, uniOffset, info, bposeMatOffset
})
-- attrID = 0; elemOffset по умолчанию 0; возвращают число записанных байт
vbo:InstanceDataFromUnitIDs(unitIDs, 0, elemOffset)
vbo:InstanceDataFromFeatureIDs(featureIDs, 0, elemOffset)
vbo:InstanceDataFromUnitDefIDs(unitDefIDs, 0, teamId, elemOffset)       -- teamId по умолчанию gu->myTeam
vbo:InstanceDataFromFeatureDefIDs(featureDefIDs, 0, teamId, elemOffset)
```

Структура `SInstanceData`:

| Слово u32 | Поле | Смысл |
| ---: | --- | --- |
| 0 | `matOffset` | Смещение в SSBO трансформов движка (`TransformsUploader`, binding 0) |
| 1 | `uniOffset` | Смещение в SSBO `ModelUniformData` (binding 1); для Def'ов не используется (0) |
| 2 | `info` | `uint16 paletteIndex` (младшие 16 бит; реально используются 11 бит `0..2047`, остальные зарезервированы) + `uint16 numPieces` (старшие 16 бит) |
| 3 | `bposeMatOffset` | Смещение bind-pose блока трансформов в SSBO |

`VBO:MatrixDataFromProjectileIDs(projectileIDs, attrID, elemOffset?)` заполняет матрицы 4×4 (64 байта) для снарядов; атрибуты с `attrID` должны образовывать `mat4` (три `vec4` или `GL_FLOAT_MAT4` в UBO/SSBO; для `GL_FLOAT` — 4 атрибута `vec4`). `CanDrawProjectile` на момент вызова определяет, пишется ли матрица или нули.

## `VBO:ModelsVBO()` — геометрия движка для Lua-шейдеров

`VBO:ModelsVBO()` «заимствует» глобальный VBO движка (не владеет им: `vboOwner=false`), автоматически заполняет определения атрибутов и возвращает размер буфера в байтах. Требует `S3DModelVAO::IsValid()` — без GL4 бросает Lua error «No ModelsVBO is available. Probably due to no GL4 support». Для индексного буфера создайте `gl.GetVBO(GL.ELEMENT_ARRAY_BUFFER)` и вызовите `ModelsVBO()` на нём; тип определяется по `defTarget`.

Формат вершинного буфера — `SVertexData`, **80 байт** на вершину (с 2026-09; ранее было 76):

| GL location | Атрибут (`ModelsVBO`) | Тип | Смещение | Размер | Примечание |
| ---: | --- | --- | ---: | ---: | --- |
| 0 | `pos` | `vec3` float | 0 | 12 | позиция вершины |
| 1 | `normal` | `vec3` float | 12 | 12 | нормаль |
| 2 | `sTangent` | `vec3` float | 24 | 12 | тангента; в `ModelVertProgGL4.glsl` названа `T` |
| 3 | `tTangent` | `vec3` float | 36 | 12 | битангента; в `ModelVertProgGL4.glsl` названа `B` |
| 4 | `texCoords` | `vec4` float | 48 | 16 | `xy` = UV0, `zw` = UV1 |
| 5 | `bonesInfo` | `uvec3` (`GL_UNSIGNED_INT`, size 3) | 64 | 12 | `boneIDsLow[4]` (`u8`), `boneWeights[4]`, `boneIDsHigh[4]`; читается как три `uint32` |
| 15 | `color` | `u8vec4` normalized (`GL_UNSIGNED_BYTE`, size 4, normalized) | 76 | 4 | цвет вершины (glTF `COLOR_0`); у S3O/3DO/Assimp — белый (`255,255,255,255`) |
| — | `index` (для `ELEMENT_ARRAY_BUFFER`) | `uint32` | 0 | 4 | индекс; `primitiveRestartIndex = 0xffffff` |

- Атрибут 6 (`instData`: `uvec4`, divisor 1) в глобальном VAO движка зарезервирован под `SInstanceData`; в Lua VAO его можно привязать через `AttachInstanceBuffer` (атрибуты экземпляра получают `vertexAttribDivisor = 1`).
- Атрибуты 7–14 свободны для Lua-атрибутов (например, дополнительных per-instance данных); id 15 занят цветом.
- `idx`-буфер использует `GL_UNSIGNED_INT` и restart index `0xffffff`; индексы моделей ссылаются на глобальные массивы движка, поэтому для отрисовки подмножества (например, юнитов) используйте `VAO:AddUnitsToSubmission`/`Submit` или диапазоны `DrawElements` с `baseVertex`/`baseIndex`.

### Изменения совместимости

- **2026-09:** элемент `VBO:ModelsVBO()` стал **80 байт вместо 76**; Lua-код с захардкоженным stride нужно обновить. В том же релизе добавлен атрибут `color` (location 15) для glTF `COLOR_0`; ранее `bonesInfo` стал `uvec2`/`uvec3` вместо `uint pieceIndex`.
- На GL4-пути движок сам связывает модельные шейдеры с этим VAO и рисует через `glMultiDrawElementsIndirect` (см. [culling-lod-instancing.md](culling-lod-instancing.md)); для кастомного Lua-шейдера привязывайте `ModelsVBO` к своему VAO.

## `VAO`

### Привязка буферов

- `vao:AttachVertexBuffer(vbo)` — атрибуты получают `vertexAttribDivisor 0`.
- `vao:AttachInstanceBuffer(vbo)` — атрибуты получают `vertexAttribDivisor 1`.
- `vao:AttachIndexBuffer(vbo)` — `GL_ELEMENT_ARRAY_BUFFER`; обязателен для `DrawElements`/`Submit` (иначе Lua error «No index buffer is attached»).
- При привязке проверяется дублирование id атрибутов между vertex и instance VBO (Lua error). `VAO` пересоздаёт GL-VAO автоматически при изменении id привязанных VBO; атрибуты с целочисленным типом не-float/non-normalized привязываются через `glVertexAttribIPointer`.

### Отрисовка

| Метод | Поведение |
| --- | --- |
| `vao:DrawArrays(mode, vertexCount?, vertexFirst?, instanceCount?, instanceFirst?)` | `glDrawArrays` или instanced-вариант при `instanceCount > 0` (с `baseInstance`, если он > 0). Если vertex VBO не привязан, `vertexCount` обязателен |
| `vao:DrawElements(mode, indCount?, baseIndex?, instanceCount?, baseVertex?, baseInstance?)` | `glDrawElements` / `BaseVertex` / `Instanced` варианты; включает `GL_PRIMITIVE_RESTART` с restart index из индексного VBO |
| `vao:ClearSubmission()` | Очищает список команд submission и сбрасывает счётчик `baseInstance` |
| `vao:AddUnitsToSubmission(unitID\|unitIDs)` | Добавляет команды отрисовки моделей юнитов (индексный диапазон `model->indxStart/count`), возвращает индекс первой добавленной команды |
| `vao:AddFeaturesToSubmission(...)`, `AddUnitDefsToSubmission(...)`, `AddFeatureDefsToSubmission(...)` | Аналогично для фич и `UnitDef`/`FeatureDef` |
| `vao:RemoveFromSubmission(index)` | Удаляет команду swap-remove'ом, исправляя `baseInstance` у перемещённой команды (с 2026-09 без O(n) пересчёта) |
| `vao:Submit()` | `glMultiDrawElementsIndirect(GL_TRIANGLES, GL_UNSIGNED_INT, ...)` по накопленным командам с `SInstanceData` в instance-буфере; требует индексный буфер и GL4/multi-draw |

- `Add*ToSubmission` используют `SInstanceData` (`matOffset`, `uniOffset`, `info`, `bposeMatOffset`) из глобальных SSBO движка; данные обновляются в начале кадра (`TransformsUploader::Update`, `ModelUniformsUploader`). `AddUnitDefsToSubmission`/`AddFeatureDefsToSubmission` не имеют `uniOffset` (0) и не зависят от экземпляров юнитов/фич.
- `Submit()` не проверяет наличие шейдера/текстур и не выставляет blend/depth; перед вызовом активируйте свой шейдер (`gl.UseShader`), привяжите текстуры и настройте состояния. Списки submission очищаются вручную (`ClearSubmission`), иначе команды накапливаются между кадрами.
- `SInstanceData` передаётся как `instData` (location 6) с divisor 1; в шейдере доступны те же SSBO движка, что и в `ModelVertProgGL4.glsl`: `UniformMatrixBuffer` (binding 0), `UniformParamsBuffer` (binding 1), `TransformBuffer` (SSBO binding 0), `ModelUniformData` (SSBO binding 1, только чтение) — см. [shaders/glsl-ubo.md](../shaders/glsl-ubo.md).

## Пример 1: инстансные квады с движковым UBO

Шаблон ниже повторяет подход официального примера `cont/examples/Widgets/gui_buildsquare_gl4.lua`: UBO-блоки движка подставляются в шейдер через `gl.GetEngineUniformBufferDef(0/1)` уже после строки `#version`.

```lua
local shader, vao, quadVBO, idxVBO, instVBO
local MAX_INSTANCES = 1024

local vsSrc = [[
#version 420
#extension GL_ARB_uniform_buffer_object : require
#extension GL_ARB_shading_language_420pack: require
layout(location = 0) in vec2 a_cornerPos;
layout(location = 1) in vec4 a_instancePos;
//__ENGINEUNIFORMBUFFERDEFS__
out vec4 v_color;
void main() {
    v_color = vec4(1.0, 0.5, 0.0, 0.7);
    vec2 wxz = a_instancePos.xy + a_cornerPos;
    gl_Position = cameraViewProj * vec4(wxz.x, 0.0, wxz.y, 1.0);
}
]]

local fsSrc = [[
#version 420
#extension GL_ARB_uniform_buffer_object : require
#extension GL_ARB_shading_language_420pack: require
//__ENGINEUNIFORMBUFFERDEFS__
in vec4 v_color;
out vec4 fragColor;
void main() { fragColor = v_color; }
]]

function widget:Initialize()
    if not (Platform.glHaveGL4 and gl.CreateShader and gl.GetVAO) then return end
    local uboDefs = gl.GetEngineUniformBufferDef(0) .. "\n" .. gl.GetEngineUniformBufferDef(1)
    local shaderID, programID = gl.CreateShader({
        vertex = vsSrc:gsub("//__ENGINEUNIFORMBUFFERDEFS__", uboDefs),
        fragment = fsSrc:gsub("//__ENGINEUNIFORMBUFFERDEFS__", uboDefs),
    })
    if not shaderID then
        Spring.Echo(gl.GetShaderLog())
        return
    end
    shader = shaderID

    quadVBO = gl.GetVBO(GL.ARRAY_BUFFER, false)
    quadVBO:Define(4, { { id = 0, name = "a_cornerPos", size = 2 } })
    quadVBO:Upload({ 0,0,  1,0,  1,1,  0,1 })

    idxVBO = gl.GetVBO(GL.ELEMENT_ARRAY_BUFFER, false)
    idxVBO:Define(6, GL.UNSIGNED_SHORT)
    idxVBO:Upload({ 0,1,2, 0,2,3 })

    instVBO = gl.GetVBO(GL.ARRAY_BUFFER, true)
    instVBO:Define(MAX_INSTANCES, { { id = 1, name = "a_instancePos", size = 4 } })

    vao = gl.GetVAO()
    if not vao then return end
    vao:AttachVertexBuffer(quadVBO)
    vao:AttachInstanceBuffer(instVBO) -- id 1 не должен пересекаться с vertex VBO
    vao:AttachIndexBuffer(idxVBO)
end

function widget:DrawWorld()
    if not shader or not vao then return end
    -- для примера: один инстанс в (100, 200), реальный код наполняет буфер пачками
    instVBO:Upload({ 100, 200, 0, 0 }, 1, 0)
    gl.UseShader(shader)
    vao:DrawElements(GL.TRIANGLES, 6, 0, 1) -- mode, indexCount, indexOffset, instanceCount
    gl.UseShader(0)
end
```

Примечание: атрибуты vertex- и instance-буферов не должны иметь одинаковые `id` (проверяется при `Attach*Buffer`); если `vertexCount`/`indexCount` не заданы, берётся размер привязанного буфера.

## Пример 2: отрисовка юнитов через `ModelsVBO` и submission

Схема для GL4-шейдера, повторяющего движковый `ModelVertProgGL4.glsl` (полный код вершинного/фрагментного шейдера с распаковкой кватернионов и skinning см. в `cont/base/springcontent/shaders/GLSL/Model*GL4.glsl`):

```lua
local vertVBO, idxVBO, instVBO, vao, shader

function widget:Initialize()
    if not Platform.glHaveGL4 then return end
    vertVBO = gl.GetVBO(GL.ARRAY_BUFFER, false)
    local vertBytes = vertVBO:ModelsVBO() -- вершинный VBO движка, атрибуты 0,1,2,3,4,5,15
    idxVBO = gl.GetVBO(GL.ELEMENT_ARRAY_BUFFER, false)
    local idxBytes = idxVBO:ModelsVBO()    -- индексный VBO движка (uint32)

    instVBO = gl.GetVBO(GL.ARRAY_BUFFER, true)
    instVBO:Define(4096, {
        { id = 6, name = "instData", type = GL.UNSIGNED_INT, size = 4 }, -- location 6
    })

    vao = gl.GetVAO()
    vao:AttachVertexBuffer(vertVBO)
    vao:AttachIndexBuffer(idxVBO)
    vao:AttachInstanceBuffer(instVBO)

    -- shader должен читать layout(location=0..6) как ModelVertProgGL4.glsl
    -- и UBO/SSBO из gl.GetEngineUniformBufferDef / gl.GetEngineModelUniformDataDef
end

function widget:DrawWorld()
    if not (Platform.glHaveGL4 and vao) then return end
    local selected = Spring.GetSelectedUnits()
    if #selected == 0 then return end

    -- 1-й аргумент: таблица ID, attrID=6, elemOffset=0
    instVBO:InstanceDataFromUnitIDs(selected, 6, 0) -- заполняет instance-буфер, начиная с элемента 0
    vao:ClearSubmission()
    vao:AddUnitsToSubmission(selected) -- команды с SInstanceData (matOffset/uniOffset/...)

    gl.UseShader(shader)
    vao:Submit()
    gl.UseShader(0)
end
```

> Последовательность `InstanceDataFromUnitIDs` → `ClearSubmission` → `AddUnitsToSubmission` → `Submit` соответствует `LuaVBOImpl`/`LuaVAOImpl`. Учтите, что `Submit` использует `SInstanceData` и глобальные SSBO/UBO движка, поэтому ваш шейдер должен использовать их с теми же binding'ами и форматами (см. [shaders/glsl-ubo.md](../shaders/glsl-ubo.md)); без этого визуальный результат не гарантируется (`UNVERIFIED` в рантайме).

## Типичные ошибки

| Проблема | Причина/решение |
| --- | --- |
| `No ModelsVBO is available` | нет GL4 (`Platform.glHaveGL4 == false`) или `ForceDisableGL4=1` |
| `VBO definition is immutable` | повторный вызов `Define`; создайте новый VBO |
| `No index buffer is attached` | вызовите `vao:AttachIndexBuffer(idxVBO)` до `DrawElements`/`Submit` |
| `Instance VBO attribute N must have a type of GL_UNSIGNED_INT` / `size of 4` | `InstanceDataFrom*` требует атрибут `GL_UNSIGNED_INT`, size 4 |
| Смещение/размеры «поехали» после 2026-09 | старый stride 76 вместо 80; используйте `ModelsVBO` без ручного шага |
| `UBO` больше 16 КБ | используйте SSBO или несколько UBO/диапазонов |
| `VAO:Submit` не рисует | не активирован шейдер; не привязаны vertex/index/instance VBO; пустой submission; нет `Platform.glHaveGL4`; неверные смещения/атрибуты шейдера |
| `VBO:Download` возвращает старые данные после compute | shadow-копия не обновляется GPU-шейдером — использовать `forceGPURead=true` |
| `BindBufferRange` вернул -1 | индекс binding вне разрешённого диапазона (UBO [6..max), SSBO [4..max)) — выбрать допустимый индекс (например, 7) |

## Связанные разделы

- [OpenGL API](opengl-api.md)
- [Culling, LOD, instancing](culling-lod-instancing.md)
- [Шейдеры](../shaders/index.md)
- [GLSL UBO/SSBO](../shaders/glsl-ubo.md)
- [Сгенерированный справочник VBO](../lua-api/namespaces/vbo.md), [VAO](../lua-api/namespaces/vao.md)
- [Проект 22: пользовательский шейдер](../projects/22-custom-shader.md)

## Следующий шаг

Изучите UBO/SSBO движка для своих шейдеров: [GLSL: UBO, SSBO и встроенные униформы движка](../shaders/glsl-ubo.md).

??? note "Внутреннее устройство движка (C++)"
    - `LuaVBOImpl`/`LuaVAOImpl` (`rts/Lua/`): `Define`/`Upload`/`Download`, выравнивание атрибутов, `BUFFER_SANE_LIMIT_BYTES`, `UBO_SAFE_SIZE_BYTES`, `uboMinIndex`/`ssboMinIndex`.
    - `LuaVBOImpl.cpp:352-361, 533-578` — `Define` и shadow-копия; `#L600-655, 1150-1175` — `Upload`; `#L1176-1191` — `ModelsVBO`; `#L938-1008` — `MatrixDataFromProjectileIDs`.
    - `LuaVAOImpl.cpp:59-63, 80-95, 249-300` — проверка расширений и привязка буферов.
    - `3DModelVAO.cpp`, `VertexData.hpp:14-63`, `myGL.h:147-160` — формат `SVertexData` (80 байт) и `SInstanceData`.
    - `LuaVBO.cpp:129-159` — `GetVBO` (`VBO::IsSupported(GL_UNIFORM_BUFFER)`/`GL_SHADER_STORAGE_BUFFER`); `LuaVAO.cpp:85-101` — `GetVAO`. Раскладка буферов считается в `GetTypePtr`.

??? info "Источники и проверка достоверности"
    - [LuaVBOImpl.h:157-158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.h#L157-L158), [LuaVBOImpl.cpp:1527-1537](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1527-L1537), [LuaVBOImpl.cpp:164-261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L164-L261)
    - [VertexData.hpp:14-63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/VertexData.hpp#L14-L63), [myGL.h:147-160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/myGL.h#L147-L160)
    - [changelog-2026-09](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L13), [changelog-2026-09:103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L103), [changelog-2026-09:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L125), [changelog-105-1775:15-27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-105-1775.markdown#L15-L27)
    - Статус `VERIFIED_SOURCE`; примеры не запускались в рантайме (`PARTIAL`).

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Lua/LuaVAO.cpp#L85-L101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAO.cpp#L85-L101)
      - [rts/Lua/LuaVAOImpl.cpp#L249-L300](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L249-L300)
      - [rts/Lua/LuaVAOImpl.cpp#L59-L63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L59-L63)
      - [rts/Lua/LuaVBO.cpp#L129-L159](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBO.cpp#L129-L159)
      - [rts/Lua/LuaVBOImpl.cpp#L1176-L1191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L1176-L1191)
      - [rts/Lua/LuaVBOImpl.cpp#L533-L578](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L533-L578)
      - [rts/Lua/LuaVBOImpl.cpp#L600-L655](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L600-L655)
      - [rts/Lua/LuaVBOImpl.cpp#L938-L1008](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L938-L1008)
      - [rts/Lua/LuaVBOImpl.h#L153-L154](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.h#L153-L154)
