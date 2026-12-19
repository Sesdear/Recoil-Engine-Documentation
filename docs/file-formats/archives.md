# Архивы, пакеты и сканирование (`ArchiveScanner`)

Страница описывает, как Recoil Engine `2026.11.11` находит, открывает,
кэширует и проверяет игровые, картные и базовые архивы (`.sd7`, `.sdz`,
`.sdd`, `.sdp`, `.sva`). Она нужна при упаковке игры или карты, диагностике
пропавших файлов и ошибок сканера.

## Что это такое

Архив — это контейнер с файлами игры, карты или базового контента. В Recoil
используются пять расширений архивов, и каждое обрабатывается своим классом:

| Расширение | Тип | Класс | Формат | Назначение |
|---|---|---|---|---|
| `.sd7` | `ARCHIVE_TYPE_SD7` | `CSevenZipArchive` | 7z/LZMA | Игры и карты для распространения |
| `.sdz` | `ARCHIVE_TYPE_SDZ` | `CZipArchive` | ZIP (minizip/zlib) | Игры и карты; ZIP-контейнер |
| `.sdd` | `ARCHIVE_TYPE_SDD` | `CDirArchive` | каталог на диске | Разработка: прямое редактирование |
| `.sdp` | `ARCHIVE_TYPE_SDP` | `CPoolArchive` | pool-архив Rapid (gzip-манифест + pool-файлы) | Rapid-пакеты |
| `.sva` | `ARCHIVE_TYPE_SDV` | `CVirtualArchive` | виртуальный архив в памяти (например, blank map); `WriteToFile()` пишет `.sdz` | Генерируемые карты/архивы |

