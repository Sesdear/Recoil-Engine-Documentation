# Пайплайн отрисовки кадра

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `WorldDrawer.cpp`, `Game.cpp`, `ModelDrawer*`, `LuaObjectDrawer.cpp`, `SceneTarget.cpp`; визуально в движке не проверялось (`PARTIAL`).

Страница описывает, в каком порядке движок рисует кадр: от теней и мира до интерфейса. Она нужна, чтобы выбрать правильный draw call-in и понимать, что происходит с FBO/моделями/декалями/постобработкой.

## Коротко: порядок кадра

```mermaid
flowchart TD
  subgraph Frame["CGame::Draw (draw frame)"]
    G["DrawGenesis"]
    IBL["GenerateIBLTextures: Shadow map, Reflection cubemap, Specular/Sky/Shading textures"]
    ST["sceneTarget.BeginFrame (HDR optional)"]
    subgraph World["CWorldDrawer::Draw"]
      Clear["glClear(color=fog, depth, stencil); depth test on"]
      Opaque["DrawOpaqueObjects"]
      Alpha["DrawAlphaObjects"]
      DW["DrawWorld callin"]
      Misc["DrawMiscObjects"]
      UW["DrawBelowWaterOverlay"]
      Opaque --> Alpha --> DW --> Misc --> UW
    end
    Present1["sceneTarget.Present(AfterWorld)"]
    Screen["Screen icons / DrawScreenEffects"]
    Present2["sceneTarget.Present(AfterScreenEffects)"]
    UI["HUD / debug / input / RmlUi / cursor / DrawScreenPost"]
    G --> IBL --> ST --> Clear --> Opaque --> Alpha --> DW --> Misc --> UW --> Present1 --> Screen --> Present2 --> UI
  end
```

## Практический выбор call-in'а

| Что нужно | Call-in | Почему |
| --- | --- | --- |
| Нарисовать что-то до юнитов, но в мире | `DrawWorldPreUnit` | После неба/выделения, перед моделями |
| Нарисовать что-то после мира (world-space) | `DrawWorld` | После opaque и alpha фаз, до misc |
| Экранный эффект поверх мира | `DrawScreenEffects` | До HUD; учитывайте `DisplayBoundary` |
| HUD/виджет | `DrawScreen` | Input-receiver слой LuaUI |
| Финальный оверлей поверх HUD | `DrawScreenPost` | После RmlUi/cursor |
| Свой проход в тени/воду/декали | `DrawWorldShadow`, `DrawWorldReflection/Refraction`, `DrawPreDecals` | В соответствующих проходах |

## Opaque-фаза (`DrawOpaqueObjects`)

Порядок:

1. **Terrain:** если `globalRendering->drawGround` → `groundDrawer->Draw(DrawPass::Normal)`, затем `depthBufferCopy->MakeDepthBufferCopy()`.
2. **Decals:** `DrawPreDecals` callin, `groundDecals->Draw()`, `projectileDrawer->DrawGroundFlashes()`.
3. **Foliage:** `grassDrawer->Draw()`.
4. **Smooth height mesh:** `smoothHeightMeshDrawer->Draw(1.0f)`.
5. **Sky:** `ISky::GetSky()->Draw()` (после terrain, с глубиной; ModernSky/SkyBox).
6. **Selected units:** `selectedUnitsHandler.Draw()`.
7. **`DrawWorldPreUnit` callin.**
8. **Models opaque:** `unitDrawer->Draw(false)`, `featureDrawer->Draw(false)`.
9. **Projectiles opaque:** `projectileDrawer->DrawOpaque(false)`.
10. **Debug/aux:** `DebugColVolDrawer::Draw()`, `DebugVisibilityDrawer::DrawWorld()`, `pathDrawer->DrawAll()`.

Внутри моделей (`CModelDrawerBase::DrawImpl`):

