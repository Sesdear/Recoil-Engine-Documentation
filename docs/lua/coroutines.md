# Корутины в Lua и Recoil

## Базовые корутины Lua 5.1

Библиотека `coroutine` открывается вместе с базовой библиотекой (`luaopen_base` вызывает `luaL_register(L, "coroutine", co_funcs)`) и доступна во всех контекстах Recoil, включая synced. [VERIFIED_SOURCE] ([lbaselib.cpp:629-676](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L629), [LuaLibs.cpp:23-35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L23))

| Функция | Назначение |
|---|---|
| `coroutine.create(f)` | Создать корутину; `f` должна быть Lua-функцией (не C). [VERIFIED_SOURCE] ([lbaselib.cpp:600-607](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L600)) |
| `coroutine.resume(co, ...)` | Запустить/продолжить; возвращает `true, ...` либо `false, err`. [VERIFIED_SOURCE] ([lbaselib.cpp:567-582](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L567)) |
| `coroutine.yield(...)` | Приостановить корутину и вернуть значения вызывающему `resume`. [VERIFIED_SOURCE] ([lbaselib.cpp:617-619](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L617)) |
| `coroutine.wrap(f)` | Обёртка-функция; ошибки пробрасываются как исключения. [VERIFIED_SOURCE] ([lbaselib.cpp:585-614](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L585)) |
| `coroutine.status(co)` | `"running"`, `"suspended"`, `"normal"`, `"dead"`. [VERIFIED_SOURCE] ([lbaselib.cpp:506-539](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L506)) |
| `coroutine.running()` | Текущая корутина или `nil` в главном потоке. [VERIFIED_SOURCE] ([lbaselib.cpp:622-626](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L622)) |

```lua
local co = coroutine.create(function(a, b)
  local sum = a + b
  local x = coroutine.yield(sum)
  return sum * x
end)

local ok1, sum = coroutine.resume(co, 2, 3)   -- true, 5
local ok2, res = coroutine.resume(co, 10)     -- true, 50
print(coroutine.status(co))                   -- "dead"
```

### Ограничения Lua 5.1

