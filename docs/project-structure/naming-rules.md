# Правила именования и пути

Большинство ошибок «файл не найден» связано с регистром, разделителями
путей или расширением. Ниже — правила, подтверждённые исходниками.

## 1. VFS-пути: нижний регистр и `/`

- Внутри `CVFSHandler` путь нормализуется:
  `FileSystem::GetNormalizedPath(StringToLower(rawPath))`
  (`VFSHandler.cpp` L406-L409). Имена файлов при добавлении архива также
  приводятся к нижнему регистру (`AddArchive`, `StringToLower(ar->FileName(fid))`).
- В документации Lua VFS прямо указано: **«Spring's VFS is lowercase only»**,
  рекомендуется использовать Linux-разделитель `/` (`"foo/bar.txt"`, а не
  `"foo\bar.txt"`). Параметры функций `VFS.*` документированы как
  «lowercase only» (`rts/Lua/LuaVFS.cpp` L107-L109, L301 и др.).
- С `2026.06` часть файловых обращений стала регистрозависимой
  (changelog `2026-06` L11), поэтому не полагайтесь на «авось
  сработает»: используйте точные имена, а для Lua/VFS — нижний регистр.

**Практика:** `LuaUI/Widgets/hello_hud.lua`, `LuaRules/Gadgets/starter_gameplay.lua`,
`objects3d/starter_tank.s3o`, `unittextures/starter_unit.tga`. В коде
ссылайтесь на них как `objectname = "starter_tank.s3o"` (имя файла в
`objects3d/`). В прямых VFS-вызовах (`VFS.Include`, `VFS.FileExists`,
`VFS.LoadFile`) путь задаётся относительно корня архива; `CVFSHandler`
нормализует его к нижнему регистру, но документация LuaVFS предписывает
сразу использовать нижний регистр и разделитель `/`. Обратите внимание: в
basecontent и примерах встречаются `LuaRules/main.lua` с заглавными
буквами как **имя файла на диске**, а движок нормализует строку внутри
VFS; на Linux это работает благодаря `lcNameIndex`. Для новых файлов
лучше следовать нижнему регистру в VFS-путях и не зависеть от регистра.

> Источники: `rts/System/FileSystem/VFSHandler.cpp` L178-L179, L406-L409;
> `rts/Lua/LuaVFS.cpp` L107-L109, L301, L400, L449, L486;
> `doc/site/content/changelogs/changelog-2026-06.markdown` L10-L11;
> `rts/System/FileSystem/Archives/DirArchive.cpp` L37-L48 (индекс
> `lcNameIndex`); `rts/System/FileSystem/Archives/IArchive.cpp` L19
> (поиск по нижнему регистру). `VERIFIED_SOURCE` / `DOCUMENTED`.

## 2. Имена архивов и расширения

| Расширение | Тип | Внутри `ArchiveLoader` | Назначение |
|---|---|---|---|
| `.sd7` | 7-Zip/LZMA | `CSevenZipArchiveFactory` (`"sd7"`) | Игры/карты, лучшее сжатие; для `modinfo.lua`/`mapinfo.lua` желательно non-solid |
| `.sdz` | ZIP (Deflate) | `CZipArchiveFactory` (`"sdz"`) | Игры/карты; совместим с zip-инструментами |
| `.sdd` | каталог | `CDirArchiveFactory` (`"sdd"`) | Разработка; не рекомендуется для релиза (производительность/целостность) |
| `.sdp` | pool-манифест | `CPoolArchiveFactory` (`"sdp"`) | Rapid-хранилище (`packages/*.sdp` + `pool/`) |
| `.sva` | виртуальный архив | `CVirtualArchiveFactory` (`"sva"`) | Внутренние/виртуальные архивы (импорт из ZIP/архивов) |
| `.sdfz` (и др. demo) | демо/реплей | `CDemoReader` | Не игра/карта; запускается как аргумент CLI |

