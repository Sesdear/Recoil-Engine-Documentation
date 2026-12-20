# Возможности и ограничения

Страница фиксирует проверяемые возможности движка и ограничения, важные при планировании проекта. Она поможет понять, что Recoil уже умеет из коробки, а что придётся делать в Lua, контенте или внешних инструментах.

## Как читать статусы

| Статус | Значение |
|---|---|
| `VERIFIED_SOURCE` | Есть в коде на закреплённом коммите |
| `VERIFIED_RUNTIME` | Подтверждено бинарником `2026.11.11` |
| `DOCUMENTED` | Заявлено в документации движка |
| `PARTIAL` | Подтверждено частично |
| `UNSUPPORTED` | Функциональность отсутствует или официально не поддерживается |

## Возможности

| Возможность | Что именно есть | Статус и источник |
|---|---|---|
| Симуляция RTS | Юниты, команды, фабрики, ресурсы, оружие, снаряды, фичи, LoS/радар, pathfinding | `VERIFIED_SOURCE`: `rts/Sim/`, `rts/Game/Game.cpp`; `DOCUMENTED`: `unit-types-basics.md`, `basecontent.md` |
| Детерминированность и сеть | `SYNCCHECK`, `streflop`, `SYNC_HISTORY`, клиент/сервер, реплеи, `--only-local` | `VERIFIED_SOURCE`: `CMakeLists.txt` L250-L263, L440-L446; `rts/Net/`; `SpringApp.cpp` L164 |
| Lua API | Lua 5.1 + Recoil extensions; synced/unsynced окружения; тысячи функций `Spring.*`, `Script.*`, `gl.*`, `VFS.*` | `VERIFIED_SOURCE`: `rts/Lua/`; `rts/lib/lua/include/lua.h`; инвентарь `inventory/lua-api.json` |
| Аддоны | Гаджеты/виджеты через обработчики; call-ins; обмен сообщениями (`SendToUnsynced`, `SendLua*Msg`, `SYNCED`) | `VERIFIED_SOURCE`: `LuaGadgets/gadgets.lua`, `LuaHandler/handler.lua`; `DOCUMENTED`: `widgets-and-gadgets.md`, `wupget.md` |
| RmlUi | Встроенный UI-фреймворк RML/RCSS в LuaUI | `VERIFIED_SOURCE`: `rts/Rml/`, `rts/lib/RmlUi`; `DOCUMENTED`: `getting-started-with-rmlui.md`, changelog `2025.01.6` |
| Модели | S3O, 3DO, glTF/GLB, ограниченный Assimp-импорт | `VERIFIED_SOURCE`: `rts/Rendering/Models/IModelParser.cpp` L44-L70 |
| Звук | OpenAL, Ogg/Vorbis, WAV; отключаемо `NO_SOUND` | `VERIFIED_SOURCE`: `rts/System/Sound/CMakeLists.txt`; `rts/System/Sound/` |
| Headless/dedicated | Симуляция без рендера и сетевой релей | `VERIFIED_SOURCE`: `rts/builds/headless/CMakeLists.txt`, `rts/builds/dedicated/CMakeLists.txt`; `DOCUMENTED`: `headless-and-dedicated.md`; `VERIFIED_RUNTIME`: бинарники присутствуют |
| Инструменты | `unitsync`, `pr-downloader`, CLI `--list-*` (config vars, def tags, synced/unsynced commands, AI interfaces, skirmish AIs, CEG classes) | `VERIFIED_RUNTIME`: `inventory/runtime/help.txt`, каталог `inventory/runtime/`; `VERIFIED_SOURCE`: `SpringApp.cpp` L138-L158, L522-L575 |
| Локализация путей | UTF-8 пути (с `2026.06`) | `DOCUMENTED`: changelog `2026-06` L10; `VERIFIED_SOURCE`: `rts/System/Platform/`, `nowide` |
| Архивы и VFS | `.sd7` (7z/LZMA), `.sdz` (ZIP), `.sdd` (каталог), `.sdp`/Rapid, VFS-режимы и зависимости | `VERIFIED_SOURCE`: `ArchiveTypes.h`, `ArchiveLoader.cpp`, `VFSModes.h`; `DOCUMENTED`: `first-steps-with-the-engine.md` L133-L167 |
| 64-bit Linux/Windows | amd64-linux, arm64-linux, amd64-windows | `VERIFIED_SOURCE` / `VERIFIED_RUNTIME`: CI и релиз `2026.11.11` |

