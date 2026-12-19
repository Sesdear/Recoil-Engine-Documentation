-- Заглушка NOWEAPON: на неё ссылаются explodeas/selfdestructas юнитов,
-- чтобы UnitDef.cpp не писал ошибку "Couldn't find WeaponDef NOWEAPON".
-- Файл загружается basecontent gamedata/weapondefs.lua из weapons/*.lua.
return {
	noweapon = {
		name           = "No Weapon",
		weapontype     = "Cannon",
		range          = 1,
		reloadtime     = 1.0,
		weaponvelocity = 100,
		damage         = { default = 0 },
		size           = 1,
		rgbcolor       = { 0.2, 0.2, 0.2 },
	},
}