- если `AllowDeferredModelRendering` (default false) и `drawDeferred` → `LuaObjectDrawer::DrawDeferredPass(lot)` (заполнение GBuffer + `DrawUnitsPostDeferred`/`DrawFeaturesPostDeferred`);
- затем `DrawOpaquePass(false, ...)`: выбирается реализация `MODEL_DRAWER_GL4` (если `haveGL4`) или legacy `MODEL_DRAWER_GLSL`; внутри — батчи по modelType (3DO/S3O/ASS), материалы, Lua-материалы (`DrawOpaqueMaterialObjects`), `DrawUnit`/`DrawFeature` callins при `luaDraw`.
- В GL4 реализации opaque-объекты собираются в `S3DModelVAO` инстансы и рисуются через multi-draw indirect (см. [culling-lod-instancing.md](culling-lod-instancing.md)); в legacy — немедленный `glPushMatrix/glMultMatrixf` + VBO draw.

## Alpha-фаза (`DrawAlphaObjects`)

- Включается blending, `depthFunc=GL_LEQUAL`, `depthMask=false` (в setup alpha).
- Если вода видима (`drawWater && readMap->HasVisibleWater()`):
  1. устанавливается clip plane 3 (ниже воды), рисуются alpha-юниты/фичи (`unitDrawer->DrawAlphaPass(false)`, `featureDrawer->DrawAlphaPass(false)`), alpha-частицы/NanoParticles (below water);
  2. выключается clip plane 3, рисуется **вода** (`IWater::UpdateWater`, `water->Draw()`, `DrawWaterPost` callin);
  3. снова clip plane 3 (выше воды), рисуются alpha-юниты/фичи/частицы over water, clip plane выключается.
- Если воды нет — только один проход alpha-юнитов/фич/частиц.
- `DrawAlphaPass` использует `alphaValues.x`/`TeamColor` с alpha, cutoff 0.1, `GL_SRC_ALPHA/GL_ONE_MINUS_SRC_ALPHA`.

После alpha-фазы вызывается `eventHandler.DrawWorld()`, затем `DrawMiscObjects()`:

- `commandDrawer->DrawLuaQueuedUnitSetCommands()`, очереди выбранных юнитов;
- `unitDrawer->DrawUnitIcons()` (если иконки не screen-space: `UnitIconsAsUI=false`);
- `lineDrawer.DrawAll()`, `cursorIcons.Draw()`, `mouse->DrawSelectionBox()`, `guihandler->DrawMapStuff(false)`;
- `inMapDrawerView->Draw()` если `drawMapMarks && !hideInterface`.

Затем `DrawBelowWaterOverlay()` (если камера под водой, вода не void): рисует полупрозрачные плоскости/квады в экранных координатах.

## Тени и IBL

`CWorldDrawer::GenerateIBLTextures()`:

1. `shadowHandler.CreateShadows()` (переключает активную камеру на `CAMTYPE_SHADOW`, `game->SetDrawMode(gameShadowDraw)`).
2. `cubeMapHandler.UpdateReflectionTexture()` — 6 граней cubemap (сцена/скайбокс/терраин, в зависимости от настроек/воды).
3. `cubeMapHandler.UpdateSpecularTexture()` при изменении направления солнца.
4. `ISky::GetSky()->UpdateSkyTexture()` при изменении солнца/неба.
5. `readMap->UpdateShadingTexture()` при изменении солнца/света/воды.

Детали — [lights-shadows.md](lights-shadows.md), [water-sky-fog.md](water-sky-fog.md).

## Water reflection/refraction passes

Внутри `IWater::DrawReflections` / `DrawRefractions`:

- выставляется `game->SetDrawMode(gameReflectionDraw)` / `gameRefractionDraw`;
- `drawReflection`/`drawRefraction` флаги влияют на `LODScaleReflection`/`LODScaleRefraction`, `CModelDrawerHelper::ObjectVisibleReflection` и проходы;
- рисуются sky (опционально), terrain (опционально), модели (`unitDrawer->Draw(true)` / `Draw(false, true)`), opaque/alpha частицы;
- вызываются callins `DrawWorldReflection` / `DrawWorldRefraction`;
- clip plane 2 (`IWater::SetModelClippingPlane`) ограничивает геометрию плоскостью воды.