Фабрики регистрируются в `CArchiveLoader` по расширению (нижний регистр):
[`ArchiveLoader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L17-L31),
[`SevenZipArchive.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/SevenZipArchive.h#L20-L33),
[`ZipArchive.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/ZipArchive.h#L15-L30),
[`DirArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/DirArchive.cpp#L16-L50),
[`PoolArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/PoolArchive.cpp#L31-L110),
[`VirtualArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/VirtualArchive.cpp#L128-L145).

> **`.7z`/`.zip` не распознаются сканером.** `CArchiveLoader::IsArchiveFile`
> сравнивает расширение с зарегистрированными (`sdp/sdd/sdz/sd7/sva`),
> поэтому обычный `MyGame.7z` или `MyMap.zip` не попадёт в `ArchiveCache`.
> Используйте `.sd7`/`.sdz`. `OpenArchive(fileName, type)` может открыть файл
> с явным `type`, но автосканирование и VFS этого не делают
> ([`ArchiveLoader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L34-L78)).

## Зачем это нужно

Игре нужны `modinfo.lua` и файлы `gamedata/`, а карте — `mapinfo.lua` и
`.smf`/`.smt`. Сканер:

- находит архивы в `games/`, `maps/`, `base/`, `packages/` каждого data-dir;
- определяет тип архива (игра, карта, база, меню) по метаданным;
- добавляет зависимости (`Spring content v1`, `Map Helper v1`, ваши
  `depend`);
- считает контрольные суммы и хранит кэш, чтобы не пересканировать всё
  каждый запуск;
- помечает битые архивы в `brokenArchives`.

Без понимания этих правил легко получить «игра не найдена», «дубликат
base content» или отказ загрузить solid-архив.

## Особенности форматов

- **SDD**: читает файлы из каталога рекурсивно; для разработки. При изменении
  `modinfo.lua`/`mapinfo.lua` внутри `.sdd` сканер перечитывает метаданные по
  mtime файла
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L814-L818)).
- **SD7**: 7z-архив; **solid-архивы** могут быть отклонены/предупреждены:
  `CheckCompression` проверяет solid-архивы и для мета-файлов класса 1 выдаёт
  ошибку `"please repack this archive with non-solid compression"`, для класса 2
  — warning
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L570-L597)).
  Поэтому для упаковки игр/карт рекомендуется не-солидный 7z (см.
  [../tools/game-archives.md](../tools/game-archives.md)).
- **SDZ**: ZIP; чтение каждого файла целиком в память через minizip; zip
  поддерживает параллельные потоки (`zipPerThread`)
  ([`ZipArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/ZipArchive.cpp#L70-L165)).
- **SDP**: pool-архив Rapid (`.sdp` — gzip-поток с записями
  `length/name/md5/crc32/size`); содержимое лежит в pool по MD5-пути; в
  `ArchiveScanner` SDP обрабатывается отдельно (`poolFilesInfo`)
  ([`PoolArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/PoolArchive.cpp#L37-L96),
  [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L1015-L1022)).
- **SVA**: виртуальный архив создаётся в памяти (`CVirtualArchiveFactory::AddArchive`);
  используется `BlankMapGenerator` при `InitBlank`/`GAME\MapSeed`;
  `WriteToFile()` сохраняет zip как `<name>.sdz`
  ([`BlankMapGenerator.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L105-L117)).

## Метаданные архива: `modinfo.lua` и `mapinfo.lua`

`CArchiveScanner::ScanArchive`:

1. Открывает архив; при ошибке записывает в `brokenArchives` («Unable to
   open archive»).
2. Проверяет наличие `mapinfo.lua` или `modinfo.lua` в корне:
   - `mapinfo.lua` → карта; если нет ключа `mapfile`, ищет `.smf` в архиве и
     логирует warning о рекомендации указать `mapfile`;
   - `modinfo.lua` → игра/база/меню;
   - ни одного → ищет `.smf` (карта) либо логирует «missing
     modinfo.lua/mapinfo.lua».
3. Для карты автоматически добавляет зависимость **`Map Helper v1`**
   (`maphelper.sdz`); для игры/меню — **`Spring content v1`**
   (`springcontent.sdz`) (в `WriteCache` они фильтруются из явного списка
   зависимостей).
4. Устанавливает `modType`: карта → `3` (`map`); значения для остальных:
   `0 hidden`, `1 primary`, `4 base`, `5 menu`.

Источник:
[`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L741-L825).

### Поля `modinfo.lua`/`mapinfo.lua`

`knownTags` (описание известных ключей; `required=true` для проверки
`ArchiveData::IsValid` — `name` и `modtype`):

- `name`, `shortname`, `version`, `mutator`, `game`, `shortgame`,
  `description`, `mapfile`, `modtype`, `onlyLocal`, `depend` (таблица
  зависимостей), `replace` (таблица заменяемых архивов).

Источник:
[`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L71-L85).
Ключи читаются без учёта регистра (нижний регистр), кроме `depend`/`replace`
(зарезервированы); строки/числа/були сохраняются, таблицы (кроме
`depend`/`replace`) игнорируются. Если `version` не входит в `name`, к `name`
добавляется `" " .. version`; оригинальное имя хранится в `name_pure`
([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L129-L203)).
Подробнее о полях — [../configuration/modinfo.md](../configuration/modinfo.md),
о картах — [maps.md](maps.md).

### Зависимости и замены

- `depend = { "Name 1", ... }` — архивы, которые должны загружаться вместе с
  данным; порядок и рекурсивное раскрытие — см. `GetAllArchivesUsedBy`:
  очередь начинается с корневого архива, затем в глубину добавляются
  зависимости; дубликаты удаляются; при отсутствии зависимости — исключение
  `content_error` (`Dependent archive ... not found`) кроме `UNITSYNC`, где
  зависимость всё равно показывается
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L1533-L1620)).
- `replace = { "OldName", ... }` — архив объявляет, что заменяет перечисленные;
  после сканирования `ScanDirs` перенаправляет `ArchiveInfo` старого имени на
  новый архив (`ai.replaced = lcOriginalName`)
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L499-L529)).
- Имена зависимостей/замен разрешаются через `ArchiveNameResolver::GetGame`
  (точное имя, shortname, rapid tag, `"random"`, `"last"`).

## Где ищутся архивы и приоритеты

- Data-dir'ы определяются `DataDirLocater` (см.
  [../configuration/springsettings.md](../configuration/springsettings.md)):
  первый — writable (или `--write-dir`/`SPRING_WRITEDIR`), затем домашние
  каталоги (`~/.spring`, `${XDG_CONFIG_HOME:-~/.config}/spring` на Linux;
  Windows: `Documents/My Games/Spring`, `Documents/Spring`, `ProgramData/Spring`;
  macOS bundle и т.п.), `/etc/spring/datadir`, `SPRING_DATADIR`/`SpringData`
  ([`DataDirLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L300-L560)).
- В каждом data-dir сканируются корни `base`, `maps`, `games`, `packages`
  (плюс дополнительные из `SpringDataRoot`) — `GetDataDirRoots`
  ([`DataDirLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L590-L596)).
