# Архитектурный обзор Recoil Engine

Движок можно рассматривать как несколько слоёв: файловая система и VFS,
загрузчик игры/определений, детерминированная симуляция, рендеринг/звук,
сетевой слой, набор Lua-окружений и инструменты. Ниже — карта подсистем и
точек входа.

## Диаграмма подсистем

```mermaid
flowchart TB
    subgraph Entry["Точка запуска"]
        App["SpringApp<br/>разбор CLI, окно, SDL"]
        FSInit["FileSystemInitializer<br/>DataDirLocater + ArchiveScanner + VFS"]
    end

    subgraph Data["Данные и контент"]
        Dirs["DataDirLocater<br/>data-dirs, isolation, write-dir"]
        Scanner["ArchiveScanner<br/>modinfo/mapinfo, зависимости"]
        VFS["CVFSHandler<br/>секции GAME/MAP/MENU/BASE + RAW"]
        Base["springcontent.sdz<br/>basecontent"]
    end

    subgraph Gameplay["Игра и симуляция (synced)"]
        PreGame["CPreGame / CGameSetup<br/>start-script, modoptions"]
        Defs["gamedata/defs.lua<br/>UnitDefs, WeaponDefs, FeatureDefs, ArmorDefs, MoveDefs"]
        ModRules["gamedata/modrules.lua<br/>CModInfo"]
        Sim["CGame / симуляция<br/>юниты, оружие, снаряды, движение"]
        Path["Pathfinding<br/>HAPFS / QTPFS"]
        Net["GameServer / ClientNet<br/>команды, sync-check, demo"]
    end

    subgraph Lua["Lua-окружения"]
        LIntro["LuaIntro<br/>загрузочный экран"]
        LMenu["LuaMenu<br/>меню/лобби"]
        LRules["LuaRules<br/>main.lua synced / draw.lua unsynced"]
        LGaia["LuaGaia<br/>main.lua / draw.lua"]
        LUI["LuaUI<br/>main.lua + widgets"]
    end

    subgraph Render["Представление"]
        RenderGL["OpenGL / GL4 шейдеры<br/>террейн, модели, частицы"]
        Models["Модели: S3O, 3DO, glTF, Assimp"]
        UI["UI: gl.*, RmlUi, LuaUI"]
        Sound["Звук: OpenAL, Ogg/Vorbis"]
    end

    subgraph Tools["Инструменты"]
        Unitsync["libunitsync<br/>для лобби"]
        PrDl["pr-downloader<br/>Rapid"]
        AI["Skirmish AI<br/>C++ ABI / Lua AI"]
        Headless["spring-headless / spring-dedicated"]
    end

    App --> FSInit
    FSInit --> Dirs --> Scanner --> VFS
    Scanner --> Base
    VFS --> Defs
    VFS --> Lua
    App --> PreGame --> Defs
    Defs --> ModRules
    Defs --> Sim
    Sim --> Path
    Net <--> Sim
    Sim --> RenderGL
    Lua --> Sim
    Lua --> UI
    UI --> RenderGL
    Models --> RenderGL
    RenderGL --> Sound
    Scanner --> Unitsync
    App --> Headless
```

> Источники: `rts/System/SpringApp.cpp` L220-L320, L455-L592, L704-L750;
> `rts/System/FileSystem/FileSystemInitializer.cpp` L37-L95;
> `rts/System/FileSystem/DataDirLocater.cpp` L391-L444;
> `rts/System/FileSystem/ArchiveScanner.cpp` L441-L510;
> `rts/Game/Game.cpp` L356-L480, L573-L900;
> `rts/Sim/Path/` (HAPFS/QTPFS; см. `rts/Sim/Misc/ModInfo.cpp`);
> `rts/Rendering/Models/IModelParser.cpp` L40-L70;
> `rts/Lua/LuaRules.cpp`, `LuaUI.cpp`, `LuaGaia.cpp`, `LuaIntro.cpp`, `LuaMenu.cpp`;
> `tools/unitsync`, `tools/pr-downloader`. `VERIFIED_SOURCE`.

## 1. Запуск и файловая система

`SpringApp` разбирает командную строку через gflags
(`gflags::ParseCommandLineFlags`), обрабатывает `--help`, `--version`,
`--isolation`, `--write-dir`, `--game`, `--map` и т. д., затем инициализирует
SDL/OpenGL и файловую систему. `FileSystemInitializer` инициализирует
`DataDirLocater`, `ArchiveScanner` и глобальный `CVFSHandler`.

