# Цикл симуляции (`SimFrame`)

> Источники: `rts/Game/Game.cpp` (`SimFrame`, `ClientReadNet`), `rts/Net/NetCommands.cpp`,
> `rts/Sim/Units/UnitHandler.cpp`, `rts/Sim/Features/FeatureHandler.cpp`,
> `rts/Sim/Projectiles/ProjectileHandler.cpp`, `rts/System/Sync/SyncChecker.*`,
> `rts/Sim/Units/CommandAI/*`, `rts/Game/SelectedUnitsAI.cpp`. Pinned commit
> `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Когда вызывается `SimFrame()`

`SimFrame()` — единственная точка продвижения детерминированного мира. Он вызывается из `CGame::ClientReadNet()`
при обработке каждого `NETMSG_NEWFRAME` или `NETMSG_KEYFRAME` (после проверки `frameNum` для keyframe) — не из
`CGame::Draw()` напрямую ([NetCommands.cpp:607](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L607) — `VERIFIED_SOURCE`).
Один вызов `CGame::Update()` может обработать несколько кадров (догон) или ни одного (ожидание сервера).
`SimFrame()` выполняется в главном потоке, внутри `ENTER_SYNCED_CODE()`; на время выполнения
`CSyncChecker::InSyncedCode() > 0` ([Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741) — `VERIFIED_SOURCE`).

## 2. Порядок операций в `CGame::SimFrame()`

```mermaid
flowchart TB
  A["ENTER_SYNCED_CODE; ASSERT_SYNCED; DumpRNG; good_fpu_control_registers"] --> B["FrameMarkStart; gs->frameNum += 1; [SYNC_HISTORY] CSyncChecker::NewGameFrame()"]
  B --> C["lastFrameTime = now; Lua alloc stats update (раз в GAME_SPEED кадров)"]
  C --> D{"!skipping?"}
  D -- да --> E["waitCommandsAI.Update; geometricObjects->Update; sound->NewFrame; eoh->Update; uiGroupHandlers.Update; FPSUnitController::SendStateUpdate; CTeamHighlight::Update"]
  D -- нет --> F
  E --> F["unitHandler.UpdatePreFrame(); featureHandler.UpdatePreFrame()"]
  F --> G["[luaGCControl==0] eventHandler.CollectGarbage(false)"]
  G --> H["eventHandler.GameFrame(frameNum) — synced Lua call-in"]
  H --> I["helper->Update(); readMap->Update(); smoothGround.UpdateSmoothMesh(); mapDamage->Update()"]
  I --> J["unitHandler.Update(); pathManager->Update(); projectileHandler.Update(); NanoParticles::system.Update(); featureHandler.Update()"]
  J --> K["unitScriptEngine->Tick(tickMs); unitHandler.UpdatePostAnimation()"]
  K --> L["envResHandler.Update(); losHandler->Update(); CUnitDrawer::UpdateGhostedBuildings(); interceptHandler.Update(false)"]
  L --> M["teamHandler.GameFrame(); playerHandler.GameFrame(); eventHandler.GameFramePost(frameNum)"]
  M --> N["avgSimFrameTime; DbgTimingInfo; FrameMarkEnd; HEADLESS sleep; DumpState(-1,-1,1,nullopt); ASSERT_SYNCED; LEAVE_SYNCED_CODE"]
