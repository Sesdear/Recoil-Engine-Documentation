function gadget:GetInfo()
	return {
		name = "Widget Demo Gameplay",
		desc = "Спавнит строителя и два танка для демонстрации виджета.",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 0,
		enabled = true,
	}
end

if not gadgetHandler:IsSyncedCode() then
	return false
end

local LOG_TAG = "[widget-overlay]"

local function Snap(x, z)
	return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
end

function gadget:GameStart()
	if #Spring.GetAllUnits() > 0 then
		return
	end

	local gaiaTeam = Spring.GetGaiaTeamID()
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaiaTeam then
			local x, _, z = Spring.GetTeamStartPosition(teamID)
			if x and z then
				x, z = Snap(x, z)
				local y = Spring.GetGroundHeight(x, z)
				Spring.CreateUnit("wd_builder", x, y, z, "east", teamID)
				Spring.CreateUnit("wd_tank", x + 96, y, z, "east", teamID)
				Spring.CreateUnit("wd_tank", x - 96, y, z + 64, "east", teamID)
			end
			Spring.SetTeamResource(teamID, "ms", 900)
			Spring.SetTeamResource(teamID, "m", 0)
			Spring.AddTeamResource(teamID, "m", 900)
			Spring.SetTeamResource(teamID, "es", 900)
			Spring.SetTeamResource(teamID, "e", 0)
			Spring.AddTeamResource(teamID, "e", 900)
		end
	end
	Spring.Echo(LOG_TAG, "spawned demo units:", #Spring.GetAllUnits())
end
