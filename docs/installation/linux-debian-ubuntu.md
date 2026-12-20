# Linux: Debian и Ubuntu

Нативная сборка Recoil на Debian-подобных системах описана в `doc/site/content/development/building-without-docker.md` (проверялась авторами на Debian-based системе и Arch). Ниже — точные команды и пакеты из этой документации, а также отдельно состав официального Docker-образа `amd64-linux` (Ubuntu 18.04 + GCC 13 + статические библиотеки).

## Пакеты из официальной документации

Установите компиляторы, утилиты и инструменты разработки:

```bash
sudo apt-get install -y cmake g++ ccache ninja-build clang mold git clangd socat \
  pipx g++-mingw-w64-x86-64-posix
pipx install compdb
```

`g++-mingw-w64-x86-64-posix` нужен только для кросс-сборки Windows; `pipx`/`compdb` — для генерации `compile_commands.json` с заголовками (см. [ide-vscode-luals.md](ide-vscode-luals.md)).

Установите зависимости движка:

```bash
sudo apt-get install -y libsdl2-dev libdevil-dev libcurl4-openssl-dev \
  p7zip-full libopenal-dev libogg-dev libvorbis-dev libunwind-dev libfreetype-dev \
  libglew-dev libminizip-dev libfontconfig-dev
```

