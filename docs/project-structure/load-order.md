# Порядок загрузки

Здесь описано, в какой последовательности движок находит архивы, собирает
VFS, загружает определения (defs) и поднимает Lua-окружения. Все сведения
проверены по исходникам закреплённого коммита; там, где комментарий в коде
расходится с реализацией, это отмечено явно.

## 1. Общая схема

```mermaid
sequenceDiagram
    participant App as SpringApp
    participant FS as FileSystemInitializer / DataDirLocater
    participant AS as ArchiveScanner
    participant VFS as CVFSHandler
    participant Pre as CPreGame / CGameSetup
    participant Game as CGame
    participant Lua as LuaHandles

    App->>FS: LocateDataDirs + init config/log
    FS->>AS: ScanAllDirs (data-dir roots)
    App->>Pre: Startup (start-script / --game + --map)
    Pre->>VFS: AddArchiveWithDeps(map, false)
    Pre->>VFS: mutators (true), AddArchiveWithDeps(game, false)
    Game->>VFS: LoadMap, LoadDefs (gamedata/defs.lua)
    Game->>Game: PreLoad / PostLoad Simulation
    Game->>Game: LoadInterface + LoadFinalize
    Game->>Lua: LoadLua -> LuaRules, LuaGaia, LuaUI
    Lua->>Lua: GameStart / GameFrame ...
```

> Источники: `rts/System/FileSystem/FileSystemInitializer.cpp` L37-L95;
> `rts/System/FileSystem/ArchiveScanner.cpp` L441-L510;
> `rts/Game/PreGame.cpp` L248-L275;
> `rts/Game/Game.cpp` L356-L480, L864-L896. `VERIFIED_SOURCE`.

## 2. Сканирование архивов

1. `DataDirLocater` формирует список каталогов данных (приоритеты:
   `--write-dir`/`SPRING_WRITEDIR`, затем изоляция или домашние/системные
   каталоги, затем `SPRING_DATADIR`/`SpringData`). Дополнительно
   `SpringDataRoot` расширяет список корней.
2. Корни для поиска архивов: `base`, `maps`, `games`, `packages`.
3. `CArchiveScanner::ScanAllDirs` идёт по `dataDirPaths` **в обратном
   порядке** (`rbegin()` → `rend()`, «last specified is first scanned») и
   для каждого корня вызывает `ScanDir`. `ScanDir` обходит подкаталоги
   (BFS через `deque`) и складывает найденные архивы в `foundArchives`
   (`push_front`, т. е. в обратном порядке обнаружения).
4. Для каждого найденного архива `ScanArchive`:
   - открывает его через `ArchiveLoader` по расширению;
   - если есть `mapinfo.lua` — это карта: читает Lua-таблицу, при
     необходимости ищет `.smf`, добавляет зависимость `Map Helper v1`,
     ставит `modType = map`;
   - если есть `modinfo.lua` — это игра/база/меню: читает таблицу; для
     `IsGame()`/`IsMenu()` добавляет зависимость `Spring content v1`;
   - иначе — ошибка «missing modinfo.lua/mapinfo.lua»;
   - проверяет сжатие: архивы с solid-сжатием, где `modinfo.lua`/`mapinfo.lua`
     читаются «дорого», отклоняются с ошибкой «please repack this archive
     with non-solid compression» (см. [packaging-and-distribution.md](packaging-and-distribution.md));
   - дубликаты по имени файла: если запись уже была обновлена в этом
     сканировании, новая игнорируется с сообщением (кроме base-архивов, для
     которых возможна ошибка duplicate base content).
5. Результаты кэшируются в `ArchiveCache<INTERNAL_VER>.lua` в каталоге
   кэша write-dir. Внутренняя версия на `2026.11.11` — см.
   `ArchiveScanner.cpp` (`INTERNAL_VER`). При смене версии кэш
   пересобирается; смена версии движка сама по себе не обязана вызывать
   пересканирование.

> Источники: `rts/System/FileSystem/DataDirLocater.cpp` L391-L444,
> L581-L590; `rts/System/FileSystem/ArchiveScanner.cpp` L441-L560,
> L571-L599, L697-L810, L860-L920; `ArchiveScanner.cpp` L62
> (`INTERNAL_VER = 22` на `2026.11.11`);
> `doc/site/content/changelogs/changelog-2025-01-6.markdown` L191-L193.
> `VERIFIED_SOURCE`.

### Что содержит `modinfo.lua`/`mapinfo.lua`

`KnownInfoTag` в `ArchiveScanner.cpp` перечисляет известные ключи:

| Ключ (без учёта регистра) | Значение |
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

`depend` и `replace` — зарезервированные ключи (не хранятся как обычные
info items, читаются построчно из массива). Кастомные ключи сохраняются в
`ArchiveData` (числа/строки/булевы), но таблицы игнорируются.

