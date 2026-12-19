# Файловые форматы и VFS: обзор

Сводка форматов, которые читает/пишет Recoil Engine 2026.11.11 (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Машиночитаемый список с
источниками — `inventory/file-formats.json` (`../../inventory/file-formats.json`)
(40 записей; проверен `python3 -m json.tool`).

**Статусы:** `VERIFIED_SOURCE` — проверено по исходникам pinned commit;
`VERIFIED_RUNTIME` — проверено запуском бинарника 2026.11.11; `PARTIAL` —
поддержка зависит от сборки/библиотеки или не проверялась полностью;
`DOCUMENTED` — из документации движка.

## Сводная таблица

| Категория | Расширения | Чтение / запись | Загрузчик / потребитель | Документация | Статус |
|---|---|---|---|---|---|
| Модель S3O | `.s3o` | чтение | `CS3OParser` | [models.md](models.md), [../models/s3o-spec.md](../models/s3o-spec.md) | `VERIFIED_SOURCE` |
| Модель 3DO | `.3do` | чтение | `C3DOParser` | [models.md](models.md) | `VERIFIED_SOURCE` |
| Модель glTF/GLB | `.gltf`, `.glb` | чтение | `CGLTFParser` (fastgltf) | [models.md](models.md), [../models/gltf.md](../models/gltf.md) | `VERIFIED_SOURCE` |
| Модели Assimp | `.3ds`, `.dae`, `.lwo`, `.obj`, `.blend` | чтение | `CAssParser` (whitelist) | [models.md](models.md), [../models/supported-formats.md](../models/supported-formats.md) | `VERIFIED_SOURCE` |
| Карта SMF | `.smf` | чтение | `CSMFMapFile`/`CSMFReadMap` | [maps.md](maps.md), [../maps/smf-format.md](../maps/smf-format.md) | `VERIFIED_SOURCE` |
| Тайлы карты SMT | `.smt` | чтение | `CSMFGroundTextures` | [maps.md](maps.md), [../maps/smf-format.md](../maps/smf-format.md) | `VERIFIED_SOURCE` |
| Описание карты SMD (legacy TDF) | `.smd` | чтение | `MapParser`/`maphelper/mapinfo.lua` | [maps.md](maps.md) | `VERIFIED_SOURCE` |
| `mapinfo.lua` | `.lua` | чтение | `MapParser`/`CMapInfo` | [maps.md](maps.md), [../maps/mapinfo.md](../maps/mapinfo.md) | `VERIFIED_SOURCE` |
| `modinfo.lua` | `.lua` | чтение | `CArchiveScanner::ScanArchiveLua` | [../configuration/modinfo.md](../configuration/modinfo.md) | `VERIFIED_SOURCE` |
| `modrules.lua` (+ `modrules.tdf`/`sensors.tdf`) | `.lua`, `.tdf` | чтение | `CModInfo::Init` | [../configuration/modrules.md](../configuration/modrules.md) | `VERIFIED_SOURCE` |
| `modoptions.lua`/`EngineOptions.lua`/`MapOptions.lua` | `.lua` | чтение | `unitsync`/lobby (`option_parseOptions`) | [../configuration/modoptions.md](../configuration/modoptions.md) | `VERIFIED_SOURCE` |
| `springsettings.cfg` (+ versioned/Unix `springrc`) | `.cfg` | чтение/запись | `ConfigHandler`/`FileConfigSource` | [configuration.md](configuration.md), [../configuration/springsettings.md](../configuration/springsettings.md) | `VERIFIED_SOURCE` |
| Start script (TDF) | `.txt` | чтение | `CGameSetup`/`CClientSetup` | [configuration.md](configuration.md), [../configuration/start-scripts.md](../configuration/start-scripts.md) | `VERIFIED_SOURCE` |
| `springignore.txt` | `.txt` | чтение | `CArchiveScanner::CreateIgnoreFilter` | [archives.md](archives.md) | `VERIFIED_SOURCE` |
| Архив SD7 | `.sd7` | чтение | `CSevenZipArchive` (7z/LZMA) | [archives.md](archives.md) | `VERIFIED_SOURCE` |
| Архив SDZ | `.sdz` | чтение | `CZipArchive` (minizip) | [archives.md](archives.md) | `VERIFIED_SOURCE` |
| Архив-каталог SDD | `.sdd` | чтение | `CDirArchive` | [archives.md](archives.md) | `VERIFIED_SOURCE` |
| Pool-архив SDP | `.sdp` | чтение | `CPoolArchive` (Rapid pool) | [archives.md](archives.md) | `VERIFIED_SOURCE` |
| Виртуальный архив SVA | `.sva` | чтение/runtime, запись в `.sdz` | `CVirtualArchive` | [archives.md](archives.md) | `VERIFIED_SOURCE` |
| Текстуры DDS | `.dds` | чтение/запись | `nv_dds` (non-headless) / DevIL | [textures.md](textures.md), [../textures/formats.md](../textures/formats.md) | `VERIFIED_SOURCE` |
| TGA/PNG/JPG/BMP | `.tga`, `.png`, `.jpg`, `.jpeg`, `.bmp` | чтение/запись | DevIL/OpenIL | [textures.md](textures.md) | `VERIFIED_SOURCE` |
| TIFF/HDR/EXR | `.tif`, `.tiff`, `.hdr`, `.exr` | чтение (сохранение tif/hdr) | DevIL/OpenIL | [textures.md](textures.md) | `PARTIAL` |
| PNM/RAW изображения | `.pbm`, `.pgm`, `.ppm`, `.pnm`, `.raw` | запись | DevIL/OpenIL `CBitmap::Save` | [textures.md](textures.md) | `VERIFIED_SOURCE` |
| SVG в RmlUi | `.svg` | чтение | RmlUi SVG plugin (lunasvg) | [shaders-and-fonts.md](shaders-and-fonts.md) | `PARTIAL` |
| Аудио OGG Vorbis | `.ogg` | чтение | `OggDecoder` (libvorbis) | [audio.md](audio.md) | `VERIFIED_SOURCE` |
| Аудио WAV PCM | `.wav` | чтение | `SoundBuffer::LoadWAV` | [audio.md](audio.md) | `VERIFIED_SOURCE` |
| Аудио MP3 | `.mp3` | чтение | `Mp3Decoder` (dr_mp3) | [audio.md](audio.md) | `VERIFIED_SOURCE` |
| Реплей/демо | `.sdfz` (по умолчанию) | чтение/запись | `CDemoReader`/`CDemoRecorder` (gzip) | [replays.md](replays.md), [../multiplayer/replays.md](../multiplayer/replays.md) | `VERIFIED_SOURCE` |
| Сохранение игры | `.ssf`, `.slsf` | чтение/запись | `CCregLoadSaveHandler`, `CLuaLoadSaveHandler` | [replays.md](replays.md) | `VERIFIED_SOURCE` |
| Lua-скрипты/дефы | `.lua` | чтение | `LuaParser`/Lua VM | [../lua/index.md](../lua/index.md) | `VERIFIED_SOURCE` |
| GLSL-шейдеры | `.glsl` (стандартные пути `shaders/`) | чтение | `Shader::Load`/`ShaderHandler` | [shaders-and-fonts.md](shaders-and-fonts.md), [../shaders/index.md](../shaders/index.md) | `VERIFIED_SOURCE` |
| Шрифты TTF/OTF | `.ttf`, `.otf` | чтение | FreeType/`CglFont` | [shaders-and-fonts.md](shaders-and-fonts.md) | `VERIFIED_SOURCE` |
| RmlUi RML/RCSS | `.rml`, `.rcss` | чтение | RmlUi/`VFSFileInterface` | [shaders-and-fonts.md](shaders-and-fonts.md), [../user-interface/rmlui.md](../user-interface/rmlui.md) | `VERIFIED_SOURCE` |

## Важные уточнения

- **Сканер архивов** признаёт только `.sdp`, `.sdd`, `.sdz`, `.sd7`, `.sva`
  ([`ArchiveLoader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L19-L31)).
  Сырые `.7z` и `.zip` с другими расширениями не будут найдены как игровые/картные
  архивы, хотя библиотеки 7z/minizip используются внутри — переименуйте в
  `.sd7`/`.sdz`.
- **VFS** — виртуальная файловая система поверх архивов и loose-файлов; режимы
  поиска, приоритеты и Lua API — в [vfs.md](vfs.md).
- **Replays** — gzip-контейнер с заголовком `spring demofile` версии 5; см.
  [replays.md](replays.md).
- Форматы могут отличаться от Spring 105: см.
  [../migration/from-spring.md](../migration/from-spring.md).

## Связанные разделы

- [archives.md](archives.md), [vfs.md](vfs.md)
- [maps.md](maps.md), [models.md](models.md), [textures.md](textures.md),
  [audio.md](audio.md), [configuration.md](configuration.md),
  [replays.md](replays.md), [shaders-and-fonts.md](shaders-and-fonts.md)
- [../tools/game-archives.md](../tools/game-archives.md)

## Источники

Исходники pinned commit: `rts/System/FileSystem/*`, `rts/System/LoadSave/*`,
`rts/Map/SMF/*`, `rts/Rendering/Models/*`, `rts/Rendering/Textures/*`,
`rts/System/Sound/*`, `rts/Lua/LuaVFS.cpp`, `tools/unitsync/unitsync.cpp`.
