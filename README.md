# Recoil Engine — Comprehensive Technical Documentation

Полная техническая документация игрового движка **Recoil Engine**, привязанная
к релизу **2026.11.11** (commit
[`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00),
ветка `rel2611`). Исходный репозиторий движка не изменяется.

Документация написана на русском языке; технические идентификаторы (классы,
функции, файлы, параметры, команды, пространства имён) сохранены в оригинальном
английском написании.

## Что внутри

- **Введение и обучение**: история, архитектура, платформы, сравнение с другими
  движками, дорожные карты изучения, установка и сборка (Linux Fedora/Debian/
  Ubuntu, Windows, Docker, VS Code + LuaLS/EmmyLua), структура игрового проекта
  и готовые шаблоны `examples/templates/`.
- **Lua**: учебный курс по Lua в контексте Recoil, все контексты выполнения
  (`LuaRules`, `LuaUI`, `LuaGaia`, `LuaMenu`, `LuaIntro`, Unit Scripts, RmlUi),
  synced/unsynced, `SYNCED`, `SendToUnsynced`, взаимодействие с C++, песочница
  и ограничения.
- **Исчерпывающий справочник Lua API**: 1674 записи (1373 call-out, 126 методов,
  175 call-in), 966 констант/полей таблиц, 88 классов, алфавитный указатель,
  контексты доступности, параметры, возвраты, значения по умолчанию из
  `luaL_opt*` (где они есть), ссылки на исходники pinned commit.
- **Определения**: `UnitDefs` (253 поля Lua-прокси), `WeaponDefs` (182 тега,
  подтверждённых `--list-def-tags`, + 130 Lua-полей), `FeatureDefs` (43),
  `MoveDefs` (33 ключа), `MapInfo`, `ModInfo`, `ModOptions`, `ModRules`,
  `CustomParams`, start scripts, `springsettings.cfg` (348 переменных, из них
  347 подтверждены runtime).
- **Подсистемы**: юниты, оружие, снаряды, features, модели и формат S3O
  (полная спецификация, Python/C++ инструменты, тесты, руководство по редактору),
  текстуры, материалы, анимации/Unit Scripts, коллизии, физика, передвижение,
  pathfinding, карты и SMF, экономика, строительство, игровые механики, AI,
  UI/RmlUi, Widgets, Gadgets, рендеринг/OpenGL/GLSL, звук, Multiplayer и
  сетевой протокол, внутренняя архитектура C++, многопоточность, память,
  производительность, бенчмарки, файловые форматы и VFS, инструменты, отладка,
  разработка движка, миграция, ограничения, глоссарий.
- **Практика**: 26 проектов в `examples/projects/`, шаблоны, cookbook, tutorial,
  Python/C++ инструменты и автоматические проверки. Оба шаблона и все 26
  проектов прошли headless runtime smoke официальным `spring-headless`
  2026.11.11 со встроенной blank-map (`InitBlank=1`); логи и сводка — в
  `reports/runtime/`. Полный графический матч с реальной картой не
  проверялся (`PARTIAL`).
- **Учебная структура**: индексы разделов и уроки построены по единому стандарту
  «что это → зачем → как работает → практическая реализация → пример → параметры →
  ошибки → технические подробности → связанные материалы → следующий шаг».
  Внутреннее устройство C++ и длинные списки источников вынесены в закрытые
  раскрывающиеся блоки, а Lua-примеры и обязательные параметры оставлены в
  основном тексте. Всего 553 страницы (406 авторских и 147 сгенерированных).
- **Сайт**: MkDocs + Material for MkDocs (тёмная/светлая тема, поиск, Mermaid,
  подсветка кода, копирование, версия движка в шапке, кнопки предыдущего и
  следующего урока).

## Быстрый старт

```bash
# 1. Python-зависимости для сайта и проверок
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt

# 2. Сборка и просмотр сайта
mkdocs serve              # http://127.0.0.1:8000
mkdocs build --strict     # строгая проверка сборки

# 3. Автоматические проверки репозитория
python3 scripts/check_docs.py
python3 scripts/check_examples.py
python3 scripts/validate_inventory.py
python3 -m unittest discover -s tests -v
```

Проверка шаблона/примера в headless-движке 2026.11.11 (встроенный генератор
пустой карты, без внешних карт):

```bash
python3 scripts/run_runtime_smoke.py \
  --engine-dir /path/to/recoil_2026.11.11_amd64-linux \
  --project-dir examples/templates/minimal-game \
  --game-type "Minimal Recoil Game 0.1.0" \
  --markers "[minimal-game] synced gadget initialized" \
            "[minimal-game] GameStart" \
            "[minimal-game] LuaUI widget initialized"
```

Логи проверок — в `reports/runtime/`.

Генерация справочников из исходников (нужен checkout движка на нужном commit):

```bash
git clone --filter=blob:none https://github.com/beyond-all-reason/RecoilEngine.git /tmp/opencode/RecoilEngine
git -C /tmp/opencode/RecoilEngine checkout 2026.11.11   # bf703434be9d504d48ccbf3d2ca5ee8f37e37d00

python3 scripts/build_inventory.py --engine-dir /tmp/opencode/RecoilEngine
python3 scripts/generate_docs.py
python3 scripts/update_nav.py
```

## Структура репозитория

```
README.md, ENGINE_VERSION.md, CONTRIBUTING.md, CHANGELOG.md, ROADMAP.md, COVERAGE.md, SOURCES.md
mkdocs.yml, pyproject.toml, requirements.txt, overrides/
docs/            — сайт документации (авторские и сгенерированные страницы)
examples/        — шаблоны, 26 практических проектов, S3O-примеры
tools/           — инструменты (S3O reader/writer/validator/editor toolkit)
benchmarks/      — воспроизводимая методика и заготовки бенчмарков
inventory/       — машинно-читаемые индексы API, конфигураций, форматов, исходников, runtime-снимки
scripts/         — извлечение инвентаризации, генерация справочников, проверки, сравнение версий
tests/           — тесты инструментов и проверок
reports/         — журнал прогресса, задач, карта источников, отчёты аудита
.github/workflows/ — CI: проверки, сборка сайта, публикация Pages
diagrams/        — дополнительные диаграммы (Mermaid-исходники)
```

## Ключевые индексы

| Файл | Содержимое |
|---|---|
| `inventory/lua-api.json` | Функции, методы, call-in'ы, классы, таблицы, контексты, параметры, возвраты, регистрации, источники |
| `inventory/callins.json` | Call-in'ы по классам + 40 call-in'ов Unit Scripts |
| `inventory/constants.json` | Константы и поля таблиц по пространствам имён |
| `inventory/unitdefs.json`, `weapondefs.json`, `featuredefs.json`, `movedefs.json` | Определения и их Lua-прокси |
| `inventory/engine-config.json` | 348 переменных конфигурации (runtime + source) |
| `inventory/commands.json` | Synced/unsynced команды (runtime 2026.11.11) |
| `inventory/source-files.json`, `engine-subsystems.json` | Карта исходников и подсистем |
| `inventory/file-formats.json` | Форматы файлов и загрузчики |
| `inventory/examples.json` | Каталог примеров и статусы тестирования |
| `inventory/coverage.json` | Метрики покрытия документации |

## Статусы достоверности

`VERIFIED_RUNTIME`, `VERIFIED_SOURCE`, `VERIFIED_TEST`, `DOCUMENTED`,
`PARTIAL`, `EXPERIMENTAL`, `DEPRECATED`, `REMOVED`, `UNSUPPORTED`.
Подробности и правила — в `CONTRIBUTING.md`. Исследуемая версия и различия с
`master` — в `ENGINE_VERSION.md`.

## Лицензия

GNU GPL v2 or later; см. `LICENSE`, `gpl-2.0.txt`, `THIRD_PARTY_NOTICES.md`.
Исходный Recoil Engine — отдельный репозиторий и не изменяется этим проектом.
