# Windows: сборка и запуск

Официально поддерживаемая сборка Windows x86-64 (`amd64-windows`) в Recoil — это **кросс-компиляция MinGW-w64** в Linux-контейнере. Именно так собираются релизы (например, `recoil_2026.11.11_amd64-windows.7z`). Нативный MSVC-путь в исходниках частично поддержан, но в CI/релизах не используется.

??? info "Источники и проверка достоверности (статус Windows)"
    - `.github/workflows/engine-build.yml` (строка матрицы `target: amd64-windows`); `.github/workflows/release-build.yml`; GitHub Release `2026.11.11`; `docker-build-v2/images/amd64-windows/Dockerfile`. Статус: `VERIFIED_SOURCE`.

## 1. Официальный путь: Docker build v2 (MinGW-w64)

### Образ

`docker-build-v2/images/amd64-windows/Dockerfile` основан на Ubuntu 24.04 и устанавливает:

- `g++-mingw-w64-x86-64-posix`, `ninja-build`, `ccache`, `git`, `p7zip-full`, `binutils`, `zstd`, `pipx`;
- `cmake==3.27.*` через `pipx` (`PIPX_HOME=/opt/pipx`);
- клонирует `https://github.com/beyond-all-reason/mingwlibs64.git` и выставляет `MINGWLIBS=/build/mingwlibs64`.

Toolchain `docker-build-v2/images/amd64-windows/toolchain.cmake` задаёт:

```cmake
SET(CMAKE_SYSTEM_NAME Windows)
SET(CMAKE_C_COMPILER "x86_64-w64-mingw32-gcc-posix")
SET(CMAKE_CXX_COMPILER "x86_64-w64-mingw32-g++-posix")
SET(CMAKE_RC_COMPILER "x86_64-w64-mingw32-windres")
SET(WINDRES_BIN "x86_64-w64-mingw32-windres")
SET(CMAKE_DLLTOOL "x86_64-w64-mingw32-dlltool")
SET(DLLTOOL "x86_64-w64-mingw32-dlltool")
SET(CMAKE_CXX_FLAGS_INIT "-static-libstdc++ -static-libgcc")
SET(CMAKE_C_FLAGS_INIT "-static-libstdc++ -static-libgcc")
```

CMake при `WIN32`/`MINGW`:

- требует `Windres` и `Win32Libs` (`find_package` в `CMakeLists.txt` L315–L317);
- ищет `MINGWLIBS` (по умолчанию `./mingwlibs64` или путь из env `MINGWLIBS`; для MSVC — `./vclibs64`);
- линкует статически (`-static -static-libgcc -static-libstdc++`, `-Wl,--enable-auto-import` для MinGW);
- устанавливает DLL из `${MINGWLIBS}/dll/` в `BINDIR` (`cont/CMakeLists.txt` L42–L45).

??? note "Внутреннее устройство движка (C++): MinGW toolchain"
    - `docker-build-v2/images/amd64-windows/Dockerfile` L1–L28; `docker-build-v2/images/amd64-windows/toolchain.cmake` L1–L12; `CMakeLists.txt` L1–L5, L143–L199, L315–L317; `cont/CMakeLists.txt` L42–L45. Статус: `VERIFIED_SOURCE`.

### Сборка

На Linux-хосте (или в WSL2) с Docker/Podman:

```bash
git clone https://github.com/beyond-all-reason/RecoilEngine.git
cd RecoilEngine
git checkout 2026.11.11
git submodule update --init --recursive

# скрипт аргументы берёт из build-скрипта; см. справку
docker-build-v2/build.sh windows
```

`docker-build-v2/build.sh windows` выбирает образ `amd64-windows`, монтирует исходники и запускает конфигурацию/компиляцию в контейнере. Результат: `build-amd64-windows/install/` — готовая Windows-установка (с DLL, exe и basecontent). Упаковка релизов (`package.sh`) создаёт `recoil_<version>_amd64-windows.7z` и `...-dbgsym.tar.zst`; для Windows скрипт `build.sh` дополнительно запускает `split-debug-info.sh` (символы выносятся в `.dbg`).

Проверка артефактов после сборки:

```bash
ls build-amd64-windows/install/spring.exe \
   build-amd64-windows/install/spring-headless.exe \
   build-amd64-windows/install/unitsync.dll
```

Все три файла (и DLL рядом с ними) должны существовать; сам запуск `.exe` выполняется на Windows или через Wine/VM.

Дополнительные опции:

```bash
# только конфигурация / только компиляция
docker-build-v2/build.sh --configure windows -LH
docker-build-v2/build.sh --compile windows -t spring

# отключить AVI-запись или показать консоль (Windows-специфичные опции CMake)
docker-build-v2/build.sh windows -DNO_AVI=ON -DWINDOWS_CONSOLE=ON
```

`WINDOWS_CONSOLE` (только не-MSVC) включает видимое окно `cmd.exe` с stdout; по умолчанию `FALSE`, и MinGW-линковка идёт с `-mwindows` (`CMakeLists.txt` L270–L281). `NO_AVI` отключает встроенный AVI-рекордер.

??? info "Источники и проверка достоверности (сборка)"
    - `docker-build-v2/README.md` L53–L122; `docker-build-v2/build.sh` L150–L220 (шаг `split-debug-info.sh` для windows); `CMakeLists.txt` L270–L281; `docker-build-v2/scripts/package.sh` L7–L26. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## 2. Нативный MSVC (частично)

В `CMakeLists.txt` присутствуют ветки `if(MSVC)`:

- флаги `/bigobj`, `/utf-8`, `/Zc:__cplusplus`, определения `_ITERATOR_DEBUG_LEVEL=0`, `/arch:SSE2`, `/MP` и др.;
- отключение стандартного манифеста (`/MANIFEST:NO`);
- `engine-natvis` (NATVIS-файлы для отладчика Visual Studio);
- путь `vclibs64` для `MINGWLIBS`, если `MSVC`.

При этом:

- в CI-матрице нет MSVC-сборки (только MinGW-кросс-компиляция);
- релизных ассетов, собранных MSVC, нет;
- документация движка ссылается на внешнюю wiki-страницу «Building on MSVC» (`building-without-docker.md` L10–L14), но в самом репозитории пошаговой инструкции нет.

Поэтому MSVC-сборка — `PARTIAL`/`UNVERIFIED`: код к ней адаптирован, но официально не проверяется. Используйте MinGW-путь для гарантированного результата.

??? note "Внутреннее устройство движка (C++): MSVC и MINGWLIBS"
    - Ветки `if(MSVC)` и `vclibs64`: `CMakeLists.txt` L143–L199, L270–L281, L315–L317; внешняя wiki-ссылка: `doc/site/content/development/building-without-docker.md` L10–L14; матрица CI: `.github/workflows/engine-build.yml`.
    - Статус: `VERIFIED_SOURCE` / `PARTIAL`.

## 3. Запуск на Windows

1. Распакуйте `recoil_2026.11.11_amd64-windows.7z` (7-Zip) в каталог, например `C:\Recoil\2026.11.11`.
2. Проверьте наличие DLL в корне (пакет `mingwlibs64`/установка `cont/CMakeLists.txt` копирует их в `BINDIR`). `pr-downloader.exe`, `spring.exe`, `spring-headless.exe`, `spring-dedicated.exe`, `unitsync.dll` должны находиться рядом.
3. Каталоги данных по умолчанию на Windows (`DataDirLocater`):
   - `%USERPROFILE%\Documents\My Games\Spring`
   - `%USERPROFILE%\Documents\Spring`
   - `%ProgramData%\Spring`
   - плюс portable-каталог рядом с `spring.exe`, если рядом есть `unitsync.dll` и `springsettings.cfg` и каталог доступен на запись.