## Ограничения

| Ограничение | Детали | Статус и источник |
|---|---|---|
| Лицензия GPL | GPL v2-or-later для движка; производные игры/моды должны соблюдать несовместимость с проприетарным кодом; контент может оставаться закрытым | `VERIFIED_SOURCE`: заголовки исходников, `README.markdown` L59-L61; `DOCUMENTED`: `choose-recoil.md` L11-L20 |
| Только 64-bit и две архитектуры | CMake падает при 32-bit и неподдерживаемом процессоре | `VERIFIED_SOURCE`: `CMakeLists.txt` L103-L119; `DOCUMENTED`: changelog `2025-06` L10-L12 |
| Нет официальной macOS | Ветки кода остались, но нет CI/релизов/инструкций | `VERIFIED_SOURCE`: CMake, CI; `UNSUPPORTED` официально |
| Нет встроенного редактора | Карты/модели/UI делаются внешними инструментами; в движке есть только отдельные утилиты и генератор пустых карт | `VERIFIED_SOURCE`: `tools/`, `cont/base/springcontent/mapgenerator`; `DOCUMENTED`: `tools.md` |
| Lua 5.1 | Нет `goto`, `//`, битовых операторов 5.3/5.4, стандартных `io/os` в synced; часть функций ограничена песочницей | `VERIFIED_SOURCE`: `rts/lib/lua/include/lua.h`; `rts/Lua/LuaHandleSynced.cpp` L70-L115; `rts/Lua/LuaLibs.cpp` |
| Ограничения synced-кода | Нет доступа к `VFS.RAW`, `io`/`os`/`debug` (кроме оговорённых исключений), нельзя читать unsynced-данные; ошибки в synced-гаджетах могут ломать синхронизацию | `VERIFIED_SOURCE`: `rts/Lua/LuaVFS.cpp` L255-L260; `LuaHandleSynced.cpp`; `DOCUMENTED`: changelog `2026-07` |
| Нужны определения и карта | `gamedata/defs.lua` обязан вернуть валидные таблицы `UnitDefs`, `FeatureDefs`, `WeaponDefs`, `ArmorDefs`, `MoveDefs`; без карты матч не запустится | `VERIFIED_SOURCE`: `rts/Game/Game.cpp` L590-L640; `DOCUMENTED`: `first-steps-with-the-engine.md` L133-L167, L272-L286 |
| Модели обязательны для unit/feature | В basecontent `gamedata/unitdefs.lua` удаляет unitdef без `objectName`/модели; в `2025.01` отсутствие модели упоминается как причина падения | `VERIFIED_SOURCE`: `cont/base/springcontent/gamedata/unitdefs.lua` L130-L150; `DOCUMENTED`: changelog `2025-01-6` L10 |
| Ограничения ассетов | Палитровые изображения не принимаются; S3O не поддерживает скиннинг/встроенную анимацию; glTF — ограниченно | `DOCUMENTED`: `migrating-from-spring.md` L186-L188; `blender-gltf-import/_index.md` L20-L40; `VERIFIED_SOURCE`: `rts/Rendering/Models/IModelParser.cpp` L44-L70 |
| Нет гарантии совместимости реплеев между версиями | Реплеи привязаны к версии движка; спека/версия меняются | `DOCUMENTED`: `technicalities-of-starting-a-match.markdown` L19; `changelog-2026-06` L6-L20 |
| Ограничения Rapid | Rapid-инфраструктура на `repos.springrts.com` нестабильна; для новых проектов документация рекомендует GitHub Releases/свой CDN | `DOCUMENTED`: `first-steps-with-the-engine.md` L219-L270 |
| Нет встроенной проверки лицензий контента | Движок не управляет лицензированием ассетов; это ответственность разработчика | `DOCUMENTED`: `choose-recoil.md` L11-L20 |

