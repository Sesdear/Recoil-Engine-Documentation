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

	det_laser = {
		weapontype = "LaserCannon",
		name = "Detection Demo Laser",
		range = 310,
		reloadtime = 1.1,
		weaponvelocity = 820,
		duration = 0.03,
		damage = { default = 42 },
		areaofeffect = 0,
		turret = true,
		tolerance = 5000,
		targetmoveerror = 0.1,
		avoidfeature = false,
		rgbcolor = [[0.4 0.95 0.8]],
	},
}
