-- Минимальный идентификатор игры для Recoil Engine.
-- Формат: Lua-файл возвращает таблицу; ключи читаются без учёта регистра.
-- Источник: rts/System/FileSystem/ArchiveScanner.cpp (knownTags, ArchiveData::IsValid).
local modinfo = {
	name        = "Minimal Recoil Game",
	shortname   = "MRG",
	game        = "Minimal Recoil Game",
	shortgame   = "MRG",
	description = "Минимальный шаблон игры: synced gadget и HUD-виджет без юнитов.",
	version     = "0.1.0",
	modtype     = 1, -- 1 = primary game (см. ArchiveScanner.h, namespace modtype)

	-- "Spring content v1" (springcontent.sdz) движок добавляет автоматически
	-- для архивов с modtype primary/hidden. Явная зависимость на курсоры
	-- подключает стандартный набор курсоров из base/cursors.sdz.
	depend = {
		"Spring Cursors",
	},
}

return modinfo
