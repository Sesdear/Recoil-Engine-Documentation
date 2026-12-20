# Текстуры карты, info-map'ы, вода и освещение

Страница описывает, как в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) устроены текстуры поверхности SMF, info-map'ы (minimap/metalmap/typemap/grassmap), вода, освещение и атмосфера. Сначала — практическое управление из Lua и проверка, затем — таблицы текстур/воды и настройки рендера.

## Что это такое

- **Текстуры карты SMF** — набор `MapTexture` в `CSMFReadMap`: миникарта, трава, детализация, сплат-текстуры, SSMF-текстуры (specular/normals/emission/parallax) и генерируемые движком shading/normals.
- **Info-map'ы** — четыре карты: `height`, `type`, `metal`, `grass` (`GetInfoMap`); часть может быть переопределена картинками в `mapinfo.smf.*`.
- **Вода** — плоскость `y = 0`, рендерер выбирается переменной `Water` (`Basic`/`Reflective`/`Refractive`/`Dynamic`/`Bumpmapped`), параметры берутся из `mapinfo.water` и могут меняться `Spring.SetWaterParams`.
- **Свет/атмосфера** — параметры `lighting.*` и `atmosphere.*` из `mapinfo.lua`; могут меняться из Lua (`SetSunDirection`, `SetSunLighting`, `SetAtmosphere`).

## Практическая реализация

### Проверьте воду и параметры

```lua
local mode, name = Spring.GetWaterMode()
Spring.Echo("water renderer:", mode, name)

-- Поменять цвет/прозрачность поверхности (unsynced, без cheat)
Spring.SetWaterParams({
    surfaceColor = {0.2, 0.4, 0.6},
    surfaceAlpha = 0.6,
    forceRendering = true,
})
```

`Spring.SetWaterParams(tbl)` позволяет менять большинство параметров воды в runtime (без cheat) и пересоздаёт воду. Список ключей — в коде: `absorb/baseColor/minColor/surfaceColor/diffuseColor/specularColor/planeColor`, `texture/foamTexture/normalTexture`, числовые параметры + `numTiles`, `shoreWaves/forceRendering/hasWaterPlane`. `forceRendering = true` заставляет рисовать воду даже на картах без видимой воды (`HasVisibleWater() = !voidWater && !IsAboveWater()`).

### Управляйте освещением и атмосферой

- `Spring.SetSunDirection(x,y,z[,intensity])` — меняет направление солнца и шлёт `SunChanged`; интенсивность фактически только выключает тени при `0` (комментарий в коде).
- `Spring.SetSunLighting(tbl)` — цвета/тени/`specularExponent`.
- `Spring.SetAtmosphere(tbl)` — `fogColor`, `skyColor`, `sunColor`, `cloudColor`, `skyAxisAngle`, `fogStart`, `fogEnd`.
- `Spring.SetSkyBoxTexture(name)`, `Spring.SetMapRenderingParams(tbl)`.

### Проверьте текстуры и info-map'ы

- `Spring.GetMapDrawMode()` возвращает `"normal"`, `"height"`, `"metal"`, `"pathTraversability"`, `"los"` (или `"pathHeat"`, `"pathFlow"`, `"pathCost"` для info-текстур пути).
- `Spring.SetMapSquareTexture(x, y, texName)` заменяет текстуру одного big-square (только квадратные текстуры); пустое имя возвращает исходную. `Spring.GetMapSquareTexture` извлекает LOD-уровни.
- `Spring.GetGrass(x, z)` возвращает значение grass map в точке.

## Карта текстур SMF

`CSMFReadMap` создаёт и держит набор `MapTexture`:

