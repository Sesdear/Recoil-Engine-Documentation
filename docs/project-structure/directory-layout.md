# Раскладка каталогов и точек входа

Игра Recoil обычно распространяется одним архивом (`.sd7`/`.sdz`) или
каталогом `.sdd`; карта — отдельным архивом/каталогом. Внутренняя структура
у них общая: файлы читаются через VFS относительно корня архива.

## 1. Каталоги данных движка

В портативной установке (`INSTALL_PORTABLE=ON`) движок смотрит в
подкаталоги, перечисленные в `DataDirLocater::GetDataDirRoots`:

```text
<data-dir>/
├── base/       # basecontent: springcontent.sdz, maphelper.sdz, cursors.sdz, bitmaps.sdz
├── maps/       # архивы карт: *.sd7, *.sdz, *.sdd
├── games/      # архивы игр: *.sd7, *.sdz, *.sdd
└── packages/   # *.sdp-манифесты Rapid (опционально)
```

Для каждого data-dir (см. приоритеты в
[../getting-started/first-steps.md](../getting-started/first-steps.md))
сканируются эти корни. Дополнительные корни можно задать через
`SpringDataRoot` (конфиг) — они добавляются к списку.

> Источники: `rts/System/FileSystem/DataDirLocater.cpp` L391-L444, L581-L590;
> `rts/System/FileSystem/ArchiveScanner.cpp` L441-L470;
> `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md`
> L26-L38. `VERIFIED_SOURCE` / `DOCUMENTED`.

## 2. Структура игры (архив/`.sdd`)

Пример полной раскладки (базовые каталоги подтверждаются CMake basecontent,
загрузчиками defs и примерами сообщества):

```text
MyGame.sdd/ (или корень .sd7/.sdz)
├── modinfo.lua              # метаданные игры (обязательно: name, modtype)
├── modoptions.lua           # описание мод-опций (опционально)
├── EngineOptions.lua        # описание engine-опций (опционально)
├── gamedata/
│   ├── defs.lua             # (опц. override) точка входа загрузки defs
│   ├── unitdefs.lua         # (опц. override) загрузчик/таблица UnitDefs
│   ├── weapondefs.lua       # (опц. override) загрузчик/таблица WeaponDefs
│   ├── featuredefs.lua      # (опц. override) загрузчик/таблица FeatureDefs
│   ├── movedefs.lua         # (опц. override) таблица MoveDefs
│   ├── armordefs.lua        # (опц. override) таблица ArmorDefs
│   ├── modrules.lua         # (опц. override) правила матча
│   ├── unitdefs_pre.lua / unitdefs_post.lua    # хуки pre/post
│   ├── weapondefs_pre.lua / weapondefs_post.lua
│   ├── featuredefs_pre.lua / featuredefs_post.lua
│   ├── defs_post.lua        # общий пост-процессинг defs
│   ├── sounds.lua           # SoundItems (опц. override)
│   ├── resources.lua, resources_map.lua, explosions.lua, explosion_alias.lua
│   ├── icontypes.lua, sidedata.lua, messages.lua, ...
│   └── modrules.tdf / sensors.tdf / moveinfo.tdf / sidedata.tdf (legacy TDF, если используете base-загрузчики)
├── units/                   # *.lua / *.fbi unit defs (читает base unitdefs.lua)
├── weapons/                 # *.lua / *.tdf weapon defs (читает base weapondefs.lua)
├── features/                # *.lua / *.tdf feature defs (читает base featuredefs.lua)
├── LuaRules/
│   ├── main.lua             # synced-точка входа LuaRules
│   ├── draw.lua             # unsynced-точка входа LuaRules
│   ├── Gadgets/*.lua        # гаджеты (при использовании gadgets.lua)
│   └── ...                  # утилиты/конфиги вашего handler
├── LuaUI/
│   ├── main.lua             # точка входа LuaUI (или luaui.lua)
│   ├── Widgets/*.lua        # виджеты (при использовании handler.lua)
│   ├── Config/              # директория настроек виджетов (создаётся)
│   └── ...
├── LuaGaia/
│   ├── main.lua             # synced-точка входа LuaGaia (опционально)
│   └── draw.lua             # unsynced-точка входа LuaGaia (опционально)
├── LuaIntro/main.lua        # экран загрузки (опц.; иначе basecontent)
├── LuaMenu/main.lua         # меню/лобби (опц.; если игра его содержит)
├── objects3d/               # 3D-модели (*.s3o, *.3do, *.gltf, *.glb, ...)
├── unittextures/            # текстуры моделей (*.tga, *.dds, ...; tatex/ для 3DO)
├── unitpics/                # buildpics юнитов (*.png/*.dds/*.bmp)
├── sidepics/                # картинки фракций (для лобби/UI)
├── icons/                   # иконки (радар/UI, если используются)
├── bitmaps/                 # UI/эффекты/графика
├── anims/                   # курсоры/анимации UI
├── shaders/                 # GLSL/ARB-шейдеры (обычно opaque override)
├── scripts/                 # скрипты юнитов (*.lua / *.cob) — путь "scripts/<name>"
├── sounds/                  # звуки (*.wav, *.ogg; часто sounds/... в defs)
├── fonts/                   # шрифты (если игра переопределяет)
└── docs/ / README.*         # лицензии/документация (движок не читает)
```

