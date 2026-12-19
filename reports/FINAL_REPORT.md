# Финальный отчёт

**Проект:** русскоязычная техническая документация Recoil Engine 2026.11.11
**Репозиторий:** `/home/sergey/Recoil-Engine-Documentation-`
**Дата:** 2026-12-19
**Целевая версия:** `2026.11.11` (`rel2611`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)

## 1. Результат

Создана полная документация движка Recoil Engine, привязанная к закреплённому
релизу 2026.11.11 и проверенная по исходникам и официальному runtime-бинарнику.
Исходный репозиторий движка не изменялся.

### Документация

- **552 Markdown-страницы** в `docs/` (~929 тыс. слов), из них:
  - **118** сгенерированных справочных страниц (`scripts/generate_docs.py`):
    Lua API по контекстам и категориям, алфавитный указатель, call-out'ы,
    call-in'ы, пространства имён, константы, определения (`UnitDefs`,
    `WeaponDefs`, `FeatureDefs`, `MoveDefs`), конфигурация, команды,
    карта исходников;
  - **29** сгенерированных страниц проектов/шаблонов/S3O-примеров
    (`scripts/generate_projects_docs.py`);
  - **405** авторских страниц по всем разделам: введение, установка и сборка,
    структура проекта, Lua и контексты, юниты/оружие/снаряды/features/
    анимации, модели/S3O/текстуры/материалы, рендеринг/шейдеры, карты/
    ландшафт/коллизии/физика/движение/pathfinding, звук, экономика/
    строительство/механики/AI, Widgets/Gadgets/UI/RmlUi, Multiplayer/сеть,
    внутренности C++/потоки/память/разработка движка, производительность/
    бенчмарки, форматы/VFS/конфигурация, отладка/инструменты/миграция/
    troubleshooting/ограничения/глоссарий, tutorials, cookbook.
- **15/15** архитектурных подсистем из `inventory/engine-subsystems.json`
  имеют существующие страницы документации.
- **513** страниц содержат pinned-ссылки на исходники 2026.11.11, **478** —
  статусы достоверности, **102** — Mermaid-диаграммы.
- Сайт MkDocs Material 9.8.3 (русский язык, светлая/тёмная тема, поиск,
  Mermaid, баннер версии, Unicode-slugify для якорей) собирается в строгом
  режиме.

### Инвентаризация и генерация

- `inventory/lua-api.json`: **1674 записи** (1373 call-out, 126 методов,
  175 call-in), 1532 уникальных имени, 23 зарегистрированные функции без
  doc-комментариев, 1 doc-аномалия (`Spring.AddLightTrackingTarget`),
  403 параметра со значением по умолчанию из `luaL_opt*`.
- `inventory/constants.json`: **966** констант/полей в 17 пространствах имён.
- `inventory/unitdefs.json`: 253 Lua-поля; `weapondefs.json`: 182 тега +
  130 Lua-полей; `featuredefs.json`: 43; `movedefs.json`: 33 ключа + 14.
- `inventory/engine-config.json`: **348** переменных (347 подтверждены
  runtime `--list-config-vars`, `test` — только в `#ifdef DEBUG`).
- `inventory/commands.json`: 20 synced / 195 unsynced команд; 4 встроенных
  skirmish AI (`BARb`, `CampaignAI`, `CircuitAI`, `NullAI`).
- `inventory/file-formats.json`: 40 форматов.
- Runtime-снимки: `inventory/runtime/` (`--help`, `--version`, configs,
  weapondef tags, commands, AI-интерфейсы; `--list-ceg-classes` падает с
  segfault в 2026.11.11 — зафиксировано в `ceg-classes-error.txt`).
- Скрипты сопровождения: `build_inventory.py`, `generate_docs.py`,
  `generate_projects_docs.py`, `update_nav.py`, `validate_inventory.py`,
  `check_docs.py`, `check_examples.py`, `check_stale_docs.py`,
  `verify_source_links.py`, `generate_coverage.py`, `compare_versions.py`,
  `run_runtime_smoke.py`, `smoke_all_examples.py`, `run_audit.py`, `ci.sh`.

### Примеры и инструменты

- **2 шаблона** (`examples/templates/minimal-game`, `rts-starter`) и
  **26 практических проектов** (`examples/projects/01-hello-world` …
  `26-minimal-rts`), каждый с `README.md`, `modinfo.lua`, `gamedata/`,
  `LuaRules`/`LuaUI`, а для модельных проектов — процедурные S3O/TGA и
  `pack.sh`.
- **S3O-инструменты:** `tools/s3o/s3o.py` (reader/writer/validator),
  CLI `s3o_tool.py`, автономный C++20 `s3o_reader.cpp`, 3 примера в
  `examples/s3o/`, 24 unit-теста в `tests/test_s3o.py`.
