# Примеры Lua Unit Scripts

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` в части API и обёрток framework (`unit_script.lua`, `LuaUnitScript.cpp`, `UnitScript.cpp`). **Примеры не запускались в движке** и требуют соответствующих частей модели (`piece(...)` с указанными именами) и `UnitDef` с `weapons`/`script`.

На странице собраны готовые шаблоны Lua Unit Scripts для типичных задач: турель с наведением и отдачей, колёсное шасси, шаг пехоты, транспорт и активируемое здание. Каждый пример разбит на части с пояснениями; код можно адаптировать под свои имена частей.

## Как запустить примеры

1. Все примеры рассчитаны на штатный гаджет `unit_script.lua`: файл лежит в `scripts/<name>.lua`, `UnitDef.script = "<name>.lua"` (или имя юнита совпадает с именем файла при дефолтном `scriptName`).
2. Убедитесь, что в игре есть гаджет-обёртка `LuaRules/Gadgets/unit_script.lua`:

   ```lua
   UNITSCRIPT_DIR = "scripts/"
   return VFS.Include("luagadgets/gadgets/unit_script.lua", gadget, VFS.BASE)
   ```

3. В скриптах доступны `piece`, `Turn`, `Move`, `Spin`, `StopSpin`, `WaitForTurn`, `WaitForMove`, `Sleep`, `StartThread`, `Signal`, `SetSignalMask`, а также `x_axis=1`, `y_axis=2`, `z_axis=3`.
4. **Не определяйте `script.Destroy`**: framework перезаписывает этот call-in своей очисткой.
5. Проверка: в `infolog.txt` должно быть `Loading unit script: scripts/<name>.lua`; ошибок `piece not found` и `attempt to yield` быть не должно. В игре проверьте анимацию визуально; для отладки используйте `Spring.Echo`.

## 1. Турель: наведение, возврат и отдача

Модель: части `turret` (вращается по Y), `barrel` (наклон по X), `muzzle` (точка выстрела), `brake` (откатывающийся тормоз). Оружие юнита — с `turret = true` (задаётся в `WeaponDef`).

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

Пояснения:

- `Create` выполняется в потоке framework, поэтому в нём можно прятать части (`Hide`).
- `QueryWeapon`/`AimFromWeapon` возвращают **1-based** номера частей. Если определены только `QueryWeapon1`/`AimFromWeapon1`/`AimWeapon1` (без `weaponNum` в аргументах), framework сам создаст диспетчер по номеру оружия; не смешивайте generic и `...1`-варианты для одной роли без необходимости.
- `FireWeapon` в потоке — можно ждать анимацию отката (`WaitForMove`).
- В проекте [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md) используется вариант с `AimWeapon1`/`QueryWeapon1` и возвратом башни через `RestoreAfterDelay`/`Signal`.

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

Пояснение: `reversing` приходит как число `0/1`; при движении назад скорость вращения меняет знак. Никаких `WaitFor*` внутри `StartMoving`/`StopMoving` быть не должно.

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

Пояснение: флаги `moving`/`swinging` меняются в `StartMoving`/`StopMoving` синхронно, а цикл в `Create` спит `Sleep(50)` в покое и просыпается на `WaitForTurn` при шаге.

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

Пояснение: `SetSignalMask` внутри нового потока задаёт маску только этому потоку; `Signal(SIG_ACTIVE)` из `Deactivate` удаляет ожидающий поток с совпадающей маской. `WaitForTurn/Move/Scale` и `Sleep` работают только внутри корутин framework (в `Create`, в `thread_wrap`-call-in'ах или в функциях, запущенных `StartThread`).

## Проверка примеров

| Что проверить | Ожидаемый результат |
| --- | --- |
| Лог загрузки | `Loading unit script: scripts/<name>.lua` без ошибок Lua |
| Имена частей | Нет `piece not found`; список из `Spring.GetUnitPieceList(unitID)` совпадает с `piece(...)` |
| Анимация | Части двигаются/вращаются в игре; для турели — наводка и откат |
| Потоки | Нет `attempt to yield`; бесконечные циклы содержат `Sleep`/`WaitFor*` |

## Типичные ошибки

| Симптом | Причина | Как исправить |
| --- | --- | --- |
| `attempt to yield` | `WaitFor*`/`Sleep` вызваны в синхронном call-in'е (`StartMoving`) | Запускать через `StartThread` или перенести в `Create` |
| Анимация не запускается | Часть не найдена или скрипт не подключён | Проверить `UnitDef.script`, обёртку `unit_script.lua`, имена частей |
| Турель не возвращается после боя | Нет `RestoreAfterDelay` или его не прерывают сигналом | Добавить `Signal(SIG_AIM)`/`SetSignalMask` как в проекте 06 |
| `Killed` не создаёт обломок | Возвращено `nil`/`-1` или ручной вызов с числовым возвратом | Вернуть `>=1` (или вызвать `SetDeathScriptFinished` и вернуть `nil`) |
| Бесконечный цикл вешает игру | Нет `Sleep`/`WaitFor*`/`yield` | Добавить точку отдачи управления |

## Связанные разделы

- [Анимации: обзор](index.md)
- [Call-in'ы Lua Unit Scripts](events-callins.md)
- [Lua Unit Scripts](lua-unit-scripts.md)
- [Модель и части](model-pieces.md)
- [Потоки и сигналы](signals-threads.md)
- [Производительность](performance.md)
- [Оружие: примеры](../weapons/examples.md)
- [Юниты: примеры](../units/examples.md)
- [Проект 06: вращающаяся башня](../projects/06-tank-rotating-turret.md)
- [Проект 07: анимированный объект](../projects/07-animated-unit.md)

## Следующий шаг

Изучите оптимизацию и типичные узкие места скриптов: [Производительность Unit Scripts](performance.md).

??? info "Источники и проверка достоверности"
    - API и обёртки framework: `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`, `rts/Sim/Units/Scripts/LuaUnitScript.cpp`, `rts/Sim/Units/Scripts/UnitScript.cpp`, `rts/Sim/Units/Scripts/LuaScriptNames.cpp`.
    - Примеры иллюстративные, не запускались в движке; требуют модели с указанными именами частей и `UnitDef.script`.
    - Рабочие проекты: [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md), [07-animated-unit](../projects/07-animated-unit.md) (проверены в headless-режиме; визуальная анимация — `PARTIAL`).
