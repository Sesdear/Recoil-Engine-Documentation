-- Synced-гаджет проекта 12-resource-extractor.
-- Спавнит solar/tidal/wind_turbine у старта и mex на металл-карте,
-- логирует добычу/выработку и ресурсы команд.

function gadget:GetInfo()
	return {
		name    = "Economy Demo",
		desc    = "Спавнит генераторы и металлоэкстрактор, логирует экономику.",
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

local LOG_TAG = "[12-resource-extractor]"
local mexID = nil
local firstTeam = nil

local function SnapToGrid(x, z)
	return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
end

local function SpawnBuilding(unitName, x, z, teamID, offsetX)
	local sx, sz = SnapToGrid(x + (offsetX or 0), z)
	local y = Spring.GetGroundHeight(sx, sz)
	local id = Spring.CreateUnit(unitName, sx, y, sz, 0, teamID, false, true)
	if id then
		Spring.Echo(string.format("%s spawned %s unitID=%d team=%d pos=(%.0f,%.0f,%.0f)",
			LOG_TAG, unitName, id, teamID, sx, y, sz))
	else
		Spring.Echo(LOG_TAG, "failed to spawn", unitName, "team", teamID)
	end
	return id
end

-- Поиск клетки металл-карты с максимальным количеством металла.
-- Координаты metal map дискретные (Game.metalMapSquareSize элмо на клетку).
local function FindMetalSpot()
	local mx, mz = Spring.GetMetalMapSize()
	if not mx or not mz or mx <= 0 or mz <= 0 then
		return nil
	end
	local cell = Game.metalMapSquareSize or 16
	local step = 8
	local bestX, bestZ, bestAmount = nil, nil, 0

	local z = step
	while z < mz - step do
		local x = step
		while x < mx - step do
			local amount = Spring.GetMetalAmount(x, z) or 0
			if amount > bestAmount then
				bestAmount = amount
				bestX, bestZ = x, z
			end
			x = x + step
		end
		z = z + step
	end

	if not bestX or bestAmount <= 0 then
		return nil, nil, 0
	end

	-- Уточняем пик в окрестности найденной клетки.
	local bx, bz = bestX, bestZ
	local z0 = math.max(0, bz - step)
	local z1 = math.min(mz - 1, bz + step)
	local x0 = math.max(0, bx - step)
	local x1 = math.min(mx - 1, bx + step)
	for zz = z0, z1 do
		for xx = x0, x1 do
			local amount = Spring.GetMetalAmount(xx, zz) or 0
			if amount > bestAmount then
				bestAmount = amount
				bestX, bestZ = xx, zz
			end
		end
	end

	return bestX * cell + cell * 0.5, bestZ * cell + cell * 0.5, bestAmount
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "economy gadget initialized")
end

function gadget:GameStart()
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= Spring.GetGaiaTeamID() then
			Spring.SetTeamResource(teamID, "metal", 500)
			Spring.SetTeamResource(teamID, "energy", 500)

			local x, _, z = Spring.GetTeamStartPosition(teamID)
			if not x or not z then
				x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
			end

			SpawnBuilding("solar", x, z, teamID, 64)
			SpawnBuilding("tidal", x, z, teamID, 128)
			SpawnBuilding("wind_turbine", x, z, teamID, 192)

			if not firstTeam then
				firstTeam = teamID
				local mx, mz, amount = FindMetalSpot()
				if mx then
					Spring.Echo(string.format("%s metal map peak: world=(%.0f,%.0f) amount=%.2f",
						LOG_TAG, mx, mz, amount))
					mexID = SpawnBuilding("mex", mx, mz, teamID, 0)
				else
					Spring.Echo(LOG_TAG, "WARNING: металл-карта пуста, mex ставится у старта (добыча будет 0)")
					mexID = SpawnBuilding("mex", x, z, teamID, 0)
				end
			end
		end
	end
end

function gadget:GameFrame(frame)
	if frame % 150 ~= 0 then
		return
	end
	if not firstTeam then
		return
	end

	local metal, mStorage, mPull, mIncome, mExpense = Spring.GetTeamResources(firstTeam, "metal")
	local energy, eStorage, ePull, eIncome, eExpense = Spring.GetTeamResources(firstTeam, "energy")
	local extraction = mexID and Spring.GetUnitMetalExtraction(mexID) or 0
	Spring.Echo(string.format(
		"%s team=%d t=%.0fs metal=%.0f/%0.f in=%.1f out=%.1f | energy=%.0f/%0.f in=%.1f out=%.1f | mexExtraction=%.4f",
		LOG_TAG, firstTeam, Spring.GetGameSeconds() or 0,
		metal or 0, mStorage or 0, mIncome or 0, mExpense or 0,
		energy or 0, eStorage or 0, eIncome or 0, eExpense or 0,
		extraction or 0
	))
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "economy gadget shutdown")
end
