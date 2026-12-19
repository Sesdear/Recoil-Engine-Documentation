# Текстуры: форматы и загрузчики

Фактические загрузчики и форматы изображений Recoil Engine 2026.11.11.
Практические руководства — в [../textures/index.md](../textures/index.md),
[../textures/formats.md](../textures/formats.md),
[../textures/alpha-and-mipmaps.md](../textures/alpha-and-mipmaps.md).

## Загрузка (`CBitmap::Load`)

`CBitmap::Load` сначала проверяет расширение:

- **`.dds`** (без учёта регистра) — на non-headless сборках загружается через
  `nv_dds` (`ddsimage.load(filename, flipDDS)`), где `flipDDS` = false для
  путей, содержащих `unitpics` (билд-пики не переворачиваются), иначе true.
  В headless DDS не декодируется: создаётся dummy-битмап 1×1.
  `nv_dds` поддерживает DXT1/DXT3/DXT5, BC4/BC5/BC7 (DX10), RGB/RGBA,
  half-float R16F/RG16F/RGBA16F, 2D/3D/cubemap; compressed volume textures не
  поддерживаются, BC7 не переворачивается при загрузке
  ([`Bitmap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1221-L1290),
  [`nv_dds.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/nv_dds.cpp#L11-L20)).
- **Остальные форматы** — через DevIL/OpenIL: `ilLoadL(IL_TYPE_UNKNOWN, data,
  size)` (формат определяется по содержимому). Допустимые `IL_IMAGE_FORMAT`:
  `IL_RGBA`, `IL_RGB`, `IL_BGRA`, `IL_BGR`, `IL_COLOUR_INDEX`,
  `IL_LUMINANCE`, `IL_LUMINANCE_ALPHA`; результат конвертируется в
  `reqChannel` (по умолчанию 4) и `reqDataType` (по умолчанию
  `GL_UNSIGNED_BYTE`). Ошибка загрузки: сообщение
  `[BMP::Load] invalid bitmap "<file>" (loaded=...)` и dummy-битмап
  ([`Bitmap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1290-L1410)).
- В комментарии к `IsValidImageType` перечислен минимальный список форматов
  DevIL: `IL_PNG, IL_JPG, IL_TGA, IL_DDS, IL_BMP, IL_TIF, IL_HDR, IL_EXR`
  (сам `IsValidImageType` закомментирован; реальная поддержка зависит от
  сборки DevIL) ([`Bitmap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L375-L385)).
- **Палитровые изображения:** в коде есть ветка преобразования
  `IL_COLOUR_INDEX` для палитр BGR/RGB/RGBA/BGRA, однако
  `migrating-from-spring.md` утверждает, что палитровые файлы «no longer
  accepted». Это расхождение документации и кода pinned commit: не
  используйте палитровые изображения; при проблемах проверяйте `infolog`
  (`PARTIAL`).
- `LoadGrayscale` загружает файл и конвертирует в `IL_LUMINANCE`.

## Сохранение (`CBitmap::Save`)

`SaveToFile` поддерживает по расширению: `bmp`, `jpg`, `png`, `tga`,
`tif`/`tiff`, `dds`, `pbm`/`pgm`/`ppm`/`pnm`, `hdr`, `raw`
([`Bitmap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1470-L1520)).
С 2025.01 формат скриншотов по умолчанию — PNG (см.
[../migration/from-spring.md](../migration/from-spring.md)). Для сжатых DDS
используется `ddsimage.save` (non-headless).

## Текстурные подсистемы

- **S3O-текстуры:** две текстуры на модель через `CS3OTextureHandler`
  (`tex1` — диффуз + teamcolor в альфе, `tex2` — glow/reflectivity/alpha);
  поиск файла: имя из модели, затем `"unittextures/" + имя`; при отсутствии
  `tex1` — warning и dummy
  ([`S3OTextureHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L110-L180)).
  См. [../textures/s3o-texture-handler.md](../textures/s3o-texture-handler.md),
  [../textures/team-color.md](../textures/team-color.md).
- **3DO-текстуры:** `C3DOTextureHandler` собирает атлас из файлов
  `unittextures/tatex/` (см. `LoadTexFiles` в `3DOTextureHandler.cpp`);
  отсутствующие имена получают `___dummy___`.
- **Атласы:** `MaxTextureAtlasSizeX/Y` (default 4096); отладочный дамп
  `--textureatlas` пишет `textureatlasN.tga`
  ([`TextureAtlas.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureAtlas.cpp#L25-L26),
  [`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L137)).
- **Пул памяти:** `TextureMemPoolSize` (default 512; `0` = отключить).
- **Mipmaps/сжатие/лимиты VRAM:** см. [../textures/limits-vram.md](../textures/limits-vram.md),
  [../textures/texture-atlases.md](../textures/texture-atlases.md).

## Ограничения и диагностика

- В `headless` DDS-текстуры не декодируются (dummy), поэтому проверка
  текстур требует обычной сборки.
- Неподдерживаемый/битый файл DevIL даёт `[BMP::Load] invalid bitmap ...`;
  включайте `LogSections=Texture,Model,VFS`.
- Форматы, которых нет в DevIL-сборке (`exr`, `tif`, `hdr`), помечены
  `PARTIAL` в `inventory/file-formats.json`.
- Пути текстур ищутся в VFS (`CFileHandler`), поэтому регистр/режим VFS и
  наличие файла в архиве игры/зависимостей/base важны — см. [vfs.md](vfs.md).

## Связанные разделы

- [index.md](index.md), [models.md](models.md), [shaders-and-fonts.md](shaders-and-fonts.md)
- [../textures/index.md](../textures/index.md), [../textures/formats.md](../textures/formats.md)
- [../performance/level1-content.md](../performance/level1-content.md)

## Источники

`rts/Rendering/Textures/Bitmap.cpp/.h`, `nv_dds.cpp/.h`, `S3OTextureHandler.cpp`,
`3DOTextureHandler.cpp`, `TextureAtlas.cpp`, `rts/Rendering/Fonts/*`,
`rts/System/SpringApp.cpp`.
