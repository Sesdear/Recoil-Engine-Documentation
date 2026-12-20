# Организация исходников и целей сборки

Страница описывает, как устроен репозиторий Recoil Engine: верхний уровень, каталоги `rts/`, варианты сборки (`spring`, `spring-headless`, `spring-dedicated`, `unitsync`, `tests`) и подмодули `rts/lib`. Она нужна разработчику движка, чтобы быстро находить нужный код и правильно выбирать цель CMake.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Команды сборки и тестов — в [build-and-test.md](build-and-test.md).

## 1. Верхний уровень репозитория движка

```text
RecoilEngine/
├── AI/                 # AI Interfaces / Skirmish AI (C++ интерфейсы/библиотеки)
├── CMakeLists.txt      # корневая конфигурация CMake (C++23, опции)
├── COPYING, LICENSE, gpl-*.txt
├── AGENTS.md           # правила для ИИ-агентов и стиль кода
├── AI_POLICY.md        # политика использования ИИ в upstream
├── contributing.md     # workflow контрибьютора
├── coding-agents/      # BACKWARDS_COMPATIBILITY.md, ENGINE_PERFORMANCE.md
├── cont/               # контент/ресурсы установки
├── doc/                # Doxygen и сайт документации (Hugo-контент в doc/site)
├── docker-build-v2/    # Docker-образы и скрипты сборки/упаковки
├── installer/          # установщик (Windows и т.п.)
├── rts/                # исходники движка (см. ниже)
├── test/               # Catch2 unit-тесты и скрипты валидации
├── tools/              # утилиты: unitsync, pr-downloader, DemoTool, sync-test, benchmark
├── Doxyfile, VERSION.template, README.markdown
└── .github/workflows/  # CI (сборка, synctest, check-lua, streflop и т.д.)
```

(`VERIFIED_SOURCE` по дереву репозитория; список подмодулей/библиотек — `rts/lib/CMakeLists.txt`.)

## 2. Каталог `rts/`

| Каталог | Назначение | Ключевые точки входа |
|---|---|---|
| `rts/System/` | Ядро системы: `Main.cpp`, `SpringApp.*`, конфиг (`Config/`), файловая система/VFS (`FileSystem/`), потоки (`Threading/`, `Platform/`), сеть (`Net/`), логи (`Log/`), время (`Misc/SpringTime.*`), синхронизация (`Sync/`), звук (`Sound/`), загрузка/сохранение (`LoadSave/`), input (`Input/`) | `Main.cpp:83`, `SpringApp.cpp:243` |
| `rts/Game/` | Игровые контроллеры и логика: `Game.cpp`, `PreGame.cpp`, `LoadScreen.cpp`, `GameController.*`, `GameSetup.*`, игроки/команды/UI (`Players/`, `UI/`), команды (`SyncedGameCommands.*`, `UnsyncedGameCommands.*`) | `GameController.h:15`, `Game.h:23` |
| `rts/Sim/` | Детерминированная симуляция: `Misc` (GlobalSynced, TeamHandler, LosHandler, QuadField, DefinitionTag, ModInfo...), `Units` (Unit, UnitHandler, UnitDef, CommandAI, Scripts), `Features`, `Projectiles`, `Weapons`, `MoveTypes`, `Path` (HAPFS/QTPFS), `Objects`, `Ecs` | `Game.cpp:1741` (`SimFrame`) |
| `rts/Rendering/` | OpenGL-рендеринг: `WorldDrawer`, `GlobalRendering`, `GL/` (SceneTarget, FBO, VAO/VBO, `glVRAMTracker`), `Shaders/`, `Models/`, `Units/`, `Features/`, `Env/` (Sky, Water, Particles, Grass), `Map/`, `Textures/`, `Fonts/`, `HUDDrawer`, `CommandDrawer`, `ShadowHandler` | `WorldDrawer.cpp:302` |
| `rts/Lua/` | Lua-биндинги и хэндлы: `LuaHandle*`, `LuaRules/Gaia/UI/Menu/Intro`, `Lua*Ctrl/Read/Defs/Const*`, `LuaMemPool*`, `LuaParser`, `LuaInterCall`, `LuaSyncedTable`, `LuaVFS`, `LuaOpenGL` и др. | `LuaRules.cpp:38`, `LuaHandleSynced.cpp:2462` |
| `rts/Net/` | Сервер/relay и сетевые команды: `GameServer.*`, `NetCommands.cpp`, `GameParticipant.*`, `AutohostInterface.*`, `Protocol/` | `GameServer.cpp:158`, `NetProtocol.cpp:52` |
| `rts/ExternalAI/` | Внешние Skirmish AI: `EngineOutHandler`, `SkirmishAIHandler`, `AILibraryManager`, обёртки библиотек, `Interface/` | `EngineOutHandler.h:24` |
| `rts/Map/` | Загрузка/обработка карт (`ReadMap`, `Ground`, `MapInfo`, `MapParser`, `Generation/`) | `Game.cpp:545` |
| `rts/Menu/` | Меню (`SelectMenu`, `LuaMenuController`, виджеты aGUI) | `LuaMenuController.h:9` |
| `rts/Rml/` | Интеграция RmlUi/SolLua (UI) | `RmlGui::Initialize/RenderFrame` |
| `rts/aGui/` | Старый встроенный GUI (`agui::Gui`) | `SpringApp.cpp:243` |
| `rts/build/` | CMake-модули (`rts/build/cmake/*`, `OverrideFlags.cmake` и др.) | `CMakeLists.txt` |
| `rts/lib/` | Вендорные библиотеки/сабмодули: `mimalloc`, `smmalloc`, `lua`, `streflop`, `tracy`, `asio`, `RmlUi`, `cereal`, `entt`, `fmt`, `gflags`, `glad`, `lunasvg`, `minizip`, `nowide`, `xxhash`, `luasocket`, `assimp`, `fastgltf`, `dr_mp3`, `simdjson`, `sol2`, `squish`, `SOP`, `lru`, `monocypher`, `rg-etc1`, `sse2neon`, `xsimd` и др. | `rts/lib/CMakeLists.txt` |

