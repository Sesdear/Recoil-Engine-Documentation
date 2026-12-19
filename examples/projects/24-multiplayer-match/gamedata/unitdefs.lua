local unitDefs = {
	mp_probe = {
		name = "MP Probe",
		description = "Мобильный тестовый юнит для проверки синхронизации; двигается по детерминированным приказам.",
		objectname = "mp_probe.s3o",
		script = "none.lua",
		health = 300,
		metalcost = 50,
		energycost = 50,
		buildtime = 60,
		canmove = true,
		speed = 90,
		turnrate = 850,
		footprintx = 2,
		footprintz = 2,
		movementclass = "ground_small",
		canattack = false,
		canguard = true,
		canpatrol = true,
		sightdistance = 380,
		collisionvolumescales = "26 18 32",
		collisionvolumetype = "box",
		explodeas = "noweapon",
		selfdestructas = "noweapon",
	},
}

return unitDefs
