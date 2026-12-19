-- Метаданные игры 'First Weapon Unit Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "First Weapon Unit Project",
	shortname   = "WPN05",
	game        = "First Weapon Unit Project",
	shortgame   = "WPN05",
	description = "Первый юнит с WeaponDef и проверкой стрельбы.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
