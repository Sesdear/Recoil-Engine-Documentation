# Сборка через Docker build v2

`docker-build-v2/` — официальная воспроизводимая система сборки Recoil: контейнерные образы содержат тулчейн, зависимости и кэш ccache, а скрипты выполняют CMake-конфигурацию, компиляцию, установку и упаковку. Этот путь используется в CI для релизов (`engine-build.yml`, `release-build.yml`) и подходит, если нужно получить предсказуемую сборку без ручной установки зависимостей.

## Требования

- **Linux-хост** (или Windows с WSL2) с установленным контейнерным рантаймом: **Docker Engine**, **Docker Desktop** или **Podman**. Скрипт `_resolve_container_runtime.sh` выбирает `docker`, если он есть (кроме podman-docker), иначе `podman`; можно переопределить переменной `CONTAINER_RUNTIME=podman` (или `docker`).
- **Git** с инициализированными submodules (`git submodule update --init --recursive`). Иначе `build.sh` предупредит и остановится.
- Пользователь не должен запускать скрипт от `root` (проверка в `build.sh`); при работе с rootful Docker нужно быть в группе `docker` (см. post-install steps Docker).
- Сеть для первого скачивания образа с GHCR (`ghcr.io/beyond-all-reason/recoil-build-<platform>@sha256:...`).
- Для Windows: **WSL2** (рекомендуется) или Git Bash/Cygwin + Docker Desktop; исходники лучше держать внутри WSL-ФС (нативный доступ к Windows-диску даёт большой оверхед).

??? note "Внутреннее устройство движка (C++): выбор рантайма и проверки build.sh"
    - `docker-build-v2/README.md` L9–L52; `docker-build-v2/_resolve_container_runtime.sh` L1–L20; `docker-build-v2/build.sh` L1–L95.
    - `build.sh` проверяет, что скрипт запущен не от root; проверяет синхронизацию submodules (`git submodule status --recursive`) и при расхождении останавливается (обход — только осознанный файл `.i-understand-git-submodules.txt`).
    - Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## Поддерживаемые образы и платформы

| Платформа (`--arch` + ОС) | Образ | База/тулчейн | Назначение |
|---|---|---|---|
| `amd64-linux` | `recoil-build-amd64-linux` | Ubuntu 18.04 + `gcc-13`/`g++-13` (PPA), CMake 3.27 через pip, статические библиотеки из `spring-static-libs` (ветка `18.04`), `PREFER_STATIC_LIBS=TRUE`, `ccache` | Linux x86-64 |
| `arm64-linux` | `recoil-build-arm64-linux` | тот же `all-linux/Dockerfile` + `arm64-linux/build.sh`, `--platform=linux/arm64` | Linux ARM64 |
| `amd64-windows` | `recoil-build-amd64-windows` | Ubuntu 24.04 + `g++-mingw-w64-x86-64-posix`, `mingwlibs64`, `cmake` 3.27 через pipx, `p7zip-full` | Кросс-сборка Windows x86-64 |

Версии/дайджесты образов зафиксированы в `docker-build-v2/images_versions.sh` (sha256 для `amd64-linux`, `arm64-linux`, `amd64-windows`). `build.sh` использует образ по умолчанию из этого файла либо `CONTAINER_IMAGE`, если задана.

??? info "Источники и проверка достоверности (образы)"
    - `docker-build-v2/images_versions.sh` L1–L8; `docker-build-v2/images/all-linux/Dockerfile` L1–L48; `docker-build-v2/images/amd64-windows/Dockerfile` L1–L28; `docker-build-v2/images/amd64-linux/build.sh`, `arm64-linux/build.sh`, `amd64-windows/build.sh`; `docker-build-v2/build.sh` (выбор `IMAGE`, проверка `PLATFORM`). Статус: `VERIFIED_SOURCE`.

## Использование `build.sh`

```text
Usage: docker-build-v2/build.sh [-h|--help] [--configure|--compile] \
       [-j|--jobs {number_of_jobs}] [--arch {arm64|amd64}] {windows|linux} [cmake_flag...]
```

| Опция | Смысл |
|---|---|
| `--configure` | Только конфигурация CMake (без компиляции). |
| `--compile` | Только компиляция (без конфигурации); аргументы передаются в фазу сборки (например, цели/опции `cmake --build`). |
| `-j`, `--jobs N` | Число параллельных процессов (`CMAKE_BUILD_PARALLEL_LEVEL`). |
| `--arch {arm64|amd64}` | Архитектура (по умолчанию определяется по `uname -m`: `x86_64` → amd64, `aarch64` → arm64). |
| `windows` / `linux` | Целевая ОС (обязательный позиционный аргумент). |
| `[cmake_flag...]` | Дополнительные аргументы CMake (например, `-DBUILD_spring-headless=OFF`); при `--compile` передаются в `cmake --build`. |
| `-h`, `--help` | Справка. |

