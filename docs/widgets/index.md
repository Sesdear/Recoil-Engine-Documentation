# Widgets (LuaUI)

Виджет работает у конкретного игрока: например, показывает надпись, счётчик или панель. Сначала выведите одну строку на экран, прежде чем передавать туда данные гаджета.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для загрузки, полей `GetInfo()`, порядка сортировки и прав окружения. Примеры в движке не запускались (`PARTIAL`); шаблон `minimal-game` подтверждён headless-запуском, но без отрисовки кадров.

В этом разделе — всё о виджетах `LuaUI`: что это, как менеджер находит и загружает файлы, как написать и проверить первый HUD-виджет, какие поля обязательны в `GetInfo()` и где чаще всего ошибаются.

## Что это такое

**Виджет (widget)** — это Lua-скрипт в `LuaUI/Widgets/*.lua`, который выполняется в **unsynced**-окружении `LuaUI` и обычно отвечает за интерфейс игрока: HUD, ввод, подсказки, локальные панели. Как и гаджет, виджет — **не объект движка**, а соглашение об аддоне: движок исполняет только точку входа `LuaUI` (`luaui.lua` или `LuaUI/main.lua`), а менеджер виджетов — это Lua-код игры или basecontent (`cont/LuaUI/widgets.lua` либо `LuaHandler/handler.lua`), который сканирует папку `Widgets/`, создаёт таблицу-окружение `widget` и перенаправляет ему call-in'ы.

Виджет не влияет на симуляцию и виден только локальному игроку. Для правил игры используйте [гаджеты](../gadgets/index.md).

## Зачем это нужно

В RTS-матче игроку нужно видеть:

- запас металла и энергии, время матча и число выбранных юнитов;
- собственную панель команд или подсказку над юнитом;
- горячую клавишу, открывающую локальный оверлей.

Это задачи **локального клиента**: их не нужно синхронизировать между игроками. Виджет `LuaUI` получает доступ к `gl` (OpenGL), `Spring.GetTeamResources`, `Spring.GetSelectedUnits`, событиям мыши и клавиатуры и рисует интерфейс каждый кадр. Для сложных форм и вёрстки в `LuaUI` также доступен [RmlUi](../user-interface/rmlui.md).

## Как это работает

Точка входа `LuaUI/main.lua` подключает менеджер виджетов. Менеджер загружает файлы из `LuaUI/Widgets/`, а затем вызывает ваши функции. Например, `DrawScreen` вызывается, когда нужно нарисовать интерфейс.

??? note "Подробности реализации"

    ```mermaid
    flowchart TD
        A["CLuaUI: luaui.lua или LuaUI/main.lua"] --> B["менеджер: LuaHandler или widgets.lua"]
        B --> C["сканирование LuaUI/Widgets/*.lua"]
        C --> D["loadstring + setfenv(chunk, widget)"]
        D --> E{"return false?"}
        E -- да --> X["тихо не загружать"]
        E -- нет --> F["GetInfo() обязателен; проверка имени"]
        F --> G["сортировка: layer, orderList, name"]
        G --> H["SetConfigData (если есть данные)"]
        H --> I["InsertWidget → Initialize()"]
        I --> J["Update, DrawScreen, MousePress, KeyPress, ..."]
    ```

    1. `CLuaUI` выбирает точку входа: `luaui.lua`, если файл есть в VFS, иначе `LuaUI/main.lua`. В обычном режиме используется `SPRING_VFS_MOD`, в dev-режиме — `RAW_FIRST`.
    2. Точка входа игры подключает менеджер: legacy `cont/LuaUI/main.lua` → `widgets.lua` либо универсальный `LuaHandler/handler.lua` из basecontent (его использует шаблон `minimal-game`).
    3. Менеджер сканирует `LuaUI/Widgets/*.lua`, компилирует каждый файл через `loadstring` и исполняет его в отдельной таблице `widget`.
    4. Возврат `false` из тела файла означает «тихо не загружать» этот экземпляр.
    5. Менеджер проверяет `GetInfo()`, сортирует виджеты по `layer` (возрастание), потом по `orderList[name]`, затем по имени.
    6. Виджет попадает в списки call-in'ов, ему вызывается `SetConfigData(data)` (если есть сохранённые данные), затем `Initialize()`.
    7. Во время работы менеджер вызывает `Update(dt)`, `DrawScreen`, `DrawWorld`, `MousePress`, `KeyPress` и другие call-in'ы, а при выгрузке — `Shutdown()`.