4. Игры — в `games\`, карты — в `maps\`.
5. Проверьте версию и запустите матч:

    ```bat
    spring.exe --version
    spring.exe --game "Minimal Recoil Game 0.1.0" --map "<имя карты>"
    ```

    Ожидаемо: строка `spring version ...`. При проблемах с правами/путями задайте `spring.exe --write-dir C:\temp\recoil-wd --isolation --isolation-dir C:\Recoil\2026.11.11`. После запуска откройте `infolog.txt` в write-dir.

Настройки: `springsettings.cfg` (в write-dir / рядом с бинарником), `SpringData=...` в конфиге. Пути с Unicode поддерживаются начиная с `2026.06` (см. changelog); более старые версии требовали ASCII-пути.

??? note "Внутреннее устройство движка (C++): DataDirLocater на Windows"
    - `rts/System/FileSystem/DataDirLocater.cpp` L290–L356, L391–L444, L520–L545; `rts/System/SpringApp.cpp` L474–L592, L704–L750; `cont/CMakeLists.txt` L42–L45; `CMakeLists.txt` L143–L199, L711–L716; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L22–L131; changelog `2026-06` L10. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `spring.exe` не запускается: не найдена DLL | Рядом с `.exe` нет DLL из `mingwlibs64`/неполная распаковка | Распакуйте архив целиком; проверьте `unitsync.dll` и DLL рядом с `spring.exe` |
| `--game` не находит игру | Игры нет в `games\` или не совпадает имя/версия | Скопируйте игру в `games\` и проверьте `modinfo.lua`; используйте `--isolation --isolation-dir <каталог>` |
| Нет прав на запись в каталог установки | Portable-каталог недоступен на запись | Укажите `--write-dir C:\temp\recoil-wd` |
| Консоль не видна / нет логов в окне | MinGW-сборка по умолчанию собрана с `-mwindows` | Смотрите `infolog.txt`; для консольной Windows-сборки собирайте с `-DWINDOWS_CONSOLE=ON` |
| Сборка Docker не находит mingwlibs | Неверный `MINGWLIBS` или не пересобран образ | Проверьте `docker-build-v2/images/amd64-windows/build.sh` и `MINGWLIBS`; пересоберите образ |
| MSVC-сборка не собирается | Путь MSVC не входит в CI и не проверяется | Используйте MinGW/Docker-путь |
| Долгая сборка под Windows | Исходники на нативном диске Windows вне WSL | Держите исходники в файловой системе WSL2 |

## Ограничения

- Официальная архитектура Windows — только `amd64` (x86-64); `arm64-windows` в матрице сборки отсутствует.
- Нативный запуск `docker-build-v2/build.sh` возможен из Git Bash/Cygwin или WSL (см. `docker-build-v2/README.md`); без WSL производительность сборки значительно ниже.
- Кросс-сборка не запускалась в ходе подготовки этой документации (нет Docker/WSL в среде), статус инструкции — `DOCUMENTED` / `VERIFIED_SOURCE`, но не `VERIFIED_RUNTIME` для процесса сборки.

## Технические подробности

??? note "Внутреннее устройство движка (C++): линковка и зависимости MinGW"
    - CMake при `WIN32`/`MINGW` требует `Windres` и `Win32Libs`; `MINGWLIBS` задаёт каталог `mingwlibs64` (для MSVC — `vclibs64`); линковка идёт с `-static -static-libgcc -static-libstdc++` и `-Wl,--enable-auto-import`; DLL копируются из `${MINGWLIBS}/dll/` в `BINDIR` (`CMakeLists.txt` L143–L199, L315–L317; `cont/CMakeLists.txt` L42–L45).
    - Официальная сборка Windows — кросс-компиляция MinGW-w64 в Ubuntu 24.04-контейнере (`.github/workflows/engine-build.yml`, `docker-build-v2/images/amd64-windows/Dockerfile`).
    - Статус: `VERIFIED_SOURCE`.

??? info "Источники и проверка достоверности"
    - `doc/site/content/development/building-without-docker.md` L10–L14 (ссылка на внешнюю wiki MSVC, пошаговой инструкции в репозитории нет); GitHub Release `2026.11.11`; `docker-build-v2/README.md`; `.github/workflows/engine-build.yml`. Статус: `VERIFIED_SOURCE` / `DOCUMENTED` / `PARTIAL` (MSVC).

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`.github/workflows/engine-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml)
    - [`.github/workflows/release-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/release-build.yml)
    - [`docker-build-v2/images/amd64-windows/toolchain.cmake L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images/amd64-windows/toolchain.cmake#L1)
    - [`CMakeLists.txt L315`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L315)
    - [`cont/CMakeLists.txt L42`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/CMakeLists.txt#L42)
    - [`docker-build-v2/build.sh L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/build.sh#L150)
    - [`docker-build-v2/README.md L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/README.md#L53)
    - [`doc/site/content/development/building-without-docker.md L10`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md#L10)
    - [`rts/System/FileSystem/DataDirLocater.cpp L290`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L290)
    - [`rts/System/SpringApp.cpp L474`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L474)
    - [`doc/site/content/changelogs/changelog-2026-06.markdown L10`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-06.markdown#L10)

## Связанные материалы

- [docker-build-v2.md](docker-build-v2.md) — контейнерная сборка и отладка.
- [build-from-source.md](build-from-source.md) — общие требования и CMake-опции.
- [troubleshooting-build.md](troubleshooting-build.md) — ошибки сборки и запуска.
- [../getting-started/first-steps.md](../getting-started/first-steps.md) — первые шаги на Windows.
