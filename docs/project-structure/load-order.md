# Порядок загрузки

Здесь описано, в какой последовательности движок находит архивы, собирает VFS, загружает определения (defs) и поднимает Lua-окружения. Все сведения проверены по исходникам закреплённого коммита; там, где комментарий в коде расходится с реализацией, это отмечено явно.

## Что важно разработчику игры

Если не углубляться в C++, достаточно запомнить несколько правил:

1. **Метаданные — в корне.** `modinfo.lua` (или `mapinfo.lua` для карты) должен лежать в корне архива; сканер читает его при каждом сканировании.
2. **Defs загружаются в фиксированном порядке:** `unitDefs` → `featureDefs` → `weaponDefs` → `armorDefs` → `moveDefs` → `defs_post`. `modrules.lua` читается отдельно при инициализации правил матча.
3. **Lua-окружения поднимаются так:** `LuaIntro` (во время загрузки) → `LuaRules` (synced и unsynced) → `LuaGaia` (если разрешена и есть в карте) → `LuaUI` → `LuaMenu` (меню/лобби).
4. **Гаджеты и виджеты загружает Lua-обработчик**, а не C++: порядок задают `layer`, `before`/`after`, `orderList` и имя файла.
5. **Не полагайтесь на переопределение файлов между архивами одной секции.** При обычной загрузке (`overwrite = false`) первый добавленный файл остаётся; используйте уникальные имена, явные зависимости или mutators (`overwrite = true`).
6. **Проверяйте `infolog.txt`:** при загрузке видны строки о сканировании, загруженных гаджетах/виджетах и ошибках defs.

## Загрузка игры и defs (сводка)

Базовый `gamedata/defs.lua` из `springcontent.sdz` вызывает загрузчики в таком порядке:

1. `unitDefs` — `gamedata/unitdefs.lua` (или ваша замена): `unitdefs_pre.lua`, `units/*.fbi`, `units/*.lua`, `download_builds.lua`, `unitdefs_post.lua`, проверки удаления некорректных unitdefs;
2. `featureDefs` — `featuredefs.lua`: pre, `features/*.tdf`, `features/*.lua`, post; базовый `featuredefs_post.lua` также обрабатывает `featureDefs` внутри unitdefs;
3. `weaponDefs` — `weapondefs.lua`: pre, `weapons/*.tdf`, `weapons/*.lua`, post, проверка моделей;
4. `armorDefs` — `armordefs.lua` (`armor.txt`);
5. `moveDefs` — `movedefs.lua` (`moveinfo.tdf` или ваша таблица);
6. `defs_post` — общий пост-процессинг (базовый `defs_post.lua` удаляет неиспользуемые movedefs).

`gamedata/modrules.lua` загружается отдельно в `CModInfo::Init` (вызов `LuaParser("gamedata/modrules.lua", SPRING_VFS_MOD_BASE, SPRING_VFS_ZIP)`).

## Lua-окружения и порядок аддонов

### Порядок загрузки окружений

1. **LuaIntro** — экран загрузки (по умолчанию `LuaIntro/main.lua` из basecontent).
2. **LuaRules** — synced (`LuaRules/main.lua`) и unsynced (`LuaRules/draw.lua`). Оба файла обязательны для `CSplitLuaHandle::Init`.
3. **LuaGaia** — если `useLuaGaia` и найден `LuaGaia/main.lua` или `LuaGaia/draw.lua` в секции Map; загружается `CSplitLuaHandle` с режимом `M m b` (`VFS.GAME .. VFS.MAP .. VFS.BASE`).
4. **LuaUI** — `LuaUI/main.lua`, либо `luaui.lua`, если он существует в режиме `M` (или `RAW_FIRST` в devmode).
5. **LuaMenu** — `LuaMenu/main.lua` при показе меню/лобби (до/вне матча).