### Обязательный минимум

| Файл/каталог | Обязателен? | Кто использует |
|---|---|---|
| `modinfo.lua` | **Да** (иначе архив не распознаётся как игра/база/меню; обязательны `name`, `modtype`) | `ArchiveScanner.cpp` L74-L87, L221-L247 |
| `gamedata/defs.lua` и таблицы defs | Фактически **да** для матча; но basecontent даёт fallback-загрузчики, возвращающие пустые таблицы, если нет `units/`/`weapons/`/`features/` и `modrules` | `rts/Game/Game.cpp` L356-L380, L590-L640; `cont/base/springcontent/gamedata/defs.lua` |
| `LuaRules/main.lua` + `LuaRules/draw.lua` | Нужны, если вы хотите LuaRules-логику; split-обработчик требует **обе** точки входа | `rts/Lua/LuaRules.cpp` L22-L23; `LuaHandleSynced.cpp` L2405-L2470 |
| `LuaUI/main.lua` (или `luaui.lua`) | Нужны для собственного UI; без них LuaUI не инициализируется (в игре обычно есть свой `main.lua`) | `rts/Lua/LuaUI.cpp` L90-L95 |
| `LuaGaia/main.lua` или `draw.lua` | Необязательны; загружаются, только если `useLuaGaia` и файл найден в секции карты | `rts/Lua/LuaGaia.cpp` L18-L19, L58-L72 |
| `LuaIntro/main.lua` | Необязателен: fallback из `springcontent.sdz` | `rts/Lua/LuaIntro.cpp` L61-L62; basecontent CMake |
| `LuaMenu/main.lua` | Необязателен: используется, если меню/лобби запускает `LuaMenuController` | `rts/Lua/LuaMenu.cpp` L59-L60 |
| Карта (`mapinfo.lua` + SMF) | **Да** для матча; отдельный архив в `maps/` | `rts/System/FileSystem/ArchiveScanner.cpp` L784-L798; `rts/Map/MapInfo.cpp` |

> Источники: `rts/System/FileSystem/ArchiveScanner.cpp` L74-L87, L221-L247,
> L784-L805; `rts/Game/Game.cpp` L356-L380, L590-L640;
> `rts/Lua/LuaRules.cpp` L22-L65; `rts/Lua/LuaUI.cpp` L90-L95;
> `rts/Lua/LuaGaia.cpp` L18-L72; `rts/Lua/LuaIntro.cpp` L61-L62;
> `rts/Lua/LuaMenu.cpp` L59-L60;
> `cont/base/springcontent/gamedata/defs.lua` L21-L61;
> `cont/base/springcontent/CMakeLists.txt` (состав `springcontent.sdz`).
> `VERIFIED_SOURCE`.

### Важное уточнение о `gamedata/*`

- Базовый `gamedata/defs.lua` (из `springcontent.sdz`) вызывает:
  `unitDefs`, `featureDefs`, `weaponDefs`, `armorDefs`, `moveDefs`,
  `defs_post`.
- Базовые загрузчики:
  - `unitdefs.lua` читает `units/*.fbi` и `units/*.lua` (Lua-файлы
    переопределяют FBI), затем `gamedata/unitdefs_post.lua` и проверяет
    наличие `objectName`/модели в `objects3d/` и валидность
    `buildOptions`;
  - `weapondefs.lua` читает `weapons/*.tdf` и `weapons/*.lua`, затем
    `weapondefs_post.lua`; проверяет наличие модели, если `model` указан;
  - `featuredefs.lua` читает `features/*.tdf` и `features/*.lua`, затем
    `featuredefs_post.lua`;
  - `movedefs.lua` (base) читает только legacy `gamedata/moveinfo.tdf` и
    возвращает массив; современные игры часто **переопределяют**
    `gamedata/movedefs.lua` собственной таблицей (как в `rts-starter`);
  - `armordefs.lua` (base) читает `armor.txt`, иначе возвращает `{}`.
