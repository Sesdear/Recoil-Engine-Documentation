# Вода, небо и туман

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `IWater.*`, `BasicWater/AdvWater/DynWater/RefractWater/BumpWater`, `ISky.*`, `ModernSky/SkyBox/NullSky`, `WaterRendering.*`, `MapRendering.*`, `MapInfo.cpp`, `LuaUnsyncedCtrl/Read.cpp`, `LuaOpenGL.cpp`.

Страница описывает рендереры воды, настройки неба и тумана, соответствующий Lua API и прохождение воды через пайплайн кадра. Полезна для настройки атмосферы карты и виджетов, меняющих воду/небо.

## Вода

### Рендереры воды

`IWater::WATER_RENDERER`:

| ID | Enum / класс | Имя (`GetWaterName`) | Комментарий |
| ---: | --- | --- | --- |
| 0 | `WATER_RENDERER_BASIC` (`CBasicWater`) | `"basic"` | простая текстурированная плоскость, 16×16 quad-сетка, `bitmaps/ocean.jpg` fallback; всегда доступна |
| 1 | `WATER_RENDERER_REFLECTIVE` (`CAdvWater`) | `"reflective"` | reflective FBO 512² + bump-текстуры; требует FBO/ARB fragment program |
| 2 | `WATER_RENDERER_DYNAMIC` (`CDynWater`) | `"dynamic"` | динамическая вода; требует ARB fragment program; `BlockWakeProjectiles` для неё true |
| 3 | `WATER_RENDERER_REFL_REFR` (`CRefractWater`) | `"reflective&refractive"` | reflective+refractive; требует ARB fragment program + texture rectangle |
| 4 | `WATER_RENDERER_BUMPMAPPED` (`CBumpWater`) | `"bumpmapped"` | bumpmapped вода с reflection/refraction/foam/shore waves; требует GLSL/ARB shader |

> **Расхождение в описании конфига:** `CONFIG(int, Water)` в `IWater.cpp:27-42` пишет «2 = Reflective and Refractive, 3 = Dynamic, 4 = Bumpmapped», но фактический enum/switch в `SetWater` (`IWater.cpp:64-130`): **2 = Dynamic (`CDynWater`), 3 = Reflective&Refractive (`CRefractWater`)**, 4 = Bumpmapped. Ориентируйтесь на enum/`GetWaterName`; default config = 1 (reflective), safemode = 0 (basic), headless = 0.
>
> `IWater::SetWater(mode)`: `mode < 0` — выбрать из конфига (при первом вызове) или циклически переключить; `mode >= 0` — выбрать конкретный, начиная с `mode` и далее по кругу до первого доступного по `allowedModes`; если создание/инициализация бросает `content_error`, логируется ошибка и выбирается `CBasicWater`. Выбранный рендерер сохраняется в config `Water`.

Дополнительные настройки `BumpWater`: `BumpWaterTexSizeReflection` (512), `BumpWaterReflection` (1: 0 off, 1 fast, 2 full), `BumpWaterRefraction` (1: 0 off, 1 screencopy, 2 disabled), `BumpWaterAnisotropy` (0), `BumpWaterUseDepthTexture` (true), `BumpWaterDepthBits` (24), `BumpWaterBlurReflection` (false), `BumpWaterShoreWaves` (true), `BumpWaterEndlessOcean` (true), `BumpWaterDynamicWaves` (true).

Проверка текущего режима:

```lua
local id, name = Spring.GetWaterMode()
Spring.Echo("Water:", id, name) -- например: 1 reflective
```

### Lua API воды

