# Жизненный цикл приложения

Страница описывает жизненный цикл Recoil Engine от `main()`/`SpringApp::Run()` до смены контроллеров (`CLuaMenuController`/`CPreGame`/`CLoadScreen`/`CGame`), загрузки игры/демо/сохранений, старта матча, завершения и reload. Она нужна C++-разработчику, который меняет запуск/загрузку/переходы состояний или разбирается с зависанием/сбоем на старте игры.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Точка входа и инициализация — в [entry-point-and-init.md](entry-point-and-init.md), кадровый цикл — в [game-loop.md](game-loop.md).

## 1. Контроллеры и `activeController`

`CGameController` — базовый интерфейс активного состояния приложения (`Update`, `Draw`, обработка ввода,
`ResizeEvent`); глобальный указатель `activeController` хранит текущий контроллер
([GameController.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameController.h#L15) — `VERIFIED_SOURCE`).

| Контроллер | Класс/файл | Роль | Статус |
|---|---|---|---|
| Меню (Lua) | `CLuaMenuController` (`rts/Menu/LuaMenuController.*`) | Загружает LuaMenu (`LuaMenu/main.lua`), держит lobby-UI | `VERIFIED_SOURCE` ([LuaMenuController.h:9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.h#L9), [LuaMenu.cpp:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L55)) |
| Старое меню | `SelectMenu` (`rts/Menu/SelectMenu.*`) | Простой aGUI-выбор карты/мода/подключения | `VERIFIED_SOURCE` ([SelectMenu.h:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/SelectMenu.h#L24)) |
| PreGame | `CPreGame` (`rts/Game/PreGame.*`) | Соединение с сервером, старт локального сервера, получение `GameData`, ожидание готовности | `VERIFIED_SOURCE` ([PreGame.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L71)) |
| Загрузка | `CLoadScreen` (`rts/Game/LoadScreen.*`) | Запуск `CGame::Load` (в главном или отдельном потоке), отображение прогресса/LuaIntro, heartbeat сети | `VERIFIED_SOURCE` ([LoadScreen.cpp:89](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L89)) |
| Игра | `CGame` (`rts/Game/Game.*`) | Симуляция, рендер, UI, сетевой клиент | `VERIFIED_SOURCE` ([Game.h:23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.h#L23)) |

## 2. Главный цикл `SpringApp::Run()`

```cpp
int SpringApp::Run() {
    CrashHandler::Install();
    if (!Init()) gu->globalQuit = true;
    while (!gu->globalQuit) {
        Watchdog::ClearTimer(WDT_MAIN);
        input.PushEvents();
        ILoadSaveHandler::CreateSave(std::move(globalSaveFileData));
        if (gu->globalReload) Reload(gameSetup->reloadScript);
        else gu->globalQuit = !Update() || gu->globalQuit;
    }
    Kill(true);
    CrashHandler::Remove();
    return spring::exitCode;
}
```

([SpringApp.cpp:918](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L918) — `VERIFIED_SOURCE`.)

- `Update()` ([SpringApp.cpp:884](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L884)):
  1. `configHandler->Update()`, `globalRendering->UpdateWindow()`, `UpdateTimer()`;
  2. `activeController->Update()`;
  3. `auto lock = CLoadLock::GetUniqueLock()` и `activeController->Draw()` (если `Update()` не завершил контроллер);
  4. `globalRendering->SwapBuffers(swap, false)`.
  Блокировка `CLoadLock` защищает переключение GL-контекста/ресурсов при `LoadingMT > 0` и вокруг `Draw`.
- `gu->globalReload` инициирует `Reload(script)`; `globalSaveFileData` (заполняется `CGame::Save`) обрабатывается
  между кадрами.

## 3. Схема переходов состояний

```mermaid
stateDiagram-v2
  [*] --> Init
  Init --> SelectMenu: нет inputFile / --oldmenu
  Init --> LuaMenu: LuaMenu активен
  Init --> PreGame: startscript / spring:// / demo / save
  SelectMenu --> PreGame: выбран матч
  LuaMenu --> PreGame: Spring.Restart/Start
  PreGame --> PreGame: UpdateClientNet / StartServer / ожидание GAMEDATA
  PreGame --> LoadScreen: получен SETPLAYERNUM (клиент) или StartServer → GAMEDATA (хост)
  LoadScreen --> CGame: game->Load() завершён
  CGame --> CGame: Update/Draw/SimFrame
  CGame --> [*]: GameEnd/quit
  CGame --> LuaMenu: globalReload (Reload(""))
  CGame --> PreGame: Reload(script)
  LuaMenu --> [*]: quit
  PreGame --> LuaMenu: отмена/ошибка подключения (если LuaMenu активен)
```

## 4. PreGame: соединение и запуск сервера

### 4.1 Конструктор и выбор локального/сетевого клиента

`CPreGame`:

- Конструктор создаёт `clientNet = new CNetProtocol()`, выставляет `activeController=this`; при `isHost=0`
  вызывает `clientNet->InitClient(...)`, иначе `InitLocalClient()`. При `SYNCDEBUG` инициализирует
  `CSyncDebugger` ([PreGame.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L71) — `VERIFIED_SOURCE`).

### 4.2 Хост: `StartServer` и `CGameSetup`

- Хост: `LoadSetupScript(script)` → `StartServer(script)`:
  - `CGameSetup::Init(script)`; генерация/установка `randomSeed` (`FixedRNGSeed` или `guRNG`);
  - проверка `mapName`; при `initBlank` — `CBlankMapGenerator`;
  - `AddMapArchivesToVFS`, `LoadStartPositions` (исполняет Lua карты; до ModOptions);
  - расчёт SHA-512 хэшей карты/мода через `archiveScanner->GetArchiveCompleteChecksumBytes` (важно: `ResetNumFilesHashed`, `WriteCache`);
  - `new CGameServer(clientSetup, startGameData, startGameSetup)`, `AddLocalClient(...)`.
  ([PreGame.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L277) — `VERIFIED_SOURCE`)

### 4.3 Клиент/хост: `UpdateClientNet` и приём `GameData`

- Клиент/хост в `Update()` вызывает `UpdateClientNet()` ([PreGame.cpp:236](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L236)):
  - `clientNet->Update()`, проверка `CheckTimeout(0, true)`;
  - разбор `NETMSG_REJECT_CONNECT`/`QUIT` (при активном LuaMenu возвращает меню), `NETMSG_CREATE_NEWPLAYER` (midgame join), `NETMSG_GAMEDATA` (асинхронный `GameDataReceived`), `NETMSG_SETPLAYERNUM` (назначает `gu->myPlayerNum`, отправляет `NETMSG_CLIENTDATA`, создаёт `CLoadScreen`).
  ([PreGame.cpp:344](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L344) — `VERIFIED_SOURCE`)
- `GameDataReceived(packet)` ([PreGame.cpp:562](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L562)):
  - `new GameData(packet)` (декодирует `uint16` size, `uint16` compressedSize, `zlib::inflate`, 2×SHA-512, seed);
  - `gsRNG.SetSeed(gameData->GetRandomSeed(), true)` — pre-seed до `NETMSG_RANDSEED`;
  - `CGameSetup::LoadReceivedScript(setupText, isHost)`; для хоста сохраняет `_script.txt` (для отладки);
  - `gu->LoadFromSetup(gameSetup)`, `gs->LoadFromSetup(gameSetup)`, `CPlayer::UpdateControlledTeams()`;
  - sanity checks players/teams/allyteams;
  - `AddMapArchivesToVFS`/`AddModArchivesToVFS` (мутаторы, затем мод), `archiveScanner->CheckArchive` для карты/мода (только логирует несовпадения);
  - создание клиентского `CDemoRecorder` при `wantDemo` (`DemoFromDemo` при просмотре демо; для хоста отключается `recordDemo=0`).

### 4.4 Демо и сохранения

- Демо-режим: `LoadDemoFile` → `ReadDataFromDemo` (читает первый `GameData` из `CDemoReader`) → `StartServerForDemo` (создаёт `CGameServer` с `hostDemo=true`). Подробности — [replay-system.md](replay-system.md), [../multiplayer/replays.md](../multiplayer/replays.md).
- Сохранение: `LoadSaveFile` → `ILoadSaveHandler::CreateHandler` (`.ssf`→CREG, `.slsf`→Lua), `LoadGameStartInfo`, затем `StartServer(saveFileHandler->GetScriptText())`; загрузка состояния — в `CGame::Load` (после загрузки Lua).
  ([PreGame.cpp:124](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L124) — `VERIFIED_SOURCE`).

## 5. Загрузка `CLoadScreen`

`CLoadScreen::Init()` ([LoadScreen.cpp:89](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L89) — `VERIFIED_SOURCE`):

- `activeController = this`; `skirmishAIHandler.LoadPreGame()`;
- определение `mtLoading`: в `HEADLESS` всегда `false`, иначе `LoadingMT > 0` (default `0`,
  описание в коде: экспериментально, возможны glitches/crashes/deadlocks);
- запуск `netHeartbeatThread` (`CNetProtocol::UpdateLoop`, «heartbeat» раз в 100 мс) чтобы сервер не снял клиента
  по таймауту во время загрузки;
- `game = new CGame(mapFileName, modFileName, saveFile)`;
- при `mtLoading=true` создаёт `CGameLoadThread` (отдельный поток с offscreen GL context), иначе вызывает
  `game->Load(mapFileName)` синхронно;
- `CLuaIntro::LoadFreeHandler()` под `CLoadLock`.

`CLoadScreen::Update()`:
- передаёт накопленные `loadMessages` в `luaIntro->LoadProgress(...)`;
- если `game->IsDoneLoading()` → `DeleteInstance(); FinishedLoading();` (отправляет `PLAYERNAME` и
  `PATH_CHECKSUM`, останавливает heartbeat в деструкторе). `CLoadScreen::Draw()` рисует `LuaIntro`/меню и при
  `mtLoading` ограничивает FPS 50, чтобы не занимать CPU.

## 6. `CGame::Load()` — этапы загрузки

`CGame::Load(mapFileName)` ([Game.cpp:356](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356) — `VERIFIED_SOURCE`) выполняется в потоке загрузки (`Threading::SetGameLoadThread()`, `Watchdog::RegisterThread(WDT_LOAD)`) и разбит на защищённые `try/catch (content_error)` этапы; при ошибке `forcedQuit = true`, `spring::exitCode = EXIT_CODE_NOLOAD`, остальные этапы пропускаются, в конце показывается `ErrorMessageBox`:

| Этап | Метод | Что делает | Источник |
|---:|---|---|---|
| 1 | `LoadMap` | `waterRendering->Init`, `mapRendering->Init`, `helper->Init`, `readMap = CReadMap::LoadMap`, маски/блокировки | [Game.cpp:545](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L545) |
| 2 | `LoadDefs` | `gamedata/defs.lua` (UnitDefs/FeatureDefs/WeaponDefs/ArmorDefs/MoveDefs), в `Spring` подставляются только выбранные `LuaSyncedRead` функции; загрузка иконок и `sounds.lua` | [Game.cpp:573](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L573) |
| 3 | `PreLoadSimulation` | `smoothGround.Init`, `moveDefHandler.Init`, `quadField.Init`, `damageArrayHandler.Init`, `explGenHandler.Init` | [Game.cpp:657](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L657) |
| 4 | `PreLoadRendering` | `CGeometricObjects`, `modelUniformsStorage`, `transformsUploader`, `worldDrawer.InitPre` (под `CLoadLock`) | [Game.cpp:749](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L749) |
| 5 | `PostLoadSimulation` | `weaponDefHandler`/`unitDefHandler`/`featureDefHandler`, статические инициализации, `unitHandler.Init`, `featureHandler.Init`, `projectileHandler.Init`, `NanoParticles::Init`, LOS, `mapDamage`, `pathManager = IPathManager::GetInstance(modInfo.pathFinderSystem)`, `moveDefHandler.PostSimInit`, загрузка фич карты, `envResHandler` | [Game.cpp:672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L672) |
| 6 | `PostLoadRendering` | `worldDrawer.InitPost` (`CModelsLock`, preload моделей, `shadowHandler`, `InfoTextureHandler`, `readMap->InitGroundDrawer`) | [Game.cpp:765](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L765) |
| 7 | `LoadInterface` | camera/mouse, `selectedUnitsHandler.Init`, `AddDefaultActionExecutors`, `cmdColors`, keybindings, console, wordCompletion, `guiHandler`, `minimap`, `resourceBar`, `uiGroupHandlers`, `RmlGui::Initialize` | [Game.cpp:771](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L771) |
| 8 | `LoadFinalize` | `pathManager->Finalize()` и `GetPathCheckSum()` под `ENTER_SYNCED_CODE` | [Game.cpp:926](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L926) |
| 9 | `LoadLua(dryRun, false)` | `LuaRules`, `LuaGaia` (`LoadFreeHandler`), затем `LuaUI` (`LoadFreeHandler`) | [Game.cpp:864](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L864) |
| 10 | Save/Preload | при save: `saveFileHandler->LoadGame()`, `LoadLua(false, true)` (unsynced), иначе `eventHandler.GamePreload()` + `CollectGarbage(true)`; `readMap->UpdateHeightBounds()`, `pathManager->PostFinalizeRefresh()` | [Game.cpp:466](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L466) |
| 11 | `LoadSkirmishAIs` | создание локальных Skirmish AI через `skirmishAIHandler.CreateLocalSkirmishAI` (и `LoadAIData`/`PostLoad` для save) | [Game.cpp:898](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L898) |
| 12 | `AddTimedJobs` | `JobDispatcher` задачи: `CollectGarbage` (частота `GAME_SPEED`) и `Profiler::Update` (1 Гц) | [Game.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L306) |

После `LoadDone` контроллер переключается на `CGame` (`CLoadScreen::~CLoadScreen` при `mtLoading`/успешном
`FinishedLoading`), а `CGame::PostLoad()` вызывает `Sim::systemUtils.NotifyPostLoad()` и `gameServer->PostLoad(gs->frameNum)`
для загрузки сохранения/переподключения ([Game.cpp:950](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L950) — `VERIFIED_SOURCE`).

## 7. Старт игры и завершение

- `CGame::StartPlaying()` выставляет `playing=true`, `gu->startTime = gu->gameTime`, `gu->myTeam`,
  `gu->myAllyTeam = teamHandler.AllyTeam(gu->myTeam)`, отключает `GameSetupDrawer`, обновляет команды LuaUI,
  `teamHandler.SetDefaultStartPositions(gameSetup)`, вызывает `eventHandler.GameStart()` (если не загружен save)
  ([Game.cpp:1716](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1716) — `VERIFIED_SOURCE`).
- `CGame::GameEnd(winningAllyTeams, timeout)`:
  - при `timeout` и `GameEndOnConnectionLoss=false` переключается на локальный `clientNet->InitLocalClient()` и
    продолжает; иначе закрывает соединение; без timeout отправляет `NETMSG_GAMEOVER`;
  - `gameOver=true`, `eventHandler.GameOver(winningAllyTeams)`, `CEndGameBox::Create(...)`;
  - если есть валидный `CDemoRecorder`, записывает время, статистику игроков/команд и победителей, рассылает
    `NETMSG_PLAYERSTAT`/`NETMSG_TEAMSTAT`.
  ([Game.cpp:1890](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1890) — `VERIFIED_SOURCE`).
- `~CGame()`: `RmlGui::Shutdown`, `helper->Kill`, `KillLua(true)`, `KillMisc`, `KillRendering`, `KillInterface`,
  `KillSimulation`, удаление `saveFileHandler`, освобождение `CCategoryHandler`/`CResourceHandler`
  ([Game.cpp:290](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L290) — `VERIFIED_SOURCE`).
  `KillSimulation()` уничтожает команды, фичи, юниты, снаряды, пути, карту, определения, ECS registry
  (`Sim::ClearRegistry()`) и т.п. ([Game.cpp:867](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L867)).
- `SpringApp::Kill(bool fromRun)` ([SpringApp.cpp:995](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L995)):
  порядок: `ThreadPool::SetThreadCount(0)`, `SetDefaultThreadCount()`, `LuaVFSDownload::Free`, сохранение
  окна, `game->KillLua(false)`, `clientNet->ResetDemoRecorder()` (демо пишется до разрушения game),
  `ISound::Shutdown`, удаление `game`/`pregame`/`luaMenuController`, `LuaMemPool::KillStatic`, удаление
  `clientNet`/`gameServer` (серверный поток join), шрифты, текстуры, камеры, `gs->Kill`/`gu->Kill`,
  `CGlobalRendering::KillStatic`, `CBitmap::KillPool`, очистка config/filesystem, `ThreadPool::ClearExtJobs`,
  Watchdog uninstall.

## 8. Reload

`SpringApp::Reload(script)` ([SpringApp.cpp:761](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L761)):

- останавливает потоки загрузки, вызывается из `Run()` при `gu->globalReload` (его выставляют `Spring.Reload`,
  `Spring.Restart` и т.п.);
- помечает сервер `SetReloading(true)`, чтобы он не спал/не рассылал лишнего, сбрасывает демо-рекордер;
- уничтожает `game`, `gameServer`, `clientNet` (с сохранением возможности повторного запуска), перечитывает
  файловую систему/VFS (`FileSystemInitializer::Reload()`, `CNamedTextures::Init`, …);
- если `script` пуст — `LoadSpringMenu()`, иначе `RunScript(script)`.
- При `gu->globalReload` сервер не вызывает полное завершение процесса; `reloadCount` логируется.

## 9. Ограничения и частые ошибки

- `LoadingMT=1` помечен в исходниках как экспериментальный (`Expect visual glitches, crashes and deadlocks`) и
  по умолчанию выключен ([LoadScreen.cpp:46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L46) — `VERIFIED_SOURCE`).
- `CGame::Load` не откатывает частично загруженные подсистемы при исключении; `KillSimulation()` специально
  пропускает освобождение симуляции, если `EXIT_CODE_NOLOAD && gu->globalQuit`, чтобы не упасть на
  полуинициализированных объектах ([Game.cpp:867](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L867) — `VERIFIED_SOURCE`).
- `CPreGame::GameDataReceived()` исполняется в `std::async` и входит в `ENTER_SYNCED_CODE()`, поэтому
  загрузка определения/архивов в этом потоке должна учитывать синхронизацию; `HasPendingAsyncTask()` блокирует
  обработку следующих пакетов до завершения.
- `~CLoadScreen` останавливает heartbeat через `KeepUpdating(false)` и `join()`; не пытайтесь запускать
  `CGame` без завершения загрузки/остановки heartbeat.

## 10. Типичные ошибки

| Симптом | Причина | Как проверить/исправить |
|---|---|---|
| Игра возвращается в меню/закрывается при подключении | `NETMSG_REJECT_CONNECT`/`QUIT` или ошибка загрузки (`content_error` → `forcedQuit`/`EXIT_CODE_NOLOAD`) | Смотрите лог/`ErrorMessageBox`, `PreGame.cpp`/`LoadScreen.cpp`; проверьте start script, версии и архивы |
| Зависание на экране загрузки | `mtLoading=true` (экспериментально) или сервер не получил `PLAYERNAME`/`PATH_CHECKSUM`; heartbeat не работает | Проверьте `LoadingMT=0`, лог `CLoadScreen`/heartbeat, `CGameLoadThread`; см. §5 |
| Ошибка `setup-script error` | Нет секции `[GAME]`/некорректный start script | Исправьте скрипт, см. [entry-point-and-init.md](entry-point-and-init.md) |
| Зависание/крэш после reload | Не остановлены потоки загрузки/сетевой сервер или не сброшен демо-рекордер | Сверьте порядок `SpringApp::Reload`, `ResetDemoRecorder`, `SetReloading(true)` |
| `GameEnd` не рассылает/не сохраняет статистику | Нет валидного `CDemoRecorder` или гонка с разрушением `CGame` | Проверьте `GameEnd`/`ResetDemoRecorder` до `Kill`; см. [replay-system.md](replay-system.md) |

## 11. Связанные материалы

- [entry-point-and-init.md](entry-point-and-init.md) — `main()`, `SpringApp::Init/Startup`, CLI и конфиг.
- [game-loop.md](game-loop.md) — кадровый цикл после перехода в `CGame`.
- [simulation-loop.md](simulation-loop.md) — `CGame::Load`/`SimFrame` и переход к игре.
- [replay-system.md](replay-system.md) — загрузка/запись демо в `CPreGame` и `CGameServer`.
- [../multiplayer/replays.md](../multiplayer/replays.md), [../multiplayer/dedicated-server.md](../multiplayer/dedicated-server.md), [../networking/index.md](../networking/index.md).
- [extension-points.md](extension-points.md), [class-hierarchy.md](class-hierarchy.md) — контроллеры и точки расширения.

## Следующий шаг

[Разобрать игровой цикл (`Update`/`Draw`) →](game-loop.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Game/GameController.{h,cpp}`, `rts/System/SpringApp.cpp`, `rts/Game/PreGame.cpp`, `rts/Game/LoadScreen.cpp`, `rts/Game/Game.cpp`, `rts/Menu/{LuaMenuController,SelectMenu}.{h,cpp}`, `rts/Game/GameSetup.cpp`, `rts/Game/GameData.cpp`, `rts/Game/GameVersion.cpp`.

    Ключевые ссылки: [GameController.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameController.h#L15), [LuaMenuController.h:9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.h#L9), [LuaMenu.cpp:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L55), [SelectMenu.h:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/SelectMenu.h#L24), [PreGame.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L71), [PreGame.cpp:124](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L124), [PreGame.cpp:236](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L236), [PreGame.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L277), [PreGame.cpp:344](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L344), [PreGame.cpp:562](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L562), [LoadScreen.cpp:46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L46), [LoadScreen.cpp:89](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L89), [LoadScreen.cpp:138](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L138), [Game.cpp:290](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L290), [Game.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L306), [Game.cpp:356](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356), [Game.cpp:466](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L466), [Game.cpp:545](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L545), [Game.cpp:573](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L573), [Game.cpp:657](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L657), [Game.cpp:672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L672), [Game.cpp:749](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L749), [Game.cpp:765](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L765), [Game.cpp:771](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L771), [Game.cpp:864](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L864), [Game.cpp:867](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L867), [Game.cpp:898](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L898), [Game.cpp:926](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L926), [Game.cpp:950](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L950), [Game.cpp:1187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1187), [Game.cpp:1716](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1716), [Game.cpp:1890](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1890), [SpringApp.cpp:761](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L761), [SpringApp.cpp:918](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L918), [SpringApp.cpp:995](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L995).

    Статус: контроллеры, загрузка, завершение и reload — `VERIFIED_SOURCE`; `LoadingMT=1` — экспериментальный (`EXPERIMENTAL`); сборка/запуск/тесты не выполнялись. Раздел §4 разбит на подэтапы без потери фактов.