- `ScanAllDirs` перебирает data-dir'ы в обратном порядке и рекурсивно ищет
  архивы (`ScanDir`), исключая архивы внутри каталогов `.sdd` (чтобы не
  сканировать вложенные `.sd7`/`.sdz` внутри `.sdd`). Комментарий в коде: «last
  specified is first scanned»
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L440-L475),
  [`ArchiveScanner.cpp:540-568`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L540-L568)).
- **Дубликаты имён**: пространство имён архивов глобальное; при повторном
  обнаружении архива с тем же именем логируется `found a "..." already in
  "...", ignoring`. Для `baseContentArchives` (`bitmaps.sdz`,
  `springcontent.sdz`, `maphelper.sdz`, `cursors.sdz`) дубликат приводит к
  `user_error` «duplicate base content detected» (может вызвать desync)
  ([`ArchiveScanner.cpp:857-903`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L857-L903)).

### Изоляция и запись

- `--isolation` / `--isolation-dir <dir>` (или `SPRING_ISOLATED`, или файл
  `isolated.txt` рядом с бинарником) ограничивают data-dir одним каталогом
  ([`DataDirLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L59-L79),
  [`DataDirLocater.cpp:430-500`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L430-L500),
  [`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L488-L498)).
- `--write-dir <dir>` / `SPRING_WRITEDIR` задают writable data-dir; движок
  делает `chdir` в него, поэтому `infolog.txt`, реплеи, скриншоты и `cache/`
  создаются там
  ([`DataDirLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L520-L560),
  [`FileSystem.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileSystem.cpp#L944-L948)).

## Кэш `ArchiveCache`

- Файл: `<writable>/cache/ArchiveCache22.lua` (`INTERNAL_VER = 22`,
  `FileSystem::GetCacheDir() = "cache"`); каталог `cache/` помечается
  `CACHEDIR.TAG`.
- Формат: Lua-таблица `local archiveCache = { internalver = 22, archives = { {
  name=..., path=..., modified=..., checksum="<sha512 hex>", replaced=...,
  archiveDataPath=..., modifiedArchiveData=..., filesInfo={...},
  archivedata={... depend={...} } }, ... }, brokenArchives={...},
  poolFiles={...} }`
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L1360-L1450)).
- При старте `ReadCache` читает текущий файл; если его нет — пробует
  `ArchiveCache21/20/19.lua` (сбрасывает хеши/filesInfo) и затем всегда вызывает
  `ScanAllDirs`, который проверяет mtime/путь и обновляет кэш при изменении.
