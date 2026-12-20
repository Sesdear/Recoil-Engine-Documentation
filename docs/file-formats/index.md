# Файловые форматы и VFS

Этот раздел описывает, какие форматы файлов читает и пишет Recoil Engine
`2026.11.11`, какими загрузчиками они обрабатываются и как устроена
виртуальная файловая система (VFS), скрывающая архивы и обычные каталоги за
единым интерфейсом. Материал пригодится при упаковке игры или карты,
подключении моделей/текстур/звуков и диагностике ошибок «файл не найден».

## Что это такое

**Формат файла** — способ хранить данные на диске: модель `.s3o`, карта
`.smf` + `.smt`, текстура `.dds`, звук `.ogg`, архив `.sd7`/`.sdz`.
**VFS (виртуальная файловая система)** — слой движка, который объединяет
файлы из архивов игры, карты, базового контента и (в некоторых режимах)
обычных файлов на диске в одно виртуальное дерево. Когда Lua или движок
запрашивает `gamedata/defs.lua` или `objects3d/tank.s3o`, запрос проходит
через VFS и находит файл в нужной секции.

## Зачем это нужно

Представьте, что вы делаете RTS-игру `MyGame.sdd`:

- юнит ссылается на модель `objects3d/tank.s3o`;
- карта `MyMap.sdz` содержит `maps/mymap.smf`, `maps/mymap.smt` и
  `mapinfo.lua`;
- текстуры лежат в `unittextures/` в формате `.dds` или `.tga`;
- звук выстрела описан в `gamedata/sounds.lua` и хранится в `.ogg`;
- матч записывается в реплей `.sdfz`.

Чтобы всё это заработало, значения имеют:

1. правильное расширение (иначе загрузчик/сканер его не увидит);
2. правильное место внутри дерева VFS (архив или каталог);
3. подходящий режим VFS для Lua (synced-код не видит loose-файлы).

## Как это работает

Упрощённая цепочка:

```mermaid
flowchart LR
    A["Архивы .sd7/.sdz/.sdd/.sdp/.sva<br/>и loose-файлы"] --> B["ArchiveScanner<br/>и VFSHandler"]
    B --> C["Секции Mod / Map / Base / Menu"]
    C --> D["CFileHandler / Lua VFS.*"]
    D --> E["Загрузчики форматов:<br/>S3O, SMF, DDS, OGG, ..."]
```

1. **Сканер архивов** (`ArchiveScanner`) находит архивы по расширению
   (`.sd7`, `.sdz`, `.sdd`, `.sdp`, `.sva`), читает `modinfo.lua`/`mapinfo.lua`
   и кэширует данные в `cache/ArchiveCache22.lua`.
2. **VFS** (`CVFSHandler`) раскладывает архивы по секциям `Mod`, `Map`,
   `Base`, `Menu` и строит общий список файлов.
3. **Загрузчик** выбирается по расширению или по содержимому (например,
   `CFileHandler`/`VFS.Include` для Lua, `CBitmap::Load` для изображений).
4. **Синхронизация:** synced-Lua видит только содержимое архивов в режиме
   `Mmeb`; unsynced может читать и loose-файлы (`rMmeb`).

Подробно о VFS, режимах и приоритетах — [vfs.md](vfs.md); об архивах и
кэше — [archives.md](archives.md).

## Форматы по назначению

Машиночитаемый список с источниками — `inventory/file-formats.json`
(`../../inventory/file-formats.json`) (40 записей; проверен
`python3 -m json.tool`).

