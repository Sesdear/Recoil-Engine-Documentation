# Игровой цикл (main loop)

Страница разбирает главный цикл Recoil Engine: как `SpringApp::Update()` чередует `Update()`/`Draw()` контроллера, как `CGame::Update()` внутри synced-секции читает сеть и запускает несколько `SimFrame()`, и как устроены `UpdateUnsynced()`, `Draw()` и интерполяция времени. Она нужна C++-разработчику, который меняет тайминги, сетевую обработку, кадровую логику или интерполяцию рендера.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Общая схема

```mermaid
sequenceDiagram
  participant TL as Главный поток (SpringApp::Run)
  participant UP as SpringApp::Update
  participant CG as CGame::Update
  participant CL as ClientReadNet
  participant SF as CGame::SimFrame
  participant UD as CGame::UpdateUnsynced
  participant DR as CGame::Draw
  participant NT as CNetProtocol/сервер

  loop пока !gu->globalQuit
    TL->>UP: configHandler->Update(), UpdateWindow/UpdateTimer
    UP->>CG: activeController->Update()
    CG->>CG: jobDispatcher.Update()
    CG->>NT: clientNet->Update()
    CG->>CL: ClientReadNet() (synced section)
    CL->>CL: взять пакеты из очереди до лимита времени
    loop на каждый NETMSG_NEWFRAME/KEYFRAME
      CL->>SF: SimFrame()
      SF-->>NT: SendSyncResponse(checksum) [SYNCCHECK]
    end
    CG->>CG: проверка timeout/reconnect, OOM Lua
    UP->>UD: CLoadLock + activeController->Draw()
    UD->>UD: timings/interpolation, HUD, eventHandler.Update()
    UD->>DR: продолжение Draw() после UpdateUnsynced()
    DR->>DR: DrawGenesis, worldDrawer.Draw, screen, swap
  end
```

## 2. `SpringApp::Update()`

`SpringApp::Update()` ([SpringApp.cpp:884](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L884) — `VERIFIED_SOURCE`):

1. `configHandler->Update()` — применяет накопленные изменения конфигурации (наблюдатели).
2. `globalRendering->UpdateWindow()`, `globalRendering->UpdateTimer()` — обработка окна и таймера.
3. `retc = activeController->Update()` (если контроллер не `nullptr`). `Update` может сменить/удалить
   `activeController`.
4. `auto lock = CLoadLock::GetUniqueLock(); swap = retc && activeController != nullptr && activeController->Draw();`
   — под `CLoadLock` (защита GL-контекста при многопоточной загрузке/рендере).
5. `globalRendering->SwapBuffers(swap, false)` — всегда вызывается, даже если `swap=false` («always swap by
   default, not doing so can upset some drivers»).

## 3. `CGame::Update()` (симуляционно-сетевая часть)

`CGame::Update()` ([Game.cpp:1187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1187) — `VERIFIED_SOURCE`):

- `RECOIL_DETAILED_TRACY_ZONE`, `good_fpu_control_registers("CGame::Update")` — проверка FPU-режима;
- `jobDispatcher.Update()` — таймерные задачи `JobDispatcher` (GC, профайлер);
- `clientNet->Update()` — обновление транспорта (принимает UDP-пакеты, ACK/NAK, таймеры);
- при записи видео (`videoCapturing->AllowRecord()`) и наличии `gameServer` — `gameServer->CreateNewFrame(false, true)`
  (пошаговая симуляция под запись);
- `ENTER_SYNCED_CODE(); SendClientProcUsage(); ClientReadNet(); ... LEAVE_SYNCED_CODE();` — **вся обработка сети и
  запуск симуляционных кадров происходит внутри synced-секции**;
  - `SendClientProcUsage()` раз в секунду отправляет серверу `NETMSG_CPU_USAGE` (оценка загрузки CPU с учётом
    draw-load);
  - `ClientReadNet()` разбирает пакеты и вызывает `SimFrame()` (см. §4);
  - если `!gameOver`: при `clientNet->NeedsReconnect()` вызывает `AttemptReconnect(...)`;
  - при `clientNet->CheckTimeout(0, gs->PreSimFrame())` вызывает `GameEnd({}, true)`;
- после synced-секции проверяет `spring_lua_alloc_get_error(&error)`: при OOM Lua логирует `L_FATAL` в лог и
  `CLIENT_NETLOG`, а при `[OOM] synced=1` выставляет `gu->globalQuit = true` (принудительный рестарт, чтобы не
  продолжать desync);
- возвращает `true` (контроллер жив).

