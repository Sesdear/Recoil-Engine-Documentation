-- Приливный генератор (проект 12-resource-extractor).
-- tidalGenerator умножается на текущую силу приливов карты (Game.tidal):
-- envResHandler.GetCurrentTidalStrength() * 0.5 за slow-update (Unit.cpp).
return {
	tidal = {
		name        = "tidal",
		humanname   = "Tidal Generator",
		description = "Выработка энергии зависит от tidalStrength карты.",

		objectname  = "tidal.s3o",
		script      = "none.lua",

		health    = 450,
		metalcost = 70,
		energycost = 30,
		buildtime = 10,
		mass      = 450,

		sightdistance = 260,
		footprintx    = 2,
		footprintz    = 2,
		yardmap       = "oo oo",

		canmove   = false,
		canattack = false,

		tidalgenerator    = 1,
		activatewhenbuilt = true,
		onoffable         = true,

		collisionvolumetype    = "box",
		collisionvolumescales  = "18 18 18",
		collisionvolumeoffsets = "0 9 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "tidal_generator",
		},
	},
}
