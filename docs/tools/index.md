# Инструменты Recoil Engine

В разделе описаны инструменты, с которыми вы встретитесь при разработке под
Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): бинарники релиза, утилиты
репозитория движка, внешние редакторы и профайлеры. Цель — помочь выбрать
нужный инструмент и не потратить время на устаревшие или нерабочие команды.
Состав релиза подтверждён по исходникам (`VERIFIED_SOURCE`), проверенные флаги
и версии — запуском Linux-бинарника (`VERIFIED_RUNTIME`); внешние инструменты в
этом окружении не проверялись (`PARTIAL`/`DOCUMENTED`).

## Какие инструменты есть

### Бинарники движка (входят в релиз)

Для 2026.11.11 релиз содержит `spring`, `spring-headless`, `spring-dedicated`,
`libunitsync.so` (Linux; на других платформах — соответствующие имена),
`pr-downloader` и `base/` (`ENGINE_VERSION.md`; `VERIFIED_RUNTIME` для
Linux-бинарника).

| Инструмент | Назначение | Платформы | Где | Пример | Ограничения |
|---|---|---|---|---|---|
| `spring` | Основной бинарник: рендер, симуляция, меню, реплеи, запуск start script | amd64-linux, arm64-linux, amd64-windows (матрица релиза) | Собирается из `rts/`; флаги — `inventory/runtime/help.txt` (`../../inventory/runtime/help.txt`) | `./spring startscript.txt` | `--list-ceg-classes` падает с segfault (`VERIFIED_RUNTIME`) |
| `spring-headless` | Только симуляция без рендера; виджеты работают, draw-callin'ы — no-op; нет интерактивного меню | Те же | Отдельная сборка (`HEADLESS`); справка — `inventory/runtime/help.txt` (аналогичная) | `./spring-headless --isolation --isolation-dir data startscript.txt` | Нужен start script/save/demo; для unattended-рендера используйте `--background-window` |
| `spring-dedicated` | Сетевой сервер без симуляции: ретранслирует трафик | Те же | `rts/builds/dedicated/main.cpp`; флаги — `inventory/runtime/help.txt` | `./spring-dedicated startscript.txt` | Не симулирует игру; требует `IsHost=1`; не подходит для FPS-замеров |
| `libunitsync.so` / `unitsync.dll` / `libunitsync.dylib` | C API для лобби: сканирование карт/игр/опций, VFS | Собирается из `tools/unitsync` | `tools/unitsync/unitsync_api.h` | `Init`, `GetMapCount`, `GetPrimaryModCount`, ... | Не CLI; требует инициализации/конфига; см. ниже |
| `pr-downloader` | Скачивание игр/карт/движков, проверка `.sdp` | Linux/Windows (binary) | Субмодуль `tools/pr-downloader` (репозиторий [pr-downloader](https://github.com/beyond-all-reason/pr-downloader)); бинарник в релизе | `./pr-downloader --filesystem-writepath ./data --download-map "Map Name"` | Сеть; Rapid-инфраструктура может быть недоступна (см. [game-archives.md](game-archives.md)) |

### Что выбрать под задачу

| Задача | Что использовать | Куда смотреть |
|---|---|---|
| Запустить игру и проверить рендер/UI | `spring` | [../getting-started/first-steps.md](../getting-started/first-steps.md) |
| Автоматическая проверка симуляции без карты | `spring-headless` + `scripts/run_runtime_smoke.py` | [runtime-smoke.md](runtime-smoke.md) |
| Проверить сеть/лобби без симуляции | `spring-dedicated` | [../multiplayer/index.md](../multiplayer/index.md) |
| Сканировать карты/игры из лобби или CI | `libunitsync` | раздел [`unitsync`](#unitsync) ниже |
| Разобрать реплей `.sdfz` | `demotool` (собрать отдельно) | [../file-formats/replays.md](../file-formats/replays.md) |
| Скачать игру/карту/движок | `pr-downloader` | [game-archives.md](game-archives.md) |
| Упаковать `.sd7`/`.sdz` и проверить архив | 7-Zip/zip + `spring --calc-checksum` | [game-archives.md](game-archives.md) |
| Профилировать CPU/GPU/память | `CTimeProfiler` (`/debug`), Tracy, `perf` | [../performance/profiling.md](../performance/profiling.md), [../debugging/profilers.md](../debugging/profilers.md) |
| Отладить падение C++ | GDB/LLDB, CrashHandler, ASan/Valgrind | [../debugging/cpp-crash.md](../debugging/cpp-crash.md), [../debugging/memory-leaks.md](../debugging/memory-leaks.md) |
| Отредактировать модель/карту | Blender + S3O-аддоны, Upspring, PyMapConv, SpringBoard | [model-and-map-editors.md](model-and-map-editors.md) |
| Подсказки/проверка Lua | LuaLS/EmmyLua + `recoil-lua-library` | [../lua-api/index.md](../lua-api/index.md) |
| Собрать сайт документации движка | Hugo + mise + lua-doc-extractor | раздел [«Инструменты сайта документации»](#инструменты-сайта-документации) |

## Практические команды и проверки

### Флаги `spring` (из `--help`, `VERIFIED_RUNTIME`)

- `--help`, `--version` (gflags), `--sync-version`
- `--config <file>` (эксклюзивный конфиг), `--write-dir <dir>`,
  `--isolation`, `--isolation-dir <dir>`
- `--safemode`, `--window`, `--fullscreen`, `--hidden`, `--background-window`
- `--game <name>`, `--map <name>`, `--menu <archive>`, `--name <player>`
  (подробнее — [../configuration/springsettings.md](../configuration/springsettings.md))
- `--only-local`, `--server <ip>`, `--nocolor`
- `--list-config-vars`, `--list-def-tags`, `--list-synced-commands`,
  `--list-unsynced-commands`, `--list-ai-interfaces`, `--list-skirmish-ais`
- `--calc-checksum <archive>`, `--test-creg`, `--textureatlas`,
  `--gen-fontconfig`
- **Не работает:** `--list-ceg-classes` (segfault в 2026.11.11).

`spring-dedicated` поддерживает `--config`, `--isolation`, `--isolation-dir`,
`--sleeptime <sec>`, `--list-config-vars`, `--sync-version`, `--nocolor`.
`spring-headless` имеет те же флаги, что и `spring` (кроме рендер-специфичных
эффектов; `--help` показывает тот же набор).

### Проверка версии и окружения

```bash
# Версия и sync-версия (у всех участников мультиплеера должны совпадать)
./spring --version
./spring --sync-version

# Проверить, что бинарник видит конфиг и печатает список переменных
./spring --list-config-vars | head

# Посчитать checksum архива (обновляет cache/ArchiveCache22.lua)
./spring --calc-checksum "MyGame v1.0"
```

### Проверка запуска без карты

```bash
python3 scripts/run_runtime_smoke.py \
  --engine-dir /tmp/opencode/engine-bin \
  --project-dir examples/templates/minimal-game \
  --game-type "Minimal Recoil Game 0.1.0" \
  --timeout 20 \
  --markers "[minimal-game] synced gadget initialized" \
            "[minimal-game] GameStart" \
            "[minimal-game] LuaUI widget initialized" \
            "[minimal-game] frame=0" \
  --out-log reports/runtime/minimal-game-headless.log
```

Подробнее о генераторе пустой карты и ограничениях — в
[runtime-smoke.md](runtime-smoke.md).

### Сборочные и вспомогательные инструменты репозитория

| Инструмент | Назначение | Путь | Статус/ограничения |
|---|---|---|---|
| `demotool` | Разбор `.sdfz`: `--demofile`, `--header`, `--dump`, `--stats`, `--playerstats`, `--teamstats`, `--team`, `--teamsstatcsv` | `tools/DemoTool/` | CMake-таргет `demotool` объявлен `EXCLUDE_FROM_ALL` (собирать отдельно: `cmake --build build --target demotool`); не все `NETMSG` реализованы (комментарий в `DemoTool.cpp`). В 2026.09 «DemoTool now builds again» |
| `tools/DemoTool/count.py` | Подсчёт команд между `NEWFRAME` в выводе `demotool -d` | `tools/DemoTool/count.py` | Вспомогательный Python-скрипт; не проверялся |
| `tools/benchmark/` | Устаревшие скрипты бенчмарков (`benchmark.sh`, `script_benchmark.txt`, `plot_mass.sh`) | `tools/benchmark/` | Используют флаги `--benchmark`/`--benchmarkstart`, которых нет в `--help` 2026.11.11 → **несовместимы как есть** (`PARTIAL`) |
| `tools/sync-test/` | Проверка streflop-вычислений (SSE/NEON/SOFT) и сравнение с эталонами | `tools/sync-test/` | Отдельный CMake-проект; эталоны `reference/`; не запускался |
| `tools/unitsync/` | Исходники `unitsync` и `unitsync_api.h`, тесты (`test/test.cpp`, `JavaUnitsyncTest`) | `tools/unitsync/` | C API; см. раздел [`unitsync`](#unitsync) ниже |
| `tools/background-window-test/` | Проверка поведения `--background-window` (фокус/сворачивание/окно) | `tools/background-window-test/` | Python-скрипт; Linux требует `xdotool`/`xprop` (X11); macOS не покрыт; не запускался |
| `tools/scripts/` | Набор вспомогательных скриптов | `tools/scripts/` | См. таблицу ниже; часть — legacy Python 2/Lua |
| `doc/site/` | Сборка сайта документации | `doc/site/` | Hugo + mise + lua-doc-extractor; см. ниже |
| `test/` | Catch2 unit-тесты и микробенчмарки | `test/` | `test/README.md`: `cmake .`, `make tests`, `make test`; `test/other/benchmark*` — микробенчмарки аллокаторов; не запускались |

### `tools/scripts/*` (по заголовкам файлов)

| Скрипт | Назначение | Примечание |
|---|---|---|
| `addr2line.py` | Замена hex-адресов в выводе sync debugger на `file:line` через `addr2line` | Старый Python-скрипт; зависит от формата входа |
| `cob_fixer.py` | Правка COB-скриптов после изменения формата (`#!/usr/bin/env python2`) | Python 2 |
| `memleaks_annotate.py` | Аннотация `memleaks.log` от старого mmgr | Python 2, не применим к текущему движку без портирования (см. [../debugging/memory-leaks.md](../debugging/memory-leaks.md)) |
| `log-colorizer.py` | UBB-раскраска строк IRC/lobby-логов | Python 3 |
| `scan_includes.py` | Анализ include-зависимостей C/C++ | Python 2 стиль |
| `obj2lua.lua` | Конвертация Wavefront OBJ/MTL в custom Lua-формат | Требует Lua; не проверялся |
| `lua_localizer.lua` | Локализация строк Lua-таблиц | Требует Lua |
| `param_types.lua` | Извлечение типов параметров LuaParser из C++ | Требует Lua |
| `genflags.lua` | Генерация атласа флагов | Требует Lua-модуль `gd` |
| `creg.sh`, `delpragma.sh`, `IncludeFixer.sh`, `NewlineFixer.sh`, `ExtraQualFixer.sh`, `merge.sh`, `runner.sh`, `double_to_single_precision.sed`, `changelog_to_bbcode.awk`, `fix_assimp.sh`, `make_static_libs*.sh`, `prepare_static_spring.sh`, `steam_spring.sh`, `travis_*.sh`, `fetch_TASClient.sh` | Вспомогательные/исторические скрипты сборки/разработки | Не входят в runtime; назначение менялось исторически — проверяйте перед использованием |

### `unitsync`

- Заголовок и API: [`tools/unitsync/unitsync_api.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync_api.h).
- `Init` обязателен до остальных вызовов; `Init`/`UnInit` сбрасывают VFS и
  конфиг ([`unitsync_api.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync_api.h#L60-L120)).
- `GetModOptionCount` парсит `EngineOptions.lua` + `ModOptions.lua`,
  `GetMapOptionCount` — `MapOptions.lua` карты
  ([`unitsync.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync.cpp#L1274-L1330)).
- Для Python есть внешний submodule `tools/unitsync/python` →
  [spring/pyunitsync](https://github.com/spring/pyunitsync) (в `.gitmodules`);
  в данном окружении не собирался/не проверялся.
- Ограничения: нет CLI; библиотека использует data-dir'ы/кэш движка;
  требует корректных архивов; результаты кэшируются (`ArchiveCache`).

Порядок вызовов для сканирования контента:

??? note "Внутреннее устройство движка (C++)"

    ```c
    // Псевдокод последовательности вызовов libunitsync
    Init(false, 0);                 // isServer = false, id = 0
    int mods = GetPrimaryModCount();
    // ... GetPrimaryModName(i) / ProcessUnits() / GetUnitCount() ...
    int maps = GetMapCount();
    // ... GetMapName(i) / GetMapInfo(mapName) ...
    const char* err = GetNextError();
    UnInit();
    ```

??? note "Внутреннее устройство движка (C++)"
    Основные группы функций `unitsync_api.h`: `Init(bool isServer, int id)` /
    `UnInit()`, `GetWritableDataDirectory`, `GetDataDirectoryCount/GetDataDirectory`,
    `ProcessUnits`/`GetUnitCount`/`GetUnitName`/`GetFullUnitName`,
    `AddArchive`/`AddAllArchives`/`RemoveAllArchives`,
    `GetArchiveChecksum`/`GetArchivePath`,
    `GetMapCount/GetMapName/GetMapFileName`, `GetMapInfo/GetInfoKey/...`,
    `GetPrimaryModCount/GetPrimaryModArchive...`, `GetSideCount`,
    `GetMapOptionCount`/`GetModOptionCount`/`GetCustomOptionCount`,
    `GetOptionKey/...`, VFS-функции `OpenFileVFS`/`ReadFileVFS`/`InitFindVFS`/
    `InitDirListVFS`/`InitSubDirsVFS`, архивные `OpenArchive`/`FindFilesArchive`/
    `ReadArchiveFile`, конфиг `SetSpringConfigFile`/`GetSpringConfig*`.

### Инструменты сайта документации

Из [`doc/site/README.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/README.md)
и `doc/site/mise.toml`:

- **Hugo** (тема Hextra) — генератор статического сайта; `mise run server`,
  `mise run server_full` -> `hugo server`.
- **mise** — менеджер версий/задач (`doc/site/mise.toml`).
- **lua-doc-extractor** — извлечение Lua-документации из `/*** ... */`
  комментариев (`mise run lua_pages`; `doc/site/development/documenting-lua.md`).
- **emmylua_doc_cli / LuaLS** — генерация/проверка Lua-аннотаций
  (EmmyLua/LuaLS формат; внешние ссылки:
  [lua-doc-extractor](https://github.com/rhys-vdw/lua-doc-extractor-rs),
  [LuaLS](https://luals.github.io/),
  [emmylua_doc_cli](https://github.com/EmmyLuaLs/emmylua-analyzer-rust/tree/main/crates/emmylua_doc_cli)).
- `scripts/get_release_data.sh`, `scripts/get_engine_data.sh` — получение
  данных релиза/движка для сайта (требуют сети).

### Внешние инструменты (не входят в движок)

| Инструмент | Назначение | Официальная ссылка | Примечание |
|---|---|---|---|
| Tracy | Профайлер CPU/GPU/памяти (клиент + библиотека-субмодуль) | <https://github.com/wolfpld/tracy> | Клиент должен соответствовать версии библиотеки; см. [../performance/profiling.md](../performance/profiling.md) |
| GDB / LLDB | Отладчик C++ | <https://www.sourceware.org/gdb/>, <https://lldb.llvm.org/> | Нужны debug-символы; см. [../debugging/cpp-crash.md](../debugging/cpp-crash.md) |
| `perf` | Сэмплирующий профайлер Linux | <https://perfwiki.github.io/main/> | Только Linux |
| Blender | 3D-редактор; экспорт в glTF/GLB (и др.) | <https://www.blender.org/> | Импорт/экспорт S3O — через сторонние аддоны; см. [model-and-map-editors.md](model-and-map-editors.md) |
| S3O Kit (аддон Blender) | Импорт/экспорт S3O | <https://github.com/ChrisFloofyKitsune/s3o-blender-tools> | Внешний; указан в [`doc/site/content/docs/guides/tools.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/tools.md) |
| Skeletor S3O | Анимация S3O в Blender | <https://github.com/Beherith/Skeletor_S3O> | Внешний; из того же guides/tools |
| Upspring | Редактирование/просмотр S3O | <https://github.com/techannihilation/upspring> | Внешний; из guides/tools |
| PyMapConv | Компилятор карт SMF | <https://github.com/Beherith/springrts_smf_compiler> | Внешний; из guides/tools |
| SpringBoard | Редактор карт/сценариев | <https://github.com/Spring-SpringBoard/SpringBoard-Core> | Внешний; из guides/tools |
| 7-Zip / p7zip / zip | Упаковка `.sd7`/`.sdz` | <https://www.7-zip.org/> | Для `.sd7` важен не-солидный режим; см. [game-archives.md](game-archives.md) |
| LuaLS / EmmyLua | Автодополнение/проверка Lua | <https://luals.github.io/> | Определения из `recoil-lua-library` |
| clangd / compdb | C++ LSP / compile_commands | <https://clangd.llvm.org/>, <https://github.com/Sarcasm/compdb> | Из `doc/site/content/development/building-without-docker.md` |

## Ограничения

- **Только 64-bit сборки:** 32-bit удалены в 2025.06; релизная матрица
  2026.11.11 — x86-64 Linux, arm64 Linux, x86-64 Windows.
- **`spring-headless` не рендерит:** `DrawScreen`, `gl.*`, RmlUi-окно и звук
  требуют обычного `spring`; headless подходит для симуляции и загрузки
  контента.
- **`spring-dedicated` не симулирует:** это ретранслятор сетевого трафика;
  для локальной проверки логики нужен `spring`/`spring-headless`.
- **`demotool` не собирается по умолчанию** (`EXCLUDE_FROM_ALL`) и
  поддерживает не все `NETMSG`; старые скрипты `tools/benchmark/*` несовместимы
  с флагами 2026.11.11.
- **`--list-ceg-classes` не работает** в официальном бинарнике 2026.11.11
  (segfault, exit 139, `VERIFIED_RUNTIME`).
- **`unitsync` — библиотека без CLI**, требует `Init` и корректных data-dir'ов;
  результаты сканирования кэшируются (`ArchiveCache`).
- **`pr-downloader` зависит от сети и Rapid-инфраструктуры**, которая может
  быть недоступна; новые проекты лучше распространять архивами напрямую.
- **Внешние инструменты** (Blender-аддоны, PyMapConv, SpringBoard, Upspring,
  Tracy, GDB) не поставляются с движком, их версии не проверялись в этом
  окружении (`PARTIAL`).

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| `spring: command not found` или `Permission denied` | Бинарник не в `PATH`/нет флага исполнения | Запускайте `./spring` из каталога релиза; на Linux при необходимости `chmod +x spring` |
| `spring-headless` сразу завершается | Не передан start script/save/demo | Укажите startscript или используйте `run_runtime_smoke.py` |
| `pr-downloader` не скачивает контент | Нет сети или недоступна Rapid-инфраструктура | Проверьте сеть; распространяйте `.sd7`/`.sdz` напрямую (см. [game-archives.md](game-archives.md)) |
| `demotool` не найден после сборки | Таргет `EXCLUDE_FROM_ALL` не собирается по умолчанию | `cmake --build build --target demotool` |
| `tools/benchmark/*.sh` падают на флагах | Скрипты используют отсутствующие `--benchmark`/`--benchmarkstart` | Не используйте как есть; актуальные измерения — через `/debug`/Tracy |
| `./spring --list-ceg-classes` падает (exit 139) | Известный дефект бинарника 2026.11.11 | Не используйте команду; см. список классов в контенте/документации |
| `unitsync` возвращает пустые списки | Не вызван `Init` или неверный data-dir/кэш | Вызывайте `Init` до запросов, проверяйте `GetNextError()` |
| `cob_fixer.py`/`memleaks_annotate.py` не запускаются в Python 3 | Скрипты написаны под Python 2 / старый mmgr | Не используйте без портирования |

## Связанные разделы

- [game-archives.md](game-archives.md) — упаковка архивов, `unitsync`,
  `pr-downloader`.
- [model-and-map-editors.md](model-and-map-editors.md) — редакторы моделей и
  карт.
- [runtime-smoke.md](runtime-smoke.md) — автоматическая проверка проектов в
  `spring-headless`.
- [../debugging/index.md](../debugging/index.md) — отладка и диагностика.
- [../performance/profiling.md](../performance/profiling.md) — профайлеры.
- [../file-formats/index.md](../file-formats/index.md) — форматы файлов.

??? info "Источники и проверка достоверности"
    - `inventory/runtime/help.txt`, `inventory/runtime/version.txt`,
      `inventory/runtime/headless-version.txt` — `VERIFIED_RUNTIME` для
      флагов/версий Linux-бинарника 2026.11.11.
    - `ENGINE_VERSION.md`, `tools/CMakeLists.txt`, `tools/DemoTool/DemoTool.cpp`,
      `tools/unitsync/unitsync_api.h`, `tools/unitsync/unitsync.cpp`,
      `tools/benchmark/*`, `tools/sync-test/*`,
      `tools/background-window-test/README.md`, `doc/site/README.md`,
      `doc/site/content/docs/guides/tools.md` — `VERIFIED_SOURCE` для состава
      инструментов.
    - Внешние инструменты и их ссылки — `DOCUMENTED`/`PARTIAL`: в этом
      окружении не запускались; сетевые команды `pr-downloader` и скрипты
      сайта требуют сети.

## Следующий шаг

Когда нужный инструмент выбран, переходите к практике отладки:
[../debugging/index.md](../debugging/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Форматы файлов](../file-formats/index.md){ .md-button }

[Далее: отладка и диагностика →](../debugging/index.md){ .md-button .md-button--primary .lesson-next }

</div>
