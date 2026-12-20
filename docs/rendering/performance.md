# Производительность рендеринга и VRAM

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (механики и настройки) + `DOCUMENTED` (рекомендации); замеров FPS/бенчмарков на GPU не проводилось. Числовые оценки памяти — расчётные.

Страница собирает факторы, влияющие на производительность рендера и потребление VRAM, ключевые конфиг-параметры и практические рекомендации. Числа — оценки по исходникам; реальный FPS зависит от GPU/драйвера, разрешения, игры и карты.

## Практический чек-лист

1. **Текстуры:** заранее сжимайте в DDS (BC1/BC3/BC5/BC7) с mipmaps; не используйте PNG/TGA для больших модельных текстур; помните о двух текстурах на модель и об уникальности пар (кэш `S3OTextureMap` переиспользует текстуры по имени).
2. **Модели:** объединяйте мелкие pieces, избегайте тысяч pieces/вершин на юнит; для LOD используйте `Spring.UnitRendering` и `LODScale*`; для большого числа одинаковых юнитов GL4-путь с multi-draw эффективнее legacy (не включайте `luaDraw` без необходимости — он может переключить на legacy).
3. **Тени:** `Shadows=2` (fast) и `ShadowMapSize=1024..2048` — типичный компромисс; `ShadowColorMode=false` экономит VRAM.
4. **Вода:** `Water=0/1` для слабых GPU; уменьшите `BumpWaterTexSizeReflection`, отключите `BumpWaterRefraction`/`BumpWaterShoreWaves`; `ProjectileReflectionMinRadius` поможет на эффект-тяжёлых кадрах.
5. **Частицы:** ограничивайте `count` и сложность CEG; оставляйте `ProjectileDrawThreadedFill=true`, `ProjectileDrawReuseWaterPasses=true`; `SoftParticles=0` при нехватке fillrate.
6. **SceneTarget/PostFX:** по умолчанию `direct` дешевле; включайте `hdr` только если нужен HDR/tone mapping; `MSAALevel` и `AllowMultiSampledFrameBuffers` повышают память/стоимость.
7. **Профилирование:** используйте Tracy-сборку (зоны `Draw::World::*`, `Update::*`, пулы `VRAM: textures/buffers/renderbuffers`), `gl.PushDebugGroup/PopDebugGroup` для меток в GL-дампе, `Spring.GetLastSwapBuffersDuration`/`GetLastSwapBuffersEnd`, `Spring.GetDisplayTiming`, `Spring.GetProfilerTimeRecord` (см. [Lua API](../lua-api/namespaces/spring.md)), `DebugGL` для отладки ошибок (но он замедляет).
8. **Шейдеры:** используйте `UseShaderCache=true`; избегайте частых пересозданий шейдеров/материалов; кэшируйте locations.

## Где сосредоточена стоимость (по исходникам)

| Область | Механика | Настройки/рычаги |
| --- | --- | --- |
| Модели: загрузка/память | S3DModelVAO: `SVertexData` 80 Б/вершина, индексы 4 Б, стартовые VBO ~80 МБ + ~16 МБ, рост по 8 МБ; `PreloadModels` (default true) грузит все модели заранее, часть — в ThreadPool | `PreloadModels`, число моделей/частей/вершин, `LODScale*` для Lua LOD |
| Модели: отрисовка | GL4 путь: батчи по texture bin + multi-draw indirect; legacy GLSL — per-object draw; скины/анимации считаются в вершинном шейдере | `ForceDisableGL4`, `AllowDeferredModelRendering` (default false), `AllowMultiSampledFrameBuffers` |
| Тени | Одна ортографическая shadow map `ShadowMapSize²` (default 2048; depth + color), каждый кадр `GenerateIBLTextures` → `CreateShadows` | `Shadows` (-1/0/1/2), `ShadowMapSize`, `ShadowColorMode`, `ShadowProjectionMode` |
| Вода | Reflection/refraction FBO и дополнительные проходы сцены (модели/частицы/terrain/небо); BumpWater — ещё несколько FBO (refraction, depth, coast, dynWaves) и шейдеры | `Water`, `BumpWaterReflection`, `BumpWaterRefraction`, `BumpWaterTexSizeReflection`, `BumpWaterUseDepthTexture`, `BumpWaterBlurReflection`, `BumpWaterShoreWaves`, `BumpWaterDynamicWaves`, `BumpWaterEndlessOcean` |
| Частицы (CEG) | Alpha-частицы заполняют геометрию каждый кадр (в ThreadPool при `ProjectileDrawThreadedFill`), два прохода (выше/ниже воды), reflection/refraction; много CEG-спавнов = много draw/инстансов | `SoftParticles`, `ProjectileReflectionMinRadius` (отсекает мелкие частицы в отражениях), `ProjectileDrawThreadedFill`, `ProjectileDrawReuseWaterPasses` |
| Текстуры | RGBA8 4 Б/тексель, DDS BC1 0.5/BC3-5-7 1 Б/тексель, mipmaps +33%, каждая модель обычно 2 текстуры; атласы CEG/Lua (RGBA8) с mipmaps | DDS-сжатие заранее, `MaxTextureAtlasSizeX/Y`, `CompressTextures` (осторожно), `TextureMemPoolSize` (CPU-пул), `CubeTexSize*`, `BumpWaterTexSizeReflection` |
| HDR SceneTarget | При `SceneTarget=hdr`: color `RGBA16F` (8 Б/px) или `R11G11B10F` (4 Б/px) + depth + R8 mask, при MSAA — ×samples; display pass | `SceneTarget` (default direct), `SceneColorFormat`, `SceneDepthFormat`, `MSAALevel` |
| Постпроцессинг | Встроенного нет (только display pass); пользовательские эффекты = ваши шейдеры/FBO | `DisplayTransform`, `DisplayExposureEV`, `DisplayDither`, `DisplayBoundary` |
| Карта/трава | SMF terrain шейдеры, grass (`GrassDetail` default 7), decals (`GroundDecals`, `HighQualityDecals`) | `GrassDetail`, `GroundDecals`, `HighQualityDecals`, `AllowDrawMapPostDeferredEvents` |
| Шейдеры | Компиляция при загрузке/перезагрузке; кэш по хэшу исходников в рамках процесса (`UseShaderCache` default true) сокращает повторные компиляции при релоаде/переключении | `UseShaderCache`, количество материалов/RTT |
| UI/иконки | Атласы иконок 2 шт., сортировка `UnitIconsSortedByDepth` (радикс/сорт при наличии drawOrder), `MiniMapRenderToTexture` (async minimap), RmlUi | `UnitIconsAsUI`, `UnitIconsSortedByDepth`, `MiniMapRenderToTexture`, `MiniMapRefreshRate` |