**Статусы:** `VERIFIED_SOURCE` — проверено по исходникам pinned commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`; `VERIFIED_RUNTIME` — проверено
запуском бинарника 2026.11.11; `PARTIAL` — поддержка зависит от
сборки/библиотеки или не проверялась полностью; `DOCUMENTED` — из
документации движка.

### Модели

| Категория | Расширения | Чтение / запись | Загрузчик / потребитель | Документация | Статус |
|---|---|---|---|---|---|
| Модель S3O | `.s3o` | чтение | `CS3OParser` | [models.md](models.md), [../models/s3o-spec.md](../models/s3o-spec.md) | `VERIFIED_SOURCE` |
| Модель 3DO | `.3do` | чтение | `C3DOParser` | [models.md](models.md) | `VERIFIED_SOURCE` |
| Модель glTF/GLB | `.gltf`, `.glb` | чтение | `CGLTFParser` (fastgltf) | [models.md](models.md), [../models/gltf.md](../models/gltf.md) | `VERIFIED_SOURCE` |
| Модели Assimp | `.3ds`, `.dae`, `.lwo`, `.obj`, `.blend` | чтение | `CAssParser` (whitelist) | [models.md](models.md), [../models/supported-formats.md](../models/supported-formats.md) | `VERIFIED_SOURCE` |

### Карты

| Категория | Расширения | Чтение / запись | Загрузчик / потребитель | Документация | Статус |
|---|---|---|---|---|---|
| Карта SMF | `.smf` | чтение | `CSMFMapFile`/`CSMFReadMap` | [maps.md](maps.md), [../maps/smf-format.md](../maps/smf-format.md) | `VERIFIED_SOURCE` |
| Тайлы карты SMT | `.smt` | чтение | `CSMFGroundTextures` | [maps.md](maps.md), [../maps/smf-format.md](../maps/smf-format.md) | `VERIFIED_SOURCE` |
| Описание карты SMD (legacy TDF) | `.smd` | чтение | `MapParser`/`maphelper/mapinfo.lua` | [maps.md](maps.md) | `VERIFIED_SOURCE` |
| `mapinfo.lua` | `.lua` | чтение | `MapParser`/`CMapInfo` | [maps.md](maps.md), [../maps/mapinfo.md](../maps/mapinfo.md) | `VERIFIED_SOURCE` |

### Конфигурация и метаданные

| Категория | Расширения | Чтение / запись | Загрузчик / потребитель | Документация | Статус |
|---|---|---|---|---|---|
| `modinfo.lua` | `.lua` | чтение | `CArchiveScanner::ScanArchiveLua` | [../configuration/modinfo.md](../configuration/modinfo.md) | `VERIFIED_SOURCE` |
| `modrules.lua` (+ `modrules.tdf`/`sensors.tdf`) | `.lua`, `.tdf` | чтение | `CModInfo::Init` | [../configuration/modrules.md](../configuration/modrules.md) | `VERIFIED_SOURCE` |
| `modoptions.lua`/`EngineOptions.lua`/`MapOptions.lua` | `.lua` | чтение | `unitsync`/lobby (`option_parseOptions`) | [../configuration/modoptions.md](../configuration/modoptions.md) | `VERIFIED_SOURCE` |
| `springsettings.cfg` (+ versioned/Unix `springrc`) | `.cfg` | чтение/запись | `ConfigHandler`/`FileConfigSource` | [configuration.md](configuration.md), [../configuration/springsettings.md](../configuration/springsettings.md) | `VERIFIED_SOURCE` |
| Start script (TDF) | `.txt` | чтение | `CGameSetup`/`CClientSetup` | [configuration.md](configuration.md), [../configuration/start-scripts.md](../configuration/start-scripts.md) | `VERIFIED_SOURCE` |
| `springignore.txt` | `.txt` | чтение | `CArchiveScanner::CreateIgnoreFilter` | [archives.md](archives.md) | `VERIFIED_SOURCE` |

### Архивы

| Категория | Расширения | Чтение / запись | Загрузчик / потребитель | Документация | Статус |
|---|---|---|---|---|---|
| Архив SD7 | `.sd7` | чтение | `CSevenZipArchive` (7z/LZMA) | [archives.md](archives.md) | `VERIFIED_SOURCE` |
| Архив SDZ | `.sdz` | чтение | `CZipArchive` (minizip) | [archives.md](archives.md) | `VERIFIED_SOURCE` |
| Архив-каталог SDD | `.sdd` | чтение | `CDirArchive` | [archives.md](archives.md) | `VERIFIED_SOURCE` |
| Pool-архив SDP | `.sdp` | чтение | `CPoolArchive` (Rapid pool) | [archives.md](archives.md) | `VERIFIED_SOURCE` |
| Виртуальный архив SVA | `.sva` | чтение/runtime, запись в `.sdz` | `CVirtualArchive` | [archives.md](archives.md) | `VERIFIED_SOURCE` |

### Текстуры и изображения

| Категория | Расширения | Чтение / запись | Загрузчик / потребитель | Документация | Статус |
|---|---|---|---|---|---|
| Текстуры DDS | `.dds` | чтение/запись | `nv_dds` (non-headless) / DevIL | [textures.md](textures.md), [../textures/formats.md](../textures/formats.md) | `VERIFIED_SOURCE` |
| TGA/PNG/JPG/BMP | `.tga`, `.png`, `.jpg`, `.jpeg`, `.bmp` | чтение/запись | DevIL/OpenIL | [textures.md](textures.md) | `VERIFIED_SOURCE` |
| TIFF/HDR/EXR | `.tif`, `.tiff`, `.hdr`, `.exr` | чтение (сохранение tif/hdr) | DevIL/OpenIL | [textures.md](textures.md) | `PARTIAL` |
| PNM/RAW изображения | `.pbm`, `.pgm`, `.ppm`, `.pnm`, `.raw` | запись | DevIL/OpenIL `CBitmap::Save` | [textures.md](textures.md) | `VERIFIED_SOURCE` |
| SVG в RmlUi | `.svg` | чтение | RmlUi SVG plugin (lunasvg) | [shaders-and-fonts.md](shaders-and-fonts.md) | `PARTIAL` |

### Аудио

| Категория | Расширения | Чтение / запись | Загрузчик / потребитель | Документация | Статус |
|---|---|---|---|---|---|
| Аудио OGG Vorbis | `.ogg` | чтение | `OggDecoder` (libvorbis) | [audio.md](audio.md) | `VERIFIED_SOURCE` |
| Аудио WAV PCM | `.wav` | чтение | `SoundBuffer::LoadWAV` | [audio.md](audio.md) | `VERIFIED_SOURCE` |
| Аудио MP3 | `.mp3` | чтение | `Mp3Decoder` (dr_mp3) | [audio.md](audio.md) | `VERIFIED_SOURCE` |

### Реплеи, сохранения, скрипты и шрифты

| Категория | Расширения | Чтение / запись | Загрузчик / потребитель | Документация | Статус |
|---|---|---|---|---|---|
| Реплей/демо | `.sdfz` (по умолчанию) | чтение/запись | `CDemoReader`/`CDemoRecorder` (gzip) | [replays.md](replays.md), [../multiplayer/replays.md](../multiplayer/replays.md) | `VERIFIED_SOURCE` |
| Сохранение игры | `.ssf`, `.slsf` | чтение/запись | `CCregLoadSaveHandler`, `CLuaLoadSaveHandler` | [replays.md](replays.md) | `VERIFIED_SOURCE` |
| Lua-скрипты/дефы | `.lua` | чтение | `LuaParser`/Lua VM | [../lua/index.md](../lua/index.md) | `VERIFIED_SOURCE` |
| GLSL-шейдеры | `.glsl` (стандартные пути `shaders/`) | чтение | `Shader::Load`/`ShaderHandler` | [shaders-and-fonts.md](shaders-and-fonts.md), [../shaders/index.md](../shaders/index.md) | `VERIFIED_SOURCE` |
| Шрифты TTF/OTF | `.ttf`, `.otf` | чтение | FreeType/`CglFont` | [shaders-and-fonts.md](shaders-and-fonts.md) | `VERIFIED_SOURCE` |
| RmlUi RML/RCSS | `.rml`, `.rcss` | чтение | RmlUi/`VFSFileInterface` | [shaders-and-fonts.md](shaders-and-fonts.md), [../user-interface/rmlui.md](../user-interface/rmlui.md) | `VERIFIED_SOURCE` |

### Важные уточнения

- **Сканер архивов** признаёт только `.sdp`, `.sdd`, `.sdz`, `.sd7`, `.sva`
  ([`ArchiveLoader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L19-L31)).
  Сырые `.7z` и `.zip` с другими расширениями не будут найдены как
  игровые/картные архивы, хотя библиотеки 7z/minizip используются внутри —
  переименуйте в `.sd7`/`.sdz`.
