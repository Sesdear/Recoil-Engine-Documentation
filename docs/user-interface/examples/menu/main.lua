-- LuaMenu/main.lua — пример главного меню на Lua + OpenGL.
-- Устанавливается как LuaMenu/main.lua архива меню (--menu <archive> или DefaultLuaMenu).
-- RmlUi в LuaMenu недоступен (инициализируется только в CLuaUI).
-- Статус: статическая проверка luac -p; в движке не запускался.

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

local function GetGlMouse()
    local vsx, vsy = Spring.GetViewGeometry()
    local mx, my = Spring.GetMouseState()
    return mx, vsy - my
end

local function StartGame()
    -- В реальном меню сформируйте script.txt (см. формат start script в документации).
    -- Здесь используется запуск по --game/--map; имена должны совпадать с archive names.
    local args = '--game "Minimal Recoil Game 0.1.0" --map "MyMap"'
    Spring.Start(args, "")
end

local function ToggleLanguage()
    local cur = Spring.GetConfigString("Language", "en")
    Spring.SetConfigString("Language", cur == "en" and "ru" or "en")
    Spring.Echo("Language set to", Spring.GetConfigString("Language", "en"))
end

local function Quit()
    Spring.Quit()
end

function ActivateMenu(msg)
    Spring.Echo("LuaMenu ActivateMenu:", msg or "")
end

function ActivateGame()
    Spring.Echo("LuaMenu ActivateGame")
end

function AllowDraw()
    return true
end

local function InitializeUI()
    font = gl.LoadFont("fonts/FreeSansBold.otf", 18, 2, 15.0)
    buttons = {}
    AddButton("Play", 120, 260, 260, 44, StartGame)
    AddButton("Toggle Language", 120, 204, 260, 44, ToggleLanguage)
    AddButton("Quit", 120, 148, 260, 44, Quit)
end

function Shutdown()
    if font then
        gl.DeleteFont(font)
        font = nil
    end
end

function Update()
    local x, y = GetGlMouse()
    mouseX, mouseY = x, y
end

function DrawScreen(vsx, vsy)
    gl.Color(0.07, 0.09, 0.13, 1.0)
    gl.Rect(0, 0, vsx, vsy)

    gl.Color(0.12, 0.16, 0.24, 1.0)
    gl.Rect(0, 0, 520, vsy)

    if not font then
        font = gl.LoadFont("fonts/FreeSansBold.otf", 18, 2, 15.0)
    end

    font:Begin()
    font:SetTextColor({ 1, 1, 1, 1 })
    font:Print("Recoil Example Menu", 120, vsy - 90, 22, "a")
    for _, b in ipairs(buttons) do
        local hover = Hit(b, mouseX, mouseY)
        if hover then
            gl.Color(0.25, 0.5, 0.78, 1.0)
        else
            gl.Color(0.16, 0.26, 0.38, 1.0)
        end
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

-- LuaMenu engine executes the file as top-level chunk; call our init explicitly.
InitializeUI()
