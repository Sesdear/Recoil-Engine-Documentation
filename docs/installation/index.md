# Установка и сборка

Если вы делаете игру, скачайте готовую сборку: компилировать Recoil для первых уроков не нужно. Сначала убедитесь, что исполняемый файл запускается из той же папки, где лежат его файлы данных.

В этом разделе описано, как получить работающий движок Recoil `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): скачать готовую сборку или собрать движок из исходников. Здесь же собраны особенности платформ, Docker-сборка, настройка IDE и разбор типичных ошибок.

## Что это такое

**Готовая сборка** — архив с уже скомпилированным движком (`spring`, `spring-headless`, `spring-dedicated`), базовыми файлами `base/` и вспомогательными библиотеками. Его достаточно распаковать и запустить.

**Сборка из исходников** — компиляция движка из репозитория RecoilEngine. Она нужна, если вы меняете C++-код, хотите отлаживать движок отладчиком или собрать собственную конфигурацию. В этом случае понадобятся CMake, компилятор с поддержкой C++23, зависимости и инициализированные git submodules.

## Зачем это нужно

Если ваша цель — **создать RTS-игру на Lua и файлах определений**, не обязательно собирать движок. Готовая сборка запускает вашу игру из `games/` и карту из `maps/`; вы редактируете Lua и `UnitDef`/`WeaponDef`, перезапускаете матч и сразу видите результат.

Сборка из исходников нужна, например, если вы хотите:

- добавить или изменить поведение движка на C++;
- собрать отладочный бинарник и подключить к нему отладчик;
- воспроизвести сборку в окружении CI (Docker build v2);
- проверить изменение в исходниках под свою ОС или архитектуру.

## Как это работает

```mermaid
flowchart TD
    A["Нужен движок Recoil 2026.11.11"] --> B{"Нужно менять C++?"}
    B -- "нет" --> C["Готовая сборка:<br/>prebuilt.md"]
    B -- "да" --> D{"Есть Docker/Podman?"}
    D -- "да" --> E["docker-build-v2.md:<br/>воспроизводимая сборка"]
    D -- "нет" --> F["build-from-source.md:<br/>нативная сборка"]
    F --> G{"ОС"}
    G -- "Debian/Ubuntu" --> H["linux-debian-ubuntu.md"]
    G -- "Arch/другая" --> I["linux-other.md"]
    G -- "Fedora" --> J["linux-fedora.md<br/>(официального списка пакетов нет)"]
    G -- "Windows" --> K["windows.md"]
    G -- "macOS" --> L["macos.md:<br/>официально не поддерживается"]