- **VFS** — виртуальная файловая система поверх архивов и loose-файлов;
  режимы поиска, приоритеты и Lua API — в [vfs.md](vfs.md).
- **Replays** — gzip-контейнер с заголовком `spring demofile` версии 5; см.
  [replays.md](replays.md).
- Форматы могут отличаться от Spring 105: см.
  [../migration/from-spring.md](../migration/from-spring.md).

## Практическая реализация

### Пример: архив, распаковка и проверка

Для разработки удобен каталог `.sdd`: его можно редактировать напрямую и
не переупаковывать. Для распространения игру/карту обычно упаковывают в
`.sdz` (ZIP) или `.sd7` (7z, **не solid** — solid-архивы отклоняются или
предупреждают при чтении мета-файлов). Подробнее об упаковке —
[../tools/game-archives.md](../tools/game-archives.md).

```bash
# Распаковать .sdz (ZIP) в каталог-разработки .sdd
unzip MyMap.sdz -d MyMap.sdd

# Распаковать .sd7 (7z/LZMA)
7z x MyGame.sd7 -oMyGame.sdd

# Проверить структуру каталога перед упаковкой
find MyGame.sdd -maxdepth 2 -type f | sort
```

Пример ожидаемой структуры `.sdd`:

```text
MyGame.sdd/
├── modinfo.lua
├── gamedata/
│   ├── defs.lua
│   └── modrules.lua
├── LuaRules/
├── LuaUI/
├── objects3d/tank.s3o
└── unittextures/tank.dds
```

