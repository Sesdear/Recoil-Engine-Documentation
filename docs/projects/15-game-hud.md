<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 15-game-hud — игровой HUD на RmlUi

**Каталог проекта:** [`examples/projects/15-game-hud/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/15-game-hud/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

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

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/hud_demo_gameplay.lua`"

    ```lua
    -- Простой synced-гаджет демо-игры для проекта 15: спавнит командира и
    -- выдаёт стартовые ресурсы, чтобы HUD было что показывать.

    function gadget:GetInfo()
        return {
            name = "Rml HUD Demo Gameplay",
            desc = "Стартовый командир и ресурсы для демонстрации HUD.",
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

    local LOG_TAG = "[rml-hud]"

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
                    Spring.CreateUnit("hud_commander", x, y, z, "east", teamID)
                end
                Spring.SetTeamResource(teamID, "ms", 1000)
                Spring.SetTeamResource(teamID, "m", 0)
                Spring.AddTeamResource(teamID, "m", 1000)
                Spring.SetTeamResource(teamID, "es", 1000)
                Spring.SetTeamResource(teamID, "e", 0)
                Spring.AddTeamResource(teamID, "e", 1000)
            end
        end
        Spring.Echo(LOG_TAG, "gameplay gadget started, units:", #Spring.GetAllUnits())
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

??? example "`LuaUI/Widgets/hud_fallback.lua`"

    ```lua
    -- Минимальный OpenGL-виджет (запасной HUD без RmlUi).
    -- Если RmlUi доступен, виджет отключается в Initialize; иначе рисует
    -- компактную строку ресурсов через gl.Color/gl.Text.

    function widget:GetInfo()
        return {
            name = "Minimal HUD Fallback",
            desc = "Минимальный OpenGL HUD, если RmlUi недоступен.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 1,
            enabled = true,
        }
    end

    function widget:Initialize()
        if RmlUi then
            widgetHandler:RemoveWidget()
            return
        end
        Spring.Echo("[rml-hud] fallback OpenGL HUD active")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        if not teamID then
            return
        end
        local metal, mStore = Spring.GetTeamResources(teamID, "metal")
        local energy, eStore = Spring.GetTeamResources(teamID, "energy")
        local text = string.format("Metal %.0f/%.0f   Energy %.0f/%.0f   t=%ds",
            metal or 0, mStore or 0, energy or 0, eStore or 0,
            math.floor(Spring.GetGameSeconds() or 0))
        gl.Color(0.04, 0.07, 0.1, 0.7)
        gl.Rect(12, viewSizeY - 44, 12 + 500, viewSizeY - 12)
        gl.Color(0.85, 0.95, 1.0, 0.95)
        gl.Text(text, 22, viewSizeY - 34, 15, "so")
    end
    ```

??? example "`LuaUI/Widgets/rml_hud.lua`"

    ```lua
    -- RmlUi HUD-виджет проекта 15.
    -- Использует документ luaui/widgets/rml_hud.rml и стили rml_hud.rcss,
    -- обновляет DataModel через RmlUi.Context:OpenDataModel.
    -- ВАЖНО: результат OpenDataModel обязательно сохраняется в переменной
    -- (см. getting-started-with-rmlui.md), иначе движок может упасть при
    -- обращении RML к модели.

    function widget:GetInfo()
        return {
            name = "Rml HUD",
            desc = "Панель ресурсов, выбранных юнитов и команд на RmlUi.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    local MODEL_NAME = "hud_model"
    local UPDATE_INTERVAL = 0.1
    local model = {
        metal = "0 / 0",
        metal_flow = "+0.0/s",
        energy = "0 / 0",
        energy_flow = "+0.0/s",
        game_time = "0:00",
        selected_count = 0,
        selected_name = "—",
        selected_health = "—",
        selected_status = "—",
        command_text = "Выберите юнита или постройте генератор.",
        help_visible = true,
        help_text = "ЛКМ — выбор; ПКМ — приказ; B — открыть меню строительства. HUD управляется RML/RCSS.",
    }

    local document
    local dataHandle
    local helpVisible = true
    local accumulator = 0

    local function FormatTime(seconds)
        seconds = math.floor(seconds or 0)
        local m = math.floor(seconds / 60)
        local s = seconds % 60
        return string.format("%d:%02d", m, s)
    end

    local function GetUnitDisplayName(defID)
        local ud = UnitDefs[defID]
        if not ud then
            return "Юнит #" .. tostring(defID)
        end
        return ud.humanName or ud.name or ("Юнит #" .. tostring(defID))
    end

    local function CollectCommandNames(unitID)
        local descs = Spring.GetUnitCmdDescs(unitID)
        if not descs then
            return nil
        end
        local names = {}
        for _, desc in ipairs(descs) do
            if desc.name and desc.name ~= "" and not desc.hidden then
                names[#names + 1] = desc.name
                if #names >= 5 then
                    break
                end
            end
        end
        if #names == 0 then
            return nil
        end
        return table.concat(names, ", ")
    end

    function widget:Initialize()
        if not RmlUi then
            Spring.Echo("[rml-hud] RmlUi API unavailable; disabled")
            widgetHandler:RemoveWidget()
            return
        end

        VFS.Include("luaui/rml_setup.lua", nil, VFS.RAW_FIRST)

        widget.rmlContext = RmlUi.GetContext("shared")
        if not widget.rmlContext then
            widget.rmlContext = RmlUi.CreateContext("shared")
        end
        if not widget.rmlContext then
            Spring.Echo("[rml-hud] failed to get/create RmlUi context 'shared'")
            widgetHandler:RemoveWidget()
            return
        end

        dataHandle = widget.rmlContext:OpenDataModel(MODEL_NAME, model, widget)
        if not dataHandle then
            Spring.Echo("[rml-hud] OpenDataModel failed:", MODEL_NAME)
            widgetHandler:RemoveWidget()
            return
        end

        document = widget.rmlContext:LoadDocument("luaui/widgets/rml_hud.rml", widget)
        if not document then
            Spring.Echo("[rml-hud] failed to load luaui/widgets/rml_hud.rml")
            widget.rmlContext:RemoveDataModel(MODEL_NAME)
            widgetHandler:RemoveWidget()
            return
        end

        document:ReloadStyleSheet()
        document:Show()
        Spring.Echo("[rml-hud] RmlUi HUD initialized")
    end

    function widget:ToggleHelp()
        helpVisible = not helpVisible
        if dataHandle then
            dataHandle.help_visible = helpVisible
        end
    end

    function widget:Update(dt)
        accumulator = accumulator + (dt or 0)
        if accumulator < UPDATE_INTERVAL then
            return
        end
        accumulator = 0

        if not dataHandle then
            return
        end

        local teamID = Spring.GetMyTeamID()
        if not teamID then
            return
        end

        local metal, mStore, _, mIncome = Spring.GetTeamResources(teamID, "metal")
        local energy, eStore, _, eIncome = Spring.GetTeamResources(teamID, "energy")

        dataHandle.metal = string.format("%d / %d", math.floor(metal or 0), math.floor(mStore or 0))
        dataHandle.metal_flow = string.format("%+.1f/s", mIncome or 0)
        dataHandle.energy = string.format("%d / %d", math.floor(energy or 0), math.floor(eStore or 0))
        dataHandle.energy_flow = string.format("%+.1f/s", eIncome or 0)
        dataHandle.game_time = FormatTime(Spring.GetGameSeconds())

        local selected = Spring.GetSelectedUnits()
        local count = selected and #selected or 0
        dataHandle.selected_count = count

        if count == 0 then
            dataHandle.selected_name = "—"
            dataHandle.selected_health = "—"
            dataHandle.selected_status = "—"
            dataHandle.command_text = "Выберите юнита или постройте генератор (HUD Generator)."
            return
        end

        local unitID = selected[1]
        local defID = Spring.GetUnitDefID(unitID)
        dataHandle.selected_name = GetUnitDisplayName(defID) ..
            (count > 1 and string.format(" (+%d)", count - 1) or "")

        local health, maxHealth = Spring.GetUnitHealth(unitID)
        if health and maxHealth and maxHealth > 0 then
            dataHandle.selected_health = string.format("HP: %.0f / %.0f (%.0f%%)",
                health, maxHealth, 100 * health / maxHealth)
        else
            dataHandle.selected_health = "HP: —"
        end

        local beingBuilt = Spring.GetUnitIsBeingBuilt(unitID)
        local cloaked = Spring.GetUnitIsCloaked(unitID)
        local status = {}
        status[#status + 1] = beingBuilt and "строится" or "готов"
        if cloaked then
            status[#status + 1] = "замаскирован"
        end
        if count > 1 then
            status[#status + 1] = "выбрана группа"
        end
        dataHandle.selected_status = table.concat(status, ", ")

        local cmdText = CollectCommandNames(unitID)
        if cmdText then
            dataHandle.command_text = "Команды: " .. cmdText
        else
            dataHandle.command_text = "Нет доступных команд (юнит без приказов)."
        end
    end

    function widget:Shutdown()
        if widget.rmlContext then
            if document then
                document:Close()
                document = nil
            end
            widget.rmlContext:RemoveDataModel(MODEL_NAME)
        end
        dataHandle = nil
        Spring.Echo("[rml-hud] RmlUi HUD shutdown")
    end
    ```

??? example "`LuaUI/Widgets/rml_hud.rcss`"

    ```css
    /*
     * Стили RmlUi HUD проекта 15.
     * Напоминание: в Recoil RmlUi цвет задаётся в RGBA с альфой 0..255,
     * border — без обязательного стиля (только толщина и цвет), единицы dp.
     */

    body {
        width: 100%;
        height: 100%;
    }

    #hud-root {
        pointer-events: auto;
        position: absolute;
        left: 0dp;
        top: 0dp;
        width: 100%;
        height: 100%;
    }

    #topbar {
        position: absolute;
        left: 12dp;
        top: 12dp;
        width: 1040dp;
    }

    .panel {
        background-color: rgba(8, 16, 26, 200);
        border: 1dp #4e8fb0;
        border-radius: 6dp;
        padding: 8dp 10dp;
        color: #edf6ff;
    }

    .panel-title {
        font-size: 15dp;
        color: #8fd7ff;
        margin-bottom: 4dp;
    }

    #resource-panel {
        position: absolute;
        left: 0dp;
        top: 0dp;
        width: 280dp;
    }

    #selected-panel {
        position: absolute;
        left: 292dp;
        top: 0dp;
        width: 340dp;
        min-height: 86dp;
    }

    #command-panel {
        position: absolute;
        left: 644dp;
        top: 0dp;
        width: 380dp;
        min-height: 86dp;
    }

    .row {
        margin-bottom: 3dp;
    }

    .label {
        color: #a9c3d6;
        margin-right: 8dp;
    }

    .value {
        font-size: 17dp;
        color: #ffffff;
    }

    .flow {
        color: #7dffae;
        margin-left: 8dp;
        font-size: 13dp;
    }

    .name {
        font-size: 17dp;
        color: #ffffff;
        margin-bottom: 3dp;
    }

    .small {
        font-size: 13dp;
        color: #c6d9e8;
    }

    .text {
        font-size: 14dp;
        color: #e4f1fb;
    }

    .toggle-button {
        margin-top: 6dp;
        font-size: 13dp;
        color: #08121c;
        background-color: #8fd7ff;
        border-radius: 4dp;
        padding: 4dp 8dp;
    }

    .toggle-button:hover {
        background-color: #c1ebff;
    }

    #help-panel {
        position: absolute;
        left: 12dp;
        top: 132dp;
        width: 520dp;
    }

    #time-panel {
        position: absolute;
        right: 12dp;
        bottom: 12dp;
        width: 150dp;
        text-align: center;
    }
    ```

??? example "`LuaUI/Widgets/rml_hud.rml`"

    ```html
    <rml>
    <head>
        <title>Recoil Rml HUD</title>
        <link type="text/rcss" href="rml_hud.rcss"/>
    </head>
    <body>
    <div id="hud-root" data-model="hud_model">
        <div id="topbar">
            <div id="resource-panel" class="panel">
                <div class="panel-title">Ресурсы команды</div>
                <div class="row">
                    <span class="label">Metal</span>
                    <span class="value">{{metal}}</span>
                    <span class="flow">{{metal_flow}}</span>
                </div>
                <div class="row">
                    <span class="label">Energy</span>
                    <span class="value">{{energy}}</span>
                    <span class="flow">{{energy_flow}}</span>
                </div>
            </div>

            <div id="selected-panel" class="panel">
                <div class="panel-title">Выбранные юниты: {{selected_count}}</div>
                <div class="name">{{selected_name}}</div>
                <div class="small">{{selected_health}}</div>
                <div class="small">{{selected_status}}</div>
            </div>

            <div id="command-panel" class="panel">
                <div class="panel-title">Команды и подсказка</div>
                <div class="text">{{command_text}}</div>
                <button class="toggle-button" onclick="widget:ToggleHelp()">Показать/скрыть справку</button>
            </div>
        </div>

        <div id="help-panel" class="panel" data-if="help_visible">
            <div class="panel-title">Справка</div>
            <div class="text">{{help_text}}</div>
        </div>

        <div id="time-panel" class="panel">
            <span class="label">Время:</span>
            <span class="value">{{game_time}}</span>
        </div>
    </div>
    </body>
    </rml>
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

