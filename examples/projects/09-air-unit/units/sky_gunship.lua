-- UnitDef воздушного юнита (проект 09-air-unit).
-- canFly = true, hoverAttack = true => IsAirUnit() и IsHoveringAirUnit()
-- (MoveTypeFactory создаёт CHoverAirMoveType; MoveDef не требуется).
return {
	sky_gunship = {
		name        = "sky_gunship",
		humanname   = "Sky Gunship",
		description = "Вертолёт-гоншип с вращающимся ротором и пушкой.",

		objectname  = "gunship.s3o",
		script      = "gunship.lua",

		health    = 600,
		metalcost = 220,
		energycost = 120,
		buildtime = 14,
		mass      = 300,

		sightdistance = 480,
		footprintx    = 2,
		footprintz    = 2,

		canmove       = true,
		speed         = 120,
		maxacc        = 0.35,
		maxdec        = 0.35,
		turnrate      = 2000,

		-- Воздушные поля UnitDef (см. UnitDef.cpp):
		canfly          = true,
		hoverattack     = true, -- CHoverAirMoveType + CMobileCAI (висение, стрельба в движении)
		airstrafe       = true,
		bankingallowed  = true,
		cruisealtitude  = 110,
		airhoverfactor  = -1, -- dlHoverFactor < 0: посадка разрешена

		canattack = true,
		firestate = 2,

		weapons = {
			{ name = "gunship_cannon", maxangledif = 360, maindir = { 0, 0, 1 } },
		},

		collisionvolumetype    = "box",
		collisionvolumescales  = "30 16 38",
		collisionvolumeoffsets = "0 8 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "gunship",
		},
	},
}
