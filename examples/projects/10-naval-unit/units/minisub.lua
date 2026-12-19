-- UnitDef подлодки (проект 10-naval-unit).
-- MoveDef "sub_small": speedModClass = 3, subMarine = true.
-- canSubmerge здесь НЕ используется: это флаг авиации (UnitDef.cpp: canfly && canSubmerge).
return {
	minisub = {
		name        = "minisub",
		humanname   = "Mini Submarine",
		description = "Малая подводная лодка с торпедным аппаратом.",

		objectname  = "sub.s3o",
		script      = "none.lua",

		health    = 800,
		metalcost = 260,
		energycost = 180,
		buildtime = 18,
		mass      = 1500,

		sightdistance = 300,
		sonardistance = 650,
		footprintx    = 2,
		footprintz    = 2,

		canmove       = true,
		speed         = 45,
		rspeed        = 15,
		maxacc        = 0.05,
		maxdec        = 0.04,
		turnrate      = 450,
		turninplace   = false,
		movementclass = "sub_small",

		canattack = true,
		firestate = 2,

		weapons = {
			{ name = "torpedo", maxangledif = 360, maindir = { 0, 0, 1 } },
		},

		collisionvolumetype    = "box",
		collisionvolumescales  = "14 16 38",
		collisionvolumeoffsets = "0 8 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "submarine",
		},
	},
}