Пример из документации:

```bash
docker-build-v2/build.sh windows
```

Шаги: выбрать/скачать образ → запустить контейнер с монтированием исходников (`/build/src`, read-only), кэша ccache (`/build/cache`) и каталога сборки (`/build/out`) → внутри контейнера выполнить `docker-build-v2/scripts/configure.sh` (если CONFIGURE) и `compile.sh` (если COMPILE). Для Windows дополнительно вызывается `split-debug-info.sh`.

Результаты в корне репозитория (из README):

- `.cache/ccache-<platform>/` — кэш ccache;
- `build-<platform>/` — объектные файлы/CMake-сборка;
- `build-<platform>/install/` — **готовая установка** (внимание: не сам `build-<platform>`; см. CAUTION в README).

Проверка после сборки (для Linux):

```bash
./build-amd64-linux/install/spring --version
./build-amd64-linux/install/spring-headless --version
```

Ожидаемый результат — строки версии Recoil (`spring version ...`, `spring-headless version ... (Headless)`).

??? info "Источники и проверка достоверности (build.sh)"
    - `docker-build-v2/build.sh` L8–L80, L100–L220; `docker-build-v2/README.md` L53–L96. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

### Настройка сборки

```bash
# Linux release с Tracy и без headless
docker-build-v2/build.sh linux -DBUILD_spring-headless=OFF -DTRACY_ENABLE=ON

# Посмотреть все CMake-опции
docker-build-v2/build.sh --configure linux -LH

# Собрать цель tests с подробным выводом (без конфигурации)
docker-build-v2/build.sh --compile linux -t tests --verbose

# Свой образ
CONTAINER_IMAGE=recoil-build-amd64-windows docker-build-v2/build.sh windows

# Явный рантайм
CONTAINER_RUNTIME=podman docker-build-v2/build.sh linux
```

`scripts/configure.sh` по умолчанию задаёт:

```bash
cmake --fresh -S /build/src -B /build/out \
  -DCMAKE_INSTALL_PREFIX:PATH=/build/out/install \
  -DAI_EXCLUDE_REGEX="^CppTestAI$" \
  -DUSERDOCS_PLAIN=ON \
  -DCMAKE_BUILD_TYPE=RELWITHDEBINFO \
  -DCMAKE_CXX_FLAGS_RELWITHDEBINFO="-O3 -g -DNDEBUG" \
  -DCMAKE_C_FLAGS_RELWITHDEBINFO="-O3 -g -DNDEBUG" \
  -G Ninja "$@"
```

`scripts/compile.sh` выполняет `cmake --build /build/out`, а при запуске без аргументов — `cmake --install /build/out` и удаляет `lib/ include/ share/` из install (чтобы уменьшить размер; при передаче аргументов установка пропускается). `scripts/package.sh` формирует `recoil_<describe>_<platform>.7z` (+ `-dbgsym.tar.zst`) и `files.md5.gz`.

??? note "Внутреннее устройство движка (C++): configure.sh, compile.sh и package.sh"
    - `docker-build-v2/scripts/configure.sh` L1–L11; `docker-build-v2/scripts/compile.sh` L1–L24; `docker-build-v2/scripts/package.sh` L1–L28; `docker-build-v2/README.md` L97–L140.
    - `configure.sh` запускает CMake с `-G Ninja` и переданными флагами; `compile.sh` без аргументов также устанавливает и чистит `lib/ include/ share/`; `package.sh` упаковывает установку и генерирует контрольные суммы.
    - Статус: `VERIFIED_SOURCE`.

## Как устроены образы

1. `docker-build-v2/images/amd64-linux/build.sh` (и `arm64-linux`, `amd64-windows`) собирает локальный образ с тегом `recoil-build-<platform>` и платформой `linux/amd64`/`linux/arm64`.
2. CI-workflow `docker-images-build.yml` собирает образы, тестирует сборку через `engine-build.yml`, пушит в GHCR и обновляет digest в `docker-build-v2/images_versions.sh`.
3. `build.sh` выбирает образ по digest из `images_versions.sh`, монтирует `/etc/passwd` и `/etc/group` (эвристика UID/GID для rootful Docker; можно переопределить `FORCE_UID_FLAGS`/`FORCE_NO_UID_FLAGS`), пробрасывает `CONFIGURE`, `COMPILE`, `CMAKE_BUILD_PARALLEL_LEVEL`, а также поддерживает дополнительные аргументы через `CONTAINER_RUNTIME_EXTRA_ARGS`.

