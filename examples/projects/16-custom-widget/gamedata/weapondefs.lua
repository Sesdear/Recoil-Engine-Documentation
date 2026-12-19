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

	wd_gun = {
		weapontype = "LaserCannon",
		name = "Widget Demo Gun",
		range = 300,
		reloadtime = 1.0,
		weaponvelocity = 820,
		duration = 0.03,
		damage = { default = 30 },
		areaofeffect = 0,
		turret = true,
		tolerance = 5000,
		targetmoveerror = 0.1,
		avoidfeature = false,
		rgbcolor = [[0.65 0.55 1.0]],
	},
}
