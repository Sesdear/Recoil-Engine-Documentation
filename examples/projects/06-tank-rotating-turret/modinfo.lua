-- Метаданные игры 'Tank Turret Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "Tank Turret Project",
	shortname   = "TANK06",
	game        = "Tank Turret Project",
	shortgame   = "TANK06",
	description = "Танк с вращающейся башней и Lua Unit Script.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
