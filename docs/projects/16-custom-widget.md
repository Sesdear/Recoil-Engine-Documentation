<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 16-custom-widget — пользовательский LuaUI-виджет

**Каталог проекта:** [`examples/projects/16-custom-widget/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/16-custom-widget/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`widget_demo_gameplay.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/LuaRules/Gadgets/widget_demo_gameplay.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/LuaRules/main.lua), [`coord_overlay.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/LuaUI/Widgets/coord_overlay.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/README.md), [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/assets.json), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/gamedata/movedefs.lua), [`sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/gamedata/sidedata.lua), [`unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/gamedata/unitdefs.lua), [`weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/gamedata/weapondefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/modinfo.lua), [`wd_builder.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/objects3d/wd_builder.s3o), [`wd_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/objects3d/wd_tank.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/tools/generate_assets.py), [`wd_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/unittextures/wd_unit.tga)

Проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): полноценный пример Widget'а
`Coordinate & Selection Overlay` — оверлей координат камеры/курсора, FPS,
времени, статистики выбранного юнита и мировых маркеров, с горячей клавишей
`F8`, сворачиванием панели по клику на заголовок, `IsAbove`/`GetTooltip` и
сохранением видимости в конфигурации.

## Назначение

- Показать жизненный цикл Widget в LuaUI: `GetInfo()`, `Initialize()`,
  `Update(dt)`, `KeyPress`, `MousePress`, `IsAbove`, `GetTooltip`,
  `DrawScreen`, `DrawWorld`, `Shutdown()`.
- Продемонстрировать обработку ввода: горячая клавиша через
  `Spring.GetKeyCode("f8")`, переключение состояния и `Spring.SetConfigInt`,
  клик мышью по заголовку панели в экранных координатах LuaUI.
- Показать чтение состояния мира из LuaUI: `Spring.GetViewGeometry`,
  `Spring.GetCameraPosition`, `Spring.GetCameraDirection`,
  `Spring.GetMouseState`, `Spring.TraceScreenRay`, `Spring.GetSelectedUnits`,
  `Spring.GetUnitDefID`, `Spring.GetUnitPosition`, `Spring.GetUnitVelocity`,
  `Spring.GetUnitHealth`, `Spring.GetUnitLosState`, `Spring.IsUnitInLos`,
  `Spring.IsUnitInRadar`, `Spring.GetUnitIsCloaked`, `Spring.GetFPS`.
- Дать минимальную игровую сцену (`gamedata/`, synced-гаджет) со строителем и
  двумя танками, чтобы виджет было на чём проверять.

## Требования

- Recoil Engine `2026.11.11`, карта в `maps/`, полное имя игры —
  `Widget Overlay Demo 0.1.0`.
- `bash`, `zip`/`7z`, Python 3 для генерации моделей, `luac` для проверки.
- Виджет работает в LuaUI; для рендера нужен обычный `spring` (в headless
  `gl.*`-вызовы не рисуют, но загрузка LuaUI возможна).

## Структура

```text
16-custom-widget/
├── modinfo.lua
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua
│   ├── sidedata.lua                # WidgetDemo, startUnit wd_builder
│   ├── unitdefs.lua                # wd_builder, wd_tank
│   └── weapondefs.lua              # noweapon, wd_gun
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── widget_demo_gameplay.lua  # builder + 2 tank на команду
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── coord_overlay.lua       # пример пользовательского виджета
├── objects3d/                      # wd_builder.s3o, wd_tank.s3o
├── unittextures/wd_unit.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

## Ресурсы и модели

`objects3d/wd_builder.s3o`, `objects3d/wd_tank.s3o` и `wd_unit.tga`
генерируются из `assets.json` скриптом `tools/generate_assets.py`. Формат
S3O соответствует `rts/Rendering/Models/s3o.h`/`S3OParser.cpp`, TGA —
несжатый 32-битный BGRA. Чужие ассеты не используются.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/16-custom-widget.sdz
./pack.sh sd7        # dist/16-custom-widget.sd7
```

```bash
cp dist/16-custom-widget.sdz "$DATA_DIR/games/"
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         --game "Widget Overlay Demo 0.1.0" --map "<имя карты>"
```

## Объяснение реализации

### Жизненный цикл виджета

Обработчик `LuaHandler/handler.lua` (подключается из `LuaUI/main.lua`) находит
`LuaUI/Widgets/coord_overlay.lua`, вызывает `widget:GetInfo()` (поля `name`,
`desc`, `author`, `date`, `license`, `layer`, `enabled`), затем
`widget:Initialize()`. Далее обработчик вызывает call-in'ы, реализованные в
виджете:

| Call-in | Что делает виджет |
|---|---|
| `Initialize()` | читает `coord_overlay_visible` из `Spring.GetConfigInt`, получает код клавиши `Spring.GetKeyCode("f8")`, пишет приветствие в лог. |
| `Update(dt)` | накапливает время; каждые 0.05 с вызывает `RefreshState()` (геометрия вида, FPS, кадр, время, камера, курсор, `TraceScreenRay`, выбранный юнит, LOS/radar/cloak). |
| `KeyPress(key, mods, isRepeat)` | по `F8` (без повтора) инвертирует `visible`, сохраняет в `Spring.SetConfigInt` и возвращает `true` (остановить цепочку). |
| `MousePress(x, y, button)` | по ЛКМ внутри заголовка панели переключает `expanded` и возвращает `true`; клик внутри тела панели поглощается; вне панели возвращает `false`. |
| `IsAbove(x, y)` | возвращает `true`, если курсор над видимой панелью (условие для `GetTooltip`/`MousePress`). |
| `GetTooltip(x, y)` | возвращает подсказку по заголовку/панели. |
| `DrawScreen(viewSizeX, viewSizeY)` | рисует панель (`gl.Rect`, `gl.Text`): состояние оверлея, кадр/время/FPS, позицию камеры и направление взгляда, мировые координаты под курсором, число выбранных, имя/HP/позицию/скорость/статус первого выбранного юнита. |
| `DrawWorld()` | рисует мировые маркеры (`gl.BeginEnd(GL.LINES/LINE_LOOP)`, `gl.LineWidth`, `gl.DepthTest(false)`): вертикальную стойку и крест в точке под курсором, кольцо вокруг выбранного юнита. |
| `Shutdown()` | пишет сообщение о выгрузке. |

### Система координат и ввод

Все экранные call-in'ы LuaUI используют координаты области вида с началом в
**левом нижнем углу**: `Spring.GetMouseState` возвращает
`x = mouse.x - viewPosX`, `y = viewSizeY - mouse.y - 1`; `MousePress`,
`IsAbove`, `GetTooltip` получают те же координаты (`LuaHandle.cpp`,
`LuaUnsyncedRead.cpp`). Поэтому `GetPanelRect(viewSizeX, viewSizeY)` считает
панель от верхнего края (`panelTop = viewSizeY - 16`), а `DrawScreen` рисует её
в тех же координатах `gl.Rect(x1, y1, x2, y2)`. `TraceScreenRay` вызывается с
координатами `Spring.GetMouseState` (так же, как в официальных примерах
`camera_smooth_move.lua`/`gui_hilight_unit.lua`).

### Данные состояния

- `state` хранит кешированные значения, обновляемые в `RefreshState()`:
  `fps`, `frame`, `time`, `camX/Y/Z`, `dirX/Y/Z`, `mouseX/Y`,
  `groundValid/groundX/Y/Z` (таблица координат из `TraceScreenRay(mx, my, true)`),
  `selectedCount`, `selName`, `selHealth/selMaxHealth`, `selX/Y/Z`,
  `selSpeed`, `selStatus` (биты `GetUnitLosState` в hex, `inLOS`, `inRadar`,
  `cloaked`).
- Если выбран юнит вне области видимости/не принадлежит союзнику,
  `Spring.GetUnitPosition`/`GetUnitHealth` могут вернуть `nil`; код
  подставляет нули/прочерки и не падает.

### Демо-сцена

`LuaRules/Gadgets/widget_demo_gameplay.lua` (synced) в `GameStart` создаёт
`wd_builder` и два `wd_tank` на стартовой позиции каждой не-Gaia команды (если
мир пуст) и выдаёт по 900 металла/энергии. `wd_tank` вооружён `wd_gun`
(`LaserCannon`).

```mermaid
sequenceDiagram
  participant H as LuaHandler (LuaUI)
  participant W as coord_overlay.lua
  participant E as Spring API
  E-->>H: каждый draw frame Update(dt)
  H->>W: Update(dt)
  W->>E: GetViewGeometry/GetCamera*/GetMouseState
  W->>E: TraceScreenRay(mx,my,true)
  W->>E: GetSelectedUnits/GetUnit*/GetUnitLosState
  E-->>H: DrawWorld / DrawScreen
  H->>W: DrawWorld()
  H->>W: DrawScreen(viewSizeX, viewSizeY)
  E-->>H: KeyPress/MousePress
  H->>W: KeyPress(key)
  W-->>H: true (F8 обработан)
```

## Ожидаемый результат

- В логе: `[widget-overlay] initialized: F8 toggles overlay, click header to
  collapse`; в игре на старте — `spawned demo units: ...` (3 юнита на
  команду).
- Вверху слева (при видимом оверлее) — полупрозрачная панель с заголовком
  `Overlay (F8): ON [▼]`, строками `Frame ... t=... FPS=...`,
  `Camera ...`, `LookDir ...`, `Mouse ground: ...`, `Selected: N`, данными
  выбранного юнита и подсказкой про `F8`/клик по заголовку.
- `F8` скрывает/показывает панель и мировые маркеры; состояние сохраняется в
  конфиге `coord_overlay_visible`. Клик ЛКМ по заголовку сворачивает панель в
  одну строку (`[▶]`) и разворачивает обратно.
- В мире: жёлтая вертикальная стойка с перекрестием в точке под курсором
  (если луч попал в карту/объект и вернул координаты) и голубое кольцо вокруг
  первого выбранного юнита.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/16-custom-widget.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1);
- `assets.json` и генератор: созданы `wd_builder.s3o`, `wd_tank.s3o`,
  `wd_unit.tga`;
- `./pack.sh sdz` создал `dist/16-custom-widget.sdz` (16 файлов, корень —
  `modinfo.lua`, `gamedata/`, `LuaRules/`, `LuaUI/`, `objects3d/`,
  `unittextures/`);
- сигнатуры и соглашения координат проверены по `rts/Lua/LuaHandle.cpp`
  (`MousePress`/`IsAbove`/`GetTooltip`/callin-обвязка),
  `rts/Lua/LuaUnsyncedRead.cpp` (`GetMouseState`, `TraceScreenRay`,
  `GetTimer`/`DiffTimers`, `GetCamera*`), `rts/Lua/LuaSyncedRead.cpp`
  (`GetUnitLosState` и др.), `LuaOpenGL.cpp` (`gl.BeginEnd`, `gl.Vertex`,
  `gl.Text`, `gl.Rect`), а также по официальным примерам
  `cont/examples/Widgets/camera_smooth_move.lua`,
  `gui_hilight_unit.lua`, `gui_selbuttons.lua`.

Не проверялось: запуск с реальной игровой картой, реальный рендер панели/мира, работа
`TraceScreenRay` с координатами `GetMouseState` в данной сборке, клики мыши,
горячая клавиша `F8` (может конфликтовать с биндами), поведение при
нескольких выбранных юнитах.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/16-custom-widget.sdz | head -40
```

## Ограничения и риски

- Панель фиксированного размера, без перетаскивания и прокрутки; заголовок
  всегда в одном месте.
- Точка под курсором определяется через `TraceScreenRay(..., true)`; при
  попадании в небо/вне карты `gpos` может быть `nil`, и маркер не рисуется.
- `Spring.GetUnitLosState` вызывается для выбранного юнита с allyTeam
  игрока; для чужих/невидимых юнитов LuaUI может не получить полные данные.
- Виджет вызывает `gl.*` только в `DrawScreen`/`DrawWorld`, что соответствует
  требованиям `LuaOpenGL::CheckDrawingEnabled`; в headless-сборке отрисовка
  отсутствует.
- `F8` — распространённая клавиша; при конфликте замените хоткей в
  `Initialize()`.

## Источники

- [`rts/Lua/LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp) — преобразование координат `MousePress`/`IsAbove`/`GetTooltip`, вызовы call-in (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp) — `GetMouseState`, `TraceScreenRay`, камера, конфиг, таймеры (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `GetUnitPosition`, `GetUnitVelocity`, `GetUnitHealth`, `GetUnitLosState` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaOpenGL.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp) — `gl.BeginEnd`, `gl.Vertex`, `gl.Color`, `gl.Rect`, `gl.Text`, `gl.LineWidth`, `gl.DepthTest` (`VERIFIED_SOURCE`).
- [`cont/examples/Widgets/camera_smooth_move.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/camera_smooth_move.lua) и [`gui_hilight_unit.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/gui_hilight_unit.lua) — шаблоны использования `GetMouseState`/`TraceScreenRay`/`DrawWorld` (`DOCUMENTED`).
- [`cont/base/springcontent/LuaHandler/config.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua) — каталоги виджетов `LuaUI/Widgets/` (`VERIFIED_SOURCE`).

См. также [руководство по виджетам и гаджетам](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md)
(`DOCUMENTED`) и шаблон [minimal-game](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/README.md).

<div class="lesson-nav" markdown>

[← 15-game-hud — игровой HUD на RmlUi](15-game-hud.md){ .md-button }

[Далее: 17-custom-gadget — пользовательский Gadget и синхронизация состояния в UI →](17-custom-gadget.md){ .md-button .md-button--primary .lesson-next }

</div>
