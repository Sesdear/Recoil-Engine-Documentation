-- Метаданные игры 'Resource Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "Resource Project",
	shortname   = "RES12",
	game        = "Resource Project",
	shortgame   = "RES12",
	description = "Металлоэкстрактор, солнечная, приливная и ветровая генерация.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