## 4. `ClientReadNet()`: очередь, догон и `SimFrame()`

`CGame::ClientReadNet()` ([NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259) — `VERIFIED_SOURCE`) разбит на три смысловые части.

### 4.1 Оценка очереди и скорость потребления

1. `UpdateNumQueuedSimFrames()` — читает очередь `Peek` без извлечения:
   - обрабатывает `NETMSG_PING` (вызывает `eventHandler.Pong`, удаляет пакет из буфера) и
     `NETMSG_GAME_FRAME_PROGRESS` (вызывает unsynced `eventHandler.GameProgress`, удаляет пакет);
   - считает количество `NETMSG_NEWFRAME/KEYFRAME` (`GetNumQueuedSimFrameMessages(maxFrames)`);
   - если клиент — хост (`gameServer != nullptr`), буфера нет, ранний выход;
   - иначе вычисляет `consumeSpeedMult`:
     - при `UseNetMessageSmoothingBuffer=true` — сглаженная оценка `GAME_SPEED * gs->speedFactor + lastNumQueuedSimFrames - 2 * gs->speedFactor`;
     - иначе — `GAME_SPEED * gs->speedFactor + numQueuedFrames/2 - 1`;
   - при пустой очереди `msgProcTimeLeft` сбрасывается в `-1000 * gs->speedFactor`, чтобы подождать следующий кадр.
2. `UpdateNetMessageProcessingTimeLeft()` — начисляет бюджет обработки (`msgProcTimeLeft += consumeSpeedMult * deltaReadNetTime.ms`), кроме случая `gameServer != nullptr` (хост), где бюджет фиксирован, чтобы `ClientReadNet` возвращался не реже, чем раз в 15 sim-кадров и успевал рендерить/обрабатывать ввод.
3. `GetNetMessageProcessingTimeLimit()` — ограничивает время в `ClientReadNet` по `MinSimDrawBalance`/`MinDrawFPS` и средним временам sim/draw кадров, clamp `[5 мс, 1000/MinDrawFPS]`.

### 4.2 Цикл разбора пакетов

4. Цикл `while (msgProcTimeLeft > 0 && now < msgProcEndTime)`:
   - `clientNet->Peek(0)` для подмены `NETMSG_SYNCRESPONSE` при `DemoFromDemo`+godmode;
   - `clientNet->GetData(gs->frameNum)` (пишет пакет в клиентское демо, если оно есть);
   - `switch (packetCode)` — обработка сообщений (см. [../multiplayer/protocol.md](../multiplayer/protocol.md));
   - `NETMSG_NEWFRAME`/`NETMSG_KEYFRAME`: `msgProcTimeLeft -= 1000.0f; SimFrame();` затем при `SYNCCHECK` отправляет `NETMSG_SYNCRESPONSE(gu->myPlayerNum, gs->frameNum, CSyncChecker::GetChecksum())`, сохраняет `CSyncChecker::SetPrevChecksum(...)`, кэширует checksum для демо и каждые 4096 кадров сбрасывает `CSyncChecker::NewFrame()`.

**Итог:** симуляционных кадров за один `Update()` может быть несколько (догон при отставании/загрузке) или ноль — темп задаётся `msgProcTimeLeft` и серверной очередью.

## 5. `SimFrame()` vs `UpdateUnsynced()` vs `Draw()`

| Функция | Секция | Краткое содержание | Источник |
|---|---|---|---|
| `CGame::SimFrame()` | synced (`ENTER_SYNCED_CODE`) | `gs->frameNum++`, `CSyncChecker::NewGameFrame` (при `SYNC_HISTORY`), сброс статистик Lua-аллокатора раз в `GAME_SPEED` кадров, обновления unsynced-сервисов (если `!skipping`: `waitCommandsAI`, `geometricObjects`, `sound->NewFrame`, `eoh->Update`, UI groups, FPSUnitController), затем детерминированная симуляция | [Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741) |
| `CGame::UpdateUnsynced(currentTime)` | unsynced | Обновляет тайминги (`globalRendering->lastFrameStart/lastFrameTime`, `gu->gameTime/modGameTime`, `avgFrameTime`, `simFPS`), интерполяцию `timeOffset`/`weightedSpeedFactor`/`SmoothTimeOffset`, `eventHandler.UpdateTimeOffset`; при `skipping` — `DrawSkip()`; камеру, HUD, ввод, `luaUI/luaGaia/luaRules->CheckStack()`, `infoConsole`, `mouse`, `guihandler`, `commandDrawer`, `eventHandler.Update()`, `worldDrawer.Update(newSimFrame)`, `transformsUploader/modelUniformsUploader` | [Game.cpp:1235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1235) |
| `CGame::Draw()` | main thread/GL | Вызывает `UpdateUnsynced(currentTimePreUpdate)`, если тот вернул `true` — выходит без рендера; иначе `RmlGui::Update`, GL debug groups, `eventHandler.DrawGenesis`, `minimap->Update`, `worldDrawer.Draw` (внутри `sceneTarget.BeginFrame`), `sceneTarget.Present(AfterWorld)`, экранные эффекты/HUD/RmlGui/minimap/курсор, `eventHandler.DrawScreenPost`, `videoCapturing->RenderFrame()` при записи, `avgDrawFrameTime` | [Game.cpp:1488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1488) |

