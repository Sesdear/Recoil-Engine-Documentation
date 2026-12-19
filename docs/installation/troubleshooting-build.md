# Типичные ошибки сборки и запуска

Ниже собраны ошибки, которые следуют из CMake-проверок и документации движка, и способы их устранения. Сборка в среде подготовки документации не запускалась (нет Docker/пакетов), поэтому диагностика основана на исходниках/документации (`VERIFIED_SOURCE` / `DOCUMENTED`); фактические сообщения могут немного отличаться.

## Как искать причину

1. Определите этап: конфигурация CMake, контейнерная сборка Docker build v2, запуск движка или загрузка данных/контента.
2. Найдите точное сообщение об ошибке в выводе консоли или в `infolog.txt` (write-dir).
3. Сверьтесь с таблицей ниже; проверьте, что окружение соответствует требованиям (64-bit, CMake ≥ 3.27, submodules, зависимости).
4. После исправления повторите только нужный этап: `cmake --fresh`, `docker-build-v2/build.sh --configure ...`, перезапуск матча с `--write-dir`.

## 1. Ошибки CMake/конфигурации

| Ошибка/симптом | Причина | Решение |
|---|---|---|
| `CMake 3.27 or higher is required` | Старый CMake | Обновите CMake ≥ 3.27 (в Docker-образе ставится `cmake==3.27.*`) |
| Ошибки синтаксиса C++ / `CMAKE_CXX_STANDARD 23` | Компилятор не поддерживает C++23 | Используйте современный GCC/Clang (CI — GCC 13); проверьте `g++ --version` |
| `gcc >=7.0 required` | Слишком старый GCC | Установите GCC ≥ 7 (фактически нужен C++23-совместимый) |
| `RecoilEngine requires a 64-bit build environment.` | 32-битный toolchain/ОС | Собирайте на 64-bit x86-64 или ARM64 |
| `Unsupported architecture: ... Only ARM64 and x86-64 are supported.` | Не x86-64/ARM64 | Используйте поддерживаемую архитектуру/кросс-компиляцию через Docker |
| `Could not find ...` для SDL2/DevIL/OpenGL/Fontconfig/Freetype/EXPAT/X11/ZLIB/Libunwind/OpenAL/OggVorbis | Нет dev-пакетов | Установите зависимости (см. [linux-debian-ubuntu.md](linux-debian-ubuntu.md), [linux-other.md](linux-other.md)) |
| Ошибка `SevenZip`/`7z` при сборке basecontent | Нет `7z`/`p7zip-full` | Установите 7-Zip CLI |
| `find_package(Git REQUIRED)` не находит Git | Нет `git` в PATH, но есть `.git` | Установите Git или используйте tar-архив исходников без `.git` |
| `The source directory ... does not match ...` / submodules пусты | Не инициализированы submodules | `git submodule update --init --recursive` |
| Предупреждение о `CMAKE_CXX_FLAGS`/`C_FLAGS` и sync | Ручные флаги компилятора могут нарушить синхронизацию | Не задавайте произвольные флаги; используйте штатные build-типы/тулчейн |
| Не находятся статические библиотеки при `PREFER_STATIC_LIBS=TRUE` | Нет статических `.a`/`.pc` | Оставьте `PREFER_STATIC_LIBS=FALSE` или используйте Docker-образ со `spring-static-libs` |
| CMake находит не тот Python/`cmake` | Разные версии в PATH | Проверьте `which cmake`, версию; в Docker используется отдельный образ |

??? info "Источники и проверка достоверности (CMake)"
    - `CMakeLists.txt` L1, L3–L5, L37–L44, L103–L108, L110–L119, L24–L25, L310–L317, L610–L613, L48–L54; `all-linux/Dockerfile` L15–L19, L30–L34, L40–L48; `rts/CMakeLists.txt` L38, L86, L110; `rts/builds/legacy/CMakeLists.txt` L17–L48; `rts/System/Sound/CMakeLists.txt` L47–L50; `cont/base/CMakeLists.txt` L7; `docker-build-v2/build.sh` L84–L110; `README.markdown` L5–L10; `doc/site/content/development/building-without-docker.md` L21–L70. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## 2. Ошибки Docker build v2

