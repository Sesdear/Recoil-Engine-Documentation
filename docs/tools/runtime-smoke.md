# Runtime smoke-тест примеров (`run_runtime_smoke.py`)

Скрипт [`scripts/run_runtime_smoke.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/scripts/run_runtime_smoke.py)
позволяет проверить игровой проект или шаблон запуском официального
`spring-headless` **2026.11.11** без внешней карты. Движок поддерживает
встроенный генератор пустой карты: в start script достаточно указать
`InitBlank=1` и произвольное `MapName=BlankTest`, а размер карты задать
опциями `[MAPOPTIONS] { blank_map_x=64; blank_map_y=64; blank_map_height=50; }`
(см. `rts/Map/Generation/BlankMapGenerator.cpp` и `rts/Game/PreGame.cpp`, строки
`CPreGame::StartServer` → `CBlankMapGenerator::Generate` — технические
подробности в свёрнутом блоке ниже).

## Что делает скрипт

1. Создаёт временный каталог в `/tmp/opencode` и копирует туда
   `spring-headless`, `base/`, `fonts/`, `LuaUI/`, `AI/`, `examples/`,
   `libunitsync.so`, `luaui.lua`, `ctrlpanel.txt`, `cmdcolors.txt` и
   `springsettings.cfg` из распакованного релиза (портативный режим
   определяется наличием `libunitsync.so` + `springsettings.cfg` и
   записываемым каталогом).
2. Копирует проверяемый каталог как `games/<archive-name>.sdd`.
3. Генерирует start script на одного локального игрока с `IsHost=1`,
   `InitBlank=1`, `RecordDemo=0`, `[MODOPTIONS] LuaRules=1; LuaGaia=0;`.
4. Запускает `spring-headless`, ждёт `--timeout` секунд (матч не завершается
   сам), затем завершает процесс; объединённый stdout + `infolog.txt`
   проверяется на маркеры `--markers` и запрещённые `--forbidden`.
5. При успехе сохраняет лог в `--out-log` для отчёта.

Скрипт не изменяет каталог релиза движка и не требует правки исходников
движка.

## Пример: минимальный шаблон

```bash
python3 scripts/run_runtime_smoke.py \
  --engine-dir /tmp/opencode/engine-bin \
  --project-dir examples/templates/minimal-game \
  --game-type "Minimal Recoil Game 0.1.0" \
  --timeout 20 \
  --markers "[minimal-game] synced gadget initialized" \
            "[minimal-game] GameStart" \
            "[minimal-game] LuaUI widget initialized" \
            "[minimal-game] frame=0" \
  --out-log reports/runtime/minimal-game-headless.log
```

Ожидаемый вывод: `RUNTIME SMOKE OK`. Подтверждённые строки лога
(`reports/runtime/minimal-game-headless.log`):

```text
[minimal-game] synced gadget initialized
[minimal-game] LuaUI widget initialized
[minimal-game] GameStart, teams:, 1, units:, 0
[minimal-game] frame=0 time=0.0s units=0
```

## Пример: расширенный шаблон

```bash
python3 scripts/run_runtime_smoke.py \
  --engine-dir /tmp/opencode/engine-bin \
  --project-dir examples/templates/rts-starter \
  --game-type "RTS Starter 0.1.0" \
  --timeout 28 \
  --markers "gadget initialized" "HUD widget initialized" "spawned" \
  --out-log reports/runtime/rts-starter-headless.log
```

Подтверждено (лог `reports/runtime/rts-starter-headless.log`):
инициализация гаджета и HUD, `spawned aurora_builder (unitID=10432) for team 0`,
`team 0 -> faction aurora`, `frame=0 time=0s units=1`; ошибок парсинга
defs/S3O в логе нет.

## Пример: проверка фактов о Lua-контекстах

```bash
python3 scripts/run_runtime_smoke.py \
  --engine-dir /tmp/opencode/engine-bin \
  --project-dir tests/runtime/probe-game \
  --game-type "Doc Probe 1.0" \
  --timeout 18 --markers "[PROBE] DONE" \
  --out-log reports/runtime/probe-lua-facts.log
```

Результат (`reports/runtime/probe-lua-facts.log`) подтверждает: `CallAsTeam`
и `SendToUnsynced` — глобальные функции, `Spring.CallAsTeam`/`Spring.SendToUnsynced`
отсутствуют; `Spring.GetUnitCOBValue`/`SetUnitCOBValue` находятся в `Spring`,
а не в `Spring.UnitScript`; `require`/`package`/`dofile`/`loadfile` удалены в
split-контекстах LuaRules; `debug` в synced пуст; `SYNCED` доступна только в
unsynced LuaRules. См. [Lua → контексты](../lua/contexts-overview.md) и
[важные фактические уточнения](../lua/index.md#важные-фактические-уточнения).

## Пакетная проверка примеров

Для всех `examples/projects/*` используется
[`scripts/smoke_all_examples.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/scripts/smoke_all_examples.py):
он читает `name`/`version` из `modinfo.lua`, запускает
`run_runtime_smoke.py` с маркером `finished loading and is now ingame` и
сохраняет результаты в `reports/runtime/examples-smoke.json` и
`reports/runtime/examples/*.log`.

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| `RUNTIME SMOKE OK` не появляется, хотя игра загрузилась | Маркер не совпадает с реальным выводом `Spring.Echo` | Маркер должен быть точной подстрокой; `Spring.Echo` разделяет аргументы запятой (`[tag], message`) |
| Ошибка `Failed to load: BlockUserWidgets.lua` в логе | Известный дефект basecontent официального релиза 2026.11.11 (отсутствует файл) | Нефатально для `LuaHandler`-виджетов; см. `reports/runtime/README.md` |
| Предупреждение `Could not finalize groundFX texture atlas` | В headless нет GL-контекста | Ожидаемо, не влияет на симуляцию |
| Скрипт не находит движок/`libunitsync.so` | Неверный `--engine-dir` или неполный распакованный релиз | Укажите каталог распакованного релиза целиком |
| Тест падает по таймауту | `--timeout` слишком мал для загрузки/инициализации | Увеличьте `--timeout`; проверьте маркеры и лог |
| Визуальный баг/чёрная текстура не пойманы | Headless не рендерит (`DrawScreen`, `gl.*`, RmlUi, звук) | Проверяйте визуал обычным `spring` (или `--background-window`) |
| `--markers`/`--forbidden` не срабатывают на `Spring.Echo("a", "b")` | Вывод содержит запятую/пробелы между аргументами | Ищите подстроку с учётом формата вывода; проверяйте сохранённый лог |

## Ограничения

- **Headless не рендерит:** `DrawScreen`, `gl.*`, RmlUi-окно, звук, работа с
  GPU и длительный бой требуют графического запуска. Проверяются загрузка
  контента, инициализация Lua-контекстов, `GameStart`/первые `GameFrame`.
- **Официальный релиз 2026.11.11** содержит дефект basecontent: отсутствует
  `LuaUI/SystemWidgets/BlockUserWidgets.lua`, из-за чего в логе появляется
  `Error: Failed to load: BlockUserWidgets.lua`; это нефатально для
  `LuaHandler`-виджетов и зафиксировано в
  [`reports/runtime/README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/reports/runtime/README.md).
- В headless также выводится `Could not finalize groundFX texture atlas` —
  следствие отсутствия GL-контекста, не влияет на симуляцию.
- Маркеры должны быть подстроками реального вывода `Spring.Echo` (учтите, что
  `Spring.Echo` разделяет аргументы запятой: `[tag], message`).
- Скрипт использует временный каталог в `/tmp/opencode`; при отсутствии прав
  на запись или места запуск завершится ошибкой.

## Связанные разделы

- [Шаблоны проектов](../project-structure/templates.md)
- [Установка → готовая сборка](../installation/prebuilt.md)
- [Конфигурация → start scripts](../configuration/start-scripts.md)
- [Практические проекты](../projects/index.md)
- [Инструменты](index.md), [Отладка](../debugging/index.md)

??? note "Внутреннее устройство движка (C++)"
    - Генератор пустой карты вызывается из `CPreGame::StartServer` →
      `CBlankMapGenerator::Generate` (`rts/Map/Generation/BlankMapGenerator.cpp`,
      `rts/Game/PreGame.cpp`).
    - Генератор понимает параметры `[MAPOPTIONS]`: `blank_map_x`,
      `blank_map_y`, `blank_map_height`, `blank_map_color_r/g/b`, legacy
      `new_map_*`, а также `blank_map_maxmetal`, `blank_map_extractorradius`,
      `blank_map_splat*`.
    - Пустая карта создаётся как `CVirtualArchive` в памяти и не требует
      внешнего файла карты в `maps/`.

??? info "Источники и проверка достоверности"
    - Факты о запуске подтверждены логами из `reports/runtime/`:
      `minimal-game-headless.log`, `rts-starter-headless.log`,
      `probe-lua-facts.log`, `examples-smoke.json`, а также
      `reports/runtime/README.md`.
    - Зависимость от генератора пустой карты:
      `rts/Map/Generation/BlankMapGenerator.cpp`, `rts/Game/PreGame.cpp`.
    - Поведение скриптов описано по их коду в репозитории документации;
      отдельного запуска в этом окружении не выполнялось (`PARTIAL` для
      повторной проверки).

## Следующий шаг

Если smoke-тест прошёл, а в игре есть проблема с загрузкой или Lua, переходите
к [../troubleshooting/index.md](../troubleshooting/index.md); для отладки
подробностей — [../debugging/index.md](../debugging/index.md).
