-- Метаданные игры 'Factory Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "Factory Project",
	shortname   = "FACT11",
	game        = "Factory Project",
	shortgame   = "FACT11",
	description = "Фабрика с очередью производства и мобильным строителем.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
