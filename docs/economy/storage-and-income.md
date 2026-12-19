# Склады, лимиты, переполнение и шаринг

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Описаны поля `CTeam`, логика `Team::SlowUpdate`, `ResourceExcess`, Lua API `SetTeamResource`/`AddTeamResource`/`UseTeamResource`/`ShareTeamResource`/`SetTeamShareLevel`.

## Склады команды

У каждой команды `CTeam` есть:
- `SResourcePack res` — текущие количества `metal`/`energy`;
- `SResourcePack resStorage` — максимальные вместимости; конструктор задаёт `(1000000, 1000000)`;
- `resShare` — порог автошаринга; по умолчанию `(0.99, 0.95)`;
- аккумуляторы `resIncome`, `resExpense`, `resPull`, `resSent`, `resReceived`, `resExcessThisFrame`, `resDelayedShare`, `resPrev*` ([`rts/Sim/Misc/Team.h#L68-L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.h#L68-L99), [`Team.cpp#L62-L76`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L62-L76), `VERIFIED_SOURCE`).

Вместимость складов складывается из зданий:

- при завершении постройки `CUnit::FinishedBuilding` вызывает `SetStorage(unitDef->storage)` (`metalStorage`/`energyStorage`) ([`Unit.cpp#L429-L453`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L429-L453), [`Unit.cpp#L2235-L2241`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2235-L2241));
- `SetStorage` снимает старый вклад из `resStorage` команды, меняет `unit->storage` и добавляет новый вклад;
- превращение в нанофрейм (`TurnIntoNanoframe`) и уничтожение юнита обнуляют вклад (`SetStorage(0.0f)`) ([`Unit.cpp#L2054-L2062`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2054-L2062), [`Unit.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L137));
- при передаче/захвате юнита (`ChangeTeam`) вклад в хранилище переносится между командами, если юнит не `beingBuilt` ([`Unit.cpp#L1641-L1642`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1641-L1642), `VERIFIED_SOURCE`).

Lua-управление складом:

| API | Поведение | Статус |
|---|---|---|
| `Spring.SetTeamResource(teamID, "ms"\|"metalStorage", value)` | Устанавливает `resStorage.metal = value` и зажимает `res.metal` до нового лимита | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L1329-L1370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1329-L1370) |
| `Spring.SetTeamResource(teamID, "es"\|"energyStorage", value)` | То же для энергии | `VERIFIED_SOURCE` там же |
| `Spring.SetUnitStorage(unitID, "m"\|"e"\|table, value)` | Меняет `unit->storage` через `SetStorage`; вклад команды пересчитывается | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L2287-L2316`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2287-L2316) |
| `Spring.GetUnitStorage(unitID)` | Возвращает `metalStorage, energyStorage` юнита | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4305-L4318`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4305-L4318) |
| `Spring.SetUnitHarvestStorage(unitID, metal?, maxMetal?, energy?, maxEnergy?)` | Меняет персональный буфер `harvested`/`harvestStorage` (см. ниже) | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L3228-L3245`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3228-L3245) |
| `Spring.GetUnitHarvestStorage(unitID)` | Возвращает 4 значения: `storedMetal, maxStoredMetal, storedEnergy, maxStoredEnergy` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4852-L4874`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4852-L4874) |

### Персональный `harvestStorage` юнита

`UnitDef` поддерживает `harvestMetalStorage`/`harvestStorage` и `harvestEnergyStorage` ([`UnitDef.cpp#L296-L303`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L296-L303), `VERIFIED_SOURCE`). Если буфер не пуст, `CUnit::IssueResourceOrder` складывает возвращённые/собранные ресурсы в `unit->harvested`, ограничивая `harvestStorage`, и вызывает `UnitHarvestStorageFull` ([`Unit.cpp#L2273-L2368`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2273-L2368), `VERIFIED_SOURCE`). Это низкоуровневый механизм для «передвижных шахт/сборщиков»: движок не перекладывает `harvested` в командный склад автоматически; это должна делать игра через Lua (`Spring.GetUnitHarvestStorage`, `Spring.AddUnitResource`/`SetUnitResource`-подобную логику или `IssueResourceOrder` через реклейм). Обычные юниты с пустым `harvestStorage` пишут напрямую в `CTeam::res`.

## Переполнение и `ResourceExcess`

`CTeam::AddResources` добавляет ресурс, учитывает `resIncome`, затем зажимает `res` до `resStorage`; разница накапливается в `resExcessThisFrame` ([`Team.cpp#L130-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L146), `VERIFIED_SOURCE`).

Каждый игровой кадр `CTeamHandler::GameFrame` вызывает `HandleFrameExcess()` ([`TeamHandler.cpp#L117-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L117-L155), `VERIFIED_SOURCE`):

1. `eventHandler.ResourceExcess(excesses)` получает таблицу `teamID -> {[1]=metal, [2]=energy}` (вложенная таблица заполняется по индексу ресурса + 1) ([`LuaHandleSynced.cpp#L1209-L1240`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1209-L1240), `VERIFIED_SOURCE`).
2. Если Lua-callback вернул `true` («обработано»), движок **не** переносит избыток в `resDelayedShare`; статистику избытка в этом случае нужно вести самому через `Spring.AddTeamResourceExcessStats(teamID, type, excess)` ([`LuaSyncedCtrl.cpp#L1412-L1452`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1412-L1452), `VERIFIED_SOURCE`).
3. Если никто не вернул `true`, избыток добавляется в `team.resDelayedShare`, а `resExcessThisFrame` обнуляется. В следующий `Team::SlowUpdate` (раз в 30 кадров) `resDelayedShare` добавляется к `res` перед автошарингом ([`Team.cpp#L302-L303`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L302-L303), `VERIFIED_SOURCE`).

Мод-правило `system.nativeExcessSharing` (по умолчанию `true`) включает/выключает встроенное распределение излишков ([`ModInfo.cpp#L134-L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L134-L136), [`ModInfo.cpp#L214-L216`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L214-L216), `VERIFIED_SOURCE`). Если оно `false`, движок не раздаёт излишек союзникам; логику нужно реализовать в `ResourceExcess`.

## Автошаринг (раз в секунду)

`CTeam::SlowUpdate` выполняется раз в `TEAM_SLOWUPDATE_RATE = 30` кадров (1 секунда) ([`TeamHandler.cpp#L140-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L140-L155), [`Team.cpp#L274-L369`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L274-L369), `VERIFIED_SOURCE`):

- Для каждого союзника по `AllyTeam` считается свободное место `max(0, resStorage * 0.99 - res)`; суммы по всем союзным командам — `eShare` и `mShare`.
- Текущие `resPrevIncome`/`resPrevExpense` добавляются в `TeamStatistics`.
- К `res` прибавляется `resDelayedShare`.
- Избыток сверх порога шаринга: `eExcess = max(0, res.energy - resStorage.energy * resShare.energy)`, аналогично металл.
- Доля раздачи `de = min(1, eExcess / eShare)` (и `dm`); каждый союзник получает `clamp((его resStorage * 0.99 - его res) * de, 0, res)`. Пересчёт `resSent`/`resReceived` идёт в статистику.
- В конце `res` снова зажимается до `resStorage`; остаток фиксируется в `resPrevExcess`.

Важно: `resShare` — это **доля склада, выше которой излишек раздаётся**. Значение `0.0` означает, что раздаётся всё сверх нуля (100% доступно союзникам), `1.0` — что раздаётся только переполнение сверх полного склада. Это совпадает с формулой `res - resStorage * resShare` в [`Team.cpp#L306-L307`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L306-L307) и с документацией `GetTeamResources` ([`LuaSyncedRead.cpp#L1833-L1845`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833-L1845), `VERIFIED_SOURCE`).

Управление шарингом:

| API / call-in | Поведение | Статус |
|---|---|---|
| `Spring.SetTeamShareLevel(teamID, "m"\|"e", level)` | Устанавливает `resShare` (clamp `[0,1]`) напрямую; **не** вызывает `AllowResourceLevel` | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L1380-L1407`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1380-L1407) |
| `SyncedCallins:AllowResourceLevel(teamID, res, level)` | Вызывается из сетевого сообщения `NETMSG_SETSHARE` (изменение ползунка шаринга в UI), может отклонить изменение | `VERIFIED_SOURCE` [`NetCommands.cpp#L1128-L1133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1128-L1133), [`LuaHandleSynced.cpp#L1147-L1165`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1147-L1165) |
| `SyncedCallins:AllowResourceTransfer(oldTeam, newTeam, res, amount)` | Вызывается перед `.give`/сетевым шарингом ресурсов (`NETMSG_SHARE`, `NETMSG_AISHARE`) и при `GiveEverythingTo` | `VERIFIED_SOURCE` [`NetCommands.cpp#L917-L943`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L917-L943), [`Team.cpp#L160-L176`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L160-L176), [`LuaHandleSynced.cpp#L1181-L1202`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1181-L1202) |
| `Spring.ShareTeamResource(srcTeam, dstTeam, type, amount)` | Синхронизированный прямой перевод (clamp по доступному у отправителя, обновляет `sent`/`received`), **без** `AllowResourceTransfer` | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L1455-L1527`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1455-L1527) |
| `Spring.ShareResources(teamID, "m"\|"e", amount)` / `ShareResources(teamID, "u")` | Несинхронизированная отправка сетевого `SendShare` (ресурсы или выделенные юниты); требует, чтобы клиент не был спектатором, `noHelperAIs == false`, и не PreSimFrame | `VERIFIED_SOURCE` [`LuaUnsyncedCtrl.cpp#L3948-L4004`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3948-L4004) |
| `Spring.AddTeamResourceExcessStats(teamID, type, excess)` | Ручной учёт избытка при перехвате `ResourceExcess` | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L1421-L1452`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1421-L1452) |

> `AllowResourceLevel` вызывается только для сетевого изменения уровня шаринга (UI-сообщение), а `Spring.SetTeamShareLevel` его не вызывает. `ShareTeamResource` также не вызывает `AllowResourceTransfer` ([`LuaSyncedCtrl.cpp#L1455-L1462`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1455-L1462), `VERIFIED_SOURCE`). Если гаджет должен запрещать любые переводы, контролируйте и Lua-вызовы, и сетевые команды.

## Прямое управление ресурсами команды через Lua

| Функция | Что делает | Статус |
|---|---|---|
| `Spring.AddTeamResource(teamID, type, amount)` | Добавляет `metal`/`energy` (по первому символу `'m'`/`'e'`), сумма `max(0, amount)`. Идёт через `CTeam::AddResources`, поэтому применяется `incomeMultiplier`, учитывается доход и переполнение; считается производством в статистике | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L1190-L1222`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190-L1222), [`Team.cpp#L130-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L146) |
| `Spring.UseTeamResource(teamID, type, amount)` | Списывает один ресурс, возвращает `true/false`; при нехватке возвращает `false` и не списывает; увеличивает `resPull` | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L1246-L1320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1246-L1320) |
| `Spring.UseTeamResource(teamID, {metal=..., energy=...})` | Проверяет оба ресурса сразу; списывает только если хватает обоих | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L1282-L1317`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1282-L1317) |
| `Spring.SetTeamResource(teamID, "m"\|"e"\|"ms"\|"es", amount)` | Прямая установка текущего ресурса или лимита (clamp до склада); не меняет статистику и не учитывает `incomeMultiplier` | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L1329-L1370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1329-L1370) |
| `Spring.AddUnitResource(unitID, "m"\|"e", amount)` | Добавляет ресурсы через `unit->AddResources` (в командный склад, с `incomeMultiplier`, учитывается как производство юнита) | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L4566-L4600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4566-L4600) |
| `Spring.UseUnitResource(unitID, "m"\|"e", amount)` / `{metal=...,energy=...}` | Списывает ресурсы команды от имени юнита (увеличивает `resPull`/расход юнита), возвращает успех | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L4602-L4670`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4602-L4670) |

Все эти функции — синхронизированные (`rules.synced`/`gaia.synced`) и требуют контроля над командой (`CanControlTeam`; в `LuaRules` с `AllAccessTeam` доступны все команды) ([`LuaSyncedCtrl.cpp#L1190-L1203`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190-L1203), [`LuaHandleSynced.cpp#L2462-L2472`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2462-L2472), `VERIFIED_SOURCE`).

### Множитель дохода и стартовые ресурсы

`TeamBase` хранит `incomeMultiplier` (по умолчанию `1.0`) и умеет вычислять его из `Advantage`/`Handicap`/`IncomeMultiplier` в стартовом скрипте ([`TeamBase.h#L60-L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamBase.h#L60-L100), [`TeamBase.cpp#L55-L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamBase.cpp#L55-L92), `VERIFIED_SOURCE`). `CTeam::AddResources(amount, useIncomeMultiplier=true)` умножает на множитель; `UseResources` — нет; при реклейме и decay возврат вызывается с `useIncomeMultiplier=false` ([`Unit.cpp#L2266-L2271`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2266-L2271), [`Team.cpp#L130-L133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L133), `VERIFIED_SOURCE`).

Стартовые ресурсы задаёт штатный базовый гаджет `game_spawn.lua`: он берёт `startmetal`/`startenergy` из `Spring.GetTeamInfo(teamID)` (8-й возврат `customTeamKeys`) или из `Spring.GetModOptions()`, выставляет склад через `Spring.SetTeamResource(teamID, "ms", value)`, обнуляет `SetTeamResource(..., 0)` и добавляет стартовое количество `Spring.AddTeamResource` ([`cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L57-L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L57-L113), `VERIFIED_SOURCE`). Тот же гаджет спавнит стартовый юнит по стороне (faction) — см. [../game-mechanics/factions.md](../game-mechanics/factions.md).

## `GetTeamResources` и статистика

`Spring.GetTeamResources(teamID, "m"|"e"|"metal"|"energy")` возвращает 9 значений ([`LuaSyncedRead.cpp#L1833-L1890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833-L1890), `VERIFIED_SOURCE`):

| # | Возврат | Поле `CTeam` | Смысл |
|---:|---|---|---|
| 1 | `currentLevel` | `res` | Текущее количество |
| 2 | `storage` | `resStorage` | Максимальная вместимость |
| 3 | `pull` | `resPrevPull` | Запрошено/попытка расхода за последний период обновления (раз в 30 кадров), включая неудовлетворённые запросы |
| 4 | `income` | `resPrevIncome` | Фактический доход за период (с учётом `incomeMultiplier`) |
| 5 | `expense` | `resPrevExpense` | Фактический расход за период |
| 6 | `share` | `resShare` | Доля склада-порог автошаринга |
| 7 | `sent` | `resPrevSent` | Отправлено союзникам (автошаринг и переводы) |
| 8 | `received` | `resPrevReceived` | Получено от союзников |
| 9 | `excess` | `resPrevExcess` | Потеряно при переполнении склада |

Значения `pull`/`income`/`expense`/`sent`/`received`/`excess` — это окно последнего `Team::SlowUpdate` (1 секунда); `ResetResourceState` переносит накопленное в `resPrev*` и обнуляет текущие аккумуляторы ([`Team.cpp#L254-L271`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L254-L271)). В `LuaRules` (FullRead/`AllAccessTeam`) читаются любые команды; в UI — только свои/союзные, если не FullRead ([`LuaHandleSynced.cpp#L2462-L2472`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2462-L2472), `VERIFIED_SOURCE`).

Дополнительно:

- `Spring.GetTeamResourceStats(teamID, "m"|"e")` → `used, produced, excessed, received, sent` из текущей записи `TeamStatistics` ([`LuaSyncedRead.cpp#L1936-L1975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1936-L1975), `VERIFIED_SOURCE`).
- `Spring.GetTeamStatsHistory(teamID [, start, end])` → массив снимков (каждые `statsPeriod = 15` секунд) с полями `time`, `frame`, `metalUsed/Produced/Excess/Received/Sent`, `energy*`, `damage*`, `units*` ([`TeamStatistics.h#L10-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamStatistics.h#L10-L46), [`LuaSyncedRead.cpp#L2044-L2125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2044-L2125), `VERIFIED_SOURCE`).
- `Spring.GetTeamUnitStats(teamID)` возвращает счётчики юнитов (`killed, died, capturedBy, capturedFrom, received, sent`) ([`LuaSyncedRead.cpp#L1904-L1934`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1904-L1934), `VERIFIED_SOURCE`).

## Иллюстративный пример: мониторинг и ручной шаринг

```lua
-- Не запускалось в движке; предполагается размещение в LuaRules/main.lua (synced).
-- Раз в секунду логируем состояние и при необходимости включаем автошаринг 50%.
local nextCheck = 0

function GameFrame(frame)
    if frame < nextCheck then return end
    nextCheck = frame + Game.gameSpeed

    for _, teamID in ipairs(Spring.GetTeamList()) do
        local m, mStore, mPull, mIncome, mExpense, mShare = Spring.GetTeamResources(teamID, "metal")
        local e, eStore, ePull, eIncome, eExpense, eShare = Spring.GetTeamResources(teamID, "energy")
        -- Склад можно менять только силами синхронизированной логики.
        if m and mStore < 1000 then
            Spring.SetTeamResource(teamID, "ms", 1000)
        end
        -- Spring.ShareTeamResource(teamID, allyTeamID, "m", 10) — прямой перевод
    end
end
```

Здесь `Game.gameSpeed` равен `30` ([`LuaConstGame.cpp#L43-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L43-L46), `VERIFIED_SOURCE`), поэтому проверка выполняется раз в секунду.

## Типичные ошибки

- Вызывать `SetTeamResource`/`AddTeamResource` из LuaUI/LuaUnsynced: это синхронизированные функции (`rules.synced`/`gaia.synced`), в UI-контексте их нет ([`LuaSyncedCtrl.cpp#L128-L398`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L128-L398), `VERIFIED_SOURCE`).
- Ожидать, что `ShareTeamResource` вызовет `AllowResourceTransfer`: не вызывает; для контроля используйте собственную проверку или перехват сетевых переводов через `AllowResourceTransfer`.
- Полагаться на `ResourceExcess` для статистики без `AddTeamResourceExcessStats`: движок не обновит `metalExcess`/`energyExcess`, если callback вернул `true`.
- Считать `share` «процентом шаринга» в обратную сторону: это порог `resShare` в долях склада (см. формулу выше).

## Связанные разделы

- [resources-metal-energy.md](resources-metal-energy.md) — источники дохода и конверсия.
- [custom-resources.md](custom-resources.md) — дополнительные ресурсы и склады в Lua.
- [../game-mechanics/teams-allies-diplomacy.md](../game-mechanics/teams-allies-diplomacy.md) — `AllyTeam`, дипломатия и передача юнитов.
- [../units/examples.md](../units/examples.md) — примеры юнитов и экономических зданий.
