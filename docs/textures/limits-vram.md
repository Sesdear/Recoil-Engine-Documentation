# Ограничения текстур и оценка VRAM

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по исходникам `2026.11.11`; формулы оценки — расчётные (`DOCUMENTED`), без замеров на GPU.

Страница помогает оценить потребление видеопамяти текстурами, кадровыми буферами и моделями и выбрать настройки для слабых GPU. Числа — аналитические оценки по коду, а не результаты замеров.

## Быстрые оценки

- Текстура: `ширина × высота × байт/тексель × (4/3 при полной mip-цепочке) × слои/грани`.
  - 1024² RGBA8 ≈ 5.33 МБ; 1024² DXT5/BC7 ≈ 1.33 МБ; 1024² RGBA16F ≈ 10.67 МБ.
- Модель: `вершины × 80 Б + индексы × 4 Б + shatter-индексы`; S3DModelVAO резервирует минимум ~96 МБ под vertex+index VBO при первой загрузке, плюс transform SSBO (~2 МБ) и ModelUniformData SSBO.
- Тени: `ShadowMapSize² × (глубина ~4 Б + color 4 или 1 Б)`; 2048² ≈ 16–32 МБ.
- HDR SceneTarget: `W×H × (color 4/8 + depth 4/8 + mask 1) × samples`; 1920×1080 RGBA16F+d24s8+R8 ≈ 27 МБ без MSAA.
- Атлас 4096² RGBA8 с mipmaps ≈ 85 МБ; 2048² ≈ 21 МБ.

## Лимиты и настройки

