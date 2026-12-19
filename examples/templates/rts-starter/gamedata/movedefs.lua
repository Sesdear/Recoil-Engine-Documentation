-- MoveDef-таблица для шаблона RTS Starter.
-- Загружается через gamedata/defs.lua -> LoadDefs('moveDefs').
-- Формат: массив таблиц; ключи читаются без учёта регистра
-- (rts/Sim/MoveTypes/MoveDefHandler.cpp, MoveDef::MoveDef).
return {
	{
		name          = "ground_small",
		footprintx    = 2,
		footprintz    = 2,
		maxslope      = 30,
		maxwaterdepth = 12,
		speedmodclass = 0, -- 0 = Tank (MoveDef::Tank; см. MoveDefHandler.cpp)
		crushstrength = 0,
	},
	{
		name          = "ground_large",
		footprintx    = 4,
		footprintz    = 4,
		maxslope      = 20,
		maxwaterdepth = 8,
		speedmodclass = 0,
		crushstrength = 20,
	},
}
