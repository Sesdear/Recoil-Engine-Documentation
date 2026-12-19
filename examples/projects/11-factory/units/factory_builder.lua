-- Мобильный строитель (проект 11-factory).
-- Строит фабрику factory; MoveDef "factory_bot" (KBot).
return {
	factory_builder = {
		name        = "factory_builder",
		humanname   = "Factory Builder",
		description = "Мобильный строитель: строит фабрику factory.",

		objectname  = "builder.s3o",
		script      = "none.lua",

		health    = 350,
		metalcost = 70,
		energycost = 40,
		buildtime = 8,
		mass      = 120,

		sightdistance = 350,
		footprintx    = 1,
		footprintz    = 1,

		canmove       = true,
		speed         = 65,
		rspeed        = 30,
		maxacc        = 0.2,
		maxdec        = 0.25,
		turnrate      = 1200,
		turninplace   = true,
		movementclass = "factory_bot",

		canattack  = false,
		canguard   = true,
		canpatrol  = true,
		canrepair  = true,
		canreclaim = true,
		canassist  = true,

		builder       = true,
		workertime    = 25,
		builddistance = 160,
		shownanospray = true,
		buildoptions  = { "factory" },

		collisionvolumetype    = "box",
		collisionvolumescales  = "16 18 16",
		collisionvolumeoffsets = "0 9 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",
	},
}