| Окружение | Synced-часть | Unsynced-часть | Доступ к симуляции |
|---|---|---|---|
| LuaRules | `main.lua` | `draw.lua` | Synced: полный; unsynced: через `SYNCED`/события и LoS-ограничения для чужих данных |
| LuaGaia | `main.lua` | `draw.lua` | Gaia-команда (нейтральные юниты/фичи), полный read/control в synced |
| LuaUI | — | `main.lua` + виджеты | Только данные, видимые игроку (LoS/радар); `WG` для обмена |
| LuaIntro | — | `main.lua` | Ограниченный набор API на время загрузки |
| LuaMenu | — | `main.lua` | Меню/лобби, сеть/файлы |

### Порядок внутри обработчиков

- **Base gadget handler** (`cont/base/springcontent/LuaGadgets/gadgets.lua`) сканирует `LuaRules/Gadgets/*.lua` (или `LuaGaia/Gadgets/`) через `VFS.DirList(..., VFSMODE)`, где `VFSMODE = VFS.ZIP_ONLY`, а в devmode (`Spring.IsDevLuaEnabled()`) — `VFS.RAW_ONLY`. Гаджеты сортируются по `layer` (по возрастанию), затем по `orderList[name]`, затем по имени (`table.sort` в `Initialize`). `InsertGadget` добавляет гаджет и вызывает `gadget:Initialize()`; `UpdateCallIns` регистрирует call-ins, которые есть у гаджетов, через `Script.UpdateCallIn(name)`. Вызовы обёрнуты в `SafeWrap` (ошибка в гаджете удаляет его, кроме `Shutdown`).
- **Base Lua handler** (`cont/base/springcontent/LuaHandler/handler.lua` + `config.lua`) сканирует `ADDON_DIRS` (`LuaUI/Addons/`, `LuaUI/Widgets/`, `LuaUI/SystemAddons/`, `LuaUI/SystemWidgets/`, устаревший `chili/` и `libs/<name>/LuaUI/widgets`), для не-UI окружений — `Lua*/Addons/`, `Lua*/Widgets/` и т. д. Сортировка учитывает `before`/`after`, `api`, `layer` (по умолчанию `math.huge`), порядок в `orderList`, `fromZip` и имя. Для аддона вызываются `Initialize`, затем call-ins (старый синтаксис с `addon:CallIn` поддерживается через ревизию).
- **LuaUI base handler** (`cont/LuaUI/widgets.lua`, если используется старый `cont/LuaUI/main.lua`) сортирует виджеты по `layer` (`whInfo.layer`), затем загружает и вызывает call-ins.

### Порядок вызовов (общий)

- `LuaRules` создаётся при `CGame::LoadLua` до `LuaUI`; `LuaIntro` работает во время загрузки; `GameStart` посылается в `StartPlaying`.
- `Initialize` каждого гаджета/виджета вызывается обработчиком при загрузке; `GameFrame` — каждый сим-кадр (30 Гц), `Update` — каждый draw-кадр для unsynced/LuaUI, `DrawScreen` — при отрисовке UI.
- Точные списки call-ins и их контексты — в [../lua-api/index.md](../lua-api/index.md) и `inventory/callins.json`.

## Технические подробности