`DataDirLocater` строит приоритетный список каталогов данных:

1. `--write-dir` / `SPRING_WRITEDIR` (записываемый каталог);
2. режим изоляции (`--isolation`, `--isolation-dir`, `SPRING_ISOLATED`,
   файл `isolated.txt` рядом с бинарником) либо обычные домашние каталоги
   (`~/.spring`, XDG-конфиг и т. п.);
3. `SPRING_DATADIR` и `SpringData` из конфигурации.

После поиска движок меняет текущий каталог на записываемый (`write dir`),
поэтому `infolog.txt` и относительные пути конфигурации оказываются там.

> Источники: `rts/System/SpringApp.cpp` L128-L165, L180-L208, L480-L592;
> `rts/System/FileSystem/DataDirLocater.cpp` L107-L127, L391-L444, L491-L545;
> `rts/System/FileSystem/FileSystemInitializer.cpp` L37-L57;
> `rts/System/LogOutput.cpp` L122-L127. `VERIFIED_SOURCE`.

## 2. VFS и архивы

`CVFSHandler` хранит файлы по секциям (`Mod`, `Map`, `Menu`, `Base`, а также
временные секции для переключения/reload). Поиск файла задаётся строкой
режима (`SPRING_VFS_MOD_BASE`, `SPRING_VFS_ZIP` и т. д.):

- `M` — архивы игры и её зависимостей;
- `m` — архив карты;
- `e` — меню/лобби;
- `b` — basecontent (`springcontent.sdz`, `maphelper.sdz`, ...);
- `r` — «сырые» файлы вне архивов (доступны только unsynced Lua).

Стандартный порядок загрузки: автоматические зависимости
(`springcontent.sdz`, `maphelper.sdz`), затем зависимости из `modinfo.lua`
в порядке перечисления (рекурсивно, в глубину), затем сам архив игры.
Секции разделяют синхронизированные и локальные данные: synced-код не
может читать `VFS.RAW`.

> Источники: `rts/System/FileSystem/VFSModes.h` L6-L20;
> `rts/Lua/LuaVFS.cpp` L85-L185; `rts/System/FileSystem/VFSHandler.cpp`
> L100-L230; `rts/System/FileSystem/ArchiveScanner.cpp` L1533-L1630;
> `rts/System/FileSystem/ArchiveLoader.cpp` L20-L90. `VERIFIED_SOURCE`.

## 3. Загрузка игры и определений

`CGame::Load` выполняет этапы:

1. `LoadMap(mapFileName)` — чтение карты;
2. `LoadDefs(defsParser)` — запуск `gamedata/defs.lua` (из игры с
   fallback на `VFS.BASE`), который загружает `unitDefs`, `featureDefs`,
   `weaponDefs`, `armorDefs`, `moveDefs` и `defs_post`; проверяет наличие
   подтаблиц `UnitDefs`, `FeatureDefs`, `WeaponDefs`, `ArmorDefs`,
   `MoveDefs`; затем загружает `gamedata/sounds.lua`;
3. `PreLoadSimulation` — smooth mesh, `MoveDefHandler`, `QuadField`,
   `DamageArrayHandler`, CEG;
4. `PostLoadSimulation` — обработчики `WeaponDef`, `UnitDef`, `FeatureDef`
   и инициализация симуляции;
5. `LoadInterface` — камера, ввод, консоль, GUI, RmlGui;
6. `LoadFinalize` — финализация path manager;
7. `LoadLua` — `LuaRules`, `LuaGaia` (если разрешена), затем `LuaUI`.

`CModInfo::Init` читает `gamedata/modrules.lua` и `modinfo.lua` (через
`ArchiveScanner`), а `GameSetup` — стартовый скрипт (`start-script`) с
настройками команд, альянсов, мод-опций и т. д.

> Источники: `rts/Game/Game.cpp` L356-L480, L573-L660, L864-L896;
> `rts/Sim/Misc/ModInfo.cpp` L162-L190;
> `cont/base/springcontent/gamedata/defs.lua` L21-L61;
> `rts/Game/GameSetup.cpp` L580-L700. `VERIFIED_SOURCE`.

## 4. Симуляция (synced)

