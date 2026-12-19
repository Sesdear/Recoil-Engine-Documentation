-- Synced-гаджет проекта 13-custom-economy.
-- Реализует дополнительный ресурс Research Points (RP) исключительно в Lua:
--   * хранит rp / rp_rate / research_level в TeamRulesParam (losAccess public);
--   * хранит rp_cost / rp_base_rate в GameRulesParam;
--   * каждый 30-й кадр (1 с симуляции) начисляет RP команде;
--   * чат-команда /research тратит RP_COST_PER_LEVEL и повышает research_level.
-- Нативные ресурсы движка — только metal и energy (SResourcePack).

function gadget:GetInfo()
	return {
		name    = "Custom Economy (Research Points)",
		desc    = "Дополнительный ресурс RP через RulesParams и команда /research.",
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

local LOG_TAG = "[13-custom-economy]"
local RP_COST_PER_LEVEL = 100
local RP_BASE_RATE = 2            -- RP/с базово
local ENERGY_INCOME_DIVISOR = 100 -- +1 RP/с за каждые 100 энергии дохода/с
local PUBLIC = { public = true }

local function FindTeamOfPlayer(playerID)
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= Spring.GetGaiaTeamID() then
			local players = Spring.GetPlayerList(teamID, true)
			if players then
				for i = 1, #players do
					if players[i] == playerID then
						return teamID
					end
				end
			end
		end
	end
	return nil
end

local function InitTeam(teamID)
	Spring.SetTeamRulesParam(teamID, "rp", 0, PUBLIC)
	Spring.SetTeamRulesParam(teamID, "rp_rate", RP_BASE_RATE, PUBLIC)
	Spring.SetTeamRulesParam(teamID, "research_level", 0, PUBLIC)
end

local function OnResearchCommand(cmd, line, words, playerID)
	local teamID = FindTeamOfPlayer(playerID)
	if not teamID then
		Spring.SendMessageToPlayer(playerID, "Не найдена ваша команда")
		return true
	end

	local rp = Spring.GetTeamRulesParam(teamID, "rp") or 0
	local level = Spring.GetTeamRulesParam(teamID, "research_level") or 0

	if rp < RP_COST_PER_LEVEL then
		Spring.SendMessageToPlayer(playerID, string.format(
			"Недостаточно RP: %.0f / %d", rp, RP_COST_PER_LEVEL))
		return true
	end

	rp = rp - RP_COST_PER_LEVEL
	level = level + 1
	Spring.SetTeamRulesParam(teamID, "rp", rp, PUBLIC)
	Spring.SetTeamRulesParam(teamID, "research_level", level, PUBLIC)

	local msg = string.format("Team %d: research_level=%d, осталось RP=%.0f", teamID, level, rp)
	Spring.Echo(LOG_TAG, msg)
	Spring.SendMessageToPlayer(playerID, msg)
	return true
end

local HELP = string.format(" — потратить %d RP и повысить research_level", RP_COST_PER_LEVEL)

function gadget:Initialize()
	gadgetHandler:AddChatAction("research", OnResearchCommand, HELP)
	Script.AddActionFallback("research ", HELP)
	Spring.Echo(LOG_TAG, "gadget initialized; chat action: /research")
end

function gadget:GameStart()
	Spring.SetGameRulesParam("rp_cost", RP_COST_PER_LEVEL, PUBLIC)
	Spring.SetGameRulesParam("rp_base_rate", RP_BASE_RATE, PUBLIC)

	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= Spring.GetGaiaTeamID() then
			InitTeam(teamID)
		end
	end
	Spring.Echo(string.format("%s rules params initialized: rp_cost=%d rp_base_rate=%d",
		LOG_TAG, RP_COST_PER_LEVEL, RP_BASE_RATE))
end

function gadget:GameFrame(frame)
	if frame % 30 ~= 0 then
		return -- раз в секунду симуляции (30 кадров/с)
	end

	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= Spring.GetGaiaTeamID() then
			local rp = Spring.GetTeamRulesParam(teamID, "rp") or 0
			local energyIncome = select(4, Spring.GetTeamResources(teamID, "energy")) or 0
			local bonus = math.floor(math.max(0, energyIncome) / ENERGY_INCOME_DIVISOR)
			local rate = RP_BASE_RATE + bonus

			Spring.SetTeamRulesParam(teamID, "rp", rp + rate, PUBLIC)
			Spring.SetTeamRulesParam(teamID, "rp_rate", rate, PUBLIC)
		end
	end
end

function gadget:Shutdown()
	gadgetHandler:RemoveChatAction("research")
	Script.RemoveActionFallback("research ")
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
