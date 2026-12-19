-- Lua Unit Script гоншипа (проект 09-air-unit).
-- Create: Spin ротора; AimWeapon1: поворот пушки вокруг Y.

local body = piece("body")
local rotor = piece("rotor")
local gun = piece("gun")

local SIG_AIM = 2
local AIM_SPEED = 5.0

local function RestoreAfterDelay()
	Sleep(1500)
	Turn(gun, y_axis, 0, AIM_SPEED)
	WaitForTurn(gun, y_axis)
end

function script.Create()
	Spin(rotor, y_axis, math.rad(720))
end

function script.AimFromWeapon1()
	return gun
end

function script.QueryWeapon1()
	return gun
end

function script.AimWeapon1(heading, pitch)
	Signal(SIG_AIM)
	SetSignalMask(SIG_AIM)
	Turn(gun, y_axis, heading, AIM_SPEED)
	WaitForTurn(gun, y_axis)
	StartThread(RestoreAfterDelay)
	return true
end

function script.FireWeapon1()
end

function script.Killed(recentDamage, maxHealth)
	return -1
end
