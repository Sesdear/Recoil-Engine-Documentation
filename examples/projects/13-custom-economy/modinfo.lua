-- Метаданные игры 'Custom Economy Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "Custom Economy Project",
	shortname   = "ECON13",
	game        = "Custom Economy Project",
	shortgame   = "ECON13",
	description = "Дополнительный ресурс Research Points в Lua.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
