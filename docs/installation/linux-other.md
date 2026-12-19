# Linux: другие дистрибутивы (Arch и др.)

В репозитории движка есть официальная инструкция для **Arch Linux** (`doc/site/content/development/building-without-docker.md`) и общая инструкция для Debian-based систем. Для остальных дистрибутивов (кроме Ubuntu/Debian и Arch) готового списка пакетов в репозитории нет — используйте [docker-build-v2.md](docker-build-v2.md) либо сопоставляйте зависимости CMake с пакетами вашего дистрибутива.

## 1. Arch Linux (официальная инструкция)

Установите инструменты и компиляторы:

```bash
sudo pacman -S base-devel cmake ccache git openssh ninja mold socat clang python-pip
sudo pip install compdb
```

В исходной инструкции используется `sudo pip install compdb`; современные системы могут требовать `pipx`/venv. Это примечание о среде, а не требование движка.

Установите зависимости движка:

```bash
sudo pacman -S curl sdl2 devil p7zip openal libogg libvorbis libunwind freetype2 glew \
  minizip fontconfig jsoncpp
```

Для рабочего звукового бэкенда OpenAL:

```bash
sudo pacman -S libpulse
```

Получите исходники закреплённой версии и инициализируйте submodules:

```bash
git clone https://github.com/beyond-all-reason/RecoilEngine.git --recursive
cd RecoilEngine
git checkout 2026.11.11
git submodule update --init --recursive
```

