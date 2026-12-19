# Независимый выборочный аудит документации Recoil Engine 2026.11.11 (Agent 35)

**Дата снимка:** 2026-12-19 08:33 +07:00  
**Версия:** 2026.11.11, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, ветка `rel2611`  
**Checkout движка:** `/tmp/opencode/RecoilEngine` (HEAD совпадает с pinned commit)  
**Режим:** read-only; изменён только этот отчёт, `git commit/push` не выполнялись.  
**Примечание:** во время аудита главный агент параллельно обновлял репозиторий (в частности, в 08:28–08:31 появились `examples/s3o/README.md`, содержимое `docs/projects/s3o-examples.md`, `reports/AUDIT_REPORT.md`, `reports/FINAL_REPORT.md`, пересобран `COVERAGE.md`). Все выводы и номера строк ниже относятся к снимку 08:33.

## 1. Объём проверки

- Просмотрено/сверено более 60 страниц и документов из всех основных разделов: введение/установка (`docs/installation/prebuilt.md`, `build-from-source.md`, `linux-debian-ubuntu.md`), Lua и контексты (`docs/lua/index.md`, `luaintro.md`, `luaui.md`, `limitations.md`, `sandboxing-security.md`, `modules-errors.md`, `contexts-overview.md`), определения и юниты/оружие (`docs/definitions/*/index.md`, `docs/units/index.md`, `what-is-unit.md`, `docs/weapons/index.md`, `weapon-types.md`), модели/рендер (`docs/models/*`, `docs/rendering/index.md`, `docs/shaders/index.md`), карты/физика/аудио/экономика/механики/AI/UI/сеть/внутренности/производительность/форматы/конфигурация/отладка/инструменты/миграция/ограничения/глоссарий/tutorials/cookbook, проекты 01–26 (README и `docs/projects/*`, выборочно 15, 23, 24, 26, `index.md`, `templates.md`, `s3o-examples.md`), `benchmarks/`, `tools/s3o/`, `examples/s3o/`.
- Проверены все обязательные пути из задания (49 путей): **все существуют**.
- Проверены метрики и статусы в `README.md`, `docs/index.md`, `COVERAGE.md`, `CHANGELOG.md`, `reports/KNOWN_GAPS.md`, `inventory/*.json`.
- Проверены все 552 Markdown-страницы на пустоту/заглушки; 147 сгенерированных страниц сверены с `inventory/generated-docs.json` (118) и `inventory/generated-projects.json` (29).
- Проверены все 26 логов `reports/runtime/examples/*.log` и оба лога шаблонов; сверены маркеры и нефатальные сообщения.
- Pinned-ссылки: автоматически проверены **13 474 ссылки** в 519 файлах (`docs/`, `examples/`, `README.md`, `COVERAGE.md`, `CHANGELOG.md`, `reports/`) — все указывают на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, все 810 уникальных путей существуют в `/tmp/opencode/RecoilEngine`, все диапазоны строк валидны; дополнительно вручную/скриптом выборочно сверены **40 случайных ссылок** на соответствие цитируемого фрагмента (расхождений не найдено).
- Запущены: `python3 scripts/check_docs.py` (OK, 7141 относительная ссылка), `python3 scripts/check_examples.py` (OK; 26/26 проектов, 2 шаблона, 1 S3O-пример; Lua 305, Python 42, JSON 32), `python3 scripts/validate_inventory.py` (OK), `python3 -m unittest discover -s tests -v` (31 тест, OK), `/tmp/opencode/venv/bin/mkdocs build --strict --site-dir /tmp/opencode/agent35-site-final` (OK, ~38 с).

## 2. Найденные дефекты

### Critical

Не обнаружено.

### Major

1. **Битые ссылки на собственный GitHub-репозиторий во всех сгенерированных страницах проектов.**
   - Затронуто **516 ссылок в 28 файлах** `docs/projects/*.md`: во всех ссылках вида `Каталог проекта`, `Файлы проекта`, `См. также` используется `https://github.com/Sesdear/Recoil-Engine-Documentation-tree/...` и `...-Documentation-blob/...` вместо корректного имени репозитория `Recoil-Engine-Documentation-` с `/tree/` и `/blob/`.
   - Примеры: `docs/projects/01-hello-world.md:6,8`; `docs/projects/23-simple-game-ai.md:6,8,309,312`; `docs/projects/24-multiplayer-match.md:6,8,396`.
   - Причина: `scripts/generate_projects_docs.py:16` (`REPO = "https://github.com/Sesdear/Recoil-Engine-Documentation-"`) и склейки без `/` в строках `68-69,104,167,169,201,223,232` (аналогично в `scripts/generate_projects_docs.py`).
   - Исправление: формировать `f"{REPO}/blob/..."` / `f"{REPO}/tree/..."` (или включить слэш в константу), затем перегенерировать `docs/projects/`.

