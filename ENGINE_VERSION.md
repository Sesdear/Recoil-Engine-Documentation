# Исследуемая версия Recoil Engine

Документация привязана к конкретному состоянию исходного кода и официальному
бинарнику. Все ссылки на исходники в сгенерированных и авторских страницах
используют указанный ниже commit SHA.

| Параметр | Значение |
|---|---|
| Версия движка | **2026.11.11** |
| Ветка релиза | `rel2611` (`origin/rel2611`) |
| Тег | `2026.11.11` (annotated tag object `9f39e4a8ff52a622563406cdff516675404b8ab5`) |
| Commit SHA | `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` |
| Дата коммита | 2026-12-16 07:56:03 +0000 (`LuaUI can now give orders pre-game (#3704)`) |
| Дата анализа | 2026-12-19 |
| Исходный репозиторий | <https://github.com/beyond-all-reason/RecoilEngine> |
| Целевой репозиторий | <https://github.com/Sesdear/Recoil-Engine-Documentation-> |
| Проверочный бинарник | официальный релиз `recoil_2026.11.11_amd64-linux.7z` |

## Почему выбрана эта версия

На дату анализа `2026.11.11` — самый свежий версионный релизный тег в
`beyond-all-reason/RecoilEngine` (annotated tag создан 2026-12-16; ветка
`rel2611` указывает на тот же commit). Тег `2026.11.11` является релизным
срезом ветки `rel2611`; предыдущий релизный срез — `2026.09.03`
(`rel2609`, commit `8688dcc2690a8db4e6624dd516ef5da8cf3c5ec8`).

Ветка разработки `master` на дату анализа находится на 5 коммитов впереди
релиза:

| Commit | Дата | Тема |
|---|---|---|
| `84a7ad2d6dc1867f1b3df5d7acc4cde2a2c1eb6c` | 2026-12-17 | Fix `/give` feature using the team as feature ID (#3856) |
| `6568fe6e3` | 2026-12-17 | Share UTF-8 and colour handling across font measurement, wrapping and rendering (#3909) |
| `e76fc77bc` | 2026-12-17 | Fix Lua desync: format integers and parse hex as 64-bit on every platform (#3905) |
| `ce4b0e544` | 2026-12-17 | Atlas: allocate file aliases only once on reload (#3586) |
| `d29e7347b` | 2026-12-17 | Rebuild base archives without files removed from the source tree (#3907) |

Эти изменения **не** включены в основную документацию и не смешиваются с API
2026.11.11. При обновлении движка запустите `scripts/compare_versions.py`
(см. [Сопровождение](#сопровождение)).

## Источники

Приоритет источников и их использование:

1. **Исходный код Recoil Engine** (`beyond-all-reason/RecoilEngine`, commit
   `bf703434...`) — основной источник истины: регистрационные таблицы Lua,
   doc-комментарии `/*** ... */`, `CONFIG(...)`, `DEFTAG`/`WEAPONTAG`,
   C++ реализации подсистем, changelog-файлы в `doc/`.
2. **Официальный бинарник 2026.11.11** (`recoil_2026.11.11_amd64-linux.7z`) —
   подтверждение runtime-метаданных:
   - `spring --version` → `spring version 2026.11.11`;
   - `spring-headless --version` → `spring-headless version 2026.11.11 (Headless)`;
   - `spring --list-config-vars` → 347 переменных;
   - `spring --list-def-tags` → 182 тега `WeaponDefs`;
   - `spring --list-synced-commands` → 20 команд;
   - `spring --list-unsynced-commands` → 195 команд;
   - `spring --list-skirmish-ais` → встроенные Skirmish AI (`BARb`, `CampaignAI`, `CircuitAI`, `NullAI`);
   - `spring --help` — флаги командной строки.
   Снимки вывода сохранены в `inventory/runtime/`. Флаг `--list-ceg-classes`
   в этом бинарнике завершился segfault (найденный дефект; вывод не использовался).
3. **Официальные материалы в репозитории движка**: `doc/site/content/**`
   (руководства, changelog, статьи), `doc/site/data/**` (устаревшие снимки
   метаданных использованы только как вспомогательные, при расхождении
   приоритет у pinned runtime/исходников), `rts/Lua/library/**`,
   `AI_POLICY.md`, `contributing.md`, `LICENSE`.
4. Официальный сайт <https://recoilengine.org/> и репозитории-спутники
   (`recoil-lua-library`, `spring/pyunitsync`, `pr-downloader`, submodules)
   использованы как справочные ориентиры; полный список — в `SOURCES.md`.

BAR, Zero-K и вики Spring Engine указаны в `SOURCES.md` как внешние ориентиры,
но не являются основным источником утверждений этой версии без проверки по
исходникам Recoil 2026.11.11.

## Поддерживаемые платформы (по pinned исходникам и release workflow)

Официальная матрица сборки `.github/workflows/engine-build.yml` на 2026.11.11:

- `amd64-linux` (x86_64 Linux);
- `arm64-linux` (AArch64 Linux);
- `amd64-windows` (x86_64 Windows).

В релизе публикуются обычная сборка, Tracy-сборка и отдельные debug-символы
(`dbgsym`); в архив входят `spring`, `spring-headless`, `spring-dedicated`,
`libunitsync.so`, `pr-downloader` и базовый контент `base/`.

macOS и 32-битные платформы не входят в официальную матрицу релизной сборки
2026.11.11; исходный код может допускать иную сборку, но это не считается
официально поддерживаемым и в документации помечается как неподтверждённое.

## Известные ограничения и особенности совместимости

- Документация описывает **2026.11.11**, а не `master` и не Spring Engine.
- `master` содержит 5 более поздних коммитов (включая исправление Lua desync
  для форматирования целых чисел); при работе с `master` проверяйте
  актуальность утверждений.
- Часть doc-комментариев в исходниках не совпадает с фактической регистрацией:
  например, `CallAsTeam` и `SendToUnsynced` зарегистрированы как глобальные
  функции, хотя аннотации называют их `Spring.CallAsTeam` /
  `SyncedCallins.SendToUnsynced`; `Spring.AddLightTrackingTarget` — doc-блок
  статического helper'а, не публичная функция. Такие случаи отражены в
  `inventory/lua-api.json` (`doc_anomalies`) и в справочнике.
- Найдено 23 зарегистрированные call-out функции без doc-комментариев в
  исходниках: они включены в инвентаризацию как `undocumented_registered` и
  помечены в справочнике как требующие проверки по C++.
- `--list-ceg-classes` в официальном бинарнике 2026.11.11 падает с segfault.
- Примеры в репозитории не запускались в полноценном матче движка (отсутствуют
  игровые карты/контент для сквозного запуска); статус проверки каждого примера
  указан отдельно. Статически проверяются Lua-синтаксис, JSON, Python/C++
  тесты инструментов S3O и сборка сайта.
- Лицензии и происхождение: см. `LICENSE` и `THIRD_PARTY_NOTICES.md`.

## Сопровождение

- Пересборка инвентаризаций: `python3 scripts/build_inventory.py --engine-dir <checkout>`
- Генерация справочников: `python3 scripts/generate_docs.py`
- Навигация: `python3 scripts/update_nav.py`
- Проверки: `python3 scripts/check_docs.py`, `python3 scripts/check_examples.py`, `mkdocs build --strict`
- Сравнение версий: `python3 scripts/compare_versions.py --old <json old> --new <json new>` (или `--old-engine-dir`, `--new-engine-dir`).
