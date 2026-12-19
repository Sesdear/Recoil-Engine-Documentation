# Agent 20–21/25: экономика, строительство, игровые механики, AI

**Статус:** completed (2026-12-19)

## Созданные файлы

- `docs/economy/**` (7), `docs/construction/**` (8),
  `docs/game-mechanics/**` (12), `docs/artificial-intelligence/**` (7) — всего
  34 страницы.

## Проверки

- `python3 scripts/check_docs.py` — OK.
- `python3 scripts/verify_source_links.py --engine-dir /tmp/opencode/RecoilEngine`
  — OK (13 338 ссылок, 12 722 проверенных диапазона строк).
- `python3 scripts/check_examples.py` — OK.
- `python3 scripts/validate_inventory.py` — OK.
- `python3 -m unittest discover -s tests -v` — 31 тест, OK.
- Синтаксис Lua-блоков проверен `luac -p`.

## Ключевые находки, отражённые в документации

- `AllowCommand` фактически получает 10 аргументов (включая `playerID`
  восьмым), а не 9, как в doc-комментарии; `UnitCommand` — 10, а не 7.
- `Spring.GetFactoryCounts` возвращает массив групп подряд идущих команд, а
  не плоский словарь `{[-cmdID]=count}`.
- `cloakCost`/`cloakCostMoving` не списываются симуляцией; `minCloakDistance`
  сам не снимает маску; числовые режимы `SetUnitCloak(1..4)` не реализованы.
- Стороны читаются из `gamedata/sidedata.lua`, а не `sides.lua`; стартовый
  юнит спавнит базовый гаджет `game_spawn.lua`, а не движок.
- Нативные системы технологий, территорий, миссий/кампаний, win conditions и
  общих статусов/баффов отсутствуют (`UNSUPPORTED`); приведены Lua-паттерны.
- `Spring.GetTeamLuaAI` при отсутствии Lua AI возвращает `nil`, а не `""`;
  `CEngineOutHandler` для Lua AI не создаёт wrapper.
- Иерархия Unit AI: `CCommandAI` → `CMobileCAI`/`CFactoryCAI` →
  `CBuilderCAI`/`CAirCAI`; классов `CGroundCAI`, `CUnitAI`, `CGlobalAI` нет.
- Внешний AI: только интерфейс `C 0.1`; в runtime установлены `BARb`,
  `CampaignAI`, `CircuitAI`, `NullAI`.
- Сохранения: `.ssf` (Creg-снимок + LuaRules/LuaGaia state) и `.slsf`
  (startscript, AI data, heightmap и пользовательские `Save`/`Load`).

## Ограничения

- Примеры в разделах иллюстративные, проверены по исходникам/синтаксису, но не
  запускались в движке (`PARTIAL`).
- В некоторых страницах встречаются литералы `TODO`/`FIXME` как упоминания
  комментариев/заглушек в исходниках (не являются ошибками сборки).
