# Двигать / анимировать часть модели

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Spring.UnitScript` (`Move`/`Turn`/`WaitForMove`) и `unit_script.lua`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Открыть/закрыть люк, выдвинуть антенну, анимировать ствол или другую часть (piece) модели юнита в Lua-скрипте.

## Контекст

- Анимация частей выполняется в **synced Lua unit script** (`scripts/<unit>.lua` через `unit_script.lua` framework) или низкоуровневым `Spring.UnitScript` из synced-контекста (`LuaRules`/`LuaGaia`).
- В `LuaUI` этих функций нет.
- Части модели (piece) должны существовать в модели юнита; имена и иерархию можно посмотреть через `Spring.GetUnitPieceList(unitID)`/`GetUnitPieceMap(unitID)` ([`LuaSyncedRead.cpp#L9015`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9015), [`LuaSyncedRead.cpp#L9026`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9026)).
- Если у юнита в `UnitDef` указан `script = "hatch_unit.lua"`, а модель и фреймворк готовы, движок загрузит скрипт из `scripts/hatch_unit.lua` через `unit_script.lua`.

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

В `Create` люк закрывается (`SetHatch(false)`), при начале/окончании постройки открывается/закрывается, при наведении оружия (`AimWeapon`) люк открывается и скрипт сразу возвращает `true`; `Killed` возвращает `0` — без обломка.

## Проверка результата

1. Добавьте модель с частью, названной `hatch`, и укажите в `UnitDef` `script = "hatch_unit.lua"`. Подключите фреймворк `unit_script.lua` гаджетом (см. [../tutorials/03-first-weapon.md](../tutorials/03-first-weapon.md) и [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md)).
2. Запустите матч, создайте юнита и проверьте, что в `infolog.txt` есть `Loading unit script: ...` без ошибок.
3. При старте постройки/наведении оружия часть `hatch` должна плавно подниматься вверх на 4 элмо со скоростью 0.5 элмо/с; при остановке постройки — опускаться. Если части нет, в логе будет ошибка `piece not found`.
4. Для проверки иерархии можно в synced-гаджете временно вывести `Spring.GetUnitPieceList(unitID)` в лог.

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

1. Framework `unit_script.lua` при `UnitCreated` создаёт окружение скрипта и запускает `script.Create()` в корутине ([`unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L540)).
2. `Move(...)` вызывает `Spring.UnitScript.Move`, который запускает анимацию для активного unit script.
3. `WaitForMove` — обёртка framework `unit_script.lua` над движковой `Spring.UnitScript.WaitForMove`: если анимация ещё идёт, она ставит корутину в ожидание (`WaitForAnim`) и делает `coroutine.yield()`; движок вызывает `MoveFinished`, framework возобновляет корутину.
4. `script.Create`, `script.AimWeapon`, `script.Killed` framework оборачивает в потоки автоматически; `StartBuilding`/`StopBuilding` также входят в `thread_wrap` ([`unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L47)).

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

В этом примере `Create` определён в таблице call-in'ов, но движок его не вызывает; движение выполняется вручную через `CallAsUnit`. Низкоуровневый `Spring.UnitScript.WaitForMove(piece, axis)` — это **не** yield, а проверка `NeedsWait`: без собственного планировщика корутин не получится дождаться окончания анимации. Подробнее — [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md).

### Скрытие/показ части

Если нужно просто показать или скрыть часть (без движения), используйте:

```lua
Spring.SetUnitPieceVisible(unitID, pieceIndex, false) -- synced
-- или в Lua unit script:
-- Hide(piece); Show(piece)
```

`Spring.SetUnitPieceVisible(unitID, pieceIndex, visible)` — synced-функция ([`LuaSyncedCtrl.cpp#L3949`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3949)).

