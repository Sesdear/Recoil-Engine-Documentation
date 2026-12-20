<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 15-game-hud — игровой HUD на RmlUi

**Каталог проекта:** [`examples/projects/15-game-hud/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/15-game-hud/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`hud_demo_gameplay.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaRules/Gadgets/hud_demo_gameplay.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaRules/main.lua), [`hud_fallback.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/Widgets/hud_fallback.lua), [`rml_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/Widgets/rml_hud.lua), [`rml_hud.rcss`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/Widgets/rml_hud.rcss), [`rml_hud.rml`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/Widgets/rml_hud.rml), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/main.lua), [`rml_setup.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/rml_setup.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/README.md), [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/assets.json), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/gamedata/movedefs.lua), [`sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/gamedata/sidedata.lua), [`unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/gamedata/unitdefs.lua), [`weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/gamedata/weapondefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/modinfo.lua), [`hud_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/objects3d/hud_commander.s3o), [`hud_generator.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/objects3d/hud_generator.s3o), [`hud_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/objects3d/hud_tank.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/tools/generate_assets.py), [`hud_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/unittextures/hud_unit.tga)

Проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): HUD на RmlUi (`.rml` + `.rcss`
+ LuaUI) с панелью ресурсов, выбранных юнитов, команд/подсказок и минимальный
запасной OpenGL-виджет, который включается, если RmlUi недоступен.

## Назначение

- Показать минимальный работающий комплект игровой игры для RmlUi HUD:
  `modinfo.lua`, `gamedata/`, synced-гаджет и LuaUI-виджет.
- Продемонстрировать реальный RmlUi-цикл в LuaUI: создание общего контекста
  `shared` с `dp_ratio`, `OpenDataModel`, загрузка `.rml`, обновление
  DataModel в `Update(dt)`, обработчик кнопки `onclick`, очистка в
  `Shutdown`.
- Показать оформление RML/RCSS с учётом ограничений Recoil RmlUi (единицы
  `dp`, альфа RGBA 0–255, `border` без `solid`, `data-if`).
- Дать минимальный fallback-виджет `hud_fallback.lua` с `gl.Rect`/`gl.Text`
  на случай, если `RmlUi` равен `nil` (например, окружение без RmlUi).

## Требования

- Recoil Engine `2026.11.11` с RmlUi (см. `RmlUi` в LuaUI; в `2026.11.11`
  RmlUi доступен в LuaUI).
- Карта в `maps/`; полное имя игры — `Rml HUD Demo 0.1.0`.
- `bash`, `zip`/`7z`, Python 3 для генерации ассетов, `luac` для проверки.
- Шрифт: проект не загружает собственный TTF; используется шрифт движка
  (`fonts/FreeSansBold.otf` загружается в `RmlUi_Backend.cpp`).

## Структура

```text
15-game-hud/
├── modinfo.lua
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua                # ground_small
│   ├── sidedata.lua                # HudDemo, startUnit hud_commander
│   ├── unitdefs.lua                # hud_commander, hud_generator, hud_tank
│   └── weapondefs.lua              # noweapon, hud_cannon
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── hud_demo_gameplay.lua   # спавн командира и стартовые ресурсы
├── LuaUI/
│   ├── main.lua
│   ├── rml_setup.lua               # контекст shared, dp_ratio, курсоры
│   └── Widgets/
│       ├── rml_hud.lua             # RmlUi-виджет
│       ├── rml_hud.rml             # разметка HUD
│       ├── rml_hud.rcss            # стили HUD
│       └── hud_fallback.lua        # минимальный OpenGL HUD, если RmlUi нет
├── objects3d/                      # hud_commander/generator/tank.s3o
├── unittextures/hud_unit.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

## Ресурсы и модели

Модели `hud_commander.s3o`, `hud_generator.s3o`, `hud_tank.s3o` и текстура
`hud_unit.tga` генерируются процедурно из `assets.json` скриптом
`tools/generate_assets.py` (формат S3O по `s3o.h`/`S3OParser.cpp`, TGA 32-bit
BGRA). Сторонние файлы не используются. При отсутствии `objects3d/` генератор
автоматически запускается из `pack.sh`.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/15-game-hud.sdz
./pack.sh sd7        # dist/15-game-hud.sd7
```

Запуск в движке (пример с изолированным data-dir):

```bash
cp dist/15-game-hud.sdz "$DATA_DIR/games/"
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         --game "Rml HUD Demo 0.1.0" --map "<имя карты>"
```

Для разработки без упаковки можно скопировать каталог в
`$DATA_DIR/games/15-game-hud.sdd`.

## Объяснение реализации

### Игровая часть

`LuaRules/Gadgets/hud_demo_gameplay.lua` (synced) в `GameStart` создаёт
`hud_commander` на стартовой позиции каждой не-Gaia команды (если мир пуст) и
выдаёт 1000 металла/энергии. `hud_commander` может построить
`hud_generator` (+2 metal/s, +6 energy/s, storage 500) и `hud_tank`
(`hud_cannon` типа `LaserCannon`).