| Симптом | Причина | Решение |
|---|---|---|
| `You are trying to run build.sh as root, that won't work!` | Запуск от root | Запустите от обычного пользователя; настройте группу `docker`/rootless Podman; для осознанного обхода есть `SKIP_ROOT_CHECK` (не рекомендуется) |
| `WARNING: You have unsynced git submodules!` и выход | Submodules не инициализированы/рассинхронизированы | `git submodule update --init --recursive`; файл `.i-understand-git-submodules.txt` — только если понимаете последствия |
| `Target platform ... is not supported` | Неверные `--arch`/ОС | Допустимы `amd64-linux`, `arm64-linux`, `amd64-windows` |
| `Neither docker nor podman is installed` | Нет рантайма | Установите Docker/Podman или задайте `CONTAINER_RUNTIME` |
| `Error: Inside the container, the user (...) does not match ...` | Эвристика UID/GID не сработала | Следуйте подсказке: `FORCE_UID_FLAGS=1` или `FORCE_NO_UID_FLAGS=1` |
| `the input device is not a TTY` | Нет TTY в CI/агенте | Скрипт уже условно добавляет `-t`; при ручном запуске используйте TTY или неинтерактивный режим |
| Сборка падает на Windows-образе | Нет mingwlibs/несовпадение toolchain | Пересоберите образ `docker-build-v2/images/amd64-windows/build.sh`, проверьте `MINGWLIBS` |
| Долгая сборка на Windows | Работа с файлами вне WSL | Держите исходники внутри файловой системы WSL2 |

??? info "Источники и проверка достоверности (Docker)"
    - `docker-build-v2/build.sh` L1–L130, L150–L220; `docker-build-v2/README.md` L15–L40, L117–L140; `docker-build-v2/_resolve_container_runtime.sh`. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## 3. Ошибки запуска движка

| Симптом | Причина | Решение |
|---|---|---|
| `Not a single writable data directory found!` | Нет write-dir | Запустите из записываемого каталога, укажите `--write-dir`, `SPRING_WRITEDIR`, `SpringData` или `isolated.txt` |
| Игра не найдена в списке/по `--game` | Неверный каталог, нет `modinfo.lua`, отсутствуют `name`/`modtype` | Проверьте `games/`, `modinfo.lua`, `--isolation-dir`; см. `ArchiveScanner.cpp` L74–L87, L221–L247 |
| Ошибка `Dependent archive "..." not found` | В `modinfo.lua` указана зависимость, которой нет среди архивов | Установите зависимость или исправьте `depend` |
| Карта не загружается | Карта отсутствует/неверное имя/не в `maps/` | Поместите карту в `maps/`, проверьте имя в `--map` |
| `Headless ... can not be run in interactive mode` | Запуск `spring-headless` без start-script/`--game`+`--map` | Укажите `--game` и `--map`, start-script, demo или save |
| `LuaUI Entry Point` и затем ошибка Lua | Синтаксическая/логическая ошибка в `LuaUI/main.lua` или виджете | Смотрите `infolog.txt`, исправьте Lua; проверьте `luac -p` |
| Гаджет/виджет не загружается | Нет `GetInfo()`/неверное имя точки входа, ошибка в файле | Лог `Failed to load: ...`; см. `LuaGadgets/gadgets.lua`, `LuaHandler/handler.lua` |
| `[FATAL ERROR]: could not load model "..."` | В unitdef/featuredef указана отсутствующая модель | Добавьте модель в `objects3d/` или исправьте `objectName`/`object` |
| Отсутствуют символы отладки в релизном бинарнике | Релиз поставляется со `-dbgsym.tar.zst` и split debug | Используйте debug-символы или локальную сборку `Debug`/`RelWithDebInfo` |
| Нет звука | Нет OpenAL-бэкенда/устройства или сборка `NO_SOUND`/headless | Проверьте настройки звука и `infolog.txt`; `spring-headless` без звука по определению |
| Падение при `--list-ceg-classes` | Известный дефект бинарника `2026.11.11` | Не используйте этот флаг в автоматизации (см. `ENGINE_VERSION.md`) |

??? info "Источники и проверка достоверности (запуск)"
    - `rts/System/FileSystem/DataDirLocater.cpp` L449–L490; `rts/System/FileSystem/ArchiveScanner.cpp` L74–L87, L221–L247, L1533–L1630; `rts/System/SpringApp.cpp` L667–L750; `cont/base/springcontent/LuaGadgets/gadgets.lua`; `cont/base/springcontent/LuaHandler/handler.lua`; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L319–L340; `ENGINE_VERSION.md`. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## 4. Ошибки данных/контента

| Симптом | Причина | Решение |
|---|---|---|
| `Error loading UnitDefs/FeatureDefs/WeaponDefs/ArmorDefs/MoveDefs` | `gamedata/defs.lua` не вернул одну из обязательных таблиц | Проверьте `gamedata/defs.lua` и подключаемые файлы; basecontent даёт fallback, но ваш override может его сломать |
| `Failed to load gamedata/modrules.lua` | Синтаксическая ошибка/невалидный возврат | `gamedata/modrules.lua` должен вернуть таблицу (Lua-таблицу), проверьте синтаксис |
| UnitDef удалён/не создаётся | Нет `objectName`, модели, `movementClass`/MoveDef, неверные значения (`health <= 0`, `buildTime <= 0`, отрицательные costs) | Смотрите логи и `UnitDef.cpp`/`unitdefs.lua` |
| Ошибки Lua `Failed to load: ... (table data expected...)` | Файл аддона не вернул таблицу/вернул ошибку | Проверьте формат гаджета/виджета, `GetInfo()` |
| Рассинхрон в мультиплеере | Несинхронизированная логика в synced-коде/нестандартные флаги сборки | Соблюдайте `SYNCCHECK`/`streflop`, не используйте `math.random`/`os.time` в synced без синхронных API |

