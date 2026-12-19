-- Synced-гаджет технологического дерева.
-- * Tech Lab получает пользовательскую команду исследования CMD_RESEARCH
--   (InsertUnitCmdDesc / EditUnitCmdDesc).
-- * Исследование требует 150 metal + 150 energy и 20 секунд наличия живой
--   лаборатории; прогресс публикуется в TeamRulesParams (tech_progress, tech_state).
-- * После завершения командирам добавляется build-команда tech_heavy через
--   InsertUnitCmdDesc с отрицательным id (-UnitDefNames.tech_heavy.id), что
--   автоматически добавляет опцию в CBuilderCAI::buildOptions.
-- * AllowCommand не даёт заказать tech_heavy до исследования.

function gadget:GetInfo()
	return {
		name = "Tech Tree",
		desc = "Исследование Tech Heavy в лаборатории и открытие buildOptions.",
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

local LOG_TAG = "[tech-tree]"
local CMD_RESEARCH = 34100
local RESEARCH_COST_METAL = 150
local RESEARCH_COST_ENERGY = 150
local RESEARCH_DURATION_FRAMES = 20 * 30 -- 600 кадров = 20 с при 30 fps
local PROGRESS_STEP_FRAMES = 15

local DEF_COMMANDER = UnitDefNames["tech_commander"] and UnitDefNames["tech_commander"].id
local DEF_LAB = UnitDefNames["tech_lab"] and UnitDefNames["tech_lab"].id
local DEF_TANK = UnitDefNames["tech_tank"] and UnitDefNames["tech_tank"].id
local DEF_HEAVY = UnitDefNames["tech_heavy"] and UnitDefNames["tech_heavy"].id

local ROLE_BY_DEF = {}
if DEF_COMMANDER then ROLE_BY_DEF[DEF_COMMANDER] = "commander" end
if DEF_LAB then ROLE_BY_DEF[DEF_LAB] = "lab" end
if DEF_TANK then ROLE_BY_DEF[DEF_TANK] = "tank" end
if DEF_HEAVY then ROLE_BY_DEF[DEF_HEAVY] = "heavy" end

local teamTech = {}
local lastPublishedState = {}

local function GetTeamTech(teamID)
	local st = teamTech[teamID]
	if not st then
		st = {
			unlocked = false,
			researching = false,
			progress = 0,
			state = 0, -- 0 locked, 1 researching, 2 unlocked, 3 paused (нет лаборатории)
			labs = 0,
			lastNotified = "",
		}
		teamTech[teamID] = st
	end
	return st
end

local function Snap(x, z)
	return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
end

local function SetStartingResources(teamID, metal, energy)
	Spring.SetTeamResource(teamID, "ms", metal)
	Spring.SetTeamResource(teamID, "m", 0)
	Spring.AddTeamResource(teamID, "m", metal)
	Spring.SetTeamResource(teamID, "es", energy)
	Spring.SetTeamResource(teamID, "e", 0)
	Spring.AddTeamResource(teamID, "e", energy)
end

local function CountTeamUnits(teamID)
	local labs, commanders = 0, 0
	local units = Spring.GetTeamUnits(teamID)
	if units then
		for _, unitID in ipairs(units) do
			local defID = Spring.GetUnitDefID(unitID)
			if defID == DEF_LAB and not Spring.GetUnitIsBeingBuilt(unitID) then
				labs = labs + 1
			elseif defID == DEF_COMMANDER and not Spring.GetUnitIsBeingBuilt(unitID) then
				commanders = commanders + 1
			end
		end
	end
	return labs, commanders
end

local function UpdateLabDescs(teamID)
	local st = GetTeamTech(teamID)
	local units = Spring.GetTeamUnits(teamID)
	if not units then
		return
	end
	for _, unitID in ipairs(units) do
		if Spring.GetUnitDefID(unitID) == DEF_LAB then
			local idx = Spring.FindUnitCmdDesc(unitID, CMD_RESEARCH)
			if idx then
				local disabled = st.unlocked or st.researching
				local tooltip
				if st.unlocked then
					tooltip = "Исследование завершено: Tech Heavy открыт."
				elseif st.researching then
					tooltip = string.format("Идёт исследование: %.0f%% (нужна живая лаборатория).",
						st.progress * 100)
				else
					tooltip = string.format(
						"Исследовать Tech Heavy: %d metal / %d energy, 20 с.",
						RESEARCH_COST_METAL, RESEARCH_COST_ENERGY)
				end
				Spring.EditUnitCmdDesc(unitID, idx, {
					disabled = disabled,
					tooltip = tooltip,
				})
			end
		end
	end
end

local function InsertHeavyBuildOption(unitID)
	if not DEF_HEAVY then
		return false
	end
	if Spring.FindUnitCmdDesc(unitID, -DEF_HEAVY) then
		return false
	end
	Spring.InsertUnitCmdDesc(unitID, {
		id = -DEF_HEAVY,
		type = CMDTYPE.ICON_BUILDING,
		name = "tech_heavy",
		action = "buildunit_tech_heavy",
		tooltip = "Tech Heavy — продвинутый юнит (открыт исследованием).",
		queueing = true,
		hidden = false,
		disabled = false,
	})
	return true
end

local function EnsureDescs(unitID, unitDefID, unitTeam)
	local st = GetTeamTech(unitTeam)
	if unitDefID == DEF_COMMANDER then
		if st.unlocked then
			InsertHeavyBuildOption(unitID)
		end
	elseif unitDefID == DEF_LAB then
		if not Spring.FindUnitCmdDesc(unitID, CMD_RESEARCH) then
			Spring.InsertUnitCmdDesc(unitID, {
				id = CMD_RESEARCH,
				type = CMDTYPE.ICON,
				name = "Research Tech Heavy",
				action = "cmd_research_heavy",
				tooltip = string.format(
					"Исследовать Tech Heavy: %d metal / %d energy, 20 с.",
					RESEARCH_COST_METAL, RESEARCH_COST_ENERGY),
				queueing = false,
				hidden = false,
				disabled = false,
			})
		end
		UpdateLabDescs(unitTeam)
	end
end

local function PublishTeam(teamID)
	local st = GetTeamTech(teamID)
	local labs, commanders = CountTeamUnits(teamID)
	st.labs = labs

	local params = {
		tech_unlocked = st.unlocked and 1 or 0,
		tech_researching = st.researching and 1 or 0,
		tech_progress = st.progress,
		tech_state = st.state,
		tech_labs = labs,
		tech_commanders = commanders,
		tech_cost_metal = RESEARCH_COST_METAL,
		tech_cost_energy = RESEARCH_COST_ENERGY,
	}
	for key, value in pairs(params) do
		Spring.SetTeamRulesParam(teamID, key, value, { public = true })
	end
end

local function UnlockHeavy(teamID)
	local st = GetTeamTech(teamID)
	if st.unlocked then
		return
	end
	st.unlocked = true
	st.researching = false
	st.progress = 1
	st.state = 2
	Spring.SetGameRulesParam("tech_last_unlock_team", teamID)
	Spring.Echo(LOG_TAG, "team", teamID, "unlocked Tech Heavy")

	local units = Spring.GetTeamUnits(teamID)
	if units then
		for _, unitID in ipairs(units) do
			local defID = Spring.GetUnitDefID(unitID)
			if defID == DEF_COMMANDER then
				if InsertHeavyBuildOption(unitID) then
					Spring.SetUnitRulesParam(unitID, "tech_heavy_unlocked", 1, { allied = true })
					Spring.Echo(LOG_TAG, "inserted heavy build option for commander", unitID)
				end
			end
		end
	end
	UpdateLabDescs(teamID)
	PublishTeam(teamID)
end

function gadget:Initialize()
	gadgetHandler:RegisterCMDID(CMD_RESEARCH)
	Spring.Echo(LOG_TAG, "gadget initialized; CMD_RESEARCH=", CMD_RESEARCH)
end

function gadget:GameStart()
	if #Spring.GetAllUnits() == 0 then
		local gaiaTeam = Spring.GetGaiaTeamID()
		for _, teamID in ipairs(Spring.GetTeamList()) do
			if teamID ~= gaiaTeam then
				local x, _, z = Spring.GetTeamStartPosition(teamID)
				if x and z then
					x, z = Snap(x, z)
					local y = Spring.GetGroundHeight(x, z)
					local uid = Spring.CreateUnit("tech_commander", x, y, z, "east", teamID)
					Spring.Echo(LOG_TAG, "spawned tech_commander", uid, "for team", teamID)
				end
				SetStartingResources(teamID, 1000, 1000)
				GetTeamTech(teamID)
				PublishTeam(teamID)
			end
		end
	end
	-- Для командиров, созданных движком/basecontent до нашего GameStart.
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= Spring.GetGaiaTeamID() then
			PublishTeam(teamID)
			local units = Spring.GetTeamUnits(teamID)
			if units then
				for _, unitID in ipairs(units) do
					EnsureDescs(unitID, Spring.GetUnitDefID(unitID), teamID)
				end
			end
		end
	end
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
	local role = ROLE_BY_DEF[unitDefID]
	if role then
		Spring.SetUnitRulesParam(unitID, "tech_role", role, { allied = true })
	end
	EnsureDescs(unitID, unitDefID, unitTeam)
end

function gadget:UnitFinished(unitID, unitDefID, unitTeam)
	EnsureDescs(unitID, unitDefID, unitTeam)
	PublishTeam(unitTeam)
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
	PublishTeam(unitTeam)
end

function gadget:UnitTaken(unitID, unitDefID, unitTeam, newTeam)
	PublishTeam(unitTeam)
	PublishTeam(newTeam)
end

function gadget:UnitGiven(unitID, unitDefID, unitTeam, oldTeam)
	PublishTeam(unitTeam)
	PublishTeam(oldTeam)
end

function gadget:AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua)
	if cmdID == CMD_RESEARCH then
		local st = GetTeamTech(unitTeam)
		if unitDefID ~= DEF_LAB then
			return false
		end
		if st.unlocked or st.researching then
			return false
		end
		local labs = select(1, CountTeamUnits(unitTeam))
		if labs < 1 then
			return false
		end
		local metal = Spring.GetTeamResources(unitTeam, "metal") or 0
		local energy = Spring.GetTeamResources(unitTeam, "energy") or 0
		if metal < RESEARCH_COST_METAL or energy < RESEARCH_COST_ENERGY then
			Spring.SetTeamRulesParam(unitTeam, "tech_denied_reason", "resources", { public = true })
			return false
		end
		Spring.SetTeamRulesParam(unitTeam, "tech_denied_reason", "", { public = true })
		return true
	elseif DEF_HEAVY and cmdID == -DEF_HEAVY then
		local st = GetTeamTech(unitTeam)
		if not st.unlocked then
			Spring.SetTeamRulesParam(unitTeam, "tech_denied_reason", "locked", { public = true })
			Spring.Echo(LOG_TAG, "order denied: tech_heavy is locked")
			return false
		end
		return true
	end
	return true
