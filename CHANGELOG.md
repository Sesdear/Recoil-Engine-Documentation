# Changelog документации

## [2026.11.11] — 2026-12-19 (переработка читаемости)

### Изменено

- Все 553 страницы документации переработаны с разделением уровней подачи:
  простое объяснение → практическое использование → Lua API → внутреннее
  устройство C++ → технические источники. Внутренние детали и длинные списки
  источников вынесены в закрытые `??? note`/`??? info` (445 страниц с
  раскрывающимися блоками).
- Индексы разделов и уроки приведены к единому стандарту; добавлены
  практические примеры, таблицы параметров, типичные ошибки, связанные
  материалы, следующий шаг и навигация `.lesson-nav` (129 страниц).
- `scripts/update_nav.py` получил логический порядок страниц
  (`PAGE_ORDER`/`SECTION_SUBDIR_ORDER`) вместо алфавитной сортировки.
- Генератор `scripts/generate_docs.py` разделил карточки Lua API на
  «Назначение», «Сигнатура», «Аргументы», «Возвращаемые значения», «Контекст
  выполнения», «Ограничения и примечания», «Практический пример», «Связанные
  функции» и закрытый блок «Технические подробности и источники»; добавлены
  проверенные уточнения к расхождениям doc-аннотаций с исходниками.
- `scripts/generate_projects_docs.py` добавил кнопки перехода между проектами
  и обучающее оформление индекса проектов.
- Улучшены светлая/тёмная темы, таблицы, горизонтальная прокрутка кода,
  раскрывающиеся блоки и мобильная вёрстка (`docs/stylesheets/extra.css`,
  `overrides/main.html`).
- `scripts/check_docs.py` проверяет отступы admonition/collapsible-блоков,
  парность код-фенсов и наличие `.lesson-nav` у учебных индексов.
- Исправлено множество фактических ошибок в Lua API, определениях, форматах,
  звуке, картах и командах; подробный перечень — в `reports/REWORK_REPORT.md`.

## [2026.11.11] — 2026-12-19

Первая комплексная версия документации Recoil Engine, привязанная к релизу
**2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, ветка
`rel2611`).

### Добавлено

- Структура репозитория, сайт MkDocs Material с тёмной/светлой темой, поиском,
  Mermaid, отображением версии движка, навигацией и CI.
- Инвентаризация исходного кода и runtime-метаданных 2026.11.11:
  `inventory/lua-api.json`, `callins.json`, `constants.json`, `unitdefs.json`,
  `weapondefs.json`, `featuredefs.json`, `movedefs.json`, `engine-config.json`,
  `commands.json`, `file-formats.json`, `engine-subsystems.json`,
  `source-files.json`, `examples.json`, `coverage.json`.
- Генератор справочников `scripts/generate_docs.py`: 118 сгенерированных
  справочных страниц Lua API, определений, конфигурации и исходников;
  `scripts/generate_projects_docs.py` — 29 страниц проектов/шаблонов/примеров
  S3O (всего 147 страниц с шапкой `AUTO-GENERATED FILE`).
- Авторские разделы: введение, установка/сборка, структура проекта, Lua-курс и
  контексты, юниты, оружие, снаряды, features, модели/S3O, текстуры, материалы,
  рендеринг, шейдеры, анимации/Unit Scripts, коллизии, физика, передвижение,
  pathfinding, карты, ландшафт, экономика, строительство, игровые механики, AI,
  UI/RmlUi, Widgets, Gadgets, звук, Multiplayer/сеть, внутренняя архитектура
  C++, многопоточность, память, производительность, бенчмарки, форматы/VFS,
  инструменты, отладка, разработка движка, миграция, ограничения, глоссарий,
  tutorials и cookbook.
- Шаблоны `examples/templates/minimal-game/` и
  `examples/templates/rts-starter/`, 26 проектов в `examples/projects/`.
- Инструменты S3O: Python reader/writer/validator, CLI, C++ reader, примеры,
  тесты; полная спецификация формата и руководство по редактору.
- Скрипты проверки и сопровождения: `check_docs.py`, `check_examples.py`,
  `validate_inventory.py`, `generate_coverage.py`, `compare_versions.py`,
  `update_nav.py`, `ci.sh`.
- Отчёты: `COVERAGE.md`, `reports/PROGRESS.md`, `reports/TASKS.md`,
  `reports/SOURCE_MAP.md`, `reports/AUDIT_REPORT.md`, `reports/KNOWN_GAPS.md`,
  `reports/FINAL_REPORT.md`, `reports/AUDIT_CHECKS.md`.
- Headless runtime smoke официальным `spring-headless` 2026.11.11:
  оба шаблона и все 26 практических проектов загружены со встроенной
  blank-map (`InitBlank=1`) до состояния `finished loading and is now ingame`
  (логи — `reports/runtime/` и `reports/runtime/examples/`, сводка —
  `reports/runtime/examples-smoke.json`).

### Известные ограничения

См. `reports/KNOWN_GAPS.md` и `COVERAGE.md`. Headless runtime smoke проверяет
загрузку и инициализацию Lua, но не OpenGL-рендер, HUD на экране и игровой
баланс на реальной карте; 23 зарегистрированные call-out функции не имеют
doc-комментариев в исходниках и помечены как требующие проверки по C++.