??? info "Источники и проверка достоверности (контент)"
    - `rts/Game/Game.cpp` L573–L640; `rts/Sim/Units/UnitDef.cpp` L300–L460; `cont/base/springcontent/gamedata/unitdefs.lua` L130–L170; `rts/Lua/LuaHandleSynced.cpp`; `CMakeLists.txt` L48–L54, L250–L253. Статус: `VERIFIED_SOURCE`.

## Технические подробности

??? note "Внутреннее устройство движка (C++): проверки при старте"
    - **CMake.** `cmake_minimum_required(VERSION 3.27)`, `CMAKE_CXX_STANDARD 23`, проверки 64-bit и архитектуры x86-64/ARM64, `find_package(Git REQUIRED)` при наличии `.git`, обязательные `find_package` зависимостей и `SevenZip` (`CMakeLists.txt` L1–L5, L37–L44, L103–L119, L310–L317, L610–L613; `cont/base/CMakeLists.txt` L7).
    - **Docker.** `build.sh` проверяет root, submodules и платформу; `_resolve_container_runtime.sh` выбирает `docker`/`podman`; UID/GID внутри контейнера регулируется `FORCE_UID_FLAGS`/`FORCE_NO_UID_FLAGS` (`docker-build-v2/build.sh` L1–L220; `_resolve_container_runtime.sh`).
    - **Запуск.** `DataDirLocater` ищет записываемый data-dir/write-dir; при отсутствии — фатальная ошибка (`DataDirLocater.cpp` L449–L490). `ArchiveScanner` требует `modinfo.lua`/`mapinfo.lua`, читает `name`/`modtype` и разрешает зависимости (`ArchiveScanner.cpp` L74–L87, L221–L247, L1533–L1630).
    - **Контент.** `CGame::Load` проверяет наличие таблиц `UnitDefs`, `FeatureDefs`, `WeaponDefs`, `ArmorDefs`, `MoveDefs`; базовый `unitdefs.lua` удаляет unitdef без модели (`UnitDef.cpp` L300–L460; `unitdefs.lua` L130–L170).
    - Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

??? info "Источники и проверка достоверности (методика)"
    - Диагностика основана на `CMakeLists.txt`, `rts/CMakeLists.txt`, `rts/builds/legacy/CMakeLists.txt`, `rts/System/FileSystem/DataDirLocater.cpp`, `rts/System/FileSystem/ArchiveScanner.cpp`, `rts/System/SpringApp.cpp`, `cont/base/springcontent/LuaGadgets/gadgets.lua`, `cont/base/springcontent/LuaHandler/handler.lua`, `docker-build-v2/`, `ENGINE_VERSION.md`.
    - Реальная сборка в среде подготовки документации не запускалась; сообщения могут немного отличаться от фактических (`VERIFIED_SOURCE` / `DOCUMENTED`).

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L1)
    - [`rts/CMakeLists.txt L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L38)
    - [`rts/builds/legacy/CMakeLists.txt L17`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt#L17)
    - [`rts/System/Sound/CMakeLists.txt L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt#L47)
    - [`cont/base/CMakeLists.txt L7`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/CMakeLists.txt#L7)
    - [`docker-build-v2/build.sh L84`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/build.sh#L84)
    - [`README.markdown L5`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L5)
    - [`doc/site/content/development/building-without-docker.md L21`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md#L21)
    - [`docker-build-v2/images/amd64-windows/build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images/amd64-windows/build.sh)
    - [`docker-build-v2/README.md L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/README.md#L15)
    - [`docker-build-v2/_resolve_container_runtime.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/_resolve_container_runtime.sh)
    - [`rts/System/FileSystem/DataDirLocater.cpp L449`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L449)
    - [`rts/System/FileSystem/ArchiveScanner.cpp L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L74)
    - [`rts/System/SpringApp.cpp L667`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L667)
    - [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua)
    - [`cont/base/springcontent/LuaHandler/handler.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua)
    - [`rts/Game/Game.cpp L573`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L573)
    - [`rts/Sim/Units/UnitDef.cpp L300`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L300)
    - [`cont/base/springcontent/gamedata/unitdefs.lua L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L130)
    - [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp)

## Связанные материалы

- [build-from-source.md](build-from-source.md) — сборка из исходников.
- [docker-build-v2.md](docker-build-v2.md) — контейнерная сборка.
- [../getting-started/first-steps.md](../getting-started/first-steps.md) — первые шаги и запуск.
- [../debugging/index.md](../debugging/index.md) — отладка и журналы.
