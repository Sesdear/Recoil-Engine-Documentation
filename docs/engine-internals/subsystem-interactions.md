# Взаимодействие подсистем

Страница показывает, как подсистемы Recoil Engine связаны во время выполнения: запуск и загрузка контента, кадр симуляции и сеть, главный поток `Update → Draw`, событийная шина и владение состоянием. Она нужна C++-разработчику, который проектирует изменение на стыке подсистем и хочет увидеть всю цепочку вызовов и точки, где чаще всего возникают ошибки.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Детали каждой подсистемы — на отдельных страницах раздела.

## 1. Запуск и загрузка контента

```mermaid
flowchart LR
  CLI["CLI/start script<br/>SpringApp::Startup"] --> PG["CPreGame<br/>StartServer / UpdateClientNet"]
  PG -->|"GameData/setupText"| GS["CGameSetup / GameData"]
  PG -->|"isHost"| SRV["CGameServer"]
  PG -->|"client"| UDP["CNetProtocol / UDPConnection"]
  PG -->|"SETPLAYERNUM"| LS["CLoadScreen<br/>CGameLoadThread (LoadingMT)"]
  LS --> CG["CGame::Load"]
  CG --> VFS["CVFSHandler / CArchiveScanner<br/>Start script → archives"]
  VFS --> DEFS["CUnitDefHandler / CWeaponDefHandler<br/>CFeatureDefHandler / MoveDefHandler"]
  CG --> LUA["LuaRules/LuaGaia/LuaUI<br/>LoadFreeHandler"]
  CG --> UI["Интерфейс, keybindings, commands"]
  CG --> PATH["IPathManager<br/>HAPFS/QTPFS Finalize"]
  CG --> SND["ISound<br/>LoadSoundDefs"]
```

