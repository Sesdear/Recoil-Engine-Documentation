# Отчёт о комплексной переработке документации Recoil Engine

**Дата:** 2026-12-19  
**Ветка:** `docs/comprehensive-rework`  
**Версия движка:** `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)

## 1. Область и результат

Переработаны все **553 Markdown-страницы** документации: **406 авторских** и
**147 сгенерированных** (`118` справочных страниц `scripts/generate_docs.py` и
`29` страниц проектов `scripts/generate_projects_docs.py`). Обработаны все
44 индексных раздела, 10 уроков курса, 24 рецепта cookbook, 26 карточек
проектов и все справочные/инженерные разделы.

Основные принципы переработки:

- разделение уровней подачи: простое объяснение → практическое использование в
  игре → подробный Lua API → внутреннее устройство движка → C++-исходники;
- в прикладных разделах C++-детали, номера строк и длинные списки источников
  вынесены в закрытые `??? note "Внутреннее устройство движка (C++)"` и
  `??? info "Источники и проверка достоверности"`; Lua-примеры, обязательные
  параметры и инструкции проверки оставлены в основном тексте;
- единый стандарт обучающих страниц: «Что это такое», «Зачем это нужно», «Как
  это работает», «Практическая реализация», «Пример кода», «Описание параметров»,
  «Типичные ошибки», «Технические подробности», «Связанные материалы»,
  «Следующий шаг» (с адаптацией для справочных страниц);
- навигация `.lesson-nav` (предыдущий/следующий урок) у учебных страниц и
  индексов; логический порядок страниц в `scripts/update_nav.py` через
  `PAGE_ORDER`/`SECTION_SUBDIR_ORDER`;
- повторная генерация справочников воспроизводима: изменения внесены в
  генераторы `scripts/generate_docs.py`, `scripts/generate_projects_docs.py` и
  `scripts/update_nav.py`, а не только в итоговые Markdown-файлы.

## 2. Показатели

| Показатель | Было | Стало |
|---|---:|---:|
| Всего страниц | 553 | 553 |
| Авторских / сгенерированных | 406 / 147 | 406 / 147 |
| Страниц с раскрывающимися блоками (авторские) | 12 | 395 |
| Страниц с раскрывающимися блоками (всего) | — | 445 |
| Страниц с `.lesson-nav` (всего) | 20 | 129 |
| Авторских страниц с абзацами > 600 символов | 255 | 0 (разбиты/структурированы) |
| Слов в документации | ~929 тыс. | ~1,33 млн |

Фактическое покрытие и машинно-читаемые метрики — в `COVERAGE.md` и
`inventory/coverage.json` (1674/1674 записей Lua API, 15/15 подсистем, 26/26
проектов headless smoke).

## 3. Исправленные фактические ошибки (основные)

- **Lua API и контексты:** удалены/исправлены несуществующие или неверные пути
  `Spring.SetUnitFireState` (замена на `CMD.FIRE_STATE` через
  `Spring.GiveOrderToUnit`), `Spring.IsInMap` → `Spring.IsPosInMap`,
  `Spring.SendToUnsynced`/`Spring.CallAsTeam` (функции глобальные, кроме
  отрицательных примеров), `Script.GetSyncedRandom` (в synced используется
  подмена `math.random` на `gsRNG`), `Spring.PermitHelperAIs` →
  `Script.PermitHelperAIs`, `Spring.PlaySound` → `Spring.PlaySoundFile`,
  `VFS.Open` → `VFS.Include`/`VFS.LoadFile`, `gl.ShaderSource`/`gl.CreateProgram`
  → `gl.CreateShader`/`gl.UseShader`/`gl.DeleteShader`/`gl.GetShaderLog`,
  `Spring.UnitScript.NeedsWait` (описание `WaitForMove` уточнено по framework),
  `Spring.UnitScript.GetUnitCOBValue` (в рантайме `nil`, верный путь —
  `Spring.GetUnitCOBValue`).
- **RmlUi:** исправлены сигнатуры/описания `OpenDataModel(name, model)` (без
  третьего `widget`), `LoadDocument(path, widget)`, методы документа
  (`PullToFront`/`PushToBack`), поведение `OpenDataModel` как proxy-таблицы.
- **Команды и юниты:** `Spring.GiveOrderToUnit` доступна и в LuaUI (unsynced
  версия отправляет команду по сети) — исправлены противоречивые таблицы;
  `CMD.BUILD` отсутствует (используется отрицательный `-unitDefID`);
  `AllowUnitCreation` вызывается фабрикой/строителем, а не `CreateUnit`;
  `UnitCaptured` заменён на `UnitTaken`/`UnitGiven`; исправлены поля
  `modrules` стоимости ремонта, условия способностей юнитов, `UnitDefs` →
  `UnitDefNames`, `ud.isBuilding()`/`isBuilder()`/`isFactory()` как функции.
- **Оружие/снаряды:** `SetProjectileDamages` принимает только строковые имена
  брони; исправлены `BlockShot*`, `SetUnitStockpile`, `CMD.STOCKPILE`,
  конфликт `pulse_cannon`/`tank_cannon`, `projectileParams` (элмо/кадр),
  `ProjectileTargetType`, `cegTag` с префиксом `custom:`, CEG-пример.
- **Звук:** уточнён synced-контекст функций `LuaUnsyncedCtrl` (возвращают
  `false`, но часть побочных эффектов выполняется до проверки), заменены
  неверные вызовы `Spring.SendToUnsynced` на глобальную `SendToUnsynced`.
- **Карты/физика/рендер:** исправлены `GetGroundNormal` (инверсия `smoothed`),
  `GetGroundExtremes` (4 значения), VRAM-расчёт big-square (`~0.664 МиБ`,
  `~170 МБ` для 32×32), `GetUnitMoveTypeData` (возвращает таблицу),
  `AddUnitImpulse` (5-й аргумент не читается), `collisionVolumeScales`
  (множественное число), `SetCameraState`/`transitionTime` (секунды).
- **Lua Unit Script framework:** уточнено, что `unit_script.lua` из
  basecontent не загружается автоматически — нужна гаджет-обёртка с
  `UNITSCRIPT_DIR` и `VFS.Include`.
- **Shaders/материалы:** `gl.GetAtlasTexture` возвращает 5 значений;
  `GetMaterial` читает `(materialName, materialTable)`; `SetGroundDecalTexture`
  фактически имеет default `false`; `Clear*MaterialUniform` перепутаны проходы;
  `gl.AddFallbackFont`/`gl.ClearFallbackFonts` находятся в таблице `gl`.
- **Конфигурация/форматы/сеть:** исправлены поведение `modinfo.lua` при ошибке
  Lua, порядок `springrc`/`springsettings.cfg`, `Password` в start script,
  `winningAllyTeamsSize`, `mapx/mapy` кратность 128, `NullSound` вместо
  `CNullSound`, VFS-режим `SPRING_VFS_ZIP` (`Mmeb`), пути загрузки/тестов,
  типы аргументов `AllowCommand`/`UnitCommand` (добавлен `playerID`),
  порядок `SetUnitBuildSpeed`, `GetUnitVelocity` (4 значения), `Spring.Log`
  (минимум 3 аргумента).
- **Навигация/ссылки:** исправлены битые якоря, ссылки на старый URL
  репозитория с дефисом, ссылки за пределы `docs/`, `movedefs`/`definitions`
  навигация и др.

## 4. Проверки

| Проверка | Результат |
|---|---|
| `validate_inventory.py` | OK (12 файлов, 0 предупреждений) |
| `generate_docs.py` / `generate_projects_docs.py` / `update_nav.py` | OK, повторная генерация не меняет файлы |
| `check_examples.py` | 26/26 проектов, Lua 305 (0 ошибок), Python 42, JSON 32 |
| `generate_coverage.py` | 553 страницы, 1674/1674 Lua API, 15/15 подсистем, 26/26 runtime |
| `check_docs.py` | OK: 10 445 относительных ссылок, 520 страниц с pinned-ссылками, 129 с lesson-nav, 445 с collapsibles |
| `check_stale_docs.py` | OK |
| `verify_source_links.py --engine-dir /tmp/opencode/RecoilEngine` | OK: 14 998 pinned-ссылок, 14 293 диапазона строк |
| `unittest discover -s tests -v` | 33 теста, OK |
| `mkdocs build --strict` | OK (0 предупреждений) |
| Визуальная проверка Chromium (Playwright) | светлая тема: контраст 21:1; тёмная: 12.91:1; collapsible закрыт по умолчанию и открывается; переходы уроков работают; мобильная ширина 375px без горизонтального переполнения страницы; код/таблицы прокручиваются |
| `scripts/run_audit.py` | все 11 шагов rc=0, отчёт `reports/AUDIT_CHECKS.md` |

## 5. Оставшиеся ограничения

- Полноценный графический матч с реальной картой (OpenGL-рендер, HUD на экране,
  сетевые сценарии, баланс) не запускался — соответствующие утверждения
  помечены `PARTIAL`/`UNVERIFIED`; примеры проверены headless smoke.
- 23 зарегистрированные Lua-функции без doc-комментариев требуют проверки по
  C++; в справочнике они помечены.
- `spring --list-ceg-classes` в официальном бинарнике 2026.11.11 падает с
  segfault; список CEG-классов не выдумывался.
- Численные измерения производительности не проводились; в
  `benchmarks/RESULTS_TEMPLATE.md` и разделах производительности это явно
  указано.
- Для функций с расхождениями doc-аннотаций и реализации (`RmlUi`, материалы,
  звук, импульс и др.) в карточках приведены проверенные уточнения и
  исправленные сигнатуры; исходный `inventory/lua-api.json` по-прежнему
  отражает doc-аннотации, а уточнения вносятся генератором
  `SOURCE_ANOMALY_NOTES`/`SIGNATURE_OVERRIDES`.
