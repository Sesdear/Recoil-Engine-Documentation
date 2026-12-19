--------------------------------------------------------------------------------
-- Точка входа LuaUI для минимального шаблона.
-- Адаптировано из точки входа RecoilExampleMod и basecontent:
--   rts/Lua/LuaUI.cpp (загрузка luaui.lua или LuaUI/main.lua)
--   cont/base/springcontent/LuaHandler/handler.lua (универсальный обработчик)
-- Движок сам по себе не считает этот файл виджетом: он лишь запускает
-- окружение LuaUI. Виджеты лежат в LuaUI/Widgets/*.lua.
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

-- Утилиты и универсальный addon-обработчик из basecontent (springcontent.sdz).
VFS.Include("LuaHandler/Utilities/utils.lua", nil, VFS.DEF_MODE)
include "LuaHandler/handler.lua"

Spring.Log(LUA_NAME, "info", LUA_VERSION .. " (" .. _VERSION .. ")")
