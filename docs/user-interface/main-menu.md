# Главное меню (LuaMenu)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для загрузки, API и цикла отрисовки; примеры не запускались (`PARTIAL`).

`LuaMenu` — unsynced Lua-окружение для главного меню и экранов лобби/загрузки. Движок загружает **`LuaMenu/main.lua`** из VFS в режиме `MENU .. MOD .. BASE` (`SPRING_VFS_MENU SPRING_VFS_MOD SPRING_VFS_BASE`) и исполняет его как код окружения ([`LuaMenu.cpp#L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L59), [`LuaMenu.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L123)).

Обычно меню поставляется отдельным архивом (`--menu <archive>` или `DefaultLuaMenu` в `springsettings.cfg`) ([`LuaMenuController.cpp#L23`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L23)).

## Доступные API и ограничения

- `CLuaMenu` регистрирует `LuaUnsyncedCtrl` (часть функций), `LuaUnsyncedRead` (часть), `LuaArchive` (`VFS.GetGames/GetMaps/GetArchiveInfo`), `VFS`, `gl`, `GL`, `Engine`, `Platform`, `LOG`, `Script` ([`LuaMenu.cpp#L76`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L76)).
- **RmlUi в `LuaMenu` недоступен**: `InitializeRmlUi()` вызывается только в `CLuaUI` ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)); для меню используйте `gl` или собственный Lua-UI.
- В `LuaMenu` удалены OpenGL-функции, не работающие до загрузки игры: `gl.DrawMiniMap`, `gl.SlaveMiniMap`, `gl.ConfigMiniMap`, `gl.Unit`, `gl.UnitRaw`, `gl.UnitShape`, `gl.UnitMultMatrix`, `gl.UnitPiece*`, `gl.Feature*`, `gl.DrawListAtUnit`, `gl.DrawFuncAtUnit`, `gl.DrawGroundCircle`, `gl.DrawGroundQuad`, `gl.GetGlobalTexNames/Coords`, `gl.GetShadowMapParams` ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136)).
- Нет доступа к симуляции (`Spring.GetAllUnits`, `CreateUnit` и т. п. отсутствуют); доступны `VFS.GetGames()`, `VFS.GetMaps()`, `VFS.GetArchiveInfo(name)` ([`LuaArchive.cpp#L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L52), [`LuaArchive.cpp#L63`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L63), [`LuaArchive.cpp#L170`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L170)).
- Управление приложением:
  - `Spring.Start(commandline_args, startScript)` — запускает новый процесс ([`LuaUnsyncedCtrl.cpp#L5512`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5512));
  - `Spring.Restart(commandline_args, startScript)` — в `2026.11.11` работает как `Reload` ([`LuaUnsyncedCtrl.cpp#L5495`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5495));
  - `Spring.Reload(startScript)` — перезапуск внутри процесса ([`LuaUnsyncedCtrl.cpp#L5481`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5481));
  - `Spring.Quit()` — выход ([`LuaUnsyncedCtrl.cpp#L3465`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3465)).
- **`Spring.Start` (`VERIFIED_SOURCE`):** в `2026.11.11` `commandline_args` фактически **не передаются** новому процессу: блок копирования `springArgs` в `ReloadOrRestart` отключён `#if 0`.
  - Рабочий способ запустить матч — передать вторым аргументом **содержимое `script.txt`** (не пустое): движок записывает его в `script.txt` в каталоге записи и передаёт этот файл новому процессу.
  - Пустой `startScript` означает запуск нового процесса без start script (он откроет меню/лобби).
- **`Spring.Restart` и `Spring.Reload`:** в `2026.11.11` `Restart` работает как `Reload` — устанавливает `gameSetup->reloadScript = scriptText` и `gu->globalReload = true`; `commandline_args` игнорируются. `Reload(startScript)` перезапускает игру внутри процесса с переданным скриптом.
- Формат `script.txt` — см. [../configuration/start-scripts.md](../configuration/start-scripts.md). В минимальном скрипте нужны секция `[GAME]` (`MapName`, `GameType`, `IsHost=1`, `MyPlayerName`, ...), `[PLAYER0]`, `[TEAM0]`, `[ALLYTEAM0]`.
- Настройки: `Spring.GetConfigString/Float/Int`, `Spring.SetConfigString/Float/Int(name, value, useOverlay?)`; например, `Language` читается `cont/LuaUI/layout.lua` для локализации команд ([`layout.lua#L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L29)).
- `Spring.SendLuaUIMsg(msg)` в `LuaMenu` обрабатывается особым образом: `CLuaMenu::SendLuaUIMsg` вызывает `luaUI->RecvLuaMsg(msg, 0)` напрямую, без сети ([`LuaMenu.cpp#L405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L405)).

## Call-ins LuaMenu

| Call-in | Когда | Источник |
|---|---|---|
| `ActivateMenu(msg)` | LuaMenu активен без загруженной игры; `msg` передаётся из `CLuaMenuController::Activate` | [`LuaMenu.cpp#L333`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L333), [`LuaMenuController.cpp#L78`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L78) |
| `ActivateGame()` | При загрузке игры / переключении на игровое меню | [`LuaMenu.cpp#L354`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L354) |
| `AllowDraw()` | Перед отрисовкой; если возвращает `false`, кадры рисуются не чаще раза в 30 секунд | [`LuaMenu.cpp#L378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L378), [`LuaMenuController.cpp#L116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L116) |
| `DrawGenesis`, `DrawScreen(vsx,vsy)`, `DrawScreenPost(vsx,vsy)` | В цикле отрисовки меню (если `AllowDraw` разрешает или прошло 30 с) | [`LuaMenuController.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L123) |
| `Update()` | Каждый кадр обновления меню (`CLuaMenuController::Update` → `eventHandler.Update`) | [`LuaMenuController.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L92) |
| `KeyPress`, `KeyRelease`, `TextInput`, `TextEditing` | Через `LuaMenuController` → `luaInputReceiver` / `eventHandler` | [`LuaMenuController.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L137) |
| `MousePress`, `MouseMove`, `MouseRelease`, `IsAbove`, `GetTooltip` | Через `CMouseHandler`/`luaInputReceiver` (как в игре); координаты LuaMenu — GL-координаты (снизу вверх) | [`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343) |
| `Shutdown` | При выгрузке LuaMenu | [`LuaHandle.cpp#L608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L608) |

Управление: `/luamenu reload`, `/luamenu disable`, `/luamenu <text>` (в `GotChatMsg`) ([`UnsyncedGameCommands.cpp#L2973`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L2973)).

## Пример главного меню (OpenGL)

Пример показывает кнопки «Play» (запуск игры через `Spring.Start` с готовым start-script), «Toggle Language» (изменение `Language` в конфиге), «Quit» (`Spring.Quit`). Имена игры/карты берутся из `VFS.GetGames()`/`VFS.GetMaps()`.

```lua
-- LuaMenu/main.lua (не запускалось в движке)
local font
local buttons = {}
local mouseX, mouseY = 0, 0

local function Hit(b, x, y)
    return x >= b.x and x <= b.x + b.w and y >= b.y and y <= b.y + b.h
end

local function AddButton(label, x, y, w, h, onClick)
    buttons[#buttons + 1] = {
        label = label, x = x, y = y, w = w, h = h, onClick = onClick,
    }
end

local function BuildStartScript(gameType, mapName)
    return string.format([[[GAME]
{
    MapName=%s;
    GameType=%s;
    IsHost=1;
    MyPlayerName=MenuPlayer;
    GameStartDelay=2;
    StartPosType=1;
    RecordDemo=0;
    FixedRNGSeed=12345;
    NumPlayers=1;
    NumTeams=1;
    NumAllyTeams=1;

    [PLAYER0]
    {
        Name=MenuPlayer;
        Spectator=0;
        Team=0;
    }

    [TEAM0]
    {
        TeamLeader=0;
        AllyTeam=0;
    }

    [ALLYTEAM0]
    {
        NumAllies=0;
    }
}
]], mapName, gameType)
end

local function StartGame()
    local games = VFS.GetGames()
    local maps = VFS.GetMaps()
    if not games[1] or not maps[1] then
        Spring.Echo("Menu: no game or map installed")
        return
    end
    local script = BuildStartScript(games[1], maps[1])
    -- В 2026.11.11 commandline_args игнорируются; передаём содержимое script.txt
    Spring.Start("", script)
end

local function ToggleLanguage()
    local cur = Spring.GetConfigString("Language", "en")
    local nextLang = (cur == "en") and "ru" or "en"
    Spring.SetConfigString("Language", nextLang)
    Spring.Echo("Language set to", Spring.GetConfigString("Language", "en"))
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
    buttons = {}
    AddButton("Play", 120, 260, 260, 44, StartGame)
    AddButton("Toggle Language", 120, 204, 260, 44, ToggleLanguage)
    AddButton("Quit", 120, 148, 260, 44, function() Spring.Quit() end)
end

function Shutdown()
    if font then
        gl.DeleteFont(font)
        font = nil
    end
end

function Update()
    -- LuaMenu-мышь уже в GL-координатах (снизу вверх)
    mouseX, mouseY = Spring.GetMouseState()
end

function DrawScreen(vsx, vsy)
    gl.Clear(GL.COLOR_BUFFER_BIT)
    gl.Color(0.08, 0.10, 0.14, 1)
    gl.Rect(0, 0, vsx, vsy)

    gl.Color(0.12, 0.16, 0.24, 1)
    gl.Rect(0, 0, 520, vsy)

    if not font then
        font = gl.LoadFont("fonts/FreeSansBold.otf", 18, 2, 15.0)
    end

    font:Begin()
    font:SetTextColor({ 1, 1, 1, 1 })
    font:Print("Recoil Menu (demo)", 120, vsy - 90, 22, "a")
    for _, b in ipairs(buttons) do
        local hover = Hit(b, mouseX, mouseY)
        gl.Color(hover and 0.25 or 0.16, hover and 0.45 or 0.25, hover and 0.70 or 0.30, 1)
        gl.Rect(b.x, b.y, b.x + b.w, b.y + b.h)
        font:SetTextColor({ 1, 1, 1, 1 })
        font:Print(b.label, b.x + b.w * 0.5, b.y + b.h * 0.5, 16, "cv")
    end
    font:End()
end

function MousePress(x, y, button)
    if button ~= 1 then
        return false
    end
    for _, b in ipairs(buttons) do
        if Hit(b, x, y) then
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

**Пояснения и ограничения:**

- `gl.Clear`/`gl.Rect`/`gl.LoadFont` доступны в меню; `gl.DrawMiniMap` и функции моделей — нет ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136)).
- Координаты LuaMenu-мыши (`GetMouseState`, `MousePress`) — GL-координаты (начало в левом нижнем углу): `CLuaHandle::MousePress` пересчитывает `y` как `viewSizeY - y - 1`. Пересчёт `vsy - y` не нужен.
- Имена игры/карты в `script.txt` должны совпадать с `GetNameVersioned()` (для игры — `name + " " + version` из `modinfo.lua`) и отображаемым именем карты; `VFS.GetGames()`/`VFS.GetMaps()` возвращают именно их ([`LuaArchive.cpp#L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L52), [`LuaArchive.cpp#L63`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L63)).
- `StartGame` берёт первую игру и первую карту; для полноценного лобби нужен выбор из списков и формирование `script.txt` (см. [../configuration/start-scripts.md](../configuration/start-scripts.md)).
- Движок исполняет `LuaMenu/main.lua` как код верхнего уровня (`CLuaHandle::LoadCode`); глобальная функция `Initialize` не является автоматическим call-in'ом LuaMenu, поэтому в примере инициализация вызывается явно в конце файла.
- `DrawScreen` в меню вызывается только когда `AllowDraw()` истинно (и `globalRendering->active`) или прошло 30 с с прошлого кадра ([`LuaMenuController.cpp#L110`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L110)).

**Проверка:** поместите файл как `LuaMenu/main.lua` в архив меню и запустите `./spring --menu path/to/menu.zip` (или укажите `DefaultLuaMenu`). Ожидается экран с тремя кнопками; нажатие Play создаёт `script.txt` в каталоге записи и запускает новый процесс; в `infolog.txt` — сообщения меню и ошибки загрузки при их наличии.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Play` запускает движок без матча | В `Spring.Start` переданы `--game/--map`, но `commandline_args` игнорируются в `2026.11.11` | Передайте содержимое `script.txt` вторым аргументом, а первым — пустую строку |
| `Spring.Start` пишет ошибку/не запускает игру | Пустой `startScript` или неверные `MapName`/`GameType` | Проверьте `[GAME]` и имена из `VFS.GetGames()`/`VFS.GetMaps()`; см. [start-scripts.md](../configuration/start-scripts.md) |
| Кнопки не нажимаются/нажимаются зеркально | Применён пересчёт `vsy - y` к LuaMenu-координатам | Используйте `x, y` из `MousePress`/`GetMouseState` напрямую (они уже GL-координаты) |
| `gl.DrawMiniMap`/`gl.Unit` равны `nil` | Эти функции удалены в LuaMenu | Не вызывайте их в меню; RmlUi также недоступен |
| `RmlUi` равен `nil` | RmlUi инициализируется только в LuaUI | Используйте OpenGL/Lua-UI в меню |
| Меню не рисуется | `AllowDraw()` возвращает `false` и прошло меньше 30 с, либо `globalRendering->active == false` | Возвращайте `true` из `AllowDraw` для активного меню |
| `Initialize()` не выполняется | Движок не вызывает его автоматически для `LuaMenu/main.lua` | Вызывайте инициализацию явно в конце файла или в `ActivateMenu` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CLuaMenu` создаётся с `CLuaHandle("LuaMenu", LUA_HANDLE_ORDER_MENU, true, false)`, читает `LuaMenu/main.lua` в режиме `MENU .. MOD .. BASE`, инициализирует `LuaUtils::OpenUnsynced`, регистрирует библиотеки, вызывает `RemoveSomeOpenGLFunctions(L)` и исполняет `LoadCode` ([`LuaMenu.cpp#L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L48), [`LuaMenu.cpp#L54`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L54), [`LuaMenu.cpp#L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L96), [`LuaMenu.cpp#L104`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L104)).
    - `LoadCode` исполняет загруженный чанк через `lua_pcall` и не ищет глобальную функцию `Initialize`; комментарий «this also runs the Initialize callin» в `LuaMenu.cpp` не означает автоматического call-in'а `Initialize` ([`LuaHandle.cpp#L535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535)).
    - `CLuaMenu::LoadFile` использует `CFileHandler(name, SPRING_VFS_MENU SPRING_VFS_MOD SPRING_VFS_BASE)`; если код пуст, `KillLua()` ([`LuaMenu.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L123)).
    - `CLuaMenuController::Draw` проверяет `AllowDraw()` и таймер 30 с, затем вызывает `eventHandler.DrawGenesis()`, `DrawScreen()`, `mouse->DrawCursor()`, `DrawScreenPost()`; `Update()` вызывает `eventHandler.Update()`, `GetCurrentTooltip` и т. д. ([`LuaMenuController.cpp#L104`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L104), [`LuaMenuController.cpp#L116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L116)).
    - `ReloadOrRestart` (`LuaUnsyncedCtrl.cpp`) при `newProcess == true` (Start) копирует `springArgs` под `#if 0`, записывает `scriptText` в `script.txt` в `GetWriteDirPath()` и вызывает `Platform::ExecuteProcess(processArgs, true)`; при `newProcess == false` (Reload/Restart) только выставляет `gameSetup->reloadScript` и `gu->globalReload` ([`LuaUnsyncedCtrl.cpp#L3409`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3409), [`LuaUnsyncedCtrl.cpp#L3433`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3433)).
    - `CLuaMenu::SendLuaUIMsg` напрямую вызывает `luaUI->RecvLuaMsg(msg, 0)` при наличии `luaUI` ([`LuaMenu.cpp#L405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L405)).
    - `CMouseHandler` передаёт мышь `luaInputReceiver` (а он — `EventHandler`/LuaMenu) после `RmlGui`; `CLuaHandle::MousePress` переводит координаты в `x - viewPosX`, `viewSizeY - y - 1` ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343), [`LuaHandle.cpp#L3608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3608)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: точки входа, доступные библиотеки, удалённые OpenGL-функции, call-in'ы и логика `Spring.Start`/`Reload` сверены с исходниками на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: пример не запускался в движке; поведение нового процесса зависит от установленной игры/карты и прав на каталог записи.
    - [`examples/menu/README.md`](examples/menu/README.md) — описание примера меню.

## Связанные материалы

- [Обзор UI](index.md) · [RmlUi](rmlui.md) · [Примеры UI](examples/README.md) · [examples/menu](examples/menu/README.md)
- [Start script (TDF)](../configuration/start-scripts.md) · [Конфигурация движка](../configuration/engine-config.md) · [Команды](../configuration/commands.md)
- [Обзор LuaMenu](../lua/luamenu.md) · [Проект 15-game-hud](../projects/15-game-hud.md)

## Следующий шаг

Перейдите к [минимальной конфигурации](../configuration/index.md) или [примерам UI](examples/README.md), чтобы проверить меню и HUD в запущенной игре.

<div class="lesson-nav" markdown>

[← Обзор UI](index.md){ .md-button }

[Далее: Примеры UI →](examples/README.md){ .md-button .md-button--primary .lesson-next }

</div>
