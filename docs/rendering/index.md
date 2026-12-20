# Рендеринг: архитектура

Рендер отвечает за то, что видно на экране. Если матч идёт, но один объект не рисуется, сначала проверьте модель, текстуры и виджет отдельно. Измеряйте графику отдельно от скорости самой симуляции.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по исходникам `2026.11.11`; в рантайме движка не проверялось (`PARTIAL`).

Эта страница даёт обзор графического конвейера Recoil с двух точек зрения: пользователя (Lua-виджеты, draw call-in'ы, OpenGL API) и разработчика движка (модули, контекст, порядок кадра). Здесь же — практический пример отрисовки и ссылки на остальные материалы раздела.

## Что это такое

**Рендеринг** — превращение игрового состояния (карта, юниты, частицы, интерфейс) в изображение на экране через OpenGL. Движок за кадр проходит фиксированную последовательность фаз:

1. обновляет данные кадра и загружает матрицы/параметры в GPU;
2. строит вспомогательные текстуры (тени, отражения, небо, затенение карты);
3. рисует мир: непрозрачные объекты, прозрачные объекты, воду, частицы;
4. рисует экранные эффекты и интерфейс.

Lua-код не управляет этим циклом напрямую, а **встраивается** в него через draw call-in'ы (`DrawGenesis`, `DrawWorld`, `DrawScreenEffects`, `DrawScreen`, `DrawScreenPost` и др.).

## Зачем это нужно

- **Моддеру/UI-разработчику**: нарисовать HUD, миникарту, подсветку, экранный эффект (виньетку, тонирование) или собственные 3D-объекты в нужный момент кадра, не ломая движковую отрисовку.
- **Разработчику движка**: понять, где добавлять новый проход (например, deferred GBuffer или postprocess), какие ресурсы (FBO, VBO, шейдеры) используются и почему порядок фаз важен.
- **Для отладки**: знать, почему `gl.*` нельзя вызывать в `Initialize` и почему после Lua-отрисовки пропал интерфейс.

Практический пример: виджет `shader_overlay.lua` из проекта [22-custom-shader](../projects/22-custom-shader.md) рисует полупрозрачный экранный эффект в `DrawScreen` через собственный GLSL-шейдер и VAO/VBO.

## Как это работает

```mermaid
flowchart TD
    A["UpdateUnsynced: UpdateWorldDrawer, TransformsUploader, UniformConstants::Update"] --> B["SetDrawMode(gameNormalDraw), UniformConstants::Bind"]
    B --> C["DrawGenesis callin"]
    C --> D["GenerateIBLTextures: shadows, reflection/specular cubemap, sky/shading textures"]
    D --> E["sceneTarget.BeginFrame()"]
    E --> F["worldDrawer.Draw(): Opaque → Alpha → DrawWorld → Misc → BelowWaterOverlay"]
    F --> G["ResetMVPMatrices, sceneTarget.Present(after-world)"]
    G --> H["Screen icons / DrawScreenEffects"]
    H --> I["sceneTarget.Present(after-screen-effects)"]
    I --> J["HUD / RmlUi / DrawScreenPost / cursor"]
```

- **Draw call-in'ы** вызываются движком в строго определённых местах; список и назначение — в таблице ниже.
- **GL-состояние** глобально на кадр: Lua-код обязан восстанавливать шейдер, FBO, blend/depth/cull и привязки текстур.
- **GL4-путь** (модели через `ModelsVBO`, UBO/SSBO, multi-draw) доступен, только если `Platform.glHaveGL4 == true`; иначе используется legacy GLSL-путь.
- **HDR Scene Target** (`SceneTarget=hdr`) подменяет default FBO на время мира и выполняет display pass (tone mapping); по умолчанию `direct` — рисование сразу в окно.

## Практическая реализация

### Пользователю: куда вставлять свою отрисовку

| Задача | Call-in | Где выполняется |
| --- | --- | --- |
| Обновить текстуры/шейдеры перед кадром | `DrawGenesis` | До мира; **не** рисовать здесь мир (нет world-камеры/буферов) |
| Нарисовать 3D-объект в мире | `DrawWorldPreUnit` / `DrawWorld` | До/после моделей и частиц |
| Добавить объект в проход теней | `DrawWorldShadow` | В shadow map |
| Дорисовать в отражение/преломление воды | `DrawWorldReflection` / `DrawWorldRefraction` | В проходы воды |
| Нарисовать под декалями | `DrawPreDecals` | До `groundDecals->Draw()` |
| Свои частицы | `DrawWorldPreParticles` | Перед particle pass |
| Экранный эффект поверх мира | `DrawScreenEffects` | После мира, до HUD |
| HUD/UI | `DrawScreen` | В input-receiver слое LuaUI |
| Финальный оверлей поверх HUD | `DrawScreenPost` | После HUD/RmlUi/cursor |
| Свой display pass HDR | `DrawSceneDisplay` | Только при `SceneTarget=hdr`; вернуть `true` |
| Кастомная миникарта | `DrawInMiniMap` / `DrawInMiniMapBackground` | При рендере миникарты |
| Экран загрузки | `DrawLoadScreen` | Intro |

### Пошаговый пример: экранный эффект в `DrawScreen`

1. Создайте/скопируйте проект [22-custom-shader](../projects/22-custom-shader.md) (виджет `LuaUI/Widgets/shader_overlay.lua` и `shaders/overlay.*.glsl`).
2. В `Initialize` загрузите GLSL через `VFS.LoadFile`, создайте шейдер `gl.CreateShader`, VBO и VAO.
3. В `DrawScreen` активируйте шейдер (`gl.UseShader`), обновите uniforms, выставите `gl.DepthTest(false)` и `gl.Blending(...)`, нарисуйте геометрию (`vao:DrawArrays`), затем верните состояние (`gl.UseShader(0)`, `gl.Blending(false)`).
4. Проверка: запустите игру с графическим клиентом, в `infolog.txt` должно быть `[shader-overlay] initialized: GLSL overlay ready (F9 toggles)`, `F9` включает/выключает эффект. В headless-режиме `gl.*` недоступен — виджет отключится с сообщением в логе.

### Разработчику: где смотреть и что менять

- Контекст и возможности GL — `CGlobalRendering` (`rts/Rendering/GlobalRendering.cpp`), конфиг `GLContextMajorVersion`/`GLContextMinorVersion`/`ForceDisableGL4`.
- Порядок фаз — `CGame::Draw` (`rts/Game/Game.cpp`) и `CWorldDrawer::Draw` (`rts/Rendering/WorldDrawer.cpp`).
- Новый проход мира обычно добавляется в `CWorldDrawer`/`CSceneTarget`/`CShadowHandler`, а хук для Lua — в список call-in'ов (`Game.cpp`/`EventHandler`).
- Проверка поддержки — `Platform.glHaveGL4`, `Platform.glslVersionNum`, `gl.HasExtension(...)`.

## Пример кода

Минимальный виджет, который рисует цветной полноэкранный треугольник в `DrawScreenEffects` (полный вариант с VBO/VAO и GLSL — в [22-custom-shader](../projects/22-custom-shader.md) и [lua-shader-examples.md](../shaders/lua-shader-examples.md)).

### Часть 1. Создание шейдера

```lua
local shader

function widget:Initialize()
    if not gl.CreateShader then
        return -- headless или LuaShaders=false
    end
    shader = gl.CreateShader({
        vertex = [[
            #version 130
            void main() { gl_Position = vec4(gl_Vertex.xy, 0.0, 1.0); }
        ]],
        fragment = [[
            #version 130
            void main() { gl_FragColor = vec4(0.1, 0.4, 0.8, 0.35); }
        ]],
    })
    if not shader then
        Spring.Echo("shader error:\n" .. (gl.GetShaderLog() or ""))
    end
end
```

Шейдер компилируется один раз; `gl.CreateShader` возвращает внутренний индекс (сырой GL ID — вторым значением).

### Часть 2. Отрисовка в `DrawScreenEffects`

```lua
function widget:DrawScreenEffects()
    if not shader then return end
    gl.UseShader(shader)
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

В modern core-контексте замените `gl.BeginEnd` и встроенный `gl_Vertex` на VAO/VBO (см. [lua-vbo-vao.md](lua-vbo-vao.md)); в примере 22 используется именно VAO/VBO с `#version 420`.

## Описание параметров

### Ключевые call-in'ы

| Call-in | Где вызывается | Назначение |
| --- | --- | --- |
| `DrawGenesis` | `CGame::Draw` до мира | обновление текстур/шейдеров/состояний; сюда не стоит рисовать мир (нет world-камеры/буферов) |
| `DrawWorldShadow` | внутри shadow pass до отрисовки теней | Lua-отрисовка в shadow map |
| `DrawShadowPassTransparent` | после полупрозрачных теней | завершение shadow pass |
| `DrawWorldReflection` / `DrawWorldRefraction` | `IWater::DrawReflections`/`DrawRefractions` | дополнительная отрисовка в проходы воды |
| `DrawPreDecals` | перед `groundDecals->Draw()` | рисование под декалями |
| `DrawWorldPreUnit` | после sky/selected units, перед моделями | кастомная отрисовка до юнитов |
| `DrawWorld` | после opaque и alpha объектов в `WorldDrawer::Draw` | произвольная world-отрисовка |
| `DrawWorldPreParticles` | `ProjectileDrawer::Draw*` перед particle pass (параметры: above/below/reflection/refraction) | Lua-частицы |
| `DrawUnitsPostDeferred` / `DrawFeaturesPostDeferred` | после заполнения GBuffer (если deferred включён) | shading deferred-буфера |
| `DrawGroundPreDeferred`, `DrawGroundDeferred`, `DrawGroundPostDeferred`, `DrawGroundPreForward`, `DrawGroundPostForward` | SMF ground drawer (если включены соответствующие config/условия) | кастомный map rendering |
| `DrawMaterial(uuid, drawMode)` | `LuaObjectDrawer::DrawMaterialBin` при `uuid >= 0` | кастомная отрисовка material bin (вернуть true — пропустить стандартную) |
| `DrawUnit`, `DrawFeature`, `DrawProjectile` | при `luaDraw`/`Set*LuaDraw` или соответствующих хуках | кастомная отрисовка объекта (вернуть true — подавить стандартную) |
| `DrawScreenEffects` | после мира, до HUD | screen-space эффекты (FBO/шейдеры) |
| `DrawScreen` | в input receivers (LuaUI input layer) | UI-отрисовка; доступно также LuaMenu |
| `DrawScreenPost` | после HUD/RmlUi/cursor | финальные оверлеи |
| `DrawSceneDisplay` | в `CSceneTarget::Present`, если `SceneTarget=hdr` | заменить встроенный display pass (tone mapping) своим; вернуть true |
| `DrawInMiniMap` / `DrawInMiniMapBackground` | при рендере миникарты | кастомная миникарта |
| `DrawLoadScreen` | intro | экран загрузки |

Список и параметры call-in'ов — `inventory/lua-api.json` и [docs/lua-api](../lua-api/index.md).

### Возможности GL-контекста (`Platform`)

| Свойство/функция | Назначение |
| --- | --- |
| `Platform.glVersion`, `glVersionNum`, `glVersionShort` | Версия OpenGL |
| `Platform.glslVersion`, `glslVersionNum`, `glslVersionShort` | Версия GLSL |
| `Platform.glHaveGL4` | GL4-возможности (multi-draw indirect + UBO + SSBO + тестовый шейдер 430) |
| `Platform.glSupportNonPowerOfTwoTex`, `glSupportTextureQueryLOD`, `glSupportMSAAFrameBuffer`, `glSupportDepthBufferBitDepth`, `glSupportRestartPrimitive`, `glSupportClipSpaceControl`, `glSupportFragDepthLayout`, `glSupportSeamlessCubeMaps` | Поддержка конкретных расширений/функций |
| `Platform.glHaveAMD/NVidia/Intel`, `glHaveGLSL` | Производитель GPU и наличие GLSL |

Подробнее — сгенерированный [Platform](../lua-api/constants/platform.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `OpenGL calls can only be used in Draw() call-ins...` | `gl.*` вызван в `Initialize`/`Update` | Перенести вызовы в `Draw*`; вне draw использовать `gl.ActiveFBO`/`gl.ActiveShader` там, где это допустимо |
| После Lua-отрисовки пропал UI или мир | Не восстановлены shader/FBO/blend/depth/cull | В конце вернуть `gl.UseShader(0)`, `gl.Blending(false)`, `gl.DepthTest(true)` и т. п. |
| Эффект рисуется, но не тонируется | `DrawScreenEffects` при `DisplayBoundary=after-world` идёт в окно уже после tone mapping | Использовать `after-screen-effects` или `DrawSceneDisplay` |
| `DrawWorld` вызван «не вовремя» | Он идёт после alpha-фазы, а не сразу после opaque | Для отрисовки до моделей использовать `DrawWorldPreUnit` |
| `DrawUnitsPostDeferred` не вызывается | `AllowDeferredModelRendering=false` или невалидный GBuffer | Включить конфиг и проверить лог |
| GL4-функции/шейдеры не работают | Контекст не GL4 (`Platform.glHaveGL4 == false`) или `ForceDisableGL4=1` | Проверить `Platform.*`, версию контекста и конфиг; предусмотреть fallback |
| Небо/вода/тени не обновились | `GenerateIBLTextures` вызывается до `worldDrawer.Draw()`, но зависит от настроек/солнца | См. [lights-shadows.md](lights-shadows.md), [water-sky-fog.md](water-sky-fog.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **OpenGL-контекст и загрузка функций**

    - Контекст создаётся через SDL2 (`CGlobalRendering::CreateWindowAndContext`, `CreateGLContext`).
    - Запрашиваемая версия по умолчанию: `GLContextMajorVersion=3`, `GLContextMinorVersion=0` (совместимый профиль; `ForceCoreContext=0` по умолчанию); конфиг допускает major 3..4, minor 0..5 (до 4.5 включительно). Если запрос не удался, перебираются контексты из списка `{2.0, 2.1, 3.0, 3.1, 3.2, 3.3, 4.0..4.6}` и выбирается минимальный совместимый контекст с major не ниже запрошенного.
    - Загрузка GL-функций: **GLAD** (каталог `rts/lib/glad`), расширения проверяются через `GLAD_GL_*` и `IsExtensionSupported`.
    - `haveGL4` — не версия контекста сама по себе, а набор возможностей: `GL_ARB_multi_draw_indirect`, `GL_ARB_uniform_buffer_object`, `GL_ARB_shader_storage_buffer_object`, успешная компиляция/линковка тестового GLSL `#version 430 core` шейдера с SSBO/UBO и `ForceDisableGL4 == 0`.
    - `GLContextMajorVersion`/`ForceDisableGL4` — см. `inventory/engine-config.json` и [Конфигурация движка](../configuration/engine-config.md); Lua-доступ: `Platform.glVersion`, `glVersionNum`, `glVersionShort`, `glslVersion`, `glslVersionNum`, `glslVersionShort`, `glHaveGL4`, `glSupport*`.

    **Основные компоненты**

    | Компонент | Ответственность | Исходники |
    | --- | --- | --- |
    | `CGlobalRendering globalRendering` | контекст/окно, viewport, screen/camera матрицы, флаги `drawSky/drawWater/drawGround/drawFog/drawMapMarks`, лимиты GL, MSAA | [GlobalRendering.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.h), [GlobalRendering.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp) |
    | `CGame` | главный цикл `Update`/`Draw`, вызовы call-in'ов, `SetDrawMode`, scene target, экранные UI/эффекты | [Game.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp) |
    | `CWorldDrawer` | инициализация мира, `Update`, `Draw` (opaque/alpha/misc), `GenerateIBLTextures` (shadow map, cubemap reflection/specular, sky/shading textures) | [WorldDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp) |
    | `CUnitDrawer`/`CFeatureDrawer`/`CProjectileDrawer` | отрисовка моделей (GL4/GLSL), частиц, снарядов, иконок | [Units/UnitDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Units/UnitDrawer.cpp), [Features/FeatureDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Features/FeatureDrawer.cpp), [Env/Particles/ProjectileDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Particles/ProjectileDrawer.cpp) |
    | `LuaObjectDrawer` | Lua-материалы (bins), deferred GBuffer, custom draw objects | [LuaObjectDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/LuaObjectDrawer.cpp) |
    | `CShadowHandler` | одна ортогональная shadow map (depth + color), shadow generation/shader passes | [ShadowHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.cpp) |
    | `CSceneTarget` | опциональный HDR scene target + display pass (tone mapping, exposure, dither) | [GL/SceneTarget.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/SceneTarget.cpp) |
    | `GL::GeometryBuffer` | GBuffer для deferred-моделей/Lua-материалов (7 аттачей) | [GL/GeometryBuffer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/GeometryBuffer.cpp) |
    | `S3DModelVAO` | глобальные VBO моделей/индексов, инстанс-буфер, multi-draw | [Models/3DModelVAO.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelVAO.cpp) |
    | `UniformConstants` | UBO `UniformMatricesBuffer` (binding 0) и `UniformParamsBuffer` (binding 1), обновление раз в кадр | [UniformConstants.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/UniformConstants.cpp) |
    | `ShaderHandler`/`Shader` | GLSL/ARB программы, перезагрузка, кэш по хэшу, флаги `#define` | [Shaders/Shader.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp) |
    | Lua `gl` API | OpenGL bindings, шейдеры, VBO/VAO, FBO/RBO, текстуры, атласы | [Lua/LuaOpenGL.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp) |

    **Потоки и синхронизация**

    - Рендер выполняется в основном потоке (контекст GL — один). Загрузка моделей может идти в `ThreadPool` (`PreloadModel`), но GPU-upload (`UploadVBOs`, `LoadTexture`) синхронизируется `CLoadLock`/`CModelsLock` и вызывается на main/load thread; см. [models/index.md](../models/index.md).
    - Генерация геометрии alpha-частиц может распараллеливаться (`ProjectileDrawThreadedFill`, default true) с сохранением порядка отрисовки; потокобезопасные/непотокобезопасные типы частиц обрабатываются соответственно.
    - `LuaObjectDrawer` deferred events и `gl.*` API — только в draw call-in'ах (проверка `LuaOpenGL::CheckDrawingEnabled`).

    **Порядок кадра (`CGame::Draw`)**

    ```mermaid
    flowchart TD
        A["UpdateUnsynced: UpdateWorldDrawer, TransformsUploader, UniformConstants::Update"] --> B["SetDrawMode(gameNormalDraw), UniformConstants::Bind"]
        B --> C["DrawGenesis callin"]
        C --> D["If !active: sleep 10ms (draw at least every 30s)"]
        D --> E["worldDrawer.GenerateIBLTextures: shadows, reflection/specular cubemap, sky/shading textures"]
        E --> F["sceneTarget.BeginFrame()"]
        F --> G["worldDrawer.Draw()"]
        G --> H["DrawOpaqueObjects / DrawAlphaObjects / DrawWorld callin / DrawMiscObjects / DrawBelowWaterOverlay"]
        H --> I["ResetMVPMatrices, sceneTarget.Present(after-world)"]
        I --> J["UseScreenIcons? DrawUnitIconsScreen"]
        J --> K["DrawScreenEffects, sceneTarget.Present(after-screen-effects)"]
        K --> L["HUDDrawer, debug AI, input receivers/text, RmlUi, cursor, DrawScreenPost"]
        L --> M["video capture (if enabled), SetDrawMode(gameNotDrawing)"]
    ```

    - `GenerateIBLTextures()` вызывается **до** `worldDrawer.Draw()` и выполняет: shadow pass (`shadowHandler.CreateShadows()`), обновление reflection cubemap (`cubeMapHandler.UpdateReflectionTexture()`), specular cubemap при смене солнца, sky texture, shading texture карты.
    - HDR SceneTarget (если включён) подменяет default FBO на время world phase; display pass выполняется в `Present(boundary)` — см. [postprocessing.md](postprocessing.md).
    - `worldDrawer.Draw()` очищает цвет/глубину/stencil цветом тумана и рисует мир; детали — [pipeline.md](pipeline.md).

??? info "Источники и проверка достоверности"
    - [GlobalRendering.cpp:430-590](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L430-L590), [GlobalRendering.cpp:493-547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L493-L547) — создание окна/контекста и fallback версий.
    - [GlobalRendering.cpp:972-976](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L972-L976), [GlobalRendering.cpp:1977-2046](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L1977-L2046) — критерии `haveGL4`.
    - [LuaConstPlatform.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstPlatform.cpp) — константы `Platform`.
    - [WorldDrawer.cpp:58-160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L58-L160), [WorldDrawer.cpp:257-295](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L257-L295) — инициализация и `GenerateIBLTextures`.
    - [Game.cpp:1488-1613](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1488-L1613) — порядок `CGame::Draw`.
    - [ProjectileDrawer.cpp:50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Particles/ProjectileDrawer.cpp#L50) — `ProjectileDrawThreadedFill`.
    - [Lua API](../lua-api/index.md), `inventory/lua-api.json` — список call-in'ов.
    - Учебный пример: [22-custom-shader](../projects/22-custom-shader.md) (`reports/runtime/examples/22-custom-shader.log` подтверждает загрузку в headless; сам GL-рендер не проверялся).

## Документы раздела

- [Пайплайн кадра](pipeline.md)
- [OpenGL API (`gl`)](opengl-api.md)
- [Свет и тени](lights-shadows.md)
- [Вода, небо, туман](water-sky-fog.md)
- [Частицы и декали](particles-decals.md)
- [Culling, LOD, instancing](culling-lod-instancing.md)
- [Камеры](cameras.md)
- [Postprocessing](postprocessing.md)
- [Производительность](performance.md)
- [Lua VBO/VAO](lua-vbo-vao.md)

## Связанные материалы

- [Gadgets и LuaUI](../gadgets/index.md) — откуда вызываются draw call-in'ы.
- [Шейдеры](../shaders/index.md) — как писать и подключать GLSL.
- [Текстуры](../textures/index.md) — FBO/атласы и параметры `gl.CreateTexture`.
- [Материалы](../materials/index.md) — кастомная отрисовка моделей.
- [Проект 22: пользовательский шейдер](../projects/22-custom-shader.md).

## Следующий шаг

Освойте написание собственных GLSL-шейдеров и работу с UBO/SSBO — переходите к разделу [Шейдеры](../shaders/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Виджеты и гаджеты](../gadgets/index.md){ .md-button }

[Далее: Шейдеры →](../shaders/index.md){ .md-button .md-button--primary .lesson-next }

</div>