??? example "`LuaUI/rml_setup.lua`"

    ```lua
    -- Настройка RmlUi для LuaUI (адаптировано из doc/site/content/docs/guides/
    -- getting-started/getting-started-with-rmlui.md и cont/LuaUI/rml_setup.lua).
    -- Создаёт общий контекст "shared" и масштабирование dp_ratio.
    if RmlGuard or not RmlUi then
        return
    end
    RmlGuard = true

    local function GetOrCreateSharedContext()
        local ctx = RmlUi.GetContext("shared")
        if not ctx then
            ctx = RmlUi.CreateContext("shared")
        end
        return ctx
    end

    local shared = GetOrCreateSharedContext()
    if shared then
        local viewSizeX, viewSizeY = Spring.GetViewGeometry()
        local userScale = Spring.GetConfigFloat("ui_scale", 1)
        local resFactor = math.min(viewSizeX / 1920, viewSizeY / 1080)
        shared.dp_ratio = math.floor(resFactor * userScale * 100) / 100
        if shared.dp_ratio < 0.5 then
            shared.dp_ratio = 0.5
        end
    end

    -- Алиасы курсоров: CSS-имена -> курсоры движка.
    RmlUi.SetMouseCursorAlias("default", "cursornormal")
    RmlUi.SetMouseCursorAlias("pointer", "Move")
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
            name = "HudDemo",
            startUnit = "hud_commander",
        },
    }
    ```

