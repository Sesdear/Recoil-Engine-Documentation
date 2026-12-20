# Свет, тени и динамические источники

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `SunLighting.*`, `ShadowHandler.*`, `GL/LightHandler.*`, `GL/Light.h`, `ModelDrawerState.cpp`, `LuaUnsyncedCtrl/Read.cpp`, `ModelVertProgGL4.glsl`/`ModelFragProgGL4.glsl`.

Страница объясняет, как в Recoil устроены направленный свет (солнце/луна), тени (одна ортогональная shadow map) и динамические источники света, как управлять ими из Lua и какие есть ограничения.

## Направленный свет (солнце/луна)

- Источник направления и интенсивности — `ISkyLight` (`ISky::GetLight()`): `GetLightDir()` возвращает `float4(dir, intensity)`; небо/карта задают его через `MapInfo` (`lighting.sunDir`) и/или Lua.
- `Spring.SetSunDirection(x, y, z, intensity?)`: нормализует `dir`, устанавливает `SetLightDir(dir, intensity)`, помечает `sunLighting->SetUpdated()` и вызывает `SunChanged` event; `intensity` по умолчанию 1.0. Changelog 2026-09 фиксирует, что `SetSunDirection` теперь уведомляет потребителей освещения (terrain/grass).
- `Spring.SetSunLighting(table)` изменяет `CSunLighting`: ключи `specularExponent`, `groundShadowDensity`, `modelShadowDensity`, `groundAmbientColor`, `groundDiffuseColor`, `groundSpecularColor`, `unitAmbientColor`/`modelAmbientColor`, `unitDiffuseColor`/`modelDiffuseColor`, `unitSpecularColor`/`modelSpecularColor`.
- `gl.GetSun()` возвращает `lightDir` (3 числа); `gl.GetSun(param, mode?)`: `pos`/`dir` → 3 числа направления; `specularExponent`, `shadowDensity`, `diffuse`, `ambient`, `specular` → значения (mode `"ground"` по умолчанию или `"unit"` для model-вариантов). `gl.GetAtmosphere("sunColor")` и др. — см. [water-sky-fog.md](water-sky-fog.md).
- В UBO `UniformParamsBuffer` (`binding=1`) передаются: `sunDir`, `sunAmbientModel/Map`, `sunDiffuseModel/Map`, `sunSpecularModel/Map` (specular.w = exponent), `shadowDensity = (ground, unit, 0, 0)`.
- Модельный GL4-шейдер (`ModelFragProgGL4.glsl:105-130`) считает освещение по Blinn-Phong: `light = sunAmbientModel.rgb + (NdotL * sunDiffuseModel.rgb)`, specular с `sunSpecularModel.a` и `tex2.g`, reflection cubemap (`reflectTex`, binding 4) смешивается по `tex2.g`, self-illum `tex2.rrr` добавляется после освещения. Учёт теней — только при `USE_SHADOWS=1`.

Пример изменения солнца и параметров освещения из LuaUI/гаджета:

```lua
-- Закатное солнце
Spring.SetSunDirection(0.6, -0.35, 0.4, 1.0)
Spring.SetSunLighting({
    unitAmbientColor  = {0.35, 0.30, 0.30},
    unitDiffuseColor  = {1.0, 0.85, 0.7},
    unitSpecularColor = {1.0, 0.9, 0.8},
    specularExponent  = 24,
    groundShadowDensity = 0.7,
    modelShadowDensity  = 0.6,
})
```

## Тени

`CShadowHandler`:

| Параметр | Default | Смысл |
| --- | --- | --- |
| `Shadows` | 2 | `<0` — выключить и не инициализировать; `0` — выключить (создаётся fallback FBO); `>0` — включить; битовая логика: `shadowGenBits = MODEL \| MAP \| PROJ \| TREE`, затем при `>1` `shadowGenBits &= ~shadowConfig` (2 убирает MAP — «fast (skip terrain)») |
| `ShadowMapSize` | 2048 | Размер shadow map (min 32, `Reload` clamp 512..16384); > `MAX_SHADOWMAP_SIZE` не рекомендуется |
| `ShadowProjectionMode` | 1 (CAM_CENTER) | 0 = MAP_CENTER, 1 = CAM_CENTER, 2 = MIX_CAMMAP |
| `ShadowColorMode` | true | FBO color attachment RGB vs greyscale (экономия VRAM) |

