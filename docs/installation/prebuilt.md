# Готовые сборки (GitHub Releases)

Официальные сборки публикуются в [GitHub Releases RecoilEngine](https://github.com/beyond-all-reason/RecoilEngine/releases). Актуальная для этой документации версия — **`2026.11.11`**, тег `2026.11.11`, коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`ENGINE_VERSION.md`).

## Какие ассеты доступны для `2026.11.11`

По данным GitHub API Releases для тега `2026.11.11` (проверено 2026-12-19):

| Ассет | Платформа | Назначение |
|---|---|---|
| `recoil_2026.11.11_amd64-linux.7z` | Linux x86-64 | Основная сборка (окно/OpenGL/звук/UI) |
| `recoil_2026.11.11_arm64-linux.7z` | Linux ARM64 | Основная сборка для ARM64 |
| `recoil_2026.11.11_amd64-windows.7z` | Windows x86-64 | Основная сборка (кросс-компиляция MinGW) |
| `recoil_2026.11.11_<platform>-tracy.7z` | каждая из трёх | Сборка с Tracy profiling (`TRACY_ENABLE=ON`) |
| `recoil_2026.11.11_<platform>-dbgsym.tar.zst` | каждая из трёх | Отдельные debug-символы (`*.dbg`), tar+zstd |

Имена формируются `docker-build-v2/scripts/package.sh` как `recoil_<git describe --abbrev=7>_<ENGINE_PLATFORM>.7z` и `...-dbgsym.tar.zst`; суффикс `-tracy` добавляется в `.github/workflows/release-build.yml` (`package-suffix: '-tracy'`). В каждом основном архиве есть `files.md5.gz` — список MD5 файлов; проверить можно из корня распакованной установки командой `zcat files.md5.gz | md5sum -c -` (см. комментарий в `package.sh`).

??? info "Источники и проверка достоверности (ассеты и метаданные GitHub)"
    - `docker-build-v2/scripts/package.sh` L7–L26; `.github/workflows/release-build.yml` (job `build-engine-tracy`); GitHub API `releases/tags/2026.11.11` (список ассетов и размеров); `ENGINE_VERSION.md` (раздел «Исследуемая версия»). Статус: `VERIFIED_SOURCE` / `DOCUMENTED` (имена ассетов получены с GitHub API на дату анализа; это не runtime-проверка движка).
    - Примечание: `doc/site/data/latest_release.json` в репозитории движка содержит устаревший снимок релиза `2025.01.6`; задача `mise run latest_release_data` обновляет его запросом к GitHub API. Для версии документации ориентируйтесь на `2026.11.11` и `ENGINE_VERSION.md`, а не на этот JSON-файл. Также GitHub API `/releases/latest` на 2026-12-19 возвращал `2026.09.03` (предыдущий релиз), тогда как тег `2026.11.11` и его ассеты уже существуют. Это особенность метаданных GitHub, не меняющая закреплённую версию документации.

## Структура архива

Установка портативная (`INSTALL_PORTABLE=ON` по умолчанию): бинарники, данные и `base/` лежат в корне распакованного каталога. В проверочном каталоге распакованной сборки `2026.11.11` (`/tmp/opencode/engine-bin`) присутствуют:

```text
engine/
├── spring                  # основной бинарник
├── spring-headless         # симуляция без рендера (Headless)
├── spring-dedicated        # сетевой релей (без симуляции)
├── pr-downloader           # утилита загрузки контента
├── libunitsync.so          # библиотека для лобби/сканеров (Windows: unitsync.dll)
├── springsettings.cfg      # пустой/начальный portable-конфиг
├── base/
│   ├── springcontent.sdz   # basecontent: gamedata-загрузчики, LuaGadgets, ...
│   ├── maphelper.sdz
│   ├── cursors.sdz
│   ├── bitmaps.sdz
│   └── spring/bitmaps.sdz
├── games/                  # сюда кладутся игры (.sd7/.sdz/.sdd)
├── maps/                   # сюда кладутся карты
├── AI/                     # AI-интерфейсы и Skirmish AI
├── LuaUI/                  # базовые LuaUI-файлы/шрифты/иконки
├── examples/Widgets/       # примеры виджетов
├── doc/                    # документация/лицензии
└── files.md5.gz            # контрольные суммы (в архиве релиза)
```

Бинарники версии: `./spring --version` → `spring version 2026.11.11`, `./spring-headless --version` → `spring-headless version 2026.11.11 (Headless)`.

??? note "Внутреннее устройство движка (C++): portable-раскладка"
    - Портативная раскладка задаётся `INSTALL_PORTABLE=ON` (`CMakeLists.txt` L125–L146, L711–L716); при ней бинарники, `base/`, `games/`, `maps/` и `LuaUI/` находятся в корне установки.
    - `DataDirLocater` распознаёт каталог как portable data-dir/write-dir, если рядом с `spring` лежат `libunitsync.so` (на Windows — `unitsync.dll`) и `springsettings.cfg` ([`DataDirLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)).
    - Источники: `CMakeLists.txt` L125–L146, L711–L716; `docker-build-v2/scripts/package.sh` L12–L26; `docker-build-v2/images_versions.sh`; runtime-каталог `/tmp/opencode/engine-bin` (структура и `--version`). Статус: `VERIFIED_SOURCE` / `VERIFIED_RUNTIME`.

## Установка и первый запуск

1. **Скачайте и распакуйте архив** своей платформы, например:

    ```bash
    7z x recoil_2026.11.11_amd64-linux.7z -o /opt/recoil-2026.11.11
    cd /opt/recoil-2026.11.11
    ```

    Не переносите только исполняемый файл: рядом должны остаться `base/` и остальные каталоги.

2. **Проверьте целостность** (если есть `files.md5.gz`):

    ```bash
    zcat files.md5.gz | md5sum -c -
    ```

3. **Положите карту и игру.** Карту — в `maps/`, игру (`.sd7`/`.sdz`/`.sdd`) — в `games/`. Готовый минимальный шаблон можно скопировать как `.sdd`:

    ```bash
    cp -r /path/to/examples/templates/minimal-game ./games/minimal-game.sdd
    ```

4. **Проверьте версию и запустите матч** без меню, указав игру и карту (и `--write-dir`, если каталог установки может быть недоступен на запись):

    ```bash
    ./spring --version
    ./spring --game "Minimal Recoil Game 0.1.0" --map "<имя карты>"
    ```

    В этой portable-раскладке `libunitsync.so` и `springsettings.cfg` лежат рядом с `spring`, поэтому каталог установки распознаётся как portable data-dir и write-dir (если доступен на запись). Если нет — задайте `--write-dir /tmp/recoil-wd`.

5. **Проверьте результат.** Ожидаемая строка версии — `spring version 2026.11.11`. После запуска откройте `infolog.txt` в write-dir (корень установки в portable-режиме) и убедитесь, что нет ошибок `Failed to load`, `missing model file` или сообщений об отсутствии игры/карты.

??? info "Источники и проверка достоверности (запуск)"
    - `rts/System/FileSystem/DataDirLocater.cpp` L391–L444, L520–L545; `rts/System/SpringApp.cpp` L704–L735; `rts/System/LogOutput.cpp` L122–L127; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L22–L105. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.
    - Команды `--version` для `spring` и `spring-headless` подтверждены runtime-проверкой официальной сборки `2026.11.11` (`VERIFIED_RUNTIME`).

## Linux: зависимости для запуска

Для запущенного основного бинарника (`spring`) нужны системные библиотеки, на которые он динамически слинкован (SDL2, OpenGL-драйвер, OpenAL и др.). В CI-документации сайта (`publish-site.yml`) для запуска сайта/утилит указаны `libsdl2-2.0-0`, `libopenal1`, `curl`; для полноценного движка также нужны драйверы OpenGL и библиотеки звука.

Если при запуске не хватает `.so`, установите соответствующие runtime-пакеты вашего дистрибутива (например, `libsdl2-2.0-0`, `libopenal1`, `libfreetype6`, `libfontconfig1`, `libgl1`, `libx11-6`, `libxcursor1`, `libunwind8`, `zlib1g`). Точный набор зависит от того, как собрана конкретная сборка; проверяйте `ldd ./spring`.

??? info "Источники и проверка достоверности (Linux runtime)"
    - `.github/workflows/publish-site.yml` L30–L35 (runtime-пакеты для сайта); CMake-зависимости: `rts/builds/legacy/CMakeLists.txt` L17–L45; `rts/System/Sound/CMakeLists.txt` L47–L50. Статус: `VERIFIED_SOURCE`; список `ldd`-зависимостей конкретного бинарника не проверялся (`UNVERIFIED`).

## Отладочные символы и Tracy

- `*-dbgsym.tar.zst` — архив файлов `*.dbg`, отделённых `split-debug-info.sh`; используется при отладке крешей (порядок подключения символов зависит от инструмента, см. [../getting-started/editor-setup.md](../getting-started/editor-setup.md)).
- `*-tracy.7z` — сборка с включённым Tracy (профилирование); подключается к Tracy GUI. Документация по профилированию: `doc/site/content/development/profiling-with-tracy.md`.

??? info "Источники и проверка достоверности (символы/Tracy)"
    - `docker-build-v2/scripts/split-debug-info.sh`; `docker-build-v2/scripts/package.sh` L23–L26; `.github/workflows/release-build.yml`; `doc/site/content/development/profiling-with-tracy.md`. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## Обновление и совместимость

- Реплеи и сохранения обычно привязаны к версии движка; не смешивайте версии без необходимости.
- Новые версии меняют API/формат archive cache; сверяйтесь с changelog и `Engine.FeatureSupport` ([../introduction/history-and-spring.md](../introduction/history-and-spring.md)).
- Для автоматизации предпочитайте закрепление конкретного тега/коммита и проверку `files.md5.gz`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `7z: command not found` / не открывается `.7z` | Не установлен 7-Zip | Установите 7-Zip/p7zip или используйте системный архиватор с поддержкой 7z |
| `./spring: Permission denied` | Нет права на исполнение | Выполните `chmod +x spring` |
| `Not a single writable data directory found!` | Каталог установки недоступен на запись, а write-dir не задан | Запустите из записываемого каталога или добавьте `--write-dir /tmp/recoil-wd` |
| Ошибка `ldd`/запуска: не найдена `.so` | Не хватает runtime-библиотек Linux | Посмотрите `ldd ./spring` и установите соответствующие пакеты дистрибутива |
| Команда `--game` не находит игру | Игра не в `games/`, нет `modinfo.lua` или не совпадает имя/версия | Проверьте `games/`, `modinfo.lua` и строку `--game "Name Version"` |
| Не распаковывается `*-dbgsym.tar.zst` | Нужна поддержка zstd/tar | Используйте `tar --zstd -xf ...` или установите `zstd` |

??? info "Источники и проверка достоверности (запуск и ошибки)"
    - `rts/System/FileSystem/DataDirLocater.cpp` L449–L490; `rts/System/SpringApp.cpp` L667–L750; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md`; `ENGINE_VERSION.md`. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`.github/workflows/release-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/release-build.yml)
    - [`doc/site/data/latest_release.json`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/data/latest_release.json)
    - [`CMakeLists.txt L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L125)
    - [`docker-build-v2/images_versions.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/images_versions.sh)
    - [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)
    - [`rts/System/SpringApp.cpp L704`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L704)
    - [`rts/System/LogOutput.cpp L122`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L122)
    - [`.github/workflows/publish-site.yml L30`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/publish-site.yml#L30)
    - [`rts/builds/legacy/CMakeLists.txt L17`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt#L17)
    - [`rts/System/Sound/CMakeLists.txt L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt#L47)
    - [`doc/site/content/development/profiling-with-tracy.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/profiling-with-tracy.md)

## Связанные материалы

- [../getting-started/first-steps.md](../getting-started/first-steps.md) — первые шаги с готовой сборкой.
- [../getting-started/cli.md](../getting-started/cli.md) — параметры командной строки.
- [../installation/build-from-source.md](build-from-source.md) — сборка из исходников.
- [../introduction/platforms.md](../introduction/platforms.md) — поддерживаемые платформы.
