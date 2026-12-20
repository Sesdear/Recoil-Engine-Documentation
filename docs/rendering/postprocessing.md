# Postprocessing и HDR Scene Target

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `GL/SceneTarget.*`, `GL/DisplayTransforms.h`, `DisplayCurves.glsl`, `DisplayFS.glsl`, `Game.cpp`, `LuaUnsyncedRead/Ctrl.cpp`; в движке не запускалось (`PARTIAL`).

Страница описывает встроенный постпроцессинг Recoil: опциональный HDR Scene Target и единственный display pass (tone mapping, exposure, dither, sRGB). Здесь же — как сделать собственный экранный эффект и какие ограничения есть у `DisplayBoundary` и `DrawSceneDisplay`.

## Что реально есть в движке

В `2026.11.11` встроенный постпроцессинг ограничен **опциональным HDR Scene Target + одним display pass** (tone mapping/exposure/dither/sRGB). Нет встроенных bloom, SSAO, FXAA, motion blur, DoF, lens flare, chromatic aberration и т. п. — в исходниках `Rendering/` и `shaders/GLSL` таких проходов нет (есть `DisplayFS.glsl`, `DisplayCurves.glsl`, `SceneDepthCopyFS.glsl`). Пользовательские эффекты можно делать через `DrawScreenEffects`/`DrawScreenPost` с `gl.RenderToTexture`/FBO и собственными шейдерами.

## Конфигурация Scene Target

`CONFIG`-параметры:

