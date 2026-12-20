# Изменение рендеринга

Эта страница объясняет, как устроен рендер Recoil Engine (OpenGL, `CWorldDrawer`, `CSceneTarget`, шейдеры и GL-ресурсы) и в каком порядке безопасно менять проходы отрисовки. Она нужна разработчику движка, который добавляет/меняет визуальный эффект, проход рендера или GL-ресурс, не ломая главный поток и совместимость с legacy/GL4 и headless-сборкой.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Пошаговый разбор кадра — в [../engine-internals/rendering-loop.md](../engine-internals/rendering-loop.md).

## 1. Точки входа и порядок

Рендер выполняется **в главном потоке** (`CGame::Draw()` под `CLoadLock::GetUniqueLock()` из `SpringApp::Update()`;
см. [../engine-internals/rendering-loop.md](../engine-internals/rendering-loop.md)). Последовательность:

```text
SpringApp::Update()
  activeController->Update()
  CLoadLock lock
  activeController->Draw()  [CGame::Draw]
    UpdateUnsynced(currentTime) — тайминги/интерполяция, камера, HUD, ввод, eventHandler.Update()
    RmlGui::Update(); eventHandler.DrawGenesis()
    minimap->Update(); worldDrawer.GenerateIBLTextures()
    sceneTarget.BeginFrame(); worldDrawer.Draw(); worldDrawer.ResetMVPMatrices()
    sceneTarget.Present(AfterWorld)
    DrawScreenEffects / DrawScreenPost, HUD, RmlUi, minimap, cursor...
    videoCapturing->RenderFrame() (при записи)
  SwapBuffers()
```

- `CWorldDrawer::Draw()` ([WorldDrawer.cpp:302](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L302)) — основная точка входа для изменения порядка отрисовки мира:
  `DrawOpaqueObjects` (террейн, decals, трава, небо, выделенные юниты, `DrawWorldPreUnit`, `unitDrawer->Draw(false)`,
  `featureDrawer->Draw(false)`, `projectileDrawer->DrawOpaque(false)`, debug), `DrawAlphaObjects` (альфа-юниты/фичи,
  частицы, вода, `DrawWaterPost`), `eventHandler.DrawWorld()`, `DrawMiscObjects` (команды, иконки, линии, выделение,
  `inMapDrawerView`), `DrawBelowWaterOverlay`.
- Новые проходы/объекты обычно добавляют в `WorldDrawer`/`Map`/drawer-ы или через Lua `Draw*` call-in'ы
  (`Events.def:Draw*`, `WorldDrawer` вызывает `eventHandler.DrawWorldPreUnit`/`DrawWorld`/`DrawWaterPost` и др.).

## 2. OpenGL-контекст и состояние

- `CGlobalRendering` (`rts/Rendering/GlobalRendering.h`) — глобальное unsynced-состояние окна/контекста/таймингов:
  `CreateWindowAndContext`, `MakeCurrentContext`, `SwapBuffers`, `UpdatePresentedFrameTime`, GL configs
  (`GLContextMajorVersion` 3..4, `GLContextMinorVersion` 0..5, `ForceCoreContext`, `ForceDisableGL4`, `MSAALevel`,
  `MinSampleShadingRate`, `DebugGL*`, `CompressTextures`, `DualScreenMode`, `VSync` и т.д.).
  ([GlobalRendering.cpp:57](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L57) — `VERIFIED_SOURCE`).
- Загрузка GL-функций — через `glad`/`myGL.h`; используется OpenGL 3.0+ контекст (по умолчанию major=3, minor=0),
  опционально GL4-путь (`CheckShaderGL4()`, `Platform.glHaveGL4`, `ForceDisableGL4`).
- **Состояние GL**: не полагайтесь на неявное состояние между проходами. В коде используются явные
  `glEnable/glDisable`, `glDepthMask`, `glBlendFunc`, `glBind*`, VAO/FBO; `CSceneTarget` (`rts/Rendering/GL/SceneTarget.h`)
  управляет HDR-scene FBO, MSAA-resolve, display pass (`BeginFrame`/`Present(Boundary)`/`Kill`), а `FBO::Unbind()`
  восстанавливает default framebuffer. После изменения прохода проверяйте `glGetError`/`DebugGL` и не оставляйте
  включённые clip planes/blend/depth-маски, которые ожидаются выключенными в следующем проходе.