Проверка из Lua (unsynced-виджет или гаджет; пример статический):

```lua
-- Проверить файл в игровом VFS и вывести его размер
local path = "gamedata/modrules.lua"
if VFS.FileExists(path, VFS.GAME) then
    local data = VFS.LoadFile(path, VFS.GAME)
    Spring.Echo(path, "size:", data and #data or 0)
else
    Spring.Echo("file not found in game VFS:", path)
end

-- Узнать, из какого архива взят файл (unsynced)
if VFS.GetArchiveContainingFile then
    Spring.Echo("archive:", VFS.GetArchiveContainingFile(path, VFS.GAME))
end
```

Проверка архива из командной строки:

```bash
# Посчитать/записать checksum архива (имя должно быть найдено сканером)
./spring --calc-checksum "MyTestGame v1.0"

# Посмотреть, какие архивы найдены и ошибки сканирования:
# в springsettings.cfg задайте LogSections = ArchiveScanner:30,VFS:30
./spring --isolation --isolation-dir /path/to/data --write-dir /tmp/out startscript.txt
```

> `--calc-checksum` работает с архивом, уже найденным сканером: ему нужен
> корректный data-dir/кэш. В окружении без игр/карт эта команда не
> проверялась на реальном архиве (`PARTIAL`). Команды `unzip`/`7z` — примеры
> работы с форматами контейнеров; наличие инструментов в системе не
> проверялось.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Архив `MyGame.7z` или `MyMap.zip` не найден сканером | `ArchiveLoader` распознаёт только `.sd7`/`.sdz`/`.sdd`/`.sdp`/`.sva` | Переименуйте в `.sd7`/`.sdz` (или используйте каталог `.sdd`) |
| Архив есть, но `failed to scan ... please repack this archive with non-solid compression` | Solid-архив 7z, мета-файл читается слишком дорого | Перепакуйте `.sd7` с не-solid сжатием |
| Сканер пишет `missing modinfo.lua/mapinfo.lua` | В корне архива нет `modinfo.lua`/`mapinfo.lua` и не найден `.smf` | Добавьте метаданные в корень архива ([../configuration/modinfo.md](../configuration/modinfo.md)) |
| Synced-Lua не видит файл, хотя он лежит рядом с игрой | Synced-режим по умолчанию — `Mmeb` (только архивы), `VFS.RAW`/`VFS.MENU` запрещены | Положите файл в архив игры/карты/base или проверьте режим VFS ([vfs.md](vfs.md)) |
| Файл не находится из-за регистра/пути | VFS приводит пути к нижнему регистру; вне VFS часть обращений чувствительна к регистру | Используйте нижний регистр и `/` в путях |
| `VFS.Include`: `File not seen by VFS (missing or in different VFS mode)` | Файла нет или выбран неподходящий режим | Проверьте `VFS.FileExists(path, mode)` и режим |
| В headless текстуры DDS выглядят пустыми/dummy | В headless DDS не декодируются, создаётся dummy-битмап 1×1 | Проверяйте текстуры в обычной сборке ([textures.md](textures.md)) |
| Изображение не загружается (`[BMP::Load] invalid bitmap ...`) | Формат не поддерживается сборкой DevIL или файл повреждён | Проверьте формат и `LogSections=Texture,Model,VFS` ([textures.md](textures.md)) |
| Дубликат архива или ошибка `duplicate base content detected` | Одинаковое имя архива в разных data-dir; для basecontent это может вызвать desync | Удалите дубликат из лишнего каталога ([archives.md](archives.md)) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CArchiveLoader` регистрирует фабрики `CPoolArchiveFactory` (`.sdp`),
      `CDirArchiveFactory` (`.sdd`), `CZipArchiveFactory` (`.sdz`),
      `CSevenZipArchiveFactory` (`.sd7`), `CVirtualArchiveFactory` (`.sva`).
      `IsArchiveFile` сравнивает расширение с этим списком.
    - `CArchiveScanner` читает `modinfo.lua`/`mapinfo.lua`, добавляет
      автоматические зависимости (`Spring content v1`, `Map Helper v1`),
      считает SHA-512-контрольные суммы и ведёт кэш
      `cache/ArchiveCache22.lua`.
    - `CVFSHandler` хранит секции `Mod`, `Map`, `Base`, `Menu` и `Temp*`,
      использует `spring::recursive_mutex vfsMutex`; файлы внутри секции
      хранятся в нижнем регистре и отсортированы для бинарного поиска.
    - VFS-режим — строка символов (`r` RAW, `M` Mod, `m` Map, `b` Base,
      `e` Menu, `p` PWD); первый успешный источник выигрывает. Synced-Lua по
      умолчанию использует `Mmeb`, unsynced — `rMmeb`.

??? info "Источники и проверка достоверности"
    Исходники pinned commit: `rts/System/FileSystem/*`,
    `rts/System/LoadSave/*`, `rts/Map/SMF/*`, `rts/Rendering/Models/*`,
    `rts/Rendering/Textures/*`, `rts/System/Sound/*`,
    `rts/Lua/LuaVFS.cpp`, `tools/unitsync/unitsync.cpp`,
    `inventory/file-formats.json`. Статусы форматов сохранены из
    `inventory/file-formats.json` (`VERIFIED_SOURCE`/`PARTIAL`).

## Связанные материалы

- [vfs.md](vfs.md) — виртуальная файловая система и Lua API `VFS.*`
- [archives.md](archives.md) — архивы, сканирование, кэш и checksums
- [configuration.md](configuration.md) — конфигурационные форматы
- [maps.md](maps.md), [models.md](models.md), [textures.md](textures.md),
  [audio.md](audio.md), [replays.md](replays.md),
  [shaders-and-fonts.md](shaders-and-fonts.md)
- [../configuration/index.md](../configuration/index.md) — общая модель
  конфигурации
- [../tools/game-archives.md](../tools/game-archives.md) — упаковка архивов
- [../debugging/logging.md](../debugging/logging.md) — включение секций логов

## Следующий шаг

Переходите к [инструментам Recoil Engine](../tools/index.md), чтобы узнать,
чем упаковывать архивы, проверять runtime и работать с моделями/картами.

<div class="lesson-nav" markdown>

[← Предыдущий раздел: конфигурация](../configuration/index.md){ .md-button }

[Далее: инструменты →](../tools/index.md){ .md-button .md-button--primary .lesson-next }

</div>