### Два поколения менеджеров

Для этого урока подойдёт уже подключённый менеджер из учебного шаблона. Если пример запускается в другой игре, проверьте, какой менеджер там загружается: одинаковые имена событий не всегда означают одинаковые аргументы.

??? note "Подробности реализации"

    | Менеджер | Точка входа | Особенности |
    |---|---|---|
    | Legacy `cont/LuaUI/widgets.lua` | `cont/luaui.lua` → `LuaUI/main.lua` | `DrawScreen()` вызывается **без аргументов**; `GetInfo()` обязателен; конфиг `LuaUI/Config/<Game.modShortName>.lua` |
    | `cont/base/springcontent/LuaHandler/handler.lua` | `LuaUI/main.lua` игры (например, в шаблоне `minimal-game`) | rev1/rev2 API, `InGetInfo`, зависимости `before/after/depend`; аргументы call-in'ов пробрасываются как есть, поэтому `DrawScreen(viewSizeX, viewSizeY)` получает размеры вида |

    В `LuaHandler` rev2 вместо `GetInfo()` используется шапка `if addon.InGetInfo then return {...} end` (rev1-совместимость с `widget:GetInfo()` сохранена). Движок не навязывает ни один из менеджеров: игра может написать собственную точку входа `LuaUI/main.lua` или `luaui.lua`.

## Практическая реализация

Возьмите проект `minimal-game.sdd` из [урока 01](../tutorials/01-first-game.md) — в нём уже есть `LuaUI/main.lua`, подключающий `LuaHandler`. Либо создайте папку `LuaUI/Widgets/` в своей игре.