- `UniformConstants::GetInstance().Bind()/Update()` — per-drawFrame UBO; `transformsUploader`/`modelUniformsUploader`/
  `modelUniformsStorage` — загрузка матриц/униформ для моделей (см. `CGame::Load`/`UpdateUnsynced`/`Draw`).

## 3. Шейдеры, VAO/VBO, модели

- Шейдеры: `Shader::IProgramObject` и `CShaderHandler` (`rts/Rendering/Shaders/Shader.h`, `ShaderHandler.h`);
  шейдеры ищутся в VFS (`shaders/**`), компилируются/линкуются через `CShaderHandler::GetProgram`/`LoadProgram`
  (см. заголовок/реализацию). Для Lua-шейдеров — `LuaShaders`/`gl.*` (`LuaOpenGL.cpp`).
- Геометрия: классы `VAO`, `VBO`, `GeometryBuffer`, `StreamBuffer`, `PBO` (`rts/Rendering/GL/`); типизированные
  вершинные структуры (`VA_TYPE_*`, `rts/Rendering/GL/RenderBuffers*.h`), `TypedRenderBuffer`.
- Модели: `CModelLoader`/`IModelParser` (`IModelParser.h`) и парсеры `S3OParser`, `AssParser`, `GLTFParser`,
  `C3DOParser`; загрузка и кэширование моделей/текстур, `CModelsLock` для thread-safety при `LoadingMT`/preload
  ([ModelsLock.h:5](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelsLock.h#L5) — `VERIFIED_SOURCE`).
- Drawer-и: `CUnitDrawer` (`CUnitDrawerBase`/`CUnitDrawerGLSL`/`CUnitDrawerGL4`), `CFeatureDrawer` (Legacy/GLSL/GL4),
  `CProjectileDrawer : CEventClient`, `GrassDrawer`, `ISky`/`IWater`, `ShadowHandler`, `IInfoTextureHandler`,
  `CMiniMap`, `CHUDDrawer`, `CCommandDrawer`, `CInMapDrawView`, `Debug*Drawer`.
  см. `rts/Rendering/**` и [../engine-internals/class-hierarchy.md](../engine-internals/class-hierarchy.md).

## 4. Потоки и синхронизация

- **GL-вызовы только в главном потоке** (или в потоке загрузки с offscreen-контекстом под `CLoadLock`, см.
  [LoadLock.h:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadLock.h#L10)). `ThreadPool`-воркеры не должны вызывать GL, если не используется
  экспериментальный `glThreadSupport` (не включён по умолчанию).
- `CLoadLock` берётся в `SpringApp::Update` вокруг `Draw()` и в местах загрузки GL-ресурсов; `CModelsLock` —
  для моделей. Не удерживайте `CLoadLock` дольше необходимого и не пытайтесь брать его в неправильном порядке.
- CPU-подготовка данных для рендера (сортировка/заполнение буферов) может использовать `for_mt`/`for_mt_chunk` в
  main/draw потоке, пока не трогает GL (пример — `UnitDrawerData.cpp:244`, `FeatureDrawerData.cpp:94`,
  `ProjectileDrawer.cpp:120`/`:498`). Результаты должны быть готовы до GL-вызовов.
- Не меняйте synced-состояние из рендера; рендер читает `CUnit`/`CFeature`/`CProjectile` и `gs`/`gu` только для
  отображения/интерполяции.

## 5. Чек-лист изменения рендера

1. Определите, какой путь/проход затрагивается (opaque/alpha/deferred/shadow/reflection/refraction/UI/Rml).
2. Используйте существующие абстракции (`VAO`/`VBO`/`GeometryBuffer`, `Shader::IProgramObject`, `CSceneTarget`,
   `CWorldDrawer`), не дублируйте ручное управление GL-состоянием без необходимости.
3. Проверьте оба пути (GL4 и legacy/GLSL/`ForceDisableGL4=1`), а также `HEADLESS` (рендер не компилируется/не
   вызывается, но код должен собираться под `#ifndef HEADLESS`/стабы).
4. Проверьте resizable окно/`ResizeEvent`, `DualScreenMode`, `MSAALevel`, `SceneTarget` (HDR/direct), `DebugGL`.
5. Проверьте влияние на производительность: лишние draw calls/state changes/аллокации в кадре; используйте
   `SCOPED_TIMER`/Tracy-зоны (`TracyGpu`/`SCOPED_GL_DEBUGGROUP`).
6. Добавьте/обновите тест, если есть изолируемая CPU-часть (например, `test_DisplayTransforms`,
   `test_DDSFloat`, `test_CameraProjection` в `test/CMakeLists.txt`); визуальные изменения проверяйте вручную
   (скриншоты/сценарий) и описывайте в PR.
7. Убедитесь, что Lua `Draw*` call-in'ы и `gl.*` API не сломаны; doc-комментарии Lua обновлены при изменении API.

## 6. Типичные ошибки

| Ошибка | Последствие | Решение |
|---|---|---|
| GL-вызов из `ThreadPool`/фонового потока | Крэш/неопределённое поведение драйвера | Только главный поток/`CLoadLock`-контекст; подготовку данных делать без GL |
| Забыли восстановить GL state | Артефакты в следующих проходах (небо/вода/UI) | Явно восстанавливайте blend/depth/cull/clip/FBO/viewport; используйте RAII-обёртки, если есть |
| Изменение порядка прозрачных/непрозрачных объектов | Неверное смешивание/сортировка | Учитывайте `DrawOpaqueObjects` → `DrawAlphaObjects` и water pass в `WorldDrawer::Draw` |
| Использование HDR-текстур без `SceneTarget` | Неверные цвета/тонмаппинг | Используйте `sceneTarget.GetSceneFBO()`/`GetColorTexture()`/`Present`, читайте `SceneTarget.h` |
| Забыли `#ifndef HEADLESS` | Ошибка сборки `spring-headless`/`spring-dedicated` | Изолируйте GL-код; в headless доступны заглушки `headlessStubs` |
| Утечка GL-ресурсов | Рост VRAM | Удаляйте VAO/VBO/FBO/текстуры в `Kill()`/деструкторе; `VRAMTracker`/Tracy поможет увидеть |

> **Статус:** конфигурация/классы/порядок вызовов — `VERIFIED_SOURCE` по pinned-коммиту; визуальные проверки,
> замеры FPS/VRAM и сборка в ходе подготовки не выполнялись (`PARTIAL` для рекомендаций по производительности).

## 7. Связанные материалы

- [../engine-internals/rendering-loop.md](../engine-internals/rendering-loop.md) — подробный порядок `CGame::Draw()` и `UpdateUnsynced()`.
- [../engine-internals/class-hierarchy.md](../engine-internals/class-hierarchy.md) — иерархия drawer'ов и рендер-классов.
- [../rendering/index.md](../rendering/index.md), [../shaders/index.md](../shaders/index.md), [../models/index.md](../models/index.md), [../textures/index.md](../textures/index.md) — пользовательские руководства по графике.
- [../multithreading/index.md](../multithreading/index.md) — `CLoadLock`/`CModelsLock` и потоки.
- [../engine-internals/simulation-loop.md](../engine-internals/simulation-loop.md) — интерполяция между кадрами симуляции.
- [build-and-test.md](build-and-test.md) — сборка целей `spring`/`spring-headless`.

## Следующий шаг

[Изменить pathfinding →](modifying-pathfinding.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Game/Game.cpp` (`Draw`, `UpdateUnsynced`), `rts/Rendering/WorldDrawer.{h,cpp}`, `rts/Rendering/GlobalRendering.{h,cpp}`, `rts/Rendering/GL/{SceneTarget.h,myGL.h,VAO.h,VBO.h,FBO.h,GeometryBuffer.h}`, `rts/Rendering/Shaders/{Shader.h,ShaderHandler.h}`, `rts/Rendering/Units/UnitDrawer.h`, `rts/Rendering/Features/FeatureDrawer.h`, `rts/Rendering/Env/*`, `rts/Game/UI/MiniMap.h`, `rts/Lua/LuaOpenGL.cpp`, `rts/System/LoadLock.h`, `rts/Rendering/Models/ModelsLock.h`, `rts/System/EventClient.h`.

    Ключевые ссылки: [WorldDrawer.cpp:302](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L302), [GlobalRendering.cpp:57](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L57), [ModelsLock.h:5](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelsLock.h#L5), [LoadLock.h:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadLock.h#L10).

    Подробный обзор графической подсистемы — в разделе документации [rendering/index.md](../rendering/index.md) (если он доступен) и исходниках `rts/Rendering/**`.

    Статус: конфигурация, классы и порядок вызовов — `VERIFIED_SOURCE`; визуальные проверки, замеры FPS/VRAM и сборка не выполнялись (`PARTIAL` для рекомендаций по производительности).