## Deferred модели и GBuffer

`LuaObjectDrawer::DrawDeferredPass`:

- активируется только при `AllowDeferredModelRendering=true` и валидном `GeometryBuffer`;
- `game->SetDrawMode(gameDeferredDraw)`, `geomBuffer->Bind()`, `SetDepthRange(1,0)`;
- очищает буфер при `bufferClearFlags`; рисует `unitDrawer->DrawOpaquePass(true, false, false)` или `featureDrawer->DrawOpaquePass(true, false, false)`;
- убирает FBO, возвращает `gameNormalDraw`, вызывает `DrawUnitsPostDeferred`/`DrawFeaturesPostDeferred` (в зависимости от `notifyEventFlags`), затем восстанавливает viewport.

**GBuffer-аттачи** (`GL::GeometryBuffer`):

| Индекс | Аттач | Формат | Lua-текстура |
| ---: | --- | --- | --- |
| 0 | `ATTACHMENT_NORMTEX` | RGBA8 (нормали, SNORM2NORM) | `$model_gbuffer_normtex` |
| 1 | `ATTACHMENT_DIFFTEX` | RGBA8 (диффуз) | `$model_gbuffer_difftex` |
| 2 | `ATTACHMENT_SPECTEX` | RGBA8 (spec/tex2.rgb/alpha) | `$model_gbuffer_spectex` |
| 3 | `ATTACHMENT_EMITTEX` | RGBA8 или RGBA16F (`ModelGBufferHDREmissive` + HDR) | `$model_gbuffer_emittex` |
| 4 | `ATTACHMENT_MISCTEX` | RGBA8 (custom data Lua materials) | `$model_gbuffer_misctex` |
| 5 | `ATTACHMENT_COLORTEX` | RGBA8 (optional) | — |
| 6 | `ATTACHMENT_ZVALTEX` | Depth32F (depth attachment) | `$model_gbuffer_zvaltex` |

- GBuffer-шейдеры: `ModelFragProgGL4.glsl` при `DEFERRED_MODE=1` пишет `fragColor[0..4]` в соответствующие аттачи (`GBUFFER_*_IDX`); legacy `ModelFragProg.glsl` (GLSL) также поддерживает deferred при `DEFERRED_MODE` (проверяется в `ModelDrawerStateGLSL`).
- `AllowMultiSampledFrameBuffers` (default false) включает MSAA для GBuffer (если `supportMSAAFrameBuffer`).

## SceneTarget (HDR display pass)

- `sceneTarget.BeginFrame()` — при `SceneTarget=hdr` создаёт/биндит FBO с color/depth/mask; при `direct` — остаётся default FBO (0). При ошибке аллокации/шейдера — fallback на `direct` с записью причины в `SceneTargetInfo.fallback`.
- `worldDrawer.Draw()` рисует в текущий FBO (window или sceneFBO).
- `sceneTarget.Present(AfterWorld)` (по умолчанию `DisplayBoundary=after-world`) или `Present(AfterScreenEffects)` (если `DisplayBoundary=after-screen-effects`) — делает display pass (tone mapping, exposure, dither) в окно и копирует depth/stencil; при `DrawSceneDisplay` callin игра может нарисовать display pass сама.
- Подробнее: [postprocessing.md](postprocessing.md).

## Экранная фаза

- `UseScreenIcons()` (`UnitIconsAsUI=true`) → `unitDrawer->DrawUnitIconsScreen()` до `DrawScreenEffects`; иначе иконки рисуются в `DrawMiscObjects` как world-space.
- `DrawScreenEffects` → `sceneTarget.Present(after-screen-effects)`.
- `HUDDrawer`, `DebugDrawerAI`, input receivers, text input, interface widgets, `RmlUi::RenderFrame()`, cursor, `DrawScreenPost`.
- `videoCapturing->RenderFrame()` если включена запись.

## Типичные ошибки и ограничения

