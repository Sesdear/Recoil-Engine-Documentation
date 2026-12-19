-- Lua Unit Script анимированного маяка (проект 07-animated-unit).
-- Демонстрирует: piece(), Create(), Spin, StartThread, Move/WaitForMove,
-- Turn/WaitForTurn, Sleep, x_axis/y_axis.
-- ВАЖНО: WaitForMove/WaitForTurn/Sleep можно вызывать только внутри потока
-- (Create() framework уже запускает в потоке; StartThread создаёт новый).

local base = piece("base")
local rotor = piece("rotor")
local arm = piece("arm")
local tip = piece("tip")

local ROTOR_SPEED = math.rad(90) -- 90 градусов/с вокруг Y
local ARM_MOVE_SPEED = 1.0       -- элмо/с
local ARM_TURN_SPEED = 1.5       -- рад/с
local TIP_TURN_SPEED = 2.0
local SWING_ANGLE = math.rad(45)
local TIP_ANGLE = math.rad(35)
local ARM_LIFT = 5.0

local function AnimateArm()
	while true do
		-- Поднять стрелу, повернуть вокруг Y и наклонить наконечник.
		Move(arm, y_axis, ARM_LIFT, ARM_MOVE_SPEED)
		WaitForMove(arm, y_axis)

		Turn(arm, y_axis, SWING_ANGLE, ARM_TURN_SPEED)
		WaitForTurn(arm, y_axis)

		Turn(tip, x_axis, TIP_ANGLE, TIP_TURN_SPEED)
		WaitForTurn(tip, x_axis)

		-- Вернуть всё в исходное положение.
		Move(arm, y_axis, 0, ARM_MOVE_SPEED)
		WaitForMove(arm, y_axis)

		Turn(arm, y_axis, 0, ARM_TURN_SPEED)
		WaitForTurn(arm, y_axis)

		Turn(tip, x_axis, 0, TIP_TURN_SPEED)
		WaitForTurn(tip, x_axis)

		Sleep(300)
	end
end

function script.Create()
	-- Непрерывное вращение ротора.
	Spin(rotor, y_axis, ROTOR_SPEED)
	-- Поток с последовательностью Move/Turn/Wait.
	StartThread(AnimateArm)
end

function script.Activate()
	Spin(rotor, y_axis, ROTOR_SPEED)
end

function script.Deactivate()
	StopSpin(rotor, y_axis, 5.0)
end

function script.Killed(recentDamage, maxHealth)
	-- Обязательный для framework возврат уровня обломка; -1 = без обломка.
	return -1
end