2. **Противоречивые устаревшие утверждения «проект не запускался в движке» у проектов 24 и 26.**
   - `docs/projects/24-multiplayer-match.md:35` и `examples/projects/24-multiplayer-match/README.md:28`: «**Важно:** проект не запускался в движке; start scripts не проверялись» — противоречит статусу headless runtime smoke в `docs/projects/24-multiplayer-match.md:6,318` и `examples/projects/24-multiplayer-match/README.md:311`.
   - `docs/projects/26-minimal-rts.md:285` и `examples/projects/26-minimal-rts/README.md:278`: «**В движке проект не запускался** — это ожидаемое проектное поведение по коду…» — противоречит статусу smoke в `docs/projects/26-minimal-rts.md:6,290` и `examples/projects/26-minimal-rts/README.md:283`.
   - Нужно переформулировать с учётом фактической проверки: headless smoke пройден, но полный матч/рендер/сетевые сценарии не проверялись (а для 24 — start-scripts с placeholder не проверялись парсером `CGameSetup`, но проект загружался через сгенерированный smoke start script).

3. **Завышенные/не подкреплённые сохранёнными артефактами `VERIFIED_RUNTIME` для LuaIntro/LuaMenu и ряда Lua-проверок.**
   - Единственная сохранённая runtime-проверка Lua: `tests/runtime/probe-game` содержит только `modinfo.lua`, `LuaRules/main.lua`, `LuaRules/draw.lua`, `LuaUI/main.lua`; `LuaIntro/main.lua` отсутствует. Лог `reports/runtime/probe-lua-facts.log` (39 строк) содержит только `[PROBE]` (synced), `[PROBE-U]` (unsynced), `[PROBE-UI]` (LuaUI). В `tests/runtime/README.md` заявлены только эти три контекста и ограниченный набор проверок.
   - При этом runtime-статусы/утверждения о LuaIntro/LuaMenu и расширенном наборе проверок есть в: `docs/lua/index.md:21-28` (заявлены `LuaIntro/main.lua`, `Script.GetSynced`, `Script.Kill`, `table.new`, `math.hypot`, отказ bytecode, `RmlUi` только в LuaUI); `docs/lua/luaintro.md:59,64,66,68,72`; `docs/lua/modules-errors.md:9,97,99`; `docs/lua/limitations.md:11,27,38,42,43`; `docs/lua/luaui.md:166`; `docs/lua/implementation.md:115`; `docs/lua/synced-vs-unsynced.md:62`; `docs/lua/sandboxing-security.md:25,27,67`; `docs/lua/debugging-performance.md:7,57`.
   - По исходникам эти сведения, вероятно, верны (`VERIFIED_SOURCE` подтверждается pinned-ссылками), но пометка `VERIFIED_RUNTIME` для непроверенных контекстов/функций нарушает правило соответствия статуса реально выполненной проверке. Нужно либо добавить `LuaIntro/main.lua` (и при необходимости `LuaMenu/main.lua`) в probe-игру/лог и сохранить его, либо понизить соответствующие пометки до `VERIFIED_SOURCE`/`PARTIAL` и явно указать, что runtime не проверялось.

### Minor

4. **`VERIFIED_RUNTIME` применён к метаданным GitHub API, а не к запуску движка.**
   - `docs/installation/prebuilt.md:33`: «`VERIFIED_RUNTIME` (имена ассетов получены с GitHub API на дату анализа)».
   - `docs/introduction/history-and-spring.md:75-76`: GitHub API релиза + `DOCUMENTED` / `VERIFIED_RUNTIME`.
   - Имена ассетов релиза — внешние метаданные GitHub API/`package.sh`/workflow; для них корректнее `DOCUMENTED`/`VERIFIED_SOURCE` (или отдельная пометка о проверке API), не приравнивая к runtime официального бинарника. (Проверка содержимого `/tmp/opencode/engine-bin` и `--version` — уже отдельная законная runtime-проверка в `prebuilt.md:82`.)

