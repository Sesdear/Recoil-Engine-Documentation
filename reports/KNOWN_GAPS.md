# Known gaps

Актуальный список пробелов (уточняется после интеграции и аудита; см. также
`COVERAGE.md`, `inventory/coverage.json` и `inventory/lua-api.json`).

## Подтверждённые пробелы и ограничения

1. **23 зарегистрированные call-out функции без doc-комментариев** в исходниках
   2026.11.11 (`inventory/lua-api.json` → `undocumented_registered`):
   `Script.CreateScream`, `Script.GetCallInList`, `Spring.GetClosestValidPosition`,
   `Spring.GetUICommands`, `Spring.GetUnitFuel`, `Spring.GetUnitTravel`,
   `Spring.MoveCtrl.SetShotStop`, `Spring.MoveCtrl.SetSlopeStop`,
   `Spring.SetProjectileSpinAngle`, `Spring.SetProjectileSpinSpeed`,
   `Spring.SetProjectileSpinVec`, `Spring.SetUnitFuel`, `Spring.SetUnitTravel`,
   `Spring.UnitScript.MultiExplode`, `Spring.UnitScript.MultiMove`,
   `Spring.UnitScript.MultiScale`, `Spring.UnitScript.MultiSetPieceVisibility`,
   `Spring.UnitScript.MultiSpin`, `Spring.UnitScript.MultiStopSpin`,
   `Spring.UnitScript.MultiTurn`, `debug.emulateMouseWheel`, `math.random`,
   `math.randomseed`.
   В справочнике они отмечены как не имеющие doc-комментария; сигнатуры
   извлечены из регистраций и требуют проверки по C++.

2. **Аномалии doc-комментариев**: `Spring.AddLightTrackingTarget` —
   doc-блок статического helper'а, не публичная функция (исключён из
   публичного API и записан в `doc_anomalies`). `CallAsTeam` и
   `SendToUnsynced` зарегистрированы как глобальные функции, хотя аннотации
   называют их `Spring.CallAsTeam`/`SyncedCallins.SendToUnsynced`.

3. **Runtime-проверка примеров ограничена headless-загрузкой**: оба шаблона и
   все 26 проектов прошли headless runtime smoke официальным
   `spring-headless` 2026.11.11 со встроенной blank-map (`InitBlank=1`) —
   движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджеты и `LuaUI` и
   дошёл до `finished loading and is now ingame` без ошибок загрузки
   (`reports/runtime/examples-smoke.json`, логи в
   `reports/runtime/examples/`). Полноценный матч с реальной картой,
   OpenGL-рендер, отображение HUD на экране, сетевые сценарии и игровой
   баланс не проверялись (`PARTIAL`); для этого нужна графическая среда и
   карта. Статусы в README проектов и `docs/projects/` отражают обе части.

4. **Бенчмарки**: предоставлена методика, сценарии и заготовки в `benchmarks/`;
   реальные числовые измерения не проводились (не выдумывались).

5. **Runtime-метаданные**: `spring --list-ceg-classes` в официальном бинарнике
   2026.11.11 падает с segfault; список CEG-классов не получен и не
   выдумывался. `inventory/runtime/configs.json` содержит 347 переменных;
   переменная `test` присутствует только в исходниках внутри `#ifdef DEBUG` и
   не входит в release runtime.

6. **Версия `master`**: 5 коммитов после 2026.11.11 (включая исправление
   форматирования целых чисел Lua #3905) не включены в документацию; при
   обновлении использовать `scripts/compare_versions.py` и раздел
   «Обновление версии движка» в `CONTRIBUTING.md`.

7. **Семантическая полнота**: автоматический справочник покрывает все
   обнаруженные зарегистрированные записи и doc-комментарии, но не заменяет
   независимое тестирование каждой функции в движке. Для функций без doc-
   комментариев и для сложных подсистем (физика столкновений, сетевой протокол,
   pathfinding) утверждения основаны на анализе исходников (`VERIFIED_SOURCE`),
   а не на выполненных сценариях (`VERIFIED_RUNTIME`).

8. **Внешние источники**: BAR, Zero-K, вики Spring Engine и сторонние
   инструменты не клонировались и не использовались как доказательство
   нативных возможностей Recoil 2026.11.11; см. `SOURCES.md`.

9. **macOS и 32-битные платформы**: не входят в официальную матрицу релизной
   сборки (Linux amd64/arm64, Windows amd64); возможность самостоятельной
   сборки не подтверждена.

## Процесс устранения

См. `ROADMAP.md` и `reports/TASKS.md`. При обновлении версии движка повторить
`build_inventory.py`, `generate_docs.py`, `compare_versions.py`,
`generate_coverage.py` и проверки `scripts/ci.sh`.