- Используется **одна** ортогональная shadow map камеры `CCamera::CAMTYPE_SHADOW` (`PROJTYPE_ORTHO`) — это не CSM (cascaded shadow maps): один проход/одна карта на кадр. `CShadowHandler::SetShadowMatrix` позиционирует/масштабирует ортогональную проекцию вокруг центра карты или центра фрустума камеры в зависимости от `ShadowProjectionMode`.
- `CreateShadows()`: bind FBO, `glDisable` blend/lighting/alpha-test/texture2d, clear depth, `SetShadowCamera`, активная камера = shadow, если `lightIntensity > 0` → `DrawShadowPasses()`, восстановление камеры/состояния.
- `DrawShadowPasses()`:
  1. `inShadowPass=true`, `glEnable(GL_CULL_FACE); glCullFace(GL_BACK)`, callin `DrawWorldShadow`.
  2. clear color белым (color attachment), `glColorMask(true,true,true,false)` включается/выключается через `EnableColorOutput`.
  3. `TREE` → `grassDrawer->DrawShadow()`; `PROJ` → `projectileDrawer->DrawShadowOpaque()`; `MODEL` → `unitDrawer->DrawShadowPass()`, `featureDrawer->DrawShadowPass()`; `MAP` → `groundDrawer->DrawShadowPass()`; `PROJ` → `projectileDrawer->DrawShadowTransparent()`, callin `DrawShadowPassTransparent`.
- Shadow map хранит depth texture (`GetShadowTextureID()`, sampler `sampler2DShadow`) и color texture (`GetColorTextureID()`, sampler `sampler2D`); в моделях используются bindings 2 (`shadowTex`) и 3 (`shadowColorTex`).
- В модельном шейдере: `GetShadowMult(shadowCoord, NdotL)` = `mix(1, min(shadowTex, smoothstep(0, 0.35, NdotL)), shadowDensity.y) * shadowColorTex.rgb`; `shadowCoord` вычисляется в вершинном шейдере из `shadowView * worldPos`, `.xy += 0.5` (т.е. shadow map пишет depth в [0,1] с bias); `gl_ShadowMapParams` — `(0.5,0.5,maxfloat,1.0)`.
- Шейдеры теней: `ShadowGenVertProg.glsl`/`ShadowGenFragProg.glsl` (GLSL, `#version 130`, при `supportFragDepthLayout` — 420), `ShadowGenVertProgGL4.glsl`/`ShadowGenFragProgGL4.glsl` (`#version 430 core`), плюс map/projectile программы.
- `ShadowGenBits`: `NONE=0`, `MAP=2`, `MODEL=4`, `PROJ=8`, `TREE=16`.
- Lua: `Spring.HaveShadows()` (unsynced) → `shadowsLoaded`; `gl.GetShadowMapParams()`; callins `DrawWorldShadow`, `DrawShadowPassTransparent`, `DrawShadowUnitsLua`, `DrawShadowFeaturesLua`.
- **Важно:** при `Shadows < 0` тени не инициализируются; при `Shadows = 0` создаётся fallback FBO/текстуры, но проходы не рисуются; если `shadowHandler.ShadowsLoaded()==false`, модельные шейдеры компилируются без `USE_SHADOWS`.

## Динамические источники света

`GL::LightHandler` использует **fixed-function OpenGL lights** (`GL_LIGHT0 + base + i`):

- инициализируется в `CModelDrawerConcept::InitStatic`: `lightHandler.Init(2U, MaxDynamicModelLights)` — baseLight=2, max из config (default `MaxDynamicModelLights=1`, minimum 0); для карты свой `LightHandler` в SMFGroundDrawer с `MaxDynamicMapLights=1`.
- `AddLight(light)`: отклоняет `TTL==0`, `radius<=0`, `intensityWeight.SqLength() <= 0.01` → возвращает `-1u`; ищет свободный слот (`TTL==0`), иначе вытесняет свет с наименьшим `priority` (< priority нового), иначе `-1u`. `SetLight` присваивает новый UID (`lightHandle++`), сбрасывает `relTime=0`, `absTime=frameNum`.
- `Update(shader)`: каждый кадр для живых источников: decay colors (линейный/экспоненциальный по `decayFunctionType`), clamp, нормализация `intensityWeight` на максимальный вес, учёт tracking (unit/projectile; `localSpace` — в пространстве объекта), проверка LOS (если нет `ignoreLOS` и не spectating full view — нулевые цвета), выставление параметров FFP: POSITION, AMBIENT/DIFFUSE/SPECULAR, SPOT_DIRECTION, SPOT_CUTOFF (`fov`), attenuation (по `#if OGL_SPEC_ATTENUATION == 1` — `attenuation.xyz`, иначе `GL_CONSTANT_ATTENUATION = radius`), затем `glDisable(lightID)` (FFP включает свет при использовании).
- **Где работают динамические света:** legacy GLSL модельный шейдер компилируется с `#define BASE_DYNAMIC_MODEL_LIGHT`/`MAX_DYNAMIC_MODEL_LIGHTS` и полагается на FFP-освещение (в `ModelFragProg.glsl`); **GL4-модельный шейдер** (`ModelVertProgGL4.glsl`/`ModelFragProgGL4.glsl`) использует только UBO-параметры солнца и не читает динамические источники — на GL4 пути динамические модельные света фактически не видны в стандартном шейдере (`VERIFIED_SOURCE` по шейдерам). Карта (`SMF`) и legacy-путь используют свои `LightHandler`. Пользовательские Lua-шейдеры могут использовать `gl.Light`/FFP только в совместимом контексте и с осторожностью.
- Параметры `LightParams` (таблица в Lua, `ParseLight`):
  - массивы из 3 чисел: `position`, `direction`, `ambientColor`, `diffuseColor`, `specularColor`, `intensityWeight`, `attenuation`, `ambientDecayRate`, `diffuseDecayRate`, `specularDecayRate`, `decayFunctionType` (0 = линейный, иначе экспоненциальный);
  - числа: `radius` (clamp ≥1), `fov` (0..180), `ttl`, `priority`;
  - bool: `ignoreLOS`, `localSpace`.
