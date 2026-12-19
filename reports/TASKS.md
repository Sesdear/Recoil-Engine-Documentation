# Tasks

Обозначения: `[x]` выполнено, `[~]` выполняется, `[ ]` ожидает.

## Инфраструктура (главный агент)

- [x] Зафиксировать версию 2026.11.11 / commit `bf703434...` (`ENGINE_VERSION.md`).
- [x] Собрать runtime-метаданные официального бинарника в `inventory/runtime/`.
- [x] Написать `scripts/build_inventory.py` (doc-комментарии, регистрации, контексты, конфигурация, определения, команды, исходники).
- [x] Сгенерировать `inventory/*.json` (lua-api, callins, constants, unitdefs, weapondefs, featuredefs, movedefs, engine-config, commands, file-formats, engine-subsystems, source-files, runtime/).
- [x] Написать и запустить `scripts/generate_docs.py` (118 страниц) и `scripts/generate_projects_docs.py` (29 страниц).
- [x] Написать `scripts/update_nav.py`, `validate_inventory.py`, `check_docs.py`, `check_examples.py`, `generate_coverage.py`, `compare_versions.py`, `check_stale_docs.py`, `verify_source_links.py`, `run_audit.py`, `smoke_all_examples.py`, `ci.sh`.
- [x] Настроить MkDocs Material, Mermaid, тему, шапку версии, Unicode-slugify, `overrides/main.html`.
- [x] Корневые документы: `README.md`, `AGENTS.md`, `ENGINE_VERSION.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `ROADMAP.md`, `SOURCES.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `docs/index.md`.
- [x] CI workflows `.github/workflows/docs.yml`, `versioned-docs.yml`.
- [x] Сформировать `reports/*`, `COVERAGE.md`, итоговый отчёт после интеграции.
- [x] Финальная проверка, очистка временных файлов (`__pycache__` и т. п.).

## Субагенты (параллельная волна)

- [x] Agent 01–03: введение, установка/сборка, структура проекта, шаблоны (`docs/introduction`, `docs/getting-started`, `docs/installation`, `docs/project-structure`, `examples/templates`).
- [x] Agent 04: курс Lua и контексты (`docs/lua`).
- [x] Agent 11–13/16: юниты, оружие, снаряды, features, определения, анимации (`docs/units`, `docs/weapons`, `docs/projectiles`, `docs/features`, `docs/definitions/*/index.md`, `docs/animations`).
- [x] Agent 20–21/25: экономика, строительство, механики, AI (`docs/economy`, `docs/construction`, `docs/game-mechanics`, `docs/artificial-intelligence`).
- [x] Agent 14–15/23: модели/S3O/Blender, текстуры, материалы, рендеринг, шейдеры, S3O-инструменты (`docs/models`, `docs/textures`, `docs/materials`, `docs/rendering`, `docs/shaders`, `tools/s3o`, `tests/test_s3o.py`, `examples/s3o`).
- [x] Agent 17–24: карты, коллизии, физика, движение, pathfinding, звук (`docs/maps`, `docs/terrain`, `docs/collision`, `docs/physics`, `docs/movement`, `docs/pathfinding`, `docs/audio`).
- [x] Agent 22/40: Widgets, Gadgets, UI, tutorials, cookbook (`docs/widgets`, `docs/gadgets`, `docs/user-interface`, `docs/tutorials`, `docs/cookbook`).
- [x] Agent 26–28/38: Multiplayer, сеть, архитектура C++, многопоточность, память, разработка движка (`docs/multiplayer`, `docs/networking`, `docs/engine-internals`, `docs/multithreading`, `docs/memory-management`, `docs/engine-development`).
- [x] Agent 29–31/34/36–37: производительность, бенчмарки, форматы/VFS, конфигурация, отладка, инструменты, миграция, ограничения, глоссарий (`docs/performance`, `benchmarks`, `docs/file-formats`, `docs/configuration`, `docs/debugging`, `docs/tools`, `docs/migration`, `docs/troubleshooting`, `docs/limitations`, `docs/glossary`, `inventory/file-formats.json`).
- [x] Agent 32 (1): проекты 01–13 (`examples/projects/01..13`).
- [x] Agent 32 (2): проекты 14–26 (`examples/projects/14..26`).
- [x] Agent 35: независимый аудит (`reports/AGENT_REPORTS/agent-35-audit.md`).

## Интеграция и аудит

- [x] Проверить отчёты субагентов, наличие всех файлов, отсутствие конфликтов.
- [x] Исправить битые ссылки, якоря, ссылки на файлы вне `docs/`, диапазоны строк pinned-исходников.
- [x] Сгенерировать `docs/projects/index.md` и общий `examples/projects/README.md`.
- [x] Обновить статусы README 26 проектов и шаблонов после headless runtime smoke; исправить `yardmap` 2×2.
- [x] Запустить аудит и исправить найденные дефекты.
- [x] Запустить все проверки, `mkdocs build --strict`, тесты S3O.
- [x] Сформировать `COVERAGE.md`, `reports/AUDIT_REPORT.md`, `reports/AUDIT_CHECKS.md`, `KNOWN_GAPS.md`, `FINAL_REPORT.md`, `SOURCE_MAP.md`.
