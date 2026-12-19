# Сборка из исходников

Страница описывает общую схему сборки Recoil Engine из исходников. Рекомендуемый
воспроизводимый путь — [Docker build v2](docker-build-v2.md); нативная сборка
описана также в `doc/site/content/development/building-without-docker.md`.

## 1. Получение исходников и закреплённая версия

```bash
git clone https://github.com/beyond-all-reason/RecoilEngine.git RecoilEngine
cd RecoilEngine
git checkout 2026.11.11   # commit bf703434be9d504d48ccbf3d2ca5ee8f37e37d00
git submodule update --init --recursive
```

- В документации используется закреплённый коммит
  `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (тег `2026.11.11`,
  ветка `rel2611`; см. `ENGINE_VERSION.md`).
- `README.markdown` рекомендует `git clone --recursive`, но при
  переключении на тег обязательно обновить submodules
  (`git submodule update --init --recursive`). `docker-build-v2/build.sh`
  проверяет синхронизацию submodules и отказывается собирать при
  расхождении (если нет файла-исключения
  `.i-understand-git-submodules.txt`).

> Источники: `README.markdown` L5-L10; `docker-build-v2/build.sh`
> (блок `UNSYNCED_SUBMODULES`); `ENGINE_VERSION.md`; `git submodule` —
> `.gitmodules` в исходниках. `VERIFIED_SOURCE`.

## 2. Требования

- **CMake ≥ 3.27** (`cmake_minimum_required(VERSION 3.27)`).
- **C++23** (`CMAKE_CXX_STANDARD 23`, обязательный стандарт, без
  GNU-расширений по стандарту).
- **64-bit** и архитектура **x86-64** или **ARM64** (иначе CMake падает).
- **Git** (если в дереве есть `.git`, CMake требует `find_package(Git
  REQUIRED)` для генерации версии).
- **7-Zip** (`FindSevenZip REQUIRED`) для упаковки basecontent-архивов
  (`springcontent.sdz`, `maphelpersdz`, `cursors.sdz`, `bitmaps.sdz`).
- Внешние библиотеки (CMake `find_package_static`):
  - SDL2, DevIL ≥ 1.8.0;
  - OpenGL 3.0 и Fontconfig ≥ 2.11, Freetype ≥ 2.8.1, EXPAT ≥ 2.2.5
    (Linux, legacy);
  - X11/Xcursor (Unix legacy);
  - ZLIB ≥ 1.2.7, Libunwind ≥ 1.4.0 (Unix кроме OpenBSD);
  - OpenAL ≥ 1.18.2, Ogg/Vorbis ≥ 1.3.4 — если не включён `NO_SOUND`;
  - компилятор C++23: официальный Docker-образ использует GCC 13
    (`gcc-13`/`g++-13`).
- Submodules (список в `.gitmodules`): `tools/pr-downloader`,
  `tools/unitsync/python`, `rts/lib/RmlUi`, `rts/lib/lunasvg`,
  `rts/lib/tracy`, `rts/lib/gflags`, `rts/lib/entt`, `rts/lib/cereal`,
  `rts/lib/fastgltf`, `rts/lib/simdjson`, `rts/lib/nowide`, `rts/lib/fmt`,
  `rts/lib/mimalloc`, `rts/lib/sse2neon`, `rts/lib/streflop`,
  `rts/lib/monocypher`, AI submodules и др.

> Источники: `CMakeLists.txt` L1-L5, L37-L44, L103-L119, L310-L317,
> L612; `rts/CMakeLists.txt` L38, L86, L110;
> `rts/builds/legacy/CMakeLists.txt` L17-L45;
> `rts/builds/headless/CMakeLists.txt` L16;
> `rts/System/Sound/CMakeLists.txt` L47-L50;
> `cont/base/CMakeLists.txt` L7;
> `docker-build-v2/images/all-linux/Dockerfile` (GCC 13);
> `.gitmodules`. `VERIFIED_SOURCE`.

## 3. CMake-опции (основные)

Полный список доступен через `cmake -LH` (или
`docker-build-v2/build.sh --configure linux -LH`).

| Опция | Default | Назначение | Источник |
|---|---|---|---|
| `CMAKE_BUILD_TYPE` | `RELWITHDEBINFO` | Тип сборки: `RELWITHDEBINFO`, `DEBUG`, `RELEASE`, `PROFILE` | `CMakeLists.txt` L63-L75, L540-L600 |
| `INSTALL_PORTABLE` | `TRUE` | Портативная раскладка установки (бинарники и данные в корне); при `OFF` — `bin/`, `lib/`, `share/games/spring` (Unix) | `CMakeLists.txt` L22, L125-L146, L711-L716 |
| `PREFER_STATIC_LIBS` | env / `FALSE` | Предпочитать статические библиотеки зависимостей | `CMakeLists.txt` L24-L25; `rts/build/cmake/PreferStaticLibs.cmake` |
| `BUILD_SHARED_LIBS` | `OFF` | Собирать внутренние библиотеки как shared | `CMakeLists.txt` L77-L79 |
| `BUILD_spring-legacy` | `TRUE` | Собирать цель `spring` (окно/GL/звук) | `rts/builds/CMakeLists.txt` L88-L93, L137 |
| `BUILD_spring-headless` | `TRUE` | Собирать `spring-headless` (без рендера/звука) | `rts/builds/CMakeLists.txt` L139 |
| `BUILD_spring-dedicated` | `TRUE` | Собирать `spring-dedicated` (релей) | `rts/builds/CMakeLists.txt` L138 |
| `SYNCCHECK` | `TRUE` | Проверка синхронизации в матче (обязательна для онлайн-игры) | `CMakeLists.txt` L250-L253 |
| `SYNC_HISTORY` | `FALSE` (затем принудительно `ON`) | Сохранение истории синхронизации | `CMakeLists.txt` L255-L259 |
| `NO_CREG` | `FALSE` | Отключить CREG | `CMakeLists.txt` L261-L264 |
| `NO_SOUND` | `FALSE` | Без звуковой подсистемы | `CMakeLists.txt` L266 |
| `USE_ASAN` | `FALSE` | AddressSanitizer (Unix/GCC/Clang) | `CMakeLists.txt` L284-L300 |
| `LTO` | `FALSE` | Link-Time Optimization | `CMakeLists.txt` L354-L363 |
| `ENABLE_STREFLOP` | `TRUE` | Сборка со streflop (требуется для мультиплеера) | `CMakeLists.txt` L440-L446 |
| `THREADPOOL` | `TRUE` | Пул потоков | `CMakeLists.txt` L397-L400 |
| `USE_MIMALLOC` | `TRUE` | Использовать mimalloc | `CMakeLists.txt` L672 |
| `AI_TYPES` | `NATIVE` | Какие AI-интерфейсы/AI собирать (`ALL/NATIVE/NONE`) | `CMakeLists.txt` L202-L203 |
| `TRACY_ENABLE` | `OFF` | Tracy profiling (`ON` для `-tracy` сборок) | `rts/lib/CMakeLists.txt` L182-L190 |
| `BUILD_TESTING` | `ON` | Сборка тестов движка (`test/`) | `CMakeLists.txt` L705-L709; changelog `2026-09` |
| `NO_AVI` / `WINDOWS_CONSOLE` | `FALSE` (Windows) | Отключить AVI-запись / показать консоль в Windows | `CMakeLists.txt` L270-L281 |
| `MARCH` | `generic` | Оптимизация CPU (`-march`/`-mtune`); `generic` — переносимо | `CMakeLists.txt` L455-L500 |

> Источники: `CMakeLists.txt` и `rts/builds/CMakeLists.txt` (строки выше);
> `docker-build-v2/README.md` L97-L122 (`BUILD_spring-headless`,
> `TRACY_ENABLE`); `rts/lib/CMakeLists.txt` L182-L198. `VERIFIED_SOURCE`.

## 4. Типы сборки: Debug / Release / RelWithDebInfo

| Тип | Флаги/определения (GCC/Clang) | Когда использовать |
|---|---|---|
| `RELWITHDEBINFO` (default) | Обычно `-O2 -g -DNDEBUG` (CMake defaults) + предупреждения; Docker-скрипт явно задаёт `-O3 -g -DNDEBUG` | Релиз с символами, отладка без потери оптимизации |
| `DEBUG` | `-DDEBUG -D_DEBUG -DNO_CATCH_EXCEPTIONS`, `DEBUG_BUILD=TRUE`; включаются `DEBUG_SIGNAL_NANS`, `DEBUG_MAX_WARNINGS` по умолчанию; часто используют `-O1 -g` | Отладка C++/Lua, проверки; медленнее |
| `RELEASE` | `-DNDEBUG`; без отладочных проверок | Максимальная производительность/релиз |
| `PROFILE` | `-DNDEBUG -DPROFILE` (+ `-pg` linker flags в CMake) | Профилирование (устаревающий путь; есть Tracy) |

Важно: CMake предупреждает, что ручное задание `CMAKE_CXX_FLAGS`/`C_FLAGS`
может нарушить синхронизацию в online-игре (`CMakeLists.txt` L48-L54).
Docker-скрипт `configure.sh` использует `-DCMAKE_BUILD_TYPE=RELWITHDEBINFO`
с `-O3 -g -DNDEBUG`. Документация `building-without-docker.md` приводит
примеры `RELWITHDEBINFO` и `DEBUG` (`-O1 -g`, `DEBUG_MAX_WARNINGS=OFF`,
`CMAKE_EXPORT_COMPILE_COMMANDS=ON`).

> Источники: `CMakeLists.txt` L48-L75, L510-L600;
> `docker-build-v2/scripts/configure.sh` L1-L11;
> `doc/site/content/development/building-without-docker.md` L112-L174.
> `VERIFIED_SOURCE` / `DOCUMENTED`.

## 5. Нативная сборка (пример)

На Linux с GCC/Clang и Ninja (пример, основанный на
`building-without-docker.md`):

```bash
cmake --fresh -S . -B build -G Ninja \
  -DCMAKE_BUILD_TYPE=RELWITHDEBINFO \
  -DCMAKE_C_COMPILER_LAUNCHER=ccache \
  -DCMAKE_CXX_COMPILER_LAUNCHER=ccache \
  -DAI_TYPES=NATIVE \
  -DCMAKE_INSTALL_PREFIX="$PWD/install"