1. Создайте файл `LuaUI/Widgets/hello_hud.lua` с кодом из раздела [«Пример кода»](#пример-кода).
2. Проверьте синтаксис:

   ```bash
   luac -p LuaUI/Widgets/hello_hud.lua
   ```

3. Запустите игру:

   ```bash
   ./spring --isolation --isolation-dir "$PWD" \
            --game "Minimal Recoil Game 0.1.0" --map "<НАЗВАНИЕ КАРТЫ>"
   ```

4. В верхней части экрана (нижняя полоса в GL-координатах) появится строка с металлом, энергией и временем матча. В `infolog.txt` найдите:

   - `LuaUI Entry Point: "LuaUI/main.lua"`;
   - `Loading widget:      Hello HUD              <hello_hud.lua>`;
   - `[hello-hud] initialized`.

5. Нажмите F5 (`/hideinterface`) — интерфейс скроется: движок не вызывает `DrawScreen` LuaUI, когда `hideInterface` истинно. Для проверки перезагрузки измените текст и выполните `/luaui reload` (перезагружает весь `LuaUI` и RmlUi).

## Пример кода

### `LuaUI/Widgets/hello_hud.lua`

```lua
-- LuaUI/Widgets/hello_hud.lua (unsynced LuaUI)
function widget:GetInfo()
    return {
        name    = "Hello HUD",
        desc    = "Выводит ресурсы команды и время матча",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

function widget:Initialize()
    Spring.Echo("[hello-hud] initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
    if Spring.IsGUIHidden() then
        return
    end

    -- LuaHandler передаёт размеры аргументами; legacy widgets.lua — нет.
    local vsx, vsy = viewSizeX, viewSizeY
    if not vsx or not vsy then
        vsx, vsy = Spring.GetViewGeometry()
    end

    local teamID = Spring.GetMyTeamID()
    local metal, metalMax = Spring.GetTeamResources(teamID, "metal")
    local energy, energyMax = Spring.GetTeamResources(teamID, "energy")
    local seconds = math.floor(Spring.GetGameSeconds() or 0)

    gl.Color(0.05, 0.07, 0.11, 0.80)
    gl.Rect(0, 0, vsx, 28)
    gl.Color(0.25, 0.65, 1.0, 1.0)
    gl.Rect(0, 28, vsx, 30)

    gl.Color(1, 1, 1, 0.95)
    gl.Text(string.format("Metal %d/%d   Energy %d/%d   Time %ds",
        math.floor(metal or 0), math.floor(metalMax or 0),
        math.floor(energy or 0), math.floor(energyMax or 0), seconds),
        vsx * 0.5, 14, 14, "cv")
end

function widget:Shutdown()
    Spring.Echo("[hello-hud] shutdown")
end
```

### Как устроен код

- `widget:GetInfo()` — обязательное описание виджета: имя, описание, автор, дата, лицензия, слой и включённость. Без `GetInfo` legacy-менеджер отклоняет загрузку (`no GetInfo() call`).
- `Initialize()` вызывается один раз после загрузки; здесь удобно создать шрифты, display lists или подписки.
- `DrawScreen(viewSizeX, viewSizeY)` вызывается каждый кадр. Проверка `Spring.IsGUIHidden()` отключает отрисовку при скрытом интерфейсе.
- `vsx, vsy`: в `LuaHandler` приходят аргументами от движка, в legacy `widgets.lua` — нет; поэтому используется запасной `Spring.GetViewGeometry()`.
- `Spring.GetTeamResources(teamID, "metal"|"energy")` возвращает текущий запас, вместимость и другие значения; первые два — `current, storage`.
- `gl.Color` / `gl.Rect` / `gl.Text` рисуют HUD в экранных координатах OpenGL: начало `(0, 0)` в **левом нижнем углу**, `y` растёт вверх. Для текста `"cv"` означает выравнивание по центру по горизонтали и вертикали.
- `Shutdown()` освобождает ресурсы, созданные в `Initialize` (шрифты, display lists).

## Описание параметров

### Поля `GetInfo()`

Legacy `widgets.lua` копирует в `whInfo` только перечисленные ниже поля; `LuaHandler` сохраняет ключи из `GetInfo()`/`InGetInfo` целиком.

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `name` | string | имя файла (`basename`) | Уникальное имя; дубликат активного имени отвергается при загрузке | `name = "Hello HUD"` |
| `desc` | string | `""` | Описание для менеджера/селектора; именно `desc`, а не `description` | `desc = "Ресурсы и время"` |
| `author` | string | `""` | Автор | `author = "Me"` |
| `license` | string | `""` | Лицензия | `license = "GPL-3.0-or-later"` |
| `layer` | number | `0` | Порядок: меньшее значение инициализируется раньше; в Draw-цепочке виджеты с большим `layer` вызываются раньше и перекрываются виджетами с меньшим `layer` | `layer = 0` |
| `enabled` | boolean | `false` | Включать по умолчанию; для raw-виджета дополнительно зависит от `LuaAutoEnableUserWidgets` | `enabled = true` |
| `handler` | boolean | `false` | Если `true`, `widget.widgetHandler` указывает на полный `widgetHandler`, а не на ограниченную обёртку | `handler = false` |
| `unsafe` | boolean | `false` | При `SAFEWRAP=1` отключает `pcall`-обёртку call-in'ов; при `SAFEWRAP=2` игнорируется | `unsafe = false` |
| `api` | boolean | `false` | Поддерживается только `LuaHandler`: API-аддоны сортируются раньше обычных | `api = false` |
| `date` | string | — | Встречается в официальных примерах; legacy `FinalizeWidget` его не копирует, `LuaHandler` сохраняет через `tcopy` | `date = "2026"` |

Для `LuaHandler` зависимости задаются полями `before`, `after`, `depend` (списки имён аддонов). В `LuaHandler` rev2 `GetInfo` заменяется шапкой `if addon.InGetInfo then return {...} end`.

### Аргументы `DrawScreen`

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `viewSizeX` | number? | нет в legacy; передаётся движком в `LuaHandler` | Ширина области вида в пикселях | `function widget:DrawScreen(viewSizeX, viewSizeY)` |
| `viewSizeY` | number? | нет в legacy; передаётся движком в `LuaHandler` | Высота области вида в пикселях | `local vsx, vsy = viewSizeX or Spring.GetViewGeometry()` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Failed to load: ... (no GetInfo() call)` | В файле нет `widget:GetInfo()` или файл вернулся до его определения | Определите `GetInfo`; для «тихого» отказа используйте `return false` в конце ветки |
| `Failed to load: ... (duplicate name)` | Два виджета возвращают одинаковый `GetInfo().name` | Сделайте имена уникальными или отключите лишний виджет в конфиге |
| Виджет не появляется в списке загруженных | `enabled = false` (или поля нет) либо пользователь отключил виджет | Проверьте `enabled = true`, конфиг `LuaUI/Config` и лог `Loading widget:` |
| HUD рисуется не там или не виден | Путаница систем координат: `gl` рисует от левого нижнего угла (`y` вверх), а `viewSizeY` нужно использовать для верхней границы | Проверьте `gl.Rect(0, vsy - 30, vsx, vsy)` для полосы сверху и `gl.Rect(0, 0, vsx, 30)` для полосы снизу |
| `DrawScreen` получает `nil` размеров в legacy-менеджере | Legacy `widgets.lua` вызывает `w:DrawScreen()` без аргументов | Используйте `Spring.GetViewGeometry()` или `widgetHandler:GetViewSizes()` |
| `Widget has GetTooltip() but not IsAbove()` | `GetTooltip` определён без `IsAbove` | Добавьте `IsAbove(x, y)` или уберите `GetTooltip` |
| Виджет удалён после ошибки в call-in | При `SAFEWRAP=1` ошибка в call-in удаляет виджет | Найдите в `infolog.txt` строку `Error in DrawScreen(): ... Removed widget: ...` и исправьте Lua-ошибку |
| `OpenGL calls can only be used in Draw() call-ins` | Вызов `gl.*` из `Initialize`, `Update` или `MousePress` | Перенесите рисование в `DrawScreen`/`DrawWorld`/`DrawInMiniMap` |
| Изменения не отображаются после правки | Не выполнен `/luaui reload` | Выполните `/luaui reload`; при проблемах проверьте `LuaUI Entry Point` в логе |

## Отличия Widget от Gadget

| Свойство | Widget | Gadget |
|---|---|---|
| Окружение | `LuaUI` (unsynced, локальный клиент) | `LuaRules` synced (`main.lua`) и/или unsynced (`draw.lua`); также `LuaGaia` |
| Назначение | UI, HUD, ввод, отображение | Игровая логика, правила, симуляция |
| Доступ к `gl` | Да, в Draw-call-in'ах | Только в unsynced-части `LuaRules/draw.lua`/`LuaGaia/draw.lua` |
| Общая таблица | `WG` (legacy) / `SG` (`LuaHandler`) в пределах одного Lua-состояния | `GG` в каждом окружении отдельно (synced и unsynced — разные таблицы) |
| Точка входа движка | `luaui.lua` / `LuaUI/main.lua` | `LuaRules/main.lua` (`synced`) + `LuaRules/draw.lua` (`unsynced`), обе обязательны |
| Ошибка в call-in | При `SAFEWRAP=1` виджет удаляется после логирования ошибки | В `LuaGadgets/gadgets.lua` `SAFEWRAP=0` по умолчанию (обёртки нет); в `LuaHandler` зависит от конфига |

## Карта раздела

| Тема | Страница |
|---|---|
| Жизненный цикл, загрузка, перезагрузка, конфиг | [lifecycle.md](lifecycle.md) |
| События, мышь, клавиатура, команды, `IsAbove` | [events-and-input.md](events-and-input.md) |
| Рисование через `gl` / OpenGL | [drawing.md](drawing.md) |
| Обмен данными: `WG`, `widgetHandler`, `RecvLuaMsg` | [widget-communication.md](widget-communication.md) |
| Производительность виджетов | [performance.md](performance.md) |
| Интерфейс и RmlUi | [../user-interface/index.md](../user-interface/index.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CLuaUI` загружает точку входа: `luaui.lua`, если `CFileHandler::FileExists("luaui.lua", mode)` истинно, иначе `LuaUI/main.lua`; `mode` — `SPRING_VFS_RAW_FIRST` в dev-режиме и `SPRING_VFS_MOD` иначе. Код исполняется `LoadCode` (`luaL_loadbuffer` + `lua_pcall`); отдельного автоматического вызова глобального `Initialize()` движок для `LuaUI/main.lua` не делает ([`LuaUI.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92), [`LuaHandle.cpp#L535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535)).
    - `RmlUi` инициализируется только в `CLuaUI` (`InitializeRmlUi()`) и доступен только в `LuaUI` ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)).
    - Legacy `cont/LuaUI/main.lua` подключает `rml_setup.lua`, `utils.lua`, `setupdefs.lua`, `savetable.lua`, `debug.lua`, `fonts.lua`, `layout.lua`, `widgets.lua`; в конце `widgets.lua` вызывается `widgetHandler:Initialize()` ([`main.lua#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14), [`widgets.lua#L2246`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L2246)).
    - Legacy-менеджер читает `LuaUI/Config/<Game.modShortName>.lua`, затем `Widgets/*.lua`: сначала `VFS.RAW_ONLY`, затем `VFS.ZIP_ONLY`, и сортирует по `layer`, `orderList[name]`, имени. `LoadWidget` исполняет чанк в таблице `widget`; возврат `false` — тихий отказ; дубликат имени и отсутствие `GetInfo` отвергаются ([`widgets.lua#L329`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L329), [`widgets.lua#L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L391), [`widgets.lua#L432`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L432)).
    - `LuaHandler/handler.lua` — универсальный менеджер аддонов (`handler.addonName = "widget"`, `handler.AddonName = "Widget"`); каталоги `LuaUI/Widgets/`, `LuaUI/Addons/`, `LuaUI/SystemWidgets/`, `LuaUI/SystemAddons/`; конфиг `LuaUI/Config/<Game.modShortName>_order.lua`, `_data.lua`, `_known.lua` ([`handler.lua#L88`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L88), [`config.lua#L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L35), [`config.lua#L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L39)).
    - `LuaHandler` в `Load()` привязывает call-in'ы, вызывает `addon.Initialize`, затем `SetConfigData` (если данные есть) и уведомляет `AddonAdded`; rev2-шапка читается в отдельном окружении `{addon = {InGetInfo = true}, math = math}` ([`handler.lua#L572`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L572), [`addonRevisions.lua#L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L47)).
    - `SafeWrapWidget` в legacy-менеджере оборачивает call-in'ы в `pcall` при `SAFEWRAP=1`; ошибка удаляет виджет (кроме `Shutdown`) и пишет в лог. При `DrawScreen` без аргументов в legacy `ViewResize(vsx, vsy)` вызывается из `SetViewSize`, а в `LuaHandler` `hHookFuncs.ViewResize(viewGeometry)` передаёт `(vsx, vsy, viewGeometry)` ([`widgets.lua#L686`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L686), [`widgets.lua#L1282`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1282), [`specialCallinHandlers.lua#L111`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/specialCallinHandlers.lua#L111)).
    - В `LuaHandler` порядок отрисовки `Draw*` — обратный (`rev_iter`), как и `ripairs` в legacy `widgets.lua`; ввод `RmlUi` перехватывается раньше LuaUI.

??? info "Источники и проверка достоверности"
    - [`rts/Lua/LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92) — выбор точки входа и инициализация RmlUi (`VERIFIED_SOURCE`).
    - [`cont/luaui.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/luaui.lua#L14), [`cont/LuaUI/main.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14), [`cont/LuaUI/widgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L329) — legacy-загрузчик и менеджер (`VERIFIED_SOURCE`).
    - [`cont/base/springcontent/LuaHandler/handler.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L88), [`Utilities/addonRevisions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L26) — универсальный handler (`VERIFIED_SOURCE`).
    - [`doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md) — обзорная статья движка (`DOCUMENTED`).
    - Headless-лог `reports/runtime/minimal-game-headless.log` подтверждает загрузку `Hello HUD` через `LuaHandler`; отрисовка `gl.*` в headless не выполняется, новый пример `hello_hud.lua` в движке не проверялся (`PARTIAL`).

## Связанные материалы

- [Урок 05. Первый виджет](../tutorials/05-first-widget.md) · [Урок 06. HUD и панель команд](../tutorials/06-hud-and-commands.md)
- [Проект 16-custom-widget: пользовательский виджет](../projects/16-custom-widget.md) · [Проект 15-game-hud: HUD на RmlUi](../projects/15-game-hud.md)
- [Жизненный цикл виджета](lifecycle.md) · [Рисование](drawing.md) · [События и ввод](events-and-input.md)
- [Обмен данными](widget-communication.md) · [Производительность](performance.md)
- [RmlUi в LuaUI](../user-interface/rmlui.md) · [Руководство по UI](../user-interface/index.md)
- [Устранение неполадок: виджет не отображается](../troubleshooting/widget-not-shown.md)

## Следующий шаг

Напишите свой HUD и изучите события и ввод в [events-and-input.md](events-and-input.md), затем переходите к [гаджетам](../gadgets/index.md).

<div class="lesson-nav" markdown>

[← Пользовательский интерфейс](../user-interface/index.md){ .md-button }

[Далее: Gadgets →](../gadgets/index.md){ .md-button .md-button--primary .lesson-next }

</div>
