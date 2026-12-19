return {
	noweapon = {
		weapontype = "Cannon",
		name = "No Weapon",
		range = 1,
		reloadtime = 1.0,
		damage = { default = 0 },
		weaponvelocity = 100,
		size = 1,
		rgbcolor = [[0.2 0.2 0.2]],
	},

	cmd_laser = {
		weapontype = "LaserCannon",
		name = "Warden Laser",
		range = 320,
		reloadtime = 1.05,
		weaponvelocity = 850,
		duration = 0.03,
		damage = { default = 48 },
		areaofeffect = 0,
		turret = true,
		tolerance = 5000,
		targetmoveerror = 0.1,
		avoidfeature = false,
		rgbcolor = [[1.0 0.65 0.3]],
	},
}
