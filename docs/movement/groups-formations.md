# Групповые приказы и формации

Источники: `rts/Game/SelectedUnitsAI.cpp/.h`, `rts/Game/SelectedUnitsHandler.cpp`, `rts/Game/UI/Groups/Group.h`, `rts/Sim/MoveTypes/MoveType.h`, `rts/Sim/Units/Unit.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Главное

**В Recoil Engine нет постоянной «formation AI»/строевого контроллера.** Всё, что называется формацией, — это одноразовая раскладка команд в момент выдачи группового приказа в `CSelectedUnitsHandlerAI::MakeFormationFrontOrder` ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L130-L245), [SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L325-L484)). Дальше каждый юнит идёт своим обычным MoveType; удержание строя не поддерживается (`UNSUPPORTED` нативно).

«Группы» (`CGroup`) — это только поименованные наборы юнитов по номеру (горячие клавиши), без формационной логики: `CGroup` хранит `id`, `ghIndex` и `unordered_set<int> units` ([Group.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/Groups/Group.h#L20-L60)); `SelectGroup(num)` просто выделяет все юниты группы ([SelectedUnitsHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.cpp#L489-L504)). `VERIFIED_SOURCE`.

## Обработка группового приказа (`GiveCommandNet`)

`CSelectedUnitsHandlerAI::GiveCommandNet(Command& c, int playerNum)` — синхронизированный обработчик сетевых приказов выделенных игроком юнитов ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L88-L271)).

### Один выделенный юнит

Если `numSelectedUnits == 1`: `SetUnitWantedMaxSpeedNet(unit)` (если команда требует скорости, т.е. не `STOP/WAIT/SELFD/FIRE_STATE/MOVE_STATE/ONOFF/REPEAT`) → `unit->commandAI->GiveCommand(c, playerNum, true, false)` ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L107-L128)). Никаких формаций.

### Несколько юнитов: модификаторы CTRL/ALT

Порядок веток в `GiveCommandNet`:

| Команда (условие в коде) | Модификаторы | Поведение |
|---|---|---|
| `CMD_MOVE` или `CMD_FIGHT` с `numParams == 6` (координаты + вторая точка фронта) | любые; `CTRL` = group speed, `SHIFT` = очередь | Вызывается `MakeFormationFrontOrder(&c, playerNum)` (фронт); при `CTRL` предварительно `SetUnitGroupWantedMaxSpeedNet` (медленнейший юнит), иначе `SetUnitWantedMaxSpeedNet` ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L145-L170)) |
| `CMD_MOVE` с `opts & ALT_KEY` (если не попал в ветку выше) | `ALT`; `ALT+CTRL` = group speed | **Group Front**: фронт строится перпендикулярно направлению `groupCenterCoor → target`; `sideDir = frontDir.cross(Up)`, `length = 100 + sqrt(n)*32`; в команду добавляется вторая точка `pos + sideDir * length`, затем `MakeFormationFrontOrder` ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L172-L209)) |
| `CMD_MOVE`/`CMD_PATROL`/`CMD_FIGHT` с `CONTROL_KEY` (для остальных случаев, включая `CTRL` и `ALT+CTRL`) | `CTRL` = group speed; `ALT+CTRL` = без выравнивания скорости | **Group Locked**: каждому юниту destination сдвигается на `unit.midPos - groupCenterCoor` (или `LastQueuePosition(unit)` при `SHIFT`), т.е. сохраняются относительные позиции; при `groupSpeed` (нет `ALT`) — `maxWantedSpeed = groupMinMaxSpeed` ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L211-L245)) |
| Любая другая (без специальных модификаторов, включая `CMD_PATROL`/`CMD_FIGHT` без `CTRL`) | — | Каждому юниту `GiveCommand` как есть; `SetUnitWantedMaxSpeedNet` (индивидуальная скорость), кроме команд из `MayRequireSetMaxSpeedCommand` (`STOP/WAIT/SELFD/FIRE_STATE/MOVE_STATE/ONOFF/REPEAT`) ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L246-L270)) |

> В коде `ALT`-ветка `CMD_MOVE` проверяет `cmdID == CMD_MOVE && (c.GetOpts() & ALT_KEY)` **без** проверки `numParams == 6`; но если команда `CMD_MOVE` имеет 6 параметров, она перехватывается первой веткой. `CTRL+ALT` для `CMD_PATROL`/`CMD_FIGHT` без 6 параметров означает «Group Locked» без выравнивания скорости, а не «фронт» (`фронт` строится только для `CMD_MOVE`/`CMD_FIGHT` с 6 параметрами или `CMD_MOVE` с `ALT`). `VERIFIED_SOURCE`.

### Скорость группы и `useWantedSpeed`

- `CalculateGroupData(playerNum, queueing)` ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L274-L322)):
  - Считает `groupCenterCoor` — среднее позиций **мобильных** юнитов (тех, у кого `moveType->UseWantedSpeed(false) == true`), иначе всех; `groupSumLength` — сумма `(xsize+zsize)*0.5`; `groupAvgLength = groupSumLength / n`; `groupMinMaxSpeed = min(moveType->GetMaxSpeed())` среди мобильных.
  - `LastQueuePosition(unit)` используется при `SHIFT` (позиция последней точки очереди).
- `SetUnitWantedMaxSpeedNet(unit)` — если `UseWantedSpeed(false)`: `SetWantedMaxSpeed(GetMaxSpeed())` (индивидуальная скорость).
- `SetUnitGroupWantedMaxSpeedNet(unit)` — если `UseWantedSpeed(true)`: `SetWantedMaxSpeed(groupMinMaxSpeed)` (скорость самого медленного).
- `useWantedSpeed[0]` (индивидуальные) и `useWantedSpeed[1]` (формационные/групповые) объявлены в `AMoveType` и по умолчанию `true`; `CStaticMoveType` выставляет оба `false` ([MoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.h#L116-L118), [StaticMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StaticMoveType.cpp#L20-L23)). Lua может снять флаг: `Spring.MoveCtrl.SetGroundMoveTypeData(unitID, "useWantedSpeed[1]", false)` — тогда SelUnitsAI не будет менять `maxWantedSpeed` юнита ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L706-L721)).
- `GetMaxSpeed()` — текущий `maxSpeed` (может быть изменён Lua/`SetMaxSpeed`), а не `UnitDef.speed`.

## Как строится фронт (`MakeFormationFrontOrder`)

([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L325-L484))

1. `formationCenterPos = c->GetPos(0)`, `formationRightPos = c->GetPos(3)`. Это точки, переданные GUI при перетаскивании линии фронта (команда `CMD_MOVE` с 6 параметрами: `x,y,z, x2,y2,z2`).
2. Если `distance(center, right) < numSelectedUnits + 33` — фронт считается коротким, всем выдаётся обычная команда (`GiveCommand`).
3. `groupFrontLength = dist * 2`; если длина фронта больше суммарной ширины юнитов (`groupSumLength * 2 * SQUARE_SIZE`), вычисляется `groupAddedSpace = (frontLength - sumWidth) / (n - 1)` — дополнительный интервал между юнитами.
4. Направление фронта: `formationSideDir = (center - right)*XZ + Up * groupFrontLength * 0.5`.
5. `CreateUnitOrder(sortedUnitPairs, playerNum)`: для каждого юнита считается приоритет `value = ud->power / ud->health * range`, где `range = unit->maxRange` или `2000` для безоружных; `stable_sort` по возрастанию (слабые/дальнобойные — в тыл/по краям) ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L487-L511)).
6. Юниты группируются по одинаковому `value` в `sortedUnitGroups`; `MoveToPos` раскладывает точки вдоль `formationSideDir` с шагом `unitSize` и переносит строки при выходе за `groupFrontLength` ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L377-L451), [SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L514-L560)).
7. Для каждой строки типы юнитов перемешиваются (`mixedUnitTypes`, `unassignedUnits`) так, чтобы фланги не состояли только из артиллерии ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L410-L447)).
8. Затем для каждой позиции команды выбирается ближайший юнит того же типа (`unitDefId == mixedUnitTypes[i]`), и ему выдаётся команда через `commandAI->GiveCommand(command, playerNum, false, false)` ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L453-L483)).
9. Учитываются только юниты, которыми может управлять игрок; `CMD_FIGHT` с 6 параметрами обрабатывается так же, как move; `SelectAttackNet` для attack с 6/4 параметрами делает отдельную логику ([SelectedUnitsAI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L104-L105)).

Это одноразовая раскладка: после выдачи команд формация не контролируется, юниты могут обгонять друг друга/сталкиваться, а `MakeFormationFrontOrder` не знает о рельефе/препятствиях (`PARTIAL` по качеству строя; `VERIFIED_SOURCE` по отсутствию последующего контроля).

## Lua API и формации

- `Spring.GiveOrderArrayToUnitArray(unitIDs, commands[, pairwise])` ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6226-L6285)):
  - `pairwise == false` (default): всем юнитам выдаются все команды из `commands` (каждому — весь список).
  - `pairwise == true`: i-му юниту — i-я команда; если длины не равны, обрабатывается `min(units, commands)`.
  - Возвращает число юнитов, которым выданы команды; рекурсия запрещена глубже `MAX_CMD_RECURSION_DEPTH`.
  - **Не** создаёт формаций и не вызывает `CSelectedUnitsHandlerAI`; это просто рассылка `commandAI->GiveCommand(..., fromLua=true)`.
- `Spring.GiveOrderToUnit`, `Spring.GiveOrderToUnitMap`, `Spring.GiveOrderToUnitArray` — low-level выдача команд; `Spring.GiveOrderArrayToUnitArray` — пакетный вариант. Для групповой формации в Lua нужно самостоятельно рассчитать точки/смещения и выдать индивидуальные `CMD_MOVE` (например, через `pairwise=true` или `Spring.GiveOrderToUnit(unitID, CMD.MOVE, {x,y,z, opts})`).

### Пример: ручная раскладка группы по линии (иллюстрация, `PARTIAL`)

```lua
-- Выстроить выбранных юнитов в линию вдоль оси X с шагом 40 эльмов
local units = Spring.GetSelectedUnits()
local n = #units
if n == 0 then return end

