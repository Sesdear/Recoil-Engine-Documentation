# Виртуальная файловая система (VFS)

> Источники: `rts/System/FileSystem/VFSHandler.{h,cpp}`, `VFSModes.h`, `FileHandler.{h,cpp}`,
> `ArchiveScanner.{h,cpp}`, `ArchiveLoader.{h,cpp}`, `Archives/*`, `FileSystemInitializer.{h,cpp}`,
> `DataDirLocater.cpp`, `DataDirsAccess.*`, `rts/System/FileSystem/GZFileHandler.*`. Pinned commit
> `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Форматы архивов — в разделе документации `docs/file-formats`
> (если он доступен) и в `rts/System/FileSystem/Archives/*`.

## 1. Назначение

VFS скрывает от движка и модов физическое расположение файлов: игра, карта, базовый контент и меню
представляются как набор архивов, наложенных в определённом порядке. Мод может переопределять файлы базы,
мутатор — мод, карта — иметь собственные `LuaGaia`/`LuaRules` и т.д. Доступ к «реальной» ФС (запись, PWD)
выполняется отдельно через `CFileHandler` в режимах `raw`/`pwd`.

```mermaid
flowchart LR
  DataDirs["DataDirLocater<br/>writeDir + dataDirs"] --> AS["CArchiveScanner<br/>сканирует архивы, читает ModInfo/MapInfo, кэш"]
  AS --> VFS["CVFSHandler<br/>sections: Mod, Map, Base, Menu (+Temp)"]
  VFS --> AL["CArchiveLoader<br/>.sdp/.sdd/.sdz/.sd7/.sdv"]
  AL --> AR["IArchive: PoolArchive, DirArchive, ZipArchive, SevenZipArchive, VirtualArchive"]
  FH["CFileHandler<br/>SPRING_VFS_* режимы"] --> VFS
  FH --> Raw["PWD / Raw FS"]
  FH --> GZ["CGZFileHandler"]
  Scripts["Lua VFS / LuaArchive / LuaZip"] --> VFS
  Scripts --> Raw
```

## 2. Секции и режимы поиска

`CVFSHandler` хранит для каждой секции **список файлов** (`std::array<std::vector<FileEntry>, Section::Count> files`)
и **карту архивов** (`archives`), где `FileEntry = pair<normalizedPath, FileData{archive*, size}>`. Секции:
`Mod`, `Map`, `Base`, `Menu`, а также временные `TempMod`, `TempMap`, `TempBase`, `TempMenu`
([VFSHandler.h:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.h#L30), [VFSHandler.h:147](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.h#L147) — `VERIFIED_SOURCE`).

Режимы `CFileHandler` (`SPRING_VFS_*`, [VFSModes.h:6](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSModes.h#L6)):

| Константа | Значение | Секция/источник |
|---|---|---|
| `SPRING_VFS_PWD` | `"p"` | текущая рабочая директория (PWD) |
| `SPRING_VFS_RAW` | `"r"` | реальная ФС (read/write через data dirs) |
| `SPRING_VFS_MOD` | `"M"` | секция `Mod` |
| `SPRING_VFS_MAP` | `"m"` | секция `Map` |
| `SPRING_VFS_BASE` | `"b"` | секция `Base` |
| `SPRING_VFS_MENU` | `"e"` | секция `Menu` |
| `SPRING_VFS_MOD_BASE` | `"Mb"` | mod + base |
| `SPRING_VFS_MAP_BASE` | `"mb"` | map + base |
| `SPRING_VFS_MENU_BASE` | `"eb"` | menu + base |
| `SPRING_VFS_ZIP` | `"Mmb e"` (`"Mmbe"`) | все VFS-секции: mod, map, base, menu |
| `SPRING_VFS_RAW_FIRST` | `"r" + ZIP` | сначала raw FS, затем VFS |
| `SPRING_VFS_ZIP_FIRST` | ZIP + `"r"` | сначала VFS, затем raw FS |
| `SPRING_VFS_PWD_ALL` | `"p" + RAW_FIRST` | PWD, raw, VFS |

`CFileHandler` ([FileHandler.h:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileHandler.h#L22) — `VERIFIED_SOURCE`) — потокобезопасный для чтения, пока не добавляются новые архивы:
- `Open(fileName, modes)`: пытается открыть в порядке символов режима (`TryReadFromPWD`, `TryReadFromRawFS`,
  `TryReadFromVFS` для соответствующей секции); `FileExists()` истинно, если хотя бы один способ успешен;
  `IsBuffered()` — если прочитано из VFS; `LoadStringData` читает в строку.
- `FileExists(filePath, modes)` — статическая проверка без открытия.
- `FindFiles`, `DirList`, `SubDirs` — поиск по raw/FS с учётом `modes` и wildcard.
- При чтении из VFS файл копируется в `fileBuffer` (буферизация), `loadCode` указывает код загрузки.

## 3. Архивы и `CArchiveLoader`

`CArchiveLoader` ([ArchiveLoader.cpp:12](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L12) — `VERIFIED_SOURCE`) регистрирует фабрики по расширениям/типам:

| Тип (`ArchiveTypes.h`) | Расширение | Класс |
|---|---|---|
| `ARCHIVE_TYPE_SDP` | `.sdp` | `CPoolArchive` (pool; контент-адресуемый пул) |
| `ARCHIVE_TYPE_SDD` | `.sdd` | `CDirArchive` (директория) |
| `ARCHIVE_TYPE_SDZ` | `.sdz` | `CZipArchive` |
| `ARCHIVE_TYPE_SD7` | `.sd7` | `CSevenZipArchive` |
| `ARCHIVE_TYPE_SDV` | `.sdv` | `CVirtualArchive` |
| `ARCHIVE_TYPE_BUF` | — | `CBufferedArchive` (обёртка, не создаётся напрямую) |

([ArchiveTypes.h:6](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/ArchiveTypes.h#L6) — `VERIFIED_SOURCE`.)
`IArchive` (`Archives/IArchive.h`) — общий интерфейс: `NumFiles`, `FindFile`, `GetFile`, `FileName`, `FileSize`,
`FileInfo`, `HasLowReadingCost`, `CalcHash`; имена файлов регистронезависимы (`lcNameIndex` хранит lower-case →
`fileId`), для «тяжёлых» архивов используется семафор параллельного доступа (`parallelAccessNum`,
`counting_semaphore<32>`) ([IArchive.h:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/IArchive.h#L28) — `VERIFIED_SOURCE`).
`ZipArchive`/`SevenZipArchive` имеют статические `archiveLock`, `BufferedArchive` — `spring::spinlock`.

## 4. `CVFSHandler`: добавление и поиск

- `AddArchive(archiveName, overwrite)`:
  - проверяет `insertAllowed`; находит `ArchiveData` в `archiveScanner` (`GetArchivePath`), определяет секцию по
    `modType` (mod/map/base/menu), использует временную секцию `Temp*` как кэш открытого `IArchive`;
  - если архив уже открыт — переиспользует его; иначе `archiveLoader.OpenArchive(path)`;
  - очищает `files[Temp]`, добавляет файлы из архива в `files[rawSection]` (с учётом `overwrite`), переносит
    архивы/файлы из временной секции в постоянную.
  ([VFSHandler.cpp:132](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L132) — `VERIFIED_SOURCE`).
- `AddArchiveWithDeps(name, overwrite)`: получает `archiveScanner->GetAllArchivesUsedBy(name)`, добавляет
  зависимости по порядку, затем сам архив; при ошибке бросает `content_error`.
- `GetFileData(normalizedPath, section)` ищет файл с конца вектора `files[section]` (последний добавленный
  переопределяет предыдущий), возвращает `{ar*, size}` или `{nullptr, -1}`; `LoadFile` читает из архива,
  `FileExists` возвращает `1` (есть), `0` (пустой путь) или `-1` (нет); `GetFileAbsolutePath`/`GetFileArchiveName`
  работают только для `CDirArchive`/имени архива.
  ([VFSHandler.cpp:406](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L406) — `VERIFIED_SOURCE`).
- `HasArchive`, `RemoveArchive`, `DeleteArchives`, `UnMapArchives`/`ReMapArchives`, `SwapArchiveSections`
  используются при загрузке/релоаде (см. `FileSystemInitializer::Reload`).
- Все методы `CVFSHandler`, работающие с `files`/`archives`, защищены глобальным `spring::recursive_mutex
  vfsMutex` (`GrabLock`/`FreeLock`, `GetGlobalInstance`, `AddArchive`, `HasArchive`, `GetFileData` и т.д.);
  `CFileHandler` можно использовать из других потоков (например, звук), пока VFS не изменяется
  ([VFSHandler.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L34) — `VERIFIED_SOURCE`).
- В `CVFSHandler::ReserveArchives()` при создании добавляется базовый контент
  (`CArchiveScanner::GetSpringBaseContentName()` = `"Spring content v1"`) ([VFSHandler.cpp:314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L314) — `VERIFIED_SOURCE`).

## 5. `CArchiveScanner`

`CArchiveScanner` ([ArchiveScanner.h:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.h#L35) — `VERIFIED_SOURCE`):

- Сканирует data-dir'ы (`ScanAllDirs`/`ScanDirs`), находит архивы, читает `ModInfo.lua`/`MapInfo.lua` (через
  `LuaParser`), определяет тип (`modtype::hidden/primary/reserved/map/base/menu`), зависимости (`dependencies`),
  замены (`replaces`), имя/версию/описание, `onlyLocal` и т.д.
- `ArchiveData` — метаданные архива; `GetMaps`, `GetPrimaryMods`, `GetAllMods`, `GetAllArchives`,
  `ArchiveFromName`, `NameFromArchive`, `MapNameToMapFile`, `GetArchivePath`.
- Кэш: `cacheFile` (обычно `cache/archivecache...`), `ReadCache`/`WriteCache`; проверяет `modified`/`modTime`
  файлов, пересчитывает изменённые; `CheckCachedData`.
- Хэши: `GetArchiveSingleChecksumBytes(name)` (SHA-512 содержимого архива без зависимостей) и
  `GetArchiveCompleteChecksumBytes(name)` (с зависимостями); `CheckArchive(name, serverChecksum, clientChecksum)`
  сравнивает и бросает/логирует; `GetArchiveSingleChecksum`/`GetArchiveCompleteChecksum` возвращают первые 4
  байта. Хэши используются в `GameData`/`NETMSG_GAMEDATA` и `PreGame` ([ArchiveScanner.h:130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.h#L130), [GameData.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.cpp#L37) — `VERIFIED_SOURCE`).
- Параллельное хэширование файлов — `for_mt` в `ArchiveScanner.cpp:995`, `:1040`; сканер защищён
  `spring::recursive_mutex scannerMutex` и `std::atomic<uint32_t> numScannedArchives`.

## 6. Инициализация, data-dir'ы и кэш

- `FileSystemInitializer::PreInitializeConfigHandler()`: `DataDirLocater::LocateDataDirs()`, `ChangeCwdToWriteDir()`,
  `ConfigHandler::Instantiate(configSource, safemode)`, опционально установка `name` ([FileSystemInitializer.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileSystemInitializer.cpp#L40) — `VERIFIED_SOURCE`).
- `FileSystemInitializer::InitializeTry()`: `dataDirLocater.Check()`, `archiveScanner = new CArchiveScanner()`,
  `CVFSHandler::SetGlobalInstance(new CVFSHandler("SpringVFS"))`; `Initialize()` может выполняться в отдельном
  потоке `fsInitThread` (VFSI/watchdog) ([FileSystemInitializer.cpp:81](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileSystemInitializer.cpp#L81) — `VERIFIED_SOURCE`).
- `DataDirLocater`: изоляция (`SPRING_ISOLATED`, `isolated.txt`, `--isolation`, `--isolation-dir`), `--write-dir`,
  `SpringData`/`SpringDataRoot` config, список `dataDirs` (writeDir + дополнительные read-only). Файлы конфигурации
  `ConfigLocater` использует `GetWriteDirPath()` и `GetDataDirPaths()`.
- `FileSystemInitializer::Reload()`: `vfsHandler->UnMapArchives(true)` (сохраняет открытые архивы в `Temp*`),
  `archiveScanner->Reload()`.

## 7. Lua и VFS

- `LuaVFS` (`rts/Lua/LuaVFS.cpp`) предоставляет `VFS.*` (`VFS.Open`, `VFS.FileExists`, `VFS.DirList`, ...) с
  режимами `VFS.RAW`, `VFS.MOD`/`VFS.GAME`, `VFS.MAP`, `VFS.BASE`, `VFS.MENU`, `VFS.ZIP`, `VFS.RAW_FIRST`,
  `VFS.ZIP_FIRST`; `PushSynced` и `PushUnsynced` различаются набором функций/запретами (например, запись/RAW в
  synced-контексте ограничена) ([LuaVFS.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L212) — `VERIFIED_SOURCE`).
- `LuaArchive` (`rts/Lua/LuaArchive.cpp`) и `LuaZip`/`LuaVFSDownload` дают Lua-скриптам доступ к архивам/загрузке;
  `LuaZipFileReader/Writer` в synced/unsynced имеют разные наборы (`PushSynced`/`PushUnsynced`).
- В synced Lua `VFS`/`loadstring` требуют осторожности: чтение файлов с диска в synced-коде может отличаться между
  клиентами, если файлы/архивы различаются — см. [../networking/desync.md](../networking/desync.md). Глобальный
  `dofile`/`loadfile`/`require` в synced-состоянии удалены.

## 8. Ограничения и типичные ошибки

| Проблема | Причина | Источник |
|---|---|---|
| Файл не находится | Неверный режим (`SPRING_VFS_RAW_FIRST` vs `SPRING_VFS_ZIP_FIRST`); архив не добавлен/не в сканере; имя с обратными слэшами/чувствительно к регистру? (VFS нормализует к lower-case, но raw FS — нет) | `VFSHandler.cpp:406`, `FileHandler.cpp` |
| Мод не переопределяет файл | `overwrite=false` или порядок добавления: `files` просматривается с конца, поэтому более поздний архив должен иметь приоритет; мутаторы добавляются до мода (`AddModArchivesToVFS` вызывает `AddArchiveWithDeps(mut, true)` затем mod `false`) | `PreGame.cpp:259`, `VFSHandler.cpp:132` |
| `AddArchiveWithDeps` throws `content_error` | Зависимость отсутствует/не найдена в `archiveScanner` | `VFSHandler.cpp:210` |
| Утечка/падение при reload | `UnMapArchives`/`ReMapArchives` должны вызываться до/после очистки; `CFileHandler` нельзя использовать после удаления VFS-архива, на который он ссылается | `VFSHandler.cpp:335` |
| Луа-скрипт читает файл, которого нет у другого клиента | Разные data-dir/архивы → desync | [../networking/desync.md](../networking/desync.md) |