??? note "Внутреннее устройство движка (C++): сканирование архивов"
    Общая последовательность `SpringApp` → `FileSystemInitializer`/`DataDirLocater` → `ArchiveScanner` → `CVFSHandler` → `CPreGame`/`CGameSetup` → `CGame` → Lua:

    1. `DataDirLocater` формирует список каталогов данных (приоритеты: `--write-dir`/`SPRING_WRITEDIR`, затем изоляция или домашние/системные каталоги, затем `SPRING_DATADIR`/`SpringData`). Дополнительно `SpringDataRoot` расширяет список корней.
    2. Корни для поиска архивов: `base`, `maps`, `games`, `packages`.
    3. `CArchiveScanner::ScanAllDirs` идёт по `dataDirPaths` **в обратном порядке** (`rbegin()` → `rend()`, «last specified is first scanned») и для каждого корня вызывает `ScanDir`. `ScanDir` обходит подкаталоги (BFS через `deque`) и складывает найденные архивы в `foundArchives` (`push_front`, т. е. в обратном порядке обнаружения).
    4. Для каждого найденного архива `ScanArchive`:
       - открывает его через `ArchiveLoader` по расширению;
       - если есть `mapinfo.lua` — это карта: читает Lua-таблицу, при необходимости ищет `.smf`, добавляет зависимость `Map Helper v1`, ставит `modType = map`;
       - если есть `modinfo.lua` — это игра/база/меню: читает таблицу; для `IsGame()`/`IsMenu()` добавляет зависимость `Spring content v1`;
       - иначе — ошибка «missing modinfo.lua/mapinfo.lua»;
       - проверяет сжатие: архивы с solid-сжатием, где `modinfo.lua`/`mapinfo.lua` читаются «дорого», отклоняются с ошибкой «please repack this archive with non-solid compression» (см. [packaging-and-distribution.md](packaging-and-distribution.md));
       - дубликаты по имени файла: если запись уже была обновлена в этом сканировании, новая игнорируется с сообщением (кроме base-архивов, для которых возможна ошибка duplicate base content).
    5. Результаты кэшируются в `ArchiveCache<INTERNAL_VER>.lua` в каталоге кэша write-dir. Внутренняя версия на `2026.11.11` — `INTERNAL_VER = 22` (`ArchiveScanner.cpp` L62). При смене версии кэш пересобирается; смена версии движка сама по себе не обязана вызывать пересканирование.

    Что содержит `modinfo.lua`/`mapinfo.lua`: `KnownInfoTag` перечисляет известные ключи (без учёта регистра):

    | Ключ | Значение |
    |---|---|
    | `name` | Название (обязательный тег) |
    | `shortname` | Короткое имя |
    | `version` | Версия |
    | `mutator` | Mutator-название |
    | `game`, `shortgame` | Игра для совместимости/лобби |
    | `description` | Описание |
    | `mapfile` | Путь к `.smf` (для карт) |
    | `modtype` | `0` hidden, `1` primary, `3` map, `4` base, `5` menu (обязательный тег) |
    | `depend` | Массив имён архивов-зависимостей |
    | `replace` | Массив заменяемых архивов |
    | `onlyLocal` | Локальный режим (для сетевых ограничений) |

    `depend` и `replace` — зарезервированные ключи (не хранятся как обычные info items, читаются построчно из массива). Кастомные ключи сохраняются в `ArchiveData` (числа/строки/булевы), но таблицы игнорируются.

    Источники: `rts/System/FileSystem/FileSystemInitializer.cpp` L37–L95; `rts/System/FileSystem/ArchiveScanner.cpp` L441–L560, L571–L599, L697–L810, L860–L920, L74–L87, L129–L200; `rts/System/FileSystem/DataDirLocater.cpp` L391–L444, L581–L590; `rts/Game/PreGame.cpp` L248–L275; `rts/Game/Game.cpp` L356–L480, L864–L896; `doc/site/content/changelogs/changelog-2025-01-6.markdown` L191–L193; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L133–L165. `VERIFIED_SOURCE`.

