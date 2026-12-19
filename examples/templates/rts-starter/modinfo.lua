-- Метаданные игры RTS Starter для Recoil Engine.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "RTS Starter",
	shortname   = "RTSST",
	game        = "RTS Starter",
	shortgame   = "RTSST",
	description = "Две фракции, builder/tank/factory/generator, снаряды, feature и HUD.",
	version     = "0.1.0",
	modtype     = 1, -- primary game

	depend = {
		"Spring Cursors",
	},
}

return modinfo
