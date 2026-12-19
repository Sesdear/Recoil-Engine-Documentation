-- Первый UnitDef проекта 03-first-unit.
-- Файл загружается basecontent: gamedata/defs.lua -> gamedata/unitdefs.lua
-- -> VFS.DirList('units/', '*.lua'). Файл обязан вернуть таблицу { [name] = unitDef }.
-- Модель обязательна: basecontent's unitdefs.lua удаляет def, если objectname
-- отсутствует или файл objects3d/<objectname> не найден.
return {
	first_unit = {
		name        = "first_unit",
		humanname   = "First Unit",
		description = "Первый статичный юнит: куб-пилон без движения и оружия.",

		objectname  = "first_unit.s3o",
		script      = "none.lua", -- .lua без Lua Unit Script framework => NullUnitScript

		health      = 300,
		metalcost   = 40,
		energycost  = 0,
		buildtime   = 5,
		mass        = 40,

		sightdistance = 320,
		footprintx    = 1,
		footprintz    = 1,

		canmove    = false,
		canattack  = false,
		canguard   = false,
		canpatrol  = false,
		canrepeat  = false,
		reclaimable = false,
		repairable  = false,
		capturable  = false,

		collisionvolumetype   = "box",
		collisionvolumescales = "18 26 18",
		collisionvolumeoffsets = "0 13 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "tutorial_unit",
		},
	},
}