| Параметр | Default | Значения |
| --- | --- | --- |
| `SceneTarget` | `"direct"` | `direct` (рисовать в окно) или `hdr` (рисовать в HDR FBO, затем display pass в окно). Неизвестное значение/ошибка аллокации → fallback на direct с записью причины в `SceneTargetInfo.fallback` |
| `SceneColorFormat` | `"rgba16f"` | `rgba16f` (8 Б/пиксель, alpha/отрицательные значения) или `r11g11b10f` (4 Б/пиксель, без alpha/отрицательных, ~6 бит мантиссы) |
| `SceneDepthFormat` | `"d24s8"` | `d24s8` (копируется в окно blit'ом depth+stencil) или `d32fs8` (копируется шейдером только depth; stencil не копируется) |
| `DisplayTransform` | `"khronos-neutral"` | одна из 13 кривых: `khronos-neutral`, `agx`, `aces`, `aces-hill`, `hable`, `uchimura`, `reinhard`, `reinhard-jodie`, `filmic-hejl`, `filmic-toe-shoulder`, `bar-custom`, `legacy` (без кривой), `linear-debug` (clamped linear) |
| `DisplayExposureEV` | `0.0` | ручная экспозиция в EV (линейный множитель `2^EV`) |
| `DisplayBoundary` | `"after-world"` | `after-world` (display pass после мира; `DrawScreenEffects` рисует уже в окно, без tone mapping) или `after-screen-effects` (`DrawScreenEffects` рисует в scene target, и его результат проходит tone mapping) |
| `DisplayDither` | `"triangular"` | `triangular` (шум 1/255 против banding) или `off` |
| `SceneTargetForceFailure` | `false` | тестовый форс отказа аллокации для проверки fallback |

## Как работает display pass

- `CSceneTarget::BeginFrame()` в начале мира: читает конфиги, при `hdr` создаёт/пересоздаёт FBO (color + depth/stencil + R8 tone map mask; при MSAA окна — multisampled RBO + resolve FBO/текстуры), биндит его, очищает tone map mask и включает `worldPhase`.
- Если `SceneTarget=direct` (default) — `sceneFBO=0`, `worldPhase=false`, `Present` ничего не делает.
- При `hdr` `CGame::Draw` после `worldDrawer.Draw()` вызывает `sceneTarget.Present(Boundary::AfterWorld)`; если `DisplayBoundary=after-screen-effects`, display pass откладывается до `Present(AfterScreenEffects)` после `DrawScreenEffects`.
- `Present()`: resolve MSAA (color и mask), bind окно, вызывает call-in `DrawSceneDisplay`; если игра вернула `true` (сама нарисовала display pass) — движок свой pass не делает (`info.displayPass="game"`), иначе `DrawDisplayPass()` (`info.displayPass="engine"`). Затем копирует depth/stencil в окно (blit для `d24s8`; шейдер `SceneDepthCopyFS.glsl` для `d32fs8`/если blit не сработал; stencil в этом случае теряется).
- Display pass shader: вершинный `FullscreenTriangleVS.glsl` (fullscreen triangle), фрагментный = `DisplayCurves.glsl` + `DisplayFS.glsl` (конкатенация при загрузке, т. к. у загрузчика шейдеров нет `#include`). `DisplayFS.glsl`:
  - для `legacy`: `fragColor = stored` (без изменений);
  - при `useSceneMask=1` и `mask < 0.5`: `fragColor = stored` (пиксели без маски не тонируются);
  - иначе: `lin = SRGBDecode(stored.rgb) * exposureLinear`; `ApplyDisplayCurve(lin, transform)`; `DitherDisplay(..., ditherAmount)`; `fragColor = vec4(out, stored.a)`.
- Кривые и CPU-референс синхронизированы: `DisplayTransforms.h` содержит эталонные функции (Khronos PBR Neutral, AgX, ACES Narkowicz, ACES Hill, Hable, Uchimura, Reinhard, Reinhard-Jodie, Filmic Hejl, Unreal-like Filmic toe/shoulder, BAR custom, legacy, linear-debug) и `Display::ApplyDisplayPass`; `DisplayCurves.glsl` — их GPU-реализация; `filmic-hejl`/`filmic-toe-shoulder` уже включают sRGB-encode (в отличие от остальных, где encode применяется после кривой).
- `Spring.TestDisplayTransforms()` запускает GPU-тест 0..64 яркостной рампы по всем кривым и сравнивает с CPU-эталоном; возвращает таблицу `{ran, pass, samples, maxError, worstTransform, failure}`.
- `Spring.GetSceneTargetInfo()` возвращает таблицу с полями `requested`, `active` (`"direct"`/`"hdr"`), `fallback`, `colorFormat`, `depthFormat`, `requestedDepthFormat`, `displayTransform`, `boundary`, `dither`, `displayPass`, `depthCopy` (`"blit"`/`"shader"`/`"none"`), `stencilCopied`, `width`, `height`, `samples`, `revision`, `allocationFailures`, `exposureEV`, `exposureLinear`.

Пример проверки настроек в игре:

```lua
local info = Spring.GetSceneTargetInfo()
Spring.Echo("SceneTarget:", info.requested, "->", info.active,
    "fallback:", tostring(info.fallback), "displayPass:", info.displayPass)
```

## Tone map mask и `DrawSceneDisplay`

- При `SceneTarget=hdr` scene FBO имеет второй color attachment — `R8` маску (`GL_COLOR_ATTACHMENT1`), очищается каждый кадр. `gl.SceneTargetToneMapMask(enable)` включает/выключает запись в маску (draw buffers 0 и 1) для последующих розыгрышей (возвращает `true`, если маска реально пишется — только пока bound scene FBO в world phase); при включённой записи фрагментные шейдеры **обязаны** писать во второй выход `layout(location = 1) out float/vec4` (1 = scene-linear, tone map; 0 = display-referred). `layout(location = 0)` — основной цвет.
- Встроенные шейдеры движка (модели/карта/частицы) при `SceneTarget=hdr`? Основной display pass использует `useSceneMask=1`: тонируются только пиксели с mask >= 0.5; пиксели без маски выводятся как stored. Пользовательские `DrawScreenEffects`-виджеты, рисующие через `gl.RenderToTexture`/шейдеры в окно (`after-world`), автоматически не тонируются.
- `DrawSceneDisplay` callin: если `SceneTarget=hdr`, движок после resolve вызывает его; вернуть `true` — движок не рисует свой display pass. Внутри можно использовать `$scene_color`, `$scene_depth`, `$scene_tonemap_mask` и собственный полноэкранный шейдер/VAO для своей кривой/эффектов (bloom и т. п. — самостоятельно); после возврата из call-in движок всё равно вызывает `CopyDepthToWindow()`.
- `$scene_color` — `GL_TEXTURE_2D` цвета сцены (sRGB-encoded, может >1.0; формат `SceneColorFormat`), `$scene_depth` — `GL_TEXTURE_2D` depth/stencil (sampler2D depth в [0,1]), `$scene_tonemap_mask` — R8 (при MSAA — resolve-копия после display pass); при `SceneTarget=direct` текстуры могут быть 0.

## Deferred / GBuffer (не путать с display pass)

- `AllowDeferredModelRendering` (default false) создаёт GBuffer моделей (7 аттачей, см. [pipeline.md](pipeline.md)); это **не** экранный postprocess, а сбор G-данных для Lua-материалов (`DrawUnitsPostDeferred`/`DrawFeaturesPostDeferred`).
- `ModelGBufferHDREmissive` (default false) — emissive-аттач `$model_gbuffer_emittex` становится `RGBA16F` при `SceneTarget=hdr`; `Spring.GetModelGBufferEmissiveFormat()` возвращает `"rgba8"`/`"rgba16f"`.
- `AllowMultiSampledFrameBuffers` (default false) — MSAA для GBuffer (если расширение доступно).
- `HighQualityDecals` (default false) — MSAA-подход в декалях.
- `MSAALevel` (default 0) — MSAA основного окна/FBO; при `SceneTarget=hdr` число сэмплов scene target равно числу сэмплов окна.

## Как сделать свой постпроцесс

1. Рисуйте сцену/эффект в FBO-текстуру (`gl.CreateFBO` + `gl.ActiveFBO` или `gl.RenderToTexture`) в `DrawWorld`/`DrawScreenEffects`.
2. Применяйте полноэкранный шейдер (VAO с 3 вершинами или `gl.BeginEnd`) с вашими uniforms и sampler'ами.
3. Восстанавливайте state (`gl.UseShader(0)`, framebuffer, blend/depth).
4. Для HDR-цепочки включите `SceneTarget=hdr` и либо используйте встроенный `DisplayTransform`/`DisplayExposureEV`, либо перехватите display pass через `DrawSceneDisplay` (вернув `true`) и обработайте `$scene_color`/`$scene_depth` сами (bloom/SSAO и т.д. — только вашим кодом).

```lua
-- Пример простого screen-space эффекта (grayscale + vignette) в DrawScreenEffects
local effectShader
function widget:Initialize()
    effectShader = gl.CreateShader({
        vertex = [[#version 130
            out vec2 uv;
            void main() {
                vec2 p = vec2((gl_VertexID == 1) ? 3.0 : -1.0, (gl_VertexID == 2) ? 3.0 : -1.0);
                uv = p * 0.5 + 0.5;
                gl_Position = vec4(p, 0.0, 1.0);
            }]],
        fragment = [[#version 130
            uniform sampler2D tex;
            uniform vec2 invSize;
            in vec2 uv;
            out vec4 fragColor;
            void main() {
                vec3 c = texture(tex, uv).rgb;
                float g = dot(c, vec3(0.2126, 0.7152, 0.0722));
                vec2 d = uv - 0.5;
                float vig = smoothstep(0.8, 0.2, length(d));
                fragColor = vec4(mix(vec3(g), c, 0.3) * vig, 1.0);
            }]],
        uniformInt = { tex = 0 },
        uniformFloat = { invSize = {1/1920, 1/1080} },
    })
end
-- В DrawScreenEffects: нарисовать полноэкранный треугольник через VAO с 3 пустыми вершинами
-- (в реальном коде создайте VAO/VBO и учитывайте gl.Texture/gl.ActiveFBO).
```

> Пример выше — схематический (`gl_VertexID` доступен в GLSL 130+; для пустого VAO используйте `gl.GetVAO()` без буферов и `vao:DrawArrays(GL.TRIANGLES, 3)`; без корректного FBO/текстуры он ничего не сделает). Проверяйте `gl.GetShaderLog()` и `Platform.glslVersionNum`.

## Ограничения

- Встроенных bloom/SSAO/FXAA/DOF нет; `DisplayTransform` — только tone mapping + sRGB + dither + exposure.
- При `DisplayBoundary=after-world` эффекты `DrawScreenEffects` идут в окно и не тонируются; при `after-screen-effects` — тонируются, но `DrawScreen`/HUD после display pass не тонируются.
- `$scene_*` доступны только при `SceneTarget=hdr` (при direct вернут 0/пустые). `$scene_tonemap_mask` при MSAA валиден только с момента `Present`.
- `DrawSceneDisplay` вызывается только при `SceneTarget=hdr`; если он возвращает `true`, Lua отвечает за tone mapping/exposure/dither и запись всех пикселей окна; копирование depth/stencil в окно движок выполняет сам после call-in.
- `SceneTargetForceFailure` — только для тестов; не используйте в игре.

## Типичные ошибки

| Симптом | Причина | Как исправить |
| --- | --- | --- |
| `$scene_color` пустая/нулевая | `SceneTarget=direct` | Включить `SceneTarget=hdr` |
| Эффект в `DrawScreenEffects` не тонируется | `DisplayBoundary=after-world` | Переключить на `after-screen-effects` или использовать `DrawSceneDisplay` |
| HUD стал слишком тёмным/ярким после HDR | HUD рисуется после display pass | Учитывать порядок фаз; для HUD использовать отдельные настройки/эффекты |
| `DrawSceneDisplay` не вызывается | `SceneTarget != hdr` или движок не дошёл до `Present` | Проверить `GetSceneTargetInfo().active` |
| `gl.SceneTargetToneMapMask` возвращает false | Вызов вне world phase/не привязан scene FBO | Вызывать внутри мира после `BeginFrame` |
| Свой эффект ломает картинку | Не восстановлены FBO/viewport/blend | Использовать `gl.ActiveFBO`, восстанавливать состояние |
| Тест `TestDisplayTransforms` не проходит | Драйвер/точность GPU или несоответствие кривой | Проверить `pass`/`maxError`/`worstTransform` в результате |

## Связанные разделы

- [Пайплайн](pipeline.md)
- [Вода, небо, туман](water-sky-fog.md)
- [OpenGL API](opengl-api.md)
- [Текстуры: ссылочные строки](../textures/texture-reference-strings.md)
- [Lua API: Spring.GetSceneTargetInfo / TestDisplayTransforms](../lua-api/namespaces/spring.md)
- [Lua API: обзор](../lua-api/index.md)
- [Проект 22: пользовательский шейдер](../projects/22-custom-shader.md)

## Следующий шаг

Разберитесь с освещением и тенями: [Свет, тени и динамические источники](lights-shadows.md).

??? note "Внутреннее устройство движка (C++)"
    - `CSceneTarget` (`GL/SceneTarget.cpp`): конфиги (`#L19-L26`), `BeginFrame`, `Present`, `DrawDisplayPass` (`#L608-L630`), `SceneTargetInfo`.
    - `DisplayTransforms.h:1-40`, `DisplayCurves.glsl:248-263`, `DisplayFS.glsl`, `FullscreenTriangleVS.glsl`, `SceneDepthCopyFS.glsl`.
    - `LuaUnsyncedRead.cpp:2942-3007` — `GetSceneTargetInfo`/`TestDisplayTransforms`.
    - Копирование depth/stencil: blit для `d24s8`, шейдер `SceneDepthCopyFS.glsl` для `d32fs8`.

??? info "Источники и проверка достоверности"
    - [SceneTarget.cpp:19-26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/SceneTarget.cpp#L19-L26), [SceneTarget.cpp:608-630](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/SceneTarget.cpp#L608-L630)
    - [DisplayTransforms.h:1-40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/DisplayTransforms.h#L1-L40), [DisplayCurves.glsl:248-263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/DisplayCurves.glsl#L248-L263), [DisplayFS.glsl](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/DisplayFS.glsl)
    - [Game.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp), [LuaUnsyncedRead.cpp:2942-3007](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2942-L3007), [LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp)
    - Статус `VERIFIED_SOURCE`; в движке не запускалось (`PARTIAL`).

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Lua/LuaUnsyncedRead.cpp#L2942-L2969](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2942-L2969)
      - [rts/Lua/LuaUnsyncedRead.cpp#L2988-L3007](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2988-L3007)