- `Spring.GetWaterMode()` → `waterRendererID, waterRendererName`.
- `gl.GetWaterRendering(key)`: ключи `absorb`, `baseColor`, `minColor`, `surfaceColor`, `diffuseColor`, `specularColor`, `planeColor` (3 числа); `texture`, `foamTexture`, `normalTexture` (строки); `repeatX`, `repeatY`, `surfaceAlpha`, `ambientFactor`, `diffuseFactor`, `specularFactor`, `specularPower`, `fresnelMin`, `fresnelMax`, `fresnelPower`, `reflectionDistortion`, `blurBase`, `blurExponent`, `perlinStartFreq`, `perlinLacunarity`, `perlinAmplitude`, `windSpeed`, `waveOffsetFactor`, `waveLength`, `waveFoamDistortion`, `waveFoamIntensity`, `causticsResolution`, `causticsStrength`, `numTiles`; bool `shoreWaves`, `forceRendering`, `hasWaterPlane`; неизвестный ключ → Lua error.
- `Spring.SetWaterParams(table)` (unsynced): обновляет `CWaterRendering` (цвета/факторы/текстуры/волны и т. д.; ключи — см. `WaterParams` в [docs/lua-api/namespaces/spring.md](../lua-api/namespaces/spring.md)); в конце вызывает `IWater::KillWater()` и `IWater::SetWater(waterID)` (пересоздаёт текущий водный рендерер и его ресурсы — возможны затраты/хич при частом вызове), затем `waterRendering->SetUpdated()` (обновление shading texture карты). Неизвестный ключ/неверный тип → Lua error.
- `Spring.SetDrawWater(bool)` — `globalRendering->drawWater`; `Spring.GetWaterPlaneLevel()` → `CGround::GetWaterPlaneLevel()` (уровень плоской плоскости воды; функция для кода, который явно полагается на плоскость); `Spring.GetWaterLevel(x, z)` — уровень воды в конкретной точке (в 2026.11.11 вода — плоская плоскость, но API оставляет возможность формы).
- `Spring.SetMapRenderingParams(table)` — `voidWater`, `voidGround`, `splatTexScales`, `splatTexMults`, `splatDetailNormalDiffuseAlpha`; `gl.GetMapRendering(key)` возвращает `splatTexScales`/`splatTexMults` (4 числа), `voidWater`, `voidGround`, `splatDetailNormalDiffuseAlpha`.
- Параметры воды по умолчанию берутся из `mapInfo->water` (`MAP\WATER` в `mapinfo.lua`): `WaterRepeatX/Y`, `WaterAbsorb`, `WaterBaseColor`, `WaterMinColor`, `WaterSurfaceColor`, `WaterSurfaceAlpha`, `WaterPlaneColor`, `WaterDiffuseColor`, `WaterSpecularColor`, `WaterAmbientFactor`, `WaterDiffuseFactor`, `WaterSpecularFactor`, `WaterSpecularPower`, `WaterFresnelMin/Max/Power`, `WaterReflectionDistortion`, `WaterBlurBase/Exponent`, `WaterPerlinStartFreq/Lacunarity/Amplitude`, `WaterWindSpeed`, `WaterWaveOffsetFactor`, `WaterWaveLength`, `WaterWaveFoamDistortion/Intensity`, `WaterCausticsResolution/Strength`, `WaterShoreWaves`, `WaterForceRendering`, `WaterPlaneColor` (наличие задаёт `hasWaterPlane`), `WaterNumTiles`, `WaterTexture`, `WaterFoamTexture`, `WaterNormalTexture`, `WaterCausticTextures`.

### Вода в пайплайне

- Вода рисуется в alpha-фазе `WorldDrawer::DrawAlphaObjects` между alpha-объектами ниже и выше воды; если `drawWater && readMap->HasVisibleWater()`. `DrawBelowWaterOverlay` добавляет подводный цветовой оверлей, если камера ниже 0.
- Reflect/refract-рендереры (`CAdvWater`, `CDynWater`, `CRefractWater`, `CBumpWater`) сами вызывают `IWater::DrawReflections`/`DrawRefractions`, которые переключают `gameReflectionDraw`/`gameRefractionDraw`, рисуют сцену в свои FBO с clip plane 2 и вызывают `DrawWorldReflection`/`DrawWorldRefraction`.
- Модели в проходах воды получают `cameraMode=REFLCT_CAMERA`/`REFRAC_CAMERA` (`gl_ClipDistance[2]`), в GL4 `ModelVertProgGL4.glsl` использует `reflectionViewProj` из UBO; `LODScaleReflection`/`LODScaleRefraction` влияют на Lua LOD.
- `IWater::GetWater()->CanDrawReflectionPass()/CanDrawRefractionPass()` определяют, какие камеры/пролёты активны.

## Небо

