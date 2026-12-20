# macOS

**Официальный статус: macOS не поддерживается** (`UNSUPPORTED`) для Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).

## Подтверждение

- В матрице CI `.github/workflows/engine-build.yml` только `amd64-linux`, `arm64-linux`, `amd64-windows`; macOS-раннеров нет.
- В GitHub Release `2026.11.11` нет macOS-ассетов (только linux amd64/arm64 и windows amd64).
- В `doc/site/content/development/building-without-docker.md` описана сборка только на Linux (при необходимости — через WSL/distrobox); инструкции для macOS нет.
- `CMakeLists.txt` содержит условные ветки `if(APPLE)`/`MACOSX_BUNDLE` и поиск `CoreFoundation`, а в исходниках есть `#ifdef __APPLE__` (например, в `DataDirLocater.cpp`, `CrashHandler`, build-файлах). Это остаточная или экспериментальная кодовая поддержка, но она не покрыта CI и релизами.

??? info "Источники и проверка достоверности"
    - `.github/workflows/engine-build.yml` (матрица); `.github/workflows/release-build.yml`; GitHub API релиза `2026.11.11`; `CMakeLists.txt` L89–L98, L325–L329; `rts/builds/dedicated/CMakeLists.txt` (ветка `APPLE`); `rts/System/FileSystem/DataDirLocater.cpp` (ветка `__APPLE__`); `doc/site/content/development/building-without-docker.md` L10–L14. Статус: `VERIFIED_SOURCE` / `UNSUPPORTED`.

## Что это значит на практике

| Сценарий | Возможность |
|---|---|
| Запуск готового `spring` на macOS | Нет официальных сборок — `UNSUPPORTED` |
| Сборка из исходников по официальной инструкции | Официальной инструкции нет — `UNVERIFIED` |
| Теоретическая экспериментальная сборка | В коде остались `APPLE`-ветки (`MACOSX_BUNDLE`, `CoreFoundation`, платформенные файлы), но результат не гарантирован, не тестируется и может потребовать правок CMake/зависимостей (`UNVERIFIED`) |
| Сервер/headless-симуляция | `spring-headless`/`spring-dedicated` собираются из тех же исходников, но официальной macOS-сборки нет; надёжный вариант — Linux-контейнер/VM |

## Рекомендации

- Если нужен Recoil на macOS, используйте **Linux-виртуальную машину или контейнер** (Docker Desktop/Colima/UTM) и официальный образ `docker-build-v2` для сборки Linux-бинарника; запуск GUI-бинарника Linux потребует X11/Wayland-прослойки (не входит в официальную поддержку).
- Для разработки контента (Lua/defs) можно использовать macOS как редактор, а запускать движок в Linux-контейнере/на отдельной машине.
- Не сообщайте о поддержке macOS в проектной документации вашей игры без собственной проверенной сборки; официально её нет.

## Что было бы нужно для экспериментальной сборки (не инструкция)

Если вы готовы исследовать самостоятельно (`UNVERIFIED`):

1. Установить CMake ≥ 3.27, C++23-компилятор (AppleClang), зависимости (SDL2, DevIL, OpenAL, Ogg/Vorbis, Freetype, Fontconfig, ZLIB и т. д.) через Homebrew/исходники.
2. Проверить `find_package`-модули из `rts/build/cmake`, `rts/CMakeLists.txt`, `rts/builds/legacy/CMakeLists.txt` (в них есть `APPLE`-ветки для `Foundation`/`CoreFoundation`).
3. Учесть, что `CMAKE_SYSTEM_PROCESSOR` должен быть `arm64` или `x86_64`, а `MACOSX_BUNDLE` по умолчанию `TRUE` (`CMakeLists.txt` L89–L98).
4. Ожидать отсутствие тестирования/поддержки со стороны проекта.

## Технические подробности

??? note "Внутреннее устройство движка (C++): остаточные APPLE-ветки"
    - В `CMakeLists.txt` присутствуют проверки `APPLE`/`MACOSX_BUNDLE`, поиск `CoreFoundation` (L89–L98, L325–L329); `rts/builds/dedicated/CMakeLists.txt` и `rts/builds/legacy/CMakeLists.txt` содержат платформенные ветки; в `rts/System/FileSystem/DataDirLocater.cpp` есть `#ifdef __APPLE__`.
    - Эти ветки не входят в CI-матрицу `.github/workflows/engine-build.yml` и не публикуются в релизах; результат сборки не проверялся.
    - Статус: `VERIFIED_SOURCE` (код) / `UNVERIFIED` (результат сборки) / `UNSUPPORTED` (официальная поддержка).

??? info "Источники и проверка достоверности (детали)"
    - `CMakeLists.txt` L89–L98, L103–L119, L310–L317; `rts/builds/legacy/CMakeLists.txt` L44–L52; `rts/build/cmake/` (поиск пакетов); `rts/builds/headless/CMakeLists.txt`; `rts/builds/dedicated/CMakeLists.txt`. Статус: `VERIFIED_SOURCE` (код); `UNVERIFIED` (результат сборки).

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`.github/workflows/engine-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml)
    - [`doc/site/content/development/building-without-docker.md L10`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md#L10)
    - [`CMakeLists.txt L89`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L89)
    - [`.github/workflows/release-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/release-build.yml)
    - [`rts/builds/dedicated/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/CMakeLists.txt)
    - [`rts/System/FileSystem/DataDirLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp)
    - [`rts/builds/headless/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/CMakeLists.txt)
    - [`rts/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt)
    - [`rts/builds/legacy/CMakeLists.txt L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt#L44)

## Связанные материалы

- [../introduction/platforms.md](../introduction/platforms.md) — поддерживаемые платформы.
- [build-from-source.md](build-from-source.md) — общая сборка из исходников.
- [windows.md](windows.md) — Windows-сборка.
- [docker-build-v2.md](docker-build-v2.md) — контейнерная сборка Linux-бинарника.
