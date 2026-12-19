-- WeaponDef пушки танка (проект 06-tank-rotating-turret).
return {
	tank_cannon = {
		name            = "Tank Cannon",
		weapontype      = "Cannon",
		turret          = true,

		range           = 380,
		reloadtime      = 1.8,
		weaponvelocity  = 420,

		damage          = { default = 70 },
		areaofeffect    = 16,
		edgeeffectiveness = 0.4,

		accuracy        = 80,
		sprayangle      = 60,
		targetmoveerror = 0.1,
		avoidfeature    = false,
		avoidground    = false,

		rgbcolor        = { 0.9, 0.6, 0.25 },
	},
}