## Настройки, влияющие на производительность

Полный список — `inventory/engine-config.json` и [Конфигурация движка](../configuration/engine-config.md); ключевые:

| Ключ | Default | Влияние |
| --- | ---: | --- |
| `PreloadModels` | true | предзагрузка всех моделей при старте (ускоряет игру, занимает память и время загрузки) |
| `Shadows` | 2 | 1 — полные (map+model+proj+tree), 2 — fast (без terrain/map), 0/-1 — выкл |
| `ShadowMapSize` | 2048 | квадратично влияет на память и fillrate теней |
| `MSAALevel` | 0 | MSAA окна/scene target (×samples к памяти) |
| `ShadowColorMode` | true | RGB color attachment vs greyscale (экономия VRAM) |
| `Water` | 1 | 0 basic самый дешёвый; reflective/dynamic/refract/bumpmapped дороже |
| `BumpWaterReflection` / `BumpWaterRefraction` | 1 / 1 | отключение/упрощение проходов воды |
| `BumpWaterTexSizeReflection` | 512 | размер FBO отражения воды |
| `ProjectileReflectionMinRadius` | 0 | отсечение мелких частиц в отражениях воды |
| `ProjectileDrawThreadedFill` | true | параллельная генерация геометрии частиц |
| `ProjectileDrawReuseWaterPasses` | true | переиспользование геометрии частиц между водными проходами |
| `SoftParticles` | 1 | soft particles (доп. сэмплирование depth) |
| `GroundDecals` / `HighQualityDecals` | true / false | декали / MSAA-режим декалей |
| `GrassDetail` | 7 | плотность/детализация травы |
| `CompressTextures` | false | runtime-сжатие текстур (экономия VRAM, потеря качества) |
| `TextureMemPoolSize` | 512 (MB) | CPU-пул `CBitmap`, не VRAM |
| `AllowDeferredModelRendering` | false | deferred GBuffer + Lua shading (дороже по памяти/проходам, нужно для deferred Lua-материалов) |
| `AllowMultiSampledFrameBuffers` | false | MSAA GBuffer |
| `SceneTarget` | direct | `hdr` включает дополнительный FBO + display pass (память/проход), но даёт HDR tone mapping |
| `ModelGBufferHDREmissive` | false | RGBA16F emissive (в 2 раза больше памяти attachment) |
| `MaxDynamicModelLights` / `MaxDynamicMapLights` | 1 / 1 | число динамических источников (FFP/legacy) |
| `LODScale`/`LODScaleShadow`/`LODScaleReflection`/`LODScaleRefraction` | 1.0 | множители переключения Lua LOD |
| `UseShaderCache` | true | кэш скомпилированных программ при reload |
| `MaxPinnedFonts` | 10 | кэш шрифтов |
| `MaxTextureAtlasSizeX/Y` | 4096 | размер атласов (память растёт квадратично) |
| `CubeTexSizeSpecular`/`CubeTexSizeReflection` | 128 | cubemap 6 граней |
| `DebugGL` / `DebugGLStacktraces` | false | отладочный контекст и stacktraces — медленнее |

