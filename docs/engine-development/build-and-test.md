# Сборка и тестирование движка

Страница собирает в одном месте требования к окружению, команды CMake для целей `engine-legacy`, `engine-headless`, `engine-dedicated` и `tests`, ключевые опции сборки и способы запуска тестов/CI-проверок. Она нужна разработчику движка перед первой сборкой и при проверке изменений.

> **При подготовке этой страницы сборка и тесты не запускались** — команды ниже взяты из репозитория движка
> (`DOCUMENTED`/`VERIFIED_SOURCE` для конфигурации), а не из результатов измерений. Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Требования

- 64-битная система; поддерживаются только **x86-64** и **ARM64** (`CMakeLists.txt:100`–`:118`; в противном случае
  configure завершается ошибкой `Unsupported architecture`) ([CMakeLists.txt:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L111) — `VERIFIED_SOURCE`).
- **CMake ≥ 3.27**, **C++23**; `AGENTS.md` указывает `clang ≥ 17` или `gcc ≥ 13`; `CMakeLists.txt` проверяет
  минимальный GCC `7.0`, но C++23 требует современного компилятора.
- Submodules: `git submodule update --init --recursive`.
- Для полной сборки `spring` нужны SDL2, OpenGL (3.0+), Fontconfig, Freetype, X11/Xcursor (Unix), звук (OpenAL),
  Boost (regex для dedicated/опционально), zlib, 7zip и др.; CMake сам сообщит об отсутствии пакетов.
- Docker-путь (`docker-build-v2/build.sh`) рекомендован в `AGENTS.md` и используется CI; локально можно собирать
  CMake напрямую (`cmake -G Ninja ..`).

## 2. Быстрая сборка (без Docker)

```bash
git clone --recurse-submodules <repo> RecoilEngine
cd RecoilEngine
cmake -B build -S . -G Ninja -DCMAKE_BUILD_TYPE=RELWITHDEBINFO
cmake --build build -j"$(nproc)"
# цели:
cmake --build build --target engine-legacy      # spring
cmake --build build --target engine-headless    # spring-headless
cmake --build build --target engine-dedicated   # spring-dedicated
cmake --build build --target tests              # все test_<Name>
```

- `CMAKE_BUILD_TYPE`: `DEBUG`, `RELEASE`, `RELWITHDEBINFO` (default, `-O3 -g`), `PROFILE`; можно задать
  `CMAKE_TOOLCHAIN_FILE=docker-build-v2/images/all-linux/toolchain.cmake` и `ccache`-лаунчеры
  (`AGENTS.md` — `DOCUMENTED`).
- **Docker**: `docker-build-v2/build.sh linux` (или `windows`), `-j 8`, `--configure`, `--compile linux -t <target>`,
  `-DCMAKE_BUILD_TYPE=...`, `-DBUILD_spring-headless=OFF`, `-DTRACY_ENABLE=ON` и т.п.; результат —
  `build-<arch>-<os>/` и `build-<arch>-<os>/install/` (`AGENTS.md` — `DOCUMENTED`).
- Для сборки конкретного варианта можно отключить остальные: `-DBUILD_spring-headless=OFF`,
  `-DBUILD_spring-dedicated=OFF`, `-DBUILD_spring-legacy=OFF` (опции `add_engine_build` в
  `rts/builds/CMakeLists.txt`).

## 3. Ключевые опции CMake