Далее используйте CMake-команды из [linux-debian-ubuntu.md](linux-debian-ubuntu.md#3-конфигурация-и-сборка) (они не зависят от дистрибутива, кроме имён пакетов/toolchain). Пример минимальной нативной сборки:

```bash
cmake --fresh -S . -B build -G Ninja \
  -DCMAKE_BUILD_TYPE=RELWITHDEBINFO \
  -DCMAKE_C_COMPILER_LAUNCHER=ccache \
  -DCMAKE_CXX_COMPILER_LAUNCHER=ccache \
  -DCMAKE_INSTALL_PREFIX="$PWD/install"
cmake --build build
cmake --install build
```

Первая команда настраивает проект, вторая компилирует, третья устанавливает портативную сборку в `install/` (`INSTALL_PORTABLE=ON` по умолчанию). Проверьте результат:

```bash
./install/spring --version
```

Ожидаемо: строка `spring version ...`.

??? info "Источники и проверка достоверности (Arch)"
    - `doc/site/content/development/building-without-docker.md` L41–L68, L112–L176; `CMakeLists.txt` L1–L5, L310–L317. Статус: `DOCUMENTED` / `VERIFIED_SOURCE`.

## 2. Общий список зависимостей из CMake (для любого дистрибутива)

Если вашего дистрибутива нет в официальной инструкции, ориентируйтесь на то, что ищет CMake (имена пакетов/библиотек):

| Компонент | Где требуется | CMake / библиотека | Источник |
|---|---|---|---|
| CMake ≥ 3.27, C++23, Git | везде | `cmake_minimum_required`, `CMAKE_CXX_STANDARD 23`, `find_package(Git)` при `.git` | `CMakeLists.txt` L1–L5, L612 |
| Threads | везде | `find_package(Threads REQUIRED)` | `CMakeLists.txt` L20 |
| SDL2 | legacy, headless stubs, sound, unitsync | `find_package(SDL2 MODULE)` | `CMakeLists.txt` L310; `rts/builds/legacy/CMakeLists.txt` L17 |
| DevIL ≥ 1.8.0 | везде | `find_package_static(DevIL 1.8.0 REQUIRED)` | `CMakeLists.txt` L312; `rts/CMakeLists.txt` L38 |
| OpenGL 3.0 | legacy/headless | `find_package_static(OpenGL 3.0 REQUIRED)` / `find_package(OpenGL 3.0 REQUIRED)` | `rts/builds/legacy/CMakeLists.txt` L26; `rts/builds/headless/CMakeLists.txt` L16 |
| Fontconfig ≥ 2.11 | legacy | `find_package_static(Fontconfig 2.11 REQUIRED)` | `rts/builds/legacy/CMakeLists.txt` L30 |
| Freetype ≥ 2.8.1 | legacy и RmlUi/lib | `find_package_static(Freetype 2.8.1 REQUIRED)` | `rts/builds/legacy/CMakeLists.txt` L41; `rts/lib/CMakeLists.txt` L208 |
| EXPAT ≥ 2.2.5 | legacy на Linux | `find_package_static(EXPAT 2.2.5 REQUIRED)` | `rts/builds/legacy/CMakeLists.txt` L35 |
| X11/Xcursor | legacy на Unix | `find_package(X11 REQUIRED)` | `rts/builds/legacy/CMakeLists.txt` L45–L48 |
| ZLIB ≥ 1.2.7 | везде | `find_package_static(ZLIB 1.2.7 REQUIRED)` | `rts/CMakeLists.txt` L86 |
| Libunwind ≥ 1.4.0 | Unix кроме OpenBSD | `find_package_static(Libunwind 1.4.0 REQUIRED)` | `rts/CMakeLists.txt` L110 |
| OpenAL ≥ 1.18.2 | звук (если не `NO_SOUND`) | `find_package_static(OpenAL 1.18.2 REQUIRED)` | `rts/System/Sound/CMakeLists.txt` L47 |
| Ogg/Vorbis ≥ 1.3.4 | звук | `find_package_static(OggVorbis 1.3.4 REQUIRED)` | `rts/System/Sound/CMakeLists.txt` L48 |
| 7-Zip | сборка basecontent | `find_package(SevenZip REQUIRED)` | `cont/base/CMakeLists.txt` L7 |

Дополнительно CMake использует встроенные/подключаемые submodules (`fmt`, `RmlUi`, `lunasvg`, `assimp`, `simdjson`, `fastgltf`, `tracy`, `gflags`, `entt`, `cereal`, `nowide`, `mimalloc`, `monocypher`, `streflop`, `luasocket`, `minizip` и др.). Для них нужны только submodules (никаких системных пакетов, если не включены опции вроде `PREFER_STATIC_LIBS` или системный `USE_*`).

??? note "Внутреннее устройство движка (C++): поиск зависимостей"
    - Перечисленные CMake-файлы и `.gitmodules` на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`; `find_package_static` определён в `rts/build/cmake/PreferStaticLibs.cmake` и требует статические `.a`/`.pc` при `PREFER_STATIC_LIBS=TRUE`.
    - Статус: `VERIFIED_SOURCE`.

## 3. Другие дистрибутивы (Fedora, openSUSE, Alpine и т. п.)

- Официальных пошаговых инструкций и Docker-образов для этих дистрибутивов в репозитории **нет** (`UNVERIFIED`).
- Рекомендуемый воспроизводимый путь — контейнерная сборка: `docker-build-v2/build.sh linux` поддерживает Podman и Docker на любом Linux-хосте (см. [docker-build-v2.md](docker-build-v2.md)).
- Для Fedora см. отдельную страницу [linux-fedora.md](linux-fedora.md).
- Если собираете нативно: установите перечисленные выше библиотеки через пакетный менеджер дистрибутива (имена пакетов проверяйте через `pacman -Fy`/`dnf provides`/`zypper se`/`apk search`), затем выполните CMake-команды. `PREFER_STATIC_LIBS=TRUE` имеет смысл только если у вас есть статические версии библиотек (как в `spring-static-libs`); по умолчанию опция выключена.
- Для звука на Linux может понадобиться звуковой бэкенд OpenAL (в Arch официально указан `libpulse`; в других дистрибутивах проверьте доступность PulseAudio/PipeWire-совместимого ALSA/Pulse бэкенда).

??? info "Источники и проверка достоверности (другие дистрибутивы)"
    - `docker-build-v2/README.md` L40–L52; `.gitmodules`; `doc/site/content/development/building-without-docker.md` L58. Статус: `DOCUMENTED` / `UNVERIFIED` (для не-Arch/Debian дистрибутивов).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| CMake не находит зависимость (`SDL2`, `DevIL`, `Fontconfig`, ...) | Не установлен пакет с заголовками/pkg-config | Найдите пакет через пакетный менеджер (`pacman -Fy`, `dnf provides 'pkgconfig(...)'`) и установите его |
| CMake находит библиотеки, но не компонует | Включён `PREFER_STATIC_LIBS=TRUE`, а статических библиотек нет | Оставьте `PREFER_STATIC_LIBS=FALSE` или используйте контейнерный образ |
| `CMake 3.27 or higher is required` | Старый CMake | Обновите CMake до ≥ 3.27 |
| Нет C++23 | Старый GCC/Clang | Установите современный компилятор |
| Нет `7z` при сборке basecontent | Не установлен `p7zip`/`7zip` | Установите CLI `7z` |
| Нет звука в собранном движке | Нет звукового бэкенда OpenAL (например, `libpulse`) | Установите бэкенд или соберите с `NO_SOUND=ON`, если звук не нужен |

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`doc/site/content/development/building-without-docker.md L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md#L41)
    - [`CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L1)
    - [`rts/builds/legacy/CMakeLists.txt L17`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt#L17)
    - [`rts/CMakeLists.txt L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L38)
    - [`rts/builds/headless/CMakeLists.txt L16`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/CMakeLists.txt#L16)
    - [`rts/lib/CMakeLists.txt L208`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L208)
    - [`rts/System/Sound/CMakeLists.txt L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt#L47)
    - [`cont/base/CMakeLists.txt L7`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/CMakeLists.txt#L7)
    - [`.gitmodules`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.gitmodules)
    - [`docker-build-v2/build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/build.sh)
    - [`docker-build-v2/README.md L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/README.md#L40)

## Связанные материалы

- [build-from-source.md](build-from-source.md) — общие требования и CMake-опции.
- [linux-debian-ubuntu.md](linux-debian-ubuntu.md) — пакеты Debian/Ubuntu и команды сборки.
- [linux-fedora.md](linux-fedora.md) — Fedora.
- [docker-build-v2.md](docker-build-v2.md) — контейнерная сборка.
- [troubleshooting-build.md](troubleshooting-build.md) — ошибки сборки и запуска.
