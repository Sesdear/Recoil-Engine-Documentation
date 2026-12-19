-- Ветровой генератор (проект 12-resource-extractor).
-- windGenerator ограничивает текущую выработку от ветра карты:
-- min(GetCurrentWindStrength(), windGenerator) * 0.5 за slow-update (Unit.cpp).
return {
	wind_turbine = {
		name        = "wind_turbine",
		humanname   = "Wind Turbine",
		description = "Выработка энергии зависит от ветра карты (до +10 энергии/с).",

		objectname  = "wind_turbine.s3o",
		script      = "none.lua",

		health    = 350,
		metalcost = 60,
		energycost = 10,
		buildtime = 8,
		mass      = 350,

		sightdistance = 260,
		footprintx    = 2,
		footprintz    = 2,
		yardmap       = "oo oo",

		canmove   = false,
		canattack = false,

		windgenerator     = 10,
		activatewhenbuilt = true,
		onoffable         = true,
		energystorage     = 25,

		collisionvolumetype    = "box",
		collisionvolumescales  = "10 40 10",
		collisionvolumeoffsets = "0 20 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "wind_generator",
		},
	},
}