| Параметр | Default | Где | Примечание |
| --- | ---: | --- | --- |
| `TextureMemPoolSize` | 512 (MB) | [SpringApp.cpp:112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L112), [Bitmap.cpp:1089-1097](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1089-L1097) | Пул **CPU-памяти** для `CBitmap` (не VRAM); размер умножается на 1024×1024; `0` отключает пул |
| `CompressTextures` | `false` (safemode `true`) | [GlobalRendering.cpp:77](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L77) | При `ARB_texture_compression` заменяет RGBA8/RGB8/L8 на `GL_COMPRESSED_*_ARB` |
| `MaxTextureAtlasSizeX/Y` | 4096 (512..32768) | [TextureAtlas.cpp:25-26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureAtlas.cpp#L25-L26) | Дополнительно ограничивается `globalRendering->maxTextureSize` (`GL_MAX_TEXTURE_SIZE`); MP-атласы до 16 страниц |
| Макс. размер GL-текстуры | `GL_MAX_TEXTURE_SIZE` | [GlobalRendering.cpp:1030-1040](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L1030-L1040) | Запрос к драйверу; Lua `gl.GetNumber(GL.MAX_TEXTURE_SIZE)` |
| Макс. анизотропия | `GL_MAX_TEXTURE_MAX_ANISOTROPY_EXT` | `GlobalRendering::maxTexAnisoLvl` | Применяется в `CNamedTextures` с флагом `a`; по умолчанию в S3O/битмап-текстурах `aniso=0` |
| `SceneColorFormat` / `SceneDepthFormat` | `rgba16f` / `d24s8` | [SceneTarget.cpp:19-21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/SceneTarget.cpp#L19-L21) | Только при `SceneTarget=hdr` (default `direct`); см. [postprocessing.md](../rendering/postprocessing.md) |
| `ShadowMapSize` | 2048 (min 32, clamp 512..16384 в `Reload`) | [ShadowHandler.cpp:32-35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.cpp#L32-L35) | `ShadowColorMode` default true (RGB) vs greyscale |
| `CubeTexSizeSpecular` / `CubeTexSizeReflection` | 128 | [CubeMapHandler.cpp:21-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/CubeMapHandler.cpp#L21-L23) | Размер грани кубической карты; mipmaps default off |
| `BumpWaterTexSizeReflection` | 512 | [BumpWater.cpp:45](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/BumpWater.cpp#L45) | FBO воды (reflection); доп. FBO refraction/depth/coast |
| `MSAALevel` | 0 | [GlobalRendering.cpp:63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L63) | MSAA окна/FBO; в headless 0; при HDR SceneTarget число сэмплов равно MSAA окна |
| `MaxDynamicModelLights` / `MaxDynamicMapLights` | 1 / 1 | [UnitDrawer.cpp:75](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Units/UnitDrawer.cpp#L75), [SMFGroundDrawer.cpp:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L42) | Влияет на шейдерные константы/стоимость |
| `MaxPinnedFonts` | 10 | [SpringApp.cpp:120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L120) | Кэш шрифтовых атласов |

Модельные лимиты (`3DModelDefs.hpp`): `MAX_MODEL_OBJECTS = 3840`, `MAX_PIECES_PER_MODEL = 65534`, начальный пул pieces `61440` (`3840×16`). S3DModelVAO (GL4): `SVertexData` = **80 байт**, индекс = 4 байта; начальный VBO вершин выделяется под `VERT_SIZE0 = 1<<20` вершин (≈80 МБ) с ростом по 8 МБ, индексный — под `INDX_SIZE0 = VERT_SIZE0*4` индексов (≈16 МБ) с ростом по 8 МБ. Это резервирование/оценка, а не жёсткий лимит VRAM драйвера.

## Оценка VRAM

`GL::VRAMTracker` работает только в сборках с Tracy (`TRACY_ENABLE` и не HEADLESS): оборачивает GL-функции выделения текстур/буферов/renderbuffer'ов, оценивает размеры по internal format и отправляет в пулы Tracy `VRAM: textures`, `VRAM: buffers`, `VRAM: renderbuffers`; на Windows дополнительно читает DXGI budget/usage, на NVIDIA — evictions. Это инструмент профилирования, а не ограничитель памяти.

Оценка на тексель по `BytesPerTexel`:

| Формат | Байт/тексель |
| --- | ---: |
| `R8`, `RED`, `ALPHA`, `LUMINANCE`, `STENCIL` | 1 |
| `RG8`, `R16`, `R16F`, `DEPTH16`, `RGB565`, `RGBA4`, ... | 2 |
| `RGB16`, `RGBA16`, `RGBA16F`, `RG32F`, `DEPTH32F_STENCIL8`, ... | 8 |
| `RGB32F`, `RGBA32F`, ... | 16 |
| `DXT1/BC1`, `RGTC1 (BC4)`, `ETC2 RGB` | 0.5 |
| `DXT3/DXT5`, `RGTC2 (BC5)`, `BC7`, `ETC2 RGBA`, ... | 1 |
| прочие (RGBA8, RGB8 с padding, 24/32-bit depth, unsized) | 4 |

Mipmap-цепочка добавляет примерно `1/4 + 1/16 + ... = 1/3` к базовому уровню (для квадратных текстур: `×4/3`; для неквадратных/неполных цепочек немного меньше). Для массива/кубомапы умножайте на число страниц/граней; MSAA renderbuffer — на число сэмплов.

### Примеры оценки (полная mip-цепочка)

| Текстура | Размер | Без mipmap | С mipmap (`×4/3`) |
| --- | ---: | ---: | ---: |
| RGBA8 | 1024×1024 | 4.00 МБ | ≈5.33 МБ |
| RGBA8 | 512×512 | 1.00 МБ | ≈1.33 МБ |
| DXT1/BC1 | 1024×1024 | 0.50 МБ | ≈0.67 МБ |
| DXT5/BC3 | 1024×1024 | 1.00 МБ | ≈1.33 МБ |
| BC5 (normal map) | 1024×1024 | 1.00 МБ | ≈1.33 МБ |
| BC7 | 1024×1024 | 1.00 МБ | ≈1.33 МБ |
| RGBA16F (HDR) | 1024×1024 | 8.00 МБ | ≈10.67 МБ |
| R8 | 2048×2048 | 4.00 МБ | ≈5.33 МБ |

Примечание: RGBA8 1024² без сжатия — 4 МБ; DXT5/BC7 — в 4 раза меньше. Для S3O-моделей используются **две** текстуры на материал (tex1 и tex2); модели с одинаковой парой имён переиспользуют `S3OTexMat`, а одинаковые отдельные текстуры — один GL ID (`textureCache`).

### Оценка кадровых буферов

- `SceneTarget=hdr` (размер окна `W×H`): color `RGBA16F` = 8 Б/пиксель (или `R11F_G11F_B10F` = 4), depth-stencil `D24S8`/`D32FS8` ≈4/8 Б/пиксель, tone-map mask `R8` = 1 Б/пиксель. При MSAA `samples=S` память умножается на `S` (плюс single-sample resolve-текстуры). Для 1920×1080 RGBA16F+D24S8+R8 ≈ 13 Б/пиксель × 2.07 М ≈ 27 МБ без MSAA.
- Shadow map `ShadowMapSize²`: depth (обычно 4 Б/пиксель) + color (RGB8 ≈4 или 1 Б/пиксель в greyscale mode); 2048² ≈ 16–32 МБ.
- GBuffer моделей (7 аттачей: norm/diff/spec/emit/misc/color(optional)/depth32F; `RGBA8` по умолчанию, emissive может `RGBA16F` при `ModelGBufferHDREmissive` и `SceneTarget=hdr`) — создаётся при `AllowDeferredModelRendering=true` (default false), размер viewport.
- Cube maps 128² × 6 граней × RGBA8 ≈ 0.39 МБ каждая (с mipmaps ~0.5 МБ); bumpwater 512² + вспомогательные FBO.

## Практические рекомендации по памяти

1. Для моделей и больших текстур используйте **DDS** с BC1/BC3/BC5/BC7 (в 4–8 раз меньше RGBA8) и встроенными mipmaps. Помните, что `CTextureAtlas::AddTexFromFile` не принимает сжатые DDS — для атласов Lua/CEG нужны несжатые PNG/TGA/BMP.
2. Не включайте `CompressTextures` вслепую: это runtime-сжатие драйвером с потерей качества и только для форматов RGBA8/RGB8/L8; предпочтительнее заранее сжатые DDS.
3. Ограничивайте `MaxTextureAtlasSizeX/Y` (например, 2048) для слабых GPU; 4096² RGBA8 атлас с mipmaps ≈ 85 МБ, 8192² — уже ≈ 341 МБ.
4. `TextureMemPoolSize` ограничивает CPU-память битмапов, а не VRAM; при нехватке RAM/крашах загрузки текстур можно увеличить или выключить (`0`).
5. Следите за `SceneTarget`, `ShadowMapSize`, `MSAALevel`, `BumpWaterTexSizeReflection`: это самые крупные потребители VRAM после текстур.
6. Для профилирования используйте Tracy-сборку: пулы `VRAM: textures/buffers/renderbuffers`, а также `gl.PushDebugGroup`/`gl.PopDebugGroup`, `Spring.GetLastSwapBuffersDuration`, `Spring.GetLastSwapBuffersEnd`.
7. Модельные лимиты: держите число частей в разумных пределах (не приближайтесь к 65534/61440); помните, что при `PreloadModels` (default true) все модели загружаются заранее.

## Типичные ошибки

| Симптом | Причина | Решение |
| --- | --- | --- |
| «Закончилась VRAM» после включения HDR/MSAA | SceneTarget + MSAA умножают память кадровых буферов | Уменьшить `MSAALevel`, отключить `SceneTarget=hdr` или `AllowMultiSampledFrameBuffers` |
| Атлас 4096² занимает десятки МБ | RGBA8 + mipmaps ≈ 85 МБ | Уменьшить `MaxTextureAtlasSizeX/Y` или размер атласа |
| Текстуры не загружаются при большом числе ассетов | Ограничение `TextureMemPoolSize` (CPU-пул) | Увеличить `TextureMemPoolSize` или поставить 0 |
| Сжатие ухудшило качество | Включён `CompressTextures` | Отключить, использовать заранее сжатые DDS |
| Модели занимают много памяти | Много vertices/pieces, `PreloadModels=true` | Уменьшить геометрию, объединить pieces, проверить `PreloadModels` |

## Связанные разделы

- [Форматы текстур](formats.md)
- [Атласы](texture-atlases.md)
- [Рендеринг: производительность](../rendering/performance.md)
- [Postprocessing](../rendering/postprocessing.md)
- [Текстуры: обзор](index.md)

## Следующий шаг

Перейдите к настройке памяти и форматов: [Форматы текстур](formats.md) и [Атласы](texture-atlases.md).

??? info "Источники и проверка достоверности"
    - [glVRAMTracker.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/glVRAMTracker.h), [glVRAMTracker.cpp:75-113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/glVRAMTracker.cpp#L75-L113) — `BytesPerTexel` и пулы Tracy.
    - [3DModelVAO.hpp:44-49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelVAO.hpp#L44-L49), [3DModelVAO.cpp:192-238](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelVAO.cpp#L192-L238) — резервирование VBO и рост.
    - [3DModelDefs.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelDefs.hpp) — лимиты моделей/частей.
    - [TextureAtlas.cpp:25-26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureAtlas.cpp#L25-L26), [SceneTarget.cpp:19-21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/SceneTarget.cpp#L19-L21), [ShadowHandler.cpp:32-35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/ShadowHandler.cpp#L32-L35).
    - Статус: `VERIFIED_SOURCE` (лимиты/механики) + `DOCUMENTED` (расчётные оценки, без GPU-замеров).
