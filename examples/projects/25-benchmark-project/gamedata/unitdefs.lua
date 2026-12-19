-- Тестовый юнит нагрузочного стенда. Бенчмарк-гаджет создаёт его сам через
-- Spring.CreateUnit, поэтому sidedata/startUnit для него не используется.
local unitDefs = {
	bench_unit = {
		name = "Benchmark Unit",
		description = "Мобильный юнит с лёгким лазером для нагрузочного теста.",
		objectname = "bench_unit.s3o",
		script = "none.lua",
		health = 500,
		metalcost = 50,
		energycost = 50,
		buildtime = 60,
		canmove = true,
		speed = 90,
		turnrate = 850,
		footprintx = 2,
		footprintz = 2,
		movementclass = "ground_small",
		canattack = true,
		canguard = true,
		canpatrol = true,
		weapons = { { name = "bench_laser" } },
		sightdistance = 420,
		collisionvolumescales = "26 18 32",
		collisionvolumetype = "box",
		explodeas = "noweapon",
		selfdestructas = "noweapon",
	},
}

return unitDefs