(`VERIFIED_SOURCE`; список `rts/lib` — фактическое содержимое каталога.)

## 3. Варианты сборки (`rts/builds`)

| Цель/бинарник | Каталог | Ключевые определения | Выход | Источник |
|---|---|---|---|---|
| `engine-legacy` → `spring` | `rts/builds/legacy` | SDL2, OpenGL, звук, все библиотеки | `spring` (в `build-dir` или `install/`) | [legacy/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt) |
| `engine-headless` → `spring-headless` | `rts/builds/headless` | `-DHEADLESS -DNO_SOUND`, `headlessStubs`, `no-sound` | `spring-headless` | [headless/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/CMakeLists.txt) |
| `engine-dedicated` → `spring-dedicated` | `rts/builds/dedicated` | `-DDEDICATED -DNOT_USING_CREG -DHEADLESS -DNO_SOUND`; удалены `THREADPOOL`, `AVI_CAPTURING`, `TRACE_SYNC`, `SYNCDEBUG` | `spring-dedicated` | [dedicated/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/CMakeLists.txt) |
| `unitsync` | `tools/unitsync` (и зависимости) | `-DUNITSYNC`, разделяемая библиотека `libunitsync`/`unitsync.dll` | `libunitsync.so`/`.dylib`/`.dll` | `AGENTS.md`, `tools/unitsync` |
| `pr-downloader` | `tools/pr-downloader` | консольный загрузчик контента | `pr-downloader` | `CMakeLists.txt`, `tools/pr-downloader` |
| `tests` | `test/` | Catch2, `add_spring_test`; `-DSYNCCHECK -DUNIT_TEST`, без `THREADPOOL` по умолчанию | `test_<Name>` в `<build>/test/` | [test/CMakeLists.txt:23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L23) |
| `check` | — | зависит от `engine-headless` и всех тестов, запускает `ctest --output-on-failure -V` | — | [test/CMakeLists.txt:82](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L82) |

