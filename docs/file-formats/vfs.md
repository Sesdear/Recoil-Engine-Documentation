# VFS (виртуальная файловая система)

VFS — виртуальная файловая система Recoil Engine `2026.11.11`
(commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): единый слой доступа к
файлам игры, карты, базового контента и (в отдельных режимах) обычных файлов
на диске. Страница описывает `CFileHandler`/`CVFSHandler`, режимы
`SPRING_VFS_*`, приоритеты поиска, Lua API `VFS.*`, sandboxing и примеры
работы с бинарными данными.

## Что это такое и зачем

В Recoil файлы обычно лежат внутри архивов `.sd7`/`.sdz` или в каталогах
`.sdd`, причём разные архивы могут содержать файлы с одинаковыми путями.
VFS раскладывает архивы по секциям (`Mod`, `Map`, `Base`, `Menu`), объединяет
каталоги и отдаёт первый подходящий файл согласно строке режима.

Пример: игра `MyGame.sd7` содержит `textures/texture1.png` и
`models/model1.mdl`, а `base/springcontent.sdz` — `textures/texture1.png`,
`texture2.png`, `texture3.png`. В VFS получится общее дерево
`textures/{texture1,texture2,texture3}.png` и `models/model1.mdl`; какой
именно `texture1.png` вернётся, зависит от режима поиска и порядка загрузки
архивов. Synced-Lua вообще не имеет доступа к `io`/`os` и обязан
использовать VFS для чтения файлов.

## Режимы VFS (`VFSModes.h`)

Режим — строка из символов; поиск идёт слева направо:

| Символ | Константа | Секция/источник | Lua-имя |
|---|---|---|---|
| `p` | `SPRING_VFS_PWD` | файл относительно исходного CWD (`Platform::GetOrigCWD`) | — |
| `r` | `SPRING_VFS_RAW` | loose-файлы в data-dir'ах (raw FS) | `VFS.RAW` / `VFS.RAW_ONLY` |
| `M` | `SPRING_VFS_MOD` | секция Mod (игра + зависимости, не base/map) | `VFS.GAME` / `VFS.MOD` |
| `m` | `SPRING_VFS_MAP` | секция Map (архив карты) | `VFS.MAP` |
| `b` | `SPRING_VFS_BASE` | секция Base (базовый контент) | `VFS.BASE` |
| `e` | `SPRING_VFS_MENU` | секция Menu (LuaMenu/меню) | `VFS.MENU` |
| ` ` | `SPRING_VFS_NONE` | пустой режим | — |

Комбинированные режимы:

- `SPRING_VFS_ZIP` = `"Mmeb"`, `SPRING_VFS_ZIP_FIRST` = `"Mmebr"`;
- `SPRING_VFS_RAW_FIRST` = `"rMmeb"` (значение по умолчанию для `CFileHandler`);
- `SPRING_VFS_ALL` = `SPRING_VFS_RAW_FIRST`;
- `SPRING_VFS_MOD_BASE` = `"Mb"`, `SPRING_VFS_MAP_BASE` = `"mb"`,
  `SPRING_VFS_MENU_BASE` = `"eb"`, `SPRING_VFS_PWD_ALL` = `"prMmeb"`.

