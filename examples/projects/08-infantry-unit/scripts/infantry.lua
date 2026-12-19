-- Lua Unit Script пехоты (проект 08-infantry-unit).
-- Демонстрирует анимацию шага по StartMoving/StopMoving и отдачу в FireWeapon1.
-- S3O не поддерживает скелетную анимацию: движение конечностей делается
-- поворотом отдельных rigid pieces (leg_left/leg_right/rifle).

local torso = piece("torso")
local legLeft = piece("leg_left")
local legRight = piece("leg_right")
local armRight = piece("arm_right")
local rifle = piece("rifle")

local SIG_WALK = 1
local SIG_AIM = 2

local WALK_TURN_SPEED = 2.5 -- рад/с
local SWING = math.rad(28)
local RECOIL_TURN_SPEED = 4.0

local function WalkLoop()
	SetSignalMask(SIG_WALK)
	while true do
		Turn(legLeft, x_axis, SWING, WALK_TURN_SPEED)
		Turn(legRight, x_axis, -SWING, WALK_TURN_SPEED)
		WaitForTurn(legLeft, x_axis)
		WaitForTurn(legRight, x_axis)

		Turn(legLeft, x_axis, -SWING, WALK_TURN_SPEED)
		Turn(legRight, x_axis, SWING, WALK_TURN_SPEED)
		WaitForTurn(legLeft, x_axis)
		WaitForTurn(legRight, x_axis)
	end
end

function script.Create()
end

-- StartMoving вызывается движком вне корутины, поэтому сам ждать не может;
-- запускаем поток, внутри которого WaitForTurn корректен.
function script.StartMoving()
	Signal(SIG_WALK)
	StartThread(WalkLoop)
end

function script.StopMoving()
	Signal(SIG_WALK)
	Turn(legLeft, x_axis, 0, WALK_TURN_SPEED)
	Turn(legRight, x_axis, 0, WALK_TURN_SPEED)
end

function script.AimFromWeapon1()
	return rifle
end

function script.QueryWeapon1()
	return rifle
end

function script.AimWeapon1(heading, pitch)
	-- Rifle имеет turret = false: движок сам поворачивает корпус к цели.
	-- Возврат true -> framework выставит weaponState aimReady = 1.
	Signal(SIG_AIM)
	SetSignalMask(SIG_AIM)
	return true
end

function script.FireWeapon1()
	-- FireWeapon обёрнут framework'ом в поток, поэтому Sleep доступен.
	Move(rifle, z_axis, -2.0, RECOIL_TURN_SPEED)
	Sleep(80)
	Move(rifle, z_axis, 0.0, RECOIL_TURN_SPEED)
end

function script.Killed(recentDamage, maxHealth)
	return -1
end
