-- Метаданные игры 'First Unit Model Project' для Recoil Engine 2026.11.11.
-- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
local modinfo = {
	name        = "First Unit Model Project",
	shortname   = "MODEL04",
	game        = "First Unit Model Project",
	shortgame   = "MODEL04",
	description = "UnitDef с процедурной моделью, текстурой и collisionVolume.",
	version     = "0.1.0",
	modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

	depend = {
		"Spring Cursors",
	},
}

return modinfo