- Lua API (реальные функции):
  - `Spring.AddMapLight(params)` → handle или `-1u`; `Spring.UpdateMapLight(handle, params)` → bool; `Spring.SetMapLightTrackingState(handle, unitOrProjectileID, enableTracking?, unitOrProjectile?)` → bool.
  - `Spring.AddModelLight(params)`, `Spring.UpdateModelLight(handle, params)`, `Spring.SetModelLightTrackingState(...)` — аналогично для модельных источников.
  - Все они требуют unsynced + full-read handle (`!CLuaHandle::GetHandleSynced && GetHandleFullRead`), иначе возвращают 0/без результата.
  - `Spring.AddMapLight` требует `MaxDynamicMapLights > 0`; doc-блок `Spring.AddModelLight` ошибочно повторяет «requires MaxDynamicMapLights > 0», фактически модельный `LightHandler` настраивается `MaxDynamicModelLights` (default 1).
  - `Spring.AddLightTrackingTarget` — **не зарегистрированная Lua-функция**: это `static bool AddLightTrackingTarget(lua_State*, GL::Light*, ...)` внутри `LuaUnsyncedCtrl.cpp`; в `inventory/lua-api.json` попал как doc-аномалия. Используйте `SetMapLightTrackingState`/`SetModelLightTrackingState`.

Пример:

```lua
local light = Spring.AddModelLight({
    position = {0, 20, 0}, direction = {0, -1, 0},
    ambientColor = {0.2, 0.1, 0.05}, diffuseColor = {1.0, 0.6, 0.2},
    specularColor = {1.0, 0.8, 0.5}, intensityWeight = {1, 1, 1},
    radius = 100, fov = 90, ttl = 60, priority = 5, ignoreLOS = false,
})
if light and light ~= 0 and light ~= 4294967295 then
    Spring.SetModelLightTrackingState(light, unitID, true, true)
end
```

Проверка в игре: после `SetSunDirection`/`SetSunLighting` тени и освещение меняются в течение кадра; для динамического света проверьте, что `AddModelLight` вернул валидный handle (не `-1u`), и помните об ограничении GL4-шейдера.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| Динамический свет не виден на моделях в GL4 | GL4-модельный шейдер не читает FFP-свет | Использовать legacy-путь/свои шейдеры или учитывать ограничение |
| `AddModelLight` вернул `-1u`/0 | Нет слота (`MaxDynamicModelLights=0/занято`), `TTL=0`, `radius<=0`, `intensityWeight`≈0, неверный handle | Увеличить лимит в конфиге, проверить параметры; вызывать из unsynced full-read |
| `AddMapLight` не работает | `MaxDynamicMapLights=0` | Увеличить `MaxDynamicMapLights` |
| Тени пропали после `Shadows=0` | `Shadows=0` создаёт fallback FBO, но не рисует проходы | Поставить `Shadows=1` или `2` |
| Тени только от моделей | `Shadows=2` отключает `MAP` (`shadowGenBits &= ~2`) | Использовать `Shadows=1` или `3` в зависимости от битовой логики |
| `AddLightTrackingTarget` падает/не существует | Не зарегистрированная Lua-функция | Использовать `SetMapLightTrackingState`/`SetModelLightTrackingState` |
| Свет «мигает» при движении | LOS-проверка (без `ignoreLOS`) | Задать `ignoreLOS = true` при необходимости |

