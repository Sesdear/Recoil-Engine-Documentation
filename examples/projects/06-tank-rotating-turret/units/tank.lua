-- UnitDef танка проекта 06-tank-rotating-turret.
-- Движение: MoveDef "tank_small" (gamedata/movedefs.lua, speedModClass = 0 Tank).
-- Скрипт: scripts/tank.lua загружается гаджетом-обёрткой unit_script.lua.
return {
	tank = {
		name        = "tank",
		humanname   = "Tutorial Tank",
		description = "Танк с вращающейся башней (Lua Unit Script) и пушкой Cannon.",

		objectname  = "tank.s3o",
		script      = "tank.lua",

		health    = 900,
		metalcost = 180,
		energycost = 120,
		buildtime = 18,
		mass      = 900,

		sightdistance = 420,
		footprintx    = 2,
		footprintz    = 2,

		canmove     = true,
		speed       = 85,
		rspeed      = 35,
		maxacc      = 0.2,
		maxdec      = 0.25,
		turnrate    = 900,
		turninplace = true,
		movementclass = "tank_small",

		canattack = true,
		firestate = 2,

		weapons = {
			{ name = "tank_cannon", maxangledif = 360, maindir = { 0, 0, 1 } },
		},

		collisionvolumetype    = "box",
		collisionvolumescales  = "34 18 40",
		collisionvolumeoffsets = "0 9 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "tank",
		},
	},
}