Симуляция работает с фиксированной частотой 30 кадров/с
(`GAME_SPEED`), использует детерминированные генераторы (`gsRNG`) и
`streflop` для согласованной плавающей арифметики. `CUnit`, оружие,
снаряды, `MoveDef`/`MoveType`, pathfinding (`HAPFS`/`QTPFS`), LoS/радар,
`TeamHandler`/`PlayerHandler`, `FeatureHandler` и `ProjectileHandler`
составляют игровое состояние. Сетевые команды и `SYNCCHECK` проверяют
совпадение состояния; для реплеев и синхронизации используются
`SyncedGameCommands` и `GameServer`.

> Источники: `rts/Sim/Misc/GlobalConstants.h` (GAME_SPEED), `rts/Game/Game.cpp`
> L1716-L1800, `rts/System/Sync/`, `rts/Net/`, `rts/Sim/Units/Unit.cpp`,
> `rts/Sim/Weapons/WeaponDef.cpp`, `CMakeLists.txt` L250-L253, L440-L446.
> `VERIFIED_SOURCE`.

## 5. Lua-окружения и аддоны

| Окружение | Точка входа | Назначение |
|---|---|---|
| `LuaRules` (synced) | `LuaRules/main.lua` | Игровые правила, гаджеты, синхронизированные события |
| `LuaRules` (unsynced) | `LuaRules/draw.lua` | Локальная часть LuaRules, обмен с synced через `SendToUnsynced`/`SYNCED` |
| `LuaGaia` (synced/unsynced) | `LuaGaia/main.lua`, `LuaGaia/draw.lua` | Нейтральные юниты/фичи (если включено и файлы есть в карте/игре) |
| `LuaUI` | `LuaUI/main.lua` (или `luaui.lua`) | Интерфейс, виджеты, RmlUi |
| `LuaIntro` | `LuaIntro/main.lua` | Экран загрузки (по умолчанию из basecontent) |
| `LuaMenu` | `LuaMenu/main.lua` | Меню/лобби (если используется) |

Гаджеты и виджеты не являются «магией движка»: это соглашение,
реализованное обработчиками `LuaGadgets/gadgets.lua` и
`LuaHandler/handler.lua` из basecontent. Движок вызывает call-in только у
самого окружения; обработчик раздаёт их аддонам.

> Источники: `rts/Lua/LuaRules.cpp` L22-L65;
> `rts/Lua/LuaGaia.cpp` L18-L72;
> `rts/Lua/LuaUI.cpp` L90-L95;
> `rts/Lua/LuaIntro.cpp` L59-L63;
> `rts/Lua/LuaMenu.cpp` L57-L61;
> `cont/base/springcontent/LuaGadgets/gadgets.lua` L26-L45, L145-L180;
> `cont/base/springcontent/LuaHandler/handler.lua` L232-L270, L1050-L1076.
> `VERIFIED_SOURCE`.

## 6. Рендеринг, звук и UI

- **Рендеринг**: SDL2 создаёт окно/OpenGL-контекст; движок поддерживает
  модели **S3O**, **3DO**, **glTF/GLB**, а также ограниченный набор
  Assimp-форматов (Collada/OBJ/LWO/B3D/BLEND-импортёры отключены/включены
  согласно `rts/lib/CMakeLists.txt`). Текстуры загружаются через DevIL
  (TGA/PNG/JPG/BMP/DDS и др.; палитровые изображения удалены в Recoil).
- **UI**: LuaUI может рисовать через `gl.*` (OpenGL) и встроенный **RmlUi**
  (HTML/CSS-подобная разметка RML/RCSS, Lua API).
- **Звук**: OpenAL + Ogg/Vorbis (при `NO_SOUND=OFF`); в headless/headless
  dedicated звук отключён.
- **Графика**: OpenGL 3.0+ при конфигурации, современные GLSL-шейдеры;
  опционально Tracy-профилирование.

> Источники: `rts/System/SpringApp.cpp` L283-L320, L343-L370;
> `rts/Rendering/Models/IModelParser.cpp` L44-L70;
> `rts/lib/CMakeLists.txt` L86-L133;
> `rts/Rml/`, `doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md`;
> `rts/System/Sound/CMakeLists.txt` L43-L50;
> `doc/site/content/changelogs/changelog-2025-01-6.markdown` L24-L35.
> `VERIFIED_SOURCE` / `DOCUMENTED`.

## 7. Сеть и инструменты

- `GameServer`/`clientNet` реализуют хост/клиент, синхронизацию команд,
  запись/чтение реплеев (`.sdfz`), `--only-local` отключает listening
  sockets для параллельного просмотра реплеев.
