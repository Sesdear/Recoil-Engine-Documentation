-- Lua Unit Script танка (проект 06-tank-rotating-turret).
-- Загружается framework'ом unit_script.lua из scripts/tank.lua.
-- В окружении уже доступны алиасы: unitID, unitDefID, unitDef, piece(),
-- Turn/Move/Spin/WaitForTurn/Sleep/StartThread/Signal/SetSignalMask,
-- x_axis=1, y_axis=2, z_axis=3, script = {}.

local base = piece("base")
local turret = piece("turret")
local barrel = piece("barrel")

local SIG_AIM = 2
local AIM_SPEED = 4.0 -- rad/s

local function RestoreAfterDelay()
	Sleep(1500)
	Turn(turret, y_axis, 0, AIM_SPEED)
	Turn(barrel, x_axis, 0, AIM_SPEED)
	WaitForTurn(turret, y_axis)
	WaitForTurn(barrel, x_axis)
end

function script.Create()
	-- Начальная ориентация уже задана моделью; отдельных анимаций нет.
end

function script.AimFromWeapon1()
	return turret
end

function script.QueryWeapon1()
	return barrel
end

function script.AimWeapon1(heading, pitch)
	Signal(SIG_AIM)
	SetSignalMask(SIG_AIM)

	-- heading — вокруг Y, pitch — вокруг X; знак как в RecoilExampleMod.
	Turn(turret, y_axis, heading, AIM_SPEED)
	Turn(barrel, x_axis, -pitch, AIM_SPEED)
	WaitForTurn(turret, y_axis)
	WaitForTurn(barrel, x_axis)

	-- Возврат к исходному положению, если оружие не стреляет.
	StartThread(RestoreAfterDelay)
	return true
end

function script.FireWeapon1()
	-- Framework передаёт выстрел в поток; визуальный эффект можно добавить
	-- через EmitSfx(barrel, SFX.CEG), но для примера достаточно события.
end

function script.Killed(recentDamage, maxHealth)
	-- -1: без обломка; framework сам вызовет Spring.UnitScript.SetDeathScriptFinished(-1).
	return -1
end