## Оценка VRAM (кратко)

- Текстура: `ширина × высота × байт/тексель × (4/3 при полной mip-цепочке) × слои/грани`. Пример: 1024² DXT5 ≈ 1.33 МБ, 1024² RGBA8 ≈ 5.33 МБ, 1024² RGBA16F ≈ 10.67 МБ. Подробная таблица — [textures/limits-vram.md](../textures/limits-vram.md).
- Модели: `вершины × 80 Б + индексы × 4 Б + shatter-индексы`; S3DModelVAO резервирует минимум ~96 МБ под vertex+index VBO при первой загрузке (`VERT_SIZE0 = 1<<20` вершин ≈80 МБ, `INDX_SIZE0 = VERT_SIZE0*4` индексов ≈16 МБ), плюс transform SSBO (`Transform` = 32 Б × ~65536 элементов ≈ 2 МБ, растёт) и ModelUniformData SSBO (128 Б × элементы).
- Тени: `ShadowMapSize² × (глубина ~4 Б + color 4 или 1 Б)`; 2048² ≈ 16–32 МБ.
- HDR SceneTarget: `W×H × (color 4/8 + depth 4/8 + mask 1) × samples` + resolve-текстуры при MSAA. Для 1920×1080 RGBA16F+d24s8+R8 ≈ 27 МБ без MSAA.
- GBuffer моделей (если включён `AllowDeferredModelRendering`): 5–6 RGBA8 аттачей + Depth32F на размер viewport (≈ 21+ Б/пиксель).
- Вода BumpWater: reflection 512² RGBA8 (~1 МБ) + refraction/depth/coast/dyn waves FBO.
- Атласы CEG/Lua: RGBA8 4096² + mipmaps ≈ 85 МБ; 2048² ≈ 21 МБ.

## Ограничения и честность

- В этом окружении не выполнялись GPU-замеры и бенчмарки; все оценки памяти — аналитические по исходникам.
- Некоторые механики (например, фактическое использование FFP-динамических источников в GL4-модельном шейдере) могут не работать как ожидается — см. [lights-shadows.md](lights-shadows.md).
- Полный список переменных и их описаний — `inventory/engine-config.json` и `spring --list-config-vars`; значения по умолчанию могут переопределяться `springsettings.cfg`, `SAFEMODE`, картой/игрой.

## Типичные ошибки

| Симптом | Причина | Решение |
| --- | --- | --- |
| FPS падает при включении теней | `ShadowMapSize` слишком большой + широкий фрустум | Уменьшить до 1024–2048, использовать `Shadows=2` |
| Просадка на воде | Reflection/refraction + BumpWater FBO | `Water=0/1`, `BumpWaterRefraction=0`, уменьшить `BumpWaterTexSizeReflection` |
| Тормозит от частиц | Много CEG и/или отключён threaded fill | Уменьшить `count`, включить `ProjectileDrawThreadedFill`, `SoftParticles=0` |
| После включения `hdr`/MSAA нехватка VRAM | SceneTarget + MSAA умножают размер буферов | Уменьшить `MSAALevel`, отключить HDR/`AllowMultiSampledFrameBuffers` |
| `luaDraw`/display lists ухудшили производительность | Переключение на legacy per-object путь | Избегать `SetUnitLuaDraw`/display lists для массовых юнитов |
| Замеры не воспроизводимы | Не зафиксированы конфиг/карта/сцена | Задавать настройки явно, сравнивать на одном сценарии; использовать профилировщик |

## Связанные разделы

- [Архитектура рендеринга](index.md)
- [Пайплайн](pipeline.md)
- [Culling, LOD, instancing](culling-lod-instancing.md)
- [Текстуры: лимиты и VRAM](../textures/limits-vram.md)
- [Postprocessing](postprocessing.md)
- [Конфигурация движка](../configuration/engine-config.md)

## Следующий шаг

Изучите, как измерять производительность: [Конфигурация движка](../configuration/engine-config.md) и [Postprocessing](postprocessing.md).

??? info "Источники и проверка достоверности"
    - Исходники механик: `UnitDrawer*`, `ModelDrawer*`, `3DModelVAO*`, `ShadowHandler.cpp`, `IWater.*`, `BumpWater.cpp`, `ProjectileDrawer.cpp`, `SceneTarget.cpp`, `LuaObjectDrawer.cpp`, `GlobalRendering.cpp`.
    - Конфиги и значения по умолчанию: `inventory/engine-config.json`, [configuration/engine-config.md](../configuration/engine-config.md), `spring --list-config-vars`.
    - Статус: `VERIFIED_SOURCE` (механики/настройки) + `DOCUMENTED` (рекомендации и расчётные оценки); GPU-замеров нет.
