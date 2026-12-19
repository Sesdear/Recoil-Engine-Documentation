-- Фабрика (проект 11-factory).
-- Здание 4x4: builder=true, workertime>0, builddistance>0, непустой yardmap
-- => IsBuilderUnit() && IsBuildingUnit() => isFactory = true (UnitDef.cpp).
-- Низкое разрешение yardmap: (footprintX x footprintZ) = 4x4 символа
-- (xsize = footprintX * 2, ширина низкого yardmap = xsize / 2).
return {
	factory = {
		name        = "factory",
		humanname   = "Factory",
		description = "Фабрика 4x4: производит factory_tank.",

		objectname  = "factory.s3o",
		script      = "none.lua",

		health    = 2500,
		metalcost = 400,
		energycost = 300,
		buildtime = 30,
		mass      = 4000,

		sightdistance = 420,
		footprintx    = 4,
		footprintz    = 4,
		yardmap       = "oocc oocc oocc oocc",

		canmove   = false,
		canattack = false,
		canrepeat = false,

		builder       = true,
		isfactory     = true,
		workertime    = 50,
		builddistance = 180,
		shownanospray = true,
		buildoptions  = { "factory_tank" },

		collisionvolumetype    = "box",
		collisionvolumescales  = "92 44 108",
		collisionvolumeoffsets = "0 22 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "factory",
		},
	},
}
