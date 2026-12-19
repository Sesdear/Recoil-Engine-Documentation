-- Солнечная электростанция (проект 12-resource-extractor).
-- energyMake начисляется безусловно в CUnit::SlowUpdate (Unit.cpp).
return {
	solar = {
		name        = "solar",
		humanname   = "Solar Panel",
		description = "Даёт +12 энергии/с и +100 к хранилищу энергии.",

		objectname  = "solar.s3o",
		script      = "none.lua",

		health    = 400,
		metalcost = 80,
		energycost = 0,
		buildtime = 10,
		mass      = 400,

		sightdistance = 260,
		footprintx    = 2,
		footprintz    = 2,
		yardmap       = "oo oo",

		canmove   = false,
		canattack = false,

		energymake    = 12,
		energystorage = 100,

		collisionvolumetype    = "box",
		collisionvolumescales  = "26 12 26",
		collisionvolumeoffsets = "0 6 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "energy_generator",
		},
	},
}