| Опция | Default | Назначение | Источник |
|---|---|---|---|
| `CMAKE_CXX_STANDARD` | `23` (жёстко) | Стандарт C++ | [CMakeLists.txt:3](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L3) |
| `CMAKE_BUILD_TYPE` | `RELWITHDEBINFO` | Тип сборки | `CMakeLists.txt:73` |
| `INSTALL_PORTABLE` | `TRUE` | Портативная установка (бинарники в корне) | [CMakeLists.txt:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L22) |
| `SYNCCHECK` | `TRUE` | `-DSYNCCHECK` (обязателен для онлайн-игры) | [CMakeLists.txt:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L250) |
| `SYNC_HISTORY` | `TRUE` (форсируется) | История sync-хэшей (в `CMakeLists.txt` включена принудительно) | [CMakeLists.txt:255](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L255) |
| `SYNCDEBUG` | `FALSE` (опция в `rts/CMakeLists.txt`) | Sync debugger; требует `SYNCCHECK=TRUE` | [rts/CMakeLists.txt:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L18) |
| `ENABLE_STREFLOP` | `TRUE` | streflop (обязателен для multiplayer; без него предупреждение/десинк) | [CMakeLists.txt:440](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L440) |
| `USE_MIMALLOC` | `TRUE` | mimalloc allocator | [CMakeLists.txt:672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L672) |
| `THREADPOOL` | `TRUE` | `-DTHREADPOOL`; отключается в dedicated/тестах | [CMakeLists.txt:397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L397) |
| `NO_CREG` | `FALSE` | Отключить creg | [CMakeLists.txt:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L261) |
| `NO_SOUND` / `NO_AVI` | `FALSE` | Отключить звук/запись видео (headless/dedicated делают это сами) | [CMakeLists.txt:266](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L266) |
| `USE_ASAN` | `FALSE` | AddressSanitizer; включает `MI_TRACK_ASAN` для mimalloc | [CMakeLists.txt:284](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L284) |
| `USE_VALGRIND` | `FALSE` | Поддержка Valgrind; `MI_TRACK_VALGRIND` | [CMakeLists.txt:331](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L331) |
| `TRACY_ENABLE` | (см. `rts/lib/tracy`/docs) | Профилировщик Tracy; см. `CMakeLists.txt`/`rts` | `TRACY_ENABLE` используется в `MemoryOverride.cpp`/UI; точный default — в CMake-модулях |
| `LTO` | `FALSE` | Link Time Optimization | [CMakeLists.txt:354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L354) |
| `BUILD_TESTING` | `ON` | Собирать `test/` | [CMakeLists.txt:705](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L705) |
| `RECOIL_DETAILED_TRACY_ZONING` | `FALSE` | Доп. Tracy-зоны (осторожно: накладные расходы) | [CMakeLists.txt:301](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L301) |
| `HEADERCHECK` | — | Проверка изоляции заголовков (`test/headercheck`) | `test/AGENTS.md` |

## 4. Тесты Catch2

- Фреймворк: **Catch2** (amalgamated в `rts/lib/catch2`/`test/lib/catch2`, `#include <catch_amalgamated.hpp>`,
  собственный `main` с leak detection через `CATCH_AMALGAMATED_CUSTOM_MAIN`).
- Цели: `tests` (собрать все `test_*`), `check` (собрать `engine-headless` + тесты и запустить
  `ctest --output-on-failure -V`). Каждый тест — отдельный исполняемый файл `test_<Name>` в `<build>/test/`;
  CTest-имя — `test<Name>` (макрос `add_spring_test` вызывает `add_test(NAME test${target} COMMAND test_${target})`)
  ([test/CMakeLists.txt:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L86) — `VERIFIED_SOURCE`).
- Глобальные флаги тестов: `-DSYNCCHECK -DUNIT_TEST`, удалён `-DTHREADPOOL` по умолчанию (кроме отдельных тестов,
  например `testThreadPool` с `-DTHREADPOOL -DUNITSYNC`); частые дополнительные флаги: `-DNOT_USING_CREG`,
  `-DNOT_USING_STREFLOP`, `-DBUILDING_AI`, `-DTHREADPOOL`, `-DUNITSYNC` (`test/AGENTS.md` — `DOCUMENTED`,
  `test/CMakeLists.txt:35`).

Команды:

```bash
# из build/
cmake --build . --target tests
ctest --output-on-failure
ctest -R Float3 -V
ctest -N
cmake --build . --target check   # пересобрать и запустить всё

# напрямую (быстрее для одного теста)
./build/test/test_Float3
./build/test/test_Float3 -s
./build/test/test_Float3 "Float3"
```

