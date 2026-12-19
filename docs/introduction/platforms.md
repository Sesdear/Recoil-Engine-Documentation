# Поддерживаемые платформы

Движок Recoil собирается только как **64-битное приложение**: CMake прямо проверяет `CMAKE_SIZEOF_VOID_P` и поддерживает лишь архитектуры **x86-64** и **ARM64** (`FATAL_ERROR` на остальных). Официальная матрица CI и релизов на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` — `amd64-linux`, `arm64-linux` и `amd64-windows`. macOS в CI и релизных ассетах отсутствует.

Страница поможет выбрать способ сборки и понять, какие платформы поддерживаются официально, а какие — частично или экспериментально.

## Сводная таблица

| Платформа | Архитектура | Статус | Способ официальной сборки | Подтверждение |
|---|---|---|---|---|
| Linux | amd64 (x86-64) | Поддерживается, релизы и CI | Docker-образ `amd64-linux` (Ubuntu 18.04 + GCC 13 + static libs), нативная сборка по документации | `engine-build.yml`, `docker-build-v2/images/all-linux/Dockerfile`, assets `recoil_2026.11.11_amd64-linux.7z` — `VERIFIED_SOURCE` / `VERIFIED_RUNTIME` |
| Linux | arm64 (aarch64) | Поддерживается, релизы и CI | Docker-образ `arm64-linux` (использует `all-linux/Dockerfile`, ARM64 toolchain) | `engine-build.yml`, `docker-build-v2/images/arm64-linux/build.sh`, assets `...arm64-linux.7z` — `VERIFIED_SOURCE` |
| Windows | amd64 | Поддерживается (кросс-компиляция MinGW-w64) | Docker-образ `amd64-windows` (Ubuntu 24.04 + `g++-mingw-w64-x86-64-posix` + `mingwlibs64`) | `docker-build-v2/images/amd64-windows/Dockerfile`, `engine-build.yml`, assets `...amd64-windows.7z` — `VERIFIED_SOURCE` |
| Windows | amd64, нативный MSVC | Частично: код CMake содержит ветки `MSVC`, но в CI/релизах не собирается | Wiki-инструкция «Building on MSVC» (внешняя), не проверялось в этом репозитории | `CMakeLists.txt` L180-L200 (`if(MSVC)`), `building-without-docker.md` L10-L14 — `PARTIAL` |
| macOS | x86-64/arm64 | Официально не поддерживается; в исходниках остались условные ветки `APPLE` | CI/релизов нет; сборка не проверяется | `CMakeLists.txt` L89-L97 (`APPLE`, `MACOSX_BUNDLE`), отсутствие в CI — `PARTIAL` / `UNSUPPORTED` |
| 32-bit (x86/ARM32) | — | Не поддерживается | CMake отклоняет конфигурацию | `CMakeLists.txt` L105-L118 — `UNSUPPORTED` |

## Linux

### Требования (из CMake)

- CMake **≥ 3.27**, компилятор с поддержкой **C++23** (CI использует GCC 13; CMake проверяет `MIN_GCC_VER 7.0`, но C++23 фактически требует современного компилятора).
- Обязательные зависимости CMake/линковки: SDL2, DevIL, OpenGL 3.0, Fontconfig ≥ 2.11, Freetype ≥ 2.8.1, EXPAT ≥ 2.2.5 (Linux), X11 (Xcursor), ZLIB ≥ 1.2.7, Libunwind ≥ 1.4.0 (не OpenBSD), OpenAL ≥ 1.18.2 и Ogg/Vorbis ≥ 1.3.4 (если звук не отключён `NO_SOUND`), плюс встроенные submodule-зависимости (fmt, RmlUi, lunasvg, glTF/fastgltf, simdjson, assimp, Tracy, gflags, mimalloc и др.).
- Системные пакеты для сборки по документации (Debian/Ubuntu и Arch) перечислены в [Linux: Debian и Ubuntu](../installation/linux-debian-ubuntu.md), [Linux: другие дистрибутивы](../installation/linux-other.md) и [Linux: Fedora](../installation/linux-fedora.md).

### Собираемые бинарники

CMake создаёт варианты (варианты можно отключать опциями `BUILD_spring-legacy`, `BUILD_spring-headless`, `BUILD_spring-dedicated`):

| Цель/бинарник | Назначение | Источник |
|---|---|---|
| `spring` (`spring-legacy`) | Основной бинарник с окном, OpenGL, звуком, UI | `rts/builds/legacy/CMakeLists.txt`; runtime `./spring --version` |
| `spring-headless` | Симуляция без рендера/звука; работает Lua (включая виджеты) | `rts/builds/headless/CMakeLists.txt`; runtime `./spring-headless --version` → `... (Headless)` |
| `spring-dedicated` | Релей сетевого трафика без симуляции | `rts/builds/dedicated/CMakeLists.txt`; help runtime содержит флаг-описания |
| `libunitsync.so` | Библиотека для лобби/сканеров контента | `tools/unitsync/CMakeLists.txt`; файл в runtime-каталоге |
| `pr-downloader` | Утилита загрузки контента (Rapid) | `tools/pr-downloader` (submodule); бинарник в runtime |

## Windows

Официальный путь — **кросс-компиляция MinGW-w64 в Docker-образе**:

- образ `docker-build-v2/images/amd64-windows/Dockerfile` основан на Ubuntu 24.04, ставит `g++-mingw-w64-x86-64-posix`, `ninja-build`, `ccache`, `p7zip-full`, `binutils`, `zstd`, `cmake` 3.27 через `pipx` и клонирует `beyond-all-reason/mingwlibs64`;
- `docker-build-v2/images/amd64-windows/toolchain.cmake` задаёт toolchain;
- CI (`engine-build.yml`) собирает `amd64-windows` и публикует `recoil_<version>_amd64-windows.7z` (и `-dbgsym.tar.zst`, `-tracy.7z`).

Нативный MSVC: в `CMakeLists.txt` есть условные ветки для `MSVC` (флаги, NATVIS, `vclibs64`), а документация ссылается на wiki-страницу «Building on MSVC», но в данном репозитории/CI такой путь не проверяется. Использовать его можно только как экспериментальный (`PARTIAL`).

## macOS

В исходниках сохранены некоторые условные ветки `__APPLE__`/`APPLE` (например, `MACOSX_BUNDLE` в `CMakeLists.txt`, поиск `CoreFoundation` и `Foundation`, платформенный `CrashHandler`), однако:

- в CI-матрице нет macOS-раннеров;
- в релизах `2026.11.11` нет macOS-ассетов (только linux amd64/arm64 и windows amd64);
- в документации сборки нет инструкции для macOS.

Следовательно, macOS официально **не поддерживается** (`UNSUPPORTED`), а наличие кода — лишь частичная/историческая поддержка (`PARTIAL`).

## Графическая подсистема

Основной бинарник (`legacy`) требует OpenGL 3.0+ при конфигурации и использует GLSL-шейдеры/современный рендеринг; в `2026.06` отмечена обязательность non-power-of-two текстур и FBO (ранее ещё в `2025.01`). `spring-headless` всё равно конфигурирует `find_package(OpenGL 3.0 REQUIRED)`, но линкуется со `headlessStubs` и отключает звук (`NO_SOUND`) и AVI.

## Пути и кодировка

- `2026.06` добавил поддержку **UTF-8 путей**; при этом часть файловых проверок стала регистрозависимой — используйте точные имена и Linux-разделители `/` в VFS-путях.
- VFS внутри нормализует имена к нижнему регистру (`rts/Lua/LuaVFS.cpp` L107-L109): пути в Lua-API должны быть в нижнем регистре.

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    Привязка утверждений к исходникам:

    - **Общие ограничения и матрица** — `CMakeLists.txt` L103–L119 (64-bit и архитектуры); `.github/workflows/engine-build.yml` (матрица `system.target`: `amd64-linux`, `arm64-linux`, `amd64-windows`); `.github/workflows/release-build.yml`; `doc/site/content/changelogs/changelog-2025-06.markdown` L10–L12 (удаление 32-bit); GitHub Release `2026.11.11` (ассеты для трёх платформ). `VERIFIED_SOURCE` / `VERIFIED_RUNTIME`.
    - **Linux** — `CMakeLists.txt` L1–L5, L20, L310–L317; `rts/CMakeLists.txt` L38, L86, L110; `rts/builds/legacy/CMakeLists.txt` L17–L45; `rts/System/Sound/CMakeLists.txt` L47–L50; `rts/lib/CMakeLists.txt` L204–L210; `doc/site/content/development/building-without-docker.md` L21–L59; `rts/builds/CMakeLists.txt` L80–L100; runtime-каталог `/tmp/opencode/engine-bin` (`spring`, `spring-headless`, `spring-dedicated`, `libunitsync.so`, `pr-downloader`).
    - **Windows** — `docker-build-v2/images/amd64-windows/Dockerfile` L1–L28; `docker-build-v2/images/amd64-windows/build.sh`; `.github/workflows/engine-build.yml`; `CMakeLists.txt` L180–L200; `doc/site/content/development/building-without-docker.md` L10–L14.
    - **macOS** — `CMakeLists.txt` L89–L97, L325–L329; `rts/builds/dedicated/CMakeLists.txt` (ветка `APPLE`); `.github/workflows/engine-build.yml`; GitHub Release `2026.11.11`. `VERIFIED_SOURCE`.
    - **Графика** — `rts/builds/legacy/CMakeLists.txt` L24–L27; `rts/builds/headless/CMakeLists.txt` L1–L35; `doc/site/content/changelogs/changelog-2025-01-6.markdown` L24–L35.
    - **Пути и кодировка** — `doc/site/content/changelogs/changelog-2026-06.markdown` L10–L11; `rts/Lua/LuaVFS.cpp` L107–L109; `rts/System/FileSystem/Archives/DirArchive.cpp` (индекс `lcNameIndex`). `VERIFIED_SOURCE` / `DOCUMENTED`.

??? info "Источники и проверка достоверности"
    Статусы: `VERIFIED_SOURCE` / `VERIFIED_RUNTIME` / `DOCUMENTED` / `PARTIAL` / `UNSUPPORTED`.

    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`CMakeLists.txt L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L103)
    - [`.github/workflows/engine-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml)
    - [`.github/workflows/release-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/release-build.yml)
    - [`doc/site/content/changelogs/changelog-2025-06.markdown L10`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L10)
    - [`docker-build-v2/images/arm64-linux/build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images/arm64-linux/build.sh)
    - [`rts/CMakeLists.txt L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L38)
    - [`rts/builds/legacy/CMakeLists.txt L17`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt#L17)
    - [`rts/System/Sound/CMakeLists.txt L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt#L47)
    - [`rts/lib/CMakeLists.txt L204`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L204)
    - [`doc/site/content/development/building-without-docker.md L21`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md#L21)
    - [`rts/builds/headless/CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/CMakeLists.txt#L1)
    - [`rts/builds/dedicated/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/CMakeLists.txt)
    - [`tools/unitsync/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/CMakeLists.txt)
    - [`rts/builds/CMakeLists.txt L80`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/CMakeLists.txt#L80)
    - [`docker-build-v2/images/amd64-windows/toolchain.cmake`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images/amd64-windows/toolchain.cmake)
    - [`docker-build-v2/images/amd64-windows/build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images/amd64-windows/build.sh)
    - [`doc/site/content/changelogs/changelog-2025-01-6.markdown L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L24)
    - [`rts/Lua/LuaVFS.cpp L107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L107)
    - [`doc/site/content/changelogs/changelog-2026-06.markdown L10`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-06.markdown#L10)
    - [`rts/System/FileSystem/Archives/DirArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/DirArchive.cpp)

## Связанные материалы

- [Установка и сборка](../installation/index.md)
- [Готовые сборки (GitHub Releases)](../installation/prebuilt.md)
- [Первые шаги: установка движка](../getting-started/first-steps.md)
- [Linux: Debian и Ubuntu](../installation/linux-debian-ubuntu.md)
- [Linux: Fedora](../installation/linux-fedora.md)
- [Linux: другие дистрибутивы](../installation/linux-other.md)

## Следующий шаг

Выберите способ установки и переходите к первому запуску: [Первые шаги: установка движка](../getting-started/first-steps.md).

<div class="lesson-nav" markdown>

[← История Recoil и Spring](history-and-spring.md){ .md-button }

[Далее: Первые шаги →](../getting-started/first-steps.md){ .md-button .md-button--primary .lesson-next }

</div>
