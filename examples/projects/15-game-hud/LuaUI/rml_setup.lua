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
