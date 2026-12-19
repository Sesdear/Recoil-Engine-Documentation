# Отчёт аудита

**Дата:** 2026-12-19
**Версия:** Recoil Engine 2026.11.11 (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)

## 1. Автоматические проверки

Полный лог — `reports/AUDIT_CHECKS.md` (команда:
`python3 scripts/run_audit.py --engine-dir /tmp/opencode/RecoilEngine
--mkdocs /tmp/opencode/venv/bin/mkdocs`). Все шаги завершились с кодом `0`:

- `validate_inventory.py` — 12 файлов, 0 предупреждений;
- `generate_docs.py` — 118 справочных страниц;
- `generate_projects_docs.py` — 29 страниц проектов/шаблонов/примеров S3O;
- `update_nav.py` — навигация актуальна;
- `check_examples.py` — 26/26 проектов; Lua 305 (0 ошибок), Python 42, JSON 32;
- `generate_coverage.py` — 552 страницы, 15/15 подсистем, runtime smoke 26/26
  (26 проектов + 2 шаблона в `inventory/examples.json`), статусов — 478;
- `check_docs.py` — OK (7140 относительных ссылок; 4 предупреждения о литералах
  `TODO`/`FIXME`, являющихся цитатами комментариев исходников);
- `check_stale_docs.py` — OK;
- `unittest discover -s tests -v` — 31 тест, OK;
- `verify_source_links.py --engine-dir /tmp/opencode/RecoilEngine` — OK
  (13 352 ссылки, 12 736 проверенных диапазонов строк);
- `mkdocs build --strict` — OK.

Дополнительно:

- `scripts/smoke_all_examples.py --engine-dir /tmp/opencode/engine-bin
  --workers 1 --timeout 35` — 26/26 проектов (`reports/runtime/examples-smoke.json`);
  2/2 шаблона (`reports/runtime/minimal-game-headless.log`,
  `reports/runtime/rts-starter-headless.log`);
- зонд Lua runtime `tests/runtime/probe-game` — `reports/runtime/probe-lua-facts.log`.

## 2. Исправленные в ходе интеграции дефекты

- **Якоря кириллических заголовков:** в `mkdocs.yml` включён Unicode-slugify
  (`pymdownx.slugs.slugify(case="lower")`), алгоритм `check_docs.py` приведён в
  соответствие; устранены 25 предупреждений MkDocs о якорях/несуществующих
  относительных ссылках.
- **Диапазоны строк pinned-ссылок:** исправлены все обнаруженные выходы за
  конец файлов (57 замечаний в ходе интеграции, итог — 0 ошибок
  `verify_source_links.py`); ссылка на несуществующий файл заменена на
  фактический (`LuaRulesParams.h`, `LuaSyncedCtrl.cpp` для `LosMask`).
- **Примеры:** исправлены 26 README статусов после headless runtime smoke;
  устранён лишний `yardmap` 2×2 (`"oooo oooo"` → `"oooo"`) в проектах 14–26 и
  шаблоне `rts-starter`, повторный smoke прошёл без предупреждений
  `CreateYardMap`; сгенерирован `docs/projects/` с корректными описаниями и
  статусами; исправлена пустая страница `projects/s3o-examples.md` (добавлен
  `examples/s3o/README.md` и поддержка в генераторе).
- **Генератор проектов:** исправлен выбор первого абзаца описания, сохранение
  `snake_case` в описаниях, дублирование H1 на страницах шаблонов/S3O.
- **Покрытие:** `generate_coverage.py` учитывает `generated-projects.json`,
  корректно отражает headless runtime smoke (26/26) и ограничения (полный
  матч/рендер — 0/26), 15/15 подсистем.
- **CI/сопровождение:** в `ci.sh`, `.github/workflows/docs.yml` и
  `run_audit.py` добавлен запуск `generate_projects_docs.py`; runtime-логи
  исключены из общего игнора `.gitignore` как воспроизводимые доказательства.
- **Документы проекта:** обновлены `README.md`, `CHANGELOG.md`, `ROADMAP.md`,
  `docs/index.md`, `reports/PROGRESS.md`, `reports/TASKS.md`,
  `reports/KNOWN_GAPS.md`, `reports/runtime/README.md`, отчёты субагентов.

## 3. Независимый аудит (Agent 35)

Проведён отдельным субагентом Agent 35 (read-only выборочный аудит
достоверности, ссылок, статусов и полноты; снимок 2026-12-19 08:33).
Проверено 552 страницы, 49 обязательных путей, 13 474 pinned-ссылки (пути,
commit, диапазоны строк + 40 выборочных сверок содержимого), 26 логов
проектов и 2 лога шаблонов, ключевые метрики и все проверки. Результат
сохранён в `reports/AGENT_REPORTS/agent-35-audit.md`.

