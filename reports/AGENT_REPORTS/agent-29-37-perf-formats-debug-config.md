# Agent 29–31/34/36–37: производительность, форматы, конфигурация, отладка, инструменты

**Статус:** completed (2026-12-19)

## Созданные файлы

- `docs/performance/**`, `docs/file-formats/**`, `docs/configuration/**`,
  `docs/debugging/**`, `docs/tools/**`, `docs/migration/**`,
  `docs/limitations/**`, `docs/troubleshooting/**`, `docs/glossary/index.md`,
  `docs/benchmarks/index.md`.
- `benchmarks/**` (сценарии, runner, шаблон результатов).
- `inventory/file-formats.json` (40 форматов, провалидирован JSON).

## Проверки

- `python3 scripts/validate_inventory.py` — OK.
- `python3 scripts/check_examples.py` — OK.
- `python3 -m unittest discover -s tests -v` — 31 тест, OK.
- `luac -p benchmarks/runner/gadgets/benchmark_gadget.lua` — OK;
  `bash -n benchmarks/runner/run_benchmark.sh` — OK; `--dry-run` формирует
  start script.
- Исправлены ссылки за пределы `docs/`, anchor `#ecs-entt-...` и опечатки.

## Ограничения

- Сквозные запуски бенчмарков и игр не выполнялись; реальные числовые
  результаты не выдумывались.
- `spring --list-ceg-classes` в 2026.11.11 падает с segfault (exit 139) —
  зафиксировано как известный дефект.
