-- Метаданные игры 'Air Unit Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "Air Unit Project",
	shortname   = "AIR09",
	game        = "Air Unit Project",
	shortgame   = "AIR09",
	description = "Воздушный юнит (гоншип) с MoveType Hover Air.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
