# Частицы, CEG и декали

**Статус:** `VERIFIED_SOURCE` по `ExplosionGenerator.*`, `Particles/ProjectileDrawer.*`, `Decals/GroundDecalHandler.*`, `LuaUnsyncedCtrl/Read.cpp`, `doc/site/content/articles/ceg-operators.markdown`; в движке не запускалось (`PARTIAL`).

## CEG (Custom Explosion Generator)

### Где определяются

- `gamedata/explosions.lua` — таблицы эффектов; `gamedata/explosion_alias.lua` — алиасы классов снарядов (`projectiles`), использующиеся в `class` и именах spawn-таблиц ([ExplosionGenerator.cpp:208-235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExplosionGenerator.cpp#L208-L235)).
- Ссылка на CEG:
  - `WeaponDef`: `explosionGenerator = "custom:<tag>"` (impact), `bounceExplosionGenerator`, `cegTag = "<tag>"` (trail; без префикса `custom:`, см. [WeaponDef.cpp:282-284](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L282-L284));
  - `Spring.SetProjectileCEG(projectileID, ceg_name)` — назначить CEG снаряду;
  - стандартный CEG `CStdExplosionGenerator` (id 0) — захардкоженные эффекты; `custom:<tag>` → `CCustomExplosionGenerator`; fallback id 1 ([ExplosionGenerator.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExplosionGenerator.h)).
- Каждая таблица CEG содержит spawn-таблицы; служебные ключи `groundflash` и `filename` пропускаются при парсинге spawn'ов ([ExplosionGenerator.cpp:960-975](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExplosionGenerator.cpp#L960-L975)).

### Формат spawn-таблицы

```lua
return {
  ["filename"] = "my_explosions.lua", -- обязательный служебный ключ для LoadTDFs
  ["custom:my_boom"] = {
    filename = "my_explosions.lua",
    groundflash = { color = {1, 0.5, 0.2}, ttl = 10, circleAlpha = 0.8, flashSize = 60, flashAlpha = 0.9, circleGrowth = 8 },
    smoke = {
      class = "CSmokeProjectile", -- или имя из explosion_alias.lua
      count = 5,
      ground = true, water = true, air = true,
      unit = false, nounit = true,
      properties = {
        color = "0.2 0.2 0.2",
        size = "10 + 5 * i",
        ttl = "30",
        speed = "1, 2, 3",
      },
    },
  },
}
```

- `class` резолвится через `ClassAliasList` (`explosion_alias.lua`) и `CExpGenSpawnable::GetSpawnableID(className)`; неизвестный класс → warning и пропуск spawn'а ([ExplosionGenerator.cpp:983-989](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExplosionGenerator.cpp#L983-L989)). Список классов/алиасов — таблицы `CExpGenSpawnable::GetSpawnableID`/`ClassAliasList` в исходниках и [ceg-operators.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/ceg-operators.markdown); попытка снять дамп `spring --list-ceg-classes` в проверочном бинарнике 2026.11.11 дала segfault (`inventory/runtime/ceg-classes-error.txt`, см. [../getting-started/cli.md](../getting-started/cli.md)).
- `count` (default 1), `properties` — поля spawnable-класса; значения могут быть числами, строками с операторами CEG (арифметика, `rand`, `damage`, `index`, `dir`, `sawtooth`, `discrete`, `sine`, ...), см. [ceg-operators.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/ceg-operators.markdown). Неизвестное поле → warning.
- Флаги видимости spawn'а (`CEG_SPWF_*`, [ExplosionGenerator.cpp:60-77](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExplosionGenerator.cpp#L60-L77)):
  `ground`, `water`, `voidground`, `voidwater`, `air`, `underwater`, `unit` (только при попадании в юнит), `nounit` (без юнита), `shield`, `intercepted`; `properties.alwaysvisible` → `CEG_SPWF_ALWAYS_VISIBLE`. Видимость по высоте/типу поверхности определяется `GetFlagsFromHeight`; если взрыв под землёй/не проходит фильтр — CEG не спавнится ([ExplosionGenerator.cpp:79-120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExplosionGenerator.cpp#L79-L120)).
- `animparams` — сокращение: если задан `animparams`, он копируется в отсутствующие `animparams1..4` ([ExplosionGenerator.cpp:1010-1030](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExplosionGenerator.cpp#L1010-L1030)).
- Ground flash: поле `groundflash` (`color`, `ttl`, `circleAlpha`, `flashSize`, `flashAlpha`, `circleGrowth`) обрабатывается отдельно `GroundFlashInfo`; при `ttl <= 0` игнорируется.

### Рендер частиц (`CProjectileDrawer`)

- Атласы: `textureAtlas` (`$explosions`) и `groundFXAtlas` (`$groundfx`), см. [texture-atlases.md](../textures/texture-atlases.md). Имена текстур задаются в `gamedata/resources.lua`: `graphics.projectileTextures`, `graphics.smoke`, `graphics.groundfx` (и `gamedata/resources_map.lua` для карты); файлы в `bitmaps/`.
- Типы частиц/снарядов: `CSmokeProjectile`, `CHeatCloudProjectile`, `CExploSpikeProjectile`, `CSpherePartProjectile`, `CFlareProjectile`, `CBeamLaser`, `CLaserProjectile`, `CPlasmaProjectile`, `CTorpedoProjectile`, `CWakeProjectile`, `CBubbleProjectile`, `CSimpleParticleSystem`, `CSmokeTrailProjectile`, `CGeoSquareProjectile`, `CExploSpikeProjectile`, `CDirtProjectile`, `CFireProjectile`, `CShockFront`, `CNanoProjectile`, `CExpGenSpawner`, `CPieceProjectile`, `CFlyingPiece` и др. (см. каталог `rts/Rendering/Env/Particles/Classes` в исходниках движка).
- Конфиги (ProjectileDrawer.cpp:48-51):
  - `SoftParticles` (default 1) — смягчение частиц на краях пересечения с геометрией;
  - `ProjectileReflectionMinRadius` (default 0.0) — частицы с draw radius меньше порога (elmo) не рисуются в water reflection (экономия);
  - `ProjectileDrawThreadedFill` (default true) — генерация геометрии alpha-частиц в `ThreadPool` с сохранением порядка; потокобезопасные типы — на рендер-потоке;
  - `ProjectileDrawReuseWaterPasses` (default true) — переиспользование геометрии ниже-водного прохода для выше-водного.
- NVIDIA/GL4 native nano particles: `NanoParticlesGL4` (default false), `NanoParticlesNoGeometryShader`, `NanoParticlesRate`, `NanoParticlesHoming`, `NanoParticlesGroundClamp`, `NanoParticlesReclaimBurst`, `NanoParticlesTargetLostFade`, `NanoParticlesUpdateLuaUI`, `NanoParticlesUpdateLuaUISampleRate`; шейдеры `NanoParticle*` в `shaders/GLSL` (changelog 2026-09; исходник `Rendering/Env/NanoParticles/`).
- Alpha-частицы рисуются в `DrawAlphaObjects` (ниже/выше воды с clip plane 3, в reflection/refraction проходах — `projectileDrawer->DrawAlpha(...)`); opaque частицы/лазеры — в `DrawOpaqueObjects` после моделей (`projectileDrawer->DrawOpaque(false)`). В `ProjectileDrawer::Draw*` вызывается `DrawWorldPreParticles(drawAboveWater, drawBelowWater, drawReflection, drawRefraction)` ([ProjectileDrawer.cpp:945](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Particles/ProjectileDrawer.cpp#L945)).
- Текстуры/атласы используют `GL_TEXTURE_2D_ARRAY` при нескольких страницах (шейдер с `USE_TEXTURE_ARRAY`), что позволяет индексировать слой `pageNum`.

## Декали (ground decals)

### Регистрация текстур

`CGroundDecalHandler` ([GroundDecalHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Decals/GroundDecalHandler.h), [GroundDecalHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Decals/GroundDecalHandler.cpp)):

- Конфиги: `GroundDecals` (default true, задаётся в [IGroundDecalDrawer.cpp:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/IGroundDecalDrawer.cpp#L18)) — включить/выключить весь декаль-рендерер (при выключении `NullGroundDecalDrawer`); `HighQualityDecals` (default false) — MSAA-подход для качества декалей, реально включается только при `MSAALevel > 0` (`highQuality = config && msaaLevel > 0`).
- Источники:
  1. `gamedata/resources.lua` → `graphics.decals` (массив строк относительно `bitmaps/`): каждая запись `foo.dds` (или `decals/01_somedecal.dds`) регистрируется как `maindecal_<i>` (текстура) и `normdecal_<i>` (нормаль); нормаль ищется как `<basename>_normal<ext>` (например `01_somedecal_normal.dds`) ([GroundDecalHandler.cpp:205-355](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Decals/GroundDecalHandler.cpp#L205-L355));
  2. `graphics.scars` → `mainscar_<i>`/`normscar_<i>` (шрамы взрывов; fallback на `bitmaps/scars/scar?.*`);
  3. `UnitDef`/`FeatureDef` `decalDef` (`groundDecalTypeName` и нормаль `_normal`, `useGroundDecal`, `groundDecalSizeX/Y`, `groundDecalDecaySpeed`) — текстуры для plate/track-декалей;
  4. все файлы из `bitmaps/tracks/` — треки/отпечатки: основная субтекстура получает имя `basename` в нижнем регистре, нормаль — субтекстура `<basename>_norm`, при этом файл нормали ищется как `<basename>_normal.<ext>` ([GroundDecalHandler.cpp:345-360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Decals/GroundDecalHandler.cpp#L345-L360)).
- Атлас: `CTextureRenderAtlas` (рендерит текстуры в атлас через FBO/шейдер; см. [TextureRenderAtlas.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureRenderAtlas.h)); в Lua-шейдерах/ссылках доступен как `$decals` (`LUATEX_DECALS_ATLAS`, `groundDecals->GetTexID()`).
- `Spring.GetGroundDecalTextures(filter?, addFilenames?)`: возвращает имена текстур атласа (`maindecal_N`, `normdecal_N`, ...), при `filter` true/false — только основные/только нормали; второй возвращаемый массив имён файлов при `addFilenames=true` ([LuaUnsyncedRead.cpp:5217-5285](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5217-L5285)).
- Ошибка загрузки текстуры декали → предупреждение в лог; отсутствующая текстура в `SetGroundDecalTexture` даёт невидимый/некорректный результат.

### Пример регистрации (`gamedata/resources.lua`)

```lua
return {
  graphics = {
    decals = {
      "decals/01_somedecal.dds", -- maindecal_1; нормаль decals/01_somedecal_normal.dds -> normdecal_1
      "decals/02_other.dds",     -- maindecal_2; нормаль decals/02_other_normal.dds   -> normdecal_2
    },
  },
}
```

### Lua API декалей

Функции ниже (кроме отдельно отмеченных) — unsynced (`LuaUnsyncedCtrl.cpp`/`LuaUnsyncedRead.cpp`); ID декали — `DecalID` (число), см. [LuaUnsyncedCtrl.cpp:326-340, 4980-5340](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4980-L5340) и [LuaUnsyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp):

- `Spring.CreateGroundDecal()` → `decalID` или `nil`.
- `Spring.DestroyGroundDecal(decalID)`.
- `Spring.SetGroundDecalPosAndDims(id, midX?, midZ?, sizeX?, sizeZ?, projCubeHeight?)`: `sizeX`/`sizeZ` — полуразмеры от центра до края (полная ширина = `2*sizeX`), `projCubeHeight` по умолчанию `sqrt(sizeX² + sizeZ²)`; `Spring.SetGroundDecalQuadPosAndHeight(id, posTL?, posTR?, posBR?, posBL?, projCubeHeight?)` — произвольный четырёхугольник (пары `x,z`).
- `Spring.SetGroundDecalRotation(id, rot?)` (радианы; random при nil).
- `Spring.SetGroundDecalTexture(id, textureName, isMainTex?)`: **фактически** `isMainTex` по умолчанию `false` (нормаль/glow; в doc-аннотации ошибочно указано `true`) — передавайте `true` для основной текстуры и `false` для `normdecal_*`/`normscar_*`/`*_norm`; текстура должна быть в атласе декалей. Возвращает `boolean`.
- `Spring.SetGroundDecalTextureParams(id, texWrapDistance?, texTraveledDistance?)` — повтор текстуры для длинных треков.
- `Spring.SetGroundDecalAlpha(id, alpha?, alphaFalloff?)` — alpha 0..1, затухание в секунду.
- `Spring.SetGroundDecalNormal(id, nx?, ny?, nz?)` — нормаль проекции.
- `Spring.SetGroundDecalTint(id, r?, g?, b?, a?)` — tint (применяется как `2 * textureColor * tintColor`, т.е. 0.5 — нейтрально).
- `Spring.SetGroundDecalMisc(id, dotElimExp?, refHeight?, minHeight?, maxHeight?, forceHeightMode?)`.
- `Spring.SetGroundDecalCreationFrame(id, minFrame?, maxFrame?)`.
- `Spring.SetGroundDecalGlowParams(id, glow?, glowFalloff?)`.
- `Spring.SetGroundDecalUserData(id, udQuad, x?, y?, z?, w?)`.
- Геттеры: `GetGroundDecalMiddlePos`, `GetGroundDecalQuadPos`, `GetGroundDecalSizeAndHeight`, `GetGroundDecalRotation`, `GetGroundDecalTexture`, `GetGroundDecalTextureParams`, `GetGroundDecalAlpha`, `GetGroundDecalNormal`, `GetGroundDecalTint`, `GetGroundDecalMisc`, `GetGroundDecalCreationFrame`, `GetGroundDecalOwner`, `GetGroundDecalGlowParams`, `GetGroundDecalUserData`, `GetGroundDecalType` (`"explosion"|"plate"|"lua"|"track"|"unknown"`), `GetAllGroundDecals`.
- `Spring.AddObjectDecal(unitID)`, `Spring.RemoveObjectDecal(unitID)` — **synced**-функции (`LuaSyncedCtrl.cpp`), управление объектными (plate/track) декалями; в unsynced LuaUI используйте через `Spring.SendLuaRulesMsg`/гаджет. Возвращают `nil` (нет значений); невалидный unitID — без действия.
- Типы декалей (`GroundDecal::Type` / `GetGroundDecalType`): `explosion` (шрамы от взрывов), `plate` (под зданиями), `lua` (созданные `CreateGroundDecal`), `track` (треки/отпечатки юнитов). `CGroundDecalHandler` также слушает взрывы (`IExplosionListener`) и создаёт шрамы, если `GameSetup`/def это предусматривает.

### Пример

```lua
-- gamedata/resources.lua: decals = { "decals/01_somedecal.dds" }
function widget:Initialize()
    local id = Spring.CreateGroundDecal()
    if not id then return end
    Spring.SetGroundDecalPosAndDims(id, 1000, 2000, 40, 40) -- 80x80 elmo (полуразмеры 40)
    Spring.SetGroundDecalTexture(id, "maindecal_1", true)
    Spring.SetGroundDecalTexture(id, "normdecal_1", false)
    Spring.SetGroundDecalAlpha(id, 0.8, 0.05)
end
function widget:Shutdown()
    if id then Spring.DestroyGroundDecal(id) end
end
```

### Отрисовка декалей

- Декали рисуются в `DrawOpaqueObjects` сразу после terrain и `depthBufferCopy->MakeDepthBufferCopy()`, до `DrawPreDecals` callin, `groundDecals->Draw()`, `projectileDrawer->DrawGroundFlashes()`, grass, sky и моделей ([WorldDrawer.cpp:335-365](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L335-L365)). `DrawPreDecals` позволяет Lua-коду нарисовать что-то под декалями.
- Декали рисуются instanced-геометрией (по 2 треугольника на декаль) шейдером `shaders/GLSL/groundDecals.lua` с учётом высот/склона, shadow map, info texture и воды (`SMF_WATER_ABSORPTION`), см. `CGroundDecalHandler::Draw` ([GroundDecalHandler.cpp:740-840](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Decals/GroundDecalHandler.cpp#L740-L840)). `HighQualityDecals` включает MSAA-режим для борьбы с артефактами.

## Связанные разделы

- [Пайплайн](pipeline.md)
- [Текстуры: атласы](../textures/texture-atlases.md)
- [OpenGL API](opengl-api.md)
- [Руководство движка: Using Decals](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/rendering/using-decals.md)
