local unitDefs = {
	g17_scout = {
		name = "Gadget Scout",
		description = "Мобильный разведчик для наблюдения UnitCreated/UnitDestroyed.",
		objectname = "g17_scout.s3o",
		script = "none.lua",
		health = 260,
		metalcost = 60,
		energycost = 40,
		buildtime = 80,
		canmove = true,
		speed = 110,
		turnrate = 900,
		footprintx = 2,
		footprintz = 2,
		movementclass = "ground_small",
		canattack = false,
		canguard = true,
		canpatrol = true,
		sightdistance = 600,
		collisionvolumescales = "26 18 32",
		collisionvolumetype = "box",
		explodeas = "noweapon",
		selfdestructas = "noweapon",
	},
}

return unitDefs