??? note "Внутреннее устройство движка (C++): VFS, секции и AddArchive"
    `CVFSHandler` делит файлы на секции: `Mod` (игры/зависимости-игры), `Map`, `Menu`, `Base` (basecontent). Режим VFS — строка букв, читаемая слева направо; у каждой буквы своя секция (`VFSModes.h`):

    | Буква | Константа | Секция/источник |
    |---|---|---|
    | `M` | `VFS.GAME` / `VFS.MOD` | игры и их зависимости |
    | `m` | `VFS.MAP` | карта |
    | `e` | `VFS.MENU` | меню/лобби |
    | `b` | `VFS.BASE` | basecontent |
    | `r` | `VFS.RAW` | распакованные файлы (unsynced) |
    | `p` | `SPRING_VFS_PWD` | исходный cwd (внутреннее) |

    Комбинированные константы: `VFS.ZIP` = `M m e b`, `VFS.RAW_FIRST` = `r M m e b`, `VFS.ZIP_FIRST` = `M m e b r`, `VFS.ZIP_ONLY` = `ZIP`, `VFS.RAW_ONLY` = `RAW`, `VFS.MOD` = `M`. При поиске по строке режима побеждает первое совпадение слева направо; в `VFS.ZIP` (`Mmeb`) приоритет: игра → карта → меню → base. `SPRING_VFS_RAW` доступен только unsynced-окружениям (в synced игнорируется, `LuaVFS.cpp` L255–L260).

    Реальный порядок `AddArchive`:

    - `CVFSHandler::ReserveArchives` заранее добавляет `Spring content v1` в секцию Base (`AddArchive(..., false)`).
    - `CPreGame::AddMapArchivesToVFS` вызывает `AddArchiveWithDeps(setup->mapName, false)`.
    - `CPreGame::AddModArchivesToVFS`: 1) mutators (если есть) — `AddArchiveWithDeps(mut, true)`; 2) игра — `AddArchiveWithDeps(setup->modName, false)`.
    - `AddArchiveWithDeps` получает список архивов из `ArchiveScanner::GetAllArchivesUsedBy(root)` и добавляет каждый через `AddArchive(name, overwrite)`. `GetAllArchivesUsedBy` обходит граф зависимостей, начиная с **root archive** (индекс 0), затем добавляет зависимости (`deque` + `push_front`, обход в глубину с обратным порядком добавления), удаляет дубликаты и восстанавливает исходный порядок обхода.
    - `AddArchive` раскладывает архив в секцию по `modType` (`modtype::base` → Base, `map` → Map, `primary/hidden` → Mod, `menu` → Menu); если `overwrite == false`, файлы с уже существующими именами в этой секции **пропускаются** (первый добавленный остаётся); если `overwrite == true`, файлы перезаписывают существующие (так работают mutators).

    **Расхождение с комментарием в LuaVFS.cpp:** комментарий-документация в `rts/Lua/LuaVFS.cpp` L85–L105 утверждает, что «каждый загруженный архив переопределяет ранее загруженные», и перечисляет стандартный порядок (автозависимости → зависимости из `modinfo` → архив игры). В фактическом коде `AddArchiveWithDeps(root, false)` добавляет **root первым** и при `overwrite=false` не перезаписывает его файлы зависимостями. Для base-архивов конфликт не возникает, потому что они лежат в отдельной секции Base, которая проверяется позже в режиме `VFS.ZIP` (`Mmeb`). Практический вывод: **не полагайтесь на переопределение файлов между архивами одной секции**; используйте уникальные имена, явные зависимости или `overwrite=true` (mutators). Это поведение выведено из кода (`VERIFIED_SOURCE`), но конкретный сценарий конфликта зависимостей не проверялся запуском (`PARTIAL`).

    Источники: `rts/System/FileSystem/VFSHandler.cpp` L132–L223, L315–L333; `rts/System/FileSystem/ArchiveScanner.cpp` L1533–L1635; `rts/Game/PreGame.cpp` L248–L275; `rts/Lua/LuaVFS.cpp` L85–L105; `rts/System/FileSystem/VFSModes.h` L6–L20; `rts/Lua/LuaVFS.cpp` L154–L186, L250–L265; `doc/site/content/docs/guides/getting-started/vfs-basics.md` L36–L45, L61–L77. `VERIFIED_SOURCE` / `PARTIAL` (поведение при конфликтах на практике) / `DOCUMENTED`.

