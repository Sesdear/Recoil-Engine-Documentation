-- Продукт фабрики (проект 11-factory): простой мобильный танк без оружия.
-- MoveDef "factory_tank_move" (speedModClass = 0 Tank).
return {
	factory_tank = {
		name        = "factory_tank",
		humanname   = "Factory Tank",
		description = "Танк, выпускаемый фабрикой factory.",

		objectname  = "tank_product.s3o",
		script      = "none.lua",

		health    = 500,
		metalcost = 120,
		energycost = 80,
		buildtime = 12,
		mass      = 700,

		sightdistance = 360,
		footprintx    = 2,
		footprintz    = 2,

		canmove       = true,
		speed         = 85,
		rspeed        = 30,
		maxacc        = 0.2,
		maxdec        = 0.25,
		turnrate      = 800,
		turninplace   = true,
		movementclass = "factory_tank_move",

		canattack = false,
		canrepeat = false,

		collisionvolumetype    = "box",
		collisionvolumescales  = "28 14 34",
		collisionvolumeoffsets = "0 7 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "factory_product",
		},
	},
}