### RmlUi: настройка и данные

- `LuaUI/rml_setup.lua` (адаптировано из
  `doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md`
  и `cont/LuaUI/rml_setup.lua`): при наличии `RmlUi` получает или создаёт
  контекст `shared` через `RmlUi.GetContext`/`RmlUi.CreateContext`, считает
  `dp_ratio = min(viewSizeX/1920, viewSizeY/1080) * ui_scale` (с нижней
  границей 0.5) и задаёт алиасы курсоров `default → cursornormal`,
  `pointer → Move`.
- `LuaUI/Widgets/rml_hud.lua`:
  - `GetInfo()` возвращает `name`, `desc`, `author`, `date`, `license`,
    `layer`, `enabled`.
  - `Initialize`: проверяет `RmlUi`; вызывает `rml_setup.lua` через
    `VFS.Include("luaui/rml_setup.lua", nil, VFS.RAW_FIRST)` (если контекст ещё
    не создан); сохраняет результат `widget.rmlContext:OpenDataModel(...)` в
    `dataHandle` (обязательно — при утечке результата движок может упасть при
    обращении RML к модели, см. документацию RmlUi);
  - загружает `luaui/widgets/rml_hud.rml` через
    `LoadDocument(path, widget)` (в C++ `Context.cpp` лямбда принимает второй
    аргумент `widget` и помещает его в Lua-окружение документа как
    `widget` — это используется для `onclick="widget:ToggleHelp()"`);
  - вызывает `document:ReloadStyleSheet()` и `document:Show()`;
  - `Update(dt)` раз в 0.1 с обновляет поля DataModel: `metal`, `metal_flow`,
    `energy`, `energy_flow`, `game_time`, `selected_count`, `selected_name`,
    `selected_health`, `selected_status`, `command_text`. Присваивание
    `dataHandle.<field> = value` помечает переменную dirty и вызывает
    перерисовку RmlUi; вложенные таблицы не используются, чтобы не требовался
    `__SetDirty`;
  - `ToggleHelp()` переключает `help_visible` (связано с `data-if` в RML);
  - `Shutdown` закрывает документ и удаляет DataModel.
- `LuaUI/Widgets/hud_fallback.lua`: если глобальный `RmlUi` присутствует,
  сразу вызывает `widgetHandler:RemoveWidget()`; иначе рисует компактную
  строку металла/энергии/времени через `gl.Rect`/`gl.Text`.

### Разметка и стили

- `rml_hud.rml` — корректный XML (`<rml><head>...<body>...`) с
  `data-model="hud_model"`, тремя панелями (`resource-panel`,
  `selected-panel`, `command-panel`), кнопкой
  `onclick="widget:ToggleHelp()"` и условной панелью справки
  `data-if="help_visible"`. Подключение стилей:
  `<link type="text/rcss" href="rml_hud.rcss"/>` (относительно каталога
  документа).
- `rml_hud.rcss` использует `dp`-единицы, `position: absolute`,
  `background-color: rgba(8, 16, 26, 200)` (альфа 0–255, не 0–1!),
  `border: 1dp #4e8fb0` (без `solid`), `border-radius`, `pointer-events: auto`;
  из-за отсутствия встроенных стилей RmlUi все нужные свойства заданы явно.

```mermaid
flowchart LR
  G["hud_demo_gameplay.lua<br/>(synced)"] -->|"CreateUnit / ресурсы"| E["Движок"]
  W["rml_hud.lua<br/>(LuaUI widget)"] -->|"OpenDataModel / LoadDocument"| C["RmlUi Context 'shared'"]
  W -->|"Update 0.1 c:<br/>GetTeamResources,<br/>GetSelectedUnits,<br/>GetUnitHealth,<br/>GetUnitCmdDescs"| DM["DataModel hud_model"]
  DM --> R["rml_hud.rml + rml_hud.rcss"]
  C -->|"GetContext/Update/Render"| RF["RmlUi Backend (движок)"]
```

## Ожидаемый результат

- В `infolog.txt`/stdout: `[rml-hud] RmlUi HUD initialized` (или сообщение об
  ошибке загрузки RML/контекста, если RmlUi недоступен/файл не найден),
  `[rml-hud] gameplay gadget started, units: ...`; при отключённом RmlUi —
  `[rml-hud] fallback OpenGL HUD active`.
- Вверху слева видны три панели RmlUi: ресурсы команды (Metal/Energy со
  скоростью), выбранные юниты (количество, имя, HP, статус), команды и
  подсказка; внизу справа — время; кнопка «Показать/скрыть справку»
  переключает панель справки; при выборе командира/танка обновляются
  HP/статус/список команд.
