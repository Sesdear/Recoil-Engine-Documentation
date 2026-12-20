# Архивы и VFS

Страница описывает форматы архивов Recoil, режимы VFS и практические правила их использования. Факты проверены по `rts/System/FileSystem/` и `rts/Lua/LuaVFS.cpp`.

## Поддерживаемые форматы

| Формат | Расширение | Класс/фабрика | Особенности |
|---|---|---|---|
| 7-Zip (LZMA) | `.sd7` | `CSevenZipArchiveFactory` (`"sd7"`, `SevenZipArchive.h` L25) | Лучшее сжатие; для метафайлов (`modinfo.lua`, `mapinfo.lua`, `modoptions.lua` и т. п.) важна скорость чтения — **не делайте архив solid**, иначе сканер может отклонить его |
| ZIP (Deflate) | `.sdz` | `CZipArchiveFactory` (`"sdz"`, `ZipArchive.h` L20) | Простой обмен, открывается стандартными zip-утилитами; те же требования к не-solid для метафайлов |
| Каталог | `.sdd` | `CDirArchiveFactory` (`DirArchive.cpp` L14-L17) | Обычная папка; удобна для разработки, не рекомендуется для релиза (производительность, риск потери структуры) |
| Pool (Rapid) | `.sdp` + `pool/` | `CPoolArchiveFactory` (`PoolArchive.cpp` L24) | Индексный файл на архив; содержимое лежит в `pool/<2hex>/<hash>.gz`; используется Rapid/`pr-downloader` |
| Виртуальный архив | `.sva` | `CVirtualArchiveFactory` (`VirtualArchive.cpp` L15) | Виртуальное объединение архивов/файлов (внутренний механизм; на диске может не существовать как единый файл) |

Дополнительно:

- `.smf`/`.smd` — собственно карта и её метаданные;
- `.sdfz` — демо/реплей (не архив игры; аргумент командной строки);
- `.7z`/`.zip` как *внешние* контейнеры не являются игровыми архивами: для установки игр переименуйте/упакуйте с `.sd7`/`.sdz` или используйте `.sdd`. (В релизных ассетах движка `.7z` — это упаковка установки, а не игровой архив.)

