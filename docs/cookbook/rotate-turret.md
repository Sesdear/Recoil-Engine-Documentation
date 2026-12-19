# Повернуть башню / навести оружие

**Статус:** `VERIFIED_SOURCE` для LUS (`Spring.UnitScript.Turn`/`WaitForTurn`, `unit_script.lua`) и `Spring.SetUnitPieceMatrix`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Наводить турель (piece модели) на цель при выстреле или по команде, либо повернуть часть модели из synced-кода.

## Контекст

- В Recoil оружие не вращает модель автоматически: это делает **Lua unit script** (LUS) или COB-скрипт. Флаг `turret = true` в `WeaponDef` влияет на логику наведения/оружия, но не заменяет анимацию piece ([`Weapon.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp)).
- Для Lua-скрипта используйте штатный framework [`unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua): он подключает `scripts/*.lua` и оборачивает `AimWeapon`, автоматически выставляя `aimReady` по возврату `true` ([`unit_script.lua#L586`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L586)).

## Минимальный пример

### 1. UnitDef и модель

В `UnitDef` укажите `script = "rotary_turret.lua"` (файл попадёт в `scripts/rotary_turret.lua`) и оружие:

```lua
-- units/rotary_turret.lua
return {
    rotary_turret = {
        name = "Rotary Turret",
        objectname = "rotary_turret.s3o", -- в модели должны быть piece "turret" и "barrel"
        script = "rotary_turret.lua",
        health = 800,
        metalcost = 150,
        energycost = 100,
        buildtime = 200,
        canmove = false,
        canattack = true,
        sightdistance = 450,
        footprintx = 2,
        footprintz = 2,
        yardmap = "oooo",
        weapons = { { name = "rotary_cannon" } },
        explodeas = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

### 2. Подключите framework

`LuaRules/Gadgets/unit_script_framework.lua`:

```lua
-- Загружает штатный framework unit_script.lua в окружение этого гаджета.
return VFS.Include("LuaGadgets/Gadgets/unit_script.lua", gadget, VFS.ZIP_ONLY)
```

### 3. Lua unit script

`scripts/rotary_turret.lua`:

```lua
-- scripts/rotary_turret.lua (framework unit_script.lua)
local turret = piece("turret")
local barrel = piece("barrel")

local TURN_SPEED = 3.0 -- радиан/с (скорость Turn в LUS)

function script.Create()
    -- при желании можно выставить начальные углы:
    -- Turn(turret, y_axis, 0, 0)
end

function script.AimWeapon(weaponNum, heading, pitch)
    Turn(turret, y_axis, heading, TURN_SPEED)
    WaitForTurn(turret, y_axis)
    Turn(barrel, x_axis, -pitch, TURN_SPEED)
    WaitForTurn(barrel, x_axis)
    return true -- framework выставит aimReady = 1.0
end

function script.FireWeapon(weaponNum)
    -- необязательная отдача/вспышка; без неё оружие всё равно стреляет
end

function script.Killed(recentDamage, maxHealth)
    return 0 -- без обломка
end
```

## Пояснение

- `piece("turret")` и `piece("barrel")` ищут части по именам в `Spring.GetUnitPieceMap(unitID)`; отсутствующая часть вызывает ошибку `piece not found` ([`unit_script_header.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua)).
- `Turn(piece, axis, destination, speed)` — из `Spring.UnitScript`: `axis` = `1` (x), `2` (y), `3` (z); в `unit_script_header.lua` определены `x_axis=1`, `y_axis=2`, `z_axis=3`. Если `speed == 0` или опущен, выполняется мгновенный `TurnNow`; иначе запускается анимация ([`LuaUnitScript.cpp#L1584`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1584)).
- `WaitForTurn(piece, axis)` в framework приостанавливает текущую корутину до завершения поворота, а не просто возвращает флаг ([`unit_script.lua#L347`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L700)).
- `AimWeapon(weaponNum, heading, pitch)` получает `heading` (рыскание) и `pitch` (угол возвышения) от движка; возврат `true` означает «готово к выстрелу». Framework вызывает `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0)` при `true` и `0.0` при `false` ([`unit_script.lua#L586`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L586)).
- Если скрипт не возвращает `aimReady`, оружие не сможет стрелять (`CWeapon::CanFire` проверяет `angleGood`) — см. [03-first-weapon.md](../tutorials/03-first-weapon.md).

