-- MoveDef проекта 10-naval-unit.
-- ShipSpeedMod (ShipMoveMath.cpp): клетка проходима, если -height >= depth,
-- где depth = minWaterDepth. Поэтому minWaterDepth = 0 — любая вода,
-- а minWaterDepth = 8 — только вода глубиной не менее 8 элмо.
-- waterline читается как integer (MoveDefHandler.cpp).
return {
	{
		name          = "ship_small",
		footprintx    = 2,
		footprintz    = 2,
		speedmodclass = 3,   -- Ship
		minwaterdepth = 0,
		waterline     = 0,
		submarine     = false,
		crushstrength = 0,
	},
	{
		name          = "sub_small",
		footprintx    = 2,
		footprintz    = 2,
		speedmodclass = 3,   -- Ship
		minwaterdepth = 8,
		waterline     = 14,
		submarine     = true,
		crushstrength = 0,
	},
}