Critical-дефектов не обнаружено. Все Major и Minor замечания устранены:

1. **Major — 516 ссылок на GitHub в `docs/projects/*.md`** формировались без
   `/` (`...-Documentation-blob/...`). Исправлены все склейки в
   `scripts/generate_projects_docs.py` на `{REPO}/blob/` и `{REPO}/tree/`,
   страницы проектов перегенерированы (0 ссылок с ошибкой).
2. **Major — устаревшие фразы «проект не запускался»** в README проектов 24
   и 26. Переформулированы с учётом headless smoke (и отдельно отмечено, что
   start scripts с `<MAP_NAME>` и полный матч не проверялись); страницы
   `docs/projects/24-multiplayer-match.md` и `26-minimal-rts.md`
   перегенерированы.
3. **Major — `VERIFIED_RUNTIME` для LuaIntro/LuaMenu и ряда Lua-проверок** не
   подкреплённые сохранённым артефактом `reports/runtime/probe-lua-facts.log`.
   Раздел «Что именно проверялось runtime-запуском» в `docs/lua/index.md`
   приведён к фактическому объёму probe (`LuaRules` synced/unsynced и
   `LuaUI`); во всех перечисленных страницах (`luaintro.md`,
   `modules-errors.md`, `limitations.md`, `luaui.md`, `implementation.md`,
   `synced-vs-unsynced.md`, `sandboxing-security.md`,
   `debugging-performance.md`, а также `types-tables.md`,
   `syntax-basics.md`, `functions-closures-metatables.md`, `memory-gc.md`,
   `coroutines.md`) сняты runtime-пометки с непроверенных утверждений
   (LuaIntro/LuaMenu, `Script.GetSynced`, `Script.Kill`, `table.new`,
   `math.hypot`, bytecode, `rawget`/`newproxy`/`collectgarbage`, RmlUi и
   т. п.) и оставлены `VERIFIED_SOURCE`/явные оговорки; runtime-пометки
   сохранены только для фактов, подтверждённых probe-логом.
4. **Minor — `VERIFIED_RUNTIME` для метаданных GitHub API:** в
   `docs/installation/prebuilt.md` и `docs/introduction/history-and-spring.md`
   статусы исправлены на `DOCUMENTED` (GitHub API) с отдельным пояснением,
   что `VERIFIED_RUNTIME` относится только к проверке установленного
   runtime-бинарника.
5. **Minor — несуществующие имена API:** `Spring.SetRulesParam`/
   `GetRulesParam` заменены на реальные `Spring.SetGameRulesParam`/
   `SetTeamRulesParam`/`SetUnitRulesParam` и `Get*` в
   `configuration/index.md`, `configuration/modoptions.md`,
   `performance/level4-architecture.md`; `Spring.GetUnitDefs` заменён на
   `UnitDefs[unitDefID].fallSpeed`/`unitFallSpeed` в
   `physics/falling-and-gravity.md`.
6. **Minor — `docs/projectiles/visuals.md` без pinned-ссылок:** добавлен
   раздел «Источники» с 11 pinned-ссылками на проверенные диапазоны
   (`WeaponDef.cpp`, `ProjectileDrawer.cpp`, `Projectile.cpp`,
   `ExpGenSpawnable.cpp`, `ExplosionGenerator.cpp`, `LosHandler.h`,
   `LuaHandleSynced.cpp`, `LuaObjectRendering.cpp`, `LuaRules.cpp`); в
   `docs/models/s3o-tools.md` добавлены ссылки на `3DModelDefs.hpp:6-9` и
   `S3OParser.cpp:93-94`.
7. **Minor — неполный список нефатальных сообщений:** в
   `reports/runtime/README.md` добавлены `UDPListener::TryBindSocket`
   (loopback) и `RmlUi No font face defined. Missing 'font-family'`
   (проект 15, 70 вхождений, 14 уникальных элементов); в README проекта 15
   добавлено пояснение и рекомендация явно задать `font-family`.
8. **Minor — разные списки статусов в `check_docs.py` и
   `generate_coverage.py`:** список статусов унифицирован по 10 значениям;
   в `COVERAGE.md` уточнено, что `runtimeTested=true` в
   `inventory/examples.json` относится к 26 проектам и 2 шаблонам, а
   S3O-пример проверяется статически/тестами.

После исправлений повторно выполнены все автоматические проверки
(`reports/AUDIT_CHECKS.md`): все шаги `rc=0`, включая
`verify_source_links.py` и `mkdocs build --strict`; число pinned-ссылок
в `docs/` — 13 352 (13 474 на момент аудита Agent 35 с учётом `examples/`,
`reports/` и корневых файлов).