| ID (`ReadMap.h`) | Текстура | Источник | Статус |
|---|---|---|---|
| `MAP_BASE_MINIMAP_TEX` | `minimapTex` | `smf.minimapTex` или DXT1-секция SMF | `VERIFIED_SOURCE` |
| `MAP_BASE_GRASS_TEX` | `grassShadingTex` | по умолчанию = `minimapTex`; override `resources.grassShadingTex` | `VERIFIED_SOURCE` |
| `MAP_BASE_DETAIL_TEX` | `detailTex` | `resources.detailTex`; default из `resources.lua` (`detailtex2.bmp`), fallback серый | `VERIFIED_SOURCE` |
| `MAP_BASE_SHADING_TEX` | `shadingTex` | генерируется движком (RGBA8, `(mapx+1)*(mapy+1)`): dot(lightDir, normal), вода/высота в альфе | `VERIFIED_SOURCE` |
| `MAP_BASE_NORMALS_TEX` | `normalsTex` | генерируется (RG16F, xy нормали) | `VERIFIED_SOURCE` |
| `MAP_SSMF_SPECULAR_TEX` | `specularTex` | `resources.specularTex`; fallback белая | `VERIFIED_SOURCE` |
| `MAP_SSMF_NORMALS_TEX` | `blendNormalsTex` | `resources.detailNormalTex` (tangent-space offset normals) | `VERIFIED_SOURCE` |
| `MAP_SSMF_SPLAT_DISTRIB_TEX` | `splatDistrTex` | `resources.splatDistrTex`; fallback `(255,0,0,0)` | `VERIFIED_SOURCE` |
| `MAP_SSMF_SPLAT_DETAIL_TEX` | `splatDetailTex` | `resources.splatDetailTex`; fallback серый `127` | `VERIFIED_SOURCE` |
| `MAP_SSMF_SPLAT_NORMAL_TEX` | `splatNormalTextures[0..3]` | `resources.splatDetailNormalTex1..4` (или подтаблица `splatDetailNormalTex` с `.alpha`); fallback плоская нормаль | `VERIFIED_SOURCE` |
| `MAP_SSMF_SKY_REFLECTION_TEX` | `skyReflectModTex` | `resources.skyReflectModTex` (опционально) | `VERIFIED_SOURCE` |
| `MAP_SSMF_LIGHT_EMISSION_TEX` | `lightEmissionTex` | `resources.lightEmissionTex` | `VERIFIED_SOURCE` |
| `MAP_SSMF_PARALLAX_HEIGHT_TEX` | `parallaxHeightTex` | `resources.parallaxHeightTex` | `VERIFIED_SOURCE` |

ID базовых/SSMF-текстур перечислены в `ReadMap.h`. Lua может подменять их по имени (`$minimap`, `$ssmf_specular`, ...) через `Spring.SetMapShadingTexture` и получать ID/размер; реализация — `CSMFReadMap::SetLuaTexture`.

### Сплат-текстуры

- Если заданы и `splatDetailTex`, и `splatDistrTex`, обычная `detailTex` заменяется сплат-детализацией; каналы `splatDistrTex` задают распределение деталей, `splatDetailTex` — интенсивность.
- Масштабы/множители: `splats.texScales/texMults` из `mapinfo` и runtime `Spring.SetMapRenderingParams`.
- DNTS (`splatDetailNormalTex1..4`) требует `splatDistrTex` и хотя бы одной normal-текстуры; если нет классической пары detail/distr, движок создаёт fallback-пару (debug-сообщение).
- `resources.splatDetailNormalDiffuseAlpha` (или `splatDetailNormalTex.alpha`): альфа-канал normal-детали используется как diffuse.

### Тайлы поверхности и LOD

- Диффузная текстура земли собирается из 32×32 DXT1-тайлов (`CSMFGroundTextures`), разбитых на «big square» 128×128 клеток heightmap = 1024×1024 текселя (`bigSquareSize = 32 * tileScale = 128`, `bigTexSize = 1024`).
- `SMFTextureStreaming` (по умолчанию `false`): при `true` текстуры больших квадратов подгружаются/выгружаются по видимости и расстоянию (mip 0..3), экономя VRAM; при `false` все квадраты грузятся на постоянной основе с 4 мипами.

## Info-map'ы: minimap, metalmap, typemap, grassmap

