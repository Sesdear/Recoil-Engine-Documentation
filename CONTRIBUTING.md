# Contributing

Спасибо за интерес к документации Recoil Engine. Этот репозиторий описывает
универсальные возможности движка, а не конкретную игру.

## Быстрая проверка окружения

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python3 scripts/validate_inventory.py
python3 scripts/check_docs.py
python3 scripts/check_examples.py
mkdocs build --strict --site-dir /tmp/opencode/site-build
```

## Правила написания страниц

1. **Язык** — русский; идентификаторы API/файлов/команд — в оригинальном
   английском. При первом упоминании термина — краткое пояснение.
2. **Версия** — все технические утверждения относятся к
   `ENGINE_VERSION.md` (2026.11.11, commit `bf703434...`). Не смешивайте с
   `master`/Spring/другими играми без явной пометки.
3. **Источники** — для существенных утверждений указывайте файл и строки
   pinned commit:
   `https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/path#L10-L20`.
   В обучающих материалах длинные списки C++-источников и детали реализации
   группируйте в закрытых блоках `??? info "Источники и проверка достоверности"`
   и `??? note "Внутреннее устройство движка (C++)"`.
4. **Статусы** — `VERIFIED_RUNTIME`, `VERIFIED_SOURCE`, `VERIFIED_TEST`,
   `DOCUMENTED`, `PARTIAL`, `UNVERIFIED`, `EXPERIMENTAL`, `DEPRECATED`,
   `REMOVED`, `UNSUPPORTED`. Не используйте `VERIFIED_*` без реальной проверки.
5. **Уровни подачи.** Обучающие страницы (индексы разделов, уроки, руководства,
   cookbook) должны быть понятны начинающему без знания C++: короткое
   объяснение, зачем это нужно, принцип работы, практическая реализация,
   полноценный Lua-пример с пояснениями, таблица параметров, типичные ошибки,
   технические подробности в закрытом `??? note`, связанные материалы и
   следующий шаг. Справочные страницы могут быть технически плотными, но
   должны визуально разделять описание, сигнатуру, аргументы, возвраты,
   контекст, ограничения, пример и источники. Не смешивайте пользовательский
   Lua с внутренним C++ там, где читатель пришёл учиться писать игру.
6. **API** — берите имена, сигнатуры, контексты и значения по умолчанию из
   `inventory/*.json` и исходников; не придумывайте. Если функция найдена без
   doc-комментария (`undocumented_registered`), пометьте это. Для
   сгенерированных карточек Lua API шаблон вызова в разделе «Практический
   пример» строится только из сигнатуры и не заменяет проверку в движке.
7. **Ссылки** — относительные ссылки на `.md`-файлы внутри `docs/`; якоря
   проверяются `scripts/check_docs.py`. Для заголовков с явными якорями
   используйте `{#id}` (attr_list подключён).
