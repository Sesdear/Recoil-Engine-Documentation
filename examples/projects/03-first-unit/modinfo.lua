-- Метаданные игры 'First Unit Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "First Unit Project",
	shortname   = "UNIT03",
	game        = "First Unit Project",
	shortgame   = "UNIT03",
	description = "Первый UnitDef, процедурная S3O-модель и спавн юнита.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