- Выбор неба в `ISky::SetSky()`:
  1. `globalRendering->drawDebugCubeMap` → `CSkyBox` с отладочной cubemap;
  2. `mapInfo->atmosphere.skyBox` не пуст → `CSkyBox("maps/" + skyBox)` (панорама/equirect конвертируется в cubemap шейдером `EquiRectConverterFS.glsl` при необходимости);
  3. иначе `CModernSky` — процедурное небо с шейдерами `ModernSkyVS/FS.glsl` (`#version 130`): цвет неба, солнце/луна с лобом, облака, цвет воды/plane color, время; два варианта шейдера (обычный и `SIMPLIFIED_RENDERING` для shadow pass).
  - При ошибке загрузки/невалидности — `CNullSky` (пустое небо) с логом ошибки.
- `ISky` хранит `skyColor`, `sunColor`, `cloudColor`, `fogColor`, `fogStart`, `fogEnd`, `cloudDensity`, `skyAxisAngle`; начальные значения из `MapInfo::atmosphere`: `fogStart=0.1`, `fogEnd=1.0`, `fogColor=(0.7,0.7,0.8)`, `skyColor=(0.1,0.15,0.7)`, `sunColor=(1,1,1)`, `cloudColor=(1,1,1)`, `cloudDensity=0.5`, `skyBox=""`.
- Lua:
  - `Spring.SetDrawSky(bool)` — `globalRendering->drawSky`;
  - `Spring.SetSkyBoxTexture(texName)` — `ISky::SetSkyLuaTexture`: если передана Lua cubemap-текстура и текущее небо не `CSkyBox` — создаётся `CSkyBox` из неё; иначе передаётся в `SetLuaTexture` текущего неба; не работает в synced (no-op);
  - `gl.RenderEnvironmentFace(...)` — рисование грани cubemap (см. ниже);
  - `gl.GetAtmosphere()` → `lightDirX/Y/Z`; `gl.GetAtmosphere(param)` для `fogStart`, `fogEnd`, `pos` (направление света), `fogColor`, `skyColor`, `sunColor`, `cloudColor`, `skyAxisAngle`;
  - `Spring.SetAtmosphere(table)` — `fogColor`, `skyColor`, `sunColor`, `cloudColor`, `skyAxisAngle` (массивы), `fogStart`, `fogEnd` (числа); неизвестный ключ → Lua error; `sky->SetUpdated()`. `cloudDensity` в `SetAtmosphere` не обрабатывается (только через `IncreaseCloudDensity`/config/mapinfo).
- Связанные события: `DrawWaterPost`, `gl.GetAtmosphere`; небо рисуется в `DrawOpaqueObjects` после terrain/grass/smoothmesh и до selected units.
- `gl.RenderEnvironmentFace(texName, face, x, y, z, skyOnly?, sunFree?)`: `texName` — Lua cubemap этого handle, `face` 0..5 (`+X,-X,+Y,-Y,+Z,-Z`), `(x,y,z)` — направление/позиция камеры; `skyOnly` по умолчанию **true** (только небо; `false` добавляет terrain), `sunFree=true` исключает солнечное гало; возвращает `success, error?, sunRemoved?`. Разрешено **только в `DrawGenesis`** (иначе возвращает `false, error`), т. к. использует собственный FBO и требует биндинга/состояний до мирового прохода.

## Туман

- `ISky::SetupFog()`: если `globalRendering->drawFog` — `glEnable(GL_FOG)`, иначе disable; `glFogfv(GL_FOG_COLOR, fogColor)`; режим `GL_LINEAR`; `GL_FOG_START = farPlaneDist * fogStart`, `GL_FOG_END = farPlaneDist * fogEnd`; `GL_FOG_DENSITY = 1.0`. `drawFog` инициализируется `true` (`GlobalRendering.cpp:325`); отдельной Lua-функции `Spring.SetDrawFog` в `2026.11.11` нет — параметры тумана меняются через `Spring.SetAtmosphere` (`fogColor`, `fogStart`, `fogEnd`) и карту (`mapinfo.lua` → `atmosphere`).
- Модельные GL4-шейдеры используют собственный расчёт тумана по UBO `fogColor`/`fogParams` (`fogParams = (far*fogStart, far*fogEnd, 0, 1/(end-start))`): в вершинном шейдере `fogFactor = clamp((fogParams.y - dist) * fogParams.w, 0, 1)`, во фрагментном `mix(finalColor, fogColor, (1 - fogFactor) * (shadingMode == NORMAL))`.
- `WorldDrawer::ResetMVPMatrices` включает blend, выключает depth test и ставит ortho 0..1 — вызывается после мира перед экранной фазой.

