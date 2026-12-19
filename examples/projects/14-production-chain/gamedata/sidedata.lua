-- Сторона читается SideParser (rts/Sim/Misc/SideParser.cpp) из
-- gamedata/sidedata.lua (не sides.lua). startUnit используется
-- base-content гаджетом game_spawn.lua и нашим гаджетом как fallback.
return {
	{
		name = "Chain",
		startUnit = "pc_commander",
	},
}
