-- Метаданные игры «Производственная цепочка» для Recoil Engine 2026.11.11.
-- Обязательные поля modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "Production Chain",
	shortname   = "PCHAIN",
	game        = "Production Chain",
	shortgame   = "PCHAIN",
	description = "Производственная цепочка: шахтёр -> переработчик -> завод -> продвинутый юнит.",
	version     = "0.1.0",
	modtype     = 1, -- primary game

	depend = {
		"Spring Cursors",
	},
}

return modinfo