```

Построчно по коду ([Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741) — `VERIFIED_SOURCE`):

1. **Вход в synced-режим**: `ENTER_SYNCED_CODE()`, `ASSERT_SYNCED(gsRNG.GetGenState())`, `DumpRNG(-1,-1)`,
   `good_fpu_control_registers("CGame::SimFrame")`.
2. **Новый кадр**: `gs->frameNum += 1`; при `SYNC_HISTORY` — `CSyncChecker::NewGameFrame()`;
   `lastFrameTime = spring_gettime()`.
3. **Обновление статистики Lua-аллокатора**: `spring_lua_alloc_update_stats((gs->frameNum % GAME_SPEED) == 0)`.
4. **Unsynced-сервисы кадра (если `!skipping`)**:
   - `waitCommandsAI.Update()` — таймеры/ожидания команд (`/wait`, timewait и т.п.);
   - `geometricObjects->Update()`;
   - `sound->NewFrame()` — звуковой поток получает новые события (сам поток отдельный);
   - `eoh->Update()` — обновление локальных Skirmish AI;
   - `uiGroupHandlers` — обновление групп интерфейса;
   - `FPSUnitController::SendStateUpdate(...)` — отправка состояния FPS-контроллера;
   - `CTeamHighlight::Update(gs->frameNum)`.
   Эти операции помечены в коде как unsynced; тем не менее они происходят внутри `SimFrame()` в synced-секции.
5. **Предапдейт юнитов/фич**: `unitHandler.UpdatePreFrame()` (сохраняет `prevFrame` трансформации для
   интерполяции рендера, `UpdatePrevFrameTransform`), `featureHandler.UpdatePreFrame()`
   ([UnitHandler.cpp:444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L444) — `VERIFIED_SOURCE`).
6. **Сборка мусора Lua и `GameFrame`**: если `luaGCControl == 0`, `eventHandler.CollectGarbage(false)`;
   затем `eventHandler.GameFrame(gs->frameNum)` — synced call-in для всех synced-клиентов (LuaRules, LuaGaia,
   synced-часть LuaUI? LuaUI unsynced не получает synced-события; см. [event-system.md](event-system.md)).
7. **Мир/карта**: `helper->Update()`, `readMap->Update()`, `smoothGround.UpdateSmoothMesh()`, `mapDamage->Update()`.
8. **`unitHandler.Update()`** ([UnitHandler.cpp:456](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L456)):
   - `DeleteUnits()` — удаление юнитов, у которых завершён скрипт смерти;
   - `UpdateUnitMoveTypes()` — `GroundMoveSystem::Update()`, `GeneralMoveSystem::Update()`,
     `UnitTrapCheckSystem::Update()`;
   - `QueueDeleteUnits()` — сбор мёртвых юнитов в `unitsToBeRemoved`;
   - `UpdateUnitLosStates()` — обновление `losStatus` для всех allyteam;
   - `SlowUpdateUnits()` — «медленное» обновление порциями (`UNIT_SLOWUPDATE_RATE = 15` кадров, циклический
     курсор `activeSlowUpdateUnit`), внутри `unit->SlowUpdate()`, `unit->SlowUpdateWeapons()`, затем
     параллельный `for_mt` по списку `UpdateBoundingVolumeList`;
   - `UpdateUnits()` — последовательный `unit->Update()` для `activeUnitCount` (новые юниты, созданные в этом
     кадре, получат первый `Update()` в следующем), затем `moveType->UpdateCollisionMap()` с частотой
     `unitQuadPositionUpdateRate`, затем `for_mt_chunk` по `activeUnits`: `unit->UpdateState()` (параллельно
     безопасная часть) и `unit->UpdateWeaponVectors()`, затем последовательная отправка физических событий
     `SendPhysicalStateEvents(unit->physicalState ^ changes)` в порядке юнитов;
   - `UpdateUnitWeapons()` — последовательный `unit->UpdateWeapons()`.
   ([UnitHandler.cpp:339](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L339), [UnitHandler.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L384) — `VERIFIED_SOURCE`).
9. **`pathManager->Update()`** — обновление путей/очередей (HAPFS/QTPFS); QTPFS может запускать фоновые
   задачи `for_mt_background` и синхронизировать их в системах QTPFS (см. [../multithreading/task-scheduling.md](../multithreading/task-scheduling.md)).
10. **`projectileHandler.Update()`** — проверка коллизий (`CheckCollisions`), обновление снарядов
    (`UpdateProjectiles`: synced-снаряды последовательно `PreUpdate()/Update()`, unsynced — `for_mt_chunk`),
    обновление `groundFlashes`, `flyingPieces`, подсчёт частиц ([ProjectileHandler.cpp:328](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L328) — `VERIFIED_SOURCE`).
11. **`NanoParticles::system.Update()`**, **`featureHandler.Update()`** — обновление фич (включая апдейты
    фич, помеченных updateable) ([FeatureHandler.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L195) — `VERIFIED_SOURCE`).
12. **Скрипты юнитов**: `unitScriptEngine->Tick(tickMs)`, где `tickMs = 1000 / GAME_SPEED` (33 мс при 30 Гц;
    комментарий в коде: скрипты видят ~990 мс/с из-за целочисленного деления), затем
    `unitHandler.UpdatePostAnimation()` (`UpdateTransportees()` для всех юнитов)
    ([Game.cpp:1823](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1823) — `VERIFIED_SOURCE`).
13. **Окружение/LOS**: `envResHandler.Update()`, `losHandler->Update()`,
    `CUnitDrawer::UpdateGhostedBuildings()` (в sim, после LOS, чтобы призраки соответствовали знанию),
    `interceptHandler.Update(false)`.
14. **Команды/игроки/пост-события**: `teamHandler.GameFrame(gs->frameNum)`,
    `playerHandler.GameFrame(gs->frameNum)` (FPS-контроллер), `eventHandler.GameFramePost(gs->frameNum)`.
15. **Завершение кадра**: `lastSimFrameTime = spring_gettime()`, `gu->avgSimFrameTime = mix(...)`,
    `eventHandler.DbgTimingInfo(TIMING_SIM, ...)`, `FrameMarkEnd`; в `HEADLESS` — сон до 50% бюджета кадра
    (`msecMaxSimFrameTime = 1000/(GAME_SPEED * wantedSpeedFactor)`), `DumpState(-1, -1, 1, nullopt)`,
    `ASSERT_SYNCED`, `LEAVE_SYNCED_CODE()`.

## 3. Обработка команд и сетевых сообщений

Последовательность для команд (`NETMSG_COMMAND` / `NETMSG_SELECT` / `NETMSG_AICOMMAND*`):

1. Пакет приходит в `ClientReadNet()` (между `SimFrame()`-вызовами или до них в том же `ClientReadNet`).
2. Для `NETMSG_SELECT` (`NetCommands.cpp:715`): `UnpackPacket`, проверка `playerNum`, чтение вектора
   `int16 unitIDs`, фильтрация: `unitHandler.GetUnit(unitID)` существует и `netPlayer->CanControlTeam(unit->team)`;
   затем `selectedUnitsHandler.NetSelect(selectedUnitIDs, playerNum)`.
3. Для `NETMSG_COMMAND` (`NetCommands.cpp:679`): проверка `playerNum`, разбор `cmdID/timeout/options/numParams/
   params`, `selectedUnitsHandler.NetOrder(c, playerNum)`.
4. `CSelectedUnitsHandler::NetOrder` вызывает `selectedUnitsAI.GiveCommandNet(c, playerNum)` и
   `eoh->PlayerCommandGiven(...)` ([SelectedUnitsHandler.cpp:725](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.cpp#L725) — `VERIFIED_SOURCE`).
5. `CSelectedUnitsHandlerAI::GiveCommandNet()` ([SelectedUnitsAI.cpp:88](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L88)):
   - проверяет `netPlayer->CanControlTeam(unit->team)` (важно: клиент не доверяет отправителю);
   - для одного юнита — `unit->commandAI->GiveCommand(c, playerNum, true, false)` (synced, fromSynced=true,
     fromLua=false); для групп — формирование/групповые команды (front/speed/formation) и вызовы `GiveCommand`
     для каждого подконтрольного юнита;
   - `GiveCommand` → `GiveCommandReal` (виртуальный, переопределён `CBuilderCAI`/`CFactoryCAI`/`CMobileCAI`/
     `CAirCAI`) → проверка `AllowedCommand`, `AllowCommand` Lua call-in, очередь `commandQue`; выполнение
     команд происходит в `SlowUpdate()`/`FinishCommand()` в последующих кадрах.
6. `NETMSG_TEAM` (`RESIGN`/`GIVEAWAY`) и `NETMSG_SHARED`/`NETMSG_ALLIANCE` также обрабатываются в
   `ClientReadNet()` и меняют synced-состояние (`CPlayer::StartSpectating`, `GiveEverythingTo`, `ChangeTeam`,
   `teamHandler.SetAlly`) ([NetCommands.cpp:1151](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1151) — `VERIFIED_SOURCE`).

## 4. Порядок обновления внутри `CUnitHandler::Update()`

```mermaid
flowchart LR
  A[DeleteUnits] --> B[UpdateUnitMoveTypes]
  B --> C[QueueDeleteUnits]
  C --> D[UpdateUnitLosStates]
  D --> E[SlowUpdateUnits<br/>порция 1/15 кадров]
  E --> F[UpdateUnits<br/>все активные юниты]
  F --> G[for_mt_chunk:<br/>UpdateState + UpdateWeaponVectors]
  G --> H[SendPhysicalStateEvents<br/>в порядке activeUnits]
  H --> I[UpdateUnitWeapons]
