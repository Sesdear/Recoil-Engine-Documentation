# Documentation Coverage

Отчёт сгенерирован `scripts/generate_coverage.py` по фактическим индексам
`inventory/*.json` и страницам `docs/` для Recoil Engine **2026.11.11**
(commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Дата: 2026-12-19.

> Важно: покрытие ниже измеряет **наличие задокументированных элементов**
> относительно автоматически обнаруженных в pinned исходниках и runtime.
> Отрисовка 100% обнаруженных записей не означает, что каждое поведение
> независимо проверено запуском; часть утверждений имеет статус
> `VERIFIED_SOURCE`/`PARTIAL`, а примеры и бенчмарки — ограничения,
> перечисленные в разделе «Известные пробелы».

## Сводка

| Область | Обнаружено | Задокументировано/отражено | Покрытие |
|---|---:|---:|---:|
| Записи Lua API (функции, методы, call-in'ы) | 1674 | 1674 | 100.0% |
| Уникальные имена Lua API | 1532 | 1674 записей | 100.0% (по записям) |
| Call-in'ы (LuaHandle/RmlUi и др.) | 175 | 175 | 100.0% |
| Unit Script call-in'ы | 40 | 40 | 100.00% |
| Константы и поля таблиц | 966 | 966 | 100.00% |
| Переменные конфигурации | 348 | 348 | 100.00% |
| Теги WeaponDefs | 182 | 182 | 100.00% |
| Lua-поля UnitDefs | 253 | 253 | 100.00% |
| Lua-поля FeatureDefs | 43 | 43 | 100.00% |
| Ключи MoveDefs (+ Lua-поля) | 33 (+14) | 33 (+14) | 100.00% |
| Файловые форматы | 40 | 40 | 100.00% (инвентарь) |
| Подсистемы архитектуры | 15 | 15 | 100.00% |
| Практические проекты (26 обязательных) | 26 | 26 | 100.00% |
| Headless runtime smoke примеров (26 проектов) | 26 | 26 | 100.00% |
| Полноценный матч/OpenGL-рендер примеров | 26 | 0 | 0.00% (не проверялось) |

## Lua API

- Записей всего: **1674** (call-out: 1373, методов: 126, call-in'ов: 175).
- Уникальных имён: **1532**; имён с перегрузками: 105.
- Записей с doc-комментарием: **1651**; без doc-комментария (найдены по регистрации): **23**.
- Классов: 88, таблиц: 13, псевдонимов: 32, enum'ов: 17.
- Констант и полей таблиц: **966** в 17 пространствах имён.
- Алфавитный указатель и справочники сгенерированы для **1674** записей (100.0%).

## Конфигурация, определения, команды

- Переменные конфигурации: **348** (runtime `--list-config-vars`: 347).
- Команды runtime: synced **20**, unsynced **195**.
- `UnitDefs`: 253 полей; `WeaponDefs`: 182 тегов + 130 Lua-полей; `FeatureDefs`: 43; `MoveDefs`: 33 ключей + 14 Lua-полей.

## Исходный код и подсистемы

- Проиндексировано C/C++ файлов в `rts/**`: **2530** (проект: 1527, вендоренные `rts/lib`: 1003); строк проекта: 396325.
- Каталогов/подсистем в `rts/`: 500; doc-блоков `/*** ... */`, обработанных парсером: **3564**.
- Курируемых архитектурных подсистем: **15/15** имеют существующие страницы документации.

## Страницы сайта

- Всего Markdown-страниц: **553** (сгенерировано: 147, авторских: 406).
- Слов: 1335291; строк: 182460.
- Страниц со ссылками на pinned commit: 520; со статусами проверки: 487; с Mermaid-диаграммами: 112.

## Примеры и инструменты

- Проектов: **26/26**; шаблонов: 2; S3O-примеров: 1.
- В `inventory/examples.json`: `runtimeTested=true` у 26 проектов и 2 шаблонов; S3O-пример проверяется статически/тестами.
- Статус примеров: headless runtime smoke пройден — 26, только статическая/частичная проверка — 0, не проверено — 0. Полноценный матч с реальной картой и OpenGL-рендер не выполнялись.
- Runtime smoke выполнен официальным `spring-headless` 2026.11.11 (`InitBlank=1`); отчёт — `reports/runtime/examples-smoke.json`, логи — `reports/runtime/examples/`.
- Проверено файлов: Lua — 305, Python — 42, JSON — 32.
- Реальные измерения производительности не проводились; см. `benchmarks/` и `reports/KNOWN_GAPS.md`.

## Известные пробелы

### Зарегистрированные Lua-функции без doc-комментариев (23)

Включены в справочник с пометкой «без doc-комментария»; сигнатуры требуют проверки по C++.

- `Script.CreateScream`
- `Script.GetCallInList`
- `Spring.GetClosestValidPosition`
- `Spring.GetUICommands`
- `Spring.GetUnitFuel`
- `Spring.GetUnitTravel`
- `Spring.MoveCtrl.SetShotStop`
- `Spring.MoveCtrl.SetSlopeStop`
- `Spring.SetProjectileSpinAngle`
- `Spring.SetProjectileSpinSpeed`
- `Spring.SetProjectileSpinVec`
- `Spring.SetUnitFuel`
- `Spring.SetUnitTravel`
- `Spring.UnitScript.MultiExplode`
- `Spring.UnitScript.MultiMove`
- `Spring.UnitScript.MultiScale`
- `Spring.UnitScript.MultiSetPieceVisibility`
- `Spring.UnitScript.MultiSpin`
- `Spring.UnitScript.MultiStopSpin`
- `Spring.UnitScript.MultiTurn`
- `debug.emulateMouseWheel`
- `math.random`
- `math.randomseed`

### Переменные конфигурации только в исходниках (не в runtime release) (1)

Например, отладочная переменная внутри #ifdef DEBUG.

- `test`

### Runtime-проверка примеров ограничена headless-загрузкой (26)

Headless runtime smoke пройден: 26/26 проектов (официальный spring-headless 2026.11.11, встроенная blank-map InitBlank=1; загрузка modinfo/gamedata/гаджетов/LuaUI до состояния ingame). Полноценный матч с реальной картой, OpenGL-рендер, HUD на экране, сетевые сценарии и игровой баланс не проверялись; см. reports/runtime/README.md.

### Отсутствие реальных измерений производительности (1)

Предоставлена воспроизводимая методика и заготовки; числовые результаты не выдумывались.

- `benchmarks/RESULTS_TEMPLATE.md`

### Аномалии doc-комментариев (1)

Например, Spring.AddLightTrackingTarget — doc-блок статического helper'а.

- `Spring.AddLightTrackingTarget`

## Как пересчитать

```bash
python3 scripts/build_inventory.py --engine-dir /path/to/RecoilEngine
python3 scripts/generate_docs.py
python3 scripts/generate_projects_docs.py
python3 scripts/update_nav.py
python3 scripts/check_examples.py
python3 scripts/generate_coverage.py
```

