# Разработка движка Recoil

Этот раздел — практическое руководство по изменению самого движка Recoil (C++/CMake/Lua-биндинги), а не по написанию игровых модов. Он поможет выбрать точку расширения, собрать движок, добавить API/команду/тег/настройку и проверить изменение тестами.

Если вы пишете только Lua-мод, начните с [Lua и контексты выполнения](../lua/index.md) и [справочника Lua API](../lua-api/index.md); разработка движка нужна для новых возможностей API, изменения симуляции/рендеринга/сети или исправления багов.

**Предварительные знания:** C++23, CMake, базовое понимание детерминированной симуляции и Lua C API. Полезно сначала прочитать [Внутреннее устройство движка](../engine-internals/index.md) и [архитектурный обзор](../introduction/architecture-overview.md).

Версия движка в документации — **`2026.11.11`**, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (ветка `rel2611`).

## Что это такое

**Разработка движка** — это изменение кода в `rts/**`, конфигурации сборки (`CMakeLists.txt`, `rts/builds/**`) и Lua-биндингов (`rts/Lua/**`) с сохранением детерминизма, совместимости и стиля проекта. В отличие от мода, который живёт в отдельном архиве и использует уже готовый Lua API, изменение движка требует пересборки и проверки на нескольких уровнях: компиляция, unit-тесты, `synctest`/`streflop-float-test` для симуляции, ручной сценарий для UI/рендера/сети.

Раздел построен как набор пошаговых инструкций с примерами патчей (`docs/engine-development/patches/`), справочных материалов по архитектурным компромиссам и чек-листов перед отправкой изменений в upstream.

## Зачем это нужно

Представьте, что моду не хватает возможности: нужно добавить новую настройку `springsettings.cfg`, функцию `Spring.*` для Lua или поле в `WeaponDef`, либо исправить баг в pathfinding/рендере/сети. У разработчика движка есть три вопроса:

1. **Куда встроить изменение?** Варианты: Lua API (`Lua*Ctrl/Read`), тег определения (`WEAPONTAG`/`DEFTAG` или ручной разбор `LuaTable`), `CONFIG(...)`, чат-команда (`ISyncedActionExecutor`/`IUnsyncedActionExecutor`), подсистема C++ (`CEventClient`, `IPathManager`, `ISound`, ...).
2. **Как не сломать игру?** Симуляция должна оставаться детерминированной, существующий Lua API — совместимым, а изменения формата сети/демо/сохранений — согласованными с версией.
3. **Как проверить?** Собрать нужные цели, прогнать unit-тесты, для симуляции — `synctest`/`streflop-float-test`, для Lua — `check-lua`, для рендера/UI — ручной сценарий.

## Как это работает

Типичный цикл работы с движком:

```mermaid
flowchart LR
  Issue["Issue/обсуждение"] --> Branch["Форк и ветка<br/>submodules"]
  Branch --> Change["Минимальный дифф по паттернам движка"]
  Change --> Build["Сборка целей:<br/>engine-legacy / headless / dedicated / tests"]
  Build --> Test["ctest + synctest / streflop / check-lua<br/>+ ручной сценарий"]
  Test --> Docs["Doc-комментарии, changelog,<br/>Engine.FeatureSupport"]
  Docs --> PR["PR с раскрытием ИИ<br/>по AI_POLICY.md"]
```

### Быстрая навигация

| Задача | Страница |
|---|---|
| Понять структуру репозитория и цели сборки | [source-organization.md](source-organization.md) |
| Соблюдать стиль кода проекта | [coding-standards.md](coding-standards.md) |
| Собрать движок и запустить тесты | [build-and-test.md](build-and-test.md) |
| Добавить функцию Lua API | [adding-lua-api.md](adding-lua-api.md) |
| Добавить настройку `springsettings.cfg` | [adding-config-variable.md](adding-config-variable.md) |
| Добавить поле в `WeaponDef`/`UnitDef`/`FeatureDef`/`MoveDef` | [adding-definition-tag.md](adding-definition-tag.md) |
| Добавить чат-команду `/...` | [adding-game-command.md](adding-game-command.md) |
| Изменить симуляцию без desync | [modifying-simulation.md](modifying-simulation.md) |
| Изменить рендеринг (OpenGL/шейдеры) | [modifying-rendering.md](modifying-rendering.md) |
| Изменить pathfinding | [modifying-pathfinding.md](modifying-pathfinding.md) |
| Добавить unit-тест | [adding-tests.md](adding-tests.md) |
| Не сломать совместимость Lua API/модов | [backward-compatibility.md](backward-compatibility.md) |
| Подготовить PR в upstream | [preparing-upstream.md](preparing-upstream.md) |
| Понять ключевые архитектурные компромиссы | [architecture-decisions.md](architecture-decisions.md) |
| Демонстрационные патчи (не применены) | [patches/README.md](patches/README.md) |