### Низкоуровневый вариант без framework

Если вы вызываете `Spring.UnitScript.CreateScript(unitID, callins)` напрямую из synced-гаджета, то:

1. сами вызываете `Create` (движок `CLuaUnitScript::Create` — no-op);
2. в `AimWeapon` сами вызываете `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0)` после завершения поворота;
3. сами управляете корутинами/ожиданием `WaitForTurn` (низкоуровневый `WaitForTurn` только возвращает boolean, не приостанавливает поток).

Пример ручной регистрации в гаджете:

```lua
function gadget:UnitCreated(unitID, unitDefID, unitTeam)
    local ud = UnitDefs[unitDefID]
    if not ud or ud.name ~= "rotary_turret" then
        return
    end
    local pieceMap = Spring.GetUnitPieceMap(unitID)
    local turretID = pieceMap and pieceMap.turret
    if not turretID then
        return
    end
    Spring.UnitScript.CreateScript(unitID, {
        AimWeapon = function(weaponNum, heading, pitch)
            Spring.UnitScript.Turn(turretID, 2, heading, 0) -- 0 = мгновенно
            Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0)
            return true
        end,
    })
end
```

Учтите: `Spring.UnitScript.Turn` использует `activeScript`, поэтому вызывать его нужно внутри call-in'а скрипта либо через `Spring.UnitScript.CallAsUnit(unitID, function() ... end)`; в `AimWeapon`, зарегистрированном через `CreateScript`, active script уже установлен.

### `Spring.SetUnitPieceMatrix`: важное ограничение

API `Spring.SetUnitPieceMatrix(unitID, pieceNum, matrix[16])` принимает 16 чисел в порядке `mat.m` (column-major: первые 3 элемента — ось X, элементы 4–7 — ось Y, 8–11 — ось Z, 12–14 — смещение) и по документации задаёт локальную матрицу части, блокируя script-анимации, пока не будет передана матрица `{0, 0, 0}` ([`LuaSyncedCtrl.cpp#L3868`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3868)).

Однако в исходниках `2026.11.11` `SetObjectPieceMatrix` лишь передаёт матрицу в `LocalModelPiece::SetPieceSpaceMatrix`, который **только вычисляет `blockScriptAnims`** и не сохраняет саму матрицу в piece ([`LuaSyncedCtrl.cpp#L97`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L97), [`LocalModelPiece.cpp#L135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModelPiece.cpp#L135)). Поэтому для реального вращения турели в этой версии используйте LUS/COB-анимацию; `SetUnitPieceMatrix` считайте API с ограниченной/неполной реализацией (`PARTIAL`). Проверяйте поведение на своей сборке.

## Ограничения

- Модель должна содержать именованные piece (`turret`, `barrel`). У учебной `starter_tank.s3o` из `examples/templates/rts-starter` есть только `base`; `piece("turret")` завершится ошибкой.
- Углы `Turn` — в радианах; `speed` — скорость изменения угла (рад/с в LUS `Turn`; не путайте с COB `turn`).
- Не вызывайте `Spring.SetUnitWeaponState` из LuaUI; `aimReady` управляется только synced unit script.
- Если `AimWeapon` возвращает `true` слишком рано (до фактического поворота), башня будет стрелять в сторону; используйте `WaitForTurn` или возвращайте `true` только после завершения.

## Связанные разделы

- [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md) · [../animations/model-pieces.md](../animations/model-pieces.md) · [../models/model-pieces.md](../models/model-pieces.md)
- [03-first-weapon.md](../tutorials/03-first-weapon.md) · [shot-event.md](shot-event.md) · [move-model-piece.md](move-model-piece.md)
