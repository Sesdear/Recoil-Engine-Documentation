-- WeaponDef корабельной пушки (проект 10-naval-unit).
return {
	boat_cannon = {
		name           = "Boat Cannon",
		weapontype     = "Cannon",
		turret         = true,

		range          = 420,
		reloadtime     = 2.0,
		weaponvelocity = 400,

		damage         = { default = 80 },
		areaofeffect   = 16,
		edgeeffectiveness = 0.4,

		avoidfeature   = false,
		avoidground   = false,
		rgbcolor       = { 0.9, 0.7, 0.3 },
	},
}
