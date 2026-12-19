# Процесс разработки игры

В Recoil разработка игры обычно не требует пересборки движка: игра — это набор Lua-скриптов, определений и ассетов, который движок загружает в рантайме. C++-изменения нужны только при расширении самого движка.

Страница описывает общий цикл работы, шаги разработки контента, сборку и распространение, а также требования к знаниям и типичные ошибки.

## Общий цикл

```mermaid
flowchart LR
    A["Идея / изменение баланса"] --> B["Правка gamedata/*.lua, LuaRules, LuaUI, ассетов"]
    B --> C["Проверка синтаксиса и запуск .sdd в games/"]
    C --> D["infolog.txt / консоль / отладочные виджеты"]
    D --> E{"Нужны изменения движка?"}
    E -- "нет" --> B
    E -- "да" --> F["Правка C++, сборка через CMake/Docker"]
    F --> G["Тесты, sync-проверка, PR"]
    G --> B
```

Большую часть времени вы меняете файлы игры, проверяете их в матче и смотрите `infolog.txt`. Ветка с правкой C++ и пересборкой нужна только для новых возможностей движка, исправления багов или добавления API.

## Шаги разработки контента

### 1. Подготовка окружения

- Установите готовый движок или соберите его ([установка и сборка](../installation/index.md)).
- Создайте рабочий каталог и, при необходимости, изолируйте данные: `--isolation --isolation-dir <path> --write-dir <path>`. В режиме изоляции движок сканирует только указанный каталог (плюс записываемый каталог).
- Для разработки используйте **`.sdd`-каталог** в `games/`: это обычная папка с суффиксом `.sdd`, изменения в файлах подхватываются при следующем запуске карты/перезагрузке без упаковки архива. Для релиза собирайте `.sd7`/`.sdz`.

### 2. Структура проекта

Минимально нужны `modinfo.lua` с `name` и `modtype` и точки входа `LuaRules/main.lua` + `LuaRules/draw.lua` (если нужна LuaRules-логика), `LuaUI/main.lua` (если нужен свой UI). Полная раскладка каталогов описана в [раскладке каталогов](../project-structure/directory-layout.md).

Полезная привычка: использовать шаблоны [`minimal-game` и `rts-starter`](../project-structure/templates.md) (файлы лежат в `examples/templates/minimal-game` и `examples/templates/rts-starter`), затем добавлять свои файлы.

### 3. Написание логики

- **Правила и баланс** — `gamedata/modrules.lua`, `gamedata/unitdefs.lua` (или `units/*.lua` + стандартный загрузчик), `weapondefs.lua`, `movedefs.lua`, `featuredefs.lua`.
- **Synced-логика** — гаджеты в `LuaRules/Gadgets/` (или собственный обработчик). В synced-коде доступны `Spring.*` synced-функции, `UnitDefs`, `WeaponDefs`, `VFS` (без `RAW`); нельзя использовать несинхронизированные источники случайности/времени/файлов.
- **UI/ввод** — виджеты в `LuaUI/Widgets/`, OpenGL (`gl.*`) или RmlUi.
- **Обмен** между окружениями — через `SendToUnsynced`/`RecvFromSynced`, `Spring.SendLuaRulesMsg`, `Spring.SendLuaUIMsg`, `WG`/`GG`, `SYNCED` или rules params.

### 4. Проверка и отладка

- Запускайте `spring --game "<name> <version>" --map "<map>"` (или `--isolation` с нужными каталогами). Для быстрого запуска без меню используйте `--game` + `--map`.
- Смотрите `infolog.txt` (в записываемом каталоге), консоль и сообщения `Spring.Echo`/`Spring.Log`.
- Используйте `--list-*` для получения метаданных движка (`--list-def-tags`, `--list-config-vars`, `--list-synced-commands` и т. д.).
- Для автоматизации — `spring-headless` (без рендера) или `spring-dedicated` (релей); для реплеев без сетевых сокетов — `--only-local`.

### 5. Сборка и распространение