## Связанные разделы

- [Пайплайн](pipeline.md)
- [Вода, небо, туман](water-sky-fog.md)
- [Модели: team color и текстуры](../models/s3o-spec.md)
- [OpenGL API: gl.Light](opengl-api.md)
- [Шейдеры: UBO](../shaders/glsl-ubo.md)

## Следующий шаг

Разберитесь с небом, водой и туманом: [Вода, небо и туман](water-sky-fog.md).

??? note "Внутреннее устройство движка (C++)"
    - `CShadowHandler` (`ShadowHandler.h`/`ShadowHandler.cpp`): `SetShadowMatrix` (`ShadowHandler.cpp:530-625`), `CreateShadows` (`#L627-L663`), `DrawShadowPasses` (`#L436-L491`), шейдеры (`#L214-L330`), `ShadowGenBits`/`gl_ShadowMapParams` (`ShadowHandler.h:34-40`, `#L135-140`).
    - `ModelFragProgGL4.glsl:6-9` (bindings 2/3), `#L105-130` (Blinn-Phong), `#L143` (fog).
    - `GL::LightHandler` (`LightHandler.h`/`.cpp`): `AddLight`/`SetLight` (`#L49-L104`), `Update` (`#L118-L227`).
    - `ModelDrawer.cpp:20`, `UnitDrawer.cpp:75`, `SMFGroundDrawer.cpp:42` — инициализация `LightHandler`.
    - `LuaUnsyncedCtrl.cpp:4258-4318` — `SetSunLighting`, `#L4224-4245` — `SetSunDirection`; `#L1660-1875` — `ParseLight`/`AddModelLight`/`AddMapLight`; `#L1878` — `AddLightTrackingTarget` (static helper).
    - `LuaOpenGL.cpp:7455-7532` — `gl.GetSun`.

??? info "Источники и проверка достоверности"
    - [ShadowHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.h), [ShadowHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.cpp), [ShadowHandler.cpp:32-100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.cpp#L32-L100), [ShadowHandler.cpp:530-625](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.cpp#L530-L625)
    - [LightHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/LightHandler.h), [LightHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/LightHandler.cpp), [LightHandler.cpp:49-227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/LightHandler.cpp#L49-L227), [Light.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/Light.h)
    - [UniformConstants.cpp:242-260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/UniformConstants.cpp#L242-L260), [ModelVertProgGL4.glsl](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelVertProgGL4.glsl), [ModelFragProgGL4.glsl](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelFragProgGL4.glsl)
    - [LuaUnsyncedCtrl.cpp:1660-1775](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1660-L1775), [LuaUnsyncedCtrl.cpp:4224-4318](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4224-L4318), [LuaOpenGL.cpp:7455-7532](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L7455-L7532)
    - Статус `VERIFIED_SOURCE`; примеры `DOCUMENTED`.

    - Дополнительные ссылки на исходники (pinned):
      - [cont/base/springcontent/shaders/GLSL/ModelFragProgGL4.glsl#L6-L9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelFragProgGL4.glsl#L6-L9)
      - [rts/Lua/LuaUnsyncedCtrl.cpp#L1878](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1878)
      - [rts/Lua/LuaUnsyncedCtrl.cpp#L4224-L4245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4224-L4245)
      - [rts/Lua/LuaUnsyncedCtrl.cpp#L4258-L4318](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4258-L4318)
      - [rts/Map/SMF/SMFGroundDrawer.cpp#L42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L42)
      - [rts/Rendering/Common/ModelDrawer.cpp#L20](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawer.cpp#L20)
      - [rts/Rendering/GL/LightHandler.cpp#L118-L227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/LightHandler.cpp#L118-L227)
      - [rts/Rendering/GL/LightHandler.cpp#L49-L104](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/LightHandler.cpp#L49-L104)
      - [rts/Rendering/ShadowHandler.cpp#L214-L330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.cpp#L214-L330)
      - [rts/Rendering/ShadowHandler.cpp#L436-L491](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.cpp#L436-L491)
      - [rts/Rendering/ShadowHandler.cpp#L627-L663](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.cpp#L627-L663)
      - [rts/Rendering/ShadowHandler.h#L135-L140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.h#L135-L140)
      - [rts/Rendering/ShadowHandler.h#L34-L40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.h#L34-L40)
      - [rts/Rendering/Units/UnitDrawer.cpp#L75](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Units/UnitDrawer.cpp#L75)
