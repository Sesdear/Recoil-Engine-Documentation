-- Метаданные игры 'Infantry Unit Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "Infantry Unit Project",
	shortname   = "INF08",
	game        = "Infantry Unit Project",
	shortgame   = "INF08",
	description = "Пехотный юнит KBot с анимацией шага и стрельбы.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
