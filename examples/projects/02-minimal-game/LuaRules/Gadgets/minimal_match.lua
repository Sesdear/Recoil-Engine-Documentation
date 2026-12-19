-- Synced-гаджет проекта 02-minimal-game.
-- Реализует простую логику матча без юнитов:
--   * в GameStart выдаёт командам стартовые ресурсы и публикует правила матча;
--   * в GameFrame отсчитывает MATCH_SECONDS и по истечении объявляет победителя
--     (команду с максимальной суммой metal+energy; при равенстве — ничью);
--   * завершает матч через Spring.GameOver(winningAllyTeamIDs).

function gadget:GetInfo()
	return {
		name    = "Minimal Match",
		desc    = "Старт матча, таймер 60 секунд и объявление победителя/ничьей.",
		author  = "Recoil Engine Documentation",
		date    = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer   = 0,
		enabled = true,
	}
end

if not gadgetHandler:IsSyncedCode() then
	return false
end

local LOG_TAG = "[02-minimal-game]"
local MATCH_SECONDS = 60
local START_METAL = 500
local START_ENERGY = 500

local matchEnded = false
local lastSecondLogged = -1
local PUBLIC = { public = true }

local function IsGaia(teamID)
	return teamID == Spring.GetGaiaTeamID()
end

local function GiveStartingResources(teamID)
	Spring.SetTeamResource(teamID, "metal", START_METAL)
	Spring.SetTeamResource(teamID, "energy", START_ENERGY)
end

local function TeamScore(teamID)
	local metal = Spring.GetTeamResources(teamID, "metal") or 0
	local energy = Spring.GetTeamResources(teamID, "energy") or 0
	return metal + energy
end

local function FinishMatch()
	if matchEnded then
		return
	end
	matchEnded = true

	local bestScore = -1
	local bestTeam = nil
	local winners = {}
	local seenAllyTeams = {}

	for _, teamID in ipairs(Spring.GetTeamList()) do
		if not IsGaia(teamID) then
			local score = TeamScore(teamID)
			local allyTeamID = Spring.GetTeamAllyTeamID(teamID)

			if score > bestScore then
				bestScore = score
				bestTeam = teamID
				winners = {}
				seenAllyTeams = {}
			end

			if score == bestScore and allyTeamID ~= nil and not seenAllyTeams[allyTeamID] then
				seenAllyTeams[allyTeamID] = true
				winners[#winners + 1] = allyTeamID
			end
		end
	end

	local isDraw = (#winners ~= 1)
	local resultText
	if isDraw then
		resultText = "draw"
	else
		resultText = string.format("team %d wins", bestTeam or -1)
	end

	Spring.SetGameRulesParam("match_phase", "finished", PUBLIC)
	Spring.SetGameRulesParam("match_result", resultText, PUBLIC)
	Spring.Echo(string.format("%s match finished at %.1fs: %s (score=%.0f, allyTeams=%d)",
		LOG_TAG, Spring.GetGameSeconds() or 0, resultText, bestScore, #winners))

	Spring.GameOver(winners)
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "minimal match gadget initialized")
end

function gadget:GameStart()
	matchEnded = false
	lastSecondLogged = -1

	Spring.SetGameRulesParam("match_time_limit", MATCH_SECONDS, PUBLIC)
	Spring.SetGameRulesParam("match_phase", "running", PUBLIC)
	Spring.SetGameRulesParam("match_result", "", PUBLIC)

	local teamCount = 0
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if not IsGaia(teamID) then
			teamCount = teamCount + 1
			GiveStartingResources(teamID)
		end
	end

	Spring.Echo(string.format("%s match started: %d team(s), limit=%ds, start metal=%d energy=%d",
		LOG_TAG, teamCount, MATCH_SECONDS, START_METAL, START_ENERGY))
end

function gadget:GameFrame(frame)
	if matchEnded then
		return
	end

	local elapsed = Spring.GetGameSeconds() or 0
	local remaining = math.max(0, MATCH_SECONDS - math.floor(elapsed))

	if remaining ~= lastSecondLogged and remaining % 10 == 0 then
		lastSecondLogged = remaining
		Spring.Echo(string.format("%s countdown: %ds", LOG_TAG, remaining))
	end

	if elapsed >= MATCH_SECONDS then
		FinishMatch()
	end
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "minimal match gadget shutdown")
end
