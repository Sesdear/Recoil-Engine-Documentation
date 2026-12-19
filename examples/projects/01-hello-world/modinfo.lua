-- Метаданные игры 'Hello World Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "Hello World Project",
	shortname   = "HELLO01",
	game        = "Hello World Project",
	shortgame   = "HELLO01",
	description = "Проверка окружения: минимальные LuaRules/LuaUI.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