5. **Несуществующие имена Lua API в 4 местах (сокращения, вводящие в заблуждение).**
   - `docs/configuration/index.md:45` — `Spring.SetRulesParam`; `docs/configuration/modoptions.md:14` — `Spring.SetRulesParam`; `docs/performance/level4-architecture.md:25-26,37` — `Spring.SetRulesParam`/`Spring.GetRulesParam`.
   - В `inventory/lua-api.json` и исходниках (`LuaSyncedCtrl.cpp:171-175`, `LuaSyncedRead.cpp:130-170`) зарегистрированы только `Spring.SetGameRulesParam`, `SetTeamRulesParam`, `SetPlayerRulesParam`, `SetUnitRulesParam`, `SetFeatureRulesParam` и соответствующие `Get*RulesParam(s)`. Нужно заменить на реальные имена/обобщённое `Spring.Set*RulesParam`.
   - `docs/physics/falling-and-gravity.md:36` — «`Spring.GetUnitDefs`-поле `fallSpeed`/`unitFallSpeed`»; такой функции нет (в Lua поля `UnitDefs[unitDefID].fallSpeed`/`unitFallSpeed`). Заменить на `UnitDefs[...]`.

6. **Страница со статусом `VERIFIED_SOURCE` без pinned-ссылок на исходники.**
   - `docs/projectiles/visuals.md:3` заявляет `VERIFIED_SOURCE` и содержит множество утверждений с ссылками вида `WeaponDef.cpp#L282`, но в файле **0** гиперссылок на pinned commit (только текстовые упоминания файлов/строк). Аналогично `docs/models/s3o-tools.md` (локальные тесты `VERIFIED_TEST` обоснованы, но ссылки на `rts/Rendering/Models/3DModelDefs.hpp` нет). Рекомендуется добавить pinned-ссылки (особенно в `visuals.md`) или снизить статус до `PARTIAL`/`DOCUMENTED`.

7. **Неполный список нефатальных сообщений runtime smoke.**
   - `reports/runtime/README.md:36-43` перечисляет 3 сообщения, но во всех 26 логах также есть `Warning: [UDPListener::TryBindSocket] opening socket on loopback address...` (например, `reports/runtime/examples/01-hello-world.log:194`), а в `reports/runtime/examples/15-game-hud.log` — предупреждения `[RmlUi] No font face defined. Missing 'font-family' property` (70 вхождений в объединённом логе, 14 уникальных элементов HUD, начиная со строки 493). Это не ошибки загрузки (статус `headless smoke пройден` не опровергается), но список «наблюдавшихся нефатальных сообщений» и README проекта 15 стоит дополнить (либо исправить RCSS `font-family`).

8. **Расхождение определения метрики «страниц со статусами» между скриптами (не ошибка данных).**
   - `COVERAGE.md:59` и `inventory/coverage.json` дают `472` страницы со статусами и `929394` слова; `scripts/check_docs.py` печатает `478`. Причина: `scripts/generate_coverage.py:63` ищет только 6 статусов (`VERIFIED_SOURCE`, `VERIFIED_RUNTIME`, `VERIFIED_TEST`, `DOCUMENTED`, `PARTIAL`, `UNSUPPORTED`), а `check_docs.py` — расширенный `VALID_STATUSES` (включая `EXPERIMENTAL`, `DEPRECATED`, `REMOVED`, ...). Сами цифры `COVERAGE.md` совпадают с `inventory/coverage.json`; после пересборки 08:31 слова/строки совпадают с текущими. Стоит унифицировать список статусов, чтобы метрики не расходились.
   - `inventory/examples.json` `tested_runtime=28` = 26 проектов + 2 шаблона (плюс `s3o_examples=1`, `tested_static=1`), тогда как `COVERAGE.md:64` пишет «примеров 26»; это не противоречие, если явно указать «проектов 26 + шаблоны 2». Рекомендуется уточнить формулировку.

## 3. Что выглядит корректно