> Источники: `rts/System/FileSystem/ArchiveScanner.cpp` L74-L87, L129-L200;
> `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md`
> L133-L165. `VERIFIED_SOURCE`.

## 3. Загрузка архивов в VFS (приоритеты и секции)

`CVFSHandler` делит файлы на секции: `Mod` (игры/зависимости-игры),
`Map`, `Menu`, `Base` (basecontent). Режим VFS — строка букв, читаемая
слева направо; у каждой буквы своя секция (`VFSModes.h`):

| Буква | Константа | Секция/источник |
|---|---|---|
| `M` | `VFS.GAME` / `VFS.MOD` | игры и их зависимости |
| `m` | `VFS.MAP` | карта |
| `e` | `VFS.MENU` | меню/лобби |
| `b` | `VFS.BASE` | basecontent |
| `r` | `VFS.RAW` | распакованные файлы (unsynced) |
| `p` | `SPRING_VFS_PWD` | исходный cwd (внутреннее) |

Комбинированные константы: `VFS.ZIP` = `M m e b`, `VFS.RAW_FIRST` =
`r M m e b`, `VFS.ZIP_FIRST` = `M m e b r`, `VFS.ZIP_ONLY`=`ZIP`,
`VFS.RAW_ONLY`=`RAW`, `VFS.MOD`=`M`.

> Источники: `rts/System/FileSystem/VFSModes.h` L6-L20;
> `rts/Lua/LuaVFS.cpp` L154-L186; `doc/site/content/docs/guides/getting-started/vfs-basics.md`
> L61-L77. `VERIFIED_SOURCE` / `DOCUMENTED`.

### Реальный порядок AddArchive

- `CVFSHandler::ReserveArchives` заранее добавляет `Spring content v1` в
  секцию Base (`AddArchive(..., false)`).
- `CPreGame::AddMapArchivesToVFS` вызывает
  `AddArchiveWithDeps(setup->mapName, false)`.
- `CPreGame::AddModArchivesToVFS`:
  1. mutators (если есть) — `AddArchiveWithDeps(mut, true)`;
  2. игра — `AddArchiveWithDeps(setup->modName, false)`.
- `AddArchiveWithDeps` получает список архивов из
  `ArchiveScanner::GetAllArchivesUsedBy(root)` и добавляет каждый через
  `AddArchive(name, overwrite)`.
- `GetAllArchivesUsedBy` обходит граф зависимостей, начиная с **root
  archive** (он получает индекс 0), затем добавляет зависимости
  (используется `deque` и `push_front`, обход в глубину с обратным
  порядком добавления), удаляет дубликаты и восстанавливает исходный
  порядок обхода.
- `AddArchive`:
  - раскладывает архив в секцию по `modType` (`modtype::base` → Base,
    `map` → Map, `primary/hidden` → Mod, `menu` → Menu);
  - если `overwrite == false`, файлы с уже существующими именами в этой
    секции **пропускаются** (первый добавленный файл остаётся);
  - если `overwrite == true`, файлы перезаписывают существующие (так
    работают mutators).

**Расхождение с комментарием в LuaVFS.cpp:** комментарий-документация в
`rts/Lua/LuaVFS.cpp` L85-L105 утверждает, что «каждый загруженный архив
переопределяет ранее загруженные», и перечисляет стандартный порядок
(автозависимости → зависимости из `modinfo` → архив игры). В фактическом
коде `AddArchiveWithDeps(root, false)` добавляет **root первым** и при
`overwrite=false` не перезаписывает его файлы зависимостями. Для
base-архивов конфликт не возникает, потому что они лежат в отдельной
секции Base, которая проверяется позже в режиме `VFS.ZIP` (`Mmeb`).
Практический вывод: **не полагайтесь на переопределение файлов между
архивами одной секции**; используйте уникальные имена, явные зависимости
или `overwrite=true` (mutators). Это поведение выведено из кода
(`VERIFIED_SOURCE`), но конкретный сценарий конфликта зависимостей не
проверялся запуском (`PARTIAL`).

> Источники: `rts/System/FileSystem/VFSHandler.cpp` L132-L223, L315-L333;
> `rts/System/FileSystem/ArchiveScanner.cpp` L1533-L1635;
> `rts/Game/PreGame.cpp` L248-L275;
> `rts/Lua/LuaVFS.cpp` L85-L105. `VERIFIED_SOURCE` (код) / `PARTIAL`
> (поведение при конфликтах на практике).

## 4. Загрузка игры и defs

`CGame::Load` (rts/Game/Game.cpp):