??? note "Внутреннее устройство движка (C++): фабрики архивов"
    - Типы и фабрики: `rts/System/FileSystem/Archives/ArchiveTypes.h`; `IArchiveFactory.h` L16–L33; `ZipArchive.h` L20; `SevenZipArchive.h` L25; `DirArchive.cpp` L14–L17; `PoolArchive.cpp` L24; `VirtualArchive.cpp` L15; `ArchiveLoader.cpp` L20–L90.
    - `ArchiveLoader` выбирает фабрику по расширению в нижнем регистре (`GetExtensionLowerCase`).
    - Источник также: `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L133–L166. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## Требование к не-solid архивам

`CArchiveScanner::CheckCompression` проверяет: если архив solid (`ar->CheckForSolid()`), то для каждого файла, который «дорого читать» (`HasLowReadingCost(fid) == false`), определяется класс метафайла:

- класс 1 (первичные метафайлы: `mapinfo.lua`, `modinfo.lua`) — **ошибка**: «reading primary meta-file ... too expensive; please repack this archive with non-solid compression»; архив помечается как повреждённый;
- класс 2 (вторичные: `modoptions.lua`, `engineoptions.lua`, `validmaps.lua`, `luaai.lua`, `armor.txt`, `springignore.txt`, каталоги `sidepics/`, `gamedata/`, `units/`, `features/`, `weapons/`) — предупреждение в лог;
- остальные — игнорируются.

Поэтому при упаковке `.sd7`:

```bash
7z a -t7z -m0=lzma -mx=9 -mfb=64 -md=32m -ms=off game.sd7 .
```

`-ms=off` отключает solid-сжатие. Для `.sdz` (ZIP) solid-сжатия нет по формату. Шаблонные `pack.sh` используют именно `-ms=off`.

??? note "Внутреннее устройство движка (C++): CheckCompression"
    `CheckCompression` реализован в `rts/System/FileSystem/ArchiveScanner.cpp` L99–L120, вызывается при `ScanArchive` (L571–L599). `docker-build-v2/scripts/package.sh` для релизов движка использует solid-сжатие, но это установочный архив, а не игровой; шаблоны `examples/templates/minimal-game/pack.sh` и `rts-starter/pack.sh` используют `-ms=off`. Статус: `VERIFIED_SOURCE`.

## VFS-режимы

`VFSModes.h` (строки 6–20):

??? note "Внутреннее устройство движка (C++)"

    ```c
    #define SPRING_VFS_PWD  "p"
    #define SPRING_VFS_RAW  "r"
    #define SPRING_VFS_MOD  "M"
    #define SPRING_VFS_MAP  "m"
    #define SPRING_VFS_BASE "b"
    #define SPRING_VFS_MENU "e"
    #define SPRING_VFS_ZIP        "Mmeb"
    #define SPRING_VFS_RAW_FIRST  "rMmeb"
    #define SPRING_VFS_ZIP_FIRST  "Mmebr"
    ```

| Lua-константа | Строка | Значение |
|---|---|---|
| `VFS.GAME` (`VFS.MOD`) | `M` | Архивы игры и её зависимостей-игр |
| `VFS.MAP` | `m` | Архив карты |
| `VFS.BASE` | `b` | Basecontent-архивы (`springcontent.sdz`, ...) |
| `VFS.MENU` | `e` | Архив меню/лобби |
| `VFS.RAW` (`VFS.RAW_ONLY`) | `r` | Файлы вне архивов (только unsynced) |
| `VFS.ZIP` (`VFS.ZIP_ONLY`) | `Mmeb` | Поиск по архивам: игра → карта → меню → base |
| `VFS.RAW_FIRST` | `rMmeb` | Сначала loose-файлы, затем архивы |
| `VFS.ZIP_FIRST` | `Mmebr` | Сначала архивы, затем loose-файлы |

Поиск по строке режима идёт **слева направо**: первое найденное совпадение побеждает. Например, `VFS.GAME .. VFS.MAP` (`Mm`) сначала смотрит в игру, затем в карту; если файл есть в игре, он затеняет карту. В `VFS.ZIP` (`Mmeb`) приоритет: игра → карта → меню → base. `VFS.RAW` доступен только unsynced-окружениям; synced-код не может читать loose-файлы (попытка `SPRING_VFS_RAW` в synced игнорируется — см. `LuaVFS.cpp` L255–L260 и комментарий о `vfsOnly`).

### Примечание о `VFS.ZIP` и документации

В `vfs-basics.md` (L72) написано, что `VFS.ZIP = VFS.GAME .. VFS.MAP .. VFS.BASE`, но в исходниках `SPRING_VFS_ZIP` включает также `VFS_MENU` (`"Mmeb"`), а `LuaVFS.cpp` L164/L183 подтверждает `VFS.ZIP "Mmeb"`. Ориентируйтесь на исходники: в обычном матче секция Menu пуста, поэтому разница проявляется только при загруженном меню/лобби.

??? note "Внутреннее устройство движка (C++): секции и порядок поиска"
    - `CVFSHandler` хранит отдельные списки файлов для секций `Mod`, `Map`, `Menu`, `Base` (и временные копии для reload). При загрузке архива `GetModTypeSection` выбирает секцию по `modType`: `hidden` (0) и `primary` (1) → Mod; `map` (3) → Map; `base` (4) → Base; `menu` (5) → Menu.
    - Приоритет при поиске по строке режима задаётся порядком букв, а не временем загрузки. Внутри одной секции действует правило `AddArchive`: `overwrite = false` (обычная загрузка игры/карты) — существующие имена файлов не перезаписываются; фактически побеждает архив, добавленный раньше в рамках `AddArchiveWithDeps`. `overwrite = true` используется для mutators (`PreGame.cpp` L268): файлы мутатора перезаписывают существующие.
    - `ReserveArchives` заранее добавляет `Spring content v1` в Base, так что basecontent доступен как fallback. Расхождение комментария в `LuaVFS.cpp` L85–L105 с фактическим порядком в `AddArchive` подробнее описано в [load-order.md](load-order.md).
    - Источники: `rts/System/FileSystem/VFSModes.h` L6–L20; `rts/Lua/LuaVFS.cpp` L154–L186, L250–L265, L164–L165; `rts/System/FileSystem/VFSHandler.cpp` L77–L93, L132–L207, L315–L333; `rts/Game/PreGame.cpp` L248–L275; `rts/System/FileSystem/ArchiveScanner.cpp` L1533–L1635; `doc/site/content/docs/guides/getting-started/vfs-basics.md` L36–L45, L61–L77. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## API VFS в Lua

Основные функции (`rts/Lua/LuaVFS.cpp`):

| Функция | Назначение |
|---|---|
| `VFS.Include(path, env?, mode?)` | Выполнить Lua-файл в окружении `env` (или текущем) и вернуть результат |
| `VFS.LoadFile(path, mode?)` | Вернуть содержимое файла строкой |
| `VFS.FileExists(path, mode?)` | Проверить существование файла |
| `VFS.DirList(dir, pattern?, mode?, recursive?)` | Получить список файлов |
| `VFS.SubDirs(dir, pattern?, recursive?)` | Получить список подкаталогов |
| `VFS.UseArchive(name, func)` | Временно подключить архив на время вызова; `VFS.MapArchive`/`VFS.UnmapArchive` временно удалены (см. [../migration/from-spring.md](../migration/from-spring.md)) |
| `VFS.GetAvailableAIs()`, `VFS.DownloadArchive` и др. | Отдельные функции (см. [../lua-api/index.md](../lua-api/index.md)) |

Типичный пример из документации (`LuaVFS.cpp` L443–L446) — проверить файл только в архиве карты:

```lua
if VFS.FileExists("mapconfig/custom_lava_config.lua", VFS.MAP) then
    -- только карта
