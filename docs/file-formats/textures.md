# Текстуры: форматы и загрузчики

Страница описывает фактические загрузчики и форматы изображений Recoil
Engine `2026.11.11`: как `CBitmap::Load`/`Save` обрабатывают `.dds` и
остальные форматы, как устроены текстурные подсистемы и какие параметры
влияют на атласы и память. Практические руководства — в
[../textures/index.md](../textures/index.md),
[../textures/formats.md](../textures/formats.md),
[../textures/alpha-and-mipmaps.md](../textures/alpha-and-mipmaps.md).

## Краткая картина

- **DDS** (`.dds`) загружается через `nv_dds` на non-headless сборках; в
  headless создаётся dummy-битмап 1×1. DDS удобен для сжатых текстур и
  buildpics.
- **Остальные форматы** (PNG, TGA, JPG, BMP и т.д.) загружаются через
  DevIL/OpenIL по содержимому файла.
- **Сохранение** поддерживает `bmp`, `jpg`, `png`, `tga`, `tif`/`tiff`,
  `dds`, `pbm`/`pgm`/`ppm`/`pnm`, `hdr`, `raw`; с 2025.01 скриншоты по
  умолчанию сохраняются в PNG.
- S3O использует две текстуры (`tex1` — диффуз + teamcolor в альфе, `tex2` —
  glow/reflectivity/alpha); 3DO — палитровый атлас `unittextures/tatex/`.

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
  сборки DevIL)
  ([`Bitmap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L375-L385)).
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

## Параметры

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `MaxTextureAtlasSizeX` | int | `4096` | Максимальный размер атласа по X (Lua/projectile атласы) | `4096` |
| `MaxTextureAtlasSizeY` | int | `4096` | Максимальный размер атласа по Y | `4096` |
| `TextureMemPoolSize` | unsigned | `512` | Размер пула памяти для `Bitmap`; `0` отключает пул | `512` |
| `--textureatlas` (CLI) | flag | выкл. | Дамп каждого финализированного атласа в `textureatlasN.tga` | `./spring --textureatlas ...` |

## Ограничения

- В `headless` DDS-текстуры не декодируются (dummy), поэтому проверка
  текстур требует обычной сборки.
- Неподдерживаемый/битый файл DevIL даёт `[BMP::Load] invalid bitmap ...`;
  включайте `LogSections=Texture,Model,VFS`.
- Форматы, которых нет в DevIL-сборке (`exr`, `tif`, `hdr`), помечены
  `PARTIAL` в `inventory/file-formats.json`.
- Пути текстур ищутся в VFS (`CFileHandler`), поэтому регистр/режим VFS и
  наличие файла в архиве игры/зависимостей/base важны — см. [vfs.md](vfs.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| В headless текстуры пустые/dummy | DDS в headless не декодируется | Проверяйте текстуры в обычной сборке |
| `[BMP::Load] invalid bitmap` | Файл битый или формат не поддержан сборкой DevIL | Пересохраните в PNG/TGA/DDS; проверьте `infolog` |
| Текстура перевёрнута по вертикали (DDS) | `flipDDS` true для путей без `unitpics`; BC7 не переворачивается при загрузке | Учитывайте правило `unitpics`; для BC7 готовьте изображение в нижней ориентации |
| Отсутствует `tex1` у S3O | Неверный путь/имя файла | Укажите `tex1`/`tex2` или положите в `unittextures/`; warning + dummy — признак проблемы |
| PNG-скриншот не ожидаемого формата | С 2025.01 PNG — формат скриншотов по умолчанию | Не задавайте старый формат; см. migration |
| Палитровый PNG/TGA не грузится | В коде есть ветка, но документация миграции говорит, что палитровые файлы не принимаются | Пересохраните в 24/32-битный формат |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    `CBitmap::Load` при `loadDDS` вызывает `ddsimage.load(filename, flipDDS)`
    (кроме `HEADLESS`, где создаётся dummy через `AllocDummy()`), иначе
    читает файл через `CFileHandler` и вызывает `ilLoadL`/`ilConvertImage`.
    `CBitmap::Save` для сжатых DDS вызывает `ddsimage.save`, для остальных —
    переворачивает копию по Y, пишет через DevIL (`SaveToFile`) с удалением
    старого файла и логированием. `CTextureAtlas` ограничивает размер
    значением `globalRendering->maxTextureSize` и `MaxTextureAtlasSizeX/Y`,
    использует один из аллокаторов (`Legacy`, `Quadtree`, `Row`, `MultiPage`).

??? info "Источники и проверка достоверности"
    Исходники pinned commit: `rts/Rendering/Textures/Bitmap.cpp/.h`,
    `nv_dds.cpp/.h`, `S3OTextureHandler.cpp`, `3DOTextureHandler.cpp`,
    `TextureAtlas.cpp`, `rts/Rendering/Fonts/*`,
    `rts/System/SpringApp.cpp`. Статусы: `VERIFIED_SOURCE` для DDS/DevIL и
    `PARTIAL` для форматов, зависящих от сборки DevIL/документации.

## Связанные материалы

- [index.md](index.md), [models.md](models.md), [shaders-and-fonts.md](shaders-and-fonts.md)
- [../textures/index.md](../textures/index.md), [../textures/formats.md](../textures/formats.md)
- [../configuration/springsettings.md](../configuration/springsettings.md)
- [../performance/level1-content.md](../performance/level1-content.md)
