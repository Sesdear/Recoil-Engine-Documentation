# Потоки, ожидания и сигналы

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`CobEngine.cpp/.h`, `CobThread.cpp/.h`, `CobInstance.cpp/.h`, `LuaUnitScript.cpp`, `UnitScript.cpp`, `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`).

Unit Scripts — событийно-управляемые программы. Вызов call-in'а может запустить длительную анимацию и несколько потоков. В Recoil Engine `2026.11.11` потоки COB и Lua-скриптов устроены по-разному, хотя набор операций (`Sleep`, `WaitForTurn/Move/Scale`, `Signal`) похож.

## Коротко для практики

- В **Lua** (с `unit_script.lua`) `Sleep`/`WaitFor*` можно вызывать только внутри корутины: в `Create`, в `thread_wrap`-call-in'ах (`FireWeapon`, `TransportDrop`, ...), в `AimWeapon`/`AimShield`/`Killed` или в функциях, запущенных `StartThread`. В синхронных call-in'ах (`StartMoving`, `Activate`, `Shot`) они дадут ошибку yield.
- `StartThread` в Lua запускает корутину **немедленно**; COB `START` откладывает запуск до следующего тика.
- `Signal(mask)` в Lua убирает ожидающие потоки из контейнеров `sleepers`/`waitingFor*`; он не прерывает уже выполняющийся поток. В COB `SIGNAL` помечает поток `Dead`.
- Маска сигнала наследуется новыми потоками (`SetSignalMask`/`SET_SIGNAL_MASK`).

Пример Lua-шаблона «долгоживущий поток + сигнал»:

```lua
local SIG_LOOP = 1

local function loop()
    SetSignalMask(SIG_LOOP)
    while true do
        -- сделать что-то
        Sleep(250)
    end
end

function script.Create()
    StartThread(loop)
end

function script.Deactivate()
    Signal(SIG_LOOP) -- поток будет удалён из sleepers при следующем Signal
end
```

## COB: `CCobEngine` и `CCobThread`

`CCobThread` — поток стековой VM с состояниями `Init`, `Run`, `Sleep`, `Dead`, `WaitTurn`, `WaitMove`, `WaitScale`. Поток исполняется в главном (симуляционном) потоке; планировщик `CCobEngine`:

```mermaid
flowchart TD
  T[CCobEngine::Tick deltaTime] --> R[TickRunningThreads]
  R --> P1[ProcessQueuedThreads]
  P1 --> S[WakeSleepingThreads: wakeTime < currentTime]
  S --> P2[ProcessQueuedThreads]
  P2 --> X[swap running/waiting]
```

- `currentTime += deltaTime` (мс); `TickRunningThreads` тикает все потоки из `runningThreadIDs` (список текущего кадра).
- Поток, сделавший `SLEEP`, переходит в `Sleep` и попадает в приоритетную очередь `sleepingThreadIDs` с `wakeTime = currentTime + duration`; `WakeSleepingThreads` будит потоки с `wakeTime < currentTime` (то есть не раньше следующего тика; гарантирован минимум один тик сна).
- Поток, сделавший `START`, создаёт новый `CCobThread`, копирует в него аргументы с родительского стека (`InitStack`), наследует `signalMask` и попадает в отложенный список `tickAddedThreads`; фактически добавляется после текущего тика (`ProcessQueuedThreads`). **`START` не запускает новый поток немедленно.**
- `WAIT_TURN`, `WAIT_MOVE`, `WAIT_SCALE`: если `CUnitScript::NeedsWait(type, piece, axis)` истинно, поток переходит в `WaitTurn`/`WaitMove`/`WaitScale` и сохраняет `waitPiece`/`waitAxis`, возвращая управление планировщику. Когда анимация части завершается, `CCobInstance::AnimFinished` вызывает `CCobThread::AnimFinished(type, piece, axis)`; поток с совпавшими `waitPiece`/`waitAxis` переводится в `Run` и ставится в очередь на следующий кадр. Если анимации нет, `WAIT_*` не блокирует поток.
- `SIGNAL mask`: `CCobInstance::Signal(mask)` перебирает потоки экземпляра; если `(signalMask & mask) != 0`, поток помечается `Dead` и ставится на удаление. `SET_SIGNAL_MASK mask` меняет маску текущего потока. Маска наследуется новыми потоками при `START`; `CCobInstance::Signal` убивает в том числе потоки, ожидающие анимацию или сон.
- Вызов call-in'а из C++ (`CCobInstance::RealCall`) создаёт временный поток: если он завершается за один `Tick()` (например, без `SLEEP`/`WAIT_*`/`START`-ожиданий), результат/возвращаемые аргументы сразу доступны; если поток остался жив (ушёл в сон/ожидание), он добавляется в `CCobEngine`. Специальные call-in'ы с возвратом (`Killed`, `AimWeaponN`, `AimShieldN`) используют callback (`CBKilled`, `CBAimWeapon`, `CBAimShield`); callback вызывается при завершении потока (даже если тело функции отсутствует, с `retCode = -1`).
- `CCobThread::Stop()` при завершении потока вызывает callback и удаляет поток из списка экземпляра.