8. **Mermaid** — блоки ```` ```mermaid ````; проверяйте синтаксис.
9. **Навигация обучения.** Внизу обучающих страниц и индексов разделов
   используются кнопки `.lesson-nav` (см. пример в `docs/getting-started/first-steps.md`):
   слева предыдущий урок/раздел, справа следующий. Логический порядок страниц
   разделов задаётся в `PAGE_ORDER`/`SECTION_SUBDIR_ORDER` в
   `scripts/update_nav.py`, а не алфавитной сортировкой.
10. **Раскрывающиеся блоки.** `??? note`, `??? info`, `??? example`,
    `??? warning` закрыты по умолчанию. Проверяйте отступ содержимого (4
    пробела) и закрытие код-фенсов; вложенные блоки не должны ломать
    `mkdocs build --strict`.

## Сгенерированные файлы

Файлы с шапкой `<!-- AUTO-GENERATED FILE ... -->` создаются скриптами:

| Скрипт | Назначение |
|---|---|
| `scripts/build_inventory.py` | Извлечение инвентаризации из checkout движка и runtime-снимков |
| `scripts/generate_docs.py` | Генерация справочников Lua API, определений, конфигурации, команд, исходников |
| `scripts/update_nav.py` | Обновление блока `nav:` в `mkdocs.yml` по дереву `docs/` |
| `scripts/generate_coverage.py` | `COVERAGE.md` и `inventory/coverage.json` |
| `scripts/check_docs.py` | Проверка ссылок/якорей/навигации/инвентаризации/статусов |
| `scripts/check_examples.py` | Проверка структуры README, Lua-синтаксиса, JSON, `inventory/examples.json` |
| `scripts/compare_versions.py` | Diff инвентаризаций двух версий движка |
| `scripts/validate_inventory.py` | JSON-валидация и согласованность индексов |
| `scripts/verify_source_links.py` | Проверка pinned-ссылок на исходники по checkout движка (`--engine-dir`) |
| `scripts/check_stale_docs.py` | Поиск устаревших commit-ссылок в страницах |
| `scripts/generate_projects_docs.py` | Генерация `docs/projects/*` из README примеров |
| `scripts/run_runtime_smoke.py` | Headless smoke-тест проекта в официальном бинарнике 2026.11.11 |
| `scripts/run_audit.py` | Запуск всех проверок и отчёт `reports/AUDIT_CHECKS.md` |
| `scripts/ci.sh` | Локальный эквивалент CI |

Не редактируйте сгенерированные файлы вручную. Меняйте генератор/инвентарь,
затем пересобирайте.

## Обновление версии движка

1. Определите актуальный стабильный тег/рекомендованный commit; обновите
   `ENGINE_VERSION.md`, константы `ENGINE_VERSION`/`ENGINE_COMMIT` в
   `scripts/build_inventory.py` и `scripts/generate_docs.py`.
2. Обновите/снимите runtime-метаданные официального бинарника в
   `inventory/runtime/` (кроме `ceg-classes.json` — флаг `--list-ceg-classes`
   падал в 2026.11.11; проверяйте заново).
3. Запустите `build_inventory.py`, `generate_docs.py`, `update_nav.py`.
4. Сравните изменения: `python3 scripts/compare_versions.py --old <old lua-api.json> --new inventory/lua-api.json`.
5. Обновите затронутые авторские страницы, changelog, отчёты покрытия/пробелов.
6. Прогоните все проверки и `mkdocs build --strict`.

## Примеры и инструменты

- Шаблоны: `examples/templates/`; проекты: `examples/projects/<NN-name>/` с
  обязательным `README.md` (назначение, требования, структура, запуск,
  объяснение, ожидаемый результат, статус тестирования).
- Инструменты S3O: `tools/s3o/`, тесты: `tests/test_s3o.py`.
- Не коммитьте бинарные ассеты без необходимости и без лицензии; используйте
  процедурную генерацию или собственные материалы.

## Проверка примеров в движке (headless smoke test)

Официальный релизный бинарник 2026.11.11 можно использовать для
воспроизводимого smoke-теста игры/шаблона без карты: движок поддерживает
встроенный генератор пустой карты (`InitBlank=1` в start script). Скрипт
`scripts/run_runtime_smoke.py` копирует headless-бинарник и данные релиза во
временный каталог, монтирует проверяемый проект как `games/*.sdd`, запускает
локальный матч и проверяет маркеры в логе:

```bash
python3 scripts/run_runtime_smoke.py \
  --engine-dir /path/to/extracted/recoil_2026.11.11_amd64-linux \
  --project-dir examples/templates/minimal-game \
  --game-type "Minimal Recoil Game 0.1.0" \
  --markers "[minimal-game] synced gadget initialized" \
            "[minimal-game] GameStart" \
            "[minimal-game] LuaUI widget initialized" \
  --out-log reports/runtime/minimal-game-headless.log
```

Результаты таких проверок сохраняются в `reports/runtime/`; статус
`VERIFIED_RUNTIME` в README примера допустим только при наличии
воспроизводимого лога. Headless не выполняет OpenGL-отрисовку, поэтому
визуальные эффекты/HUD-рендер требуют отдельной проверки в графическом
режиме.

## Git и CI

- Работайте в отдельной ветке; коммиты — логическими группами.
- Не делайте force push и не публикуйте изменения без разрешения.
- CI (`.github/workflows/docs.yml`) запускает все проверки, сборку сайта и
  (при соответствующей настройке репозитория) публикацию на GitHub Pages.
- Локальные команды те же, что в CI; см. `scripts/ci.sh`.