- `gl.*` вызовы вне draw call-in'ов запрещены (`OpenGL calls can only be used in Draw() call-ins, or while creating display lists`).
- В `DrawGenesis` нет гарантии, что мир уже нарисован; для world-space эффектов используйте `DrawWorldPreUnit`/`DrawWorld`/`DrawScreen*` в зависимости от задачи.
- Изменение состояния GL (blend/depth/FBO/VAO/shader) без восстановления ломает последующие движковые проходы; используйте `gl.ActiveFBO`/`gl.UnsafeState`/`gl.PushAttrib` или восстанавливайте вручную.
- `DrawWorld` вызывается после alpha-фазы (`WorldDrawer::Draw`: opaque → alpha → DrawWorld), а не сразу после opaque.
- `DrawUnitsPostDeferred`/`DrawFeaturesPostDeferred` вызываются только при включённом `AllowDeferredModelRendering` (и валидном GBuffer).
- Встроенных bloom/SSAO/FXAA нет (см. [postprocessing.md](postprocessing.md)).

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| Декали/частицы перекрывают Lua-объект | Выбран не тот call-in (например, `DrawGenesis` или `DrawWorld` не там) | По таблице выше выбрать `DrawWorldPreUnit`/`DrawWorld` |
| Эффект пропал при включении HDR | При `DisplayBoundary=after-world` `DrawScreenEffects` рисует уже в окно | Использовать `after-screen-effects` или `DrawSceneDisplay` |
| Пост-эффект работает некорректно | Не восстановлен viewport/FBO после `DrawDeferredPass`/своего FBO | Использовать `gl.ActiveFBO`/`gl.PushAttrib`, вернуть FBO/viewport |
| Не вызываются post-deferred callin'ы | `AllowDeferredModelRendering=false` или GBuffer не создан | Включить конфиг, проверить лог SceneTarget/GBuffer |

## Связанные разделы

- [Архитектура рендеринга](index.md)
- [OpenGL API](opengl-api.md)
- [Свет и тени](lights-shadows.md)
- [Вода, небо, туман](water-sky-fog.md)
- [Частицы и декали](particles-decals.md)
- [Материалы](../materials/index.md)
- [Postprocessing](postprocessing.md)

## Следующий шаг

Изучите расположение камер: [Камеры и управление обзором](cameras.md).

??? note "Внутреннее устройство движка (C++)"
    Порядок и детали подтверждаются исходниками:

    - `CWorldDrawer::DrawOpaqueObjects` — `WorldDrawer.cpp:329-391`, `DrawAlphaObjects` — `WorldDrawer.cpp:393-470`, `GenerateIBLTextures` — `WorldDrawer.cpp:257-295`.
    - Внутри моделей: `CModelDrawerBase::DrawImpl` (`ModelDrawer.h:325-350`).
    - Вода: `IWater.cpp:139-223`.
    - Deferred: `LuaObjectDrawer.cpp:465-515`; GBuffer: `GeometryBuffer.h:11-25`.
    - `IWater::SetModelClippingPlane` — clip plane 2; `DrawBelowWaterOverlay` — если камера под водой.
    - `InputReceiver`/`RmlUi::RenderFrame()`/`videoCapturing->RenderFrame()` — экранная фаза `CGame::Draw`.

??? info "Источники и проверка достоверности"
    - [WorldDrawer.cpp:329-391](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L329-L391), [WorldDrawer.cpp:393-470](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L393-L470), [WorldDrawer.cpp:257-295](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L257-L295)
    - [ModelDrawer.h:325-350](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawer.h#L325-L350), [LuaObjectDrawer.cpp:465-515](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/LuaObjectDrawer.cpp#L465-L515), [GeometryBuffer.h:11-25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/GeometryBuffer.h#L11-L25)
    - [IWater.cpp:139-223](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/IWater.cpp#L139-L223)
    - [Game.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp), [SceneTarget.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/SceneTarget.cpp)
    - Статус: `VERIFIED_SOURCE`; визуально в рантайме не проверялось (`PARTIAL`).