Также понадобятся OpenGL/X11-заголовки и библиотеки (CMake ищет `OpenGL 3.0`, `X11`/`Xcursor`); в списке они не выделены отдельной строкой, но `libsdl2-dev`/`libglew-dev` тянут часть зависимостей. Если CMake сообщает об отсутствии `OpenGL`, `X11`, `Freetype`, `Fontconfig`, `EXPAT`, `ZLIB`, `Libunwind`, `OpenAL` или `Ogg/Vorbis`, установите соответствующие `-dev`-пакеты (точные имена проверяйте через `apt-cache search`; полный перечень требований CMake — в [build-from-source.md](build-from-source.md#требования)).

??? note "Внутреннее устройство движка (C++): зависимости CMake"
    - `doc/site/content/development/building-without-docker.md` L21–L39; `CMakeLists.txt` L310–L317; `rts/CMakeLists.txt` L38, L86, L110; `rts/builds/legacy/CMakeLists.txt` L17–L45; `rts/System/Sound/CMakeLists.txt` L47–L50. Статус: `DOCUMENTED` / `VERIFIED_SOURCE`.

## Официальный Docker-образ (Ubuntu 18.04)

CI-образ `amd64-linux` (`docker-build-v2/images/all-linux/Dockerfile`) использует **Ubuntu 18.04** для совместимости glibc и ставит:

- `curl`, `gcc-13`, `g++-13` (из PPA `ubuntu-toolchain-r/test`), `git`, `ninja-build`, `p7zip-full`, `python3-pip`, `python3-setuptools`;
- `libsdl2-dev`, `libopenal-dev`, `libfreetype6-dev`, `libfontconfig1-dev`;
- `cmake==3.27.*` и `scikit-build` через pip;
- `ccache` 4.13.1 (статический musl-бинарник) и `zstd` 1.5.7 (собирается из исходников);
- клонирует `beyond-all-reason/spring-static-libs` (ветка `18.04`) и выставляет `PREFER_STATIC_LIBS=TRUE`, `CMAKE_PREFIX_PATH`, `PKG_CONFIG_LIBDIR`, `CMAKE_TOOLCHAIN_FILE=all-linux/toolchain.cmake` (GCC 13 + `-fuse-ld=gold`, без precompiled headers).

Этот образ предназначен для контейнерной сборки; локально его можно повторить или использовать напрямую через [docker-build-v2.md](docker-build-v2.md).

??? info "Источники и проверка достоверности (Docker-образ)"
    - `docker-build-v2/images/all-linux/Dockerfile` L1–L48; `docker-build-v2/images/all-linux/toolchain.cmake` L1–L6; `docker-build-v2/images/amd64-linux/build.sh` L1–L10. Статус: `VERIFIED_SOURCE`.

## Нативная сборка

### 1. Получение исходников

```bash
git clone https://github.com/beyond-all-reason/RecoilEngine.git --recursive
cd RecoilEngine
git checkout 2026.11.11
git submodule update --init --recursive
```

При переключении на тег обязательно обновите submodules (`git submodule update --init --recursive`). Для сборки Windows-версии на Linux дополнительно клонируют mingwlibs:

```bash
git clone https://github.com/beyond-all-reason/mingwlibs64.git mingwlibs64
```

??? info "Источники и проверка достоверности (исходники)"
    - `doc/site/content/development/building-without-docker.md` L61–L68; `README.markdown` L5–L10. Статус: `DOCUMENTED`.

### 2. Toolchain-файлы (пример из документации)

Документация предлагает хранить toolchain-файлы в каталоге `toolchain/`. Создайте `toolchain/gcc_x86_64-pc-linux-gnu.cmake`:

```cmake
SET(CMAKE_SYSTEM_NAME Linux)
SET(CMAKE_C_COMPILER "gcc")
SET(CMAKE_CXX_COMPILER "g++")
SET(CMAKE_EXE_LINKER_FLAGS_INIT "-fuse-ld=mold")
SET(CMAKE_MODULE_LINKER_FLAGS_INIT "-fuse-ld=mold")
SET(CMAKE_SHARED_LINKER_FLAGS_INIT "-fuse-ld=mold")
```

И `toolchain/clang_x86_64-pc-linux-gnu.cmake`:

```cmake
SET(CMAKE_SYSTEM_NAME Linux)
SET(CMAKE_C_COMPILER "clang")
SET(CMAKE_CXX_COMPILER "clang++")
SET(CMAKE_EXE_LINKER_FLAGS_INIT "-fuse-ld=mold")
SET(CMAKE_MODULE_LINKER_FLAGS_INIT "-fuse-ld=mold")
SET(CMAKE_SHARED_LINKER_FLAGS_INIT "-fuse-ld=mold")
```

Файлы задают компилятор и линкер `mold`; передаются в CMake через `-DCMAKE_TOOLCHAIN_FILE`.

??? info "Источники и проверка достоверности (toolchain)"
    - `doc/site/content/development/building-without-docker.md` L70–L111. Статус: `DOCUMENTED`.

### 3. Конфигурация и сборка

Release с отладочной информацией (GCC, Ninja, ccache, установка в `<builddir>/install`):

```bash
mkdir -p builddir-release && cd builddir-release
cmake --fresh \
  -DCMAKE_TOOLCHAIN_FILE="../toolchain/gcc_x86_64-pc-linux-gnu.cmake" \
  -DCMAKE_CXX_COMPILER_LAUNCHER=ccache \
  -DCMAKE_C_COMPILER_LAUNCHER=ccache \
  -DCMAKE_CXX_FLAGS_RELWITHDEBINFO="-O3 -g -DNDEBUG" \
  -DCMAKE_C_FLAGS_RELWITHDEBINFO="-O3 -g -DNDEBUG" \
  -DCMAKE_BUILD_TYPE=RELWITHDEBINFO \
  -DCMAKE_COLOR_DIAGNOSTICS=ON \
  -DAI_TYPES=NATIVE \
  -DCMAKE_INSTALL_PREFIX="$(pwd)/install" \
  -G Ninja \
  ..
ninja && ninja install
```

Debug-сборка Clang с `compile_commands.json`:

```bash
mkdir -p builddir-clang && cd builddir-clang
cmake --fresh \
  -DCMAKE_TOOLCHAIN_FILE="../toolchain/clang_x86_64-pc-linux-gnu.cmake" \
  -DCMAKE_CXX_COMPILER_LAUNCHER=ccache \
  -DCMAKE_C_COMPILER_LAUNCHER=ccache \
  -DCMAKE_CXX_FLAGS_DEBUG="-O1 -g" \
  -DCMAKE_C_FLAGS_DEBUG="-O1 -g" \
  -DCMAKE_BUILD_TYPE=DEBUG \
  -DCMAKE_COLOR_DIAGNOSTICS=ON \
  -DDEBUG_MAX_WARNINGS=OFF \
  -DAI_TYPES=NATIVE \
  -DCMAKE_INSTALL_PREFIX="$(pwd)/install" \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
  -G Ninja \
  ..
ninja && ninja install
```

`cmake --fresh` создаёт конфигурацию заново, `-G Ninja` выбирает генератор, `ccache` ускоряет повторные сборки, а `ninja install` копирует результат в `builddir-*/install`. `ninja` можно заменить на `cmake --build .`; при сборке в систему не забудьте задать `CMAKE_INSTALL_PREFIX`, отличный от `/usr/local`, либо используйте `DESTDIR`. По умолчанию `INSTALL_PORTABLE=ON` — установка получается портативной (бинарники и `base/` в корне install).

??? info "Источники и проверка достоверности (сборка)"
    - `doc/site/content/development/building-without-docker.md` L112–L176; `CMakeLists.txt` L22, L63–L67, L125–L146. Статус: `DOCUMENTED` / `VERIFIED_SOURCE`.

## Проверка и запуск

```bash
./install/spring --version
./install/spring-headless --version
./install/spring --game "RTS Starter 0.1.0" --map "<имя карты>"
```

Ожидаемо: строки версии `spring version ...` и `spring-headless version ... (Headless)`, затем запуск матча. Если при запуске не хватает разделяемых библиотек, проверьте `ldd ./install/spring` и доустановите runtime-пакеты. Для запуска без карты используйте только диагностические флаги (`--version`, `--help`, `--list-config-vars` и т. д.).

??? info "Источники и проверка достоверности (запуск)"
    - `rts/System/SpringApp.cpp` L128–L164, L704–L750; runtime `inventory/runtime/help.txt`, `version.txt`. Статус: `VERIFIED_SOURCE` / `VERIFIED_RUNTIME`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| CMake не находит `OpenGL`, `X11`, `EXPAT`, `ZLIB` и т. п. | Не установлены соответствующие `-dev`-пакеты | Найдите пакет через `apt-cache search`, установите и перезапустите `cmake --fresh` |
| `Could not find SDL2/DevIL/OpenAL/OggVorbis` | Не хватает `libsdl2-dev`, `libdevil-dev`, `libopenal-dev`, `libogg-dev`/`libvorbis-dev` | Установите пакеты из списка выше |
| `CMake 3.27 or higher is required` | В системе старый CMake | Обновите CMake ≥ 3.27 |
| Ошибки компилятора C++23 | Старый GCC/Clang | Установите современный компилятор (CI использует GCC 13) |
| Сборка падает на `SevenZip` | Нет `7z` | Установите `p7zip-full` |
| Не находятся submodules | Не выполнен `git submodule update --init --recursive` | Инициализируйте submodules после `git checkout` |
| `./install/spring: error while loading shared libraries` | Не хватает runtime-библиотеки | Проверьте `ldd ./install/spring` и доустановите пакет |
| Команда `cmake`/`ninja` из другого окружения | Разные версии в PATH | Проверьте `which cmake ninja`, при необходимости используйте venv/pipx или Docker-образ |

## Ограничения и примечания

- Нативная сборка не проверялась в ходе подготовки этой страницы (`DOCUMENTED` по официальной инструкции; фактические команды сборки в окружении документации не запускались).
- Официальная документация проверялась на Debian-based системе и Arch; для производных Ubuntu (24.04+) и старых выпусков состав пакетов может отличаться. Для воспроизводимости используйте [docker-build-v2.md](docker-build-v2.md) или CI-образ.
- Не смешивайте версии исходников: репозиторий документации привязан к тегу `2026.11.11`/коммиту `bf703434...` (`ENGINE_VERSION.md`).

## Технические подробности

??? note "Внутреннее устройство движка (C++): флаги и установка"
    - CMake требует `CMAKE_CXX_STANDARD 23` и 64-битную архитектуру; `INSTALL_PORTABLE=ON` по умолчанию задаёт корневую раскладку установки (`CMakeLists.txt` L22, L63–L67, L125–L146).
    - Ручное изменение `CMAKE_CXX_FLAGS`/`C_FLAGS` может нарушить синхронизацию в мультиплеере (`CMakeLists.txt` L48–L54); используйте штатные `CMAKE_BUILD_TYPE` и `RELWITHDEBINFO`/`DEBUG` флаги.
    - `docker-build-v2/images/all-linux/Dockerfile` L1–L48 собирает контейнерный аналог на Ubuntu 18.04 с `PREFER_STATIC_LIBS=TRUE` и `spring-static-libs` (ветка `18.04`).

??? info "Источники и проверка достоверности"
    - Список пакетов и команды: `doc/site/content/development/building-without-docker.md` L21–L176 (`DOCUMENTED`); проверки CMake: `CMakeLists.txt` L1–L5, L310–L317; `rts/CMakeLists.txt` L38, L86, L110; `rts/builds/legacy/CMakeLists.txt` L17–L45; `rts/System/Sound/CMakeLists.txt` L47–L50 (`VERIFIED_SOURCE`).
    - Нативная сборка в среде документации не запускалась (`DOCUMENTED` / `PARTIAL`).

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`doc/site/content/development/building-without-docker.md L21`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md#L21)
    - [`CMakeLists.txt L310`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L310)
    - [`rts/CMakeLists.txt L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L38)
    - [`rts/builds/legacy/CMakeLists.txt L17`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt#L17)
    - [`rts/System/Sound/CMakeLists.txt L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt#L47)
    - [`docker-build-v2/images/all-linux/toolchain.cmake L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images/all-linux/toolchain.cmake#L1)
    - [`docker-build-v2/images/amd64-linux/build.sh L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images/amd64-linux/build.sh#L1)
    - [`README.markdown L5`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L5)
    - [`rts/System/SpringApp.cpp L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L128)

## Связанные материалы

- [build-from-source.md](build-from-source.md) — общие требования и CMake-опции.
- [linux-other.md](linux-other.md) — Arch и другие дистрибутивы.
- [linux-fedora.md](linux-fedora.md) — Fedora.
- [troubleshooting-build.md](troubleshooting-build.md) — ошибки сборки и запуска.
- [docker-build-v2.md](docker-build-v2.md) — воспроизводимая контейнерная сборка.
- [ide-vscode-luals.md](ide-vscode-luals.md) — настройка VS Code/clangd.