## 6. Время, скорость и интерполяция

- `GAME_SPEED = 30` (фиксированных sim-кадров в секунду при `speedFactor=1`), `INV_GAME_SPEED = 1/30`
  ([GlobalConstants.h:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52) — `VERIFIED_SOURCE`).
- `gs->frameNum` стартует с `-1` (`PreSimFrame() == (frameNum == -1)`); первый `SimFrame()` инкрементирует до `0`.
  `gs->speedFactor` — фактическая скорость (может быть снижена lag protection), `gs->wantedSpeedFactor` —
  желаемая пользователем/сервером; фактические `wantedSimFPS = speedFactor * GAME_SPEED` (см. комментарии в
  `GlobalSynced.h`) ([GlobalSynced.h:67](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalSynced.h#L67), [GlobalSynced.h:96](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalSynced.h#L96) — `VERIFIED_SOURCE`).
- `globalRendering->timeOffset` — коэффициент интерполяции рендера между предыдущим и текущим sim-кадром
  (`0..1`, допускается до `1.3` при коррекции); `weightedSpeedFactor = 0.001f * gu->simFPS`;
  `lastFrameTime` обновляется в `SimFrame()` (момент прихода кадра), а `timeOffset` вычисляется в
  `UpdateUnsynced()` как `(currentTime - lastFrameTime).ms * weightedSpeedFactor`.
  ([GlobalRendering.h:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.h#L114), [Game.cpp:1235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1235) — `VERIFIED_SOURCE`)
- `SmoothTimeOffset` (0=выкл, -1=форсированный 0.5, 1..20=сглаживание) корректирует `timeOffset` в
  `UpdateUnsynced()`; `eventHandler.UpdateTimeOffset(...)` (LuaUI call-in) может переопределить `timeOffset` и
  `presentedFrameTime` (clamp `[-0.5, 1.5]`, `MAX_PRESENTED_SECS_NO_PERIOD=0.25`).
  ([Game.cpp:1350](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1350) — `VERIFIED_SOURCE`).
- При `gs->paused` сервер в обычном режиме не создаёт новые кадры: в `CGameServer::CreateNewFrame` `normalFrame = !isPaused && !vidRecording`, а `videoFrame = !isPaused && fixedFrameTime`; поэтому клиент не получает `NEWFRAME`/`KEYFRAME` и `SimFrame()` не вызывается. `UpdateUnsynced()` продолжает рендерить и обновлять HUD, а `modGameTime` не растёт из-за множителя `(1 - gs->paused)`. Исключение — команда `/singlestep` (`singleStep = fixedFrameTime && !vidRecording`), которая при паузе создаёт ровно один кадр.
- `gu->gameTime`/`gu->modGameTime` обновляются по реальному времени в `UpdateUnsynced()`; `totalGameTime`
  накапливает время только при `playing && !gameOver`.

## 7. Таймерные задачи `JobDispatcher`

`CGame::AddTimedJobs()` ([Game.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L306)):

- `EventHandler::CollectGarbage` с частотой `GAME_SPEED` (30 Гц): если `luaGCControl == 1` или с последнего
  сетевого кадра прошло больше `5000 / (GAME_SPEED * gs->speedFactor)` мс, вызывает
  `eventHandler.CollectGarbage(false)`; всегда вызывает `CInputReceiver::CollectGarbage()`.
- `Profiler::Update` с частотой 1 Гц — `CTimeProfiler::GetInstance().Update()`.

`JobDispatcher` (`rts/Game/GameJobDispatcher.h`) — простая очередь `std::priority_queue` задач по времени
(`Job::f`, `freq`, `catchUp`, `startDirect`), обновляется в начале `CGame::Update()`.

## 8. Связь с серверным рантаймом

Сервер (`CGameServer::UpdateLoop`) работает в отдельном потоке `netcode` и сам по себе не имеет «draw loop»:
он вызывает `UDPListener::Update(loopSleepTime)`, затем `ServerReadNet()` (входящие пакеты) и `Update()`
(`CheckForGameStart`/`CreateNewFrame`, `LagProtection`, `hostif->GetChatMessage`, проверка `pregameTimeout` и
наличия клиентов) ([GameServer.cpp:825](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L825), [GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798) — `VERIFIED_SOURCE`).
`CreateNewFrame()` генерирует `NEWFRAME`/`KEYFRAME` с учётом `internalSpeed` и ограничений локального клиента;
`GAME_FRAME_PROGRESS` отправляется каждые `GAME_SPEED * 5` кадров (каждый 5-й игровой кадр) в обход кеша
([GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662) — `VERIFIED_SOURCE`).

## 9. Типичные ошибки

| Симптом | Вероятная причина | Где смотреть |
|---|---|---|
| Микро-фризы/рывки при 60 Гц рендере | Очередь `NETMSG_NEWFRAME` пустеет, `UseNetMessageSmoothingBuffer`/`timeOffset` не сглаживают | `NetCommands.cpp:161`, `Game.cpp:1235`, `SmoothTimeOffset` |
| Симуляция ускорена/замедлена | `LagProtection`/`speedFactor`/`internalSpeed` | `GameServer.cpp:910`, `NetCommands.cpp:403` |
| Игра зависла в pause | `gs->paused=true` (нет `NEWFRAME` от сервера); локальная пауза vs сетевая | `NetCommands.cpp:384`, `GameServer.cpp:1100` |
| `accumulated time`/desync при записи видео | `CreateNewFrame(false, true)` форсирует фиксированный шаг; сервер тоже создаёт кадры | `Game.cpp:1197`, `GameServer.cpp:2662` |
| Lua OOM | `spring_lua_alloc_get_error` в `Game::Update` | `Game.cpp:1217`, [../memory-management/lua-gc.md](../memory-management/lua-gc.md) |

## 10. Связанные материалы

- [application-lifecycle.md](application-lifecycle.md) — контроллеры и `SpringApp::Run()/Update()`.
- [simulation-loop.md](simulation-loop.md) — что именно происходит внутри `SimFrame()`.
- [rendering-loop.md](rendering-loop.md) — что происходит внутри `UpdateUnsynced()` и `Draw()`.
- [network-subsystem.md](network-subsystem.md) — `CNetProtocol`/`CGameServer` и буферы пакетов.
- [subsystem-interactions.md](subsystem-interactions.md) — сводные диаграммы потоков.
- [../networking/desync.md](../networking/desync.md), [../multithreading/index.md](../multithreading/index.md).
- [../engine-development/modifying-simulation.md](../engine-development/modifying-simulation.md) — изменения таймингов/симуляции.

## Следующий шаг

[Разобрать порядок симуляции (`SimFrame`) →](simulation-loop.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/System/SpringApp.cpp` (`Update`, `Run`), `rts/Game/Game.cpp` (`Update`, `UpdateUnsynced`, `Draw`, `SimFrame`, `ClientReadNet`), `rts/Net/NetCommands.cpp`, `rts/Net/GameServer.cpp`, `rts/Rendering/GlobalRendering.h`, `rts/System/Misc/SpringTime.*`, `rts/Sim/Misc/GlobalSynced.h`, `rts/Sim/Misc/GlobalConstants.h`, `rts/Game/GameJobDispatcher.h`.

    Ключевые ссылки: [SpringApp.cpp:884](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L884), [SpringApp.cpp:918](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L918), [Game.cpp:1187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1187), [Game.cpp:1235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1235), [Game.cpp:1350](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1350), [Game.cpp:1488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1488), [Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741), [Game.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L306), [NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259), [NetCommands.cpp:161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L161), [NetCommands.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L384), [NetCommands.cpp:403](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L403), [GameServer.cpp:825](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L825), [GameServer.cpp:910](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L910), [GameServer.cpp:1100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1100), [GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662), [GameServer.cpp:2680](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2680), [GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798), [GlobalConstants.h:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52), [GlobalSynced.h:67](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalSynced.h#L67), [GlobalSynced.h:96](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalSynced.h#L96), [GlobalRendering.h:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.h#L114).

    Статус: схема, функции, пороги и ссылки — `VERIFIED_SOURCE`; неопределённость про паузу уточнена по `CGameServer::CreateNewFrame` (обычные кадры при `isPaused` не создаются; `/singlestep` использует ветку `singleStep`). Сборка/запуск не выполнялись.
