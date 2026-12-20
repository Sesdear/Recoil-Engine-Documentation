# Повернуть башню / навести оружие

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для LUS (`Spring.UnitScript.Turn`/`WaitForTurn`, `unit_script.lua`) и `Spring.SetUnitPieceMatrix`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Наводить турель (piece модели) на цель при выстреле или по команде, либо повернуть часть модели из synced-кода.

## Контекст

- В Recoil оружие не вращает модель автоматически: это делает **Lua unit script** (LUS) или COB-скрипт. Флаг `turret = true` в `WeaponDef` влияет на логику наведения/оружия, но не заменяет анимацию piece ([`Weapon.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp)).
- Для Lua-скрипта используйте штатный framework [`unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua): он подключает `scripts/*.lua` и оборачивает `AimWeapon`, автоматически выставляя `aimReady` по возврату `true` ([`unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L586)).
- Пример рассчитан на проект с уроков 02–03 (там уже есть `weapons/noweapon.lua`); если у вас нет `noweapon`, замените `explodeas`/`selfdestructas` на существующий `WeaponDef`.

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

Файл возвращает таблицу с ключом `rotary_turret` — базовый загрузчик `units/*.lua` добавит её в `UnitDefs`. Модель `objects3d/rotary_turret.s3o` должна содержать именованные части `turret` и `barrel`, иначе `piece(...)` в скрипте вызовет ошибку.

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

`AimWeapon` поворачивает `turret` вокруг оси Y на `heading` со скоростью 3 рад/с, ждёт окончания поворота (`WaitForTurn`), затем наклоняет `barrel` по оси X на `-pitch` и возвращает `true`. Framework оборачивает вызов в поток и после возврата `true` выставляет `aimReady = 1.0`, позволяя оружию стрелять.

## Проверка результата

1. Подключите модель с частями `turret`/`barrel`, `UnitDef` `rotary_turret`, `WeaponDef` `rotary_cannon` и гаджет `unit_script_framework.lua`; убедитесь, что `scripts/rotary_turret.lua` лежит в `scripts/`.
2. Запустите матч и создайте турель (например, `/cheat`, затем `/give rotary_turret`), разместите рядом вражескую цель или дайте приказ атаки.
3. Ожидаемо в `infolog.txt` есть строка `Loading unit script: scripts/rotary_turret.lua` и нет ошибок `piece not found`/`Couldn't find WeaponDef rotary_cannon`.
4. При появлении цели башня должна поворачиваться к цели, ствол наклоняться по `pitch`, затем турель стреляет; `aimReady` выставляется после завершения поворотов.
5. Если модель не содержит частей с нужными именами, скрипт не загрузится/выдаст ошибку; для проверки имён частей используйте `Spring.GetUnitPieceList(unitID)`/`Spring.GetUnitPieceMap(unitID)`.

## Пояснение

- `piece("turret")` и `piece("barrel")` ищут части по именам в `Spring.GetUnitPieceMap(unitID)`; отсутствующая часть вызывает ошибку `piece not found` ([`unit_script_header.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua)).
- `Turn(piece, axis, destination, speed)` — из `Spring.UnitScript`: `axis` = `1` (x), `2` (y), `3` (z); в `unit_script_header.lua` определены `x_axis=1`, `y_axis=2`, `z_axis=3`. Если `speed == 0` или опущен, выполняется мгновенный `TurnNow`; иначе запускается анимация ([`LuaUnitScript.cpp#L1584`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1584)).
- `WaitForTurn(piece, axis)` в framework приостанавливает текущую корутину до завершения поворота, а не просто возвращает флаг ([`unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L700)).
- `AimWeapon(weaponNum, heading, pitch)` получает `heading` (рыскание) и `pitch` (угол возвышения) от движка; возврат `true` означает «готово к выстрелу». Framework вызывает `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0)` при `true` и `0.0` при `false` ([`unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L586)).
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

В этом примере поворот выполняется мгновенно (`speed = 0`), затем сразу выставляется `aimReady`. Учтите: `Spring.UnitScript.Turn` использует `activeScript`, поэтому вызывать его нужно внутри call-in'а скрипта либо через `Spring.UnitScript.CallAsUnit(unitID, function() ... end)`; в `AimWeapon`, зарегистрированном через `CreateScript`, active script уже установлен.

### `Spring.SetUnitPieceMatrix`: важное ограничение

API `Spring.SetUnitPieceMatrix(unitID, pieceNum, matrix[16])` принимает 16 чисел в порядке `mat.m` (column-major: первые 3 элемента — ось X, элементы 4–7 — ось Y, 8–11 — ось Z, 12–14 — смещение) и по документации задаёт локальную матрицу части, блокируя script-анимации, пока не будет передана матрица `{0, 0, 0}` ([`LuaSyncedCtrl.cpp#L3868`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3868)).

Однако в исходниках `2026.11.11` `SetObjectPieceMatrix` лишь передаёт матрицу в `LocalModelPiece::SetPieceSpaceMatrix`, который **только вычисляет `blockScriptAnims`** и не сохраняет саму матрицу в piece ([`LuaSyncedCtrl.cpp#L97`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L97), [`LocalModelPiece.cpp#L135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModelPiece.cpp#L135)). Поэтому для реального вращения турели в этой версии используйте LUS/COB-анимацию; `SetUnitPieceMatrix` считайте API с ограниченной/неполной реализацией (`PARTIAL`). Проверяйте поведение на своей сборке.

??? note "Внутреннее устройство движка (C++): Turn/WaitForTurn и aimReady"
    - `CLuaUnitScript::Turn` (`LuaUnitScript.cpp` L1584–L1604) вызывает `activeScript->TurnNow` при `speed == 0` или `activeScript->Turn(piece, axis, speed, dest)`; `CUnitScript::Turn` (`UnitScript.cpp` L504–L508) добавляет `ATurn` с `math::fabs(speed)`, `ClampRad(destination)` и `accel=0`; `TickTurnAnim` двигает угол к `dest` со скоростью `speed / tickRate` (т.е. `speed` в рад/с).
    - `CLuaUnitScript::WaitForTurn` (`LuaUnitScript.cpp` L1817–L1830) вызывает `WaitForAnimation(L, __func__, ATurn)`, который возвращает `script->NeedsWait(ATurn, piece, axis)`; `unit_script.lua` (framework) оборачивает `WaitForTurn` в корутинную функцию, вызывающую `coroutine.yield()` и возобновляемую по `TurnFinished`.
    - `CLuaUnitScript::AnimFinished` (`LuaUnitScript.cpp` L931–L943) при `ATurn` вызывает Lua `TurnFinished(piece + 1, axis + 1)`, framework возобновляет ожидающий поток.
    - `Wrap_AimWeapon` (`unit_script.lua` L586–L610) запускает `AimWeapon` в `StartThread`; после возврата `bAimReady` вызывает `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", bAimReady and 1.0 or 0.0)`.
    - `SetObjectPieceMatrix` (`LuaSyncedCtrl.cpp` L97–L118) и `LocalModelPiece::SetPieceSpaceMatrix` (`LocalModelPiece.cpp` L135–L138): `SetPieceSpaceMatrix` возвращает `blockScriptAnims = mat.IsRotOrRotTranMatrix()`; `SetObjectPieceMatrix` при истинном результате вызывает `lmp->SetDirty()`, но саму матрицу в `LocalModelPiece` не присваивает (в `LocalModelPiece` нет поля для неё в этой реализации). `SetUnitPieceMatrix` (`LuaSyncedCtrl.cpp` L3868–L3883) также возвращает `blockScriptAnims`.
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `piece not found` при загрузке скрипта | В модели нет части с именем `turret`/`barrel` или модель не содержит иерархии | Проверьте `Spring.GetUnitPieceList` и имена в S3O/3DO; создайте части с нужными именами |
| Оружие не стреляет | `AimWeapon` не вернул `true` или не выставил `aimReady` | Проверьте возврат `AimWeapon`; при ручном `CreateScript` вызывайте `Spring.SetUnitWeaponState(..., "aimReady", 1.0)` |
| Башня поворачивается, но стреляет в сторону | `AimWeapon` возвращает `true` до окончания поворота | Используйте `WaitForTurn` перед `return true` или возвращайте готовность после завершения |
| `SetUnitPieceMatrix` не поворачивает часть | В `2026.11.11` метод не сохраняет матрицу, только блокирует script-анимации | Используйте LUS/COB (`Turn`/`AimWeapon`); см. ограничение выше |
| `attempt to call ... Turn` вне скрипта | Низкоуровневый `Spring.UnitScript.Turn` вызван без активного unit script | Вызывайте внутри call-in'а скрипта или через `CallAsUnit(unitID, function() ... end)` |
| Низкоуровневый `WaitForTurn` не ждёт | Он только возвращает boolean `NeedsWait`, не делает yield | Используйте framework `unit_script.lua` или собственную корутину с `TurnFinished` |

## Ограничения

- Модель должна содержать именованные piece (`turret`, `barrel`). У учебной `starter_tank.s3o` из `examples/templates/rts-starter` есть только `base`; `piece("turret")` завершится ошибкой.
- Углы `Turn` — в радианах; `speed` — скорость изменения угла (рад/с в LUS `Turn`; не путайте с COB `turn`).
- Не вызывайте `Spring.SetUnitWeaponState` из LuaUI; `aimReady` управляется только synced unit script.
- Если `AimWeapon` возвращает `true` слишком рано (до фактического поворота), башня будет стрелять в сторону; используйте `WaitForTurn` или возвращайте `true` только после завершения.
- `Spring.SetUnitPieceMatrix` в `2026.11.11` не сохраняет матрицу части; для анимации используйте LUS/COB.

## Связанные разделы

- [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md) · [../animations/model-pieces.md](../animations/model-pieces.md) · [../models/model-pieces.md](../models/model-pieces.md)
- [03-first-weapon.md](../tutorials/03-first-weapon.md) · [shot-event.md](shot-event.md) · [move-model-piece.md](move-model-piece.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaSyncedCtrl.cpp` L97–L118, L3868–L3883; `rts/Rendering/Models/LocalModelPiece.cpp` L135–L138; `rts/Sim/Units/Scripts/LuaUnitScript.cpp` L878–L883, L931–L943, L1584–L1604, L1817–L1830; `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua` L586–L710; `cont/base/springcontent/gamedata/unit_script_header.lua`; `rts/Sim/Weapons/Weapon.cpp`.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