- `CPreGame::StartServer` (хост) или `GameDataReceived` (клиент) наполняет `CGameSetup`/`GameData`; `CGameSetup::Init`
  читает TDF-скрипт, `GameData::Pack` упаковывает start script + SHA-512 + seed для передачи ([PreGame.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L277), [GameData.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.cpp#L70) — `VERIFIED_SOURCE`).
- `AddMapArchivesToVFS`/`AddModArchivesToVFS` добавляют архивы в `CVFSHandler`; `CArchiveScanner` предоставляет
  SHA-512 хэши и `ArchiveFromName`; `CGame::LoadMap/LoadDefs` читают файлы уже через VFS ([PreGame.cpp:248](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L248), [Game.cpp:356](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356) — `VERIFIED_SOURCE`).
- `CGame::LoadLua` загружает `LuaRules` и `LuaGaia` (split synced/unsynced) и `LuaUI`; при save — `LoadGame()` и
  повторный `LoadLua(false, true)` для unsynced; `LoadSkirmishAIs` создаёт локальные AI. `GamePreload` call-in
  вызывается до `loadDone` ([Game.cpp:455](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L455), [Game.cpp:898](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L898) — `VERIFIED_SOURCE`).

## 2. Кадр симуляции и сеть

```mermaid
flowchart TB
  UDP["UDPConnection / CLocalConnection"] -->|"RawPacket"| NP["CNetProtocol::GetData"]
  NP --> CRN["CGame::ClientReadNet"]
  CRN -->|"NEWFRAME/KEYFRAME"| SF["CGame::SimFrame"]
  CRN -->|"COMMAND/SELECT"| SUH["CSelectedUnitsHandler / SelectedUnitsAI"]
  CRN -->|"CCOMMAND"| SGC["SyncedGameCommands"]
  CRN -->|"LUAMSG"| LH["CLuaHandle::HandleLuaMsg"]
  SF --> EV["CEventHandler<br/>GameFrame/GameFramePost/unit events"]
  EV --> LUA["synced LuaRules/LuaGaia"]
  SF --> UH["CUnitHandler"]
  SF --> PH["CProjectileHandler / CFeatureHandler"]
  SF --> PM["IPathManager"]
  SF --> EOH["CEngineOutHandler"]
  SF --> SYNC["CSyncChecker (hash assignments)"]
  CRN -->|"SYNCRESPONSE"| NP
  NP -->|"Send"| UDP
  SUH -->|"COMMAND/SELECT"| NP
  EOH -->|"AICOMMAND"| NP
```

| Взаимодействие | Направление | Механизм | Источник |
|---|---|---|---|
| Сеть → симуляция | `CNetProtocol` → `CGame::ClientReadNet` → `SimFrame`/`NetOrder` | `GetData` каждые итерации `ClientReadNet`; очередь кадров сглаживается | `NetCommands.cpp:259` |
| Симуляция → сеть | `CSelectedUnitsHandler::SendCommand`, AI callback, LuaUnsyncedCtrl | `CBaseNetProtocol::Send*` → `CNetProtocol::Send` | `SelectedUnitsHandler.cpp:1010` |
| Симуляция → Lua | `eventHandler.*` из `CUnitHandler`, `CGame::SimFrame`, LuaSyncedCtrl | виртуальные `CEventClient`-методы → `CLuaHandle::RunCallInTraceback` | `EventHandler.cpp:63`, `LuaHandle.cpp:354` |
| Lua → симуляция | `Spring.CreateUnit`, `GiveOrderToUnit`, `SetUnitHealth`, ... | прямые вызовы `LuaSyncedCtrl` в synced-контексте; `SendToUnsynced`/сеть для unsynced | `LuaSyncedCtrl.cpp:125` |
| Симуляция → AI | `eoh->Update/UnitCreated/...` | `CEngineOutHandler` → `CSkirmishAIWrapper` | `EngineOutHandler.cpp:128` |
| AI → симуляция | callback `AICallback`/команды | `CBaseNetProtocol::SendAICommand` → сервер → `NetCommands` → `AINetOrder` | `NetCommands.cpp:756` |
| Симуляция → аудио | `sound->NewFrame()`, `eoh` и т.п. | вызовы из `SimFrame` (unsynced-часть), звуковой поток отдельно | `Game.cpp:1741`, `Sound.cpp:826` |
| Симуляция → рендер | `CWorldObject` prev/current трасформации, `eventHandler.Draw*` | `UpdateUnsynced`/`Draw` читают `gs`/объекты только на чтение; GL в главном потоке | `Game.cpp:1235`, `Game.cpp:1488` |
| Рендер → Lua | `LuaOpenGL`, `Draw*` call-in | `LuaHandle::Draw*` вызывает Lua-функции в главном потоке | `WorldDrawer.cpp:323`, `LuaHandle.cpp` |
| Сеть ↔ демо | `CNetProtocol::GetData`/`CGameServer::Broadcast` | запись пакетов в `CDemoRecorder`; чтение `CDemoReader` в `SendDemoData` | `NetProtocol.cpp:129`, `GameServer.cpp:480` |
| Симуляция ↔ сохранение | `CregLoadSaveHandler` | `CR_*` сериализация состояния; `CGame::Load` восстановление; `PostLoad` | `CregLoadSaveHandler.cpp:347`, `Game.cpp:455` |

## 3. Главный поток: Update → Draw

```mermaid
sequenceDiagram
  participant SA as SpringApp::Update
  participant CG as CGame::Update
  participant NET as netcode thread/CNetProtocol
  participant SIM as SimFrame
  participant UNS as UpdateUnsynced
  participant DR as Draw
  participant GL as OpenGL/GLFW-like SDL

  SA->>CG: activeController->Update()
  CG->>NET: clientNet->Update()
  CG->>CG: ClientReadNet() [synced]
  CG->>SIM: SimFrame() × N (по NEWFRAME/KEYFRAME)
  SIM-->>NET: SendSyncResponse
  SA->>UNS: под CLoadLock: activeController->Draw()
  UNS->>UNS: время/интерполяция, камера, ввод, eventHandler.Update
  UNS->>DR: worldDrawer.Update/GenerateIBLTextures + Draw
  DR->>GL: glDraw*, SceneTarget, SwapBuffers
```

- `CGame::Update()` выполняет `jobDispatcher.Update()` (GC/профайлер), `clientNet->Update()`, затем synced-часть с
  `ClientReadNet()`, проверкой reconnect/timeout и обработкой Lua OOM ([Game.cpp:1187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1187) — `VERIFIED_SOURCE`).
- `SpringApp::Update()` берёт `CLoadLock` вокруг `Draw()`; `Draw()` начинается с `UpdateUnsynced()`, который
  обновляет тайминги/интерполяцию и вызывает `eventHandler.Update()` до `worldDrawer.Draw()` ([SpringApp.cpp:884](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L884), [Game.cpp:1488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1488) — `VERIFIED_SOURCE`).
- Синхронизация между главным потоком и потоком `netcode`/`heartbeat` осуществляется через
  `CNetProtocol::serverConnMutex`, `CGameServer::gameServerMutex`, `CLocalConnection` mutex; см.
  [../multithreading/synchronization.md](../multithreading/synchronization.md).

## 4. Событийная шина

```mermaid
flowchart LR
  Engine["Движок: SimFrame, UpdateUnsynced, Draw, ввод"] --> EH["CEventHandler"]
  EH -->|"synced events"| Syn["LuaRules/LuaGaia synced<br/>(CLuaHandle synced=true)"]
  EH -->|"unsynced events"| Uns["LuaRules/LuaGaia unsynced, LuaUI, C++ клиенты<br/>(synced=false)"]
  EH -->|"Draw*"| UI["LuaUI / LuaMenu / LuaIntro"]
  EH -->|"фильтр CanReadAllyTeam"| Visibility["Unit/Feature события только видимым клиентам"]
```

- `Events.def` задаёт флаги `MANAGED_BIT`/`UNSYNCED_BIT`/`CONTROL_BIT`; `CEventHandler::AddClient` подписывает
  клиента на события, где `WantsEvent` истинно, и `InsertEvent` не пускает synced-клиента на `UNSYNCED`-события
  ([Events.def:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Events.def#L24), [EventHandler.cpp:63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.cpp#L63) — `VERIFIED_SOURCE`).
- `CEventHandler` не знает о потоках; вызовы происходят из тех потоков, откуда движок вызывает события
  (`SimFrame` — главный поток; загрузочные call-in — поток загрузки/главный в зависимости от `LoadingMT`).
  Подробнее — [event-system.md](event-system.md).

## 5. Владение состоянием

| Состояние | Владелец/подсистема | Кто читает/пишет | Ограничение |
|---|---|---|---|
| `gs->frameNum`, `speedFactor`, `wantedSpeedFactor`, `paused`, `cheatEnabled`, `godMode`, `useLuaGaia` | `CGlobalSynced` (`rts/Sim/Misc/GlobalSynced.*`) | Симуляция, синхронизированный код, сеть (`NETMSG_PAUSE`, `INTERNAL_SPEED`, `USER_SPEED`) | Только synced-контекст/детерминированно |
| `gu->*` (myPlayerNum, gameTime, spectating, globalQuit, ...) | `CGlobalUnsynced` (`rts/Game/GlobalUnsynced.*`) | UI/клиент/загрузчик | Unsynced, не влияет на симуляцию напрямую |
| `CGame::playing/gameOver/loadDone` | `CGame` | Контроллер загрузки/сети/рендера | `loadDone`/`gameOver` — atomic |
| `CUnitHandler`, `CFeatureHandler`, `CProjectileHandler` | `CGame::KillSimulation`/`Load` | sim/рендер (read) | Разрушаются в `KillSimulation`, не переживают reload |
| `CVFSHandler`/`CArchiveScanner` | `FileSystemInitializer` | Все подсистемы | `vfsMutex`/`scannerMutex`; нельзя менять архивы во время чтения без синхронизации |
| `CNetProtocol`/`CGameServer`/demo | `CGame`/`SpringApp` | Сеть, ClientReadNet, серверный поток | Мьютексы/спинлоки; `packetCache` растёт при spectate/reconnect |
| Луа-состояния | `CLuaHandle`/`CSplitLuaHandle` | Lua call-in/out, движок | GC отдельно; synced/unsynced раздельно; не потокобезопасно |

## 6. Точки связности, которые чаще всего ломают при изменениях

1. **`SimFrame` порядок**: изменение порядка обновлений или добавление недетерминированных вызовов ломает sync
   (см. [simulation-loop.md](simulation-loop.md), [../networking/desync.md](../networking/desync.md)).
2. **`ClientReadNet`/`CGameServer::ProcessPacket`**: новый `NETMSG_*` требует обновления `NetMessageTypes.h`,
   `BaseNetProtocol`, `ProtocolDef`, обработчиков на сервере и клиенте, а также учёта в демо/версии
   (см. [../multiplayer/protocol.md](../multiplayer/protocol.md)).
3. **Lua call-in/API**: регистрация в нужном `PushEntries` и контексте (synced/unsynced), doc-комментарии для
   lua-doc-extractor, тесты; см. [lua-bindings.md](lua-bindings.md), [../engine-development/adding-lua-api.md](../engine-development/adding-lua-api.md).
4. **VFS/архивы**: порядок добавления архивов (mutators → mod, base) и кэш `CFileHandler`; изменения в VFS
   затрагивают `ArchiveScanner`/`unitsync`/`pr-downloader` (см. [vfs.md](vfs.md)).
5. **Потоки**: любые новые фоновые задачи должны соблюдать `CLoadLock` (GL), `CModelsLock`, `gameServerMutex`,
   `serverConnMutex`, не трогать Lua/симуляцию; см. [../multithreading/index.md](../multithreading/index.md).

## 7. Типичные ошибки на стыках подсистем

| Симптом | Причина | Как проверить/исправить |
|---|---|---|
| Desync после изменения порядка обновлений | Затронут порядок `SimFrame()` или synced-вызовы Lua | Сверьте [simulation-loop.md](simulation-loop.md), запустите `synctest`/`streflop-float-test` |
| Новый `NETMSG_*` не доходит/ломает демо | Не обновлены все звенья протокола (`NetMessageTypes.h`, `BaseNetProtocol`, `ProtocolDef`, обработчики, demo) | Пройдите цепочку из §2/§6.2 и [../multiplayer/protocol.md](../multiplayer/protocol.md) |
| Lua-функция доступна не везде | Неверный контекст регистрации (`PushEntries`) | См. [lua-bindings.md](lua-bindings.md), [../engine-development/adding-lua-api.md](../engine-development/adding-lua-api.md) |
| Файл не найден у части игроков/после изменения VFS | Разный порядок/состав архивов или кэш `CFileHandler` | См. [vfs.md](vfs.md), `AddModArchivesToVFS`/`ArchiveScanner` |
| Падение/гонка после добавления фоновой задачи | Нарушены блокировки (`CLoadLock`, `CModelsLock`, `gameServerMutex`, `serverConnMutex`) или потоки трогают Lua/симуляцию | Сверьте §5 и [../multithreading/index.md](../multithreading/index.md) |
| Симуляция читает `gu->*`/настройки, различающиеся у клиентов | Нарушено владение состоянием из §5 | Разделите synced/unsynced-данные; см. [../networking/desync.md](../networking/desync.md) |

## 8. Связанные материалы

- [index.md](index.md) — карта раздела и общая архитектура.
- [application-lifecycle.md](application-lifecycle.md), [game-loop.md](game-loop.md), [simulation-loop.md](simulation-loop.md), [rendering-loop.md](rendering-loop.md).
- [network-subsystem.md](network-subsystem.md), [event-system.md](event-system.md), [lua-bindings.md](lua-bindings.md), [vfs.md](vfs.md).
- [../multiplayer/protocol.md](../multiplayer/protocol.md), [../multiplayer/architecture.md](../multiplayer/architecture.md), [../networking/desync.md](../networking/desync.md).
- [../multithreading/index.md](../multithreading/index.md), [../memory-management/index.md](../memory-management/index.md).

## Следующий шаг

[Изучить точки расширения движка →](extension-points.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Game/Game.cpp`, `rts/System/SpringApp.cpp`, `rts/Net/GameServer.cpp`, `rts/Net/NetCommands.cpp`, `rts/Lua/LuaHandle*`, `rts/Sim/**`, `rts/Rendering/**`, `rts/ExternalAI/**`, `rts/System/FileSystem/**`, `rts/Game/PreGame.cpp`, `rts/Game/GameData.cpp`, `rts/System/Events.def`, `rts/System/EventHandler.cpp`.

    Ключевые ссылки: [PreGame.cpp:248](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L248), [PreGame.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L259), [PreGame.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L277), [GameData.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.cpp#L70), [Game.cpp:356](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356), [Game.cpp:455](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L455), [Game.cpp:898](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L898), [Game.cpp:1187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1187), [Game.cpp:1235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1235), [Game.cpp:1488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1488), [Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741), [SpringApp.cpp:884](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L884), [Events.def:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Events.def#L24), [EventHandler.cpp:63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.cpp#L63), [SelectedUnitsHandler.cpp:1010](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.cpp#L1010), [LuaSyncedCtrl.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L125), [EngineOutHandler.cpp:128](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L128), [NetCommands.cpp:756](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L756), [WorldDrawer.cpp:323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L323), [NetProtocol.cpp:129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L129), [GameServer.cpp:480](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L480), [CregLoadSaveHandler.cpp:347](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.cpp#L347), [Game.cpp:2074](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2074).

    Статус: диаграммы, владение состоянием и точки связности — `VERIFIED_SOURCE` по pinned commit; сборка/запуск не выполнялись.
