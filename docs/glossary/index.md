# Глоссарий

Термины и идентификаторы Recoil Engine 2026.11.11 (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Определения даны по исходникам и
официальной документации pinned commit; ссылки ведут на профильные разделы.

## A–Я (алфавитный указатель)

### A

- **ArchiveCache (`ArchiveCache22.lua`)** — файл кэша метаданных архивов в
  `cache/` writable data-dir. Версия внутреннего формата — `INTERNAL_VER=22`
  (`rts/System/FileSystem/ArchiveScanner.cpp`). Кэш ускоряет повторное
  сканирование; при повреждении/смене версии пересоздаётся. См.
  [../file-formats/archives.md](../file-formats/archives.md).
- **ArchiveScanner** — подсистема обнаружения и индексирования игр/карт/
  зависимостей в data-dir'ах (`rts/System/FileSystem/ArchiveScanner.*`).
- **Assimp** — внешняя библиотека импорта 3D-моделей; движок разрешает только
  whitelist расширений (`3ds`, `dae`, `lwo`, `obj`, `blend`) через
  `CheckAssimpWhitelist`. См. [../file-formats/models.md](../file-formats/models.md).
- **`AimWeapon`** — callout unit script, запрашивающий углы наведения оружия;
  с 2025.06/2026.06 получает unit-relative `heading`/`pitch`. См.
  [../troubleshooting/weapon-not-firing.md](../troubleshooting/weapon-not-firing.md).

### B

- **`badTargetCategory`** — тег weaponDef, запрещающий автоматическую атаку
  целей определённых категорий.

### C

- **Callin** — функция Lua, вызываемая движком в synced/unsynced контексте
  (например, `GameFrame`, `UnitCreated`, `DrawWorld`). См.
  [../lua-api/index.md](../lua-api/index.md).
- **Callout** — функция движка/объекта, вызываемая из Lua unit script
  (COB/LUS), например `AimWeapon`, `FireWeapon`, `QueryWeapon`.
- **CEG (Custom Explosion Generator)** — система настраиваемых визуальных
  эффектов взрывов/частиц через теги CEG/`explosionGenerators`. См.
  [../file-formats/models.md](../file-formats/models.md).
- **COB (Compiled Old Bytecode)** — скриптовый формат unit script на основе
  байткода; выполняется `CCobInstance` (`rts/Sim/Units/Scripts/CobInstance.cpp`).
  Заменяется Lua unit scripts (LUS).
- **Content error (`content_error`)** — исключение движка для ошибок контента
  (модели, карты, defs, `modrules.lua` и т.п.); при загрузке игры приводит к
  попапу/записи в лог и аварийному завершению загрузки. См.
  [../troubleshooting/game-wont-load.md](../troubleshooting/game-wont-load.md).
- **CustomParams** — произвольные строковые параметры unit/weapon/feature defs
  и игры (`customparams`), читаемые Lua через `customParams`. См.
  [../configuration/customparams.md](../configuration/customparams.md).

### D

- **Data-dir** — каталог данных движка (`base/`, `games/`, `maps/`,
  `springcontent.sdz` и т.п.); бывает read-only (установка) и writable
  (`--write-dir`). См. [../configuration/springsettings.md](../configuration/springsettings.md).
- **DDS, BC4/BC5/BC7, DX10** — форматы сжатых текстур; движок поддерживает
  DDS/BC1–BC7 и half-float (PR 3747); `unitpics/` не переворачивается при
  загрузке. См. [../file-formats/textures.md](../file-formats/textures.md).
- **Defs (`gamedata/defs.lua`)** — Lua-таблицы определений юнитов, оружия,
  features, armor, moveDefs; загружаются в `LoadDefs`. См.
  [../file-formats/configuration.md](../file-formats/configuration.md).
- **Desync** — расхождение состояния симуляции между участниками мультиплеера;
  обнаруживается по sync checksum. См.
  [../debugging/desync-debugging.md](../debugging/desync-debugging.md).
- **`DemoFile` / `.sdfz`** — формат реплея: gzip + `DemoFileHeader` (352 байта),
  magic `spring demofile`, `DEMOFILE_VERSION=5`. См.
  [../file-formats/replays.md](../file-formats/replays.md).
- **`demotool`** — утилита разбора реплеев (`tools/DemoTool/`), таргет
  `EXCLUDE_FROM_ALL`. См. [../tools/index.md](../tools/index.md).

### E

- **EnTT** — библиотека ECS (Entity Component System), используемая гибридно:
  реестр/события и move systems в `rts/Sim/Ecs/`, QTPFS и др. См.
  [../performance/techniques-simd-ecs-dod.md](../performance/techniques-simd-ecs-dod.md).
- **`Engine.FeatureSupport`** — Lua-таблица флагов возможностей/версий
  (например, `transformsInGL4`, `maxPiecesPerModel`, `liveConfigChanges`),
  позволяющая писать совместимый код. См.
  [../lua-api/index.md](../lua-api/index.md).

### F

- **`Fastgltf`** — библиотека парсинга glTF 2.0 (`.gltf`/`.glb`), добавленная в
  2025.06. См. [../file-formats/models.md](../file-formats/models.md).
- **Feature** — объект симуляции (деревья, металл, обломки), до
  `MAX_FEATURES=32000`.
- **`featureDef`** — определение feature (модель, размер, ресурсы и т.п.).

### G

- **`GAME_SPEED`** — 30 sim-кадров в секунду (базовая скорость симуляции).
- **Gadget** — synced/unsynced Lua-скрипт `LuaRules`/`LuaGaia`
  (`LuaRules/Gadgets/*.lua`), загружаемый `gadgets.lua`. См.
  [../troubleshooting/gadget-not-loaded.md](../troubleshooting/gadget-not-loaded.md).
- **glTF/GLB** — формат 3D-моделей glTF 2.0; материалы/PBR не используются,
  текстуры задаются метаданными. См. [../file-formats/models.md](../file-formats/models.md).

### H

- **`HangTimeout`** — настройка watchdog (по умолчанию 60 с): при зависании
  печатает stack traces потоков; `-1` отключает. См.
  [../troubleshooting/freezes-and-crashes.md](../troubleshooting/freezes-and-crashes.md).

### I

- **`infolog.txt`** — основной лог движка в writable data-dir; содержит
  версию, конфиг, загрузку, ошибки Lua/контента, stack traces. См.
  [../debugging/logging.md](../debugging/logging.md).

### L

- **Lockstep** — модель синхронизации: все клиенты детерминированно
  симулируют игру и обмениваются командами; расхождения выявляются sync
  checksum. См. [../networking/desync.md](../networking/desync.md).
- **LuaAllocLimit** — modrule-лимит памяти Lua-аллокаций (по умолчанию
  1536 MiB). См. [../limitations/engine-limitations.md](../limitations/engine-limitations.md).
- **LuaGaia** — Lua-контекст карты (`LuaGaia/main.lua`, `draw.lua`);
  загружается, если карта содержит файлы и `LuaGaia=1`. См.
  [../troubleshooting/gadget-not-loaded.md](../troubleshooting/gadget-not-loaded.md).
- **LuaRules** — synced/unsynced Lua-контекст игры (`LuaRules/main.lua`,
  `LuaRules/draw.lua`).
- **LuaUI** — unsynced пользовательский интерфейс (`luaui.lua` или
  `LuaUI/main.lua`); виджеты. См.
  [../troubleshooting/widget-not-shown.md](../troubleshooting/widget-not-shown.md).
- **LUS (Lua Unit Script)** — unit script на Lua через `Spring.UnitScript.*`;
  альтернатива COB.
- **LuaVFS** — Lua-интерфейс VFS (`VFS.Include`, `VFS.FileExists`,
  `VFS.DirList`, `VFS.UseArchive`). См. [../file-formats/vfs.md](../file-formats/vfs.md).

### M

- **`mapinfo.lua`** — метаданные карты в корне архива/`.sdd`; возвращает
  таблицу (`name`, `mapfile`, `worldTooltip`, `atmosphere`, ...). См.
  [../configuration/modinfo.md](../configuration/modinfo.md),
  [../file-formats/maps.md](../file-formats/maps.md).
- **`modinfo.lua`** — метаданные игры (`name`, `modtype`, `version`,
  `depend`, ...); `modtype=1` для primary-игры. См.
  [../configuration/modinfo.md](../configuration/modinfo.md).
- **`modoptions.lua`/`ModOptions`** — опции мода (`[MODOPTIONS]` в start
  script), читаемые в Lua `Spring.GetModOptions()`. См.
  [../configuration/modoptions.md](../configuration/modoptions.md).
- **`modrules.lua`** — правила движка от игры (`system`, `movement`, `fireAtDead`,
  ...); ошибка загрузки — фатальна (попап). См.
  [../configuration/modrules.md](../configuration/modrules.md).
- **`MoveDef`** — тип движения юнита (поверхности, глубина, скорость, размеры);
  используется moveType'ами. См. [../troubleshooting/units-not-moving.md](../troubleshooting/units-not-moving.md).

### O

- **OpenAL** — звуковой бэкенд движка (`rts/System/Sound/OpenAL`) с
  `Null`-запасным вариантом.
- **OpenGL** — единственный графический API движка; требуются GLSL,
  multitexture, texture_env_combine, texture_compression, texture_float, NPOT,
  FBO. См. [../limitations/engine-limitations.md](../limitations/engine-limitations.md).

### P

- **`Packed`/start script** — текстовый формат запуска игры (`[GAME]`,
  `[MODOPTIONS]`, `[MAPOPTIONS]`, `[TEAMn]`, `[PLAYERn]`); размер ограничен
  `MAX_PACKED_SIZE=65535` байт. См. [../configuration/start-scripts.md](../configuration/start-scripts.md).
- **Pathfinding (QTPFS, PFS)** — подсистемы поиска пути; `modrules.system.
  pathFinderSystem` и параметры QTPFS. См. [../configuration/modrules.md](../configuration/modrules.md).
- **`Pr-downloader`** — утилита скачивания контента (rapid/map/game/engine);
  внешний субмодуль `tools/pr-downloader`. См. [../tools/game-archives.md](../tools/game-archives.md).

### R

- **Recoil Engine** — форк Spring Engine (beyond-all-reason/RecoilEngine),
  начиная с 2025.01 использует дата-based версии (текущая pinned — 2026.11.11).
  См. [../migration/from-spring.md](../migration/from-spring.md).
- **RmlUi** — библиотека UI на RML/RCSS с Lua-API `RmlUi` (v6.2 в 2026.06);
  заменяет/дополняет старый UI. См. [../user-interface/rmlui.md](../user-interface/rmlui.md).
- **`RecordDemo`** — параметр start script, включает запись реплея.

### S

- **S3O** — родной формат 3D-модели (`Spring unit\0`, header + pieces + текстуры
  `tex1`/`tex2`). См. [../file-formats/models.md](../file-formats/models.md),
  [../models/s3o-spec.md](../models/s3o-spec.md).
- **S3O Kit / Skeletor S3O / Upspring** — внешние инструменты для работы с S3O.
  См. [../tools/model-and-map-editors.md](../tools/model-and-map-editors.md).
- **`.sd7`/`.sdz`/`.sdd`** — поддерживаемые форматы архивов игры/карты (7z, zip,
  каталог). См. [../file-formats/archives.md](../file-formats/archives.md).
- **SMF/SMT/SMD** — бинарные форматы карты: heightmap/map (`.smf`), текстура
  карты (`.smt`), мини-карта (`.smd`). См. [../file-formats/maps.md](../file-formats/maps.md).
- **`springsettings.cfg`** — пользовательский конфиг движка; ключи описаны в
  [../configuration/springsettings.md](../configuration/springsettings.md) и
  [../configuration/engine-config.md](../configuration/engine-config.md).
- **`spring-headless`** — бинарник без рендера (симуляция/сервер).
- **`spring-dedicated`** — сервер-ретранслятор без симуляции.
- **`SYNCCHECK`** — проверка sync checksum между клиентами (включена по
  умолчанию); `SYNC_HISTORY` хранит историю checksum. См.
  [../debugging/desync-debugging.md](../debugging/desync-debugging.md).
- **Sync/Unsynced** — synced-код выполняется детерминированно на всех клиентах
  (симуляция); unsynced — локально (рендер/UI) и не влияет на симуляцию.

### T

- **Tracy** — профайлер CPU/GPU/памяти (`rts/lib/tracy`, `TRACY_ENABLE=ON`);
  клиент и библиотека должны соответствовать версии. См.
  [../debugging/profilers.md](../debugging/profilers.md).
- **TRS (Translation/Rotation/Scale)** — представление трансформаций pieces
  в unit-шейдерах с 2025.06 (вместо готовых матриц).

### U

- **`unitsync` (`libunitsync`)** — C API для лобби: сканирование карт/игр/опций,
  VFS, checksums. См. [../tools/index.md](../tools/index.md).
- **UnitDef / WeaponDef / FeatureDef / ArmorDef / MoveDef** — таблицы
  определений контента в `gamedata/`.
- **Unit script (COB/LUS)** — скрипт анимации/логики юнита; COB — байткод,
  LUS — Lua. См. [../troubleshooting/animations-not-working.md](../troubleshooting/animations-not-working.md).
- **`useFootPrintCollisionVolume`** — тег unitDef, задающий hitvolume по
  footprint'у movedef'а; с 2025.01 без `collisionVolumeScales` реально
  используется footprint volume.

### V

- **VFS (Virtual File System)** — виртуальная ФС движка; режимы доступа:
  `p` (PWD, текущий рабочий каталог), `r` (RAW), `M` (MOD), `m` (MAP),
  `b` (BASE), `e` (MENU), пробел (NONE) (`rts/System/FileSystem/VFSModes.h`).
  См. [../file-formats/vfs.md](../file-formats/vfs.md).
- **`Viewport`/`gl` API** — Lua-API рендера (`rts/Lua/LuaOpenGL.cpp`); часть
  кастомных шейдеров/API нестабильна между версиями.
- **VRAM** — видеопамять; в Tracy добавлены графики использования VRAM (PR
  3576). См. [../performance/profiling.md](../performance/profiling.md).

### W

- **Widget** — unsynced Lua-скрипт интерфейса (`LuaUI/widgets/*.lua`) с
  `GetInfo()`. См.
  [../troubleshooting/widget-not-shown.md](../troubleshooting/widget-not-shown.md).
- **Watchdog** — поток контроля зависаний (`HangTimeout`), печатающий stack
  traces. См.
  [../troubleshooting/freezes-and-crashes.md](../troubleshooting/freezes-and-crashes.md).

### Z

- **`ZIP_ONLY`/`RAW_ONLY`/`MOD`/`MAP`/`BASE`** — именованные режимы VFS в Lua
  (`VFS.GAME`, `VFS.MAP`, `VFS.BASE`, ...). См.
  [../file-formats/vfs.md](../file-formats/vfs.md).

## Связанные разделы

- [../configuration/index.md](../configuration/index.md)
- [../file-formats/index.md](../file-formats/index.md)
- [../performance/index.md](../performance/index.md)
- [../debugging/index.md](../debugging/index.md)
- [../limitations/index.md](../limitations/index.md)

## Источники

`rts/Sim/Misc/GlobalConstants.h`, `rts/Rendering/Models/3DModelDefs.hpp`,
`rts/System/FileSystem/*`, `rts/Lua/*`, `rts/Sim/Units/Scripts/*`,
`doc/site/content/docs/guides/migrating-from-spring.md`,
`doc/site/content/changelogs/*.markdown`, `inventory/runtime/help.txt`.
