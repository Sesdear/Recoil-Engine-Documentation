-- MoveDef проекта 11-factory.
return {
	{
		name          = "factory_bot",
		footprintx    = 1,
		footprintz    = 1,
		maxslope      = 40,
		maxwaterdepth = 8,
		speedmodclass = 1, -- KBot
		crushstrength = 0,
	},
	{
		name          = "factory_tank_move",
		footprintx    = 2,
		footprintz    = 2,
		maxslope      = 25,
		maxwaterdepth = 8,
		speedmodclass = 0, -- Tank
		crushstrength = 20,
	},
}
