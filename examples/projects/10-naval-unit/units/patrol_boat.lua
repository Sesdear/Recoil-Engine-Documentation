-- UnitDef корабля (проект 10-naval-unit).
-- Наземный юнит с MoveDef "ship_small" (speedModClass = 3 Ship).
-- Требует карту с водой; см. README.
return {
	patrol_boat = {
		name        = "patrol_boat",
		humanname   = "Patrol Boat",
		description = "Патрульный катер с пушкой; движется только по воде.",

		objectname  = "boat.s3o",
		script      = "none.lua",

		health    = 1200,
		metalcost = 300,
		energycost = 150,
		buildtime = 20,
		mass      = 2000,

		sightdistance = 450,
		sonardistance = 600,
		footprintx    = 2,
		footprintz    = 2,

		canmove       = true,
		speed         = 60,
		rspeed        = 18,
		maxacc        = 0.06,
		maxdec        = 0.05,
		turnrate      = 500,
		turninplace   = false,
		movementclass = "ship_small",

		canattack = true,
		firestate = 2,

		weapons = {
			{ name = "boat_cannon", maxangledif = 360, maindir = { 0, 0, 1 } },
		},

		collisionvolumetype    = "box",
		collisionvolumescales  = "20 16 48",
		collisionvolumeoffsets = "0 8 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "ship",
		},
	},
}