- Упакуйте игру в `.sdz` (ZIP) или `.sd7` (7z/LZMA, не solid для быстрого чтения `modinfo.lua`) — см. [упаковку и распространение](../project-structure/packaging-and-distribution.md).
- Для распространения через Rapid нужны `pool/`, `packages/*.sdp`, `rapid/` и `pr-downloader`; документация предупреждает о нестабильности старой инфраструктуры. Альтернативы — GitHub Releases/свой CDN/лаунчер.
- Обновляйте `modinfo.lua` (`version`) и зависимости (`depend`), следите за пересборкой archive cache при смене формата.

## Разработка самого движка (C++)

Если требуется изменить C++-код (рендеринг, симуляцию, Lua API, сеть):

1. Клонируйте репозиторий с submodules: `git clone --recursive https://github.com/beyond-all-reason/RecoilEngine`.
2. Соберите через `docker-build-v2/build.sh` (воспроизводимо, см. [Docker build v2](../installation/docker-build-v2.md)) или нативно по [сборке из исходников](../installation/build-from-source.md).
3. Для отладки используйте `CMAKE_BUILD_TYPE=Debug`/`RelWithDebInfo`, символы и отладчик (GDB/LLDB) — см. [настройку редактора и отладку](../getting-started/editor-setup.md).
4. Изменения в synced-коде проверяйте тестами (`BUILD_TESTING=ON`) и `SYNCCHECK`; помните про `streflop` и запрет недетерминированных операций в synced-пути.
5. Соблюдайте `AGENTS.md`, `AI_POLICY.md`, `contributing.md` в корне исходников.

!!! tip "Проверка перед отправкой изменений"
    Запускайте целевые тесты и `spring-headless`/sync-проверки, просматривайте `git diff` и убедитесь, что изменения не ломают детерминизм.

## Необходимые знания

| Роль | Обязательный минимум | Желательно |
|---|---|---|
| Дизайнер/новичок-скриптер | Lua (базовая грамматика/таблицы), структура `gamedata` и `Lua*`-окружений, Git | Опыт RTS, понимание VFS, чтение `infolog.txt` |
| Программист игровой логики | Lua 5.1, call-ins, synced/unsynced, API `Spring.*`/`Script.*`, отладка | C++ для чтения исходников движка, знание сетевой синхронизации |
| UI-разработчик | LuaUI, `gl.*` или RmlUi (RML/RCSS), базовый OpenGL | Шейдеры, вёрстка, Lua Language Server |
| Разработчик движка | C++23, CMake, Git, Linux/Windows-сборка, чтение большого C++-кода | OpenGL/GLSL, сетевые протоколы, pathfinding, Tracy-профилирование, Docker |

## Типичные ошибки процесса

