# Linux: Fedora

> **Важно:** в репозитории Recoil Engine на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` **нет официальной инструкции для Fedora**, нет Fedora-based Docker-образа и нет CI-сборки под Fedora. Точный список пакетов `dnf` не подтверждён исходниками/документацией движка (`UNVERIFIED`). Не используйте вымышленные списки пакетов как «официальные».

## Что подтверждено

### 1. Контейнерная сборка (рекомендуется)

`docker-build-v2` поддерживает **Podman** (доступен в репозиториях Linux) и Docker; скрипт сам определяет рантайм (`docker` приоритетнее, затем `podman`; можно задать `CONTAINER_RUNTIME=podman`). Официальный образ `amd64-linux` основан на Ubuntu 18.04 и содержит все зависимости, поэтому на Fedora не нужно подбирать пакеты:

```bash
sudo dnf install -y podman git     # установка контейнерного рантайма и git
git clone https://github.com/beyond-all-reason/RecoilEngine.git
cd RecoilEngine
git checkout 2026.11.11
git submodule update --init --recursive
CONTAINER_RUNTIME=podman docker-build-v2/build.sh linux
```

Первая команда ставит Podman и Git; остальные получают исходники закреплённой версии, инициализируют submodules и запускают воспроизводимую сборку в официальном образе. Результат — `build-amd64-linux/install/` (готовая портативная установка) и кэш в `.cache/ccache-amd64-linux/`. Для ARM64-хоста используйте `--arch arm64` и соответствующий образ `arm64-linux`. Подробнее см. [docker-build-v2.md](docker-build-v2.md).

Проверка результата:

```bash
./build-amd64-linux/install/spring --version
./build-amd64-linux/install/spring --game "RTS Starter 0.1.0" --map "<имя карты>"
```

Ожидаемо: строка `spring version ...` и запуск матча с вашей картой.

??? info "Источники и проверка достоверности (контейнерная сборка)"
    - `docker-build-v2/_resolve_container_runtime.sh` L1–L16; `docker-build-v2/images_versions.sh`; `docker-build-v2/README.md` L40–L80; `docker-build-v2/images/all-linux/Dockerfile`. Статус: `VERIFIED_SOURCE`.

### 2. Зависимости, которые требует CMake (для нативной попытки)

Если вы всё же собираете нативно, CMake будет искать следующие компоненты (названия — из `CMakeLists.txt`, `rts/CMakeLists.txt`, `rts/builds/...`, `rts/System/Sound/CMakeLists.txt`). Подбор пакетов Fedora для них — на вашей ответственности; проверяйте через `dnf provides 'cmake(SDL2)'`, `dnf provides 'pkgconfig(sdl2)'` и т. п.

| Требование CMake | Мин. версия | Где проверяется |
|---|---|---|
| CMake | ≥ 3.27 | `CMakeLists.txt` L1 |
| Компилятор C++23 (GCC/Clang) | C++23; CMake проверяет GCC ≥ 7.0, CI использует GCC 13 | `CMakeLists.txt` L1–L5, L37–L44 |
| Git | — (если есть `.git`) | `CMakeLists.txt` L612 |
| Threads | — | `CMakeLists.txt` L20 |
| SDL2 | — | `CMakeLists.txt` L310, `rts/builds/legacy/CMakeLists.txt` L17 |
| DevIL | ≥ 1.8.0 | `CMakeLists.txt` L312, `rts/CMakeLists.txt` L38 |
| OpenGL | ≥ 3.0 | `rts/builds/legacy/CMakeLists.txt` L26, `rts/builds/headless/CMakeLists.txt` L16 |
| Fontconfig | ≥ 2.11 | `rts/builds/legacy/CMakeLists.txt` L30 |
| Freetype | ≥ 2.8.1 | `rts/builds/legacy/CMakeLists.txt` L41, `rts/lib/CMakeLists.txt` L208 |
| EXPAT | ≥ 2.2.5 | `rts/builds/legacy/CMakeLists.txt` L35 |
| X11 (Xcursor) | — | `rts/builds/legacy/CMakeLists.txt` L45–L48 |
| ZLIB | ≥ 1.2.7 | `rts/CMakeLists.txt` L86 |
| Libunwind | ≥ 1.4.0 | `rts/CMakeLists.txt` L110 |
| OpenAL | ≥ 1.18.2 | `rts/System/Sound/CMakeLists.txt` L47 (если звук включён) |
| Ogg/Vorbis | ≥ 1.3.4 | `rts/System/Sound/CMakeLists.txt` L48 |
| 7-Zip CLI | — | `cont/base/CMakeLists.txt` L7 |
| Ninja/ccache (желательно) | — | `doc/site/content/development/building-without-docker.md` L112–L140 |

Также нужны звуковой бэкенд OpenAL (например, PulseAudio/PipeWire-совместимый) и X11-заголовки для основного бинарника. В CMake есть опция `NO_SOUND=ON`, позволяющая собрать без звуковой подсистемы (но `spring-headless`/`spring-dedicated` и так используют заглушки/без звука; см. `rts/System/Sound/CMakeLists.txt` L1–L40).

??? info "Источники и проверка достоверности (требования)"
    - Перечисленные строки CMake и `.gitmodules`; `docker-build-v2/images/all-linux/Dockerfile` (фактический список пакетов официального образа — Ubuntu). Статус: `VERIFIED_SOURCE`; имена пакетов Fedora — `UNVERIFIED`.

### 3. Нативная попытка: общая последовательность

После установки соответствующих `-devel`/`pkgconfig`-пакетов Fedora и инициализации submodules:

```bash
cmake --fresh -S . -B build -G Ninja \
  -DCMAKE_BUILD_TYPE=RELWITHDEBINFO \
  -DCMAKE_C_COMPILER_LAUNCHER=ccache \
  -DCMAKE_CXX_COMPILER_LAUNCHER=ccache \
  -DCMAKE_INSTALL_PREFIX="$PWD/install"
