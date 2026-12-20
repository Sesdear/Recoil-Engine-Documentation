# Цикл рендеринга

Страница описывает, как Recoil Engine строит кадр рендеринга: главный поток и GL-контекст, порядок `CGame::Draw()`, `CWorldDrawer::Draw()`, `UpdateUnsynced()`/интерполяцию и правила потокобезопасности. Она нужна C++-разработчику, который меняет порядок отрисовки, добавляет GL-проход/ресурс или разбирается с артефактами/падениями рендера.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Практический чек-лист изменений — в [../engine-development/modifying-rendering.md](../engine-development/modifying-rendering.md).

## 1. Потоки и OpenGL-контекст

- Рендеринг выполняется в **главном потоке** (`recoil-main`) через `SpringApp::Update()` → `CGame::Draw()`.
- `CGlobalRendering` хранит окно/контекст SDL, геометрию, тайминги отрисовки, `timeOffset`, `FPS`, `drawFrame`
  и т.п.; `CGlobalRendering::InitStatic()` вызывается в `SpringApp::Init()` до создания окна
  ([GlobalRendering.h:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.h#L31) — `VERIFIED_SOURCE`).
- При `LoadingMT=1` загрузка идёт в `CGameLoadThread` с offscreen GL-контекстом; `CLoadLock` (обёртка
  `spring::WrappedSync`) сериализует доступ к GL-контексту, переключая `MakeCurrentContext` и multisampling при
  первом/последнем входе ([LoadLock.h:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadLock.h#L10) — `VERIFIED_SOURCE`).
  `SpringApp::Update` берёт `CLoadLock::GetUniqueLock()` вокруг `activeController->Draw()`.
- `CModelsLock` — `spring::WrappedSyncRecursiveMutex`, управляемый `SetThreadSafety` при загрузке моделей
  ([ModelsLock.h:5](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelsLock.h#L5)).
- Экспериментальный `glThreadSupport` в `ThreadPool.cpp` (комментарий «highly experimental, use at own risk»)
  по умолчанию `false`; опубликованного переключателя в коде нет — GL-вызовы вне главного/загрузочного
  контекста не поддерживаются ([ThreadPool.cpp:84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L84) — `VERIFIED_SOURCE`).

## 2. Сигнатура и порядок `CGame::Draw()`

`CGame::Draw()` ([Game.cpp:1488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1488) — `VERIFIED_SOURCE`) проходит три фазы.

### 2.1 Подготовка кадра (шаги 1–5)

1. `currentTimePreUpdate = spring_gettime()`; `if (UpdateUnsynced(currentTimePreUpdate)) return false;` (при `skipping` рисуется `DrawSkip()` и ранний выход).
2. `RmlGui::Update()`, `SCOPED_SPECIAL_TIMER("Draw")`, GL debug group `"Draw"`, GL timestamp.
3. `SetDrawMode(gameNormalDraw)`, `UniformConstants::GetInstance().Bind()`.
4. `eventHandler.DrawGenesis()` — unsynced Lua-хук начала кадра.
5. Если `!globalRendering->active` (окно свёрнуто) — `sleep(10 мс)` и, если с последнего draw-кадра прошло <30 с, ранний выход (принудительный рендер 2 раза в минуту для очистки батчей/памяти).

### 2.2 Мир и экран (шаги 6–8)

6. При `drawDebug` — логирование `CTO`/таймингов.
7. `CTeamHighlight::Enable(...)`:
   - `minimap->Update()`;
   - `worldDrawer.GenerateIBLTextures()` — при наличии теней `shadowHandler.CreateShadows()` (с `gameShadowDraw`), обновление reflection/specular/sky/shading текстур;
   - `FBO::Unbind()`, `camera->LoadViewport()`;
   - `sceneTarget.BeginFrame()` (при HDR — биндит HDR FBO);
   - `worldDrawer.Draw()`;
   - `worldDrawer.ResetMVPMatrices()`;
   - `sceneTarget.Present(CSceneTarget::Boundary::AfterWorld)` (display pass, если настроен boundary).
8. Экранная фаза (`SCOPED_TIMER("Draw::Screen")`, GL group `"Draw::Screen"`):
   - `unitDrawer->DrawUnitIconsScreen()` (если `UseScreenIcons()`);
   - `eventHandler.DrawScreenEffects()`;
   - `sceneTarget.Present(CSceneTarget::Boundary::AfterScreenEffects)`;
   - `hudDrawer->Draw(...)`, `debugDrawerAI->Draw()`, `DrawInputReceivers()`, `DrawInputText()`, `DrawInterfaceWidgets()`, `RmlGui::RenderFrame()`, `mouse->DrawCursor()`;
   - `eventHandler.DrawScreenPost()`.

### 2.3 Завершение кадра (шаги 9–12)

9. `glEnable(GL_DEPTH_TEST); glLoadIdentity();`
10. Если `videoCapturing->AllowRecord()` — `SetLastFrameTime(...)`, `RenderFrame()` (Windows-путь AVI).
11. `SetDrawMode(gameNotDrawing)`, `CTeamHighlight::Disable()`, замер времени `avgDrawFrameTime`, `eventHandler.DbgTimingInfo(TIMING_VIDEO, ...)`, GL timestamp, `lastDrawFrameTime`.
12. Возвращает `true`; `SpringApp::Update()` затем вызывает `SwapBuffers`.

## 3. `CWorldDrawer`

`CWorldDrawer` ([WorldDrawer.h:6](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.h#L6)). `Update(newSimFrame)` ([WorldDrawer.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L210)):
- `LuaObjectDrawer::Update(first)`, `readMap->UpdateDraw(first)`;
- `groundDrawer->Update()`; `CUnitDrawer::UpdateStatic()`, `CFeatureDrawer::UpdateStatic()`,
  `projectileDrawer->UpdateDrawFlags()`;
- при `newSimFrame`: `projectileDrawer->UpdateTextures()`, `ISky::GetSky()->Update()`, `IWater::GetWater()->Update()`,
  `modelLoader.LogErrors()`.

`Draw()` ([WorldDrawer.cpp:302](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L302)):

```text
clear color/depth/stencil (fogColor)
glDepthMask(true), glEnable(GL_DEPTH_TEST), glDisable(GL_BLEND)
сamera->Update()
DrawOpaqueObjects():
  gd->Draw(DrawPass::Normal) + depthBufferCopy
  eventHandler.DrawPreDecals(); groundDecals->Draw(); projectileDrawer->DrawGroundFlashes()
  grassDrawer->Draw(); smoothHeightMeshDrawer->Draw(1.0f)
  sky->Draw(); selectedUnitsHandler.Draw()
  eventHandler.DrawWorldPreUnit()
  unitDrawer->Draw(false); featureDrawer->Draw(false)
  projectileDrawer->DrawOpaque(false)
  DebugColVolDrawer::Draw(); DebugVisibilityDrawer::DrawWorld(); pathDrawer->DrawAll()
DrawAlphaObjects():
  unit/feature alpha pass (below water) + particles
  water->UpdateWater(game); water->Draw(); eventHandler.DrawWaterPost()
  unit/feature alpha pass (above water) + particles
eventHandler.DrawWorld()
DrawMiscObjects(): commandDrawer, selectedUnitsHandler.DrawCommands(), unit icons, lineDrawer, cursorIcons,
                    selection box, guihandler->DrawMapStuff(false), inMapDrawerView
DrawBelowWaterOverlay()
```

(`VERIFIED_SOURCE`; см. также `eventHandler.DrawWorldPreUnit()` на
[WorldDrawer.cpp:371](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L371).)

## 4. GL-конфигурация и современный рендер

- Опции `CGlobalRendering`: `GLContextMajorVersion`=3 (3..4), `GLContextMinorVersion`=0 (0..5),
  `ForceCoreContext`, `ForceDisableGL4`, `MSAALevel`, `MinSampleShadingRate`, `ForceDisablePersistentMapping`,
  `ForceDisableExplicitAttribLocs`, `ForceDisableClipCtrl`, `DebugGL*`, `CompressTextures`, `DualScreenMode` и др.
  ([GlobalRendering.cpp:57](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L57) — `VERIFIED_SOURCE`).
- `CGlobalRendering::CheckShaderGL4()` определяет поддержку GL4-шейдеров; в дереве есть отдельные реализации
  drawers для GL4 и legacy/GLSL: `CUnitDrawerGL4`, `CFeatureDrawerGL4`, `CProjectileDrawer`, `CSceneTarget` с HDR
  и display pass (`rts/Rendering/Units/UnitDrawer.h`, `rts/Rendering/Features/FeatureDrawer.h`,
  `rts/Rendering/GL/SceneTarget.h`).
- Шейдеры: `Shader::IProgramObject`, `CShaderHandler` (`rts/Rendering/Shaders/Shader.h`,
  `ShaderHandler.h`); геометрия/состояние: VAO/VBO/`GeometryBuffer`/`StreamBuffer`/`PBO` в
  `rts/Rendering/GL/`, GL-обёртки в `myGL.h` (GLAD).
- `LuaOpenGL` (`rts/Lua/LuaOpenGL.cpp`) предоставляет Lua-скриптам (`gl.*`) рисование; `CLuaHandle::RunCallInTraceback`
  отслеживает matrix state через `GLMatrixStateTracker` и вызывает `LuaOpenGL::CheckMatrixState` после вызова
  ([LuaHandle.cpp:354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L354) — `VERIFIED_SOURCE`).
- Рендер-подсистемы, которые стоит знать: `CUnitDrawer`, `CFeatureDrawer`, `CProjectileDrawer`, `GrassDrawer`,
  `ISky`/`IWater`/`ISky`, `ShadowHandler`, `IInfoTextureHandler`, `CMiniMap`, `CGuiHandler`,
  `CSceneTarget`. Полный список — в `rts/Rendering/**`.
- VRAM-трекинг: `GL::VRAMTracker` (`rts/Rendering/GL/glVRAMTracker.h`) оборачивает GL-аллокации для Tracy memory
  view; в сборках без Tracy ничего не делает.

## 5. `UpdateUnsynced()` и интерполяция

`UpdateUnsynced(currentTime)` ([Game.cpp:1235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1235) — `VERIFIED_SOURCE`)
выполняется **до** отрисовки и отвечает за:
- пересчёт `gu->gameTime`, `gu->modGameTime`, `totalGameTime`, `deltaDrawFrameTime`, `avgFrameTime`;
- `simFPS` (раз в секунду), `drawFrame`/`numDrawFrames`, `FPS`;
- `timeOffset` между sim-кадрами (`weightedSpeedFactor = 0.001f * gu->simFPS`, `SmoothTimeOffset`, вызов
  `eventHandler.UpdateTimeOffset` и `OverridePresentedFrameTime`);
- обновление камеры, `iconHandler`, `CNamedTextures`, `infoTextureHandler`, `sound->UpdateListener`;
- `luaUI->CheckStack()/CheckAction()` (и `luaGaia/luaRules->CheckStack()`), ввод в консоль/чат,
  `infoConsole`, шрифты (`CFontTexture::Update`), `mouse->Update()`, `guihandler->Update()`,
  `commandDrawer->Update()`, `eventHandler.Update()` (unsynced Lua `Update`);
- `worldDrawer.Update(newSimFrame)`, `transformsUploader.Update()`, `modelUniformsUploader.Update()`,
  `UniformConstants::Update()`;
- `eventHandler.DbgTimingInfo(TIMING_UNSYNCED, ...)`.

Интерполяция: сущности хранят предыдущую и текущую трансформации (`CWorldObject::GetDrawPos(timeOffset)` =
`mix(preFrameTra.t, pos, t)`), см. [WorldObject.h:65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/WorldObject.h#L65) — `VERIFIED_SOURCE`.
`CUnitHandler::UpdatePreFrame()` сохраняет предыдущие трансформации до `SimFrame`.

## 6. Потокобезопасность рендера

- **Не вызывайте GL из рабочих потоков ThreadPool** (без специального offscreen-контекста); рендер и
  `SwapBuffers` — только главный поток. Исключение — контекст потока загрузки под `CLoadLock`.
- `CLuaHandle`/LuaOpenGL-вызовы ожидают, что соответствующий `lua_State` используется в своём потоке
  (главный/загрузочный); для synced Lua call-in — главный поток.
- `CLoadLock::GetUniqueLock()` в `SpringApp::Update` и в местах загрузки моделей/шейдеров; при изменении
  загрузочного кода сохраняйте этот порядок, чтобы не получить одновременный доступ к GL-контексту.
- `CModelsLock` защищает загрузку моделей при `LoadingMT`/preload (`CModelsLock::SetThreadSafety(true)` в
  `CWorldDrawer::InitPost`).

## 7. Ограничения и эксперименты

- HDR/`SceneTarget` и `DisplayTransform` — активная современная часть рендера; настройки читаются из
  springsettings и могут переключаться на direct-режим при ошибке аллокации (см. `SceneTarget.h`).
- Legacy/GLSL пути (`CUnitDrawerBase`, `CFeatureDrawerLegacy`, `CUnitDrawerGLSL`) сохраняются для совместимости;
  выбор зависит от GL4/`ForceDisableGL4` и `Platform.glHaveGL4`.
- `LoadingMT=1` и `glThreadSupport` — `EXPERIMENTAL`; не используйте их как гарантированно стабильные в
  продакшене.
- Полный референс по шейдерам/пассам и стилю рендера см. в разделе [rendering/index.md](../rendering/index.md), [shaders/index.md](../shaders/index.md) и `rts/Rendering/**`.

## 8. Типичные ошибки

| Симптом | Причина | Как проверить/исправить |
|---|---|---|
| Артефакты в следующем проходе | Не восстановлено GL-состояние (blend/depth/cull/FBO/viewport/clip) | Явно выставляйте состояние/используйте существующие обёртки; проверьте `SceneTarget`/`FBO::Unbind()` |
| Падение/зависание при загрузке или рендере | GL-вызов из рабочего потока или вне `CLoadLock` | GL только в главном потоке/контексте загрузки; см. §1 и §6 |
| Неверные цвета/тонмаппинг после включения HDR | Чтение/запись идут мимо `SceneTarget` | Используйте `sceneTarget.GetSceneFBO()/GetColorTexture()/Present()`, читайте `SceneTarget.h` |
| Неправильный порядок прозрачных/непрозрачных объектов | Изменён порядок `DrawOpaqueObjects`/`DrawAlphaObjects` или water pass | Сверьте порядок с §3 и `WorldDrawer::Draw` |
| Сборка `spring-headless`/`spring-dedicated` сломалась | Рендер-код не изолирован `#ifndef HEADLESS`/стабами | Проверьте все цели сборки, см. [../engine-development/build-and-test.md](../engine-development/build-and-test.md) |
| Утечка VRAM | Не удаляются VAO/VBO/FBO/текстуры в `Kill()`/деструкторе | Освобождайте ресурсы симметрично созданию; смотрите `GL::VRAMTracker`/Tracy |
| Иконки/выделение «дрожат» при высоком FPS | Интерполяция зависит от `timeOffset`/`prevFrame` трансформаций | Проверьте `UpdateUnsynced`/`UpdatePreFrame`, не читайте текущие позиции там, где нужна интерполяция |

## 9. Связанные материалы

- [../engine-development/modifying-rendering.md](../engine-development/modifying-rendering.md) — практический чек-лист изменения рендера.
- [../engine-development/modifying-simulation.md](../engine-development/modifying-simulation.md) — интерполяция и детерминизм симуляции.
- [rendering/index.md](../rendering/index.md), [shaders/index.md](../shaders/index.md), [models/index.md](../models/index.md), [textures/index.md](../textures/index.md) — пользовательские разделы графики.
- [rendering/pipeline.md](../rendering/pipeline.md), [rendering/postprocessing.md](../rendering/postprocessing.md) — конвейер рендеринга и постобработка.
- [../multithreading/index.md](../multithreading/index.md) — `CLoadLock`, `CModelsLock` и потоки.
- [class-hierarchy.md](class-hierarchy.md) — классы рендеринга.

## Следующий шаг

[Изучить систему событий →](event-system.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Game/Game.cpp` (`Draw`, `UpdateUnsynced`), `rts/Rendering/WorldDrawer.{h,cpp}`, `rts/Rendering/GlobalRendering.{h,cpp}`, `rts/Rendering/GL/SceneTarget.h`, `rts/Rendering/GL/*`, `rts/Rendering/Shaders/*`, `rts/System/LoadLock.h`, `rts/Rendering/Models/ModelsLock.h`, `rts/System/Threading/SpringThreading.h`.

    Ключевые ссылки: [Game.cpp:1235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1235), [Game.cpp:1488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1488), [WorldDrawer.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L210), [WorldDrawer.cpp:302](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L302), [WorldDrawer.cpp:323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L323), [WorldDrawer.cpp:371](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L371), [GlobalRendering.h:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.h#L31), [GlobalRendering.h:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.h#L114), [GlobalRendering.cpp:57](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L57), [LoadLock.h:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadLock.h#L10), [ModelsLock.h:5](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelsLock.h#L5), [ThreadPool.cpp:84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L84), [WorldObject.h:65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/WorldObject.h#L65), [LuaHandle.cpp:354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L354).

    Статус: порядок вызовов, классы, GL-конфигурация и ограничения — `VERIFIED_SOURCE`; визуальные проверки/замеры не выполнялись (`PARTIAL` для рекомендаций). `LoadingMT=1` и `glThreadSupport` помечены как экспериментальные (`EXPERIMENTAL`).
