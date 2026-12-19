-- MoveDef проекта 06-tank-rotating-turret.
-- gamedata/defs.lua читает gamedata/movedefs.lua и ожидает массив таблиц.
-- Ключи читаются MoveDefHandler.cpp (без учёта регистра).
-- speedModClass: 0 = Tank, 1 = KBot, 2 = Hover, 3 = Ship.
return {
	{
		name          = "tank_small",
		footprintx    = 2,
		footprintz    = 2,
		maxslope      = 25,
		maxwaterdepth = 8,
		speedmodclass = 0,
		crushstrength = 20,
	},
}