```

- `activeUnits` — `std::vector<CUnit*>`; юнит добавляется в конец (`InsertActiveUnit`), удаляется `erase` при
  `DeleteUnit` ([UnitHandler.cpp:172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L172), [UnitHandler.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L277) — `VERIFIED_SOURCE`).
- `SlowUpdateUnits()` сбрасывает курсор `activeSlowUpdateUnit` при `(gs->frameNum % 15) == 0`, обновляет
  `activeUnits[idxBeg..idxEnd)`, где `logicalCnt = size/15 + 1`; новые юниты, добавленные позже, могут
  пропустить текущую порцию до следующего цикла.
- Параллельный проход `for_mt_chunk(0, activeUnits.size(), ..., 1, 64)` вычисляет `UpdateState()` только для
  `idx < activeUnitCount` (юниты, существовавшие на начало кадра) и `UpdateWeaponVectors()` для всех; события
  физического состояния отправляются **последовательно** после параллельной части — это важно для
  детерминизма событий Lua.
- Публичные `for_mt` не должны изменять synced-состояние произвольным образом: см.
  [../multithreading/synchronization.md](../multithreading/synchronization.md) и
  [../networking/desync.md](../networking/desync.md).

## 5. Детерминизм и sync

- `SimFrame()` окружён `ENTER_SYNCED_CODE()`/`LEAVE_SYNCED_CODE()`, все обращения к synced-типам фиксируются в
  `CSyncChecker` ([SyncChecker.h:20](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncChecker.h#L20)).
- `ASSERT_SYNCED(gsRNG.GetGenState())` в начале и конце проверяет, что synced RNG не был использован вне/некорректно;
  в debug-сборках `DEBUG_SYNC_MT_CHECK` проверяет поток для `CSyncChecker::Sync`.
- Изменение порядка вызовов в `SimFrame()` (например, перенос `eventHandler.GameFrame` после
  `unitHandler.Update`) меняет последовательность операций и может сломать совместимость реплеев/сетевых
  матчей; любые изменения требуют проверки `synctest` и синхронизации версий (см.
  [../engine-development/modifying-simulation.md](../engine-development/modifying-simulation.md)).
- `DumpState(-1,-1,1,nullopt)` в конце каждого кадра в сборке с `DUMP`? — вызов присутствует в коде безусловно
  (если `DumpState` не активен, он ничего не делает; фактическая запись управляется настройками/сборкой —
  см. `rts/System/Sync/DumpState.cpp`).
- `eventHandler.GameFrame()` вызывается после `UpdatePreFrame` и до обновления юнитов; `GameFramePost` — после
  всех подсистем; `GameStart`/`GamePreload` — на этапе загрузки/старта.

## 6. Ограничения

- Порядок и количество юнитов в `activeUnits` зависит от истории добавления/удаления; для детерминизма
  сохраняйте одинаковый порядок операций и не используйте адреса/хэши контейнеров (`unordered_map`) в
  synced-логике.
- `unitScriptEngine->Tick(tickMs)` использует целочисленный `tickMs = 1000 / GAME_SPEED` (33), поэтому
  игровое время скриптов немного расходится с реальным (комментарий в коде).
- `SimFrame()` включает unsynced-вызовы (`sound->NewFrame`, `eoh->Update`, UI groups) внутри synced-секции; они
  не должны влиять на synced-состояние. На это стоит обращать внимание при добавлении нового кода в `SimFrame`.
- В `HEADLESS` сборке после кадра выполняется сон, чтобы не занимать 100% CPU; в интерактивной — темп задаёт
  сервер/очередь.
