# Склады, лимиты, переполнение и шаринг

Страница объясняет, как в Recoil Engine работают общий склад команды, лимиты `metal`/`energy`, переполнение и автоматическая раздача излишков союзникам. Вы увидите практические функции Lua для чтения и изменения склада, разберёте девять возвратов `Spring.GetTeamResources`, а технические детали `CTeam`/`CTeamHandler` спрятаны в закрытом блоке в конце.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Описаны поля `CTeam`, логика `Team::SlowUpdate`, `ResourceExcess`, Lua API `SetTeamResource`/`AddTeamResource`/`UseTeamResource`/`ShareTeamResource`/`SetTeamShareLevel`.

## Как устроен склад команды

У каждой команды `CTeam` есть текущие количества ресурсов (`res`), максимальные вместимости (`resStorage`), доля склада-порог автошаринга (`resShare`) и накопители статистики (`resIncome`, `resExpense`, `resPull`, `resSent`, `resReceived`, `resExcessThisFrame`, `resDelayedShare`, `resPrev*`) ([`rts/Sim/Misc/Team.h#L68-L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.h#L68-L99), [`Team.cpp#L62-L76`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L62-L76), `VERIFIED_SOURCE`).

- **Стартовый лимит** — `1000000` по каждому ресурсу; склады зданий только увеличивают его.
- **Склад здания добавляется после завершения постройки** через `SetStorage(unitDef->storage)` (`metalStorage`/`energyStorage`). `SetStorage` снимает старый вклад из `resStorage` команды, меняет `unit->storage` и добавляет новый.
- **Вклад снимается/переносится** при превращении в нанофрейм, уничтожении (обнуление `SetStorage(0)`) и при передаче/захвате юнита (`ChangeTeam`), если юнит не `beingBuilt`.
- **Лимит зажимает текущее количество**: при уменьшении склада излишек сверх нового лимита теряется/учитывается как excess.

### Lua-управление складом

| API | Поведение | Статус |
|---|---|---|
| `Spring.SetTeamResource(teamID, "ms"\|"metalStorage", value)` | Устанавливает `resStorage.metal = value` и зажимает `res.metal` до нового лимита | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L1329-L1370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1329-L1370) |
| `Spring.SetTeamResource(teamID, "es"\|"energyStorage", value)` | То же для энергии | `VERIFIED_SOURCE` там же |
| `Spring.SetUnitStorage(unitID, "m"\|"e"\|table, value)` | Меняет `unit->storage` через `SetStorage`; вклад команды пересчитывается | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L2287-L2316`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2287-L2316) |
| `Spring.GetUnitStorage(unitID)` | Возвращает `metalStorage, energyStorage` юнита | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4305-L4318`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4305-L4318) |
| `Spring.SetUnitHarvestStorage(unitID, metal?, maxMetal?, energy?, maxEnergy?)` | Меняет персональный буфер `harvested`/`harvestStorage` (см. ниже) | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L3228-L3245`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3228-L3245) |
| `Spring.GetUnitHarvestStorage(unitID)` | Возвращает 4 значения: `storedMetal, maxStoredMetal, storedEnergy, maxStoredEnergy` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4852-L4874`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4852-L4874) |

### Персональный `harvestStorage` юнита

`UnitDef` поддерживает `harvestMetalStorage`/`harvestStorage` и `harvestEnergyStorage` ([`UnitDef.cpp#L296-L303`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L296-L303), `VERIFIED_SOURCE`).

Если буфер не пуст, `CUnit::IssueResourceOrder` складывает возвращённые/собранные ресурсы в `unit->harvested`, ограничивая `harvestStorage`, и вызывает `UnitHarvestStorageFull` ([`Unit.cpp#L2273-L2368`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2273-L2368), `VERIFIED_SOURCE`). Движок **не** перекладывает `harvested` в командный склад автоматически — это должна делать игра через Lua (`Spring.GetUnitHarvestStorage`, логика добавления в командный склад/хранения в `UnitRulesParam`). Обычные юниты с пустым `harvestStorage` пишут напрямую в `CTeam::res`.

