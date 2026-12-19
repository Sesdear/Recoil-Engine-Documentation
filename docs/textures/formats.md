# Форматы текстурных файлов

**Статус:** `VERIFIED_SOURCE` для кода загрузки/сохранения; фактический набор декодеров DevIL зависит от сборки (`PARTIAL`).

Исходники: [Bitmap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.h), [Bitmap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp), [nv_dds.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/nv_dds.cpp), [Texture.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Texture.cpp), [TextureCreationParams.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureCreationParams.cpp).

## Как выбирается загрузчик

1. `CBitmap::Load(filename, defaultAlpha=1.0f, reqChannel=4, reqDataType=GL_UNSIGNED_BYTE, forceReplaceAlpha=false)` ([Bitmap.cpp:1221-1310](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1221-L1310)):
   - `loadDDS = (FileSystem::GetExtensionLowerCase(filename) == "dds")` — только расширение в нижнем регистре (`.dds`) идёт в `nv_dds`;
   - `.DDS` (верхний регистр) и все остальные файлы идут в DevIL (`ilLoadL(IL_TYPE_UNKNOWN, bytes)`), который определяет формат по содержимому.
2. Для `.dds`: `flipDDS = filename.find("unitpics") == npos` — DDS вне `unitpics` переворачивается по вертикали при загрузке (совместимость с OpenGL-координатами); BC7 не может быть перевёрнут на уровне блоков — nv_dds логирует предупреждение и загружает как stored ([nv_dds.cpp:530-535](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/nv_dds.cpp#L530-L535)).
3. Файл читается целиком в буфер VFS; в headless-сборке DDS не декодируется (выделяется dummy) ([Bitmap.cpp:1246-1277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1246-L1277)).
4. Если файл не найден/невалиден — `AllocDummy()`, возврат `false`, ошибка/предупреждение в лог.

## DDS (`nv_dds`)

Поддерживаемые форматы (по коду [nv_dds.cpp:419-534](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/nv_dds.cpp#L419-L534)):

| Категория | Формат DDS | GL internal format |
| --- | --- | --- |
| S3TC/DXT | `DXT1` | `GL_COMPRESSED_RGBA_S3TC_DXT1_EXT` |
| | `DXT3` | `GL_COMPRESSED_RGBA_S3TC_DXT3_EXT` |
| | `DXT5` | `GL_COMPRESSED_RGBA_S3TC_DXT5_EXT` |
| BC4/BC5 | `ATI1`, `BC4U` | `GL_COMPRESSED_RED_RGTC1` |
| | `ATI2`, `BC5U` | `GL_COMPRESSED_RG_RGTC2` |
| DX10 (`FOURCC_DX10`) | `BC1_UNORM` | DXT1 |
| | `BC2_UNORM` | DXT3 |
| | `BC3_UNORM` | DXT5 |
| | `BC4_UNORM` | RGTC1 |
| | `BC5_UNORM` | RGTC2 |
| | `BC7_UNORM` | `GL_COMPRESSED_RGBA_BPTC_UNORM` |
| | `BC7_UNORM_SRGB` | `GL_COMPRESSED_SRGB_ALPHA_BPTC_UNORM` |
| Half-float | `R16F`, `G16R16F`, `A16B16G16R16F` (fourCC `D3DFMT_*`), DX10 `R16_FLOAT`, `R16G16_FLOAT`, `R16G16B16A16_FLOAT` | `GL_R16F`, `GL_RG16F`, `GL_RGBA16F` |
| Uncompressed | 32-bit RGBA/RGB | `GL_BGRA` (4 компонента) |
| | 24-bit RGB | `GL_BGR` (3 компонента) |
| | 8-bit | `GL_LUMINANCE` (1 компонент) |

- Поддерживаются 2D, 3D (volume, только несжатые) и cubemap DDS (6 faces); DX10 `arraySize != 1` отклоняется ([nv_dds.cpp:394-417](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/nv_dds.cpp#L394-L417)).
- Mipmaps из файла сохраняются; если их нет и фильтр требует mipmap — `glGenerateMipmap` вызывается в `CBitmap::CreateDDSTexture` → `HandleDDSMipmap` ([Bitmap.cpp:1779-1845](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1779-L1845)).
- BC7 в changelog 2026-09 отмечен как поддерживаемый (BC4/BC5/BC7); BC7 не переворачивается.
- `CBitmap::Save` для сжатых DDS сохраняет через `ddsimage.save(filename)` ([Bitmap.cpp:1540-1547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1540-L1547)).

## Не-DDS файлы (DevIL)

`CBitmap::Load` передаёт буфер в `ilLoadL(IL_TYPE_UNKNOWN, ...)` и принимает только форматы пикселей: `IL_RGBA`, `IL_RGB`, `IL_BGRA`, `IL_BGR`, `IL_COLOUR_INDEX`, `IL_LUMINANCE`, `IL_LUMINANCE_ALPHA` (индексированные изображения конвертируются в RGB/RGBA по палитре) ([Bitmap.cpp:1320-1415](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1320-L1415)). Далее `ilConvertImage` приводит к `reqChannel` (по умолчанию 4 = RGBA) и `reqDataType` (по умолчанию `GL_UNSIGNED_BYTE`). Если альфа-канала нет или `forceReplaceAlpha=true`, вызывается `ReplaceAlpha(defaultAlpha)`.

В исходнике закомментирован список «минимальных форматов, которые должны быть доступны на всех платформах»: `IL_PNG, IL_JPG, IL_TGA, IL_DDS, IL_BMP, IL_TIF, IL_HDR, IL_EXR` ([Bitmap.cpp:376-384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L376-L384)), а fallback buildpic-загрузчик перечисляет `.dds/.png/.pcx/.bmp` ([UnitDrawerData.cpp:490-515](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Units/UnitDrawerData.cpp#L490-L515)). На практике поддерживаемый набор определяется слинкованной DevIL:

| Формат | Статус | Примечание |
| --- | --- | --- |
| PNG | обычный практический выбор; `VERIFIED_SOURCE` по ссылкам в коде | RGBA/RGB; загрузка через DevIL |
| JPG/JPEG | `VERIFIED_SOURCE` (в списке и дефолтных ресурсах `ocean.jpg`, `caustics/*.jpg`) | без alpha |
| TGA | `VERIFIED_SOURCE` (дефолтные `resources.lua`, демо-текстуры) | BGRA; поддерживается alpha |
| BMP | `VERIFIED_SOURCE` (3DO-атлас `*.bmp`, buildpics) | RGB/RGBA |
| PCX | `VERIFIED_SOURCE` только как fallback buildpic (`unitpics/*.pcx`) | доступность декодера зависит от DevIL |
| TIFF, HDR, EXR | `PARTIAL`: перечислены в комментарии-списке; фактическая сборка DevIL не проверялась | используйте с осторожностью |
| GIF, WEBP, SVG и пр. | не заявлены в коде | `UNSUPPORTED`/не проверялось |

Сохранение (`CBitmap::Save`, [Bitmap.cpp:1470-1550](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1470-L1550)) поддерживает расширения: `bmp`, `jpg`, `png`, `tga`, `tif`/`tiff`, `dds`, `pbm`/`pgm`/`ppm`/`pnm`, `hdr`, `raw`. Перед сохранением не-DDS изображение переворачивается по Y.

## Загрузка в GPU и форматы

`CBitmap::CreateTexture(const GL::TextureCreationParams& tcp)` ([Bitmap.cpp:1725-1777](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1725-L1777)):

- для сжатых DDS вызывает `CreateDDSTexture`; для остальных — `glTexParameteri(GL_TEXTURE_WRAP_S/T, GL_REPEAT)`, `lodBias`/`aniso` при необходимости, `RecoilBuildMipmaps(...)`, затем mag/min filter.
- `GL::TextureCreationParams` ([TextureCreationParams.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureCreationParams.hpp)): по умолчанию `linearMipMapFilter=true`, `linearTextureFilter=true`, `wrapMirror=true` (`GL_REPEAT`), `repeatMirror=false`, `reqNumLevels=0` (полная цепочка), `aniso=0`, `lodBias=0`. `GetMinFilter(numLevels)`: без mipmap — `GL_LINEAR/GL_NEAREST`; с mipmap — `GL_LINEAR_MIPMAP_LINEAR`/`GL_NEAREST_MIPMAP_NEAREST`/`GL_LINEAR_MIPMAP_NEAREST` ([TextureCreationParams.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureCreationParams.cpp)). **Важно:** `CBitmap::CreateTexture` принудительно ставит `GL_REPEAT` для wrap S/T; clamp нужно задавать отдельно (например, `CNamedTextures` qualifier `:c:` или Lua `gl.CreateTexture`/`ChangeTextureParams`).
- `GL::Texture2D/Texture2DArray` (`Texture.cpp`) используются для современных текстур (FBO/атласы/инфо-текстуры): внутренние форматы `GL_RGBA8`, `GL_R8`, `GL_R16F`, `GL_RGBA16F`, `GL_DEPTH_COMPONENT32F` и др., `glTexStorage2D` при наличии `ARB_texture_storage` и `!wantCompress`, иначе `glTexImage2D` с `GetCompressedInternalFormat`.
- `CompressTextures` (default `false`, safemode `true`): при наличии `ARB_texture_compression` `GL::GetCompressedInternalFormat` заменяет `GL_RGBA8/RGBA` → `GL_COMPRESSED_RGBA_ARB`, `GL_RGB8/RGB` → `GL_COMPRESSED_RGB_ARB`, `GL_LUMINANCE` → `GL_COMPRESSED_LUMINANCE_ARB` ([TextureFormat.cpp:250-272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureFormat.cpp#L250-L272), [GlobalRendering.cpp:77, 984-989](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L77)).
- `CBitmap` поддерживает не только 8-bit: `dataType` может быть `GL_FLOAT`/`GL_UNSIGNED_SHORT` (используется для карт высот), но большинство игровых текстур — RGBA8/UNORM.

## Особенности и ограничения

- `TextureMemPoolSize` (default 512 MB) задаёт пул памяти для `CBitmap`; при 0 пул отключается ([SpringApp.cpp:112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L112), [Bitmap.cpp:1089-1097](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1089-L1097)).
- DevIL не потокобезопасен; загрузка bitmap сериализуется мьютексом в `ITexMemPool`/`CBitmap::Load`.
- Для моделей S3O/ASS используйте DDS (BC1/BC3/BC5/BC7) или PNG/TGA; для CEG/декалей предпочтительны DDS/PNG, но `CTextureAtlas::AddTexFromFile` требует **несжатый** bitmap с 4 каналами (`bitmap.channels == 4 && !bitmap.compressed`, иначе `content_error`) ([TextureAtlas.cpp:148-167](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureAtlas.cpp#L148-L167)).
- Lua `gl.CreateTexture(..., {format=GL.RGBA})` или `GL.ALPHA` устарели и трактуются как `GL_RGBA8` с предупреждением (`ResolveLegacyTexFormat`, [LuaOpenGL.cpp:1215-1233](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1215-L1233)); указывайте `GL.RGBA8`/`GL.R8` и т.д.

## Связанные разделы

- [Alpha и mipmaps](alpha-and-mipmaps.md)
- [Атласы](texture-atlases.md)
- [Ограничения и VRAM](limits-vram.md)
