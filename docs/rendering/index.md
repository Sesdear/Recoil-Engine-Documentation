# Рендеринг: архитектура

**Статус:** `VERIFIED_SOURCE` по исходникам `2026.11.11`; в рантайме движка не проверялось (`PARTIAL`).

## OpenGL-контекст и загрузка функций

- Контекст создаётся через SDL2 (`CGlobalRendering::CreateWindowAndContext`, `CreateGLContext`): [GlobalRendering.cpp:430-590](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L430-L590).
- Запрашиваемая версия по умолчанию: `GLContextMajorVersion=3`, `GLContextMinorVersion=0` (совместимый профиль; `ForceCoreContext=0` по умолчанию); конфиг допускает major 3..4, minor 0..5 (до 4.5 включительно). Если запрос не удался, перебираются контексты из списка `{2.0, 2.1, 3.0, 3.1, 3.2, 3.3, 4.0..4.6}` и выбирается минимальный совместимый контекст с major не ниже запрошенного ([GlobalRendering.cpp:493-547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L493-L547)).
- Загрузка GL-функций: **GLAD** (каталог `rts/lib/glad`), расширения проверяются через `GLAD_GL_*` и `IsExtensionSupported`.
- `haveGL4` — не версия контекста сама по себе, а набор возможностей: `GL_ARB_multi_draw_indirect`, `GL_ARB_uniform_buffer_object`, `GL_ARB_shader_storage_buffer_object`, успешная компиляция/линковка тестового GLSL `#version 430 core` шейдера с SSBO/UBO и `ForceDisableGL4 == 0` ([GlobalRendering.cpp:972-976, 1977-2046](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L972-L976)).
- `GLContextMajorVersion`/`ForceDisableGL4` — см. `inventory/engine-config.json` и [Конфигурация движка](../configuration/engine-config.md); Lua-доступ: `Platform.glVersion`, `glVersionNum`, `glVersionShort`, `glslVersion`, `glslVersionNum`, `glslVersionShort`, `glHaveGL4`, `glSupport*` ([LuaConstPlatform.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstPlatform.cpp)).
- Поддержка фич: `Platform.glSupportNonPowerOfTwoTex`, `glSupportTextureQueryLOD`, `glSupportMSAAFrameBuffer`, `glSupportDepthBufferBitDepth`, `glSupportRestartPrimitive`, `glSupportClipSpaceControl`, `glSupportFragDepthLayout`, `glSupportSeamlessCubeMaps`, `glHaveAMD/NVidia/Intel`, `glHaveGLSL`; подробнее — сгенерированный [Platform](../lua-api/constants/platform.md).

## Основные компоненты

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

## Потоки и синхронизация

- Рендер выполняется в основном потоке (контекст GL — один). Загрузка моделей может идти в `ThreadPool` (`PreloadModel`), но GPU-upload (`UploadVBOs`, `LoadTexture`) синхронизируется `CLoadLock`/`CModelsLock` и вызывается на main/load thread; см. [models/index.md](../models/index.md).
- Генерация геометрии alpha-частиц может распараллеливаться (`ProjectileDrawThreadedFill`, default true) с сохранением порядка отрисовки; потокобезопасные/непотокобезопасные типы частиц обрабатываются соответственно ([ProjectileDrawer.cpp:50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Particles/ProjectileDrawer.cpp#L50)).
- `LuaObjectDrawer` deferred events и `gl.*` API — только в draw call-in'ах (проверка `LuaOpenGL::CheckDrawingEnabled`).

## Порядок кадра (`CGame::Draw`)

Упрощённо ([Game.cpp:1488-1613](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1488-L1613)):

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

- `GenerateIBLTextures()` вызывается **до** `worldDrawer.Draw()` и выполняет: shadow pass (`shadowHandler.CreateShadows()`), обновление reflection cubemap (`cubeMapHandler.UpdateReflectionTexture()`), specular cubemap при смене солнца, sky texture, shading texture карты ([WorldDrawer.cpp:257-295](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L257-L295)).
- HDR SceneTarget (если включён) подменяет default FBO на время world phase; display pass выполняется в `Present(boundary)` — см. [postprocessing.md](postprocessing.md).
- `worldDrawer.Draw()` очищает цвет/глубину/stenctil цветом тумана и рисует мир; детали — [pipeline.md](pipeline.md).

## Rendering call-ins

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
