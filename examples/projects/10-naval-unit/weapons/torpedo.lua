-- WeaponDef торпеды подлодки (проект 10-naval-unit).
-- TorpedoLauncher автоматически получает waterweapon = true (WeaponDef.cpp).
return {
	torpedo = {
		name           = "Mini Torpedo",
		weapontype     = "TorpedoLauncher",
		turret         = true,

		range          = 380,
		reloadtime     = 8.0,
		weaponvelocity = 90,
		startvelocity  = 8,
		weaponacceleration = 2,
		turnrate       = 5000,
		tracks         = true,
		flighttime     = 25,

		burst          = 2,
		burstrate      = 0.5,

		damage         = { default = 220 },
		areaofeffect   = 12,

		submissile     = false,
		waterweapon    = true,
		firesubmersed  = true,

		rgbcolor       = { 0.4, 0.9, 1.0 },
	},
}
