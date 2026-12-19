-- UnitDef анимированного объекта (проект 07-animated-unit).
-- Модель animated_beacon.s3o содержит pieces base/rotor/arm/tip.
-- Анимацию выполняет scripts/animated_beacon.lua (Lua Unit Script framework).
return {
	animated_beacon = {
		name        = "animated_beacon",
		humanname   = "Animated Beacon",
		description = "Статичный маяк с вращающимся ротором и качающейся стрелой.",

		objectname  = "animated_beacon.s3o",
		script      = "animated_beacon.lua",

		health    = 600,
		metalcost = 80,
		energycost = 20,
		buildtime = 10,
		mass      = 150,

		sightdistance = 300,
		footprintx    = 2,
		footprintz    = 2,

		canmove     = false,
		canattack   = false,
		canguard    = false,
		canpatrol   = false,
		canrepeat   = false,
		reclaimable = false,
		repairable  = false,
		capturable  = false,

		collisionvolumetype    = "box",
		collisionvolumescales  = "28 16 28",
		collisionvolumeoffsets = "0 8 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "animation_demo",
		},
	},
}
