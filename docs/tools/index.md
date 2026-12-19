# Инструменты Recoil Engine

Каталог подтверждённых инструментов для работы с Recoil Engine 2026.11.11
(commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Внутренние инструменты
подтверждены по исходникам/релизному бинарнику; внешние помечены отдельно и
не проверялись в этом окружении.

## Бинарники движка (входят в релиз)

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

### Полезные флаги `spring` (из `--help`, `VERIFIED_RUNTIME`)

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

## Сборочные и вспомогательные инструменты в репозитории движка

| Инструмент | Назначение | Путь | Статус/ограничения |
|---|---|---|---|
| `demotool` | Разбор `.sdfz`: `--demofile`, `--header`, `--dump`, `--stats`, `--playerstats`, `--teamstats`, `--team`, `--teamsstatcsv` | `tools/DemoTool/` | CMake-таргет `demotool` объявлен `EXCLUDE_FROM_ALL` (собирать отдельно: `cmake --build build --target demotool`); не все `NETMSG` реализованы (комментарий в `DemoTool.cpp`). В 2026.09 «DemoTool now builds again» |
| `tools/DemoTool/count.py` | Подсчёт команд между `NEWFRAME` в выводе `demotool -d` | `tools/DemoTool/count.py` | Вспомогательный Python-скрипт; не проверялся |
| `tools/benchmark/` | Устаревшие скрипты бенчмарков (`benchmark.sh`, `script_benchmark.txt`, `plot_mass.sh`) | `tools/benchmark/` | Используют флаги `--benchmark`/`--benchmarkstart`, которых нет в `--help` 2026.11.11 → **несовместимы как есть** (`PARTIAL`) |
| `tools/sync-test/` | Проверка streflop-вычислений (SSE/NEON/SOFT) и сравнение с эталонами | `tools/sync-test/` | Отдельный CMake-проект; эталоны `reference/`; не запускался |
| `tools/unitsync/` | Исходники `unitsync` и `unitsync_api.h`, тесты (`test/test.cpp`, `JavaUnitsyncTest`) | `tools/unitsync/` | C API; см. раздел ниже |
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

## `unitsync`

- Заголовок и API: [`tools/unitsync/unitsync_api.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync_api.h).
  Основные группы функций: `Init(bool isServer, int id)` / `UnInit()`,
  `GetWritableDataDirectory`, `GetDataDirectoryCount/GetDataDirectory`,
  `ProcessUnits`/`GetUnitCount`/`GetUnitName`/`GetFullUnitName`,
  `AddArchive`/`AddAllArchives`/`RemoveAllArchives`,
  `GetArchiveChecksum`/`GetArchivePath`,
  `GetMapCount/GetMapName/GetMapFileName`, `GetMapInfo/GetInfoKey/...`,
  `GetPrimaryModCount/GetPrimaryModArchive...`, `GetSideCount`,
  `GetMapOptionCount`/`GetModOptionCount`/`GetCustomOptionCount`,
  `GetOptionKey/...`, VFS-функции `OpenFileVFS`/`ReadFileVFS`/`InitFindVFS`/
  `InitDirListVFS`/`InitSubDirsVFS`, архивные `OpenArchive`/`FindFilesArchive`/
  `ReadArchiveFile`, конфиг `SetSpringConfigFile`/`GetSpringConfig*`.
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

## Инструменты сайта документации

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

## Внешние инструменты (не входят в движок)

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

## Связанные разделы

- [game-archives.md](game-archives.md)
- [model-and-map-editors.md](model-and-map-editors.md)
- [runtime-smoke.md](runtime-smoke.md) (если страница присутствует в вашей сборке)
- [../debugging/index.md](../debugging/index.md),
  [../performance/profiling.md](../performance/profiling.md)

## Источники

`inventory/runtime/help.txt`, `inventory/runtime/version.txt`,
`inventory/runtime/headless-version.txt`, `tools/CMakeLists.txt`,
`tools/DemoTool/DemoTool.cpp`, `tools/unitsync/unitsync_api.h`,
`tools/benchmark/*`, `tools/sync-test/*`, `tools/background-window-test/README.md`,
`doc/site/README.md`, `doc/site/content/docs/guides/tools.md`, `ENGINE_VERSION.md`.
Статусы: `VERIFIED_RUNTIME` — для проверенных флагов/версий; `VERIFIED_SOURCE` —
для состава инструментов; `DOCUMENTED`/`PARTIAL` — для внешних и непроверенных.
