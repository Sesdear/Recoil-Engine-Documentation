# Примеры Lua Unit Scripts

**Статус:** `VERIFIED_SOURCE` в части API и обёрток framework (`unit_script.lua`, `LuaUnitScript.cpp`, `UnitScript.cpp`). **Примеры не запускались в движке** и требуют соответствующих частей модели (`piece(...)` с указанными именами) и `UnitDef` с `weapons`/`script`.

Все примеры ниже рассчитаны на штатный гаджет `unit_script.lua`: файл лежит в `scripts/<name>.lua`, `UnitDef.script = "<name>.lua"` (или имя юнита совпадает с именем файла при дефолтном `scriptName`). В них доступны `piece`, `Turn`, `Move`, `Spin`, `StopSpin`, `WaitForTurn`, `WaitForMove`, `Sleep`, `StartThread`, `Signal`, `SetSignalMask`, а также `x_axis=1`, `y_axis=2`, `z_axis=3`. **Не определяйте `script.Destroy`**: framework перезаписывает этот call-in своей очисткой.

## 1. Турель: наведение, возврат и отдача

Модель: части `turret` (вращается по Y), `barrel` (наклон по X), `muzzle` (точка выстрела). Оружие юнита — с `turret = true` (задаётся в `WeaponDef`).

```lua
-- scripts/tank_turret.lua (иллюстративно; не запускалось)
local turret, barrel, muzzle, brake

function script.Create()
    turret = piece("turret")
    barrel = piece("barrel")
    muzzle = piece("muzzle")
    brake  = piece("brake")
    Hide(brake)
end

function script.QueryWeapon(weaponNum)
    return muzzle
end

function script.AimFromWeapon(weaponNum)
    return turret
end

-- heading/pitch приходят в радианах в системе координат юнита.
-- Framework обернёт эту функцию в поток и выставит aimReady по возврату.
function script.AimWeapon(weaponNum, heading, pitch)
    Turn(turret, y_axis, heading, 4.0)
    Turn(barrel, x_axis, pitch, 3.0)
    WaitForTurn(turret, y_axis)
    WaitForTurn(barrel, x_axis)
    return true
end

-- FireWeapon обёрнут framework в поток, поэтому WaitForMove здесь допустим.
function script.FireWeapon(weaponNum)
    Move(barrel, z_axis, -6.0, 1.5)
    Show(brake)
    WaitForMove(barrel, z_axis)
    Move(barrel, z_axis, 0.0, 0.5)
    WaitForMove(barrel, z_axis)
    Hide(brake)
end

-- При желании: блокировать выстрел по союзнику/неподходящей цели.
function script.BlockShot(weaponNum, targetUnitID, userTarget)
    if not targetUnitID then return false end
    return Spring.AreTeamsAllied(Spring.GetUnitTeam(unitID), Spring.GetUnitTeam(targetUnitID))
end

function script.Killed(recentDamage, maxHealth)
    return 1  -- первый обломок; для цепочки из featureDead допустимы 1, 2, ...
end
```

Важно: `QueryWeapon`/`AimFromWeapon` должны возвращать валидные piece-номера. Если определены только `QueryWeapon1`/`AimFromWeapon1`/`AimWeapon1` (без `weaponNum` в аргументах), framework сам создаст диспетчер по номеру оружия; не смешивайте generic и `...1`-варианты для одной роли без необходимости.

## 2. Колёса/шасси: реакция на скорость и остановку

Модель: колёса `wheel1..wheel4`. `StartMoving`/`StopMoving` не оборачиваются framework в поток, поэтому анимации запускаются прямо в них; `Spin`/`StopSpin` неблокирующие.

```lua
-- scripts/wheeled_chassis.lua (иллюстративно)
local wheels = {}
local SIG_MOVE = 1
local spinSpeed = 0.2

local function setWheelSpin(speed, accel)
    for i = 1, #wheels do
        if speed == 0 then
            StopSpin(wheels[i], x_axis, accel)
        else
            Spin(wheels[i], x_axis, speed, accel)
        end
    end
end

function script.Create()
    wheels = { piece("wheel1"), piece("wheel2"), piece("wheel3"), piece("wheel4") }
end

function script.StartMoving(reversing)
    setWheelSpin(reversing and -spinSpeed or spinSpeed, 0.05)
end

function script.StopMoving()
    setWheelSpin(0, 0.05)
end

function script.Killed(recentDamage, maxHealth)
    return 1
end
```

## 3. Пехота: цикл шага по флагам движения

Модель: ноги `leg_l`, `leg_r`. `Create` уже выполняется в потоке framework, поэтому цикл с `WaitForTurn`/`Sleep` можно писать прямо в `Create`; флаги меняются синхронными call-in'ами.