## Практическая реализация

### Рабочий процесс (кратко)

1. **Issue/обсуждение**: для изменений в upstream сначала заведите/найдите issue (см.
   [contributing.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/contributing.md)
   — `DOCUMENTED`).
2. **Ветка и сборка**: форк/ветка от актуального `master`/релиза; инициализируйте submodules; соберите нужные
   цели (`engine-legacy`, `engine-headless`, `engine-dedicated`, `tests`).
3. **Минимальный дифф**: следуйте существующим паттернам (`CONFIG`, `DEFTAG`, `REGISTER_LUA_CFUNC`,
   `ActionExecutor`, `CEventClient`); не рефакторьте несвязанный код.
4. **Проверка**: unit-тесты (`ctest`), `synctest`/`streflop-float-test` при изменениях симуляции, ручной сценарий
   для изменений Lua/UI/рендера; CI-воркфлоу описан в [build-and-test.md](build-and-test.md).
5. **Документация и примеры**: doc-комментарии Lua (`lua-doc-extractor`), обновление `doc/site`/changelog при
   необходимости, примеры с честным статусом тестирования.
6. **PR**: опишите, что изменено, как проверено, и раскройте использование AI по правилам `AI_POLICY.md`
   ([preparing-upstream.md](preparing-upstream.md)).

### Сценарий для первого изменения

Допустим, нужна новая настройка `EnableExampleFeature` в `springsettings.cfg`:

1. Откройте [source-organization.md](source-organization.md), чтобы понять, где лежит нужный модуль (`rts/System/**` для конфигов и системных подсистем).
2. Следуйте [adding-config-variable.md](adding-config-variable.md): объявите `CONFIG(bool, EnableExampleFeature)` в `.cpp` рядом с использующей подсистемой, добавьте `.defaultValue(...)`, `.description(...)`, при необходимости `.safemodeValue/.headlessValue/.dedicatedValue`.
3. Прочитайте значение через `configHandler->GetBool("EnableExampleFeature")` в точке использования; для live-reload подпишитесь на `NotifyOnChange`.
4. Соберите по [build-and-test.md](build-and-test.md) и проверьте `spring --list-config-vars`.
5. Сверьтесь с [coding-standards.md](coding-standards.md) и [backward-compatibility.md](backward-compatibility.md), затем оформите PR по [preparing-upstream.md](preparing-upstream.md).

Для изменений симуляции аналогичный маршрут: [simulation-loop.md](../engine-internals/simulation-loop.md) → [modifying-simulation.md](modifying-simulation.md) → `synctest`/`streflop-float-test` из [build-and-test.md](build-and-test.md).

## Пример кода

Небольшой пример объявления конфигурационной переменной по существующему паттерну (`rts/System/SpringApp.cpp`, см. [adding-config-variable.md](adding-config-variable.md)):

```cpp
CONFIG(bool, EnableExampleFeature)
    .defaultValue(false)
    .safemodeValue(false)
    .headlessValue(false)
    .description("Enable the example feature (demonstration only).");
```

Чтение значения в точке инициализации/использования:

```cpp
const bool enabled = configHandler->GetBool("EnableExampleFeature");
```

Что показывает пример:

- `CONFIG(type, Name)` — макрос, регистрирующий статические метаданные (`ConfigVariableTypedMetaData`) и `ConfigVariable`; имя должно быть уникальным и регистрозависимым.
- Fluent-цепочка задаёт значения по умолчанию и для особых режимов (`safemode`, `headless`, `dedicated`), а `.description(...)` попадает в `--list-config-vars`.
- Читать значение нужно после инициализации конфига (`SpringApp::Init`/`FileSystemInitializer::PreInitializeConfigHandler`), а не в статическом инициализаторе.
- Демонстрационный патч [patches/example-add-config-variable.patch](patches/example-add-config-variable.patch) **не применялся и не собирался** (`EXPERIMENTAL`).

