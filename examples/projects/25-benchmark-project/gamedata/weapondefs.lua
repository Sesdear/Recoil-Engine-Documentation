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

	bench_laser = {
		weapontype = "LaserCannon",
		name = "Benchmark Laser",
		range = 320,
		reloadtime = 1.2,
		weaponvelocity = 850,
		duration = 0.03,
		damage = { default = 20 },
		areaofeffect = 0,
		turret = true,
		tolerance = 5000,
		targetmoveerror = 0.1,
		avoidfeature = false,
		rgbcolor = [[1.0 0.35 0.25]],
	},
}