`CReadMap::GetInfoMap(name, &bm)` поддерживает 4 имени:

| Имя | Размер | Override в `mapinfo` | Где используется |
|---|---|---|---|
| `height` | `(mapx+1)×(mapy+1)` | — | unitsync (uint16 с endianness-свапом) |
| `type` | `(mapx/2)×(mapy/2)` | `smf.typemapTex` | `CReadMap::LoadMap` → `typeMap`; `CMoveMath` |
| `metal` | `(mapx/2)×(mapy/2)` | `smf.metalmapTex` | `CReadMap::LoadMap` → `MetalMap::Init` |
| `grass` | `(mapx/4)×(mapy/4)` | `smf.grassmapTex` | `GrassDrawer` (травяная карта); читается из extra header `MEH_Vegetation` |

- Override-картинка загружается как grayscale и должна точно совпадать по размерам; иначе предупреждение и fallback на SMF-секцию.
- `Spring.GetGrass(x, z)` возвращает значение grass map в точке.
- `Spring.GetMapDrawMode()` возвращает `"normal"`, `"height"`, `"metal"`, `"pathTraversability"`, `"los"` (или `"pathHeat"`, `"pathFlow"`, `"pathCost"` для info-текстур пути).

## Рендеринг поверхности

- Меш террейна: по умолчанию `ROAM = 1` (VBO ROAM), `ROAM = 0` — Basic mesh drawer; `GroundDetail` (по умолчанию `60`) управляет детализацией геометрии; `MapBorder` рисует границу.
- Шейдеры: `AdvMapShading` (по умолчанию `true`), опционально `AllowDeferredMapRendering`, `AllowCombinedMapRendering` (требует deferred), события `DrawGroundPre/Post/Deferred` с `AlwaysSendDrawGroundEvents`/`AllowDrawMap*Events`.
- Пользовательский шейдер карты подключается `Spring.SetMapShader(standardShaderID, deferredShaderID[, combinedShader])`; программа может читать встроенные текстуры через uniform `texSquare`.
- Анизотропия: `SMFTexAniso`, `SSMFTexAniso` (по умолчанию `4.0`).
- `MapRendering` хранит runtime-параметры `splatTexScales`, `splatTexMults`, `splatDetailNormalDiffuseAlpha`, `voidWater`, `voidGround`; инициализируется из `MapInfo` при загрузке.

## Вода

### Визуальные режимы

Переменная `Water` (по умолчанию `1` — reflective) задаёт рендерер: `0 Basic`, `1 Reflective (CAdvWater)`, `2 Reflective+Refractive (CRefractWater)`, `3 Dynamic (CDynWater)`, `4 Bumpmapped (CBumpWater)`; при нехватке расширений GL выбирается поддерживаемый режим, иначе Basic. `Spring.GetWaterMode()` возвращает ID и имя рендерера.

- `CWaterRendering` копирует все поля `mapInfo->water` при инициализации.
- `Spring.SetWaterParams(tbl)` позволяет менять большинство параметров воды в runtime (без cheat) и пересоздаёт воду; список ключей — в коде: `absorb/baseColor/minColor/surfaceColor/diffuseColor/specularColor/planeColor`, `texture/foamTexture/normalTexture`, числовые параметры + `numTiles`, `shoreWaves/forceRendering/hasWaterPlane`.
- Если `forceRendering = false` и на карте нет видимой воды, рендереры воды пропускают отрисовку (`HasVisibleWater() = !voidWater && !IsAboveWater()`).
- BumpWater имеет собственные конфиги: `BumpWaterTexSizeReflection` (`512`), `BumpWaterReflection` (`1`), `BumpWaterRefraction` (`1`), `BumpWaterAnisotropy`, `BumpWaterUseDepthTexture`, `BumpWaterDepthBits`, `BumpWaterBlurReflection`, `BumpWaterShoreWaves`, `BumpWaterEndlessOcean`, `BumpWaterDynamicWaves`.

### Геймплей и вода

