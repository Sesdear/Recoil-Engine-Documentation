-- Метаданные игры 'Animated Unit Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "Animated Unit Project",
	shortname   = "ANIM07",
	game        = "Animated Unit Project",
	shortgame   = "ANIM07",
	description = "Анимированный объект на Lua Unit Script.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
