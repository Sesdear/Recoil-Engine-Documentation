-- Мишень для демонстрации стрельбы проекта 05-first-weapon-unit.
return {
	target_dummy = {
		name        = "target_dummy",
		humanname   = "Target Dummy",
		description = "Неподвижная мишень без оружия.",

		objectname  = "target_dummy.s3o",
		script      = "none.lua",

		health      = 450,
		metalcost   = 10,
		energycost  = 0,
		buildtime   = 2,
		mass        = 80,

		sightdistance = 100,
		footprintx    = 1,
		footprintz    = 1,

		canmove     = false,
		canattack   = false,
		canguard    = false,
		canpatrol   = false,
		canrepeat   = false,
		reclaimable = false,
		repairable  = false,
		capturable  = false,

		collisionvolumetype    = "box",
		collisionvolumescales  = "20 32 20",
		collisionvolumeoffsets = "0 16 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",
	},
}