- **Наполнение и структура:** все 552 страницы непустые, H1 присутствует; 147 сгенерированных страниц (118 справочных + 29 проектов/шаблонов/S3O) совпадают с манифестами; 405 авторских; все 49 обязательных разделов/каталогов на месте. Временная заглушка `docs/projects/s3o-examples.md` («Материалы ещё не добавлены») на момент финального снимка уже заполнена содержимым `examples/s3o/README.md`.
- **Статусы проектов/шаблонов:** все 26 проектов и 2 шаблона имеют `headless runtime smoke пройден`; `reports/runtime/examples-smoke.json` — 26/26 passed; каждый из 26 логов содержит `finished loading and is now ingame`; оба лога шаблонов содержат ожидаемые маркеры (`minimal-game`: gadget/UI/GameStart/frame=0; `rts-starter`: gadget/HUD/spawned/frame=0). Оговорки про отсутствие OpenGL-рендера/HUD/полного матча присутствуют и в целом честны.
- **Pinned-ссылки:** 13 474 ссылки — 0 неверных commit, 0 отсутствующих путей, 0 выходов за границы файлов; 810 уникальных файлов; не-pinned ссылок на ветки/теги RecoilEngine не найдено; 40 выборочных ссылок соответствуют окружающему коду.
- **Ключевые числа согласованы с `inventory/*.json`:** 1674 записи Lua API (1373 call-out + 126 методов + 175 call-in), 966 констант/полей, 348 переменных конфигурации (347 runtime + `test` только в `#ifdef DEBUG`, подтверждено `ConfigVariable.cpp:54` и `inventory/runtime/configs.json`), 26 проектов, 2 шаблона, 147 сгенерированных страниц (118+29), 552 страницы (147+405), 253 поля UnitDefs, 182 тега WeaponDefs + 130 Lua-полей, 43 поля FeatureDefs, 33 ключа MoveDefs + 14 Lua-полей, 2530 C/C++ файлов (1527 проект + 1003 vendored), 3564 doc-блоков (`inventory/coverage.json`).
- **Проверки:** `check_docs.py`, `check_examples.py`, `validate_inventory.py`, `unittest` (31 тест), `mkdocs build --strict` — успешно. Ссылки на `reports/AUDIT_REPORT.md` и `reports/FINAL_REPORT.md` в `CHANGELOG.md`/`PROGRESS.md`/`TASKS.md` на момент снимка валидны (файлы созданы 08:29–08:32).
- **Литералы `TODO`/`FIXME` (4 строки, допустимы как цитаты исходников, не заглушки):**
  - `docs/economy/index.md:56` — цитата `FIXME: DELETE ME` из `LuaSyncedCtrl.cpp`/`LuaSyncedRead.cpp` (заглушки fuel);
  - `docs/economy/custom-resources.md:11` — та же цитата `FIXME: DELETE ME`;
  - `docs/economy/resources-metal-energy.md:58` — цитата `FIXME: tidal part should be under "if (activated)"?` (`Unit.cpp:1175`);
  - `docs/game-mechanics/visibility-fog-of-war-los-radar-sonar.md:72` — цитата `//TODO handle ingame alliances` (`LosHandler.cpp:987`).
- **Других пустых/недописанных страниц, битых относительных ссылок или неактуальных «не запускался» (кроме п. 2) не найдено.**

## 4. Рекомендуемые действия главному агенту (по приоритету)

1. Исправить `scripts/generate_projects_docs.py` (слэш перед `blob`/`tree`) и перегенерировать `docs/projects/*.md` (516 ссылок).
2. Исправить устаревшие фразы в `examples/projects/24-multiplayer-match/README.md:28`, `examples/projects/26-minimal-rts/README.md:278` и перегенерировать `docs/projects/24-multiplayer-match.md`, `26-minimal-rts.md`.
3. Привести runtime-статусы LuaIntro/LuaMenu в соответствие с артефактами: либо расширить `tests/runtime/probe-game` + перезапустить probe и сохранить лог, либо заменить `VERIFIED_RUNTIME` на `VERIFIED_SOURCE`/`PARTIAL` в перечисленных страницах (`docs/lua/index.md`, `luaintro.md`, `modules-errors.md`, `limitations.md`, `luaui.md`, `implementation.md`, `synced-vs-unsynced.md`, `sandboxing-security.md`, `debugging-performance.md`).
4. Исправить статусы/имена API: `prebuilt.md:33`, `history-and-spring.md:75-76`; `Spring.SetRulesParam`/`GetRulesParam` → реальные `Set*RulesParam`/`Get*RulesParam`; `Spring.GetUnitDefs` → `UnitDefs[...]`.
5. Добавить pinned-ссылки в `docs/projectiles/visuals.md` (и при желании в `docs/models/s3o-tools.md`), дополнить `reports/runtime/README.md` реальными warning-сообщениями (UDP loopback, RmlUi font-family для 15-game-hud), унифицировать подсчёт статусов в `generate_coverage.py`.