Список тестовых блоков в `test/CMakeLists.txt`: `UDPListener` (отключается при `CI` env), `ILog`,
`SyncedPrimitive`, `RectangleOverlapHandler`, `DDSFloat`, `Float3`, `CameraProjection`, `Matrix44f`,
`Matrix44fRotation`, `Transform`, `SpringTime`, `BitwiseEnum`, `FileSystem`, `LuaSocketRestrictions`,
`DemoFileExtension`, `LoadSave` (условно), `UnitSync`, `ThreadPool`, `Mutex`, `PointerWarp`, `QueuedBuildOverlap`,
`Ellipsoid`, `QuadField`, `SQRT`, `ClampRad`, `EventClient`, `SerializeLuaState`, `LuaAbsIndex`, `MemPoolTypes`,
`benchmarkMemPoolTypes`, `Mimalloc` (benchmark), `DisplayTransforms` (по состоянию на `test/CMakeLists.txt`).
Некоторые тесты — бенчмарки (Google Benchmark) и не являются быстрыми unit-тестами.

## 5. Интеграционные и специальные проверки

| Проверка | Команда/где | Что делает | Источник |
|---|---|---|---|
| `test/synctest` | `spring-headless --isolation --write-dir ./bar-data startscript.txt` (см. README) | Прогон BAR-сценария с `fixedrngseed`, `luaui disable`, ожидает `synctest_synchash.json`, кадр ~2200; CI сравнивает digest на 3 платформах | [test/synctest/README.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md) — `DOCUMENTED` |
| `streflop-float-test` | `cmake -B build -S tools/sync-test -DCMAKE_BUILD_TYPE=Release -DSTREFLOP_MODE=SSE && cmake --build build --target streflop-float-test` | Проверка идентичности float-операций SSE/NEON/Soft; workflow сравнивает с эталоном | [.github/workflows/streflop-float-test.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/streflop-float-test.yml), [tools/sync-test/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/sync-test/CMakeLists.txt) — `DOCUMENTED`/`VERIFIED_SOURCE` |
| `test/validation/*.sh` | `test/validation/run.sh`, `run-client.sh`, `prepare*.sh` | Интеграционные shell-сценарии (требуют сборки/контента; при подготовке не запускались) | `test/validation` — `VERIFIED_SOURCE` (наличие) |
| `test/headercheck` | CMake `-DHEADERCHECK=ON` | Проверка самостоятельной компилируемости заголовков | [test/AGENTS.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/AGENTS.md) — `DOCUMENTED` |
| `check-lua` CI | `.github/workflows/check-lua.yml` | `lua-language-server --check` + `lua-doc-extractor-rs` для `rts/Lua/**` | [.github/workflows/check-lua.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml) — `DOCUMENTED` |
| `engine-build` CI | `.github/workflows/engine-build.yml` | Сборка `amd64-linux`, `arm64-linux`, `amd64-windows` через `docker-build-v2`, ccache/bazel-remote, упаковка | [.github/workflows/engine-build.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml) — `DOCUMENTED` |
| `tools/demotool` | `cmake --build build --target demotool` (цель `EXCLUDE_FROM_ALL`) | Разбор `.sdfz` | [tools/DemoTool/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/DemoTool/CMakeLists.txt) — `VERIFIED_SOURCE` |

## 6. Типичные ошибки сборки и тестов

