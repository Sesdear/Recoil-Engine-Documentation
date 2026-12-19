# Добавление тестов (Catch2 и CI)

Страница объясняет, где в репозитории движка лежат тесты, как добавить Catch2-тест в `test/CMakeLists.txt` и какие проверки запускать для разных типов изменений. Она нужна разработчику движка, который меняет C++-код, Lua API, симуляцию, сеть или рендер и хочет подтвердить результат.

**Сборка/тесты при подготовке этой страницы не запускались**: структура и команды сверены с `test/CMakeLists.txt`, `test/AGENTS.md` и workflow-файлами (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, версия `2026.11.11`).

## 1. Где лежат тесты

```text
test/
├── CMakeLists.txt          # регистрация тестов, макрос add_spring_test
├── AGENTS.md / README.md   # инструкции по тестам
├── engine/System/          # core: math, threading, I/O, serialization, logs, net...
├── engine/Sim/Misc/        # QuadField, Ellipsoid ...
├── engine/Game/            # CameraProjection ...
├── engine/Rendering/       # DDSFloat ...
├── lib/luasocket/          # ограничения LuaSocket
├── other/                  # Mutex, MemPoolTypes, benchmark...
├── unitsync/               # UnitSync API
├── validation/             # shell-скрипты интеграционной валидации
├── headercheck/            # проверка изоляции заголовков (-DHEADERCHECK=ON)
└── tools/CompileFailTest/  # framework для compile-fail тестов
```

- Фреймворк — **Catch2** (amalgamated, `#include <catch_amalgamated.hpp>`), собственный `main` с leak detection
  (`CATCH_AMALGAMATED_CUSTOM_MAIN`).
- Каждый тест — отдельный исполняемый файл `test_<Name>`; CTest регистрирует имя `test<Name>`.
- `test/AGENTS.md` содержит команды (`cmake --build . --target tests`, `ctest`, `cmake --build . --target check`,
  фильтры `ctest -R ... -V`, прямой запуск `./build/test/test_Float3`). `check` — «полная» цель: зависит от
  `engine-headless` и всех `test_*`, запускает `ctest --output-on-failure -V`.

## 2. Как добавить тест

1. Создайте файл в подходящем каталоге, например `test/engine/System/testMyFeature.cpp`:

   ```cpp
   #include <catch_amalgamated.hpp>
   #include "System/float3.h"

   TEST_CASE("MyFeature") {
       CHECK(1 + 1 == 2);
       SECTION("sub-case") {
           CHECK(true);
       }
   }
   ```

2. Добавьте блок в `test/CMakeLists.txt` по образцу существующих:

   ```cmake
   set(test_name MyFeature)
   set(test_src
       "${CMAKE_CURRENT_SOURCE_DIR}/engine/System/testMyFeature.cpp"
       ${test_Common_sources}
   )
   set(test_libs "")
   set(test_flags "-DNOT_USING_CREG -DNOT_USING_STREFLOP -DBUILDING_AI")
   add_spring_test(${test_name} "${test_src}" "${test_libs}" "${test_flags}")
   ```

   Макрос `add_spring_test(target sources libraries flags)` создаёт `test_${target}`, регистрирует CTest
   `test${target}` и добавляет зависимости в `tests`/`check`/`install-tests`
   ([test/CMakeLists.txt:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L86) — `VERIFIED_SOURCE`).
3. Подключите необходимые исходники движка в `test_src` (тесты компилируют нужные `.cpp` напрямую или линкуют
   библиотеки) и библиотеки в `test_libs` (например, `streflop`, `headlessStubs`, `engineSystemNet`, `7zip`,
   `${test_common_libraries}` подключаются автоматически макросом: `Tracy::TracyClient`, `Catch2`, `fmt::fmt`).
4. Если тесту нужны специальные дефайны, перечислите их в `test_flags`:
   - `-DUNIT_TEST` и `-DSYNCCHECK` уже заданы глобально для всех тестов (`test/CMakeLists.txt:35`);
   - `-DNOT_USING_CREG` — заглушки `CR_*` (по умолчанию для большинства тестов);
   - `-DNOT_USING_STREFLOP` — `<cmath>` вместо streflop;
   - `-DBUILDING_AI` — заголовки без engine-only путей (обычно вместе с двумя выше);
   - `-DTHREADPOOL` — настоящий пул (иначе stub; глобально `-DTHREADPOOL` удалён в тестах);
   - `-DUNITSYNC` — тесты, линкующие unitsync (см. `test_ThreadPool` с `-DTHREADPOOL -DUNITSYNC`).