Точное расширение (`sdz`, `sd7`, `sdd`, `sdp`, `sva`) задаётся фабриками
в `rts/System/FileSystem/Archives/`; `ArchiveLoader` сопоставляет его с
расширением файла (`GetExtensionLowerCase`). Имя файла архива может быть
любым, но для лобби/лобби-совместимости используйте читаемое имя;
отображаемое имя игры берётся из `modinfo.lua`, а не из имени файла.

> Источники: `rts/System/FileSystem/Archives/ArchiveTypes.h`;
> `rts/System/FileSystem/Archives/DirArchive.cpp` L14-L17;
> `ZipArchive.h` L20; `SevenZipArchive.h` L25; `PoolArchive.cpp` L24;
> `VirtualArchive.cpp` L15; `rts/System/FileSystem/ArchiveLoader.cpp`
> L14-L90; `rts/System/LoadSave/DemoFileExtension.cpp`. `VERIFIED_SOURCE`.

### Регистр расширений

`ArchiveLoader::IsArchiveFile` и `OpenArchive` используют
`FileSystem::GetExtensionLowerCase(fileName)`, поэтому `.SD7`, `.Sdz` и т.
п. распознаются как архив. Но для совместимости с внешними скриптами и
сортировкой используйте нижний регистр расширений (`.sd7`, `.sdz`, `.sdd`).

> Источники: `rts/System/FileSystem/ArchiveLoader.cpp` L45-L85.
> `VERIFIED_SOURCE`.

## 3. Имена внутри `modinfo.lua` и `mapinfo.lua`

- Имена полей читаются без учёта регистра (`ArchiveData` приводит ключи к
  нижнему регистру; `CArchiveScanner::ArchiveData` L138-L150).
- Значение `name` — отображаемое имя; движок формирует
  `name_versioned` = `name + " " + version`, если версия не входит в
  `name` (`ArchiveData` L180-L200). В строке `--game`/`--map` обычно
  указывается именно `name_versioned` (например, `"Minimal Recoil Game
  0.1.0"`).
- `modtype` — число/строка, приводимая к int (`GetInt` при чтении
  `modtype`): `0` hidden, `1` primary, `3` map, `4` base, `5` menu.
- `depend`/`replace` — массивы строк (ключи 1..N), не таблицы с
  произвольными ключами; `ArchiveData` читает их через `SubTable` и
  `KeyExists(1..N)`.
- Имя игры/карты не должно содержать лишних пробелов/конфликтов; для
  карт без `name` в `mapinfo.lua` имя берётся из basename `.smf`
  (`ArchiveScanner.cpp` L784-L793).

> Источники: `rts/System/FileSystem/ArchiveScanner.cpp` L74-L87, L129-L200,
> L221-L247, L784-L805; `rts/System/FileSystem/ArchiveScanner.h` L32-L92.

## 4. Имена моделей, текстур и скриптов

| Сущность | Поле def | Где ищется файл | Регистр/путь |
|---|---|---|---|
| Модель юнита | `objectName` (raw: `objectname`) | `objects3d/<modelName>` (модель может быть без расширения; парсеры пробуют расширения) | имя файла точное; используйте расширения `.s3o`, `.3do`, `.gltf`, `.glb` |
| Модель фичи | `object` (raw: `object`) | `objects3d/<object>` | то же |
| Модель снаряда/оружия | `model` | `objects3d/<model>` (и проверка `objects3d/<model>.s3o/.3do`) | то же |
| Текстура S3O | имя внутри S3O | сначала `<texName>` в VFS, затем `unittextures/<texName>` | `Bitmap::Load`; путь из S3O хранится строкой |
| Текстурный атлас 3DO | `unittextures/tatex/...` | фиксированный путь (PALETTE.PAL, teamtex.txt и т. п.) | basecontent |
| Buildpic юнита | `buildPic` (raw: `buildpic`) | `unitpics/<buildPicName>` / `unitpics/<unitName>.{dds,png,pcx,bmp}` | fallback-цепочка в `UnitDrawerData` |
| Скрипт юнита | `script` (raw: `script`) | `scripts/<script>` (по умолчанию `scripts/<unitName>.cob`) | COB или Lua (LUS); отсутствие `.cob` не ошибка, если LUS-фреймворк не загружает |
| Звук | `soundStart`, `sounds.*` и т. п. | `sounds/<name>.wav` / `sounds/<name>` (через `LoadSoundFile`) | в defs можно указывать и полный VFS-путь (например `sounds/Weapons/foo.wav` — см. примеры) |
| Шейдер | в коде/шейдерных скриптах | `shaders/GLSL/...`, `shaders/ARB/...` | basecontent содержит базовые |
| Иконка/курсор | UI/gamedata | `icons/`, `bitmaps/`, `anims/`, `unittextures/...` | зависит от конкретного API |

