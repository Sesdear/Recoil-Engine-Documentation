# Уровень 3: настройки движка и modrules

Какие параметры Recoil Engine 2026.11.11 реально влияют на производительность и
как их менять. Полный список из 347 переменных — в
[../configuration/engine-config.md](../configuration/engine-config.md) и
`inventory/runtime/configs.json` (`../../inventory/runtime/configs.json`).
Порядок источников и запись `springsettings.cfg` — в
[../configuration/springsettings.md](../configuration/springsettings.md).

> Численные значения ниже — значения по умолчанию/диапазоны из исходников, а не
> результаты измерений. Реальные замеры не проводились; эффект конкретной
> настройки зависит от сцены (`PARTIAL`).

## Как движок выбирает значение

`ConfigHandlerImpl` строит стек источников (первый имеет приоритет):

1. overlay (изменения, не сохраняемые на диск);
2. `SafemodeConfigSource`, если включён `--safemode`;
3. записываемый файл (`springsettings.cfg` в writable data-dir или файл
   `--config`);
4. остальные read-only файлы конфигурации из data-dir;
5. `DedicatedConfigSource` в dedicated-сборке;
6. `HeadlessConfigSource` в headless-сборке;
7. `DefaultConfigSource` (значения по умолчанию).

Источник: [`ConfigHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L90-L127).
При чтении значение приводится к типу и ограничивается `minimum/maximum`
(`ConfigVariableTypedMetaData::Clamp`,
[`ConfigVariable.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.h#L120-L140)).

## Ключевые группы настроек

### Потоки и CPU

| Ключ | Тип / default | safemode | Что делает | Источник |
|---|---|---|---|---|
| `WorkerThreadCount` | int `-1` | `0` | Число воркеров ThreadPool, **включая главный поток**; `-1` — авто (`Threading::GetOptimalThreadCount`) | [`ThreadPool.cpp:44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L44), [`ThreadPool.cpp:80-104`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L80-L104) |
| `ThreadPinPolicy` | int `1` | `0` | Привязка потоков к CPU: 0 off, 1 system default, 2 exclusive performance core, 3 share performance cores | [`Threading.cpp:50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Threading.cpp#L50) |
| `SetCoreAffinity` | unsigned `0` | `1` | Битовая маска ядер для главного потока | [`SpringApp.cpp:111`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L111) |
| `PathingThreadCount` | int `0` | `1` | Потоки QTPFS; `0` = число логических ядер | [`QTPFS/PathManager.cpp:64`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L64), [`PathManager.cpp:126-130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L126-L130) |

### Память и загрузка

| Ключ | Тип / default | Что делает | Источник |
|---|---|---|---|
| `UseLuaMemPools` | bool `1` | Использовать пулы памяти Lua VM | [`SpringApp.cpp:113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L113) |
| `TextureMemPoolSize` | unsigned `512` | Пул памяти для `Bitmap` (`0` — отключить) | [`SpringApp.cpp:112`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L112) |
| `VFSCacheArchiveFiles` | bool `1` | Кэшировать файлы архивов в памяти (`BufferedArchive`) | [`GlobalConfig.cpp:68`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L68) |
| `PreloadModels` | bool `1` | Предзагружать модели | [`WorldDrawer.cpp:56`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L56) |
| `LoadingMT` | int `0` | Экспериментальная загрузка в отдельном потоке; в описании предупреждение о глитчах/крашах/дедлоках | [`LoadScreen.cpp:46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L46) |

### Графика и рендер

| Ключ | Тип / default | safemode | Влияние | Источник |
|---|---|---|---|---|
| `ROAM` | int `1` | — | ROAM-меш террейна (0 — выключить) | [`SMFGroundDrawer.cpp:53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L53) |
| `Water` | int `1` | `0` | 0 basic, 1 reflective, 2 reflective+refractive, 3 dynamic, 4 bumpmapped | [`IWater.cpp:27`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/IWater.cpp#L27) |
| `BumpWaterReflection` / `Refraction` / `TexSizeReflection` | int `1` / `1` / `512` | — | Качество bump-water; `0` отключает соответствующую часть | [`BumpWater.cpp:45-47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/BumpWater.cpp#L45-L47) |
| `Shadows` | int `2` | `-1` | `-1` force off, 0 off, 1 full, 2 fast (без террейна) | [`ShadowHandler.cpp:32`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.cpp#L32) |
| `ShadowMapSize` | int `2048` | — | Разрешение карты теней | [`ShadowHandler.cpp:33`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.cpp#L33) |
| `GrassDetail` | int `7` | — | Детализация травы (`0` в headless) | [`GrassDrawer.cpp:37`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/GrassDrawer.cpp#L37) |
| `MSAALevel` | int `0` | — | Число сэмплов MSAA | [`GlobalRendering.cpp:63`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L63) |
| `VSync` | int `-1` | — | `-N` adaptive, `+N` standard, `0` off | [`VerticalSync.cpp:19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/VerticalSync.cpp#L19) |
| `Fullscreen`, `WindowBorderless`, `XResolution*`, `YResolution*` | bool/int | — | Режим окна и разрешение | [`GlobalRendering.cpp:84-95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L84-L95) |
| `MaxParticles` | int `10000` | — | Максимум частиц | [`ProjectileHandler.cpp:49`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L49) |
| `MaxTextureAtlasSizeX/Y` | int `4096` | — | Максимальный размер атласов | [`TextureAtlas.cpp:25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureAtlas.cpp#L25) |
| `UseShaderCache` | bool `1` | — | Кэширование скомпилированных шейдеров | [`Shader.cpp:40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp#L40) |
| `AllowDeferredMapRendering`, `AllowDeferredModelRendering`, `AllowCombinedMapRendering` | bool `0` | `0` | Deferred-буферы карты/моделей; combined-проход рисует карту один раз при включённом deferred map | [`SMFGroundDrawer.cpp:47-48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L47-L48), [`LuaObjectDrawer.cpp:31`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/LuaObjectDrawer.cpp#L31) |
| `ProjectileDrawThreadedFill` | bool `1` | `0` | Генерация геометрии частиц в ThreadPool | [`ProjectileDrawer.cpp:50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Particles/ProjectileDrawer.cpp#L50) |
| `ProjectileDrawReuseWaterPasses` | bool `1` | `0` | Переиспользование геометрии частиц для водных проходов | [`ProjectileDrawer.cpp:51`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Particles/ProjectileDrawer.cpp#L51) |
| `NanoParticlesGL4` | bool `0` | `0` | Нативные шейдерные нано-частицы вместо биллбордов | [`NanoParticleConfig.cpp:13`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/NanoParticles/NanoParticleConfig.cpp#L13) |
| `ShowFPS` | bool `0` | — | Показ FPS | [`Game.cpp:148`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L148) |

Дополнительные визуальные ключи: `GroundDecals`, `LODScaleShadow`,
`GroundLODScaleReflection/Refraction/TerrainReflection`, `UnitTransparency`,
`MiniMapRefreshRate`, `TooltipOutlineFont`, `NanoParticlesUpdateLuaUI` — см.
`inventory/runtime/configs.json` (`../../inventory/runtime/configs.json`) и
сгенерированный справочник.

### Lua и GC

- `LuaGarbageCollectionMemLoadMult` (float, default `1.33`, диапазон 1–100) —
  как загрузка памяти ускоряет запуск GC.
- `LuaGarbageCollectionRunTimeMult` (float, default `5`, минимум 1) — сколько
  миллисекунд GC может работать за цикл
  ([`LuaHandle.cpp:75-76`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L75-L76)).
- `LuaShaders` (bool default 1, safemode 0) — разрешить Lua-шейдеры.
- `UseLuaMemPools`, `system.LuaAllocLimit` modrule (см. ниже).

### Сеть, догон и баланс sim/draw

| Ключ | Default | Смысл | Источник |
|---|---|---|---|
| `MinDrawFPS` | `2` | Минимум отрисованных кадров в секунду; для этого sim может задерживаться | [`GlobalConfig.cpp:73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L73) |
| `MinSimDrawBalance` | `0.15` | Минимальная доля времени sim, резервируемая для отрисовки | [`GlobalConfig.cpp:72`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L72) |
| `UseNetMessageSmoothingBuffer` | `true` | Буфер сетевых пакетов (снижает джиттер, добавляет фиксированный лаг) | [`GlobalConfig.cpp:65`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L65) |
| `LinkOutgoingBandwidth` / `LinkIncomingSustainedBandwidth` / `LinkIncomingPeakBandwidth` | `65536` / `2048` / `32768` | Лимиты полосы (байт/с) | [`GlobalConfig.cpp:38-46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L38-L46) |
| `LinkIncomingMaxPacketRate` / `LinkIncomingMaxWaitingPackets` | `64` / `512` | Лимит пакетов/с и очереди на пользователя | [`GlobalConfig.cpp:48-53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L48-L53) |
| `InitialNetworkTimeout` / `NetworkTimeout` / `ReconnectTimeout` | `30` / `120` / `15` | Таймауты соединения (сек) | [`GlobalConfig.cpp:16-29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L16-L29) |
| `NetworkLossFactor` | `0` | Фактор потерь/повторов (применяется при создании соединения) | [`GlobalConfig.cpp:11-14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L11-L14) |

Часть этих параметров применяется **на лету**: `GlobalConfig::InitConfigNotify`
подписан на сетевые/балансовые ключи, а PR 3547 перечисляет живые настройки
(сеть, звук, камера, часть UI/рендера); доступность помечается
`Engine.FeatureSupport.liveConfigChanges` (сейчас `1`)
([`GlobalConfig.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L112-L164),
[`doc/pr-changelogs/3547.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/pr-changelogs/3547.md),
[`LuaConstEngine.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L49-L83)).

### Шрифты и логи

- `UseFontConfigSystemFonts` (1), `FontConfigSearchAttributes` (1) — поиск
  системных шрифтов и атрибутов; последнее описание прямо предупреждает о
  «nontrivial performance cost»; `FontConfigApplySubstitutions` (1, помечено
  `[EXPERIMENTAL]` в описании), `MaxFontTries` (5), `MaxPinnedFonts` (10)
  ([`SpringApp.cpp:115-120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L115-L120)).
- `LogSections` (comma-separated `Section[:level]`), `LogFlushLevel` (50),
  `LogRepeatLimit` (0 = без лимита), `RotateLogFiles` (0) — см.
  [../debugging/logging.md](../debugging/logging.md).

### Устаревшие ключи

`UnitLodDist` (LOD удалён), `UseVBO`, `UsePBO`, `AdvSky`,
`AdvUnitShading`, `BumpWaterOcclusionQuery`, `BumpWaterUseUniforms` помечены
`deprecated` в `inventory/runtime/configs.json`; не используйте их в новых
конфигурациях. Некоторые из них удалены/перестали действовать (см.
[../migration/from-spring.md](../migration/from-spring.md)).

## Modrules (`gamedata/modrules.lua`)

Modrules читаются один раз при инициализации `CModInfo::Init` из
`gamedata/modrules.lua` (VFS-режим `MOD_BASE`, `SPRING_VFS_ZIP`), значения
глобальны на матч и синхронизируемы; ошибки загрузки теперь приводят к
ошибке/попапу (changelog 2026.07). Полный справочник — в
[../configuration/modrules.md](../configuration/modrules.md).

Ключевые для производительности:

| Modrule | Default | Ограничения/смысл | Источник |
|---|---|---|---|
| `system.pathFinderSystem` | `0` (`HAPFS_TYPE`) | `-1` NOP, `0` HAPFS, `1` QTPFS | [`ModInfo.cpp:125-148`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L125-L148) |
| `system.pfRepathDelayInFrames` | `60` | clamp 0–300 | [`ModInfo.cpp:402`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L402) |
| `system.pfRepathMaxRateInFrames` | `150` | clamp 0–3600 | [`ModInfo.cpp:403`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L403) |
| `system.pfUpdateRateScale` | `1.0` | масштаб частоты обновления | [`ModInfo.cpp:127-128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L127-L128) |
| `system.qtMaxNodesSearched` | `8192` | минимум 1024 | [`ModInfo.cpp:133-134`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L133-L134) |
| `system.qtMaxNodesSearchedRelativeToMapOpenNodes` | `0.25` | минимум 0 | [`ModInfo.cpp:135-136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L135-L136) |
| `system.qtRefreshPathMinDist` | `512` | минимум 0 | [`ModInfo.cpp:134-135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L134-L135) |
| `system.enableSmoothMesh` | `true` | сглаженный меш высот | [`ModInfo.cpp:137-139`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L137-L139) |
| `system.smoothMeshResDivider` / `smoothMeshSmoothRadius` | `2` / `40` | минимум 1 | [`ModInfo.cpp:139-141`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L139-L141) |
| `system.quadFieldQuadSizeInElmos` | `128` | степень двойки, clamp 8–1024 | [`ModInfo.cpp:392-413`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L392-L413) |
| `system.LuaAllocLimit` | `1536` MiB | общий лимит Lua | [`ModInfo.cpp:211-212`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L211-L212) |
| `movement.unitQuadPositionUpdateRate` | `3` | clamp 1–15; меньше — точнее и дороже | [`ModInfo.cpp:413`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L413) |
| `movement.groundUnitCollisionAvoidanceUpdateRate` | `3` | clamp 1–15 | [`ModInfo.cpp:401`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L401) |
| `guard.guardMovingIntervalMultiplier` | `0.0` | меньше — точнее, дороже | [`ModInfo.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.h#L80-L90) |
| `sensors.los.losMipLevel` / `airMipLevel` / `radarMipLevel` | `1` / `1` / `2` | проверяются границы; воздушный mip до 30 | [`ModInfo.cpp:369-386`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L369-L386) |

## Как найти все параметры

- CLI: `./spring --list-config-vars` печатает JSON с метаданными всех
  `CONFIG(...)` (347 в 2026.11.11; [`ConfigVariable.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.cpp#L137-L150)).
- Lua (unsynced): `Spring.GetConfigParams()` возвращает массив `Configuration`
  (`name`, `type`, `defaultValue`, `minimumValue`, `maximumValue`,
  `safemodeValue`, `declarationFile`, `declarationLine`, `readOnly` и др.)
  ([`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4901-L4975)).
- Сгенерированная документация: [../configuration/engine-config.md](../configuration/engine-config.md).
- Значения по умолчанию для сборки 2026.11.11: `inventory/runtime/configs.json` (`../../inventory/runtime/configs.json`).

## Пример фрагмента `springsettings.cfg`

```ini
# Комментарии начинаются с #
WorkerThreadCount = 0
ThreadPinPolicy = 1
Water = 1
Shadows = 2
GrassDetail = 4
UseShaderCache = 1
LogSections = VFS:30,ArchiveScanner:30,Model:30
```

Ключи и значения записываются как `key = value`; парсер обрезает пробелы и
поддерживает комментарии `#` ([`ConfigSource.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigSource.cpp#L106-L151)).

## Ограничения и предупреждения

- Настройки рендера не влияют на headless-сборку (`headlessValue` для многих
  ключей — `0`/`-1`), но могут существенно влиять на обычную.
- Не меняйте настройки, влияющие на синхронизируемую логику, в середине
  мультиплеерного матча без проверки: `Engine.FeatureSupport.liveConfigChanges`
  описывает только специально поддержанные live-настройки.
- Изменение `modrules` — это изменение правил матча; оно должно быть одинаковым
  у всех участников и меняет воспроизводимость реплеев.

## Типичные ошибки

| Ошибка | Последствия | Как правильно |
|---|---|---|
| Менять `WorkerThreadCount` без учёта, что он включает главный поток | Ожидаете N воркеров, получаете N−1 | Учитывайте `GetNumThreads() = workerThreads.size() + 1` |
| Ставить `WorkerThreadCount=0` и ждать исчезновения всех потоков | `SetThreadCount(0)` после clamp к `1` оставляет только главный поток (`HasThreads()==false`), но сервисные потоки (`netcode`, `audio`, `heartbeat`, ...) продолжают работать | Помните, что `0` отключает только воркеров ThreadPool; для сборки без ThreadPool нужен `DEDICATED`/без `THREADPOOL` |
| Менять `modrules` в середине сетевого матча или у части игроков | Разные правила → desync/несовместимость реплеев | `modrules` читаются один раз при загрузке; одинаковы у всех |
| Ожидать live-применения всех ключей | Часть настроек применяется только при создании соединения/перезапуске | Сверяйте `Engine.FeatureSupport.liveConfigChanges` и `ConfigNotify` |
| Использовать устаревшие ключи (`UnitLodDist`, `UseVBO`, `UsePBO`, ...) | Помечены `deprecated`, часть не действует | Убирайте из конфигурации; см. [../migration/from-spring.md](../migration/from-spring.md) |
| Менять настройки рендера и ждать эффекта в headless | В headless значения часто `0`/`-1` | Тестируйте на графической сборке |
| Полагаться на `FontConfigSearchAttributes` как бесплатную настройку | Описание предупреждает о «nontrivial performance cost» | Отключайте, если системные шрифты не нужны |

## Связанные материалы

- [../configuration/springsettings.md](../configuration/springsettings.md),
  [../configuration/modrules.md](../configuration/modrules.md)
- [../configuration/engine-config.md](../configuration/engine-config.md),
  [../configuration/commands.md](../configuration/commands.md)
- [level2-lua.md](level2-lua.md), [profiling.md](profiling.md)

## Следующий шаг

Перейдите к архитектуре игровой логики: [Уровень 4: архитектура игры](level4-architecture.md).

??? info "Источники и проверка достоверности"

    `inventory/runtime/configs.json` (снимок `--list-config-vars` 2026.11.11) и
    исходники pinned commit, указанные в таблицах. Статус: `VERIFIED_SOURCE` для
    значений/мест объявления; эффекты на производительность — `PARTIAL` (не
    измерялись). Численные значения — значения по умолчанию/диапазоны из исходников,
    а не результаты измерений.