??? note "Внутреннее устройство движка (C++): Lua Unit Script и анимации"
    - `CLuaUnitScript::Move`/`Turn`/`Scale` (`LuaUnitScript.cpp` L1584–L1665) проверяют `activeScript`; при `speed == 0.0f` вызывают `activeScript->MoveNow/TurnNow/ScaleNow`, иначе `activeScript->Move/Turn/Scale` (добавляют `AnimInfo`). Скорость в `CUnitScript::TickMoveAnim/TickTurnAnim` делится на `tickRate = 1000 / deltaTime`, то есть задаётся в единицах в секунду; `MoveToward`/`TurnToward` двигают значение к `dest`.
    - `CLuaUnitScript::Create()` — no-op (`LuaUnitScript.cpp` L621–L626): движок не вызывает Lua-функцию `Create`; `unit_script.lua` сам запускает `callins.Create` в корутине после `Spring.UnitScript.CreateScript` (`unit_script.lua` L540+).
    - `CLuaUnitScript::WaitForMove`/`WaitForTurn` (`LuaUnitScript.cpp` L1817–L1850) вызывают `WaitForAnimation`, возвращая `script->NeedsWait(type, piece, axis)`; `unit_script.lua` оборачивает их в yield-функции, ожидающие `MoveFinished`/`TurnFinished`; `AnimFinished` (`LuaUnitScript.cpp` L931–L943) вызывает Lua call-in с `piece + 1, axis + 1`.
    - `CLuaUnitScript::CreateScript` (`LuaUnitScript.cpp` L1161–L1186) заменяет текущий скрипт юнита (включая COB), проверяет таблицу call-in'ов; `CallAsUnit` (`L1223+`) устанавливает `activeUnit`/`activeScript` на время вызова.
    - `SetUnitPieceVisible` (`LuaSyncedCtrl.cpp` L3949–L3975) вызывает `LocalModelPiece::SetScriptVisible`; `SetPieceVisibility` в `UnitScript` делает то же для активного скрипта.
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `piece not found: hatch` | В модели нет части с именем `hatch` или неверный регистр/имя | Проверьте `Spring.GetUnitPieceList(unitID)` и иерархию S3O/3DO; имя в `piece("...")` должно совпадать |
| Анимация не запускается | `script` не подключён, фреймворк не загружен или вызов `Move` вне активного скрипта | Проверьте `UnitDef.script`, гаджет `unit_script.lua` и `activeScript`; используйте `CallAsUnit` для ручного вызова |
| `script.Create()` не выполняется | Думаете, что движок вызовет `Create` автоматически при ручном `CreateScript` | При использовании `unit_script.lua` он вызывается фреймворком; без фреймворка вызовите код вручную/через `CallAsUnit` |
| `WaitForMove` сразу возвращает управление | Используется низкоуровневый `Spring.UnitScript.WaitForMove` без корутин-планировщика | Используйте framework `unit_script.lua` или собственную корутину с `MoveFinished` |
| Часть двигается не туда / в мировых координатах | `Move`/`Turn` работают относительно rest-позиции/угла piece в локальных координатах родителя | Задавайте `destination` как смещение/угол относительно rest; проверяйте иерархию частей |
| `SetUnitPieceMatrix` не вращает часть | В `2026.11.11` метод не сохраняет переданную матрицу | Для анимаций используйте LUS/COB; см. [rotate-turret.md](rotate-turret.md) |

## Ограничения

- `piece("name")` бросает ошибку, если части с таким именем нет; проверяйте имена в модели (S3O/3DO) заранее.
- `Move`/`Turn` работают относительно rest-позиции/rest-угла piece; координаты не мировые, а локальные относительно родителя.
- `Spring.SetUnitPieceMatrix` в `2026.11.11` не сохраняет переданную матрицу (только выставляет `blockScriptAnims` в `LocalModelPiece::SetPieceSpaceMatrix`); для анимаций используйте LUS/COB. См. [rotate-turret.md](rotate-turret.md).
- Не вызывайте `Spring.UnitScript.Move` вне call-in'а активного скрипта без `CallAsUnit`: без `activeScript` функция ничего не делает.

## Связанные разделы

- [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md) · [../animations/model-pieces.md](../animations/model-pieces.md) · [../models/model-pieces.md](../models/model-pieces.md)
- [rotate-turret.md](rotate-turret.md) · [../lua-api/namespaces/spring-unitscript.md](../lua-api/namespaces/spring-unitscript.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaSyncedRead.cpp` L9015–L9035; `rts/Lua/LuaSyncedCtrl.cpp` L3949–L3975; `rts/Sim/Units/Scripts/LuaUnitScript.cpp` L621–L626, L931–L943, L1161–L1240, L1584–L1665, L1817–L1850; `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua` L47, L385–L410, L540+; `cont/base/springcontent/gamedata/unit_script_header.lua`.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