### `START`/`SIGNAL`/`WAIT` в COB-байткоде

Соответствующие опкоды — `START` (`0x10061000`), `SLEEP` (`0x10013000`), `WAIT_TURN`/`WAIT_MOVE`/`WAIT_SCALE`, `SIGNAL` (`0x10067000`), `SET_SIGNAL_MASK` (`0x10068000`).

## Lua: `unit_script.lua` и корутины

Низкоуровневый `CLuaUnitScript` **не реализует** приостановку Lua-потока: `WaitForTurn/Move/Scale` — обычные функции, возвращающие boolean «нужно ли ждать»; движок вызывает `MoveFinished`/`TurnFinished`/`ScaleFinished` как обычные call-in'ы. Вся кооперативная многозадачность Lua Unit Scripts находится в гаджете `unit_script.lua`.

### Данные framework

Для каждого юнита `units[unitID]` содержит:

- `env` — окружение скрипта (глобальные переменные юнита);
- `threads` — **weak-таблица** `[coroutine] = threadInfo` (сборщик мусора освобождает завершённые потоки);
- `waitingForMove`, `waitingForTurn`, `waitingForScale` — таблицы ожидающих потоков по ключу `piece*3 + axis` (для scale — `piece`), где индексы 1-based Lua-скрипта;
- `threadInfo` = `{ thread = coroutine, signal_mask = number, unitID = number, onerror = function? }`;
- `thread.container` — ссылка на таблицу (waiter/sleepers), из которой поток нужно удалить при `Signal`.

`thread_wrap`-call-in'ы (`RockUnit`, `Falling`, `Landed`, `BeginTransport`, `TransportPickup`, `StartUnload`, `EndTransport`, `TransportDrop`, `StartBuilding`, `StopBuilding`, `FireWeapon`) при вызове запускают `StartThread(fun, ...)`; `AimWeapon`, `AimShield`, `Killed` оборачиваются отдельно; `Create` запускается framework'ом после регистрации скрипта.

### Операции

- `Spring.UnitScript.Sleep(milliseconds)`: вычисляет `frame = currentGameFrame + max(1, floor(ms / 33))`, кладёт текущий поток в `sleepers[frame]` и делает `coroutine.yield()`. `gadget:GameFrame` будит потоки этого кадра в обратном порядке (LIFO), вызывая `WakeUp`; ошибки логируются с `debug.traceback`.
- `Spring.UnitScript.WaitForMove/Turn/Scale`: вызывает движковую `sp_WaitFor*`; если она вернула `true`, кладёт поток в `waitingFor*` и делает `yield`. `MoveFinished`/`TurnFinished`/`ScaleFinished` framework'а вызывают `AnimFinished`, который забирает все потоки из соответствующей ячейки и возобновляет их.
- `Spring.UnitScript.StartThread(fun, ...)`: создаёт корутину, наследует `signal_mask` от текущего потока (если есть) и **немедленно** возобновляет её через `WakeUp`. В отличие от COB `START`, выполнение начинается сразу в том же кадре.
- `Spring.UnitScript.Signal(mask)`: если `mask` — число, удаляет из контейнеров (`sleeping`/`waitingFor*`) потоки, у которых `signal_mask & mask != 0`; если `mask` — не число, удаляет потоки с `signal_mask == mask`. **`Signal` не прерывает выполняющийся поток и не меняет состояние корутины**: он лишь убирает ссылку из контейнера, после чего поток может быть собран GC, если на него больше нет ссылок. Поток, не находящийся в контейнере (например, уже готовый к запуску/выполняющийся), сигналом не затрагивается.
- `Spring.UnitScript.SetSignalMask(mask)`: задаёт `signal_mask` текущему потоку; `mask` по умолчанию 0.
- `SetOnError` — **локальная** функция framework (не экспортируется в `Spring.UnitScript`); используется в `Wrap_Killed`, чтобы при ошибке в `Killed` всё равно вызвать `SetDeathScriptFinished`.
- `Spring.UnitScript.GetScriptEnv(unitID)` возвращает `env` юнита; `GetLongestReloadTime(unitID)` — максимальное `reloadTime` среди оружий (до 32, в миллисекундах).

### Важные следствия