```

| Вариант | Кому подходит | Где инструкция |
|---|---|---|
| Готовая сборка GitHub Releases | Новичку, Lua-разработчику, тестировщику игры | [prebuilt.md](prebuilt.md) |
| Сборка из исходников | C++-разработчику, отладке движка | [build-from-source.md](build-from-source.md) |
| Docker build v2 | Воспроизводимой сборке как в CI; Linux/Windows, amd64/arm64 | [docker-build-v2.md](docker-build-v2.md) |
| Debian/Ubuntu | Нативной сборке с официальным списком пакетов | [linux-debian-ubuntu.md](linux-debian-ubuntu.md) |
| Arch и другие дистрибутивы | Что подтверждено для Arch, а что нет для остальных | [linux-other.md](linux-other.md) |
| Fedora | Официального списка пакетов нет; рекомендуется контейнер | [linux-fedora.md](linux-fedora.md) |
| Windows | Официальная кросс-сборка MinGW/Docker и статус MSVC | [windows.md](windows.md) |
| macOS | Статус: официально не поддерживается (`UNSUPPORTED`) | [macos.md](macos.md) |
| VS Code, clangd, LuaLS/EmmyLua | Редактору и отладке Lua/C++ | [ide-vscode-luals.md](ide-vscode-luals.md) |
| Ошибки CMake/сборки/запуска | Диагностике проблем | [troubleshooting-build.md](troubleshooting-build.md) |

Поддерживаемые платформы и статусы подробно описаны в [../introduction/platforms.md](../introduction/platforms.md). Для Recoil `2026.11.11` официально доступны Linux x86-64, Linux ARM64 и Windows x86-64; macOS официально не поддерживается.

## Практическая реализация

### Быстрый старт для новичка (готовая сборка)

1. Откройте [страницу релиза Recoil 2026.11.11](https://github.com/beyond-all-reason/RecoilEngine/releases/tag/2026.11.11) и скачайте архив своей системы, например `recoil_2026.11.11_amd64-linux.7z` или `recoil_2026.11.11_amd64-windows.7z`.
2. Распакуйте архив целиком в отдельную папку с правами на запись (7-Zip поддерживает `.7z`).
3. Проверьте версию движка:

=== "Linux"

    ```bash
    cd /path/to/recoil-2026.11.11
    chmod +x spring spring-headless spring-dedicated 2>/dev/null || true
    ./spring --version
    ./spring-headless --version
    ```

=== "Windows (PowerShell)"

    ```powershell
    cd C:\Recoil\2026.11.11
    .\spring.exe --version
    .\spring-headless.exe --version
    ```

Ожидаемый результат:

```text
spring version 2026.11.11
spring-headless version 2026.11.11 (Headless)
```

Если у вас другая сборка, строка версии будет соответствовать вашей версии. Положите карту в `maps/`, а игру (`.sd7`, `.sdz` или `.sdd`) — в `games/`; подробности и проверка целостности `files.md5.gz` описаны в [prebuilt.md](prebuilt.md).

### Быстрый старт для C++-разработчика

1. Установите зависимости и инструменты по странице своей ОС: [linux-debian-ubuntu.md](linux-debian-ubuntu.md), [linux-other.md](linux-other.md), [linux-fedora.md](linux-fedora.md) или [windows.md](windows.md).
2. Получите закреплённую версию исходников и инициализируйте submodules:

    ```bash
    git clone https://github.com/beyond-all-reason/RecoilEngine.git RecoilEngine
    cd RecoilEngine
    git checkout 2026.11.11
    git submodule update --init --recursive
    ```

3. Соберите движок нативно по [build-from-source.md](build-from-source.md) или через воспроизводимый [docker-build-v2.md](docker-build-v2.md).
4. После установки проверьте бинарники:

    ```bash
    ./install/spring --version
    ./install/spring-headless --version
    ```

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `./spring: Permission denied` | У файла нет права на исполнение (например, после распаковки) | Выполните `chmod +x spring` и повторите команду |
| Движок не запускается на macOS | macOS официально не поддерживается (`UNSUPPORTED`), готовых сборок нет | Используйте Linux-контейнер/ВМ или другую ОС; см. [macos.md](macos.md) |
| Команда `--game` не находит игру | Игра не лежит в `games/`, нет `modinfo.lua` или неверное имя/версия | Проверьте `games/`, `modinfo.lua` и строку `--game "Name Version"`; см. [prebuilt.md](prebuilt.md) |
| `CMake 3.27 or higher is required` | Слишком старый CMake | Установите CMake ≥ 3.27 |
| Ошибки синтаксиса C++23 | Компилятор не поддерживает C++23 | Установите современный GCC/Clang (в CI используется GCC 13) |
| Сборка не находит submodules | Submodules не инициализированы | Выполните `git submodule update --init --recursive` |
| Сборка basecontent падает на `SevenZip`/`7z` | Не установлен 7-Zip CLI | Установите `7z`/`p7zip`; см. [build-from-source.md](build-from-source.md) |
| `Not a single writable data directory found!` | Нет доступного write-dir | Запустите из записываемого каталога или укажите `--write-dir`; см. [troubleshooting-build.md](troubleshooting-build.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - **Сборка.** Требуется CMake ≥ 3.27 и C++23 (`CMAKE_CXX_STANDARD 23`), 64-битная архитектура x86-64 или ARM64. Официальный Docker-образ использует Ubuntu 18.04/24.04 и GCC 13 ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L1), [`docker-build-v2/images/all-linux/Dockerfile`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images/all-linux/Dockerfile)).
    - **Submodules.** CMake/скрипты используют git submodules (RmlUi, lunasvg, tracy, gflags, entt, cereal, fastgltf, simdjson, nowide, fmt, mimalloc, sse2neon, streflop, monocypher, AI- и др.); `docker-build-v2/build.sh` проверяет их синхронизацию ([`.gitmodules`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.gitmodules), [`build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/build.sh)).
    - **Зависимости CMake.** SDL2, DevIL ≥ 1.8.0, OpenGL 3.0 (legacy), Fontconfig ≥ 2.11, Freetype ≥ 2.8.1, EXPAT ≥ 2.2.5 (Linux legacy), X11/Xcursor, ZLIB ≥ 1.2.7, Libunwind ≥ 1.4.0 (Unix кроме OpenBSD), OpenAL ≥ 1.18.2 и Ogg/Vorbis ≥ 1.3.4 при включённом звуке; 7-Zip CLI для упаковки basecontent ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L310), [`rts/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L38), [`rts/builds/legacy/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt#L17), [`rts/System/Sound/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt#L47), [`cont/base/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/CMakeLists.txt#L5)).
    - **Портативная установка.** По умолчанию `INSTALL_PORTABLE=ON`: бинарники, `base/`, `games/`, `maps/` и `LuaUI/` лежат в корне установки; при `OFF` используется раскладка `bin/`, `lib/`, `share/games/spring` на Unix ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L125)).

??? info "Источники и проверка достоверности"
    - Имена релизных ассетов и структура архивов сверены с `docker-build-v2/scripts/package.sh`, `.github/workflows/release-build.yml` и GitHub API релиза `2026.11.11` (`VERIFIED_SOURCE`/`DOCUMENTED`); см. [prebuilt.md](prebuilt.md).
    - Команды `--version` подтверждены runtime-проверкой официального бинарника `2026.11.11` (`VERIFIED_RUNTIME`).
    - Перечень требований сборки сверен с `CMakeLists.txt`, `rts/CMakeLists.txt`, `rts/builds/legacy/CMakeLists.txt`, `rts/System/Sound/CMakeLists.txt` и `docker-build-v2/` (`VERIFIED_SOURCE`).
    - macOS: официальной поддержки нет (`UNSUPPORTED`); Windows: официальная сборка — кросс-компиляция MinGW-w64.

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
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

## Связанные материалы

- [../introduction/platforms.md](../introduction/platforms.md) — поддерживаемые платформы и статусы.
- [../getting-started/first-steps.md](../getting-started/first-steps.md) — первые шаги после установки.
- [prebuilt.md](prebuilt.md) · [build-from-source.md](build-from-source.md) · [docker-build-v2.md](docker-build-v2.md)
- [troubleshooting-build.md](troubleshooting-build.md) — диагностика ошибок.

## Следующий шаг

После установки движка переходите к [структуре проекта игры](../project-structure/index.md), чтобы создать свою папку игры и запустить её.

<div class="lesson-nav" markdown>

[← Первые шаги](../getting-started/first-steps.md){ .md-button }

[Далее: структура проекта →](../project-structure/index.md){ .md-button .md-button--primary .lesson-next }

</div>