-- Центр группы — среднее позиций юнитов
local sx, sy, sz = 0, 0, 0
for _, unitID in ipairs(units) do
    local x, y, z = Spring.GetUnitPosition(unitID)
    sx, sy, sz = sx + x, sy + y, sz + z
end
local cx, cy, cz = sx / n, sy / n, sz / n

local spacing = 40
local commands = {}
for i, unitID in ipairs(units) do
    local offset = (i - (n + 1) / 2) * spacing
    commands[i] = {
        id = CMD.MOVE,
        params = { cx + offset, cy, cz },
        opts = 0,
    }
end
Spring.GiveOrderArrayToUnitArray(units, commands, true) -- pairwise: i-й юнит получает i-ю команду
```

Пример иллюстративный и не запускался (`PARTIAL`).

## Ограничения

- Постоянного строя нет: после выполнения приказов юниты не сохраняют формацию. Для удержания строя нужен Lua-контроллер (пересчёт позиций в `GameFrame`, `Spring.GiveOrderToUnit`/`MoveCtrl`).
- Формации из GUI работают только для команд, приходящих через `CSelectedUnitsHandlerAI::GiveCommandNet` (с модификаторами клавиш и параметрами мыши); Lua-команды и AI-команды формаций не получают.
- `MakeFormationFrontOrder` не проверяет проходимость/рельеф и не учитывает столкновения при раскладке; при тесноте точки могут попадать на непроходимые клетки, и юниты будут перестраиваться/толкаться.
- Групповая скорость берётся по самому медленному юниту с `UseWantedSpeed(true)==true`, а не по `UnitDef.speed` (если Lua поменял `maxSpeed`, это повлияет на группу).
- `CGroup` — только выборка по номеру; `SetGroup`/`SelectGroup` не означают формацию ([Group.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/Groups/Group.h#L16-L60)).