5. Запустите:

   ```bash
   cmake --build build --target test_MyFeature
   ./build/test/test_MyFeature -s
   # или
   ctest -R MyFeature --output-on-failure
   ```

## 3. Паттерны и ограничения

- **Время**: используйте `InitSpringTime` (RAII) перед `spring_time` API, см. `test/AGENTS.md`.
  `test_SpringTime` — пример.
- **Потоки**: Catch2 не потокобезопасен; для проверок из нескольких потоков используйте мьютекс/`SAFE_CHECK`,
  как описано в `test/AGENTS.md`:
  ```cpp
  static spring::mutex m;
  #define SAFE_CHECK(expr) { std::lock_guard lk(m); CHECK(expr); }
  ```
- **Моки/заглушки**: `test/engine/System/NullGlobalConfig.cpp` (пустой `globalConfig`),
  `test/engine/System/Nullerrorhandler.cpp` (заглушка `ErrorMessageBox`).
- **Compile-fail тесты**: исходник с `#ifdef FAIL`/`-DTEST1` и регистрация через
  `spring_test_compile_fail(testName_fail1 ${test_src} "-DTEST1")` (см. `test/tools/CompileFailTest/CompileFailTest.cmake`,
  `test/AGENTS.md`).
- **Header isolation**: `-DHEADERCHECK=ON` включает `test/headercheck` (проверка, что каждый заголовок
  компилируется самостоятельно/без неявных include).
- **Google Benchmark**: `benchmarkMemPoolTypes` (см. `test/other/benchmark*.cpp`) в pinned commit **закомментирован** в `test/CMakeLists.txt` (`# add_spring_test(...)`), поэтому цель/CTest-тест по умолчанию не создаётся. `Mimalloc` (`benchmarkMimalloc.cpp`) регистрируется через `add_spring_test` как `test_Mimalloc`/`testMimalloc` и участвует в обычном `ctest`; при `USE_MIMALLOC` линкует `mimalloc-static`. Не используйте результаты бенчмарков без реального запуска.
- **Не ослабляйте проверки**: не отключайте/не переписывайте существующие тесты под свой код без обоснования
  намеренного изменения поведения; существующие тесты — поведенческий контракт (см. `AGENTS.md`).

## 4. CI и интеграционные проверки

| Workflow/скрипт | Что проверяет | Источник |
|---|---|---|
| `.github/workflows/engine-build.yml` | Сборка `amd64-linux`, `arm64-linux`, `amd64-windows` через Docker, кэш ccache, упаковка | [engine-build.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml) — `DOCUMENTED` |
| `.github/workflows/synctest.yml` | Запуск BAR `synctest` на `spring-headless` (3 платформы), сравнение `synctest_synchash.json` digest | [synctest.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/synctest.yml), [test/synctest/README.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md) — `DOCUMENTED` |
| `.github/workflows/streflop-float-test.yml` | Сборка `tools/sync-test` (`STREFLOP_MODE=SSE`), сравнение с NEON-эталоном, большие прогоны | [streflop-float-test.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/streflop-float-test.yml) — `DOCUMENTED` |
| `.github/workflows/check-lua.yml` | `lua-language-server --check` + `lua-doc-extractor` (проверка Lua-библиотеки/документации) | [check-lua.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml) — `DOCUMENTED` |
| `test/validation/*.sh` | Интеграционные shell-сценарии (`prepare.sh`, `run.sh`, `prepare-client.sh`, `run-client.sh`) | `test/validation` — `VERIFIED_SOURCE` (наличие); запуск не проверялся |
| `test/synctest` локально | `pr-downloader` → `spring-headless --isolation --write-dir ./bar-data startscript.txt` (см. README; нужен контент/сеть/CDN env) | [test/synctest/README.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md) — `DOCUMENTED` |

## 5. Что проверять при изменениях разного типа