- Вода — плоскость `y = 0`; `waterline` юнита задаёт его плавучесть/глубину погружения; корабли/ховеры используют `MoveDef::FloatOnWater` (`speedModClass == Hover || Ship`).
- `water.damage` наносится юнитам, находящимся в воде (`IsInWater()`), с типом урона `DAMAGE_EXTSOURCE_WATER`.
- `voidWater` отключает отрисовку воды и меняет проверки видимой воды; `voidGround` — фон/прозрачность земли вне карты.

## Освещение и атмосфера

- `MapInfo::ReadAtmosphere` и `ReadLight` читают параметры из `mapinfo` (см. таблицы в [mapinfo.md](mapinfo.md)); `CSunLighting`/`ISky` инициализируются из них при загрузке карты.
- Runtime-изменение (unsynced):
  - `Spring.SetSunDirection(x,y,z[,intensity])` — меняет направление солнца и шлёт `SunChanged`; интенсивность фактически только выключает тени при `0` (комментарий в коде);
  - `Spring.SetSunLighting(tbl)` — цвета/тени/`specularExponent`;
  - `Spring.SetAtmosphere(tbl)` — `fogColor`, `skyColor`, `sunColor`, `cloudColor`, `skyAxisAngle`, `fogStart`, `fogEnd`;
  - `Spring.SetSkyBoxTexture(name)`, `Spring.SetMapRenderingParams(tbl)`.
- Динамические источники света на карте: `MaxDynamicMapLights` (по умолчанию `1`); свет может следить за юнитом/снарядом через `Spring.SetMapLightTrackingState`.
- Карта может задавать EFX-пресет звука (`sound.preset`/`sound.passfilter`), см. [audio/index.md](../audio/index.md) и [mapinfo.md](mapinfo.md).

## Пример кода

Настройка воды и проверка рендерера (иллюстрация, `PARTIAL`):

```lua
-- LuaUI/Widgets/water_probe.lua (фрагмент)
function widget:Initialize()
    local mode, name = Spring.GetWaterMode()
    Spring.Echo(("water: %s (%s)"):format(tostring(mode), tostring(name)))

    Spring.SetWaterParams({
        surfaceColor  = {0.15, 0.35, 0.55},
        surfaceAlpha  = 0.6,
        waveLength    = 0.2,
        forceRendering = true,
    })
    Spring.SetSunDirection(0.3, 0.8, 0.2, 1.0)
    Spring.Echo("draw mode:", Spring.GetMapDrawMode())
end
```

## Описание параметров