- Можно либо класть defs в `units/`, `weapons/`, `features/` и
  переопределять только `gamedata/movedefs.lua`, либо полностью
  переопределить `gamedata/unitdefs.lua` и т. д. своими таблицами (это
  делает шаблон `rts-starter`).
- `modrules.lua` читается отдельно `CModInfo::Init`; base-версия разбирает
  `gamedata/modrules.tdf`/`sensors.tdf`, иначе возвращает `{}`.

> Источники: `cont/base/springcontent/gamedata/defs.lua` L21-L61;
> `gamedata/unitdefs.lua` L17-L180; `gamedata/weapondefs.lua` L17-L130;
> `gamedata/featuredefs.lua` L17-L100; `gamedata/movedefs.lua` L1-L45;
> `gamedata/armordefs.lua` L1-L50; `gamedata/modrules.lua` L1-L56;
> `rts/Sim/Misc/ModInfo.cpp` L162-L190;
> `doc/site/content/docs/guides/getting-started/unit-types-basics.md`
> L25-L115. `VERIFIED_SOURCE` / `DOCUMENTED`.

## 3. Структура карты

Карта — отдельный архив/каталог, распознаваемый по `mapinfo.lua` или
наличию `.smf`:

```text
MyMap.sdz/
├── mapinfo.lua       # name, description, author, version, mapfile, depend, ...
├── maps/MyMap.smf    # собственно карта SMF (часто в подкаталоге maps/)
├── mapconfig/...     # опциональные mapinfo-скрипты/ресурсы
├── LuaGaia/...       # карта может содержать LuaGaia (main.lua/draw.lua)
└── ...
```

- Сканер считает архив картой, если в нём есть `mapinfo.lua` (или найден
  `.smf`); он автоматически добавляет зависимость `Map Helper v1`
  (`maphelper.sdz`) и выставляет `modtype = map`.
- `mapinfo.lua` может задать `mapfile`, чтобы ускорить загрузку; иначе
  сканер ищет `.smf`.
- `LuaGaia` в карте: `CanLoadHandler` проверяет наличие `LuaGaia/main.lua`
  или `LuaGaia/draw.lua` в секции `Map` и `useLuaGaia` (по умолчанию `1`,
  управляется `GAME\ModOptions\LuaGaia` в start-script). `GetInitFileModes`
  в `LuaGaia.cpp` возвращает `SPRING_VFS_MOD SPRING_VFS_MAP_BASE`
  (строка режима `Mmb`: игра → карта → base). В changelog `2026.09`
  изменение описано как загрузка с режимом `VFS.GAME .. VFS.MAP` «from
  VFS.MAP»; источник истины — код `LuaGaia.cpp` (Mmb).

> Источники: `rts/System/FileSystem/ArchiveScanner.cpp` L745-L799;
> `rts/Lua/LuaGaia.cpp` L18-L19, L58-L72;
> `rts/Game/GameSetup.cpp` L630-L640;
> `doc/site/content/changelogs/changelog-2026-09.markdown` L10;
> `rts/System/FileSystem/ArchiveScanner.cpp` L784-L798;
> `rts/System/FileSystem/Archives/ArchiveTypes.h`; `rts/Lua/LuaGaia.cpp` L58-L71;
> `doc/site/content/articles/start-script-format.md`.
> `VERIFIED_SOURCE` / `DOCUMENTED`.

## 4. Где движок ищет каталоги и файлы (сводка)