| Изменение | Минимальные проверки |
|---|---|
| Новая/изменённая C++ функция в `System/Sim` | Unit-тест в `test/engine/**` (если возможно), сборка `tests`, `ctest -R ...` |
| Симуляция/FP/Lua synced | `synctest`/`streflop-float-test` (CI или локально), `DumpState`/sync check, ручной сценарий с разными клиентами/архитектурами |
| Lua API/биндинг | `check-lua` (lua-language-server/doc-extractor), ручной widget/гаджет, обновление `docs/lua-api`/doc-комментариев |
| Сеть/протокол | `test_UDPListener` (локально, не в CI), ручной матч/демо, проверка `NETMSG_*` размеров/версии, `DemoTool` |
| Рендер | Сборка `spring`/`spring-headless`, ручной визуальный сценарий, `test_DisplayTransforms`/`test_DDSFloat`/`test_CameraProjection` применительно |
| VFS/форматы | `test_FileSystem`, `test_DemoFileExtension`/`test_LoadSave`, `test_UnitSync`, `--calc-checksum` |

> **Статус:** структура/флаги/команды — `VERIFIED_SOURCE`/`DOCUMENTED`; результаты тестов и CI в этом окружении
> не получены (сборка не запускалась).

## 6. Типичные ошибки

| Ошибка | Последствие | Как исправить |
|---|---|---|
| Забыли `add_spring_test` в `test/CMakeLists.txt` | Файл не компилируется как тест, `ctest` его не знает | Добавьте блок с `set(test_name ...)`, `set(test_src ...)`, `set(test_libs ...)`, `set(test_flags ...)`, `add_spring_test(...)` |
| Перепутаны `test_<Name>` и CTest-имя `test<Name>` | Запуск не находит тест или запускает не тот | Цель — `test_${test_name}`, CTest-имя — `test${test_name}` (`add_spring_test`, `test/CMakeLists.txt:86`) |
| `test_*` не находит символы `ThreadPool`/зависимости | Тесты по умолчанию собираются с `remove_definitions(-DTHREADPOOL)` | Добавьте `-DTHREADPOOL` (и нужные флаги вроде `-DUNITSYNC`) в `test_flags`/`add_spring_test` |
| Тест зависит от `spring_time`, но падает/ведёт себя странно | Не вызван `InitSpringTime` (RAII) перед API времени | Инициализируйте время, как в `test_SpringTime`/`test/AGENTS.md` |
| Флаки при многопоточном тесте | Catch2 не потокобезопасен; несколько потоков пишут в один репортёр | Сериализуйте проверки мьютексом/`SAFE_CHECK`, как описано в `test/AGENTS.md` |
| Тест падает только в CI | Например, `UDPListener` отключается при `CI`; или окружение не имеет контента/сети для `synctest` | Учитывайте условия `test/CMakeLists.txt` и README; не считайте CI-конфигурацию идентичной локальной |
| Пытаются ослабить/отключить существующий тест под свой код | Нарушение поведенческого контракта | Меняйте тест только при намеренном изменении поведения с обоснованием; см. `AGENTS.md` |

## 7. Связанные материалы

- [build-and-test.md](build-and-test.md) — сборка движка, опции CMake, команды `ctest` и CI-проверки.
- [coding-standards.md](coding-standards.md) — правила оформления кода и тестов.
- [modifying-simulation.md](modifying-simulation.md) — что проверять при изменениях симуляции (`synctest`, `streflop`).
- [preparing-upstream.md](preparing-upstream.md) — какие проверки описать в PR.
- [../engine-internals/entry-point-and-init.md](../engine-internals/entry-point-and-init.md) — `--test-creg` и инициализация.

## Следующий шаг

[Подготовить изменение к отправке в upstream →](preparing-upstream.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `test/AGENTS.md`, `test/README.md`, `test/CMakeLists.txt`, `test/engine/**`, `test/other/**`, `test/headercheck/*`, `test/tools/CompileFailTest/*`, `.github/workflows/*`, `AGENTS.md` (корень движка).

    Ключевые ссылки: [test/CMakeLists.txt:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L86), [test/CMakeLists.txt:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L35), [test/CMakeLists.txt:99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/CMakeLists.txt#L99), workflow-файлы [engine-build.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml), [synctest.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/synctest.yml), [streflop-float-test.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/streflop-float-test.yml), [check-lua.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml), [test/synctest/README.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md).

    Статус: структура тестов, макрос `add_spring_test`, флаги и регистрация `Mimalloc`/`benchmarkMemPoolTypes` — `VERIFIED_SOURCE`; команды/CI — `DOCUMENTED`; запуск тестов — не выполнялся (`UNVERIFIED` для фактического прохождения).