| Параметр | Где | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|---|
| `water.surfaceColor` | `mapinfo.lua` / `SetWaterParams` | float3 | `{0.75, 0.8, 0.85}` | Цвет поверхности воды | `surfaceColor = {0.2,0.4,0.6}` |
| `water.surfaceAlpha` | `mapinfo.lua` | float | `0.55` | Прозрачность поверхности | `surfaceAlpha = 0.6` |
| `water.damage` | `mapinfo.lua` | float | `0` | Урон в секунду в воде; влияет на pathfinding | `damage = 5` |
| `water.forceRendering` | `mapinfo.lua` / `SetWaterParams` | bool | `false` | Рисовать воду даже без видимой воды | `forceRendering = true` |
| `water.texture` / `foamTexture` / `normalTexture` | `mapinfo.lua` | string | `""` | Текстуры воды (fallback из `resources.lua`/`bitmaps`) | `texture = "maps/water.png"` |
| `SMFTextureStreaming` | `springsettings.cfg` | bool/int | `false` | Подгружать big-square текстуры по видимости | `SMFTextureStreaming = 1` |
| `ROAM` | `springsettings.cfg` | int | `1` | VBO ROAM (`1`) или Basic (`0`) | `ROAM = 0` |
| `GroundDetail` | `springsettings.cfg` | number | `60` | Детализация геометрии террейна | `GroundDetail = 40` |
| `AdvMapShading` | `springsettings.cfg` | bool | `true` | Продвинутое затенение карты | `AdvMapShading = true` |
| `MaxDynamicMapLights` | `springsettings.cfg` | int | `1` | Макс. динамических источников света на карте | `MaxDynamicMapLights = 2` |
| `Water` | `springsettings.cfg` | int | `1` | Режим рендера воды (0..4) | `Water = 4` |
| `SMFTexAniso` / `SSMFTexAniso` | `springsettings.cfg` | float | `4.0` | Анизотропия текстур | `SMFTexAniso = 8` |
| `splats.texScales` / `texMults` | `mapinfo.lua` | float4 | `{0.02,...}` / `{1,...}` | Масштаб и множитель сплат-текстур | `texMults = {1,1,1,1}` |
| `resources.*Tex` | `mapinfo.lua` | string | fallback | Пути к SSMF/сплат-текстурам | `resources = { detailTex = "maps/detail.png" }` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Вода не рисуется на карте без видимой воды | `forceRendering = false` и `HasVisibleWater() == false` (`voidWater`/`IsAboveWater`) | Задайте `water.forceRendering = true` или `SetWaterParams({forceRendering=true})` |
| `SetWaterParams` не меняет физику воды/уровень | Вода — плоскость `y=0`; параметры меняют только рендер/частично урон | Локальные уровни невозможны; см. [custom-terrain.md](custom-terrain.md) |
| Сплат-текстуры не видны | Задана только одна из пары `splatDetailTex`/`splatDistrTex` или нет normal-текстуры | Задайте пару detail+distr (и `splatDetailNormalTex1..4` для DNTS) |
| Override info-map вызывает предупреждение/игнорируется | Картинка не grayscale или не совпадает по размерам | Приведите размер к `mapx/2 × mapy/2` (typemap/metalmap) или `mapx/4 × mapy/4` (grassmap) |
| Текстуры земли размытые/пропадают вдали | `SMFTextureStreaming = true` держит низкий mip вдали | Отключите стриминг или проверьте настройку VRAM |
| Шейдер карты не работает | Не передан combined/deferred ID или не включён `AdvMapShading`/deferred | Проверьте `Spring.SetMapShader` и настройки deferred |
| Освещение не меняется от `SetSunDirection` | Интенсивность фактически только отключает тени при 0; для цветов используйте `SetSunLighting` | Проверьте, что вызов из unsynced-контекста |
| `Spring.SetMapSquareTexture` не действует | Поддерживаются только квадратные текстуры; имя/путь не найден | Проверьте текстуру и размер; пустое имя возвращает исходную |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - **Текстуры:** `SMFReadMap.h#L210-L239` (`MapTexture` ID), `SMFReadMap.cpp#L192-L426` (specular, splat, detail, grassShading, shadingTex, normalsTex, lightEmission, parallax, skyReflect), `SMFReadMap.cpp#L998-L1027` (`SetLuaTexture`), `LuaUnsyncedCtrl.cpp#L2141-L2158` (`SetMapShadingTexture`).
    - **Сплаты:** `SMFReadMap.cpp#L249-L324`, `MapInfo.cpp#L176-L183` (`splats.texScales/texMults`), `LuaUnsyncedCtrl.cpp#L4308-L4370` (`SetMapRenderingParams`).
    - **Тайлы:** `SMFReadMap.h#L179-L184` (`bigSquareSize=128`, `bigTexSize=1024`), `SMFGroundTextures.cpp#L105-L182` (тайлы), `#L342-L457` (стриминг, `SetMapSquareTexture`), `LuaUnsyncedRead.cpp#L3041-L3085` (`GetMapSquareTexture`).
    - **Info-map'ы:** `SMFMapFile.cpp#L193-L235`, `SMFReadMap.cpp#L924-L970` (override-картинки, размеры/fallback), `LuaUnsyncedRead.cpp#L3010-L3036` (`GetMapDrawMode`).
    - **Рендер террейна:** `SMFGroundDrawer.cpp#L29-L134` (`ROAM`, `GroundDetail`, `AdvMapShading`, deferred/combined, события, `MaxDynamicMapLights`), `MapRendering.cpp#L19-L29`.
    - **Вода:** `IWater.cpp#L27-L136` (режимы 0..4, fallback по GL), `WaterRendering.cpp#L19-L62` (копия `mapInfo->water`), `LuaUnsyncedCtrl.cpp#L4640-L4882` (`SetWaterParams`), `BumpWater.cpp#L45-L56` (настройки), `ReadMap.cpp#L920-L921` (`HasVisibleWater`), `Unit.cpp#L1293-L1308` (`water.damage`).
    - **Свет/атмосфера:** `MapInfo.cpp#L128-L226` (`ReadAtmosphere`/`ReadLight`), `LuaUnsyncedCtrl.cpp#L4154-L4305` (`SetSunLighting`/`SetAtmosphere`/`SetSunDirection`), `LuaUnsyncedCtrl.cpp#L1934-L1968` (`SetMapLightTrackingState`), `SMFGroundDrawer.cpp#L42-L44` (`MaxDynamicMapLights`).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Map/SMF/SMFReadMap.cpp/.h`, `SMFGroundTextures.cpp`, `SMFGroundDrawer.cpp`, `SMFRenderState.cpp`, `rts/Map/SMF/SMFMapFile.cpp`, `rts/Map/MapInfo.cpp`, `rts/Map/ReadMap.cpp`, `rts/Rendering/Env/*`, `rts/Lua/LuaUnsyncedCtrl.cpp`, `LuaUnsyncedRead.cpp`; ссылки на строки — в C++-блоке выше.

    Статус: устройство и значения — `VERIFIED_SOURCE`; пример — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedRead.cpp#L8113-L8125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8113-L8125)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L1934-L1968`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1934-L1968)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L2012-L2041`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2012-L2041)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L2044-L2101`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2044-L2101)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L2141-L2158`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2141-L2158)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L4154-L4219`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4154-L4219)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L4222-L4239`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4222-L4239)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L4241-L4305`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4241-L4305)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L4308-L4370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4308-L4370)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L4640-L4882`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4640-L4882)
    - [`rts/Lua/LuaUnsyncedRead.cpp#L2917-L2928`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2917-L2928)
    - [`rts/Lua/LuaUnsyncedRead.cpp#L3010-L3036`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3010-L3036)
    - [`rts/Lua/LuaUnsyncedRead.cpp#L3041-L3085`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3041-L3085)
    - [`rts/Map/Ground.h#L23-L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38)
    - [`rts/Map/MapInfo.cpp#L128-L226`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L128-L226)
    - [`rts/Map/MapInfo.cpp#L176-L183`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L176-L183)
    - [`rts/Map/MapInfo.cpp#L394-L402`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L394-L402)
    - [`rts/Map/ReadMap.cpp#L920-L921`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L920-L921)
    - [`rts/Map/ReadMap.h#L123-L127`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L123-L127)
    - [`rts/Map/ReadMap.h#L46-L65`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L46-L65)
    - [`rts/Map/SMF/SMFGroundDrawer.cpp#L118-L134`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L118-L134)
    - [`rts/Map/SMF/SMFGroundDrawer.cpp#L29-L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L29-L75)
    - [`rts/Map/SMF/SMFGroundDrawer.cpp#L42-L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L42-L44)
    - [`rts/Map/SMF/SMFGroundDrawer.cpp#L46-L61`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L46-L61)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L342-L432`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L342-L432)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L435-L457`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L435-L457)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L459-L501`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L459-L501)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L46-L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L46-L47)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L590-L628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L590-L628)
    - [`rts/Map/SMF/SMFMapFile.cpp#L193-L235`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L193-L235)
    - [`rts/Map/SMF/SMFReadMap.cpp#L120-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L120-L125)
    - [`rts/Map/SMF/SMFReadMap.cpp#L192-L209`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L192-L209)
    - [`rts/Map/SMF/SMFReadMap.cpp#L211-L219`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L211-L219)
    - [`rts/Map/SMF/SMFReadMap.cpp#L221-L228`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L221-L228)
    - [`rts/Map/SMF/SMFReadMap.cpp#L230-L237`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L230-L237)
    - [`rts/Map/SMF/SMFReadMap.cpp#L239-L246`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L239-L246)
    - [`rts/Map/SMF/SMFReadMap.cpp#L249-L296`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L249-L296)
    - [`rts/Map/SMF/SMFReadMap.cpp#L252-L257`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L252-L257)
    - [`rts/Map/SMF/SMFReadMap.cpp#L259-L278`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L259-L278)
    - [`rts/Map/SMF/SMFReadMap.cpp#L280-L296`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L280-L296)
    - [`rts/Map/SMF/SMFReadMap.cpp#L298-L324`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L298-L324)
    - [`rts/Map/SMF/SMFReadMap.cpp#L328-L342`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L328-L342)
    - [`rts/Map/SMF/SMFReadMap.cpp#L345-L357`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L345-L357)
    - [`rts/Map/SMF/SMFReadMap.cpp#L360-L382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L360-L382)
    - [`rts/Map/SMF/SMFReadMap.cpp#L385-L401`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L385-L401)
    - [`rts/Map/SMF/SMFReadMap.cpp#L45-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L45-L46)
    - [`rts/Map/SMF/SMFReadMap.cpp#L77-L80`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L77-L80)
    - [`rts/Map/SMF/SMFReadMap.cpp#L924-L970`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L924-L970)
    - [`rts/Map/SMF/SMFReadMap.cpp#L933-L966`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L933-L966)
    - [`rts/Map/SMF/SMFReadMap.cpp#L980-L995`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L980-L995)
    - [`rts/Map/SMF/SMFReadMap.cpp#L998-L1027`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L998-L1027)
    - [`rts/Map/SMF/SMFReadMap.h#L179-L184`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.h#L179-L184)
    - [`rts/Map/SMF/SMFReadMap.h#L210-L212`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.h#L210-L212)
    - [`rts/Map/SMF/SMFReadMap.h#L210-L239`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.h#L210-L239)
    - [`rts/Map/SMF/SMFReadMap.h#L216-L225`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.h#L216-L225)
    - [`rts/Rendering/Env/BumpWater.cpp#L303-L304`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/BumpWater.cpp#L303-L304)
    - [`rts/Rendering/Env/BumpWater.cpp#L45-L56`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/BumpWater.cpp#L45-L56)
    - [`rts/Rendering/Env/IWater.cpp#L27-L33`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/IWater.cpp#L27-L33)
    - [`rts/Rendering/Env/IWater.cpp#L58-L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/IWater.cpp#L58-L136)
    - [`rts/Rendering/Env/MapRendering.cpp#L19-L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/MapRendering.cpp#L19-L29)
    - [`rts/Rendering/Env/WaterRendering.cpp#L19-L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/WaterRendering.cpp#L19-L62)
    - [`rts/Sim/MoveTypes/MoveDefHandler.h#L98`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L98)
    - [`rts/Sim/Units/Unit.cpp#L1293-L1308`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1293-L1308)
    - [`rts/Sim/Units/Unit.cpp#L1788-L1795`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1788-L1795)

## Связанные материалы

- [maps/index.md](index.md) — обзор карт.
- [heightmap-terrain.md](heightmap-terrain.md) — высоты, уклоны, вода как плоскость.
- [smf-format.md](smf-format.md) — формат SMF/SMT (tiles, minimap).
- [mapinfo.md](mapinfo.md) — поля `water`, `lighting`, `atmosphere`, `resources`, `smf`.
- [maps/performance.md](performance.md) — VRAM текстур и стриминг.
- [audio/index.md](../audio/index.md) — EFX-пресет карты.

## Следующий шаг

[Формат SMF/SMT →](smf-format.md)
