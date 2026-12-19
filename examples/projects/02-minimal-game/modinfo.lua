-- Метаданные игры 'Minimal Game Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "Minimal Game Project",
	shortname   = "MINIG02",
	game        = "Minimal Game Project",
	shortgame   = "MINIG02",
	description = "Минимальная игра с логикой старта и победы по таймеру.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