## Практические следствия для проекта

- **Планируйте контент-пайплайн**: модели, текстуры и карты придётся готовить вне движка; заложите конвертацию в S3O или glTF и сборку архивов.
- **Соблюдайте границу synced/unsynced**: игровая логика и баланс — в synced-гаджетах (только детерминированные операции), UI/ввод — в LuaUI/unsynced. Не используйте `os.time`, `math.random` без synced RNG в synced-коде.
- **Проверяйте совместимость API**: используйте `Engine.FeatureSupport` и следите за changelog; новые возможности могут отсутствовать в старых бинарниках.
- **Учитывайте GPL** при выборе архитектуры: код игры открыт, контент может быть закрытым; при распространении бинарников движка соблюдайте условия GPL.

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - Список возможностей и ограничений опирается на `rts/Sim/`, `rts/Game/Game.cpp` L590–L640; `CMakeLists.txt` L250–L263, L440–L446, L103–L119; `rts/Lua/` и `LuaHandleSynced.cpp` L70–L115; `rts/Lua/LuaVFS.cpp` L255–L260; `rts/Rendering/Models/IModelParser.cpp` L44–L70; `rts/System/Sound/CMakeLists.txt`; `rts/builds/headless/CMakeLists.txt` и `rts/builds/dedicated/CMakeLists.txt`; `tools/unitsync`, `tools/pr-downloader`; `cont/base/springcontent/gamedata/unitdefs.lua` L130–L150.
    - Дополнительные источники: `doc/site/content/docs/guides/migrating-from-spring.md` L13–L225; `doc/site/content/docs/guides/getting-started/blender-gltf-import/_index.md` L10–L40; `doc/site/content/articles/technicalities-of-starting-a-match.markdown` L15–L25; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L219–L270; `rts/Lua/LuaConstEngine.cpp` L20–L70.
    - Статусы: `DOCUMENTED` / `VERIFIED_SOURCE`; детали по платформам и инструментам — в [platforms.md](platforms.md) и [../installation/index.md](../installation/index.md).

??? info "Источники и проверка достоверности"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/Game/Game.cpp L590`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L590)
    - [`CMakeLists.txt L250`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L250)
    - [`rts/lib/lua/include/lua.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h)
    - [`rts/Rendering/Models/IModelParser.cpp L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L44)
    - [`rts/System/Sound/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt)
    - [`rts/builds/headless/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/CMakeLists.txt)
    - [`rts/builds/dedicated/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/CMakeLists.txt)
    - [`README.markdown L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L59)
    - [`rts/Lua/LuaHandleSynced.cpp L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L70)
    - [`rts/Lua/LuaLibs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp)
    - [`rts/Lua/LuaVFS.cpp L255`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L255)
    - [`cont/base/springcontent/gamedata/unitdefs.lua L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L130)
    - [`doc/site/content/articles/technicalities-of-starting-a-match.markdown L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/technicalities-of-starting-a-match.markdown#L15)
    - [`rts/Lua/LuaConstEngine.cpp L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L20)

## Связанные материалы

- [Сравнение с другими движками](comparison.md)
- [Процесс разработки игры](development-process.md)
- [Поддерживаемые платформы](platforms.md)
- [Установка и сборка](../installation/index.md)
- [Ограничения движка](../limitations/index.md)

## Следующий шаг

Посмотрите, чем Recoil отличается от Unity, Godot, Unreal Engine и OpenRA: переходите к [сравнению движков](comparison.md).

<div class="lesson-nav" markdown>

[← Архитектурный обзор](architecture-overview.md){ .md-button }

[Далее: Сравнение с другими движками →](comparison.md){ .md-button .md-button--primary .lesson-next }

</div>