| Путь/каталог | Назначение | Кто читает | Источник |
|---|---|---|---|
| `units/` | raw/FBI unit defs | base `unitdefs.lua` | `cont/base/springcontent/gamedata/unitdefs.lua` L51, L75 |
| `weapons/` | TDF/Lua weapon defs | base `weapondefs.lua` | `.../weapondefs.lua` L49, L70 |
| `features/` | TDF/Lua feature defs | base `featuredefs.lua` | `.../featuredefs.lua` L49, L70 |
| `objects3d/` | модели | `IModelParser` (`vfsPath = "objects3d/"`) | `rts/Rendering/Models/IModelParser.cpp` L214, L325 |
| `unittextures/` | текстуры S3O/3DO; fallback-путь для S3O | `S3OTextureHandler`, `3DOTextureHandler` | `rts/Rendering/Textures/S3OTextureHandler.cpp` L80, L161 |
| `unitpics/` | buildpics (`.dds`, `.png`, `.pcx`, `.bmp`) | `UnitDrawerData` | `rts/Rendering/Units/UnitDrawerData.cpp` L528-L534 |
| `scripts/` | скрипты юнитов (`scripts/<script>`) | `UnitDef.cpp` | `rts/Sim/Units/UnitDef.cpp` L650 |
| `sounds/` | звуковые файлы (`sounds/<name>.wav/ogg` при загрузке по имени) | `CommonDefHandler` | `rts/Sim/Misc/CommonDefHandler.cpp` L58-L80 |
| `shaders/` | GLSL/ARB-шейдеры | `rts/Rendering/Shaders/` | `cont/base/springcontent/CMakeLists.txt` L1-L13 |
| `anims/` | курсоры/анимации | basecontent/UI | `cont/base/springcontent/CMakeLists.txt` L52-L93 |
| `bitmaps/` | общие текстуры UI/эффектов | basecontent/UI | `cont/base/springcontent/CMakeLists.txt` L95-L101 |
| `sidepics/` | картинки сторон (лобби) | лобби/unitsync метаданные | `ArchiveScanner.cpp` L114-L120 |
| `Lua*/` | Lua-точки входа и аддоны | загрузчики Lua | `rts/Lua/LuaRules.cpp`, `LuaUI.cpp`, `LuaGaia.cpp`, `LuaIntro.cpp`, `LuaMenu.cpp` |

> Источники: перечисленные файлы и строки; `cont/base/springcontent/CMakeLists.txt`;
> `rts/System/FileSystem/ArchiveScanner.cpp` L114-L120. `VERIFIED_SOURCE`.

## 5. Чего в проекте быть не должно

- **Временных/отладочных файлов** (`dist/`, `.git/`, IDE-конфигов,
  `*.log`, `infolog.txt`) в релизном архиве — они увеличивают размер и
  могут мешать; `springignore.txt` и dot-файлы влияют на контрольные суммы
  (см. [naming-rules.md](naming-rules.md)).
- **Зависимости от локальных путей** (`C:/...`) — используйте VFS-пути и
  `depend`/`replace`.
- **Конфликтующих имён** с basecontent без необходимости; помните, что
  файлы в разных секциях VFS имеют разный приоритет.

> Источники: `rts/System/FileSystem/ArchiveScanner.cpp` L959-L971,
> L987-L1110; `rts/Lua/LuaVFS.cpp` L85-L120. `VERIFIED_SOURCE`.

См. также: [load-order.md](load-order.md), [naming-rules.md](naming-rules.md),
[assets-organization.md](assets-organization.md), [templates.md](templates.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)
- [`rts/System/FileSystem/ArchiveScanner.cpp L441`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L441)
- [`rts/Game/Game.cpp L356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356)
- [`cont/base/springcontent/gamedata/defs.lua L21`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs.lua#L21)
- [`rts/Lua/LuaRules.cpp L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22)
- [`rts/Lua/LuaUI.cpp L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90)
- [`rts/Lua/LuaGaia.cpp L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18)
- [`rts/Lua/LuaIntro.cpp L61`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L61)
- [`rts/Lua/LuaMenu.cpp L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L59)
- [`rts/Map/MapInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp)
- [`cont/base/springcontent/CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/CMakeLists.txt#L1)
- [`rts/Sim/Misc/ModInfo.cpp L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L162)
- [`rts/Game/GameSetup.cpp L630`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L630)
- [`doc/site/content/changelogs/changelog-2026-09.markdown L10`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L10)
- [`rts/System/FileSystem/Archives/ArchiveTypes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/ArchiveTypes.h)
- [`doc/site/content/articles/start-script-format.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md)
- [`cont/base/springcontent/gamedata/unitdefs.lua L51`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L51)
- [`rts/Rendering/Models/IModelParser.cpp L214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L214)
- [`rts/Rendering/Textures/S3OTextureHandler.cpp L80`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L80)
- [`rts/Rendering/Units/UnitDrawerData.cpp L528`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Units/UnitDrawerData.cpp#L528)
- [`rts/Sim/Units/UnitDef.cpp L650`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L650)
- [`rts/Sim/Misc/CommonDefHandler.cpp L58`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CommonDefHandler.cpp#L58)
- [`rts/Lua/LuaVFS.cpp L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L85)