end
```

Чтение файла из игры с fallback на карту и базу:

```lua
local config = VFS.Include("gamedata/my_config.lua", nil, VFS.GAME .. VFS.MAP .. VFS.BASE)
```

Здесь `VFS.GAME .. VFS.MAP .. VFS.BASE` даёт строку режима `Mmb`: движок проверит файл сначала в игре, затем в карте, затем в base.

Проверка наличия loose-файла (только unsynced):

```lua
local data = VFS.LoadFile("my_ui_local_settings.lua", VFS.RAW_FIRST)
```

`VFS.RAW_FIRST` (`rMmeb`) сначала ищет распакованный файл вне архива и только потом обращается к архивам.

??? info "Источники и проверка достоверности (VFS API)"
    - `rts/Lua/LuaVFS.cpp` L287–L490, L647–L740; `doc/site/content/docs/guides/getting-started/vfs-basics.md` L36–L77; `doc/site/content/docs/guides/migrating-from-spring.md` L168–L172. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## Rapid-хранилище (`pool/` + `packages/` + `rapid/`)

Для Rapid (унаследованная система доставки контента):

```text
data-dir/
├── rapid/<host>/<game>/versions.gz   # теги → пакеты
├── packages/<md5>.sdp                # индекс архива: список файлов/хэшей
└── pool/<2hex>/<hash>.gz             # сжатые файлы по хэшу
```

- `.sdp` (PoolArchive) ссылается на файлы в `pool/`.
- `pr-downloader` загружает/обновляет такое хранилище; документация предупреждает о нестабильности `repos.springrts.com` и рекомендует для новых проектов GitHub Releases/свой CDN/лаунчер.
- Соответствие формата описано в `PoolArchive.h`; `ArchiveLoader` распознаёт `.sdp`.

??? info "Источники и проверка достоверности (Rapid)"
    - `rts/System/FileSystem/Archives/PoolArchive.h` L34–L62; `PoolArchive.cpp`; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L219–L270; `doc/site/content/docs/guides/getting-started/vfs-basics.md` L12–L20. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## Практические рекомендации

1. **Разработка** — `.sdd` в `games/`/`maps/`; быстрый цикл правка → запуск без переупаковки.
2. **Релиз** — `.sdz` (ZIP) или `.sd7` (7z/LZMA, non-solid для метафайлов); проверьте распаковку и наличие `modinfo.lua`/`mapinfo.lua` в корне.
3. **Зависимости** — перечисляйте в `depend = {...}` в порядке, соответствующем вашим ожиданиям; помните о фактическом поведении `AddArchive` (см. [load-order.md](load-order.md)) и избегайте конфликтов имён.
4. **Локальные модификации** — используйте `VFS.RAW_FIRST`/`VFS.RAW` в unsynced-коде; synced-код должен читать только архивы.
5. **Контрольные суммы** — для архивов можно считать `--calc-checksum` (последовательно, не параллельно) и/или использовать `files.md5.gz` в релизных установках движка (не в игре).
6. **Не кладите в архив** `.git/`, `dist/`, локальные конфиги/логи; dot-файлы игнорируются при контрольной сумме, но всё равно занимают место.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `reading primary meta-file ... too expensive; please repack this archive with non-solid compression` | `.sd7` собран с solid-сжатием, и `modinfo.lua`/`mapinfo.lua` читается слишком дорого | Перепакуйте с `-ms=off` или используйте `.sdz` |
| Архив игры не распознаётся | Расширение не `.sd7`/`.sdz`/`.sdd` или `modinfo.lua` не в корне | Проверьте расширение и корень архива; обычный `.zip`/`.7z` переименуйте/перепакуйте |
| Файл из игры не виден в LuaUI | Использован режим без секции `M` (например, `VFS.RAW` или только `VFS.MAP`) | Укажите `VFS.ZIP`/`VFS.RAW_FIRST` или явную строку `VFS.GAME .. ...` |
| Файл из loose-каталога не читается из synced-кода | `VFS.RAW` запрещён в synced | Храните файлы в архиве игры и читайте через `VFS.GAME`/`VFS.ZIP` |
| `VFS.MapArchive`/`VFS.UnmapArchive` отсутствуют | Эти функции временно удалены | Используйте `VFS.UseArchive(name, func)` или проверьте раздел миграции |

??? info "Источники и проверка достоверности"
    - `rts/System/FileSystem/ArchiveScanner.cpp` L571–L599, L957–L1060; `rts/System/SpringApp.cpp` L158–L164; `doc/site/content/docs/guides/getting-started/vfs-basics.md` L47–L59. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.
    - Практические рекомендации соответствуют поведению `AddArchive`/`CheckCompression` и шаблонным `pack.sh` (`VERIFIED_SOURCE` / `VERIFIED_TEST` для создания архивов).

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/Lua/LuaVFS.cpp L154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L154)
    - [`rts/System/FileSystem/Archives/ArchiveTypes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/ArchiveTypes.h)
    - [`rts/System/FileSystem/Archives/IArchiveFactory.h L16`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/IArchiveFactory.h#L16)
    - [`rts/System/FileSystem/Archives/ZipArchive.h L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/ZipArchive.h#L20)
    - [`rts/System/FileSystem/ArchiveLoader.cpp L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L20)
    - [`rts/System/FileSystem/ArchiveScanner.cpp L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L99)
    - [`rts/System/FileSystem/VFSModes.h L6`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSModes.h#L6)
    - [`rts/System/FileSystem/VFSHandler.cpp L77`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L77)
    - [`rts/Game/PreGame.cpp L248`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L248)
    - [`rts/System/FileSystem/Archives/PoolArchive.h L34`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/PoolArchive.h#L34)
    - [`rts/System/FileSystem/Archives/PoolArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/PoolArchive.cpp)
    - [`rts/System/SpringApp.cpp L158`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L158)

## Связанные материалы

- [naming-rules.md](naming-rules.md) — имена файлов, расширений и путей.
- [packaging-and-distribution.md](packaging-and-distribution.md) — упаковка, контрольные суммы и публикация.
- [load-order.md](load-order.md) — порядок загрузки и приоритеты архивов.
- [../lua-api/namespaces/vfs-01.md](../lua-api/namespaces/vfs-01.md) — справочник `VFS.*`.
