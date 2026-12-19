-- Метаданные игры 'Naval Unit Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "Naval Unit Project",
	shortname   = "NAVAL10",
	game        = "Naval Unit Project",
	shortgame   = "NAVAL10",
	description = "Морской юнит: корабль и подлодка, MoveDef Ship.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
