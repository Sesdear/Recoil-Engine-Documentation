# Главное меню (LuaMenu)

**Статус:** `VERIFIED_SOURCE` для загрузки, API и цикла отрисовки; примеры не запускались (`PARTIAL`).

`LuaMenu` — unsynced Lua-окружение для главного меню и экранов лобби/загрузки. Движок загружает **`LuaMenu/main.lua`** из VFS в режиме `MENU .. MOD .. BASE` (`SPRING_VFS_MENU SPRING_VFS_MOD SPRING_VFS_BASE`) и исполняет его как код окружения ([`LuaMenu.cpp#L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L59), [`LuaMenu.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L123)). Обычно меню поставляется отдельным архивом (`--menu <archive>` или `DefaultLuaMenu` в `springsettings.cfg`) ([`LuaMenuController.cpp#L23`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L23)).

## Доступные API и ограничения

- `CLuaMenu` регистрирует `LuaUnsyncedCtrl` (часть функций), `LuaUnsyncedRead` (часть), `LuaArchive` (`VFS.GetGames/GetMaps/GetArchiveInfo`), `VFS`, `gl`, `GL`, `Engine`, `Platform`, `LOG`, `Script` ([`LuaMenu.cpp#L76`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L76)).
- **RmlUi в `LuaMenu` недоступен**: `InitializeRmlUi()` вызывается только в `CLuaUI` ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)); для меню используйте `gl` или собственный Lua-UI.
- В `LuaMenu` удалены OpenGL-функции, не работающие до загрузки игры: `gl.DrawMiniMap`, `gl.SlaveMiniMap`, `gl.ConfigMiniMap`, `gl.Unit`, `gl.UnitRaw`, `gl.UnitShape`, `gl.UnitMultMatrix`, `gl.UnitPiece*`, `gl.Feature*`, `gl.DrawListAtUnit`, `gl.DrawFuncAtUnit`, `gl.DrawGroundCircle`, `gl.DrawGroundQuad`, `gl.GetGlobalTexNames/Coords`, `gl.GetShadowMapParams` ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136)).
- Нет доступа к симуляции (`Spring.GetAllUnits`, `CreateUnit` и т. п. отсутствуют); доступны `VFS.GetGames()`, `VFS.GetMaps()`, `VFS.GetArchiveInfo(name)` ([`LuaArchive.cpp#L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L52), [`LuaArchive.cpp#L63`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L63), [`LuaArchive.cpp#L170`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L170)).
- Управление приложением: `Spring.Start(commandline_args, startScript)`, `Spring.Restart(commandline_args, startScript)`, `Spring.Reload(startScript)`, `Spring.Quit()` ([`LuaUnsyncedCtrl.cpp#L5502`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5502), [`LuaUnsyncedCtrl.cpp#L5477`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5477), [`LuaUnsyncedCtrl.cpp#L3460`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3460)). `Spring.Start` запускает новый процесс, не завершая текущий; `startScript` — **содержимое** `script.txt` (если пусто, движок не добавляет start script; можно передать путь в `commandline_args`). При успехе вызов не возвращает управление; комментарий API отмечает «If this call returns, something went wrong».
- Настройки: `Spring.GetConfigString/Float/Int`, `Spring.SetConfigString/Float/Int(name, value, useOverlay?)`; например, `Language` читается `cont/LuaUI/layout.lua` для локализации команд ([`layout.lua#L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L29)).
- `Spring.SendLuaUIMsg(msg)` в LuaMenu обрабатывается особым образом: вызывает `luaUI->RecvLuaMsg(msg, 0)` напрямую ([`LuaMenu.cpp#L219`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L219)).

## Call-ins LuaMenu

| Call-in | Когда | Источник |
|---|---|---|
| `ActivateMenu(msg)` | LuaMenu активен без загруженной игры; `msg` передаётся из `CLuaMenuController::Activate` | [`LuaMenu.cpp#L333`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L333), [`LuaMenuController.cpp#L78`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L78) |
| `ActivateGame()` | При загрузке игры / переключении на игровое меню | [`LuaMenu.cpp#L354`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L354) |
| `AllowDraw()` | Перед отрисовкой; если возвращает `false`, кадры рисуются не чаще раза в 30 секунд | [`LuaMenu.cpp#L378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L378), [`LuaMenuController.cpp#L116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L116) |
| `DrawGenesis`, `DrawScreen(vsx,vsy)`, `DrawScreenPost(vsx,vsy)` | В цикле отрисовки меню (если `AllowDraw` разрешает или прошло 30 с) | [`LuaMenuController.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L123) |
| `Update()` | Каждый кадр обновления меню (`CLuaMenuController::Update`) | [`LuaMenuController.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L92) |
| `KeyPress`, `KeyRelease`, `TextInput`, `TextEditing` | Через `LuaMenuController` → `luaInputReceiver` / `eventHandler` | [`LuaMenuController.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L137) |
| `MousePress`, `MouseMove`, `MouseRelease`, `IsAbove`, `GetTooltip` | Через `CMouseHandler`/`luaInputReceiver` (как в игре) | [`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343) |
| `Shutdown` | При выгрузке LuaMenu | [`LuaHandle.cpp#L608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L608) |

Управление: `/luamenu reload`, `/luamenu disable`, `/luamenu <text>` (в `GotChatMsg`) ([`UnsyncedGameCommands.cpp#L2973`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L2973)).

## Пример главного меню (OpenGL)

Пример показывает кнопки «Play» (запуск игры через `Spring.Start` с `--game/--map`), «Settings» (изменение `Language` в конфиге), «Quit» (`Spring.Quit`).

```lua
-- LuaMenu/main.lua (не запускалось в движке)
local font
local buttons = {}
local mouseX, mouseY = 0, 0

local function AddButton(label, x, y, w, h, onClick)
    buttons[#buttons + 1] = { label = label, x = x, y = y, w = w, h = h, onClick = onClick }
end

local function Hit(b, x, y)
    return x >= b.x and x <= b.x + b.w and y >= b.y and y <= b.y + b.h
end

function ActivateMenu(msg)
    Spring.Echo("Menu activated", msg or "")
end

function ActivateGame()
    Spring.Echo("Menu: game loaded")
end

function AllowDraw()
    return true
end

local function InitializeUI()
    font = gl.LoadFont("fonts/FreeSansBold.otf", 18, 2, 15.0)
end

function Shutdown()
    if font then gl.DeleteFont(font) end
end

local function StartGame()
    local args = '--game "Minimal Recoil Game 0.1.0" --map "MyMap"'
    -- startScript: содержимое script.txt; пусто — движок возьмёт --game/--map
    Spring.Start(args, "")
end

local function ToggleLanguage()
    local cur = Spring.GetConfigString("Language", "en")
    Spring.SetConfigString("Language", cur == "en" and "ru" or "en")
end

function DrawGenesis()
    buttons = {}
    AddButton("Play", 120, 260, 240, 44, StartGame)
    AddButton("Toggle Language", 120, 204, 240, 44, ToggleLanguage)
    AddButton("Quit", 120, 148, 240, 44, function() Spring.Quit() end)
end

function DrawScreen(vsx, vsy)
    gl.Clear(GL.COLOR_BUFFER_BIT)
    gl.Color(0.08, 0.1, 0.14, 1)
    gl.Rect(0, 0, vsx, vsy)

    font:Begin()
    font:SetTextColor({ 1, 1, 1, 1 })
    font:Print("Recoil Menu (demo)", 120, vsy - 80, 22, "a")
    for _, b in ipairs(buttons) do
        local hover = Hit(b, mouseX, mouseY)
        gl.Color(hover and 0.25 or 0.16, hover and 0.45 or 0.25, hover and 0.7 or 0.3, 1)
        gl.Rect(b.x, b.y, b.x + b.w, b.y + b.h)
        font:SetTextColor({ 1, 1, 1, 1 })
        font:Print(b.label, b.x + b.w * 0.5, b.y + b.h * 0.5, 16, "cv")
    end
    font:End()
end

function Update()
    local x, y = Spring.GetMouseState()
    -- GetMouseState: координаты viewport (y сверху); gl.Text/Rect — снизу
    local vsx, vsy = Spring.GetViewGeometry()
    mouseX, mouseY = x, vsy - y
end

function MousePress(x, y, button)
    if button ~= 1 then return false end
    local vsx, vsy = Spring.GetViewGeometry()
    local glY = vsy - y
    for _, b in ipairs(buttons) do
        if Hit(b, x, glY) then
            b.onClick()
            return true
        end
    end
    return false
end

-- Движок исполняет LuaMenu/main.lua как чанк верхнего уровня; глобальный
-- Initialize не вызывается автоматически. Инициализируем меню явно.
InitializeUI()
```

Пояснения и ограничения:
- `gl.Clear`/`gl.Rect`/`gl.LoadFont` доступны в меню; `gl.DrawMiniMap` и функции моделей — нет ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136)).
- Координаты мыши из `GetMouseState`/`MousePress` имеют начало сверху, а `gl` — снизу; в примере выполнено преобразование `vsy - y` ([`LuaUnsyncedRead.cpp#L4098`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4098), [`LuaHandle.cpp#L3608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3608)).
- Названия игры/карты должны совпадать с `name + " " + version` из `modinfo.lua` и отображаемым именем карты; списки доступны через `VFS.GetGames()`/`VFS.GetMaps()` ([`LuaArchive.cpp#L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L52), [`LuaArchive.cpp#L63`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L63), [`making-shaders.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md)).
- Для полноценного лобби нужен формат `script.txt`; пример намеренно использует `--game/--map` в `commandline_args` и пустой `startScript`, чтобы не выдумывать структуру стартового скрипта (`PARTIAL`).
- Движок исполняет `LuaMenu/main.lua` как код верхнего уровня (`CLuaHandle::LoadCode`); глобальная функция `Initialize` не является автоматическим call-in'ом LuaMenu, поэтому в примере инициализация вызывается явно в конце файла. `DrawGenesis` пересоздаёт кнопки каждый кадр — для демонстрации; в реальном меню создавайте их один раз при инициализации/в `ActivateMenu`.

## Ссылки

- [index.md](index.md) · [rmlui.md](rmlui.md) · [examples/menu/README.md](examples/menu/README.md)
- [`rts/Lua/LuaMenu.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L57) · [`rts/Menu/LuaMenuController.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L92)