| Симптом | Причина | Решение |
|---|---|---|
| Игра не видна в списке | Архив не в `games/`, нет `modinfo.lua`, нет обязательных `name`/`modtype` | Проверить каталог, `modinfo.lua`, `--isolation`; см. `ArchiveScanner.cpp` L74-L87, L221-L247 |
| `Failed to load: ...` в `infolog.txt` | Ошибка Lua/обработчика или отсутствует точка входа | Проверить имя файла и синтаксис, обработчик `main.lua`/`draw.lua` |
| Юнит удалён из defs | Нет `objectName` или файла модели в `objects3d/` (base loader) | Добавить модель/`objectName`; см. `cont/base/springcontent/gamedata/unitdefs.lua` L130-L150 |
| Synced/unsynced ошибка | Использование `VFS.RAW`, `io`/`os` или сетевых/локальных данных в synced | Перенести в unsynced или использовать разрешённые API |
| Матч не стартует | Нет карты или defs-таблицы невалидны | Проверить `maps/`, `gamedata/defs.lua`, `--map` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    Привязка шагов к исходникам:

    - **Подготовка окружения** — `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L39–L104, L133–L166; `rts/Lua/LuaVFS.cpp` L85–L100; `rts/System/FileSystem/Archives/ArchiveTypes.h`; `rts/System/FileSystem/DataDirLocater.cpp` L391–L444 (`games/`); `rts/System/FileSystem/ArchiveScanner.cpp` L441–L510, L795–L805.
    - **Написание логики** — `cont/base/springcontent/LuaGadgets/gadgets.lua` L26–L45, L145–L270; `cont/base/springcontent/LuaHandler/handler.lua`; `rts/Lua/LuaHandleSynced.cpp`; `doc/site/content/docs/guides/wupget.md` L8–L86.
    - **Проверка и отладка** — `rts/System/SpringApp.cpp` L138–L164, L522–L590, L704–L750; `rts/System/LogOutput.cpp` L122–L127; `doc/site/content/docs/guides/getting-started/headless-and-dedicated.md` L7–L36; runtime `inventory/runtime/help.txt`.
    - **Сборка и распространение** — `rts/System/FileSystem/ArchiveScanner.cpp` L441–L510, L987–L1110; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L219–L270; `rts/Game/Game.cpp` L356–L480; `rts/System/SpringApp.cpp` L704–L750.
    - **Разработка движка** — `README.markdown` L20–L57; `CMakeLists.txt` L1–L5, L250–L260, L705–L716; `doc/site/content/development/building-without-docker.md`; `doc/site/content/development/building-with-docker.md`; `.github/workflows/engine-build.yml`.
    - **Знания и ошибки** — `CMakeLists.txt` L1–L5; `rts/lib/lua/include/lua.h`; `doc/site/content/development/building-without-docker.md`; `doc/site/content/docs/guides/tools.md`; `rts/System/FileSystem/ArchiveScanner.cpp` L74–L87, L221–L247; `rts/Game/Game.cpp` L590–L640; `cont/base/springcontent/gamedata/unitdefs.lua` L130–L150; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L319–L340.
    - Статусы: `VERIFIED_SOURCE` / `DOCUMENTED` / `VERIFIED_RUNTIME`.

??? info "Источники и проверка достоверности"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)
    - [`rts/System/FileSystem/ArchiveScanner.cpp L441`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L441)
    - [`rts/Game/Game.cpp L356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356)
    - [`rts/System/SpringApp.cpp L704`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L704)
    - [`rts/Lua/LuaVFS.cpp L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L85)
    - [`rts/System/FileSystem/Archives/ArchiveTypes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/ArchiveTypes.h)
    - [`cont/base/springcontent/LuaGadgets/gadgets.lua L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26)
    - [`cont/base/springcontent/LuaHandler/handler.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua)
    - [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp)
    - [`rts/System/LogOutput.cpp L122`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L122)
    - [`docker-build-v2/build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/build.sh)
    - [`AI_POLICY.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI_POLICY.md)
    - [`contributing.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/contributing.md)
    - [`README.markdown L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L20)
    - [`CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L1)
    - [`doc/site/content/development/building-without-docker.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md)
    - [`doc/site/content/development/building-with-docker.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-with-docker.md)
    - [`.github/workflows/engine-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml)
    - [`rts/lib/lua/include/lua.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h)
    - [`cont/base/springcontent/gamedata/unitdefs.lua L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L130)

## Связанные материалы

- [Рабочий цикл и отладка](../getting-started/workflow.md)
- [Порядок загрузки](../project-structure/load-order.md)
- [Шаблоны проектов](../project-structure/templates.md)
- [Установка и сборка](../installation/index.md)
- [Сборка из исходников](../installation/build-from-source.md)
- [Настройка редактора и отладка](../getting-started/editor-setup.md)

## Следующий шаг

Узнайте, откуда взялся Recoil и что изменилось относительно Spring: переходите к [истории Recoil и связи со Spring](history-and-spring.md).

<div class="lesson-nav" markdown>

[← Сравнение с другими движками](comparison.md){ .md-button }

[Далее: История Recoil и Spring →](history-and-spring.md){ .md-button .md-button--primary .lesson-next }

</div>
