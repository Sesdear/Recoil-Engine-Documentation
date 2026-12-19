# Глоссарий

Краткий справочник терминов и идентификаторов Recoil Engine **2026.11.11**
(commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Термины сгруппированы по
темам: вторая колонка объясняет смысл простыми словами, третья ведёт в раздел с
подробностями. Определения даны по исходникам и официальной документации
pinned commit.

## Основы движка и запуск

| Термин | Простое объяснение | Где подробнее |
|---|---|---|
| **Recoil Engine** | Форк Spring Engine (`beyond-all-reason/RecoilEngine`); с 2025.01 использует дата-based версии (pinned — 2026.11.11) | [../migration/from-spring.md](../migration/from-spring.md) |
| **Data-dir** | Каталог данных движка (`base/`, `games/`, `maps/`, `springcontent.sdz`); бывает read-only (установка) и writable (`--write-dir`) | [../configuration/springsettings.md](../configuration/springsettings.md) |
| **`springsettings.cfg`** | Пользовательский конфиг движка; ключи задают рендер, логи, сеть, изоляцию и т.п. | [../configuration/springsettings.md](../configuration/springsettings.md), [../configuration/engine-config.md](../configuration/engine-config.md) |
| **`Packed`/start script** | Текстовый формат запуска игры (`[GAME]`, `[MODOPTIONS]`, `[MAPOPTIONS]`, `[TEAMn]`, `[PLAYERn]`); размер ограничен `MAX_PACKED_SIZE=65535` байт | [../configuration/start-scripts.md](../configuration/start-scripts.md) |
| **`spring-headless`** | Бинарник без рендера: только симуляция и Lua, draw-callin'ы — no-op; нужен start script/save/demo | [../tools/index.md](../tools/index.md) |
| **`spring-dedicated`** | Сетевая сборка без симуляции: ретранслирует трафик; требует `IsHost=1` | [../tools/index.md](../tools/index.md) |
| **Lockstep** | Модель синхронизации: все клиенты детерминированно симулируют игру и обмениваются командами; расхождения ловятся sync checksum | [../networking/desync.md](../networking/desync.md) |
| **Desync** | Расхождение состояния симуляции между участниками мультиплеера; обнаруживается по sync checksum | [../debugging/desync-debugging.md](../debugging/desync-debugging.md) |
| **Sync / Unsynced** | Synced-код выполняется детерминированно на всех клиентах (симуляция); unsynced — локально (рендер/UI) и не влияет на симуляцию | [../lua/synced-vs-unsynced.md](../lua/synced-vs-unsynced.md) |
| **`SYNCCHECK`** | Проверка sync checksum между клиентами (включена по умолчанию); `SYNC_HISTORY` хранит историю checksum | [../debugging/desync-debugging.md](../debugging/desync-debugging.md) |
| **`GAME_SPEED`** | 30 sim-кадров в секунду — базовая скорость симуляции (при game speed = 1) | [../limitations/engine-limitations.md](../limitations/engine-limitations.md) |
| **`infolog.txt`** | Основной лог движка в writable data-dir: версия, конфиг, загрузка, ошибки Lua/контента, stack traces | [../debugging/logging.md](../debugging/logging.md) |
| **`HangTimeout`** | Настройка watchdog (по умолчанию 60 с): при зависании печатает stack traces потоков; `-1` отключает | [../troubleshooting/freezes-and-crashes.md](../troubleshooting/freezes-and-crashes.md) |
| **`LuaAllocLimit`** | Modrule-лимит памяти Lua-аллокаций (по умолчанию 1536 MiB на состояние) | [../limitations/engine-limitations.md](../limitations/engine-limitations.md) |
| **`RecordDemo`** | Параметр start script, включает запись реплея | [../configuration/start-scripts.md](../configuration/start-scripts.md) |

## Контент, форматы и определения

| Термин | Простое объяснение | Где подробнее |
|---|---|---|
| **Defs (`gamedata/defs.lua`)** | Lua-таблицы определений юнитов, оружия, features, armor, moveDefs; загружаются в `LoadDefs` | [../file-formats/configuration.md](../file-formats/configuration.md) |
| **UnitDef / WeaponDef / FeatureDef / ArmorDef / MoveDef** | Таблицы определений контента в `gamedata/` (юнит, оружие, объект окружения, броня, тип движения) | [../definitions/index.md](../definitions/index.md) |
| **`modinfo.lua`** | Метаданные игры (`name`, `modtype`, `version`, `depend`, ...); `modtype=1` для primary-игры | [../configuration/modinfo.md](../configuration/modinfo.md) |
| **`mapinfo.lua`** | Метаданные карты в корне архива/`.sdd`; возвращает таблицу (`name`, `mapfile`, `worldTooltip`, `atmosphere`, ...) | [../configuration/modinfo.md](../configuration/modinfo.md), [../file-formats/maps.md](../file-formats/maps.md) |
| **`modrules.lua`** | Правила движка от игры (`system`, `movement`, `fireAtDead`, ...); ошибка загрузки — фатальна (попап) | [../configuration/modrules.md](../configuration/modrules.md) |
| **`modoptions.lua`/`ModOptions`** | Опции мода (`[MODOPTIONS]` в start script), читаемые в Lua через `Spring.GetModOptions()` | [../configuration/modoptions.md](../configuration/modoptions.md) |
| **CustomParams** | Произвольные строковые параметры unit/weapon/feature defs и игры (`customparams`), читаемые Lua через `customParams` | [../configuration/customparams.md](../configuration/customparams.md) |
| **`badTargetCategory`** | Тег weaponDef, запрещающий автоматическую атаку целей определённых категорий | [../weapons/weapon-definition-guide.md](../weapons/weapon-definition-guide.md) |
| **`MoveDef`** | Тип движения юнита (поверхности, глубина, скорость, размеры); используется `moveType` | [../troubleshooting/units-not-moving.md](../troubleshooting/units-not-moving.md) |
| **`useFootPrintCollisionVolume`** | Тег unitDef, задающий hitvolume по footprint'у `MoveDef`; с 2025.01 без `collisionVolumeScales` реально используется footprint volume | [../migration/from-spring.md](../migration/from-spring.md) |
| **Feature / `featureDef`** | Объект симуляции (деревья, металл, обломки) до `MAX_FEATURES=32000` и его определение (модель, размер, ресурсы) | [../features/index.md](../features/index.md) |
| **S3O** | Родной формат 3D-модели (`Spring unit\0`, header + pieces + текстуры `tex1`/`tex2`) | [../file-formats/models.md](../file-formats/models.md), [../models/s3o-spec.md](../models/s3o-spec.md) |
| **Assimp** | Внешняя библиотека импорта 3D-моделей; движок разрешает только whitelist (`3ds`, `dae`, `lwo`, `obj`, `blend`) через `CheckAssimpWhitelist` | [../file-formats/models.md](../file-formats/models.md) |
| **Fastgltf** | Библиотека парсинга glTF 2.0 (`.gltf`/`.glb`), добавленная в 2025.06 | [../file-formats/models.md](../file-formats/models.md) |
| **glTF/GLB** | Формат 3D-моделей glTF 2.0; материалы/PBR не используются, текстуры задаются метаданными (`tex1`/`tex2`, `unittextures/`) | [../file-formats/models.md](../file-formats/models.md) |
| **`.sd7`/`.sdz`/`.sdd`** | Поддерживаемые форматы архивов игры/карты: 7z (несолидный), ZIP, каталог | [../file-formats/archives.md](../file-formats/archives.md) |
| **SMF/SMT/SMD** | Бинарные форматы карты: heightmap/map (`.smf`), текстура карты (`.smt`), мини-карта/legacy TDF (`.smd`) | [../file-formats/maps.md](../file-formats/maps.md) |
| **DDS, BC4/BC5/BC7, DX10** | Форматы сжатых текстур; движок поддерживает DDS/BC1–BC7 и half-float (PR 3747); `unitpics/` не переворачивается при загрузке | [../file-formats/textures.md](../file-formats/textures.md) |
| **`DemoFile` / `.sdfz`** | Формат реплея: gzip + `DemoFileHeader` (352 байта), magic `spring demofile`, `DEMOFILE_VERSION=5` | [../file-formats/replays.md](../file-formats/replays.md) |
| **VFS (Virtual File System)** | Виртуальная ФС движка; режимы доступа: `p` (PWD), `r` (RAW), `M` (MOD), `m` (MAP), `b` (BASE), `e` (MENU), пробел (NONE) (`rts/System/FileSystem/VFSModes.h`) | [../file-formats/vfs.md](../file-formats/vfs.md) |
| **LuaVFS** | Lua-интерфейс VFS (`VFS.Include`, `VFS.FileExists`, `VFS.DirList`, `VFS.UseArchive`) | [../file-formats/vfs.md](../file-formats/vfs.md) |
| **ArchiveCache (`ArchiveCache22.lua`)** | Файл кэша метаданных архивов в `cache/` writable data-dir; `INTERNAL_VER=22` (`ArchiveScanner.cpp`); ускоряет повторное сканирование, пересоздаётся при повреждении/смене версии | [../file-formats/archives.md](../file-formats/archives.md) |
| **ArchiveScanner** | Подсистема обнаружения и индексирования игр/карт/зависимостей в data-dir'ах (`rts/System/FileSystem/ArchiveScanner.*`) | [../file-formats/archives.md](../file-formats/archives.md) |
| **CEG (Custom Explosion Generator)** | Система настраиваемых визуальных эффектов взрывов/частиц через теги CEG/`explosionGenerators` | [../file-formats/models.md](../file-formats/models.md) |
| **Content error (`content_error`)** | Исключение движка для ошибок контента (модели, карты, defs, `modrules.lua` и т.п.); при загрузке игры приводит к попапу/записи в лог и аварийному завершению загрузки | [../troubleshooting/game-wont-load.md](../troubleshooting/game-wont-load.md) |

## Lua, скрипты и контексты

| Термин | Простое объяснение | Где подробнее |
|---|---|---|
| **Callin** | Функция Lua, вызываемая движком в synced/unsynced контексте (например, `GameFrame`, `UnitCreated`, `DrawWorld`) | [../lua-api/index.md](../lua-api/index.md) |
| **Callout** | Функция движка/объекта, вызываемая из Lua unit script (COB/LUS), например `AimWeapon`, `FireWeapon`, `QueryWeapon` | [../lua-api/index.md](../lua-api/index.md) |
| **Gadget** | Synced/unsynced Lua-скрипт `LuaRules`/`LuaGaia` (`LuaRules/Gadgets/*.lua`), загружаемый `gadgets.lua` | [../troubleshooting/gadget-not-loaded.md](../troubleshooting/gadget-not-loaded.md) |
| **Widget** | Unsynced Lua-скрипт интерфейса (`LuaUI/widgets/*.lua`) с `GetInfo()` | [../troubleshooting/widget-not-shown.md](../troubleshooting/widget-not-shown.md) |
| **LuaRules** | Synced/unsynced Lua-контекст игры (`LuaRules/main.lua`, `LuaRules/draw.lua`) | [../lua/luarules.md](../lua/luarules.md) |
| **LuaGaia** | Lua-контекст карты (`LuaGaia/main.lua`, `LuaGaia/draw.lua`); загружается, если карта содержит файлы и `LuaGaia=1` | [../troubleshooting/gadget-not-loaded.md](../troubleshooting/gadget-not-loaded.md) |
| **LuaUI** | Unsynced пользовательский интерфейс (`luaui.lua` или `LuaUI/main.lua`); виджеты | [../troubleshooting/widget-not-shown.md](../troubleshooting/widget-not-shown.md) |
| **COB (Compiled Old Bytecode)** | Скриптовый формат unit script на основе байткода; выполняется `CCobInstance` (`CobInstance.cpp`); заменяется LUS | [../animations/cob-bos.md](../animations/cob-bos.md) |
| **LUS (Lua Unit Script)** | Unit script на Lua через `Spring.UnitScript.*`; альтернатива COB | [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md) |
| **Unit script (COB/LUS)** | Скрипт анимации/логики юнита; COB — байткод, LUS — Lua | [../troubleshooting/animations-not-working.md](../troubleshooting/animations-not-working.md) |
| **`AimWeapon`** | Callout unit script, запрашивающий углы наведения оружия; с 2026.06 получает unit-relative `heading`/`pitch` | [../troubleshooting/weapon-not-firing.md](../troubleshooting/weapon-not-firing.md) |
| **`Engine.FeatureSupport`** | Lua-таблица флагов возможностей/версий (`transformsInGL4`, `maxPiecesPerModel`, `liveConfigChanges` и др.) для совместимого кода | [../lua-api/index.md](../lua-api/index.md) |
| **`Viewport`/`gl` API** | Lua-API рендера (`rts/Lua/LuaOpenGL.cpp`); часть кастомных шейдеров/API нестабильна между версиями | [../rendering/index.md](../rendering/index.md) |
| **TRS (Translation/Rotation/Scale)** | Представление трансформаций pieces в unit-шейдерах с 2025.06 (вместо готовых матриц) | [../migration/from-spring.md](../migration/from-spring.md) |
| **`ZIP_ONLY`/`RAW_ONLY`/`MOD`/`MAP`/`BASE`** | Именованные режимы VFS в Lua (`VFS.GAME`, `VFS.MAP`, `VFS.BASE`, ...) | [../file-formats/vfs.md](../file-formats/vfs.md) |

## Сеть, рендер и подсистемы

| Термин | Простое объяснение | Где подробнее |
|---|---|---|
| **OpenGL** | Единственный графический API движка; требуются GLSL, multitexture, texture_env_combine, texture_compression, texture_float, NPOT, FBO | [../limitations/engine-limitations.md](../limitations/engine-limitations.md) |
| **OpenAL** | Звуковой бэкенд движка (`rts/System/Sound/OpenAL`) с `Null`-запасным вариантом | [../configuration/engine-config.md](../configuration/engine-config.md) |
| **RmlUi** | Библиотека UI на RML/RCSS с Lua-API `RmlUi` (v6.2 в 2026.06); дополняет/заменяет старый UI | [../user-interface/rmlui.md](../user-interface/rmlui.md) |
| **Pathfinding (QTPFS, PFS)** | Подсистемы поиска пути; `modrules.system.pathFinderSystem` и параметры QTPFS | [../configuration/modrules.md](../configuration/modrules.md) |
| **EnTT** | Библиотека ECS (Entity Component System), используемая гибридно: реестр/события и move systems в `rts/Sim/Ecs/`, QTPFS и др. | [../performance/techniques-simd-ecs-dod.md](../performance/techniques-simd-ecs-dod.md) |
| **VRAM** | Видеопамять; в Tracy добавлены графики использования VRAM (PR 3576) | [../performance/profiling.md](../performance/profiling.md) |

## Инструменты и диагностика

| Термин | Простое объяснение | Где подробнее |
|---|---|---|
| **`demotool`** | Утилита разбора реплеев (`.sdfz`, `tools/DemoTool/`), таргет `EXCLUDE_FROM_ALL` | [../tools/index.md](../tools/index.md) |
| **`unitsync` (`libunitsync`)** | C API для лобби: сканирование карт/игр/опций, VFS, checksums; требует `Init` | [../tools/index.md](../tools/index.md) |
| **`Pr-downloader`** | Утилита скачивания контента (rapid/map/game/engine); внешний субмодуль `tools/pr-downloader` | [../tools/game-archives.md](../tools/game-archives.md) |
| **Tracy** | Профайлер CPU/GPU/памяти (`rts/lib/tracy`, `TRACY_ENABLE=ON`); клиент и библиотека должны соответствовать версии | [../debugging/profilers.md](../debugging/profilers.md) |
| **Watchdog** | Поток контроля зависаний (`HangTimeout`), печатающий stack traces потоков | [../troubleshooting/freezes-and-crashes.md](../troubleshooting/freezes-and-crashes.md) |
| **S3O Kit / Skeletor S3O / Upspring** | Внешние инструменты для работы с S3O (Blender-аддоны, редактор/просмотрщик) | [../tools/model-and-map-editors.md](../tools/model-and-map-editors.md) |

??? note "Внутреннее устройство движка (C++)"
    Полезные точки входа для проверки фактов из глоссария:

    - `rts/Sim/Misc/GlobalConstants.h` — `GAME_SPEED`, `MAX_*`, лимиты.
    - `rts/Rendering/Models/3DModelDefs.hpp`, `rts/Rendering/Models/IModelParser.cpp`
      — `MAX_MODEL_OBJECTS=3840`, `MAX_PIECES_PER_MODEL=65534`, whitelist Assimp.
    - `rts/System/FileSystem/ArchiveScanner.cpp`, `ArchiveLoader.cpp`,
      `VFSModes.h` — форматы архивов, `ArchiveCache22`, режимы VFS.
    - `rts/Lua/*` — callin'ы/callout'ы, `LuaUnitDefs.cpp` (`scriptName`),
      `LuaSyncedCtrl.cpp`/`LuaSyncedRead.cpp`, `LuaHandleSynced.cpp` (sandbox,
      synced/unsynced API).
    - `rts/Sim/Units/Scripts/*` — `CobInstance`, `LuaUnitScript`, `UnitScriptFactory`.
    - `rts/System/LogOutput.cpp`, `rts/System/Log/*` — уровни и секции логов.

??? info "Источники и проверка достоверности"
    - `rts/Sim/Misc/GlobalConstants.h`, `rts/Rendering/Models/3DModelDefs.hpp`,
      `rts/System/FileSystem/*`, `rts/Lua/*`, `rts/Sim/Units/Scripts/*`,
      `rts/System/LogOutput.cpp`, `rts/System/Log/*`.
    - [`doc/site/content/docs/guides/migrating-from-spring.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/migrating-from-spring.md),
      [`doc/site/content/changelogs/*.markdown`](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs),
      `inventory/runtime/help.txt`.
    - Статусы: определения терминов подтверждены по pinned-исходникам
      (`VERIFIED_SOURCE`), если в тексте не указано иное; внешние инструменты
      не проверялись (`PARTIAL`/`DOCUMENTED`).

## Типичные ошибки

| Ошибка | Причина | Как правильно |
|---|---|---|
| Искать `UnitDefs[id].script` | В Lua-таблице нет поля `script` | Используйте `scriptName` (legacy `scriptPath`) |
| Вызывать `Spring.SetUnitFireState` | Такой функции нет в API 2026.11.11 | Отправляйте `CMD.FIRE_STATE` через `Spring.GiveOrderToUnit` |
| Пытаться использовать `Spring.MapArchive`/`snext`/`gl.UnitGL4` | API удалены в 2025–2026 | См. [../migration/from-spring.md](../migration/from-spring.md); `gl.UnitShape`/`gl.FeatureShape` при этом существуют |
| Считать `Spring.GetSelectedUnits` доступной в synced-коде | Она зарегистрирована в `LuaUnsyncedRead` | Читайте выбранных юнитов из unsynced-контекста |
| Путать `LuaRules` и `LuaGaia` | `LuaRules` — контекст игры (`MOD_BASE`), `LuaGaia` — контекст карты (файлы в карте) | См. [../troubleshooting/gadget-not-loaded.md](../troubleshooting/gadget-not-loaded.md) |
| Считать дата-based версию номером `105.x` | С 2025.01 версии дата-based | Ориентируйтесь на `2026.11.11` и `ENGINE_VERSION.md` |

## Связанные разделы

- [../configuration/index.md](../configuration/index.md)
- [../file-formats/index.md](../file-formats/index.md)
- [../performance/index.md](../performance/index.md)
- [../debugging/index.md](../debugging/index.md)
- [../limitations/index.md](../limitations/index.md)

## Следующий шаг

Глоссарий — справочная страница: вернитесь к [оглавлению документации](../index.md)
или откройте справочник [Lua API](../lua-api/index.md), когда понадобится
конкретная функция.

<div class="lesson-nav" markdown>

[← Назад: Ограничения](../limitations/index.md){ .md-button }

</div>