??? note "Внутреннее устройство движка (C++): CGame::Load и обработчики"
    `CGame::Load` (`rts/Game/Game.cpp`):

    1. `LoadMap(mapFileName)` — загрузка карты (SMF/MapInfo).
    2. `LoadDefs(defsParser)`: создаётся `LuaParser("gamedata/defs.lua", SPRING_VFS_MOD_BASE, SPRING_VFS_ZIP, {true}, {false})`; выполняется `defs.lua` (из Mod, иначе Base); проверяются подтаблицы `UnitDefs`, `FeatureDefs`, `WeaponDefs`, `ArmorDefs`, `MoveDefs` (ошибки бросают `content_error`); затем загружается `gamedata/sounds.lua` (режим `SPRING_VFS_MOD_BASE`) через `sound->LoadSoundDefs`.
    3. `PreLoadSimulation`: `smoothGround.Init`, `moveDefHandler.Init`, `quadField.Init`, `damageArrayHandler.Init`, `explGenHandler.Init`.
    4. `PostLoadSimulation`: `CommonDefHandler::InitStatic`, `weaponDefHandler->Init`, `unitDefHandler->Init`, `featureDefHandler->Init`, инициализация `unitHandler` и др.
    5. `LoadInterface`: камера, ввод, консоль, GUI, `RmlGui::Initialize`.
    6. `LoadFinalize`: `pathManager->Finalize()` и пр.
    7. `LoadLua(false, false)`: `LuaRules`, `LuaGaia`, `LuaUI`.
    8. `StartPlaying`: `GameStart` (через `eventHandler`).

    Источники: `rts/Game/Game.cpp` L356–L480, L573–L670, L672–L770, L771–L895, L1716–L1740; `rts/Sim/Misc/ModInfo.cpp` L162–L190. `VERIFIED_SOURCE`.

## Связанные материалы

- [archives.md](archives.md) — форматы архивов, VFS-режимы и практические правила.
- [directory-layout.md](directory-layout.md) — каталоги игры/карты и точки входа.
- [lua-code-organization.md](lua-code-organization.md) — точки входа, synced/unsynced, обработчики.
- [naming-rules.md](naming-rules.md) — имена, пути и регистр.
- [../getting-started/launch-reference.md](../getting-started/launch-reference.md) — параметры запуска и каталоги данных.

??? info "Источники и проверка достоверности"
    - Все шаги сканирования, VFS и загрузки сверены по исходникам коммита `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`).
    - Таблица `modinfo.lua`/`mapinfo.lua` и `INTERNAL_VER = 22` подтверждены `ArchiveScanner.cpp`; статус `VERIFIED_SOURCE`.
    - Поведение при конфликте имён между зависимостями одной секции выведено из кода, но не проверялось отдельным runtime-тестом (`PARTIAL`).
    - Точные списки call-ins и контекстов — `inventory/callins.json` и [../lua-api/index.md](../lua-api/index.md).

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/System/FileSystem/FileSystemInitializer.cpp L37`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileSystemInitializer.cpp#L37)
    - [`rts/System/FileSystem/ArchiveScanner.cpp L441`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L441)
    - [`rts/Game/PreGame.cpp L248`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L248)
    - [`rts/Game/Game.cpp L356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356)
    - [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)
    - [`doc/site/content/changelogs/changelog-2025-01-6.markdown L191`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L191)
    - [`rts/System/FileSystem/VFSModes.h L6`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSModes.h#L6)
    - [`rts/Lua/LuaVFS.cpp L154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L154)
    - [`rts/System/FileSystem/VFSHandler.cpp L132`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L132)
    - [`rts/Sim/Misc/ModInfo.cpp L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L162)
    - [`cont/base/springcontent/gamedata/defs.lua L21`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs.lua#L21)
    - [`cont/base/springcontent/gamedata/unitdefs.lua L17`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L17)
    - [`rts/Lua/LuaIntro.cpp L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L59)
    - [`rts/Lua/LuaRules.cpp L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22)
    - [`rts/Lua/LuaGaia.cpp L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18)
    - [`rts/Lua/LuaUI.cpp L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90)
    - [`rts/Lua/LuaMenu.cpp L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L57)
    - [`rts/Lua/LuaHandleSynced.cpp L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405)
    - [`cont/base/springcontent/LuaGadgets/gadgets.lua L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26)
    - [`cont/base/springcontent/LuaHandler/handler.lua L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L45)
    - [`cont/LuaUI/widgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua)
    - [`cont/LuaUI/main.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua)
    - [`cont/base/springcontent/LuaHandler/config.lua L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L35)
    - [`rts/Lua/LuaREADME.txt L27`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L27)
    - [`rts/Lua/LuaSyncedRead.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.h)
    - [`rts/Lua/LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp)
