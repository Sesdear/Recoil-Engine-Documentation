-- UnitDef проекта 05-first-weapon-unit: статичная турель с оружием.
-- Оружие описано в weapons/pulse_cannon.lua и подключено через weapons.
return {
	gun_turret = {
		name        = "gun_turret",
		humanname   = "Pulse Gun Turret",
		description = "Статичная турель с импульсной лазерной пушкой.",

		objectname  = "gun_turret.s3o",
		script      = "none.lua",

		health      = 500,
		metalcost   = 90,
		energycost  = 40,
		buildtime   = 10,
		mass        = 90,

		sightdistance = 520,
		footprintx    = 2,
		footprintz    = 2,

		canmove   = false,
		canattack = true,
		firestate = 2, -- FIREATWILL (см. CMD.FIRE_STATE)

		weapons = {
			{ name = "pulse_cannon" },
		},

		collisionvolumetype    = "box",
		collisionvolumescales  = "26 22 28",
		collisionvolumeoffsets = "0 11 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "weapon_turret",
		},
	},
}