- При отсутствии RmlUi отображается минимальная строка `Metal ... Energy ...
  t=...` через `gl.Text`.

Скриншоты не приложены (в репозиторий не добавлялись бинарные изображения);
описание ожидаемого вида выше является проектным, а не снятым с запущенного
движка.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/15-game-hud.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; использован
  Lua-5.1-совместимый синтаксис);
- `rml_hud.rml` разобран парсером XML Python (`xml.etree.ElementTree`) —
  документ хорошо сформирован; RCSS проверен только визуально/статически
  (отдельного валидатора RCSS в окружении нет);
- `assets.json` и генератор ассетов: созданы 3 S3O и `hud_unit.tga`;
- `./pack.sh sdz` создал архив `dist/15-game-hud.sdz`; в архиве присутствуют
  `rml_hud.rml`, `rml_hud.rcss`, `rml_setup.lua`, `hud_fallback.lua`,
  `gamedata/`, `objects3d/`, `unittextures/`;
- API `RmlUi.GetContext`, `RmlUi.CreateContext`, `OpenDataModel`,
  `LoadDocument`, `Document:ReloadStyleSheet/Show/Close`,
  `Context:RemoveDataModel` сверены с `rts/Rml/SolLua/bind/Context.cpp`,
  `Global.cpp`, `Document.cpp` (включая второй аргумент `widget` у
  `LoadDocument`, не отражённый в аннотации inventory);
- `modinfo.lua` и схема загрузки `LuaUI`/`LuaRules` сверены с шаблонами и
  `ArchiveScanner.cpp`.

Не проверялось: фактический рендер RmlUi и загрузка `rml_hud.rcss` в
рантайме (в т. ч. разрешение относительного `href="rml_hud.rcss"` файловым
интерфейсом VFS), обновление DataModel через Sol2, клики по кнопке,
поведение `data-if`, отображение шрифта, запуск с картой.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 - <<'PY'
import xml.etree.ElementTree as ET
ET.parse('LuaUI/Widgets/rml_hud.rml')
print('RML XML OK')
PY
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/15-game-hud.sdz | head -40
```

## Ограничения и риски

- Проект не загружает собственный шрифт; при отсутствии шрифта по умолчанию
  в окружении RmlUi текст может не отобразиться — тогда добавьте
  `RmlUi.LoadFontFace("fonts/FreeSansBold.otf", true)` в `rml_setup.lua`.
- В headless runtime smoke RmlUi пишет `Warning: [RmlUi] No font face defined.
  Missing 'font-family' property.` для элементов без явного `font-family`
  (70 вхождений в объединённом логе, 14 уникальных элементов); загрузка HUD и
  матч продолжаются. Для графического запуска задайте `font-family` в
  `rml_hud.rcss` или загрузите шрифт.
- Относительный путь `href="rml_hud.rcss"` в `<link>` проверен только
  статически; если файловый интерфейс RmlUi в вашей сборке требует полный
  путь от корня VFS, замените на `luaui/widgets/rml_hud.rcss`.
- `RmlUi` может отсутствовать в нестандартных/урезанных сборках; тогда
  HUD-виджет отключается, а `hud_fallback.lua` остаётся активным.
- Контекст `shared` создаётся один раз на LuaUI (`RmlGuard`); при
  перезагрузке виджета он переиспользуется, а DataModel/document
  пересоздаются.
- Нет локализации, прокрутки списка выбранных юнитов и иконок; при
  нескольких выбранных юнитах показывается первый и число остальных.

## Источники

- [`doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md) — руководство RmlUi, ограничения RML/RCSS (`DOCUMENTED`).
- [`rts/Rml/SolLua/bind/Context.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp) — `LoadDocument`, `OpenDataModel`, `Update`, `Render` (`VERIFIED_SOURCE`).
- [`rts/Rml/SolLua/bind/Global.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp) — `RmlUi.GetContext`, `CreateContext`, `LoadFontFace` (`VERIFIED_SOURCE`).
- [`rts/Rml/SolLua/bind/DataModel.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/DataModel.cpp) — работа с `SolLuaDataModel` (`VERIFIED_SOURCE`).
- [`rts/Rml/Backends/RmlUi_Backend.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp) — инициализация RmlUi, шрифт по умолчанию, автообновление контекстов (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp) — инициализация RmlUi для LuaUI (`VERIFIED_SOURCE`).
- [`cont/LuaUI/rml_setup.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/rml_setup.lua) — пример настройки курсоров (`VERIFIED_SOURCE`).

См. также [руководство RmlUi](../user-interface/rmlui.md) и
шаблоны [minimal-game](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/README.md),
[rts-starter](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md).

<div class="lesson-nav" markdown>

[← 14-production-chain — производственная цепочка](14-production-chain.md){ .md-button }

[Далее: 16-custom-widget — пользовательский LuaUI-виджет →](16-custom-widget.md){ .md-button .md-button--primary .lesson-next }

</div>
