# Установка и сборка

В этом разделе описаны способы получить работающий движок Recoil
`2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): готовые сборки,
сборка из исходников, особенности платформ, Docker-сборка и настройка IDE.

## Страницы раздела

| Страница | Когда использовать |
|---|---|
| [prebuilt.md](prebuilt.md) | Нужно быстро запустить движок: готовые архивы GitHub Releases. |
| [build-from-source.md](build-from-source.md) | Нужно собрать движок самостоятельно (нативно или для отладки C++). |
| [docker-build-v2.md](docker-build-v2.md) | Нужна воспроизводимая сборка как в CI (Linux/Windows, amd64/arm64). |
| [linux-debian-ubuntu.md](linux-debian-ubuntu.md) | Нативная сборка на Debian/Ubuntu (пакеты из документации движка). |
| [linux-other.md](linux-other.md) | Arch Linux и другие дистрибутивы (что подтверждено, а что нет). |
| [linux-fedora.md](linux-fedora.md) | Fedora: официального списка пакетов нет; что известно и как собрать через контейнер. |
| [windows.md](windows.md) | Официальная кросс-сборка MinGW/Docker и статус нативного MSVC. |
| [macos.md](macos.md) | Статус macOS: официально не поддерживается. |
| [ide-vscode-luals.md](ide-vscode-luals.md) | VS Code, clangd, LuaLS/EmmyLua, отладка. |
| [troubleshooting-build.md](troubleshooting-build.md) | Типичные ошибки CMake/сборки/запуска. |

## Что выбрать

```mermaid
flowchart TD
    A["Нужен движок"] --> B{"Нужно менять C++?"}
    B -- "нет" --> C["prebuilt.md: готовый архив"]
    B -- "да" --> D{"Есть Docker/Podman?"}
    D -- "да" --> E["docker-build-v2.md"]
    D -- "нет" --> F["build-from-source.md + пакеты ОС"]
    F --> G{"ОС"}
    G -- "Debian/Ubuntu" --> H["linux-debian-ubuntu.md"]
    G -- "Arch/другая" --> I["linux-other.md"]
    G -- "Fedora" --> J["linux-fedora.md (через контейнер)"]
    G -- "Windows" --> K["windows.md"]
```

> Источники: `README.markdown` L13-L57;
> `.github/workflows/engine-build.yml`;
> `doc/site/content/development/building-without-docker.md`;
> `docker-build-v2/README.md` L1-L160. `VERIFIED_SOURCE` / `DOCUMENTED`.

## Базовые требования к сборке (сводно)

- **CMake ≥ 3.27**, **C++23** (CMake `CMAKE_CXX_STANDARD 23`), 64-bit
  x86-64 или ARM64; GCC ≥ 7 проверяется, но C++23 требует современного
  компилятора (CI использует GCC 13).
- **Git** и инициализированные **submodules** (много зависимостей
  подключается как submodule; `docker-build-v2/build.sh` проверяет
  `git submodule status --recursive`).
- Внешние библиотеки: SDL2, DevIL ≥ 1.8.0, OpenGL 3.0 (для legacy),
  Fontconfig ≥ 2.11, Freetype ≥ 2.8.1, EXPAT ≥ 2.2.5 (Linux legacy), X11
  (Xcursor), ZLIB ≥ 1.2.7, Libunwind ≥ 1.4.0 (Unix кроме OpenBSD),
  OpenAL ≥ 1.18.2 и Ogg/Vorbis ≥ 1.3.4 (при включённом звуке).
- Утилиты: `7z`/`p7zip` (сборка basecontent-архивов), `Ninja` (рекомендуется),
  `ccache` (опционально).

> Источники: `CMakeLists.txt` L1-L5, L20, L37-L44, L103-L119, L310-L317;
> `rts/CMakeLists.txt` L38, L86, L110;
> `rts/builds/legacy/CMakeLists.txt` L17-L45;
> `rts/System/Sound/CMakeLists.txt` L47-L50;
> `cont/base/CMakeLists.txt` L5-L7;
> `docker-build-v2/build.sh` (проверка submodules). `VERIFIED_SOURCE`.

См. также: [../introduction/platforms.md](../introduction/platforms.md),
[../getting-started/first-steps.md](../getting-started/first-steps.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`README.markdown L13`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L13)
- [`.github/workflows/engine-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml)
- [`doc/site/content/development/building-without-docker.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md)
- [`docker-build-v2/README.md L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/README.md#L1)
- [`docker-build-v2/build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/build.sh)
- [`CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L1)
- [`rts/CMakeLists.txt L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L38)
- [`rts/builds/legacy/CMakeLists.txt L17`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt#L17)
- [`rts/System/Sound/CMakeLists.txt L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt#L47)
- [`cont/base/CMakeLists.txt L5`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/CMakeLists.txt#L5)
