-- WeaponDef проекта 05-first-weapon-unit.
-- Загружается basecontent gamedata/weapondefs.lua из weapons/*.lua.
-- Ключи читаются без учёта регистра (LuaParser.SetLowerKeys); значения
-- weapontype регистрозависимы (WeaponLoader.cpp).
return {
	pulse_cannon = {
		name           = "Pulse Cannon",
		weapontype     = "LaserCannon",

		range          = 360,
		reloadtime     = 1.0,
		weaponvelocity = 700,
		duration       = 0.04,

		damage         = { default = 30 },
		areaofeffect   = 0,

		turret         = true,
		tolerance      = 5000,
		targetmoveerror = 0.1,
		avoidfeature   = false,

		rgbcolor       = { 0.35, 0.75, 1.0 },
	},
}