1. `LoadMap(mapFileName)` — загрузка карты (SMF/MapInfo).
2. `LoadDefs(defsParser)`:
   - создаётся `LuaParser("gamedata/defs.lua", SPRING_VFS_MOD_BASE, SPRING_VFS_ZIP, {true}, {false})`;
   - `LoadDefs` выполняет `defs.lua` (из Mod, иначе Base);
   - проверяет наличие подтаблиц `UnitDefs`, `FeatureDefs`, `WeaponDefs`,
     `ArmorDefs`, `MoveDefs`; ошибки бросают `content_error`;
   - затем загружает `gamedata/sounds.lua` (режим `SPRING_VFS_MOD_BASE`)
     через `sound->LoadSoundDefs`.
3. `PreLoadSimulation`: `smoothGround.Init`, `moveDefHandler.Init`,
   `quadField.Init`, `damageArrayHandler.Init`, `explGenHandler.Init`.
4. `PostLoadSimulation`: `CommonDefHandler::InitStatic`,
   `weaponDefHandler->Init`, `unitDefHandler->Init`,
   `featureDefHandler->Init`, инициализация `unitHandler` и др.
5. `LoadInterface`: камера, ввод, консоль, GUI, `RmlGui::Initialize`.
6. `LoadFinalize`: `pathManager->Finalize()` и пр.
7. `LoadLua(false, false)`: `LuaRules`, `LuaGaia`, `LuaUI`.
8. `StartPlaying`: `GameStart` (через `eventHandler`).

> Источники: `rts/Game/Game.cpp` L356-L480, L573-L670, L672-L770,
> L771-L895, L1716-L1740; `rts/Sim/Misc/ModInfo.cpp` L162-L190.
> `VERIFIED_SOURCE`.

### Порядок внутри `gamedata/defs.lua`

Базовый `defs.lua`:

1. `LoadDefs('unitDefs')` — `gamedata/unitdefs.lua` (или ваша замена),
   внутри: `unitdefs_pre.lua` (если есть), `units/*.fbi`,
   `units/*.lua`, `download_builds.lua`, `unitdefs_post.lua` (если есть),
   проверки удаления invalid unitdefs;
2. `LoadDefs('featureDefs')` — `featuredefs.lua`: pre, `features/*.tdf`,
   `features/*.lua`, post; плюс `featuredefs_post.lua` в базовом
   загрузчике (обрабатывает `featuredefs` внутри unitdefs);
3. `LoadDefs('weaponDefs')` — `weapondefs.lua`: pre, `weapons/*.tdf`,
   `weapons/*.lua`, post, проверка моделей;
4. `LoadDefs('armorDefs')` — `armordefs.lua` (`armor.txt`);
5. `LoadDefs('moveDefs')` — `movedefs.lua` (`moveinfo.tdf` или ваша
   таблица);
6. `LoadDefs('defs_post')` — общий пост-процессинг (базовый
   `defs_post.lua` удаляет неиспользуемые movedefs).

`gamedata/modrules.lua` загружается отдельно в `CModInfo::Init` (вызов
`LuaParser("gamedata/modrules.lua", SPRING_VFS_MOD_BASE, SPRING_VFS_ZIP)`).

> Источники: `cont/base/springcontent/gamedata/defs.lua` L21-L61;
> `cont/base/springcontent/gamedata/unitdefs.lua` L17-L180;
> `weapondefs.lua` L17-L130; `featuredefs.lua` L17-L100;
> `movedefs.lua` L1-L45; `armordefs.lua` L1-L50;
> `defs_post.lua`; `rts/Sim/Misc/ModInfo.cpp` L162-L190.
> `VERIFIED_SOURCE`.

## 5. Lua-окружения и порядок аддонов

### Порядок загрузки окружений

1. **LuaIntro** — используется во время загрузки (экран загрузки; по
   умолчанию `LuaIntro/main.lua` из basecontent).
2. **LuaRules** — synced (`LuaRules/main.lua`) и unsynced
   (`LuaRules/draw.lua`). Оба обязательны для `CSplitLuaHandle::Init`.
3. **LuaGaia** — если `useLuaGaia` и найден `LuaGaia/main.lua` или
   `LuaGaia/draw.lua` в секции Map; загружается `CSplitLuaHandle` с
   режимом `M m b` (`VFS.GAME .. VFS.MAP .. VFS.BASE`).
4. **LuaUI** — `LuaUI/main.lua`, либо `luaui.lua`, если он существует в
   режиме `M` (или `RAW_FIRST` в devmode).
5. **LuaMenu** — `LuaMenu/main.lua` при показе меню/лобби (до/вне матча).

> Источники: `rts/Game/Game.cpp` L864-L896; `rts/Lua/LuaIntro.cpp` L59-L63;
> `rts/Lua/LuaRules.cpp` L22-L65; `rts/Lua/LuaGaia.cpp` L18-L72;
> `rts/Lua/LuaUI.cpp` L90-L95; `rts/Lua/LuaMenu.cpp` L57-L61;
> `rts/Lua/LuaHandleSynced.cpp` L2405-L2475. `VERIFIED_SOURCE`.