??? example "`gamedata/unitdefs.lua`"

    ```lua
    -- Минимальный набор юнитов для демонстрации HUD:
    -- командир-строитель, генератор и танк.
    local unitDefs = {
        hud_commander = {
            name = "HUD Commander",
            description = "Строитель: генератор и танк.",
            objectname = "hud_commander.s3o",
            script = "none.lua",
            health = 600,
            metalcost = 100,
            energycost = 100,
            buildtime = 100,
            builddistance = 150,
            workertime = 25,
            buildoptions = { "hud_generator", "hud_tank" },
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

        hud_generator = {
            name = "HUD Generator",
            description = "Генератор 2x2: +6 энергии/с, +2 металла/с.",
            objectname = "hud_generator.s3o",
            script = "none.lua",
            health = 700,
            metalcost = 120,
            energycost = 80,
            buildtime = 160,
            canmove = false,
            builder = false,
            footprintx = 2,
            footprintz = 2,
            yardmap = "oooo",
            metalmake = 2,
            energymake = 6,
            metalstorage = 500,
            energystorage = 500,
            sightdistance = 280,
            collisionvolumescales = "44 34 44",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
        },

        hud_tank = {
            name = "HUD Tank",
            description = "Лёгкий танк с hud_cannon.",
            objectname = "hud_tank.s3o",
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
                { name = "hud_cannon" },
            },
            sightdistance = 450,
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

        hud_cannon = {
            weapontype = "LaserCannon",
            name = "HUD Tank Cannon",
            range = 300,
            reloadtime = 1.1,
            weaponvelocity = 820,
            duration = 0.03,
            damage = { default = 35 },
            areaofeffect = 0,
            turret = true,
            tolerance = 5000,
            targetmoveerror = 0.1,
            avoidfeature = false,
            rgbcolor = [[0.3 0.9 0.8]],
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    -- Метаданные игры «Rml HUD Demo» для Recoil Engine 2026.11.11.
    local modinfo = {
        name        = "Rml HUD Demo",
        shortname   = "RMLHUD",
        game        = "Rml HUD Demo",
        shortgame   = "RMLHUD",
        description = "Игровой HUD на RmlUi (.rml/.rcss + Lua) и минимальный OpenGL-виджет-заглушка.",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/hud_demo_gameplay.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaRules/Gadgets/hud_demo_gameplay.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaRules/main.lua)
    - [`LuaUI/Widgets/hud_fallback.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/Widgets/hud_fallback.lua)
    - [`LuaUI/Widgets/rml_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/Widgets/rml_hud.lua)
    - [`LuaUI/Widgets/rml_hud.rcss`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/Widgets/rml_hud.rcss)
    - [`LuaUI/Widgets/rml_hud.rml`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/Widgets/rml_hud.rml)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/main.lua)
    - [`LuaUI/rml_setup.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/LuaUI/rml_setup.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/gamedata/movedefs.lua)
    - [`gamedata/sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/gamedata/sidedata.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/modinfo.lua)
    - [`objects3d/hud_commander.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/objects3d/hud_commander.s3o)
    - [`objects3d/hud_generator.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/objects3d/hud_generator.s3o)
    - [`objects3d/hud_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/objects3d/hud_tank.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/tools/generate_assets.py)
    - [`unittextures/hud_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/15-game-hud/unittextures/hud_unit.tga)

<div class="lesson-nav" markdown>

[← 14-production-chain — производственная цепочка](14-production-chain.md){ .md-button }

[Далее: 16-custom-widget — пользовательский LuaUI-виджет →](16-custom-widget.md){ .md-button .md-button--primary .lesson-next }

</div>
