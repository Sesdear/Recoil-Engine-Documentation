-- Простой synced-гаджет демо-игры для проекта 15: спавнит командира и
-- выдаёт стартовые ресурсы, чтобы HUD было что показывать.

function gadget:GetInfo()
	return {
		name = "Rml HUD Demo Gameplay",
		desc = "Стартовый командир и ресурсы для демонстрации HUD.",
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

local LOG_TAG = "[rml-hud]"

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
				Spring.CreateUnit("hud_commander", x, y, z, "east", teamID)
			end
			Spring.SetTeamResource(teamID, "ms", 1000)
			Spring.SetTeamResource(teamID, "m", 0)
			Spring.AddTeamResource(teamID, "m", 1000)
			Spring.SetTeamResource(teamID, "es", 1000)
			Spring.SetTeamResource(teamID, "e", 0)
			Spring.AddTeamResource(teamID, "e", 1000)
		end
	end
	Spring.Echo(LOG_TAG, "gameplay gadget started, units:", #Spring.GetAllUnits())
end
