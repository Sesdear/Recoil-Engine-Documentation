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