## Переполнение и `ResourceExcess`

Когда ресурс превышает `resStorage`, разница накапливается в `resExcessThisFrame`. Каждый игровой кадр `CTeamHandler::GameFrame` вызывает `HandleFrameExcess()` ([`TeamHandler.cpp#L117-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L117-L155), `VERIFIED_SOURCE`):

1. Lua-call-in `ResourceExcess(excesses)` получает таблицу `teamID -> {[1]=metal, [2]=energy}` ([`LuaHandleSynced.cpp#L1209-L1240`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1209-L1240), `VERIFIED_SOURCE`).
2. Если Lua вернул `true` («обработано»), движок **не** переносит избыток в `resDelayedShare`. Статистику избытка нужно вести самому через `Spring.AddTeamResourceExcessStats(teamID, type, excess)` ([`LuaSyncedCtrl.cpp#L1412-L1452`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1412-L1452), `VERIFIED_SOURCE`).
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

**Что означает `resShare`.** Это **доля склада, выше которой излишек раздаётся**. Значение `0.0` означает, что раздаётся всё сверх нуля (100% доступно союзникам), `1.0` — что раздаётся только переполнение сверх полного склада. Это совпадает с формулой `res - resStorage * resShare` в [`Team.cpp#L306-L307`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L306-L307) и с документацией `GetTeamResources` ([`LuaSyncedRead.cpp#L1833-L1845`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833-L1845), `VERIFIED_SOURCE`). По умолчанию `resShare` равен `(0.99, 0.95)` — почти весь излишек сверх склада доступен союзникам.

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
| `Spring.UseUnitResource(unitID, "m"\|"e", amount)` / `{metal=..., energy=...}` | Списывает ресурсы команды от имени юнита (увеличивает `resPull`/расход юнита), возвращает успех | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L4602-L4670`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4602-L4670) |

Все эти функции — синхронизированные (`rules.synced`/`gaia.synced`) и требуют контроля над командой (`CanControlTeam`; в `LuaRules` с `AllAccessTeam` доступны все команды) ([`LuaSyncedCtrl.cpp#L1190-L1203`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190-L1203), [`LuaSyncedCtrl.cpp#L128-L398`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L128-L398), [`LuaHandleSynced.cpp#L2462-L2472`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2462-L2472), `VERIFIED_SOURCE`).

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

## Пример кода

Иллюстративный synced-гаджет для `LuaRules`: раз в секунду логирует состояние команд, поднимает минимальный склад металла до `1000` и при необходимости настраивает порог автошаринга.

```lua
-- LuaRules/Gadgets/economy_monitor.lua (иллюстративно; не запускалось в движке)
function gadget:GetInfo()
    return {
        name    = "Economy Monitor",
        desc    = "Читает ресурсы команд и при необходимости меняет лимит склада",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local MIN_METAL_STORAGE = 1000

local function ensureTeamEconomy(teamID)
    -- GetTeamResources возвращает 9 значений; нам нужны первые шесть.
    local metal, metalStorage, metalPull, metalIncome, metalExpense, metalShare =
        Spring.GetTeamResources(teamID, "metal")
    local energy, energyStorage = Spring.GetTeamResources(teamID, "energy")
    if not metal or not energy then
        return
    end

    -- Менять склад можно только из synced-кода.
    if metalStorage < MIN_METAL_STORAGE then
        Spring.SetTeamResource(teamID, "ms", MIN_METAL_STORAGE)
    end
    -- Порог автошаринга: 0.5 = отдавать союзникам всё сверх половины склада.
    Spring.SetTeamShareLevel(teamID, "m", 0.5)

    Spring.Echo(string.format(
        "[economy-monitor] team=%d metal=%.1f/%.1f income=%.2f expense=%.2f share=%.2f energy=%.1f/%.1f",
        teamID, metal, metalStorage, metalIncome or 0, metalExpense or 0, metalShare or 0,
        energy, energyStorage or 0))
end

function gadget:GameFrame(frame)
    if frame % Game.gameSpeed ~= 0 then
        return
    end
    for _, teamID in ipairs(Spring.GetTeamList()) do
        ensureTeamEconomy(teamID)
    end
end
```

Здесь `Game.gameSpeed` равен `30` ([`LuaConstGame.cpp#L43-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L43-L46), `VERIFIED_SOURCE`), поэтому проверка выполняется раз в секунду. Строка с `SetTeamShareLevel(teamID, "m", 0.5)` каждый раз задаёт одно и то же значение; в реальном моде вызывайте её только при изменении или по событию.

## Проверка в игре

1. Добавьте `economy_monitor.lua` в `LuaRules/Gadgets/` игры и перезапустите матч.
2. В `infolog.txt` найдите строки `[economy-monitor] team=0 ...`: они должны идти раз в секунду для каждой команды.
3. Выполните `/cheat` и `/give solar`; после постройки проверьте, что в логе значение `energy` и `energy/...` storage выросло, а `expense` менялся во время постройки.
4. Проверьте передачу ресурсов: временно задайте союзные команды в матче и вызовите `Spring.ShareTeamResource(srcTeam, dstTeam, "m", 100)`; убедитесь, что у отправителя списалось не больше остатка, а у получателя выросли `received`/запас.
5. Для переполнения временно уменьшите склад (`Spring.SetTeamResource(teamID, "ms", 10)`) и добавьте металл; в логе `excess` должен стать ненулевым (если не отключено `system.nativeExcessSharing`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Вызов `SetTeamResource`/`AddTeamResource` из LuaUI не работает | Это синхронизированные функции (`rules.synced`/`gaia.synced`), в UI-контексте их нет | Выполняйте изменение в `LuaRules`/`LuaGaia`, а из UI отправляйте сообщение через `Spring.SendLuaRulesMsg` |
| `ShareTeamResource` не вызывает `AllowResourceTransfer` | Прямой synced-перевод обходит сетевой колбэк | Для контроля используйте собственную проверку или перехватывайте сетевые переводы через `AllowResourceTransfer` |
| `ResourceExcess` обработан, но статистика `excess` не растёт | При возврате `true` движок не обновляет `metalExcess`/`energyExcess` автоматически | Вызывайте `Spring.AddTeamResourceExcessStats(teamID, type, excess)` вручную |
| `share` трактуется наоборот | Это порог `resShare` в долях склада, а не «процент отдаваемого»; выше порога излишек раздаётся | `0.0` — раздавать всё сверх нуля; `1.0` — только сверх полного склада |
| Склад не изменился после постройки | Здание ещё нанофрейм или было разрушено/перестроено | Проверяйте `storage` из `GetTeamResources` после завершения постройки или `GetUnitStorage(unitID)` |
| `GetTeamResources` возвращает не то значение | Функция возвращает 9 значений; второе — `storage`, а не доход | Явно перечисляйте нужные переменные или берите первое значение для текущего количества |
| `incomeMultiplier` неожиданно умножает доход | `AddTeamResource` и `AddResources` применяют множитель команды | Для точного перевода без бонуса используйте `ShareTeamResource` или `SetTeamResource`; при реклейме/decay движок сам передаёт `useIncomeMultiplier=false` |
| `harvestStorage` не пополняет склад команды | Движок не переносит `harvested` автоматически | Обрабатывайте `GetUnitHarvestStorage`/`UnitHarvestStorageFull` в Lua |
| `AllowResourceLevel` не срабатывает при вызове `SetTeamShareLevel` | Колбэк вызывается только для сетевого `NETMSG_SETSHARE` (UI) | Проверяйте значение в своём коде или перехватывайте сетевой путь |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Вместимость и вклад зданий.** При завершении постройки `CUnit::FinishedBuilding` вызывает `SetStorage(unitDef->storage)` (`metalStorage`/`energyStorage`) ([`Unit.cpp#L429-L453`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L429-L453), [`Unit.cpp#L2235-L2241`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2235-L2241)). `SetStorage` снимает старый вклад из `resStorage` команды, меняет `unit->storage` и добавляет новый. Превращение в нанофрейм (`TurnIntoNanoframe`) и уничтожение обнуляют вклад (`SetStorage(0.0f)`) ([`Unit.cpp#L2054-L2062`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2054-L2062), [`Unit.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L137)). При `ChangeTeam` вклад переносится между командами, если юнит не `beingBuilt` ([`Unit.cpp#L1641-L1642`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1641-L1642)).

    **Переполнение.** `CTeam::AddResources` добавляет ресурс, учитывает `resIncome`, зажимает `res` до `resStorage`; разница накапливается в `resExcessThisFrame` ([`Team.cpp#L130-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L146)). `HandleFrameExcess` передаёт таблицу избытков в `eventHandler.ResourceExcess(excesses)` ([`LuaHandleSynced.cpp#L1209-L1240`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1209-L1240)); если Lua вернул `true`, `resDelayedShare` не пополняется, иначе избыток переносится туда и позже добавляется в `res`. Мод-правило `system.nativeExcessSharing` (default `true`) включает/выключает встроенную раздачу ([`ModInfo.cpp#L134-L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L134-L136), [`ModInfo.cpp#L214-L216`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L214-L216)).

    **Стартовые ресурсы.** `game_spawn.lua` читает `startmetal`/`startenergy` из `customTeamKeys` или `ModOptions`, ставит `ms`/`es`, обнуляет текущее значение и добавляет стартовое через `AddTeamResource`, чтобы оно учитывалось как доход ([`game_spawn.lua#L57-L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L57-L113), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - Модель `CTeam` и склады: [`Team.h#L68-L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.h#L68-L99), [`Team.cpp#L47-L76`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L47-L76), [`TeamBase.h#L60-L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamBase.h#L60-L100), [`TeamBase.cpp#L55-L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamBase.cpp#L55-L92).
    - Склады/юниты: [`Unit.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L137), [`Unit.cpp#L429-L453`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L429-L453), [`Unit.cpp#L1641-L1642`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1641-L1642), [`Unit.cpp#L2054-L2062`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2054-L2062), [`Unit.cpp#L2235-L2368`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2235-L2368).
    - Переполнение/шаринг/статистика: [`Team.cpp#L130-L369`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L369), [`TeamHandler.cpp#L117-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L117-L155), [`TeamStatistics.h#L10-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamStatistics.h#L10-L46), [`ModInfo.cpp#L134-L216`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L134-L216).
    - Lua API: [`LuaSyncedCtrl.cpp#L1190-L1527`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190-L1527), [`LuaSyncedCtrl.cpp#L2287-L2316`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2287-L2316), [`LuaSyncedCtrl.cpp#L4566-L4670`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4566-L4670), [`LuaSyncedRead.cpp#L1833-L2125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833-L2125), [`LuaUnsyncedCtrl.cpp#L3948-L4004`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3948-L4004).
    - `VERIFIED_SOURCE`: формулы, поведение API и колбэков подтверждены по исходникам. `PARTIAL`: пример `economy_monitor.lua` иллюстративный и в движке отдельно не запускался.

## Связанные материалы

- [index.md](index.md) — учебный пример добытчика и генератора.
- [resources-metal-energy.md](resources-metal-energy.md) — источники дохода и конверсия.
- [construction-costs.md](construction-costs.md) — как движок списывает ресурсы при строительстве.
- [custom-resources.md](custom-resources.md) — дополнительные ресурсы и склады в Lua.
- [../game-mechanics/teams-allies-diplomacy.md](../game-mechanics/teams-allies-diplomacy.md) — `AllyTeam`, дипломатия и передача ресурсов/юнитов.
- [../configuration/modrules.md](../configuration/modrules.md) — `system.nativeExcessSharing`.
- [../units/examples.md](../units/examples.md) — примеры юнитов и экономических зданий.

## Следующий шаг

[Стоимость и время строительства →](construction-costs.md)