- **Runtime smoke:** все 26 проектов и 2 шаблона прошли headless-запуск
  официальным `spring-headless` 2026.11.11 со встроенной blank-map
  (`InitBlank=1`) до состояния `finished loading and is now ingame` без
  ошибок загрузки. Сводка: `reports/runtime/examples-smoke.json`; логи:
  `reports/runtime/examples/*.log`, `reports/runtime/*-headless.log`.
  Статусы README: `VERIFIED_RUNTIME` для headless-загрузки/инициализации Lua,
  `PARTIAL` для OpenGL-рендера, HUD на экране, полного матча и баланса.
- **Runtime-факты Lua** подтверждены зондом `tests/runtime/probe-game`
  (`reports/runtime/probe-lua-facts.log`): `CallAsTeam` и `SendToUnsynced` —
  глобальные функции; `Spring.GetUnitCOBValue`/`SetUnitCOBValue` — в
  `Spring`; `require`/`package`/`dofile`/`loadfile` удалены или ограничены в
  split LuaRules; `debug` в synced пуст и т. п.
- **Бенчмарки:** методика, 10 сценариев, runner и шаблон результатов в
  `benchmarks/`; реальные числовые измерения не выдавались за выполненные.
- **Диаграммы:** 5 исходников `.mmd` и `diagrams/README.md`.

## 2. Изменённые файлы и состав репозитория

Созданы/обновлены: `docs/`, `examples/`, `benchmarks/`, `inventory/`,
`scripts/`, `tests/`, `tools/`, `diagrams/`, `reports/`,
`.github/workflows/`, `mkdocs.yml`, `overrides/`, `README.md`, `AGENTS.md`,
`ENGINE_VERSION.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `ROADMAP.md`,
`SOURCES.md`, `COVERAGE.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`,
`gpl-2.0.txt`, `pyproject.toml`, `requirements.txt`, `.gitignore`.

Коммиты и push не выполнялись (в соответствии с требованиями AGENTS.md).

## 3. Проверка

Автоматический аудит: `python3 scripts/run_audit.py --engine-dir
/tmp/opencode/RecoilEngine --mkdocs /tmp/opencode/venv/bin/mkdocs` —
`reports/AUDIT_CHECKS.md`, все шаги `rc=0`:

| Проверка | Результат |
|---|---|
| `validate_inventory.py` | OK (12 файлов, 0 предупреждений) |
| `generate_docs.py` | 118 справочных страниц |
| `generate_projects_docs.py` | 29 страниц из 26 проектов |
| `update_nav.py` | OK |
| `check_examples.py` | 26/26 проектов; Lua 305 (0 ошибок), Python 42, JSON 32 |
| `generate_coverage.py` | 552 страницы, 15/15 подсистем, runtime smoke 26/26 |
| `check_docs.py` | OK (7140 ссылок; 4 предупреждения о цитатах `TODO`/`FIXME` из исходников) |
| `check_stale_docs.py` | OK |
| `verify_source_links.py` | OK (13 352 ссылки, 12 736 проверенных диапазонов строк) |
| `unittest discover -s tests -v` | 31 тест, OK |
| `mkdocs build --strict` | OK |

Дополнительно:
- `python3 scripts/smoke_all_examples.py --engine-dir /tmp/opencode/engine-bin
  --workers 1 --timeout 35`: **26/26** проектов, `reports/runtime/examples-smoke.json`.
- Независимый аудит Agent 35 (read-only, 552 страницы, 13 474 pinned-ссылки,
  49 обязательных путей, 26+2 лога): critical-дефектов не найдено;
  замечания Major/Minor (URL-ссылки в `docs/projects/`, устаревшие фразы в
  проектах 24/26, завышенные `VERIFIED_RUNTIME` для LuaIntro/LuaMenu,
  статусы GitHub API, 4 несуществующих имени API, отсутствие pinned-ссылок в
  `projectiles/visuals.md`, неполный список нефатальных сообщений, разный
  список статусов в coverage) исправлены. Отчёт —
  `reports/AGENT_REPORTS/agent-35-audit.md`, сводка и перечень исправлений —
  `reports/AUDIT_REPORT.md`.

## 4. Ограничения

- Полноценный графический матч с реальной картой (OpenGL-рендер, HUD на
  экране, сетевые сценарии, баланс, боевые/animation-сценарии) не
  выполнялся; соответствующие разделы и примеры честно помечены `PARTIAL`/
  `UNVERIFIED`.
- Бенчмарки не измерялись на фиксированном железе; предоставлены методика и
  заготовки.
- 23 зарегистрированные Lua-функции без doc-комментариев включены в
  справочник с пометкой и требуют проверки по C++.
- `spring --list-ceg-classes` в официальном бинарнике 2026.11.11 падает с
  segfault; список CEG-классов не получен.
- 4 страницы содержат литералы `TODO`/`FIXME` как цитаты комментариев
  исходников (не заглушки документации).

Подробный перечень — `reports/KNOWN_GAPS.md`, метрики — `COVERAGE.md` и
`inventory/coverage.json`.
