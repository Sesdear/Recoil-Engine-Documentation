-- WeaponDef пушки гоншипа (проект 09-air-unit).
return {
	gunship_cannon = {
		name           = "Gunship Cannon",
		weapontype     = "LaserCannon",
		turret         = true,

		range          = 320,
		reloadtime     = 0.9,
		weaponvelocity = 800,
		duration       = 0.04,

		damage         = { default = 22 },
		areaofeffect   = 0,

		tolerance      = 5000,
		targetmoveerror = 0.1,
		avoidfeature   = false,

		rgbcolor       = { 0.8, 0.45, 0.2 },
	},
}