> Источники: `rts/Rendering/Models/IModelParser.cpp` L214, L325;
> `rts/Rendering/Textures/S3OTextureHandler.cpp` L78-L82, L159-L165;
> `rts/Rendering/Textures/3DOTextureHandler.cpp` L197-L212;
> `rts/Rendering/Units/UnitDrawerData.cpp` L526-L536;
> `rts/Sim/Units/UnitDef.cpp` L649-L650;
> `rts/Sim/Misc/CommonDefHandler.cpp` L58-L80;
> `cont/base/springcontent/gamedata/unitdefs.lua` L130-L150;
> `cont/base/springcontent/gamedata/weapondefs.lua` L111-L130.
> `VERIFIED_SOURCE`.

### Практические правила именования

1. **Имя unitdef** (ключ таблицы) — уникальное, без пробелов (движок
   предупреждает о whitespace в имени и приводит к нижнему регистру в
   `UnitDefHandler`). Используйте `snake_case`: `aurora_tank`, `ember_factory`.
2. **Имя weapondef** — уникальное, без пробелов; на него ссылаются
   `weapons`/`explodeAs` и `GetWeaponDef` (поиск идёт по нижнему регистру).
3. **Имя movedef** — уникальное, без пробелов; значение
   `movementClass` в unitdef должно совпадать с `name` movedef (сравнение
   после `StringToLower`).
4. **Имя featuredef** — уникальное; используется как ключ и в
   `FeatureDefs` (индексы с 1).
5. **Имена файлов** — латиница, цифры, `_`, `-`, `.`; без пробелов в путях
   к Lua/моделям/скриптам (пробелы допустимы в именах ассетов, но требуют
   аккуратности в Lua и на разных ОС).
6. **`springignore.txt`** — дополнительные правила игнорирования файлов
   при вычислении контрольной суммы архива; синтаксис как у regex-правил
   (`IFileFilter::AddRule`). Файлы в корне архива с именем, начинающимся с
   точки (`.`), игнорируются автоматически (с `2025.01`).

> Источники: `rts/Sim/Units/UnitDefHandler.cpp` L40-L70;
> `rts/Sim/Units/UnitDef.cpp` L600-L606;
> `rts/Sim/MoveTypes/MoveDefHandler.cpp` L120-L155;
> `rts/System/FileSystem/ArchiveScanner.cpp` L957-L971;
> `doc/site/content/changelogs/changelog-2025-01-6.markdown` L39-L41.
> `VERIFIED_SOURCE` / `DOCUMENTED`.

## 5. Ссылки на файлы и пути в Lua

- `VFS.Include/ LoadFile/ FileExists/ DirList` принимают VFS-путь
  относительно корня архива (`"gamedata/defs.lua"`, `"LuaUI/Widgets/foo.lua"`).
- `VFS`-пути не должны начинаться с `/` для поиска внутри VFS (это не
  POSIX-корень; абсолютные пути доступны только `VFS.RAW`/unsynced для
  чтения с диска). Используйте полный путь на диске только через
  `VFS.RAW`/`io` в unsynced.
- В Lua-коде игры пути к подключаемым файлам обычно пишут с заглавными
  папками (`LuaHandler/handler.lua`, `LuaUI/Widgets/...`) — это работает
  благодаря нормализации VFS, но новые файлы лучше называть в нижнем
  регистре и не смешивать стили.