## Описание параметров

Таблица выбора механизма под задачу (что менять и где искать):

| Задача | Механизм/ключевой элемент | Где менять | Подробности |
|---|---|---|---|
| Новая функция Lua API | `REGISTER_LUA_CFUNC`, doc-комментарий `/*** @function ... */` | `rts/Lua/Lua*Ctrl/Read/Defs` + `PushEntries` | [adding-lua-api.md](adding-lua-api.md) |
| Новая настройка конфигурации | `CONFIG(type, Name)` + `configHandler->Get*` | `.cpp` рядом с использующей подсистемой | [adding-config-variable.md](adding-config-variable.md) |
| Новое поле определения | `WEAPONTAG`/`DEFTAG` для `WeaponDef`; ручной `LuaTable::Get*` для `UnitDef`/`FeatureDef`/`MoveDef` | `rts/Sim/**/*Def.cpp`, `Lua*Defs.cpp` | [adding-definition-tag.md](adding-definition-tag.md) |
| Новая чат-команда `/...` | `ISyncedActionExecutor` или `IUnsyncedActionExecutor`; `commandBlacklist` для server-only | `SyncedGameCommands.cpp`/`UnsyncedGameCommands.cpp` | [adding-game-command.md](adding-game-command.md) |
| Изменение симуляции | Порядок `SimFrame`, `SyncedPrimitive`, `gsRNG`, streflop | `rts/Sim/**`, `rts/Game/Game.cpp` | [modifying-simulation.md](modifying-simulation.md) |
| Изменение рендера | `CWorldDrawer`, `CSceneTarget`, `Shader::IProgramObject`, `CLoadLock` | `rts/Rendering/**`, `rts/Lua/LuaOpenGL.cpp` | [modifying-rendering.md](modifying-rendering.md) |
| Изменение pathfinding | `IPathManager`, `HAPFS::CPathManager`, `QTPFS::PathManager` | `rts/Sim/Path/**` | [modifying-pathfinding.md](modifying-pathfinding.md) |
| Новый unit-тест | Catch2 + `add_spring_test` | `test/engine/**`, `test/CMakeLists.txt` | [adding-tests.md](adding-tests.md) |

## Типичные ошибки

| Ошибка | Последствие | Как избежать/проверить |
|---|---|---|
| Изменение порядка вызовов в `SimFrame()` без проверки | Desync/несовместимость реплеев | Прочитать [simulation-loop.md](../engine-internals/simulation-loop.md), проверить `synctest`/`streflop-float-test`, понимать, что это смена версии симуляции |
| Публичный Lua API изменён «на месте» | Ломаются существующие моды | Делать изменение аддитивным, использовать `Engine.FeatureSupport`/`Script.IsEngineMinVersion`, см. [backward-compatibility.md](backward-compatibility.md) |
| Сборка падает из-за отсутствующих `rts/lib/*` | Не инициализированы submodules | `git submodule update --init --recursive`, см. [build-and-test.md](build-and-test.md) |
| `test_*` не находит символы `ThreadPool` | По умолчанию тесты собираются без `-DTHREADPOOL` | Добавить `-DTHREADPOOL` в `test_flags` теста, см. [adding-tests.md](adding-tests.md) |
| Команда/synced-функция не работает | Зарегистрирована в unsynced-контексте или не проходит права/cheat | Сверить контекст и таблицу (`PushEntries`), см. [adding-lua-api.md](adding-lua-api.md), [adding-game-command.md](adding-game-command.md) |
| Применение демонстрационного патча «как есть» | Патч не собирался и может не совпасть по контексту строк | Использовать как шаблон, адаптировать под свой checkout и собрать; см. [patches/README.md](patches/README.md) |
| Правка сгенерированных файлов документации вручную | Изменения перезапишет генератор | Менять `inventory/*`/скрипты через главного агента/генератор; см. стандарт репозитория |

## Технические подробности

### Важные ограничения

- **Не изменяйте исходники движка в рамках работы над документацией**: примеры патчей в
  `docs/engine-development/patches/` — только демонстрация, они не применялись к `/tmp/opencode/RecoilEngine` и не
  проверялись сборкой (`EXPERIMENTAL`).
