-- Список Lua AI игры (читается rts/ExternalAI/LuaAIImplHandler.cpp:
-- LuaParser("LuaAI.lua")).
-- Формат: массив строк или таблиц { name, desc, version }.
-- shortName должен совпадать с ShortName в start script ([AI0]) и с
-- проверкой Spring.GetTeamLuaAI(teamID) в synced-гаджете.
return {
	{
		name = "SimpleBot",
		desc = "Простой детерминированный Lua-бот: экономика, завод, танки, атака.",
		version = "0.1.0",
	},
}
