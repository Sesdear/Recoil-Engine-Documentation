# Разработка движка Recoil

> Все ссылки на исходники привязаны к commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (тег `2026.11.11`).
> Статусы: `VERIFIED_SOURCE` — проверено по исходникам, `DOCUMENTED` — по документации/комментариям репозитория,
> `EXPERIMENTAL` — демонстрационный/непроверенный материал, `PARTIAL` — проверено частично.

## 1. Для кого этот раздел

Раздел описывает практическую разработку самого движка (C++/CMake/Lua-биндинги), а не написание игровых модов.
Если вы пишете только Lua-мод, начните с [../lua/index.md](../lua/index.md) и [../lua-api/index.md](../lua-api/index.md);
разработка движка нужна для новых возможностей API, изменения симуляции/рендеринга/сети или исправления багов.

**Предварительные знания:** C++23, CMake, базовое понимание детерминированной симуляции и Lua C API. Полезно
сначала прочитать [../engine-internals/index.md](../engine-internals/index.md) и
[../introduction/architecture-overview.md](../introduction/architecture-overview.md).

## 2. Быстрая навигация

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

## 3. Рабочий процесс (кратко)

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

## 4. Важные ограничения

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

## 5. Связанные разделы

- [../configuration/engine-config.md](../configuration/engine-config.md) — справочник config variables.
- [../configuration/commands.md](../configuration/commands.md) — команды `/...`.
- [../lua/index.md](../lua/index.md), [../lua/memory-gc.md](../lua/memory-gc.md) — Lua для модов.
- [../engine-internals/index.md](../engine-internals/index.md) — внутреннее устройство.
- [../multiplayer/guide-infrastructure.md](../multiplayer/guide-infrastructure.md) — запуск и тестирование матчей.