??? note "Внутреннее устройство движка (C++): сборка образов"
    - `docker-build-v2/images/amd64-linux/build.sh`; `arm64-linux/build.sh`; `amd64-windows/build.sh`; `.github/workflows/docker-images-build.yml`; `docker-build-v2/build.sh` L95–L185. Статус: `VERIFIED_SOURCE`.

## Артефакты и релизные сборки

- CI `engine-build.yml` собирает три платформы на self-hosted раннерах и загружает артефакты; `release-build.yml` собирает обычную и Tracy-сборки и создаёт draft GitHub Release с файлами из `artifacts/`.
- В релизе `2026.11.11` опубликованы `recoil_2026.11.11_<platform>.7z`, `...-tracy.7z`, `...-dbgsym.tar.zst` для `amd64-linux`, `arm64-linux`, `amd64-windows` (см. [prebuilt.md](prebuilt.md)).
- Внимание: `build.sh` сам по себе выполняет configure/compile (и install внутри `compile.sh`), но **не** вызывает `package.sh`; упаковка релиза выполняется отдельным шагом/скриптом.

??? info "Источники и проверка достоверности (артефакты)"
    - `.github/workflows/engine-build.yml`; `.github/workflows/release-build.yml`; `docker-build-v2/scripts/package.sh`; `docker-build-v2/build.sh` (вызовы `configure.sh`/`compile.sh`, не `package.sh`). Статус: `VERIFIED_SOURCE`.

## Отладка и типичные ошибки

| Проблема | Причина/решение |
|---|---|
| `You are trying to run build.sh as root` | Запустите от обычного пользователя; проверьте группу `docker`/права Podman. Для осознанного обхода есть `SKIP_ROOT_CHECK` (не рекомендуется). |
| `unsynced git submodules` / `WARNING: You have unsynced git submodules!` | `git submodule update --init --recursive`; файл `.i-understand-git-submodules.txt` только осознанно. |
| `Error: Inside the container, the user ... does not match owner` | Эвристика UID/GID не сработала; задайте `FORCE_UID_FLAGS=1` или `FORCE_NO_UID_FLAGS=1` (см. вывод). |
| `Target platform ... is not supported` | Допустимы только `amd64-windows`, `amd64-linux`, `arm64-linux`. |
| `Neither docker nor podman is installed` | Установите Docker/Podman или задайте `CONTAINER_RUNTIME`. |
| Ошибка `docker ... not a TTY`/интерактив | В CI/агентах stdin может быть не TTY; `build.sh` уже добавляет `-t` только при TTY. |
| Нет образа/не скачивается | Проверьте сеть/GHCR; можно собрать локально `docker-build-v2/images/<platform>/build.sh` и задать `CONTAINER_IMAGE`. |
| Долгая сборка на Windows | Работа с файлами вне WSL; держите исходники внутри файловой системы WSL2. |
| Сборка падает на Windows-образе | Нет mingwlibs/несовпадение toolchain; пересоберите образ `docker-build-v2/images/amd64-windows/build.sh`, проверьте `MINGWLIBS`. |

??? info "Источники и проверка достоверности (отладка)"
    - `docker-build-v2/build.sh` L1–L60, L120–L220; `docker-build-v2/README.md` L15–L40, L117–L140; `docker-build-v2/_resolve_container_runtime.sh`. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`docker-build-v2/README.md L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/README.md#L1)
    - [`.github/workflows/engine-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml)
    - [`.github/workflows/release-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/release-build.yml)
    - [`docker-build-v2/build.sh L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/build.sh#L1)
    - [`docker-build-v2/_resolve_container_runtime.sh L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/_resolve_container_runtime.sh#L1)
    - [`docker-build-v2/images_versions.sh L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images_versions.sh#L1)
    - [`docker-build-v2/images/amd64-linux/build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images/amd64-linux/build.sh)
    - [`docker-build-v2/images/arm64-linux/build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images/arm64-linux/build.sh)
    - [`docker-build-v2/images/amd64-windows/build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images/amd64-windows/build.sh)
    - [`.github/workflows/docker-images-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/docker-images-build.yml)

## Связанные материалы

- [build-from-source.md](build-from-source.md) — нативная сборка и CMake-опции.
- [troubleshooting-build.md](troubleshooting-build.md) — общие ошибки CMake/сборки/запуска.
- [windows.md](windows.md) — особенности Windows-кросс-сборки.
- [prebuilt.md](prebuilt.md) — готовые релизные архивы.