end

function gadget:UnitCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
	if cmdID == CMD_RESEARCH then
		Spring.SetUnitRulesParam(unitID, "tech_last_order", "research", { allied = true })
		Spring.Echo(LOG_TAG, "UnitCommand research on lab", unitID)
	elseif DEF_HEAVY and cmdID == -DEF_HEAVY then
		Spring.SetUnitRulesParam(unitID, "tech_last_order", "build_heavy", { allied = true })
		Spring.Echo(LOG_TAG, "UnitCommand build tech_heavy on", unitID)
	end
end

function gadget:CommandFallback(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
	if cmdID ~= CMD_RESEARCH then
		return false, true
	end
	if unitDefID ~= DEF_LAB then
		return true, true
	end
	local st = GetTeamTech(unitTeam)
	if st.unlocked or st.researching then
		return true, true
	end
	if not Spring.UseTeamResource(unitTeam, "metal", RESEARCH_COST_METAL) then
		return true, true
	end
	if not Spring.UseTeamResource(unitTeam, "energy", RESEARCH_COST_ENERGY) then
		Spring.AddTeamResource(unitTeam, "metal", RESEARCH_COST_METAL)
		return true, true
	end

	st.researching = true
	st.progress = 0
	st.state = 1
	Spring.Echo(LOG_TAG, "team", unitTeam, "started research at lab", unitID)
	UpdateLabDescs(unitTeam)
	PublishTeam(unitTeam)
	return true, true
end

function gadget:GameFrame(frame)
	if frame % PROGRESS_STEP_FRAMES ~= 0 then
		return
	end

	for teamID, st in pairs(teamTech) do
		local labs = CountTeamUnits(teamID)
		local changed = false

		if st.researching and not st.unlocked then
			if labs > 0 then
				st.progress = st.progress + PROGRESS_STEP_FRAMES / RESEARCH_DURATION_FRAMES
				st.state = 1
				if st.progress >= 1 then
					UnlockHeavy(teamID)
					changed = true
				end
			else
				st.state = 3
				if st.lastNotified ~= "paused" then
					st.lastNotified = "paused"
					Spring.Echo(LOG_TAG, "team", teamID, "research paused: no Tech Lab")
				end
			end
		elseif st.unlocked then
			st.state = 2
		else
			st.state = 0
		end

		if changed or lastPublishedState[teamID] ~= st.state or frame % 150 == 0 then
			lastPublishedState[teamID] = st.state
			PublishTeam(teamID)
			UpdateLabDescs(teamID)
		end
	end
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
