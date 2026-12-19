# Двигать / анимировать часть модели

**Статус:** `VERIFIED_SOURCE` для `Spring.UnitScript` (`Move`/`Turn`/`WaitForMove`) и `unit_script.lua`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Открыть/закрыть люк, выдвинуть антенну, анимировать ствол или другую часть (piece) модели юнита в Lua-скрипте.

## Контекст

- Анимация частей выполняется в **synced Lua unit script** (`scripts/<unit>.lua` через `unit_script.lua` framework) или низкоуровневым `Spring.UnitScript` из synced-контекста (`LuaRules`/`LuaGaia`).
- В `LuaUI` этих функций нет.
- Части модели (piece) должны существовать в модели юнита; имена и иерархию можно посмотреть через `Spring.GetUnitPieceList(unitID)`/`GetUnitPieceMap(unitID)` ([`LuaSyncedRead.cpp#L9015`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9015), [`LuaSyncedRead.cpp#L9026`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9026)).

## Минимальный пример

`scripts/hatch_unit.lua` (framework `unit_script.lua`):

```lua
-- scripts/hatch_unit.lua
local hatch = piece("hatch") -- имя части в вашей S3O/3DO-модели
local HATCH_SPEED = 0.5      -- элмо/с
local OPEN_OFFSET = 4.0      -- элмо по оси Y

local function SetHatch(open)
    local destination = open and OPEN_OFFSET or 0
    Move(hatch, y_axis, destination, HATCH_SPEED)
    WaitForMove(hatch, y_axis)
end

function script.Create()
    SetHatch(false)
end

function script.StartBuilding()
    SetHatch(true)
end

function script.StopBuilding()
    SetHatch(false)
end

function script.AimWeapon(weaponNum, heading, pitch)
    SetHatch(true)
    return true
end

function script.Killed(recentDamage, maxHealth)
    return 0
end
```

## Пояснение

### Функции анимации `Spring.UnitScript`

В `gamedata/unit_script_header.lua` доступны локальные алиасы `Move`, `Turn`, `Spin`, `StopSpin`, `Scale`, `WaitForMove`, `WaitForTurn`, `WaitForScale`, `x_axis=1`, `y_axis=2`, `z_axis=3`:

| Функция | Параметры | Поведение |
|---|---|---|
| `Move(piece, axis, destination, speed?)` | `destination` — смещение относительно rest-позиции (элмо), `speed` — элмо/с | если `speed == 0`/опущен — мгновенный `MoveNow` ([`LuaUnitScript.cpp#L1616`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1616)) |
| `Turn(piece, axis, destination, speed?)` | угол в радианах | если `speed == 0`/опущен — мгновенный `TurnNow` ([`LuaUnitScript.cpp#L1584`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1584)) |
| `Scale(piece, destination, speed?)` | масштаб | `speed == 0` — немедленно |
| `Spin(piece, axis, speed, accel?)` | скорость вращения (рад/с), ускорение | постоянное вращение |
| `WaitForMove(piece, axis)` / `WaitForTurn(piece, axis)` | — | в framework приостанавливает корутину до конца анимации ([`unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua)) |

### Как это работает

1. Framework `unit_script.lua` при `UnitCreated` создаёт окружение скрипта и вызывает `script.Create()` в корутине ([`unit_script.lua#L540`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L540)).
2. `Move(...)` вызывает `Spring.UnitScript.Move`, который запускает анимацию для активного unit script.
3. `WaitForMove` проверяет `Spring.UnitScript.NeedsWait` (обёртка framework) и при необходимости делает `coroutine.yield()`; движок вызывает `MoveFinished`, framework возобновляет корутину.
4. `script.Create`, `script.AimWeapon`, `script.Killed` framework оборачивает в потоки автоматически; `StartBuilding`/`StopBuilding` также входят в `thread_wrap` ([`unit_script.lua#L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L47)).

### Без framework: `Spring.UnitScript.CreateScript`

Если вы не используете `unit_script.lua`, можно создать скрипт из synced-гаджета в `UnitCreated`:

```lua
function gadget:UnitCreated(unitID, unitDefID, unitTeam)
    local ud = UnitDefs[unitDefID]
    if not ud or ud.name ~= "hatch_unit" then
        return
    end
    local pieces = Spring.GetUnitPieceMap(unitID)
    local hatchID = pieces and pieces.hatch
    if not hatchID then
        return
    end

    Spring.UnitScript.CreateScript(unitID, {
        Create = function()
            Spring.UnitScript.Move(hatchID, 2, 4, 0)
        end,
        MoveFinished = function(piece, axis)
            -- вызывается движком при завершении анимации
        end,
    })
    -- Движок НЕ вызывает Create автоматически: вызовите вручную.
    Spring.UnitScript.CallAsUnit(unitID, function()
        Spring.UnitScript.Move(hatchID, 2, 4, 0)
    end)
end
```

Низкоуровневый `Spring.UnitScript.WaitForMove(piece, axis)` — это **не** yield, а проверка `NeedsWait`: без собственного планировщика корутин не получится дождаться окончания анимации. Подробнее — [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md).

### Скрытие/показ части

Если нужно просто показать или скрыть часть (без движения), используйте:

```lua
Spring.SetUnitPieceVisible(unitID, pieceIndex, false) -- synced
-- или в Lua unit script:
-- Hide(piece); Show(piece)
```

`Spring.SetUnitPieceVisible(unitID, pieceIndex, visible)` — synced-функция ([`LuaSyncedCtrl.cpp#L3949`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3949)).

## Ограничения

- `piece("name")` бросает ошибку, если части с таким именем нет; проверяйте имена в модели (S3O/3DO) заранее.
- `Move`/`Turn` работают относительно rest-позиции/rest-угла piece; координаты не мировые, а локальные относительно родителя.
- `Spring.SetUnitPieceMatrix` в `2026.11.11` не сохраняет переданную матрицу (только выставляет `blockScriptAnims` в `LocalModelPiece::SetPieceSpaceMatrix`); для анимаций используйте LUS/COB. См. [rotate-turret.md](rotate-turret.md).
- Не вызывайте `Spring.UnitScript.Move` вне call-in'а активного скрипта без `CallAsUnit`: без `activeScript` функция ничего не делает.

## Связанные разделы

- [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md) · [../animations/model-pieces.md](../animations/model-pieces.md) · [../models/model-pieces.md](../models/model-pieces.md)
- [rotate-turret.md](rotate-turret.md) · [../lua-api/namespaces/spring-unitscript.md](../lua-api/namespaces/spring-unitscript.md)