- **Контрольные суммы**: `GetArchiveChecksum` считает SHA-512 по файлам
  архива (имя + содержимое, в нижнем регистре имён, XOR-комбинация), кроме
  файлов, игнорируемых `springignore.txt` и скрытых файлов в корне
  (`^\..*$`)
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L960-L1100)).
  `GetArchiveCompleteChecksumBytes` объединяет хеши архива и всех зависимостей;
  `--calc-checksum "Archive Name"` вычисляет и пишет в кэш, печатает
  `Archive "...", checksum = "..."`
  ([`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L565-L583)).
- `springignore.txt` в корне архива задаёт правила исключения из checksum
  (glob/regex; строки, начинающиеся с `#`, комментарии; `!` — отрицание;
  `/foo` — якорь от корня)
  ([`FileFilter.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileFilter.cpp#L44-L155)).
- Ошибки загрузки архива сохраняются в `brokenArchives`, чтобы не пытаться
  открыть его снова; `--calc-checksum` и `ScanArchive` обновляют кэш
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L700-L740)).

## Практическая реализация

### Как выбрать формат

- **Разработка** — `.sdd` (каталог): правки видны сразу, `modinfo.lua` и
  `mapinfo.lua` перечитываются по mtime.
- **Распространение** — `.sdz` (ZIP) или `.sd7` (7z/LZMA, не solid). Сырые
  `.zip`/`.7z` сканер не примет.
- **Rapid** — `.sdp` (pool-архив), содержимое хранится в pool по MD5-пути.
- **Временные/генерируемые карты** — `.sva` в памяти; при сохранении
  превращается в `.sdz`.

### Пример проверки архива

```bash
# Посчитать/записать checksum архива (имя из archiveCache/списка)
./spring --calc-checksum "MyTestGame v1.0"

# Посмотреть, какие архивы найдены и ошибки сканирования
# в springsettings.cfg: LogSections = ArchiveScanner:30,VFS:30
./spring --isolation --isolation-dir /path/to/data --write-dir /tmp/out startscript.txt
```

> `--calc-checksum` работает с архивом, уже найденным сканером; для него нужен
> корректный data-dir/кэш. В окружении без игр/карт эта команда не проверялась
> на реальном архиве (`PARTIAL`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `MyGame.7z`/`MyMap.zip` не найдены | Сканер распознаёт только `sdp/sdd/sdz/sd7/sva` | Переименуйте/перепакуйте в `.sd7` или `.sdz` |
| `failed to scan ... please repack this archive with non-solid compression` | Solid-архив 7z, первичный мета-файл читается слишком дорого | Перепакуйте `.sd7` без solid-сжатия |
| `missing modinfo.lua/mapinfo.lua` | Нет метаданных в корне и `.smf` не найден | Добавьте `modinfo.lua`/`mapinfo.lua` в корень архива |
| `set the 'mapfile' key in mapinfo.lua ... for faster loading!` | В `mapinfo.lua` карты не указан `mapfile` | Укажите путь к `.smf` в `mapfile` |
| `found a "..." already in "...", ignoring` | Архив с тем же именем найден в другом data-dir | Уберите дубликат; для basecontent это фатально (`duplicate base content detected`) |
| `Dependent archive "..." not found` | Зависимость из `depend` отсутствует | Установите нужный архив или исправьте имя |
| Архив внутри `.sdd` не виден | `ScanDir` намеренно пропускает архивы внутри каталогов `.sdd` | Не вкладывайте `.sd7`/`.sdz` в `.sdd` |
| Изменения в `.sd7`/`.sdz` не подхватились | Архив считается immutable; `filesInfo` для сжатых архивов не кэшируется | Пересоберите архив/обновите кэш (`--calc-checksum`/удалите `cache/ArchiveCache22.lua`) |
| Файл исключён из checksum, хотя не должен | Сработало правило `springignore.txt` или скрытый файл (`^\..*$`) | Проверьте `springignore.txt` в корне архива |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CArchiveLoader` хранит отсортированный массив фабрик
      `{extension, factory}`; `IsArchiveFile` ищет расширение в этом массиве,
      `OpenArchive` создаёт архив через фабрику.
    - `CArchiveScanner` читает/пишет Lua-кэш `ArchiveCache22.lua`
      (`ReadCacheData`/`WriteCacheData`), проверяет `CheckCachedData`
      (mtime/путь, для `.sdd` также mtime `modinfo.lua`/`mapinfo.lua`),
      помечает битые архивы в `brokenArchives`.
    - `GetArchiveChecksum` обходит файлы архива, пропуская `springignore.txt`
      и скрытые файлы корня, и комбинирует SHA-512 хеши; `SBufferedArchive`
      кэширует содержимое файлов для повторных чтений.
    - `--calc-checksum` вызывает `GetArchiveChecksum` и обновляет кэш;
      `ScanArchiveLua` читает `modinfo.lua`/`mapinfo.lua` через `LuaParser` с
      режимом `SPRING_VFS_ZIP`.

??? info "Источники и проверка достоверности"
    Исходники pinned commit: `rts/System/FileSystem/ArchiveLoader.cpp`,
    `ArchiveScanner.cpp`, `ArchiveNameResolver.cpp`, `Archives/*`,
    `DataDirLocater.cpp`, `ConfigSource.cpp`, `FileFilter.cpp`,
    `rts/System/SpringApp.cpp`, `rts/Map/Generation/BlankMapGenerator.cpp`.
    Статусы: `VERIFIED_SOURCE`, если не указано иное; пример `--calc-checksum`
    на реальном архиве не проверялся (`PARTIAL`).

## Связанные материалы

- [vfs.md](vfs.md) — как архивы попадают в VFS и как искать файлы.
- [../configuration/springsettings.md](../configuration/springsettings.md) — data-dir'ы и конфиг.
- [../configuration/modinfo.md](../configuration/modinfo.md) — поля `modinfo.lua`.
- [../tools/game-archives.md](../tools/game-archives.md) — упаковка `.sd7/.sdz`.
- [../configuration/modrules.md](../configuration/modrules.md) — правила игры.