```lua
-- scripts/infantry_walk.lua (иллюстративно)
local legL, legR
local moving = false
local swinging = false
local SWING_TIME = 0.35   -- радианы

local function swing(leg, dest)
    Turn(leg, x_axis, dest, 3.0)
end

function script.Create()
    legL = piece("leg_l")
    legR = piece("leg_r")
    while true do
        if moving then
            swinging = true
            swing(legL, SWING_TIME)
            swing(legR, -SWING_TIME)
            WaitForTurn(legL, x_axis)
            WaitForTurn(legR, x_axis)
            if not moving then swinging = false break end
            swing(legL, -SWING_TIME)
            swing(legR, SWING_TIME)
            WaitForTurn(legL, x_axis)
            WaitForTurn(legR, x_axis)
            if not moving then swinging = false break end
        else
            if swinging then
                swinging = false
                swing(legL, 0.0)
                swing(legR, 0.0)
                WaitForTurn(legL, x_axis)
                WaitForTurn(legR, x_axis)
            end
            Sleep(50)
        end
    end
end

function script.StartMoving(reversing)
    moving = true
end

function script.StopMoving()
    moving = false
end

function script.Killed(recentDamage, maxHealth)
    return 1
end
```

## 4. Транспорт: стыковка, выгрузка и сигналы

Модель: `cargo` (точка крепления пассажира), `ramp` (аппарель/дверь). Для воздушного транспорта движок вызывает `BeginTransport`+`QueryTransport`; для наземного — `TransportPickup`. `TransportDrop`/`EndTransport` вызываются при выгрузке. Все четыре функции входят в `thread_wrap` framework, поэтому внутри них работает `WaitForMove`.

```lua
-- scripts/dropship_transport.lua (иллюстративно)
local ramp, cargo
local SIG_RAMP = 2
local RAMP_OPEN = 1.1

local function stopRamp()
    Signal(SIG_RAMP)
end

function script.Create()
    ramp  = piece("ramp")
    cargo = piece("cargo")
end

local function openRamp()
    stopRamp()
    SetSignalMask(SIG_RAMP)
    Turn(ramp, x_axis, RAMP_OPEN, 4.0)
    WaitForTurn(ramp, x_axis)
    Sleep(200)
end

local function closeRamp()
    stopRamp()
    Turn(ramp, x_axis, 0.0, 4.0)
end

function script.QueryTransport(passengerID)
    return cargo
end

function script.BeginTransport(passengerID)
    StartThread(openRamp)
end

function script.TransportPickup(passengerID)
    StartThread(openRamp)
end

function script.TransportDrop(passengerID, x, y, z)
    StartThread(openRamp)
end

function script.EndTransport()
    StartThread(closeRamp)
end

function script.Killed(recentDamage, maxHealth)
    return 1
end
```

> `Signal(SIG_RAMP)` убирает поток из контейнеров ожидания/сна. Если поток выполняет `openRamp` и уже завершился, повторный `Signal` безопасен. Не запускайте бесконечный цикл без `Sleep`/`WaitFor*`.

## 5. Активация, затухание и отложенная смерть

Пример показывает маску сигналов, `SetSignalMask`, `GetUnitValue(HEALTH)` и `SetDeathScriptFinished` (вместо `return` в `Killed`, чтобы продемонстрировать оба способа — используйте один).

```lua
-- scripts/geo_plant.lua (иллюстративно)
local rotor
local SIG_ACTIVE = 4
local active = false

function script.Create()
    rotor = piece("rotor")
    active = false
    Spin(rotor, y_axis, 0.05)
end

function script.Activate()
    active = true
    SetSignalMask(SIG_ACTIVE)
    StartThread(function()
        while active do
            local hp = GetUnitValue(HEALTH) or 0
            if hp < 50 then
                Spin(rotor, y_axis, 0.15)
            else
                Spin(rotor, y_axis, 0.05)
            end
            Sleep(250)
        end
    end)
end

function script.Deactivate()
    active = false
    Signal(SIG_ACTIVE)
    StopSpin(rotor, y_axis, 0.05)
end

function script.Killed(recentDamage, maxHealth)
    local severity = (maxHealth > 0) and (recentDamage / maxHealth) or 0
    -- вернуть число (wreckLevel) напрямую нельзя одновременно с ручным вызовом;
    -- здесь демонстрируется ручной вариант:
    SetDeathScriptFinished(severity > 0.5 and 2 or 1)
    return nil
end
```

`SetSignalMask` внутри нового потока задаёт маску только этому потоку; `Signal(SIG_ACTIVE)` из `Deactivate` удаляет ожидающий поток с совпадающей маской. `WaitForTurn/Move/Scale` и `Sleep` работают только внутри корутин framework (в `Create`, в `thread_wrap`-call-in'ах или в функциях, запущенных `StartThread`).

## См. также

- [Call-in'ы Lua Unit Scripts](events-callins.md) · [Lua Unit Scripts](lua-unit-scripts.md) · [Модель и части](model-pieces.md)
- [Потоки и сигналы](signals-threads.md) · [Производительность](performance.md)
- [Оружие: примеры](../weapons/examples.md) · [Юниты: примеры](../units/examples.md)