cmake --build build
cmake --install build
```

Эта последовательность — стандартная CMake-сборка из `building-without-docker.md`; **на Fedora она не проверялась** и может потребовать правок (например, пути к библиотекам/fontconfig/freetype, наличие OpenGL/X11 dev-пакетов, версии GCC/Clang). Не считайте её гарантированно рабочей (`UNVERIFIED`).

## Типичные блокеры на Fedora

| Симптом | Вероятная причина | Решение |
|---|---|---|
| CMake не находит `SDL2`, `DevIL`, `Freetype`, `Fontconfig`, `OpenAL`, `OggVorbis`, `Libunwind`, `X11` | Не установлены `-devel`-пакеты или pkg-config-файлы | Установите соответствующие пакеты по `dnf provides 'pkgconfig(...)'` (имена проверить) |
| Нет C++23 / ошибки компилятора | Старый GCC | Установите современный GCC/Clang (в CI используется GCC 13) |
| Ошибки `-march`/FPU/синхронизации | Нестандартные `CXX_FLAGS` или несовместимый CPU | Не задавайте произвольные `CMAKE_CXX_FLAGS`; см. предупреждение `CMakeLists.txt` L48–L54 |
| Проблемы со статическими библиотеками | `PREFER_STATIC_LIBS=TRUE` без `spring-static-libs` | Оставьте значение по умолчанию `FALSE` или используйте Docker-образ |
| Нет `7z` | Не установлен `p7zip`/`7zip` | Установите CLI `7z`, иначе basecontent-архивы не соберутся |
| Docker/Podman не запускается | rootless/права | Настройте Podman/Docker; `build.sh` не должен запускаться от root |

??? info "Источники и проверка достоверности (блокеры)"
    - `CMakeLists.txt` L48–L54, L310–L317; `rts/CMakeLists.txt` L38, L86, L110; `rts/builds/legacy/CMakeLists.txt` L17–L48; `rts/System/Sound/CMakeLists.txt` L47–L50; `cont/base/CMakeLists.txt` L7; `docker-build-v2/build.sh` L1–L20. Статус: `VERIFIED_SOURCE` / `UNVERIFIED` (поведение на Fedora).

## Итог

| Вариант | Статус |
|---|---|
| Подбор пакетов `dnf` | `UNVERIFIED` (официального списка нет) |
| Нативная сборка по общей CMake-инструкции | `UNVERIFIED` на Fedora |
| Сборка через `docker-build-v2/build.sh linux` с Podman/Docker | `VERIFIED_SOURCE` (поддерживаемый скриптом путь) |

## Технические подробности

??? note "Внутреннее устройство движка (C++): требования и контейнерный путь"
    - CMake проверяет CMake ≥ 3.27, GCC ≥ 7 и 64-битную архитектуру x86-64/ARM64; официальным тулчейном CI является GCC 13 (`CMakeLists.txt` L1–L5, L37–L44, L103–L119; `docker-build-v2/images/all-linux/Dockerfile`).
    - `_resolve_container_runtime.sh` выбирает `docker` или `podman` и поддерживает `CONTAINER_RUNTIME`; `build.sh` отказывается работать от root и проверяет синхронизацию submodules (`docker-build-v2/_resolve_container_runtime.sh` L1–L20; `docker-build-v2/build.sh` L1–L95).
    - Статус: `VERIFIED_SOURCE`.

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`docker-build-v2/build.sh L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/build.sh#L1)
    - [`docker-build-v2/_resolve_container_runtime.sh L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/_resolve_container_runtime.sh#L1)
    - [`docker-build-v2/images_versions.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images_versions.sh)
    - [`docker-build-v2/README.md L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/README.md#L40)
    - [`CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L1)
    - [`rts/CMakeLists.txt L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L38)
    - [`rts/System/Sound/CMakeLists.txt L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt#L47)
    - [`rts/builds/legacy/CMakeLists.txt L17`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt#L17)
    - [`rts/builds/headless/CMakeLists.txt L16`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/CMakeLists.txt#L16)
    - [`rts/lib/CMakeLists.txt L208`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L208)
    - [`cont/base/CMakeLists.txt L7`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/CMakeLists.txt#L7)
    - [`doc/site/content/development/building-without-docker.md L112`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md#L112)
    - [`.gitmodules`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.gitmodules)

## Связанные материалы

- [linux-other.md](linux-other.md) — Arch Linux и другие дистрибутивы.
- [docker-build-v2.md](docker-build-v2.md) — контейнерная сборка.
- [build-from-source.md](build-from-source.md) — общие требования и опции CMake.
- [troubleshooting-build.md](troubleshooting-build.md) — ошибки сборки и запуска.
