-- WeaponDef-таблица шаблона RTS Starter.
-- Загружается через gamedata/defs.lua -> LoadDefs('weaponDefs').
-- Теги читаются через DefinitionTag (rts/Sim/Weapons/WeaponDef.cpp);
-- регистр ключей не важен, значения weaponType — регистрозависимы.
local weaponDefs = {
	-- Заглушка, на которую ссылаются unit defs через explodeas/selfdestructas.
	-- Нужна, чтобы движок не писал ошибку о missing NOWEAPON.
	noweapon = {
		weapontype = "Cannon",
		name       = "No Weapon",
		range      = 1,
		reloadtime = 1.0,
		damage     = { default = 0 },
		weaponvelocity = 100,
		size       = 1,
		rgbcolor   = [[0.2 0.2 0.2]],
	},

	aurora_cannon = {
		weapontype     = "LaserCannon",
		name           = "Aurora Pulse Cannon",
		range          = 320,
		reloadtime     = 0.9,
		weaponvelocity = 900,
		duration       = 0.03,
		damage         = { default = 35 },
		areaofeffect   = 0,
		turret         = true,
		tolerance      = 5000,
		targetmoveerror = 0.1,
		avoidfeature   = false,
		rgbcolor       = [[0.35 0.75 1.0]],
	},

	ember_cannon = {
		weapontype     = "LaserCannon",
		name           = "Ember Plasma Cannon",
		range          = 300,
		reloadtime     = 1.1,
		weaponvelocity = 800,
		duration       = 0.03,
		damage         = { default = 45 },
		areaofeffect   = 0,
		turret         = true,
		tolerance      = 5000,
		targetmoveerror = 0.1,
		avoidfeature   = false,
		rgbcolor       = [[1.0 0.45 0.2]],
	},
}

return weaponDefs