Источник:
[`VFSModes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSModes.h),
[`FileHandler.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileHandler.h#L26-L37).

## Как работает поиск

1. `CFileHandler::Open(fileName, modes)` перебирает символы `modes`:
   - `M/m/b/e` → `vfsHandler->LoadFile(StringToLower(fileName), buffer, section)`;
   - `r` → поиск в raw FS через `dataDirsAccess.LocateFile(fileName)`;
   - `p` → чтение относительно `Platform::GetOrigCWD()` (абсолютные пути для `p`
     отклоняются в `TryReadFromPWD`).
2. Первый успешный источник выигрывает; порядок секций определяется порядком
   символов в режиме (например, `Mmeb` — игра, затем карта, затем base).
3. Путь нормализуется в нижний регистр (`CVFSHandler::GetNormalizedPath`),
   внутри секции файлы хранятся отсортированными по имени и ищутся
   бинарным поиском (`GetFileData`). Сравнение регистронезависимо для VFS,
   но в 2026.06 введена чувствительность к регистру для части файловых
   обращений вне VFS — проверяйте точное имя
   ([`changelog-2026-06.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-06.markdown#L8-L13)).
4. `CFileHandler::FileExists`, `GetFileAbsolutePath`, `GetArchiveContainingFile`
   обходят режимы тем же порядком
   ([`FileHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileHandler.cpp#L110-L300)).

```mermaid
flowchart TD
    F[Запрос файла foo.lua] --> M[Порядок символов mode]
    M -->|M| SE[Поиск в Section::Mod]
    M -->|m| SM[Section::Map]
    M -->|b| SB[Section::Base]
    M -->|e| SN[Section::Menu]
    M -->|r| SR[Loose file через DataDirsAccess::LocateFile]
    SE --> HIT{Найдено?}
    SM --> HIT
    SB --> HIT
    SN --> HIT
    SR --> HIT
    HIT -->|да| R[Первый успешный источник]
    HIT -->|нет| N[Отказ / content_error]
```

### Секции `CVFSHandler`

`CVFSHandler` содержит секции `Mod`, `Map`, `Base`, `Menu`, `Temp` и
временные `TempMod/TempMap/TempBase/TempMenu`. Конструктор вызывает
`ReserveArchives()` и предзагружает `springcontent.sdz` в секцию `Base`
([`VFSHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L52-L420),
[`VFSHandler.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.h#L35-L55)).

- `AddArchive(archiveName, overwrite)` открывает архив и добавляет его файлы в
  секцию по `modType` архива. При `overwrite=false` уже существующие имена
  **пропускаются** (первый загруженный в секции выигрывает); при
  `overwrite=true` добавляется дубликат записи (используется для mutators).
  `AddArchiveWithDeps` загружает **корневой архив первым**, затем зависимости из
  `GetAllArchivesUsedBy` (корень, затем зависимости в глубину). На практике:
  файлы игры перекрывают зависимости/base, если загружены в ту же секцию
  раньше; разные секции разводятся режимом (`VFS.GAME`/`MAP`/`BASE`).
  `LuaVFS.cpp` в комментарии описывает стандартный порядок как «зависимости,
  затем мод», но фактический код `AddArchiveWithDeps`/`overwrite=false` даёт
  приоритет корню, а зависимости лишь дополняют отсутствующие файлы —
  проверено по исходникам (`VERIFIED_SOURCE`, расхождение комментария и кода).
- `RemoveArchive` помечает записи архива пустыми и удаляет их из секции.
- `UnMapArchives(true)`/`ReMapArchives(false)` используются при reload
  (stash `Temp*`).
- Все операции с VFS защищены `spring::recursive_mutex vfsMutex`.
- `GetFileAbsolutePath` возвращает путь на диске **только** для `.sdd`-архивов;
  для `.sd7/.sdz` вернёт пустую строку.

### Приоритеты при загрузке игры и карты

`PreGame`:

1. `AddMapArchivesToVFS(mapName, false)` — карта в секцию `Map` + зависимости
   (`maphelper`).
2. Mutators: `AddArchiveWithDeps(mut, true)` — `overwrite=true`.
3. `AddModArchivesToVFS(modName, false)` — игра в секцию `Mod`.

Источник:
[`PreGame.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L248-L276).
Далее код выбирает секции через режимы:
`LuaRules` — `SPRING_VFS_MOD_BASE` (`Mb`), `LuaGaia` —
`SPRING_VFS_MOD SPRING_VFS_MAP_BASE` (`Mmb`), `MapParser` — `mb`,
`gamedata/defs.lua` — `SPRING_VFS_MOD_BASE`/`SPRING_VFS_ZIP`, модели —
`SPRING_VFS_ZIP`
([`LuaRules.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L62-L65),
[`LuaGaia.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L58-L61),
[`MapParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L19-L20),
[`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L180-L214)).

## Практическая реализация (Lua API)

`LuaVFS` регистрирует общие функции для synced и unsynced, а также
дополнительные — только в unsynced
([`LuaVFS.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L150-L220)).

### Режимы по умолчанию и sandboxing

`LuaVFS::GetModes`:

- в **synced** контексте (если не devmode) `vfsOnly = true`: режим по умолчанию
  `SPRING_VFS_ZIP` (`"Mmeb"`), а `SPRING_VFS_RAW` и `SPRING_VFS_MENU`
  запрещены (`ForbidModes`);
- в **unsynced** (или в devmode) режим по умолчанию `SPRING_VFS_RAW_FIRST`
  (`"rMmeb"`).

Источник:
[`LuaVFS.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L211-L221).
Synced-окружение также не имеет библиотек `io`/`os`/`debug` (кроме встроенного
traceback; `debug` — только в devmode) — см.
[`LuaLibs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L18-L55).
Unsynced открывает `io`, `os`, `debug`, но `io.popen` и
`os.exit/execute/tmpname/getenv` удалены, а `LuaIO::fopen` запрещает
абсолютные пути, `..`, имена `springsettings.cfg`/`springrc`/`.springrc`
([`LuaIO.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L25-L115)).
`LuaIO::SafeWritePath` также запрещает расширения `exe/dll/so/bat/com` и
требует путь внутри write-dir для `remove/rename`.

### Функции

| Функция | Контекст | Описание |
|---|---|---|
| `VFS.Include(filename, environment?, mode?)` | synced/unsynced | Загружает и исполняет Lua-файл; возвращает результат; при ошибке поднимает Lua error с диагностикой `[LuaVFS::Include]...` (включая `"File not seen by VFS (missing or in different VFS mode)"`) |
| `VFS.LoadFile(filename, mode?)` | synced/unsynced | Возвращает содержимое файла строкой или `nil` |
| `VFS.FileExists(filename, mode?)` | synced/unsynced | Проверка наличия |
| `VFS.DirList(dir, pattern?, mode?, recursive?)` | synced/unsynced | Список файлов (слияние секций, дедупликация, сортировка) |
| `VFS.SubDirs(dir, pattern?, mode?, recursive?)` | synced/unsynced | Список подкаталогов |
| `VFS.GetFileAbsolutePath(filename, mode?)` | unsynced | Только для файлов из `.sdd`; иначе `nil` |
| `VFS.GetArchiveContainingFile(filename, mode?)` | unsynced | Имя архива, содержащего файл |
| `VFS.UseArchive(archiveName, func, ...)` | unsynced | Временно (на время `func`) добавляет архив, блокируя VFS; ошибка, если архив уже загружен |
| `VFS.CompressFolder(folder, type="zip", out?, includeFolder?, mode?)` | unsynced | Поддерживает `"zip"`; `"7z"` выдаёт ошибку `"7z-compression is not implemented yet"`; по умолчанию `<folder>.sdz` |
| `VFS.PackU8/U16/U32/S8/S16/S32/F32` | synced/unsynced | Упаковка значений/таблицы в бинарную строку |
| `VFS.UnpackU8/U16/U32/S8/S16/S32/F32` | synced/unsynced | Распаковка из строки (со смещением и опциональным количеством) |
| `VFS.ZlibCompress/Decompress` | synced/unsynced | zlib-сжатие/распаковка строк |
| `VFS.CalculateHash(input, hashType)` | synced/unsynced | `0` = MD5 (base64), `1` = SHA512 (hex) |
| `VFS.VerifyEd25519(message, signature, publicKey)` | synced/unsynced | Проверка подписи Ed25519 (64/32 байта) |
| `VFS.MapArchive` / `VFS.UnmapArchive` | — | **Не экспортируются** в Lua (закомментированы из-за sync-небезопасности); в C++ остались `LuaVFS::MapArchive/UnmapArchive`, но в `PushUnsynced` их нет |

Источник:
[`LuaVFS.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L150-L930)
(включая doc-комментарии и сигнатуры). Дополнительно `LuaArchive` добавляет в
таблицу `VFS` функции `VFS.GetMaps()`, `GetGames()`, `GetAllArchives()`,
`HasArchive()`, `GetLoadedArchives()`, `GetArchivePath()`, `GetArchiveInfo()`,
`GetArchiveDependencies()`, `GetArchiveReplaces()`, `GetArchiveChecksum()`,
`GetNameFromRapidTag()`, `GetAvailableAIs()` — см.
[`LuaArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L20-L200).
Полный справочник сигнатур — [../lua-api/index.md](../lua-api/index.md).

### Пример: чтение и запись бинарных данных из Lua

```lua
-- Unsynced LuaUI/LuaRules/draw.lua: прочитать заголовок файла из игры.
local path = "gamedata/mybinary.dat"
local data = VFS.LoadFile(path, VFS.GAME)
if not data then
    Spring.Echo("file not found in game VFS")
    return
end

if #data >= 8 and data:sub(1, 4) == "MYB1" then
    local version = VFS.UnpackU16(data, 5)      -- смещение 5 (1-based)
    local count   = VFS.UnpackU32(data, 7)
    Spring.Echo("version=", version, "count=", count)
end

-- Собрать бинарный заголовок и сжать:
local header = "MYB1" .. VFS.PackU16(1) .. VFS.PackU32(42)
local packed = VFS.ZlibCompress(header)
local back   = VFS.ZlibDecompress(packed)
assert(back == header)

-- Записать файл можно не через VFS (VFS — read-only), а через io
-- в unsynced LuaRules/LuaUI (путь относительный от writable data-dir):
local f = io.open("mybinary_out.bin", "wb")
if f then
    f:write(header)
    f:close()
end
```

> `Pack*`/`Unpack*` используют **родной порядок байт** (`memcpy` без
> преобразования); в исходнике есть пометка «NOTE: Endianess should be
> handled». Для переносимых форматов используйте явную конверсию
> endianness. `Unpack*` возвращает `nil`, если позиция/длина неверны.
> `VFS.CompressFolder` создаёт zip-архив в write-dir (по умолчанию `.sdz`).

## Производительность VFS

- `CFileHandler::TryReadFromVFS` загружает **весь файл** в `std::vector<uint8_t>`
  через `CVFSHandler::LoadFile`; для больших файлов это выделение памяти при
  каждом открытии (если файл не переиспользуется через `GetBuffer`).
- Для `.sdz`/`.sd7` чтение файла может включать распаковку; `CBufferedArchive`
  кэширует повторно читаемые файлы (начиная со второго обращения) при
  `VFSCacheArchiveFiles = true` (default) и `noCache == false`
  ([`BufferedArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/BufferedArchive.cpp#L32-L74)).
- Поиск в секции — бинарный поиск по отсортированному массиву (O(log N)) под
  мьютексом VFS; операции VFS сериализуются глобальным `vfsMutex`.
- Модели/текстуры/звуки обычно кэшируются на уровне подсистем (модельный кэш,
  `bitmapCache`, `SoundBuffer`), поэтому повторные обращения к VFS возникают
  в основном при загрузке/редиректе.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Synced-Lua не видит loose-файл (`VFS.RAW`) или `VFS.MENU` | В synced-контексте (без devmode) по умолчанию `Mmeb`, а `RAW`/`MENU` запрещены | Файл должен быть в игре/зависимостях/карте/base; проверьте режим явно |
| Файл не найден, хотя есть на диске | VFS-пути в нижнем регистре; `LuaIO`/часть внешних обращений чувствительны к регистру | Используйте нижний регистр и `/`; проверьте `VFS.FileExists(path, mode)` |
| `VFS.Include`: `File not seen by VFS (missing or in different VFS mode)` | Файла нет или выбран неподходящий режим | Проверьте наличие и режим ([`LuaVFS.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L330-L360)) |
| Тормоза/подвисания при использовании `VFS.UseArchive` | Он меняет глобальный VFS на время функции и блокирует другие потоки | Не используйте в горячих путях и в synced-коде (недоступен) |
| `VFS.CompressFolder("...", "7z")` падает | Заглушка `SevenZipFolder`: `"7z-compression is not implemented yet"` | Используйте `"zip"` (`.sdz`) или внешний `7z` |
| Нужно записать файл, а `VFS` не умеет | VFS предоставляет только чтение | Пишите через `io` в unsynced или используйте `VFS.CompressFolder` |
| `VFS.GetFileAbsolutePath` возвращает `nil` | Путь на диске есть только у `.sdd`-архивов; для `.sd7/.sdz` — пустая строка | Ожидайте путь только для `.sdd` или ищите через VFS |
| `VFS.MapArchive`/`UnmapArchive` недоступны | Функции не экспортируются в Lua (sync-небезопасны) | Используйте `VFS.UseArchive` в unsynced-коде |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CFileHandler::Open` перебирает символы режима: для `M/m/b/e`
      вызывает `CVFSHandler::LoadFile` с нормализованным (нижний регистр)
      путём, для `r` — `DataDirsAccess::LocateFile`, для `p` —
      `TryReadFromPWD`. `FileExists`/`GetFileAbsolutePath`/`GetArchiveContainingFile`
      повторяют ту же логику.
    - `CVFSHandler` хранит `archives[section]` (отображение путь → `IArchive*`)
      и `files[section]` (отсортированный массив `FileEntry`);
      `AddArchive` при `overwrite=false` пропускает существующие имена,
      `AddArchiveWithDeps` добавляет корневой архив и зависимости;
      `UnMapArchives`/`ReMapArchives` работают с `Temp*`-секциями при reload.
    - `LoadFile` защищён `spring::recursive_mutex vfsMutex`; бинарный поиск
      идёт по отсортированному массиву. `CBufferedArchive` держит кэш
      прочитанных файлов.
    - `LuaVFS` в synced-режиме (без devmode) принудительно ограничивает
      режимы до `SPRING_VFS_ZIP`; `LuaIO` дополнительно ограничивает запись
      и запрещает опасные пути/расширения.

??? info "Источники и проверка достоверности"
    Исходники pinned commit: `rts/System/FileSystem/VFSHandler.cpp/.h`,
    `FileHandler.cpp/.h`, `VFSModes.h`, `DataDirsAccess.cpp`, `Archives/*`,
    `rts/Lua/LuaVFS.cpp`, `LuaArchive.cpp`, `LuaIO.cpp`, `LuaLibs.cpp`,
    `rts/Game/PreGame.cpp`. Поведение режимов, sandboxing и приоритетов
    подтверждено по исходникам (`VERIFIED_SOURCE`); примеры Lua статические
    и в этом аудите не запускались (`PARTIAL` для примеров).

## Связанные материалы

- [archives.md](archives.md), [index.md](index.md), [configuration.md](configuration.md)
- [../configuration/springsettings.md](../configuration/springsettings.md)
- [../lua-api/index.md](../lua-api/index.md)
- [../debugging/lua-errors.md](../debugging/lua-errors.md)
