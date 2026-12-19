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

	hud_cannon = {
		weapontype = "LaserCannon",
		name = "HUD Tank Cannon",
		range = 300,
		reloadtime = 1.1,
		weaponvelocity = 820,
		duration = 0.03,
		damage = { default = 35 },
		areaofeffect = 0,
		turret = true,
		tolerance = 5000,
		targetmoveerror = 0.1,
		avoidfeature = false,
		rgbcolor = [[0.3 0.9 0.8]],
	},
}