### Порядок внутри обработчиков

- **Base gadget handler** (`cont/base/springcontent/LuaGadgets/gadgets.lua`):
  - сканирует `LuaRules/Gadgets/*.lua` (или `LuaGaia/Gadgets/`) через
    `VFS.DirList(..., VFSMODE)`, где `VFSMODE = VFS.ZIP_ONLY`, а в
    devmode (`Spring.IsDevLuaEnabled()`) — `VFS.RAW_ONLY`;
  - сортирует гаджеты по `layer` (по возрастанию), затем по
    `orderList[name]`, затем по имени (`table.sort` в `Initialize`);
  - `InsertGadget` добавляет гаджет и вызывает `gadget:Initialize()`;
  - `UpdateCallIns` регистрирует call-ins, которые есть у гаджетов, через
    `Script.UpdateCallIn(name)`; вызовы обёрнуты в `SafeWrap` (ошибка в
    гаджете удаляет его, кроме `Shutdown`).
- **Base Lua handler** (`cont/base/springcontent/LuaHandler/handler.lua` +
  `config.lua`):
  - сканирует `ADDON_DIRS` (`LuaUI/Addons/`, `LuaUI/Widgets/`,
    `LuaUI/SystemAddons/`, `LuaUI/SystemWidgets/`, устаревший `chili/` и
    `libs/<name>/LuaUI/widgets`), для не-UI окружений — `Lua*/Addons/`,
    `Lua*/Widgets/` и т. д.;
  - сортировка учитывает `before`/`after`, `api`, `layer` (по умолчанию
    `math.huge`), порядок в `orderList`, `fromZip` и имя;
  - для аддона вызываются `Initialize`, затем call-ins (старый синтаксис
    с `addon:CallIn` поддерживается через ревизию).
- **LuaUI base handler** (`cont/LuaUI/widgets.lua`, если используется
  старый `cont/LuaUI/main.lua`): сортировка виджетов по `layer`
  (`whInfo.layer`), затем загрузка и вызов call-ins.

> Источники: `cont/base/springcontent/LuaGadgets/gadgets.lua` L26-L45,
> L145-L180, L380-L490; `cont/base/springcontent/LuaHandler/handler.lua`
> L45-L80, L232-L330, L1050-L1076;
> `cont/base/springcontent/LuaHandler/config.lua` L35-L65;
> `cont/LuaUI/widgets.lua` (сортировка/загрузка виджетов).
> `VERIFIED_SOURCE`.

### `LuaRules` vs `LuaGaia` vs `LuaUI`: доступ к данным

| Окружение | Synced-часть | Unsynced-часть | Доступ к симуляции |
|---|---|---|---|
| LuaRules | `main.lua` | `draw.lua` | Synced: полный; unsynced: через `SYNCED`/события и LoS-ограничения для чужих данных |
| LuaGaia | `main.lua` | `draw.lua` | Gaia-команда (нейтральные юниты/фичи), полный read/control в synced |
| LuaUI | — | `main.lua` + виджеты | Только данные, видимые игроку (LoS/радар); `WG` для обмена |
| LuaIntro | — | `main.lua` | Ограниченный набор API на время загрузки |
| LuaMenu | — | `main.lua` | Меню/лобби, сеть/файлы |

> Источники: `rts/Lua/LuaREADME.txt` L27-L35; `rts/Lua/LuaGaia.cpp`;
> `rts/Lua/LuaRules.cpp`; `rts/Lua/LuaSyncedRead.h`;
> `doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md`
> L9-L20. `VERIFIED_SOURCE` / `DOCUMENTED`.

### Порядок вызовов (общий)

- `LuaRules` создаётся при `CGame::LoadLua` до `LuaUI`; `LuaIntro` работает
  во время загрузки; `GameStart` посылается в `StartPlaying`.
- `Initialize` каждого гаджета/виджета вызывается обработчиком при
  загрузке; `GameFrame` — каждый сим-кадр (30 Гц), `Update` — каждый
  draw-кадр для unsynced/LuaUI, `DrawScreen` — при отрисовке UI.
- Точные списки call-ins и их контексты — в
  [../lua-api/index.md](../lua-api/index.md) и `inventory/callins.json`.

> Источники: `rts/Game/Game.cpp` L864-L896, L1716-L1740;
> `rts/Lua/LuaHandle.cpp` (регистрация call-ins);
> `inventory/callins.json`; `doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md`
> L22-L45. `VERIFIED_SOURCE`.

См. также: [archives.md](archives.md), [directory-layout.md](directory-layout.md),
[lua-code-organization.md](lua-code-organization.md).

## Ссылки на источники (pinned commit)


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