| Симптом | Причина/решение | Источник |
|---|---|---|
| `Unsupported architecture` | CMake поддерживает только x86-64/ARM64 | [CMakeLists.txt:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L111) |
| Нет `rts/lib/...` исходников | Не инициализированы submodules → `git submodule update --init --recursive` | `AGENTS.md` |
| Тест `UDPListener` отсутствует в CI | Блок обёрнут в `if(NOT DEFINED ENV{CI})` | [test/CMakeLists.txt:99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L99) |
| `test_*` не находит символы `ThreadPool` | По умолчанию тесты собираются без `-DTHREADPOOL`; добавьте флаг в `add_spring_test`/`test_flags` | [test/CMakeLists.txt:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L35) |
| `lua_check`/doc-extractor ругается на Lua | Проверьте doc-комментарии `/*** @function ... */` и теги; запустите `mise run lua_check` в `doc/site` (как в workflow) | [check-lua.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml) |
| `Memory pool`/allocator падает при ASAN/Valgrind | Используйте `USE_ASAN`/`USE_VALGRIND` (включают трекинг mimalloc) и учитывайте, что статические пулы могут скрывать ошибки доступа от санитайзеров | [rts/lib/CMakeLists.txt:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L18) |
| Недостаточно памяти при сборке/линковке | `debug`-символы/`WeaponMemPool`/тесты; используйте `-j` по возможностям, `RELEASE`/`RELWITHDEBINFO`, `split-debug-info` в CI | `docker-build-v2`/workflow (DOCUMENTED) |

## 7. Статус проверки

- Команды и опции выше сверены с `CMakeLists.txt`, `test/CMakeLists.txt`, `test/AGENTS.md`, workflows
  (`VERIFIED_SOURCE` для конфигурации).
- Сборка, `ctest`, `synctest`, `streflop-float-test`, `mkdocs`/`check_docs.py` для этого раздела **не запускались**
  в рамках подготовки страницы; результаты не заявляются.

## 8. Связанные материалы

- [source-organization.md](source-organization.md) — каталоги и цели сборки крупным планом.
- [adding-tests.md](adding-tests.md) — как добавить свой Catch2-тест.
- [modifying-simulation.md](modifying-simulation.md) — проверка изменений симуляции (`synctest`, `streflop`).
- [preparing-upstream.md](preparing-upstream.md) — какие проверки нужны в PR и как их описать.
- [coding-standards.md](coding-standards.md) — стиль кода и CMake.
- [../engine-internals/entry-point-and-init.md](../engine-internals/entry-point-and-init.md) — CLI-флаги вроде `--test-creg`.

## Следующий шаг

[Добавить тест в `test/engine/**` →](adding-tests.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `AGENTS.md` (корень движка), `test/AGENTS.md`, `test/README.md`, `test/CMakeLists.txt`, `CMakeLists.txt`, `rts/CMakeLists.txt`, `rts/builds/*/CMakeLists.txt`, `docker-build-v2/build.sh`, `.github/workflows/{engine-build,synctest,check-lua,streflop-float-test}.yml`, `test/synctest/README.md`, `tools/sync-test/CMakeLists.txt`.

    Ключевые ссылки: [CMakeLists.txt:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L111), [CMakeLists.txt:3](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L3), [CMakeLists.txt:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L22), [CMakeLists.txt:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L250), [CMakeLists.txt:255](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L255), [CMakeLists.txt:440](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L440), [CMakeLists.txt:672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L672), [CMakeLists.txt:397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L397), [CMakeLists.txt:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L261), [CMakeLists.txt:266](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L266), [CMakeLists.txt:284](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L284), [CMakeLists.txt:331](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L331), [CMakeLists.txt:354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L354), [CMakeLists.txt:705](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L705), [CMakeLists.txt:301](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L301), [rts/CMakeLists.txt:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L18), [test/CMakeLists.txt:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L86), [test/CMakeLists.txt:99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L99), [test/CMakeLists.txt:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L35), [test/synctest/README.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md), [test/AGENTS.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/AGENTS.md), [.github/workflows/streflop-float-test.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/streflop-float-test.yml), [.github/workflows/check-lua.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml), [.github/workflows/engine-build.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml), [tools/DemoTool/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/DemoTool/CMakeLists.txt), [rts/lib/CMakeLists.txt:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L18).

    Статус: конфигурация CMake/тестов и команды из репозитория — `VERIFIED_SOURCE`/`DOCUMENTED`; фактическая сборка/тесты/CI не запускались (`PARTIAL` для инструкций).