- **Детерминизм**: любые изменения, влияющие на `CGame::SimFrame()`/synced Lua/порядок обновления, требуют
  проверки `SYNCCHECK`/`synctest`; см. [modifying-simulation.md](modifying-simulation.md),
  [../networking/desync.md](../networking/desync.md).
- **API-совместимость**: публичные Lua-функции/поля определений — контракт для игр; используйте
  `deprecated`/новые поля/`Engine.FeatureSupport`; см. [backward-compatibility.md](backward-compatibility.md).
- **Потоки/память**: соблюдайте правила `CLoadLock`, `for_mt`, пулов и потокобезопасности; см.
  [../multithreading/index.md](../multithreading/index.md), [../memory-management/index.md](../memory-management/index.md).
- **Проверяйте фактическую версию**: код в этом разделе соответствует тегу `2026.11.11`; `master` может отличаться
  (см. `ENGINE_VERSION.md` репозитория документации).

??? note "Внутреннее устройство движка (C++)"
    **Инварианты, которые стоит держать в голове при любом изменении:**

    - Симуляция продвигается только в `CGame::SimFrame()` (вызов из `CGame::ClientReadNet()` по `NETMSG_NEWFRAME`/`NETMSG_KEYFRAME`), а рендер — в `CGame::Draw()` в главном потоке.
    - Synced-состояние должно быть одинаковым у всех клиентов: один порядок обновлений, детерминированные RNG (`gsRNG`), FP-арифметика через streflop, никаких unsynced-данных/времени/указателей в checksum-значимых полях.
    - Lua-хэндлы не потокобезопасны; `CLuaHandle::RunCallInTraceback` останавливает GC на время вызова, а сборка мусора идёт отдельно через `L_GC`.
    - Сеть — relay-сервер (`CGameServer`) без симуляции; новый `NETMSG_*` затрагивает `NetMessageTypes.h`, `BaseNetProtocol`, `ProtocolDef`, обработчики сервера/клиента и совместимость демо.
    - Архитектурные компромиссы и их последствия собраны в [architecture-decisions.md](architecture-decisions.md).

??? info "Источники и проверка достоверности"
    Все ссылки на исходники привязаны к commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (тег `2026.11.11`).

    - `VERIFIED_SOURCE` — проверено по исходникам движка на pinned commit.
    - `DOCUMENTED` — так написано в документации/комментариях репозитория движка.
    - `EXPERIMENTAL` — демонстрационный/непроверенный материал (примеры патчей).
    - `PARTIAL` — проверено частично (например, статически, без запуска сборки/тестов).

    Основные источники: `AGENTS.md`, `contributing.md`, `AI_POLICY.md`, `coding-agents/BACKWARDS_COMPATIBILITY.md`, `coding-agents/ENGINE_PERFORMANCE.md`, `CMakeLists.txt`, `rts/**`, `test/**`, `.github/workflows/*`, `doc/site/**`.

    В рамках подготовки документации сборка, тесты и патчи не запускались; примеры патчей — `EXPERIMENTAL`; ссылки на исходники и конфигурацию — `VERIFIED_SOURCE`/`DOCUMENTED`.

## Связанные материалы

- [source-organization.md](source-organization.md) — структура репозитория и цели сборки.
- [coding-standards.md](coding-standards.md) — стиль C++/CMake и правила.
- [build-and-test.md](build-and-test.md) — сборка, CMake-опции, `ctest`, CI-проверки.
- [architecture-decisions.md](architecture-decisions.md) — ключевые компромиссы движка.
- [preparing-upstream.md](preparing-upstream.md) — политика ИИ и оформление PR.
- [../engine-internals/index.md](../engine-internals/index.md) — внутреннее устройство подсистем.
- [../configuration/engine-config.md](../configuration/engine-config.md) — справочник config variables.
- [../configuration/commands.md](../configuration/commands.md) — команды `/...`.
- [../lua/index.md](../lua/index.md), [../lua/memory-gc.md](../lua/memory-gc.md) — Lua для модов.
- [../multiplayer/guide-infrastructure.md](../multiplayer/guide-infrastructure.md) — запуск и тестирование матчей.

## Следующий шаг

[Перейти к разделу «Проекты и примеры» →](../projects/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Внутреннее устройство движка](../engine-internals/index.md){ .md-button }

[Далее: Проекты →](../projects/index.md){ .md-button .md-button--primary .lesson-next }

</div>