cmake --build build
cmake --install build
```

Для `Debug`:

```bash
cmake --fresh -S . -B build-dbg -G Ninja \
  -DCMAKE_BUILD_TYPE=DEBUG \
  -DCMAKE_CXX_FLAGS_DEBUG="-O1 -g" \
  -DCMAKE_C_FLAGS_DEBUG="-O1 -g" \
  -DDEBUG_MAX_WARNINGS=OFF \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
  -DAI_TYPES=NATIVE \
  -DCMAKE_INSTALL_PREFIX="$PWD/install-dbg"
cmake --build build-dbg
```

Сборка отдельных целей:

```bash
cmake --build build --target spring          # основной бинарник
cmake --build build --target spring-headless # headless
cmake --build build --target tests           # тесты (если BUILD_TESTING=ON)
```

Установка создаёт портативную раскладку (`INSTALL_PORTABLE=ON`): бинарники,
`base/`, `games/`, `maps/`, `LuaUI/` и т. д. в `install/`. В документации
также показаны toolchain-файлы для `clang`/`gcc`/MinGW и флаги `-fuse-ld=mold`
(см. [linux-debian-ubuntu.md](linux-debian-ubuntu.md),
[linux-other.md](linux-other.md), [windows.md](windows.md)).

> Источники: `doc/site/content/development/building-without-docker.md`
> L70-L174; `CMakeLists.txt` L711-L716;
> `rts/builds/CMakeLists.txt` L51-L76. `DOCUMENTED` / `VERIFIED_SOURCE`.

## 6. Зависимости Linux-дистрибутивов

Официально документированные списки пакетов:

- **Debian/Ubuntu**: [linux-debian-ubuntu.md](linux-debian-ubuntu.md);
- **Arch Linux**: [linux-other.md](linux-other.md);
- **Fedora**: отдельного подтверждённого списка в репозитории нет — см.
  [linux-fedora.md](linux-fedora.md) (рекомендуется контейнерная сборка).

> Источники: `doc/site/content/development/building-without-docker.md`
> L19-L59; `docker-build-v2/images/all-linux/Dockerfile`. `DOCUMENTED`.

## 7. Проверка результата

```bash
./install/spring --version
./install/spring-headless --version
./install/spring --help | head
./install/spring --list-config-vars | head
```

Ожидаемо: `spring version 2026.11.11` (или ваша версия из git describe),
`spring-headless version 2026.11.11 (Headless)` и список флагов. Для
тестов: `ctest --test-dir build` или `cmake --build build --target tests`.

> Источники: `rts/System/SpringApp.cpp` L128-L208;
> `rts/Game/GameVersion.cpp`; runtime `./spring --version`,
> `./spring-headless --version` из `inventory/runtime/`. `VERIFIED_RUNTIME` /
> `VERIFIED_SOURCE`.

## 8. Частые проблемы

См. [troubleshooting-build.md](troubleshooting-build.md). Ключевые:
неинициализированные submodules, отсутствие 7z, старый CMake (<3.27),
несовместимый компилятор (нет C++23), отсутствие DevIL/Freetype/OpenAL,
32-bit окружение, несовпадение `-march`/FPU-флагов и потенциальные
проблемы с `find_package(Git)`.

См. также: [../installation/docker-build-v2.md](docker-build-v2.md),
[../introduction/platforms.md](../introduction/platforms.md),
[../getting-started/editor-setup.md](../getting-started/editor-setup.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`doc/site/content/development/building-without-docker.md L112`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md#L112)
- [`README.markdown L5`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L5)
- [`docker-build-v2/build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/build.sh)
- [`.gitmodules`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.gitmodules)
- [`CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L1)
- [`rts/CMakeLists.txt L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L38)
- [`rts/builds/legacy/CMakeLists.txt L17`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt#L17)
- [`rts/builds/headless/CMakeLists.txt L16`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/CMakeLists.txt#L16)
- [`rts/System/Sound/CMakeLists.txt L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt#L47)
- [`cont/base/CMakeLists.txt L7`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/CMakeLists.txt#L7)
- [`rts/build/cmake/PreferStaticLibs.cmake`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/build/cmake/PreferStaticLibs.cmake)
- [`rts/builds/CMakeLists.txt L88`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/CMakeLists.txt#L88)
- [`rts/lib/CMakeLists.txt L182`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L182)
- [`docker-build-v2/README.md L97`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/README.md#L97)
- [`rts/System/SpringApp.cpp L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L128)
- [`rts/Game/GameVersion.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameVersion.cpp)
