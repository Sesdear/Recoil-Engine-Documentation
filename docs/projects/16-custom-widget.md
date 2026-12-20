<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 16-custom-widget — пользовательский LuaUI-виджет

**Каталог проекта:** [`examples/projects/16-custom-widget/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/16-custom-widget/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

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

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/widget_demo_gameplay.lua`"

    ```lua
    function gadget:GetInfo()
        return {
            name = "Widget Demo Gameplay",
            desc = "Спавнит строителя и два танка для демонстрации виджета.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    if not gadgetHandler:IsSyncedCode() then
        return false
    end

    local LOG_TAG = "[widget-overlay]"

    local function Snap(x, z)
        return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
    end

    function gadget:GameStart()
        if #Spring.GetAllUnits() > 0 then
            return
        end

        local gaiaTeam = Spring.GetGaiaTeamID()
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaiaTeam then
                local x, _, z = Spring.GetTeamStartPosition(teamID)
                if x and z then
                    x, z = Snap(x, z)
                    local y = Spring.GetGroundHeight(x, z)
                    Spring.CreateUnit("wd_builder", x, y, z, "east", teamID)
                    Spring.CreateUnit("wd_tank", x + 96, y, z, "east", teamID)
                    Spring.CreateUnit("wd_tank", x - 96, y, z + 64, "east", teamID)
                end
                Spring.SetTeamResource(teamID, "ms", 900)
                Spring.SetTeamResource(teamID, "m", 0)
                Spring.AddTeamResource(teamID, "m", 900)
                Spring.SetTeamResource(teamID, "es", 900)
                Spring.SetTeamResource(teamID, "e", 0)
                Spring.AddTeamResource(teamID, "e", 900)
            end
        end
        Spring.Echo(LOG_TAG, "spawned demo units:", #Spring.GetAllUnits())
    end
    ```

??? example "`LuaRules/draw.lua`"

    ```lua
    -- Unsynced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/draw.lua).
    -- Обязательна для инициализации split-обработчика LuaRules.
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaRules/main.lua`"

    ```lua
    -- Synced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/main.lua).
    -- Обработчик гаджетов берём из basecontent (VFS.BASE -> springcontent.sdz).
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaUI/Widgets/coord_overlay.lua`"

    ```lua
    -- Пользовательский LuaUI-виджет: координатный и статистический оверлей.
    -- Демонстрирует жизненный цикл виджета, горячую клавишу F8, обработку
    -- мыши (сворачивание панели по клику на заголовок), IsAbove/GetTooltip,
    -- обновление данных в Update и рисование в DrawScreen/DrawWorld.
    --
    -- Координаты LuaUI: начало (0,0) — левый нижний угол области вида;
    -- MousePress/GetMouseState/DrawScreen используют одну систему координат.

    function widget:GetInfo()
        return {
            name = "Coordinate & Selection Overlay",
            desc = "Оверлей камеры, курсора, FPS и статистики выбранного юнита (F8).",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 10,
            enabled = true,
        }
    end

    local CONFIG_KEY = "coord_overlay_visible"
    local UPDATE_INTERVAL = 0.05
    local PANEL_LEFT = 16
    local PANEL_WIDTH = 360
    local PANEL_MARGIN = 16
    local HEADER_HEIGHT = 26
    local LINE_HEIGHT = 19
    local FOOTER_HEIGHT = 22

    local visible = true
    local expanded = true
    local accumulator = 0
    local toggleKey = nil

    local state = {
        viewSizeX = 0,
        viewSizeY = 0,
        fps = 0,
        frame = 0,
        time = 0,
        camX = 0, camY = 0, camZ = 0,
        dirX = 0, dirY = 0, dirZ = 0,
        mouseX = 0, mouseY = 0,
        groundValid = false,
        groundX = 0, groundY = 0, groundZ = 0,
        selectedCount = 0,
        selValid = false,
        selName = "-",
        selHealth = 0,
        selMaxHealth = 0,
        selX = 0, selY = 0, selZ = 0,
        selSpeed = 0,
        selStatus = "-",
    }

    local function GetPanelRect(viewSizeX, viewSizeY)
        local panelTop = viewSizeY - PANEL_MARGIN
        local bodyLines = expanded and 8 or 0
        local panelHeight = HEADER_HEIGHT + bodyLines * LINE_HEIGHT + (expanded and FOOTER_HEIGHT or 0)
        local panelBottom = panelTop - panelHeight
        return PANEL_LEFT, panelBottom, PANEL_LEFT + PANEL_WIDTH, panelTop
    end

    local function IsInRect(x, y, x1, y1, x2, y2)
        return x >= x1 and x <= x2 and y >= y1 and y <= y2
    end

    local function IsInPanel(x, y)
        if not visible then
            return false
        end
        local vsx, vsy = Spring.GetViewGeometry()
        local x1, y1, x2, y2 = GetPanelRect(vsx, vsy)
        return IsInRect(x, y, x1, y1, x2, y2)
    end

    local function IsInHeader(x, y)
        if not visible then
            return false
        end
        local vsx, vsy = Spring.GetViewGeometry()
        local x1, y1, x2, y2 = GetPanelRect(vsx, vsy)
        return IsInRect(x, y, x1, y2 - HEADER_HEIGHT, x2, y2)
    end

    function widget:Initialize()
        local saved = Spring.GetConfigInt(CONFIG_KEY, 1)
        visible = (saved ~= 0)
        toggleKey = Spring.GetKeyCode("f8")
        Spring.Echo("[widget-overlay] initialized: F8 toggles overlay, click header to collapse")
    end

    function widget:Shutdown()
        Spring.Echo("[widget-overlay] shutdown")
    end

    function widget:KeyPress(key, mods, isRepeat)
        if key == toggleKey and not isRepeat then
            visible = not visible
            Spring.SetConfigInt(CONFIG_KEY, visible and 1 or 0)
            Spring.Echo("[widget-overlay] overlay " .. (visible and "visible" or "hidden"))
            return true
        end
        return false
    end

    function widget:MousePress(x, y, button)
        if not visible then
            return false
        end
        if button ~= 1 then
            return false
        end
        if IsInHeader(x, y) then
            expanded = not expanded
            return true
        end
        if IsInPanel(x, y) then
            return true
        end
        return false
    end

    function widget:IsAbove(x, y)
        return IsInPanel(x, y)
    end

    function widget:GetTooltip(x, y)
        if IsInHeader(x, y) then
            return "ЛКМ: свернуть/развернуть оверлей; F8: скрыть/показать"
        end
        return "Оверлей координат и выбранного юнита (перетаскивание не поддерживается)"
    end

    local function RefreshState()
        local vsx, vsy = Spring.GetViewGeometry()
        state.viewSizeX = vsx
        state.viewSizeY = vsy
        state.fps = Spring.GetFPS() or 0
        state.frame = Spring.GetGameFrame() or 0
        state.time = Spring.GetGameSeconds() or 0
        state.camX, state.camY, state.camZ = Spring.GetCameraPosition()
        state.dirX, state.dirY, state.dirZ = Spring.GetCameraDirection()
        state.mouseX, state.mouseY = Spring.GetMouseState()

        local desc, gpos = Spring.TraceScreenRay(state.mouseX, state.mouseY, true)
        if type(gpos) == "table" then
            state.groundValid = true
            state.groundX = gpos[1] or 0
            state.groundY = gpos[2] or 0
            state.groundZ = gpos[3] or 0
        else
            state.groundValid = false
        end

        local selected = Spring.GetSelectedUnits()
        state.selectedCount = selected and #selected or 0
        state.selValid = false
        if state.selectedCount > 0 then
            local unitID = selected[1]
            local defID = Spring.GetUnitDefID(unitID)
            local ud = defID and UnitDefs[defID] or nil
            local health, maxHealth = Spring.GetUnitHealth(unitID)
            local x, y, z = Spring.GetUnitPosition(unitID)
            local vx, vy, vz = Spring.GetUnitVelocity(unitID)
            local losRaw = Spring.GetUnitLosState(unitID, Spring.GetMyAllyTeamID(), true) or 0
            local status = {}
            if losRaw > 0 then
                status[#status + 1] = string.format("LOS=0x%X", losRaw)
            end
            if Spring.IsUnitInLos(unitID) then
                status[#status + 1] = "inLOS"
            end
            if Spring.IsUnitInRadar(unitID) then
                status[#status + 1] = "inRadar"
            end
            if Spring.GetUnitIsCloaked(unitID) then
                status[#status + 1] = "cloaked"
            end

            state.selValid = true
            state.selName = ud and (ud.humanName or ud.name) or ("unit #" .. tostring(unitID))
            state.selHealth = health or 0
            state.selMaxHealth = maxHealth or 0
            state.selX = x or 0
            state.selY = y or 0
            state.selZ = z or 0
            state.selSpeed = math.sqrt((vx or 0) ^ 2 + (vy or 0) ^ 2 + (vz or 0) ^ 2)
            state.selStatus = #status > 0 and table.concat(status, " ") or "ok"
        end
    end

    function widget:Update(dt)
        accumulator = accumulator + (dt or 0)
        if accumulator < UPDATE_INTERVAL then
            return
        end
        accumulator = 0
        RefreshState()
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        if not visible then
            return
        end

        local x1, y1, x2, y2 = GetPanelRect(viewSizeX, viewSizeY)

        gl.Color(0.02, 0.04, 0.08, 0.78)
        gl.Rect(x1, y1, x2, y2)
        gl.Color(0.55, 0.48, 0.95, 0.95)
        gl.Rect(x1, y2 - 2, x2, y2)

        local title = string.format("Overlay (F8): %s   [%s]", visible and "ON" or "OFF", expanded and "▼" or "▶")
        gl.Color(0.95, 0.96, 1.0, 0.98)
        gl.Text(title, x1 + 10, y2 - 18, 14, "so")

        if not expanded then
            return
        end

        local gx = state.groundValid and string.format("%.0f, %.0f, %.0f", state.groundX, state.groundY, state.groundZ) or "вне карты"
        local lines = {
            string.format("Frame %d  t=%.1fs  FPS=%d", state.frame, state.time, state.fps),
            string.format("Camera %.0f, %.0f, %.0f", state.camX, state.camY, state.camZ),
            string.format("LookDir %.2f, %.2f, %.2f", state.dirX, state.dirY, state.dirZ),
            string.format("Mouse ground: %s", gx),
            string.format("Selected: %d", state.selectedCount),
            state.selValid and string.format("%s  HP %.0f/%.0f", state.selName, state.selHealth, state.selMaxHealth) or "Юнит не выбран",
            state.selValid and string.format("Pos %.0f, %.0f, %.0f  v=%.1f", state.selX, state.selY, state.selZ, state.selSpeed) or "—",
            state.selValid and state.selStatus or "—",
        }
        for i, line in ipairs(lines) do
            local ty = y2 - HEADER_HEIGHT - (i - 1) * LINE_HEIGHT - 6
            if i == 7 and state.selValid then
                gl.Color(0.82, 0.86, 1.0, 0.95)
            else
                gl.Color(0.90, 0.93, 0.97, 0.95)
            end
            gl.Text(line, x1 + 10, ty, 13, "so")
        end

        gl.Color(0.72, 0.78, 0.88, 0.9)
        gl.Text("F8 — скрыть; ЛКМ по заголовку — свернуть", x1 + 10, y1 + 6, 11, "so")
    end

    function widget:DrawWorld()
        if not visible then
            return
        end
        gl.Color(1.0, 0.82, 0.2, 0.95)
        gl.LineWidth(2.0)
        gl.DepthTest(false)

        if state.groundValid then
            local x, y, z = state.groundX, state.groundY, state.groundZ
            gl.BeginEnd(GL.LINES, function()
                gl.Vertex(x, y, z)
                gl.Vertex(x, y + 80, z)
                gl.Vertex(x - 20, y, z)
                gl.Vertex(x + 20, y, z)
                gl.Vertex(x, y, z - 20)
                gl.Vertex(x, y, z + 20)
            end)
        end

        if state.selValid then
            local x, y, z = state.selX, state.selY, state.selZ
            local radius = 28
            gl.Color(0.45, 0.85, 1.0, 0.95)
            gl.BeginEnd(GL.LINE_LOOP, function()
                for i = 0, 31 do
                    local a = i * math.pi * 2 / 32
                    gl.Vertex(x + math.cos(a) * radius, y + 2, z + math.sin(a) * radius)
                end
            end)
        end

        gl.LineWidth(1.0)
        gl.Color(1, 1, 1, 1)
        gl.DepthTest(false)
    end
    ```

??? example "`LuaUI/main.lua`"

    ```lua
    --------------------------------------------------------------------------------
    -- Точка входа LuaUI шаблона RTS Starter.
    -- Адаптировано из RecoilExampleMod и basecontent:
    --   rts/Lua/LuaUI.cpp
    --   cont/base/springcontent/LuaHandler/handler.lua
    -- Виджеты находятся в LuaUI/Widgets/*.lua.
    --------------------------------------------------------------------------------

    LUA_NAME    = Script.GetName()
    LUA_DIRNAME = Script.GetName() .. "/"
    LUA_VERSION = Script.GetName() .. " v1.0"

    _G[("%s_DIRNAME"):format(LUA_NAME:upper())] = LUA_DIRNAME
    _G[("%s_VERSION"):format(LUA_NAME:upper())] = LUA_VERSION

    VFS.DEF_MODE = VFS.RAW_FIRST

    if Spring.SetLogSectionFilterLevel then
        Spring.SetLogSectionFilterLevel(LUA_NAME, "info")
    else
        local origSpringLog = Spring.Log
        Spring.Log = function(name, level, ...)
            if type(level) == "string" and level == "info" then
                Spring.Echo(("[%s]"):format(name), ...)
            else
                origSpringLog(name, level, ...)
            end
        end
    end

    VFS.Include("LuaHandler/Utilities/utils.lua", nil, VFS.DEF_MODE)
    include "LuaHandler/handler.lua"

    Spring.Log(LUA_NAME, "info", LUA_VERSION .. " (" .. _VERSION .. ")")
    ```

??? example "`gamedata/modrules.lua`"

    ```lua
    return {
        construction = {
            constructionDecay = false,
        },
    }
    ```

??? example "`gamedata/movedefs.lua`"

    ```lua
    return {
        {
            name = "ground_small",
            footprintx = 2,
            footprintz = 2,
            maxslope = 30,
            maxwaterdepth = 12,
            speedmodclass = 0,
            crushstrength = 0,
        },
    }
    ```

??? example "`gamedata/sidedata.lua`"

    ```lua
    return {
        {
            name = "WidgetDemo",
            startUnit = "wd_builder",
        },
    }
    ```

??? example "`gamedata/unitdefs.lua`"

    ```lua
    local unitDefs = {
        wd_builder = {
            name = "Widget Builder",
            description = "Мобильный строитель: строит Widget Tank.",
            objectname = "wd_builder.s3o",
            script = "none.lua",
            health = 600,
            metalcost = 100,
            energycost = 100,
            buildtime = 100,
            builddistance = 150,
            workertime = 25,
            buildoptions = { "wd_tank" },
            canmove = true,
            speed = 75,
            turnrate = 800,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = false,
            canguard = true,
            canpatrol = true,
            canrepair = true,
            canreclaim = true,
            canassist = true,
            shownanospray = true,
            sightdistance = 420,
            collisionvolumescales = "26 24 32",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
        },

        wd_tank = {
            name = "Widget Tank",
            description = "Танк с wd_gun.",
            objectname = "wd_tank.s3o",
            script = "none.lua",
            health = 460,
            metalcost = 140,
            energycost = 120,
            buildtime = 160,
            canmove = true,
            speed = 90,
            turnrate = 700,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = true,
            canguard = true,
            canpatrol = true,
            weapons = {
                { name = "wd_gun" },
            },
            sightdistance = 460,
            collisionvolumescales = "32 18 40",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
        },
    }

    return unitDefs
    ```

??? example "`gamedata/weapondefs.lua`"

    ```lua
    return {
        noweapon = {
            weapontype = "Cannon",
            name = "No Weapon",
            range = 1,
            reloadtime = 1.0,
            damage = { default = 0 },
            weaponvelocity = 100,
            size = 1,
            rgbcolor = [[0.2 0.2 0.2]],
        },

        wd_gun = {
            weapontype = "LaserCannon",
            name = "Widget Demo Gun",
            range = 300,
            reloadtime = 1.0,
            weaponvelocity = 820,
            duration = 0.03,
            damage = { default = 30 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[0.65 0.55 1.0]],
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    local modinfo = {
        name        = "Widget Overlay Demo",
        shortname   = "WOVLY",
        game        = "Widget Overlay Demo",
        shortgame   = "WOVLY",
        description = "Демо пользовательского LuaUI-виджета: координатный оверлей, выбор и ввод.",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/widget_demo_gameplay.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/LuaRules/Gadgets/widget_demo_gameplay.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/LuaRules/main.lua)
    - [`LuaUI/Widgets/coord_overlay.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/LuaUI/Widgets/coord_overlay.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/gamedata/movedefs.lua)
    - [`gamedata/sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/gamedata/sidedata.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/modinfo.lua)
    - [`objects3d/wd_builder.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/objects3d/wd_builder.s3o)
    - [`objects3d/wd_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/objects3d/wd_tank.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/tools/generate_assets.py)
    - [`unittextures/wd_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/16-custom-widget/unittextures/wd_unit.tga)

<div class="lesson-nav" markdown>

[← 15-game-hud — игровой HUD на RmlUi](15-game-hud.md){ .md-button }

[Далее: 17-custom-gadget — пользовательский Gadget и синхронизация состояния в UI →](17-custom-gadget.md){ .md-button .md-button--primary .lesson-next }

</div>