- `spring-dedicated` работает как релей без симуляции; `spring-headless`
  симулирует без рендера.
- `libunitsync` даёт лобби список игр/карт и метаданные; `pr-downloader`
  загружает контент; Skirmish AI подключаются через C++ ABI (Java
  bindings удалены в `2026.07`).
- `ArchiveScanner` поддерживает кэш метаданных в `ArchiveCache<VER>.lua` и
  Rapid-хранилище (`pool/`, `packages/`, `rapid/`).

> Источники: `rts/System/SpringApp.cpp` L573-L590, L619-L700;
> `rts/System/SpringApp.cpp` L135-L164 (`--server`, `--only-local`,
> `--list-*`); `rts/System/FileSystem/ArchiveScanner.cpp`
> L400-L500, L600-L660; `doc/site/content/changelogs/changelog-2026-07.markdown`
> L9-L10; `tools/unitsync`, `tools/pr-downloader`; runtime `./spring --help`
> и бинарники в каталоге установки. `VERIFIED_SOURCE` / `VERIFIED_RUNTIME`.

## Поток запуска матча (упрощённо)

```mermaid
sequenceDiagram
    participant CLI as spring CLI
    participant FS as Файловая система/VFS
    participant GS as GameSetup/StartScript
    participant Game as CGame
    participant Lua as LuaRules/LuaUI
    CLI->>FS: DataDirLocater + ArchiveScanner
    CLI->>GS: --game/--map или start-script/lobby
    GS->>Game: парсинг start-script, modoptions
    Game->>FS: загрузка карты и defs (gamedata/defs.lua)
    Game->>Game: PreLoad/PostLoadSimulation
    Game->>Lua: LoadLua (LuaRules, LuaGaia, LuaUI)
    Game->>Lua: GameStart / симуляция (GameFrame)
    Lua-->>Game: команды, изменения состояния
```

> Источники: `rts/System/SpringApp.cpp` L704-L750;
> `rts/Game/GameSetup.cpp` L83-L130; `rts/Game/Game.cpp` L356-L480;
> `rts/Lua/LuaHandle.cpp` (call-ins `GameStart`, `GameFrame`).
> `VERIFIED_SOURCE`.

См. также: [../project-structure/load-order.md](../project-structure/load-order.md),
[../project-structure/directory-layout.md](../project-structure/directory-layout.md),
[../getting-started/cli.md](../getting-started/cli.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`rts/System/SpringApp.cpp L220`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L220)
- [`rts/System/FileSystem/FileSystemInitializer.cpp L37`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileSystemInitializer.cpp#L37)
- [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)
- [`rts/System/FileSystem/ArchiveScanner.cpp L441`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L441)
- [`rts/Game/Game.cpp L356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356)
- [`rts/Sim/Misc/ModInfo.cpp L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L162)
- [`rts/Rendering/Models/IModelParser.cpp L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L40)
- [`rts/Lua/LuaRules.cpp L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22)
- [`rts/System/LogOutput.cpp L122`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L122)
- [`rts/System/FileSystem/VFSModes.h L6`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSModes.h#L6)
- [`rts/Lua/LuaVFS.cpp L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L85)
- [`rts/System/FileSystem/VFSHandler.cpp L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L100)
- [`rts/System/FileSystem/ArchiveLoader.cpp L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L20)
- [`cont/base/springcontent/gamedata/defs.lua L21`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs.lua#L21)
- [`rts/Game/GameSetup.cpp L580`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L580)
- [`rts/Sim/Misc/GlobalConstants.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h)
- [`rts/Sim/Units/Unit.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp)
- [`rts/Sim/Weapons/WeaponDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp)
- [`CMakeLists.txt L250`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L250)
- [`rts/Lua/LuaGaia.cpp L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18)
- [`rts/Lua/LuaUI.cpp L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90)
- [`rts/Lua/LuaIntro.cpp L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L59)
- [`rts/Lua/LuaMenu.cpp L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L57)
- [`cont/base/springcontent/LuaGadgets/gadgets.lua L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26)
- [`cont/base/springcontent/LuaHandler/handler.lua L232`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L232)
- [`rts/lib/CMakeLists.txt L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L86)
- [`rts/System/Sound/CMakeLists.txt L43`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt#L43)
- [`doc/site/content/changelogs/changelog-2025-01-6.markdown L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L24)
- [`doc/site/content/changelogs/changelog-2026-07.markdown L9`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-07.markdown#L9)
- [`rts/Lua/LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp)
