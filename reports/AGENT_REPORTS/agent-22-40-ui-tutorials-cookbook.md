# Agent 22/40: Widgets, Gadgets, UI, tutorials, cookbook

**Статус:** completed (2026-12-19)

## Созданные файлы

- `docs/widgets/**` (6), `docs/gadgets/**` (7), `docs/user-interface/**` (22,
  включая 3 Lua-примера, RML/RCSS и README), `docs/tutorials/**` (11),
  `docs/cookbook/**` (25).

## Проверки

- `python3 scripts/validate_inventory.py` — OK.
- `python3 scripts/update_nav.py --check` — актуально после интеграции.
- `python3 scripts/check_examples.py` — 305 Lua, 42 Python, 32 JSON, ошибок нет.
- `python3 -m unittest discover -s tests -v` — 31 тест, OK.
- `python3 scripts/check_docs.py` — в разделах зоны 0 ошибок и предупреждений.
- Все Lua-блоки и `.lua`-файлы разделов прошли `luac -p`.

## Ключевые исправления

- `losAccess` в `Set*RulesParam` — табличный формат `{ public = true }`.
- Исправлены примеры `GetViewGeometry`, `DrawScreen`, `SetUnitPieceMatrix`,
  `AllowUnitTransfer`, `AllowUnitCreation`, `GetUnitPosition`,
  `SpawnProjectile` (`["end"]`).
- Уточнены ограничения `SendToUnsynced` (доставляет только в unsynced-часть
  `LuaRules`, не напрямую в LuaUI) и `Spring.SetUnitCloak` (числовые режимы
  1–4 фактически не реализованы).
- Исправлена инициализация LuaMenu: движок исполняет `LuaMenu/main.lua` как
  код верхнего уровня.

## Ограничения

- Примеры кода проверены статически и по исходникам (`PARTIAL`), не
  запускались в движке; сценарии HUD/RmlUi требуют графического запуска.
