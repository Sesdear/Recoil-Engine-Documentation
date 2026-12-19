-- UnitDef пехоты (проект 08-infantry-unit).
-- KBot: MoveDef "infantry_bot" со speedModClass = 1 (KBot).
-- Анимация ходьбы и отдачи — scripts/infantry.lua (Lua Unit Script).
return {
	light_infantry = {
		name        = "light_infantry",
		humanname   = "Light Infantry",
		description = "Лёгкий пехотинец с винтовкой Rifle.",

		objectname  = "infantry.s3o",
		script      = "infantry.lua",

		health    = 180,
		metalcost = 50,
		energycost = 20,
		buildtime = 8,
		mass      = 50,

		sightdistance = 300,
		footprintx    = 1,
		footprintz    = 1,

		canmove       = true,
		speed         = 55,
		rspeed        = 30,
		maxacc        = 0.25,
		maxdec        = 0.3,
		turnrate      = 2500,
		turninplace   = true,
		movementclass = "infantry_bot",

		canattack = true,
		firestate = 2,

		weapons = {
			{ name = "infantry_rifle" },
		},

		collisionvolumetype    = "box",
		collisionvolumescales  = "18 26 18",
		collisionvolumeoffsets = "0 13 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "infantry",
		},
	},
}