`rts/builds/CMakeLists.txt` определяет функции `recoil_add_variant_library(<Variant> GameCommon)` (собирает
одинаковые INTERFACE-исходники `GameCommon` с разными директивными `define`) и
`create_engine_build_and_install_target(<variant>)` (создаёт мета-цели `spring-<variant>`,
`install-spring-<variant>`, задаёт `OUTPUT_NAME` и зависимости установки); `engine-legacy` получает
`OUTPUT_NAME "spring"`, остальные — `spring-headless`, `spring-dedicated`
([rts/builds/CMakeLists.txt:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/CMakeLists.txt#L19) — `VERIFIED_SOURCE`).

## 4. Подмодули и зависимости

- Большинство библиотек в `rts/lib/` — git submodules (см. `AGENTS.md`: `git submodule update --init --recursive`).
- `rts/lib/CMakeLists.txt` добавляет подкаталоги; `mimalloc` подключается только при `USE_MIMALLOC` (с
  `MI_OVERRIDE OFF`), `smmalloc` безусловно; `rts/CMakeLists.txt` собирает `engineCommonLibraries` и добавляет
  `mimalloc-static` при `USE_MIMALLOC` ([rts/lib/CMakeLists.txt:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L1), [rts/CMakeLists.txt:102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L102) — `VERIFIED_SOURCE`).
- Внешние зависимости (SDL2, OpenGL, Fontconfig, Freetype, X11/Xcursor, Boost regex для dedicated, asio, gflags,
  fmt, zlib, 7zip, Lua и др.) ищутся CMake-модулями; подробности — в `build-and-test.md`.

## 5. Тесты и инструменты

- `test/engine/` — Catch2-тесты (System, Sim/Misc, Game, Rendering), `test/other/` — бенчмарки/пулы,
  `test/unitsync/`, `test/synctest/` — CI-сценарий синхронности, `test/validation/` — shell-скрипты валидации,
  `test/headercheck/` — проверка изоляции заголовков (`-DHEADERCHECK=ON`), `test/tools/CompileFailTest/` —
  негативные compile-тесты. См. [adding-tests.md](adding-tests.md).
- `tools/`: `unitsync` (API/тесты/обёртки), `pr-downloader` (загрузка контента), `DemoTool` (разбор `.sdfz`),
  `sync-test` (`streflop-float-test`), `benchmark` (скрипты запуска/построения графиков), `scripts`.
- `doc/`: Doxygen-конфиг и сайт (Hugo-контент `doc/site`, включая `netcode-overview.markdown`,
  `start-script-format.md`, changelog'и). Документация пользователя в этом репозитории документации живёт отдельно
  в `docs/`.

## 6. Типичные ошибки

| Ошибка | Причина | Как исправить |
|---|---|---|
| `rts/lib/*` содержит пустые каталоги/сборка падает | Не инициализированы подмодули | `git submodule update --init --recursive` (см. `AGENTS.md`) |
| Собирается не тот бинарник/цель | Перепутаны цели `engine-legacy` (`spring`), `engine-headless`, `engine-dedicated`, `tests` | Сверьтесь с таблицей целей выше и [build-and-test.md](build-and-test.md) |
| Изменения в `HEADLESS`-коде не компилируются в `spring`/`dedicated` | Код рендера/звука не изолирован `#ifndef HEADLESS`/стабы | Проверяйте все затронутые цели, а не только `engine-legacy` |
| Не находится файл после изменения CMake | Новый `.cpp` не добавлен в соответствующий `CMakeLists.txt` | Добавьте файл в список источников нужного модуля (`rts/**/CMakeLists.txt`, `test/CMakeLists.txt`) |
| Ошибки линковки `unitsync`/`pr-downloader` | Смешаны цели инструментов и движка | Собирайте инструменты отдельными целями в `tools/`, см. [adding-tests.md](adding-tests.md), [build-and-test.md](build-and-test.md) |

## 7. Связанные материалы

- [build-and-test.md](build-and-test.md) — команды сборки, опции CMake, тесты и CI.
- [coding-standards.md](coding-standards.md) — стиль C++/CMake.
- [adding-tests.md](adding-tests.md) — где лежат тесты и как добавить тест.
- [architecture-decisions.md](architecture-decisions.md) — почему каталоги и подсистемы разделены именно так.
- [../engine-internals/index.md](../engine-internals/index.md) — карта подсистем и потоков вызовов.

## Следующий шаг

[Настроить сборку и тесты →](build-and-test.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Источники: дерево репозитория (`ls rts`, `rts/builds`, `rts/lib`, `test`, `tools`), `CMakeLists.txt`, `rts/CMakeLists.txt`, `rts/builds/CMakeLists.txt`, `rts/builds/*/CMakeLists.txt`, `AGENTS.md` (корень движка), `test/CMakeLists.txt`, `contributing.md`.

    Ключевые ссылки: [legacy/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt), [headless/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/CMakeLists.txt), [dedicated/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/CMakeLists.txt), [test/CMakeLists.txt:23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L23), [test/CMakeLists.txt:82](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L82), [rts/builds/CMakeLists.txt:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/CMakeLists.txt#L19), [rts/lib/CMakeLists.txt:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L1), [rts/CMakeLists.txt:102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L102).

    Статус: дерево, цели сборки, макросы и подмодули — `VERIFIED_SOURCE`; сборка/запуск не выполнялись.