> Источники: `rts/Lua/LuaVFS.cpp` L107-L109, L287-L310, L395-L490;
> `rts/System/FileSystem/VFSHandler.cpp` L406-L409. `VERIFIED_SOURCE`.

## Типичные ошибки

| Ошибка | Причина | Исправление |
|---|---|---|
| `Failed to load ...` в Lua при существующем файле | Неверный путь/регистр/расширение или файл не в той секции VFS | Проверьте VFS-путь (нижний регистр, `/`), листинг архива, режим (`VFS.RAW` vs `VFS.GAME`) |
| `removed ... missing model file` | `objectName` не совпадает с файлом в `objects3d/` | Сверьте имя и расширение модели |
| `WARNING: Couldn't find a MoveClass named ...` | `movementClass` не совпадает с `name` movedef (или movedef удалён base `defs_post.lua`) | Проверьте `movedefs.lua`; помните, что base `defs_post.lua` удаляет неиспользуемые movedefs |
| Дубликат имени гаджета/виджета | Обработчик считает `name` уникальным идентификатором | Переименуйте `GetInfo().name` |
| Модель/текстура не найдена в Windows/Linux | Используются разные соглашения регистра файлов | Приводите имена файлов к нижнему регистру в VFS-путях и проверяйте на целевой ОС |

> Источники: `cont/base/springcontent/gamedata/defs_post.lua`;
> `cont/base/springcontent/LuaGadgets/gadgets.lua` L230-L270;
> `cont/base/springcontent/LuaHandler/handler.lua` L575-L635;
> `rts/Rendering/Textures/S3OTextureHandler.cpp` L78-L82.
> `VERIFIED_SOURCE`.

См. также: [archives.md](archives.md), [directory-layout.md](directory-layout.md),
[../getting-started/first-steps.md](../getting-started/first-steps.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`rts/Lua/LuaVFS.cpp L107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L107)
- [`rts/System/FileSystem/VFSHandler.cpp L178`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L178)
- [`doc/site/content/changelogs/changelog-2026-06.markdown L10`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-06.markdown#L10)
- [`rts/System/FileSystem/Archives/DirArchive.cpp L37`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/DirArchive.cpp#L37)
- [`rts/System/FileSystem/Archives/IArchive.cpp L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/IArchive.cpp#L19)
- [`rts/System/FileSystem/Archives/ArchiveTypes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/ArchiveTypes.h)
- [`rts/System/FileSystem/ArchiveLoader.cpp L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L14)
- [`rts/System/LoadSave/DemoFileExtension.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp)
- [`rts/System/FileSystem/ArchiveScanner.cpp L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L74)
- [`rts/System/FileSystem/ArchiveScanner.h L32`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.h#L32)
- [`rts/Rendering/Models/IModelParser.cpp L214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L214)
- [`rts/Rendering/Textures/S3OTextureHandler.cpp L78`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L78)
- [`rts/Rendering/Textures/3DOTextureHandler.cpp L197`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/3DOTextureHandler.cpp#L197)
- [`rts/Rendering/Units/UnitDrawerData.cpp L526`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Units/UnitDrawerData.cpp#L526)
- [`rts/Sim/Units/UnitDef.cpp L649`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L649)
- [`rts/Sim/Misc/CommonDefHandler.cpp L58`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CommonDefHandler.cpp#L58)
- [`cont/base/springcontent/gamedata/unitdefs.lua L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L130)
- [`cont/base/springcontent/gamedata/weapondefs.lua L111`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/weapondefs.lua#L111)
- [`rts/Sim/Units/UnitDefHandler.cpp L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.cpp#L40)
- [`rts/Sim/MoveTypes/MoveDefHandler.cpp L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L120)
- [`doc/site/content/changelogs/changelog-2025-01-6.markdown L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L39)
- [`cont/base/springcontent/gamedata/defs_post.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs_post.lua)
- [`cont/base/springcontent/LuaGadgets/gadgets.lua L230`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L230)
- [`cont/base/springcontent/LuaHandler/handler.lua L575`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L575)