1. `WaitForTurn/Move/Scale` укорачивают выполнение только при наличии активной анимации; если анимация уже завершена или `speed=0`, ожидания не будет.
2. В `Signal` нельзя передавать таблицу как «сигнал»: строковые/табличные маски сравниваются на точное равенство `signal_mask == mask`; для числовых масок используется побитовая проверка `bit_and`. Для обычной практики используйте целые числа (`SIGNAL_*`/`SetSignalMask(1)`, `Signal(1)`).
3. Потоки framework кооперативны: `Sleep` и `WaitFor*` — единственные точки добровольной отдачи управления в стандартном API. Бесконечный цикл без `Sleep`/`WaitFor*`/`yield` блокирует симуляцию.
4. Низкоуровневый `Spring.UnitScript.CreateScript` без framework не даёт `Sleep`, `StartThread`, `Signal`, `WaitFor*`-приостановки; все эти функции — часть `unit_script.lua`.
5. `WakeUp` передаёт результаты `coroutine.resume` в `thread` и логирует ошибки через `Spring.Log(LOG_ERROR)` с traceback; после ошибки поток остаётся завершённым.
6. `ThreadCallback` COB и `Wrap_Killed` Lua различаются: в Lua framework `Killed` всегда обёрнут в поток и по завершении (в том числе при ошибке) вызывает `SetDeathScriptFinished`. В COB возврат `Killed` должен быть числом; без `return` `retCode = -1` — обломок не создаётся.

## Сравнение

| Аспект | COB | Lua (`unit_script.lua`) |
| --- | --- | --- |
| Единица планирования | `CCobThread` (VM-поток) | Корутина Lua (`thread_info`) |
| `START` / `StartThread` | Откладывается до следующего тика/`ProcessQueuedThreads` | Запускается немедленно |
| `SLEEP` / `Sleep` | `wakeTime = currentTime + ms` в priority queue | `frame = currentFrame + max(1, floor(ms/33))`, LIFO в `GameFrame` |
| `WAIT_*` / `WaitFor*` | Машинные инструкции, состояние `Wait*` до `AnimFinished` | `yield` в контейнере, возобновление из `*Finished` |
| `SIGNAL` / `Signal` | Помечает поток `Dead`, удаляет движком | Удаляет из контейнера; корутина не возобновляется автоматически |
| Маска сигнала | `signalMask` наследуется при `START` | `signal_mask` наследуется при `StartThread` |
| Завершение call-in'а | `RealCall` возвращает результат, если поток умер; иначе продолжает в движке | Обычный вызов Lua-функции; потоки framework независимы |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `attempt to yield` | `Sleep`/`WaitFor*` в синхронном call-in'е (`StartMoving`) | Использовать `StartThread` или `Create`/`thread_wrap` |
| `Signal` не останавливает поток | Поток выполняется или не находится в контейнере; маска не совпадает | Дать потоку ждать (`Sleep`/`WaitFor*`) с нужной маской; проверить `SetSignalMask` |
| Поток «навсегда» остался в памяти | Ссылка в `threads`/контейнере не удалена, корутина крутится | Использовать `Signal` для ожидающих потоков; не держать бесконечный цикл без ожиданий |
| Игра зависла | Бесконечный цикл без `Sleep`/`WaitFor*` | Добавить точку отдачи управления |
| В `Signal` передан не тот тип маски | Строки/таблицы сравниваются на равенство, числа — побитово | Использовать целые числа для масок |
| COB-поток не стартует сразу | `START` откладывает запуск | Не рассчитывать на немедленный запуск; учитывать тик |

## Связанные разделы

- [Анимации: обзор](index.md)
- [Lua Unit Scripts](lua-unit-scripts.md)
- [COB и BOS](cob-bos.md)
- [Call-in'ы](events-callins.md)
- [Производительность](performance.md)

## Следующий шаг

Оптимизируйте скрипты: [Производительность Unit Scripts](performance.md).

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Scripts/CobEngine.cpp#L40-L210`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobEngine.cpp#L40)
    - [`rts/Sim/Units/Scripts/CobThread.cpp#L140-L280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobThread.cpp#L140), [`CobThread.cpp#L259-L271`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobThread.cpp#L259), [`CobThread.cpp#L372-L388`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobThread.cpp#L372), [`CobThread.cpp#L532-L541`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobThread.cpp#L532), [`CobThread.cpp#L631-L662`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobThread.cpp#L631), [`CobThread.cpp#L770-L855`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobThread.cpp#L770)
    - [`rts/Sim/Units/Scripts/CobInstance.cpp#L560-L700`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.cpp#L560), [`CobInstance.cpp#L744-L770`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.cpp#L744), [`CobInstance.cpp#L221-L233`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.cpp#L221)
    - [`rts/Sim/Units/Scripts/CobOpCodes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobOpCodes.h#L10), [`rts/Sim/Units/Scripts/CobThread.h#L42`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobThread.h#L42)
    - [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L90-L450`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L90), [`unit_script.lua#L155-L180`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L155)
    - Статус `VERIFIED_SOURCE`; пример Lua — иллюстративный (`DOCUMENTED`).
