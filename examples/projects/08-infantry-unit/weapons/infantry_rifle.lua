-- WeaponDef винтовки пехоты (проект 08-infantry-unit).
-- Rifle — hitscan-оружие; turret = false, поэтому движок разворачивает
-- корпус юнита в сторону цели, а скрипт отвечает за анимацию.
return {
	infantry_rifle = {
		name           = "Infantry Rifle",
		weapontype     = "Rifle",

		range          = 260,
		reloadtime     = 0.8,
		weaponvelocity = 600,

		damage         = { default = 18 },
		areaofeffect   = 0,

		turret         = false,
		tolerance      = 5000,
		avoidfeature   = false,

		rgbcolor       = { 1.0, 0.9, 0.4 },
	},
}