## Типичные ошибки

| Проблема | Причина/решение |
| --- | --- |
| Вода не того типа при `Water=2/3` | Описание конфига перепутано: 2=Dynamic, 3=Reflective&Refractive; проверяйте `Spring.GetWaterMode()` |
| `SetWaterParams` кидает ошибку | Неизвестный ключ или неверный тип/размер массива; цвета — массивы из 3 чисел |
| `SetAtmosphere` кидает ошибку | Неизвестный ключ: поддерживаются только `fogColor`, `skyColor`, `sunColor`, `cloudColor`, `skyAxisAngle`, `fogStart`, `fogEnd` |
| Небо не меняется | `Spring.SetSkyBoxTexture` в synced handle — no-op; или текстура не cubemap/невалидна — см. лог |
| Туман не виден на моделях | Проверьте `drawFog`/`fogStart/fogEnd`; на GL4 шейдер использует UBO `fogParams`; `WorldDrawer::ResetMVPMatrices` вне мира |
| `gl.RenderEnvironmentFace` возвращает false | Вызов не в `DrawGenesis` или неверная/не cubemap текстура — вызывать в `DrawGenesis`, создавать cubemap в этом же handle |
| Частые вызовы `SetWaterParams` вызывают лаги | Каждый вызов пересоздаёт водный рендерер (`KillWater`/`SetWater`) — менять параметры редко, группировать изменения |

## Связанные разделы

- [Пайплайн](pipeline.md)
- [Свет и тени](lights-shadows.md)
- [Postprocessing](postprocessing.md)
- [Текстуры: форматы](../textures/formats.md)
- [OpenGL API](opengl-api.md)

## Следующий шаг

Перейдите к описанию светового окружения: [Свет, тени и динамические источники](lights-shadows.md).

??? info "Источники и проверка достоверности"
    - [IWater.h:14-22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/IWater.h#L14-L22), [IWater.cpp:27-42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/IWater.cpp#L27-L42), [IWater.cpp:64-135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/IWater.cpp#L64-L135), [IWater.cpp:139-223](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/IWater.cpp#L139-L223)
    - [BumpWater.cpp:45-56](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/BumpWater.cpp#L45-L56), [MapInfo.h:131-174](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.h#L131-L174), [MapInfo.cpp:128-171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L128-L171), [WaterRendering.cpp:15-65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/WaterRendering.cpp#L15-L65)
    - [ISky.cpp:43-123](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/ISky.cpp#L43-L123), [SkyBox.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/SkyBox.cpp), [ModernSky.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/ModernSky.cpp)
    - [LuaUnsyncedCtrl.cpp:4156-4318](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4156-L4318), [LuaUnsyncedCtrl.cpp:4677-4875](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4677-L4875), [LuaUnsyncedRead.cpp:2917-2928](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2917-L2928)
    - [LuaOpenGL.cpp:7392-7714](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L7392-L7714), [LuaOpenGL.cpp:4805-4870](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L4805-L4870)
    - [WorldDrawer.cpp:393-470](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L393-L470), [ModelVertProgGL4.glsl:368-374](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelVertProgGL4.glsl#L368-L374), [ModelFragProgGL4.glsl:143](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelFragProgGL4.glsl#L143)
    - Статус `VERIFIED_SOURCE`; примеры `DOCUMENTED`.

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Lua/LuaOpenGL.cpp#L7392-L7453](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L7392-L7453)
      - [rts/Lua/LuaOpenGL.cpp#L7534-L7714](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L7534-L7714)
      - [rts/Lua/LuaOpenGL.cpp#L7716-L7770](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L7716-L7770)
      - [rts/Lua/LuaUnsyncedCtrl.cpp#L2166-L2174](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2166-L2174)
      - [rts/Lua/LuaUnsyncedCtrl.cpp#L4156-L4222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4156-L4222)
      - [rts/Rendering/Env/ISky.cpp#L101-L123](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/ISky.cpp#L101-L123)
      - [rts/Rendering/Env/ISky.cpp#L43-L57](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/ISky.cpp#L43-L57)
      - [rts/Rendering/Env/ISky.cpp#L64-L99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/ISky.cpp#L64-L99)
      - [rts/Rendering/Env/IWater.cpp#L64-L130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/IWater.cpp#L64-L130)