- **Yield через C-границу запрещён**: `lua_yield` бросает ошибку `"attempt to yield across metamethod/C-call boundary"`, если есть вложенные C-вызовы (`L->nCcalls > L->baseCcalls`). [VERIFIED_SOURCE] ([ldo.cpp:444-452](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ldo.cpp#L444))
- `resume` из мёртвой/запущенной корутины возвращает `false, "cannot resume ... coroutine"`. [VERIFIED_SOURCE] ([lbaselib.cpp:546-549](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L546))
- Корутина — это `thread`; как тип она не копируется между контекстами `CopyData`/`SYNCED`/`SendToUnsynced` и не должна использоваться как межконтекстный объект. [VERIFIED_SOURCE] ([LuaUtils.cpp:87-90](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L87), [LuaHandleSynced.cpp:2043-2056](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2043))
- Движок **не имеет собственного планировщика корутин** для гаджетов/виджетов: если вы сделать `coroutine.yield`, возобновлять её должен ваш код (например, из `GameFrame` или `DelayByFrames`). Исключение — штатный фреймворк Lua unit scripts, описанный ниже. [VERIFIED_SOURCE] ([LuaHandle.cpp:4514-4547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4514), [unit_script.lua:321-360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L321))

## Корутины в Lua Unit Scripts

Штатный фреймворк unit-скриптов (`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`) построен на корутинах. Он работает только в synced-части (`if (not gadgetHandler:IsSyncedCode()) then return false end`) и использует локальные ссылки на `coroutine.create/resume/yield/running`. [VERIFIED_SOURCE] ([unit_script.lua:26-41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L26), [unit_script.lua:108-111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L108))

### Как устроен поток unit-скрипта

```mermaid
sequenceDiagram
    participant U as Юнит (CUnitScript)
    participant G as unit_script.lua (Lua synced)
    participant Co as coroutine
    U->>G: call-in (например, StartBuilding)
    G->>Co: StartThread(wrapped call-in)
    Co-->>G: выполняется до WaitForTurn/Sleep
    G->>G: co_yield(), поток сохраняется в waitingForTurn/sleepers
    U->>G: AnimFinished -> TurnFinished(piece, axis)
    G->>Co: WakeUp -> co_resume()
    Co-->>G: продолжение после WaitForTurn
    G-->>U: завершение call-in / вызовы Spring.UnitScript.*
```

1. **Обёртка call-in'ов в потоки.** Список `thread_wrap` перечисляет call-in'ы, которые оборачиваются в `StartThread`; `AimWeapon`, `AimShield` и `Killed` оборачиваются всегда отдельными функциями `Wrap_AimWeapon`, `Wrap_AimShield`, `Wrap_Killed`. [VERIFIED_SOURCE] ([unit_script.lua:44-78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L44), [unit_script.lua:586-656](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L586))
2. **`Spring.UnitScript.StartThread(fun, ...)`** создаёт корутину, регистрирует её в `activeUnit.threads` (weak-таблица), наследует `signal_mask` и сразу вызывает `WakeUp`/`co_resume`. [VERIFIED_SOURCE] ([unit_script.lua:385-406](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L385))
3. **`Spring.UnitScript.WaitForMove/Turn/Scale`** сначала спрашивают движок `sp_WaitForMove(piece, axis)` (C-функция проверяет, есть ли активная анимация через `CUnitScript::NeedsWait`); если да — кладут текущий поток в `waitingForTurn`/`waitingForMove`/`waitingForScale` и делают `coroutine.yield()`. [VERIFIED_SOURCE] ([unit_script.lua:321-360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L321), [LuaUnitScript.cpp:1798-1827](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1798), [UnitScript.cpp:863-888](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L863))
4. **Возобновление по анимации.** Движок при завершении анимации вызывает call-in `TurnFinished(piece, axis)`, `MoveFinished(piece, axis)` или `ScaleFinished(piece)` у unit script. Фреймворк подставляет свои `MoveFinished`, `TurnFinished`, `ScaleFinished` в таблицу callin'ов; они вызывают `AnimFinished` → `WakeUp` для ожидающих потоков. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:931-944](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L931), [unit_script.lua:265-301](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L265))
5. **`Spring.UnitScript.Sleep(milliseconds)`** переводит поток в `sleepers[frame]` и делает `yield`; будит его `gadget:GameFrame` в кадре `floor(ms/33) + GetGameFrame()` (минимум 1 кадр). [VERIFIED_SOURCE] ([unit_script.lua:363-381](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L363), [unit_script.lua:813-842](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L813))
6. **`Signal(mask)` / `SetSignalMask(mask)`** управляют маской потока и удаляют ожидающие потоки из контейнеров (`waitingFor*`, `sleepers`); `Destroy` удаляет потоки юнита из контейнеров и `units[unitID]`. [VERIFIED_SOURCE] ([unit_script.lua:227-239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L227), [unit_script.lua:416-441](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L416))

### Важные ограничения и риски

- **Порядок обхода потоков**. Комментарий в `unit_script.lua` предупреждает: потоки индексируются объектом-корутиной, и неаккуратная итерация по ним **может вызвать desync**; итерация по `threads`/`pairs` должна быть детерминированной или использоваться только для удаления. [VERIFIED_SOURCE] ([unit_script.lua:155-176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L155))
- **Yield нельзя делать где попало**. Вызов `WaitForTurn`/`Sleep` вне корутины unit-скрипта (например, из обычного synced-гаджета) или внутри C-вызова, не допускающего yield, приведёт к ошибке `attempt to yield ...` либо `not in a thread`. [VERIFIED_SOURCE] ([ldo.cpp:444-452](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ldo.cpp#L444), [unit_script.lua:330-330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L330))
- **Ошибка в потоке**. `WakeUp` при ошибке `co_resume` логирует ошибку и traceback, затем вызывает `thread.onerror` (если задан). `Wrap_Killed` задаёт `SetOnError(sp_SetDeathScriptFinished)`, чтобы юнит не остался «зомби» без завершения death script. [VERIFIED_SOURCE] ([unit_script.lua:241-263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L241), [unit_script.lua:631-646](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L631))
- **Корутины не сохраняются в savegame как потоки**. В `CLuaUnitScript` сохраняются только `scriptIndex`/`scriptNames` (см. комментарий в `LuaUnitScript.cpp` о creg), активные потоки фреймворка не сериализуются; после загрузки сейва unit_script начинает с чистого состояния. [PARTIAL] ([LuaUnitScript.cpp:30-45](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L30), [LuaUnitScript.cpp:66-82](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L66))
- **Не используйте корутины для synced-логики вне unit scripts без планировщика**: если вы создали корутину в гаджете, движок сам её не возобновит. Возобновляйте её вручную из `GameFrame` или другого call-in'а; помните о детерминизме (никаких `pairs`, случайных чисел без `math.random` synced-обёртки и т.д.). [VERIFIED_SOURCE] ([LuaHandle.cpp:686-707](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L686), [LuaHandleSynced.cpp:1905-1952](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1905))

### Пример управляемой корутины в гаджете

```lua
local tasks = {}

local function addTask(fn)
  tasks[#tasks + 1] = { co = coroutine.create(fn) }
end

function gadget:GameFrame(frame)
  local i = 1
  while i <= #tasks do
    local task = tasks[i]
    local ok, err = coroutine.resume(task.co)
    if not ok then
      Spring.Log("example", LOG.ERROR, "task error:", err)
      table.remove(tasks, i)
    elseif coroutine.status(task.co) == "dead" then
      table.remove(tasks, i)
    else
      i = i + 1
    end
  end
end
```

Аргументы корутине можно передать через замыкание (`addTask(function() return worker(a, b) end)`) либо через `coroutine.resume(task.co, unpack(task.args))`, помня, что в Lua 5.1 используется глобальный `unpack`, а не `table.unpack`.

## См. также

- [unit-scripts.md](unit-scripts.md) — API `Spring.UnitScript` и таблица call-in'ов.
- [memory-gc.md](memory-gc.md) — слабые таблицы и удержание потоков.
- [synced-vs-unsynced.md](synced-vs-unsynced.md) — детерминизм в synced.
