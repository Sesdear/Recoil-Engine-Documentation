# Внутреннее устройство Recoil Engine (C++)

Этот раздел объясняет, как устроен движок Recoil изнутри: от точки входа и жизненного цикла приложения до игрового цикла, детерминированной симуляции, событий, Lua-биндингов, VFS, сети, аудио/AI и точек расширения. Он нужен C++-разработчикам и авторам модов, которым важно понимать, где искать код подсистемы и какие контракты нельзя нарушать.

Версия движка в документации — **`2026.11.11`**, все ссылки на исходники привязаны к закреплённому коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (ветка `rel2611`, тег `2026.11.11`).

## Что это такое

**Внутренняя архитектура** — это карта подсистем движка и связей между ними: кто создаёт игровой мир, кто продвигает симуляцию на один кадр, как команды игрока превращаются в приказы юнитам, как Lua-скрипты получают доступ к состоянию игры и почему сетевой матч остаётся синхронным.

Документация раздела следует трём правилам:

- каждое утверждение опирается на реально существующий файл или класс из закреплённого коммита;
- поведение, не подтверждённое исходником или документацией движка, помечается `PARTIAL`/`UNVERIFIED`, а не подаётся как факт;
- практические инструкции по изменению движка вынесены в соседний раздел [Разработка движка](../engine-development/index.md).

??? info "Расшифровка статусов"
    - `VERIFIED_SOURCE` — проверено по исходному коду pinned commit.
    - `DOCUMENTED` — так написано в документации/комментариях репозитория движка; исполнением не проверялось.
    - `PARTIAL` — проверена только часть цепочки (например, статически, без запуска).
    - `UNVERIFIED` — утверждение не подтверждено.
    - `EXPERIMENTAL` — экспериментальный или демонстрационный путь.

## Зачем это нужно

Представьте, что мод вызывает `Spring.CreateUnit` и юнит появляется не у всех игроков или матч рассинхронизируется после добавления нового приказа. Чтобы найти причину, нужно понимать цепочку:

1. **Кто вызывает код.** Lua-гаджет в `LuaRules` выполняется в synced-контексте, а виджет `LuaUI` — в unsynced.
2. **Где живёт состояние.** Юниты и фичи принадлежат `CUnitHandler`/`CFeatureHandler`, путь — `IPathManager`, Lua-состояния — `CLuaHandle`.
3. **Как синхронизируется.** Симуляция продвигается только в `CGame::SimFrame()`, а сеть доставляет кадры через `CGame::ClientReadNet()`.
4. **Какие контракты нарушать нельзя.** Порядок обновления подсистем, детерминированные RNG/FP-операции, права synced/unsynced Lua и блокировки потоков.

Для автора мода это помогает осознанно пользоваться Lua API и понимать ограничения; для разработчика движка — быстро находить точку входа для исправления или новой возможности.

## Как это работает

На верхнем уровне приложение проходит путь **CLI → контроллер состояния → загрузка контента → игровой цикл**, а внутри кадра симуляция и рендеринг/UI разделены:

```mermaid
flowchart TB
  subgraph Platform["System / Platform"]
    Main["main() / SpringApp"]
    OS["SDL2, OpenGL/GLAD, asio, файловая система"]
    Cfg["ConfigHandler / GlobalConfig"]
    TS["spring_time / TimeProfiler / Watchdog / CrashHandler"]
    Thr["ThreadPool / SpringThreading / синхронизация"]
  end

  subgraph Core["Ядро приложения"]
    Ctrl["CGameController<br/>SelectMenu / CLuaMenuController / CPreGame / CLoadScreen / CGame"]
    Setup["CGameSetup / ClientSetup / GameData"]
    GData["CGame: Load, Update, Draw, SimFrame"]
    Event["CEventHandler / CEventClient"]
    Cmd["Action/Command, ActionExecutor, GameCommands"]
  end

  subgraph Sim["Симуляция (synced)"]
    Units["CUnitHandler / CUnit / CUnitLoader / CCommandAI"]
    Feat["CFeatureHandler / CFeature"]
    Proj["CProjectileHandler / CProjectile / CWeapon"]
    Path["IPathManager: HAPFS / QTPFS"]
    Misc["CTeamHandler / CPlayerHandler / CLosHandler / CQuadField"]
    ECS["Sim::registry (entt) и системы"]
  end

  subgraph Render["Рендеринг (unsynced)"]
    GR["CGlobalRendering"]
    WD["CWorldDrawer: DrawOpaque/Alpha/Misc"]
    Drawers["CUnitDrawer / CFeatureDrawer / CProjectileDrawer / CMiniMap"]
    GL["GL state, shaders, SceneTarget (HDR), FBO"]
  end

  subgraph Script["Скрипты"]
    Lua["CLuaHandle: LuaRules / LuaGaia (split synced/unsynced)<br/>LuaUI / LuaMenu / LuaIntro (unsynced)"]
    Defs["CUnitDefHandler / CWeaponDefHandler / CFeatureDefHandler<br/>DEFTAG / Lua*Defs"]
  end

  subgraph IO["Ввод-вывод и сеть"]
    VFS["CVFSHandler / CArchiveScanner / CFileHandler"]
    Net["CNetProtocol / CGameServer / UDPConnection / ProtocolDef"]
    Demo["CDemoRecorder / CDemoReader"]
  end

  Main --> Ctrl --> GData
  GData --> Event --> Lua
  GData --> Sim
  GData --> Render
  GData --> Net
  GData --> Cmd
  Sim --> Event
  Lua --> Event
  Sim --> Defs
  VFS --> GData
  Net --> Cmd
  Net --> Demo
  Platform --> Core
  Platform --> Sim
  Platform --> Render
  Audio["ISound: OpenAL / NullSound"] --- Core
  AI["CEngineOutHandler / CSkirmishAIHandler / AILibraryManager"] --- Sim
```

### Слои и каталоги исходников

| Слой | Каталоги/ключевые файлы | Назначение | Статус |
|---|---|---|---|
| Точка входа | `rts/System/Main.cpp`, `SpringApp.*`, `rts/builds/dedicated/main.cpp` | Парсинг CLI, инициализация подсистем, главный цикл контроллеров | `VERIFIED_SOURCE` |
| Контроллеры | `rts/Game/GameController.*`, `Game.*`, `PreGame.*`, `LoadScreen.*`, `rts/Menu/*` | Смена состояний: меню → pregame → загрузка → игра | `VERIFIED_SOURCE` |
| Ядро игры | `rts/Game/Game.cpp`, `GameSetup.cpp`, `GameData.cpp`, `SelectedUnitsHandler.cpp`, `GlobalUnsynced.*` | Загрузка контента, ввод, команды, UI, сетевой клиент | `VERIFIED_SOURCE` |
| Симуляция | `rts/Sim/Misc`, `Sim/Units`, `Sim/Features`, `Sim/Projectiles`, `Sim/Weapons`, `Sim/MoveTypes`, `Sim/Path`, `Sim/Objects`, `Sim/Ecs` | Детерминированный мир: юниты, снаряды, оружие, пути, LOS, команды | `VERIFIED_SOURCE` |
| Рендеринг | `rts/Rendering/**`, `rts/Map/**` | OpenGL-рендер мира/интерфейса, шейдеры, модели, эффекты | `VERIFIED_SOURCE` |
| Lua | `rts/Lua/**` | Встраиваемый Lua: synced-гаджеты, UI, меню, интро; биндинги API | `VERIFIED_SOURCE` |
| Внешние AI | `rts/ExternalAI/**` | Skirmish AI интерфейсы, загрузка библиотек, события | `VERIFIED_SOURCE` |
| Сеть | `rts/Net/**`, `rts/System/Net/**` | Relay-сервер, UDP-транспорт, протокол, demo, autohost | `VERIFIED_SOURCE` |
| Система | `rts/System/**` | Конфиг, VFS/архивы, потоки, время, логи, платформенные обёртки, звук | `VERIFIED_SOURCE` |
| RmlUI | `rts/Rml/**` | UI на RmlUi/SolLua (новый интерфейс) | `VERIFIED_SOURCE` |

### Карта раздела

| Страница | Тема |
|---|---|
| [entry-point-and-init.md](entry-point-and-init.md) | Точка входа, CLI, конфиг, порядок инициализации, crash handler |
| [application-lifecycle.md](application-lifecycle.md) | Контроллеры, загрузка, старт, завершение, reload |
| [game-loop.md](game-loop.md) | Главный цикл, update/draw, интерполяция, тайминги |
| [simulation-loop.md](simulation-loop.md) | Порядок симуляции, юниты, пути, снаряды, событийно-управляемое обновление |
| [rendering-loop.md](rendering-loop.md) | Порядок отрисовки, GL/потоки, SceneTarget |
| [event-system.md](event-system.md) | `CEventHandler`/`CEventClient`, call-in маршрутизация, порядок |
| [commands.md](commands.md) | `Action`, `Command`, `CCommandQueue`, `CCommandAI`, сетевые команды |
| [units-and-objects.md](units-and-objects.md) | Юниты/фичи/снаряды/оружие, пулы, загрузчики, ID |
| [lua-bindings.md](lua-bindings.md) | Контексты Lua, `CLuaHandle`, регистрация API, разделение synced/unsynced |
| [vfs.md](vfs.md) | VFS, архивы, режимы поиска, сканер/кэш |
| [network-subsystem.md](network-subsystem.md) | Классы сети в архитектуре движка |
| [audio-and-ai-subsystems.md](audio-and-ai-subsystems.md) | Звук и Skirmish AI |
| [replay-system.md](replay-system.md) | Внутреннее устройство replay-системы |
| [subsystem-interactions.md](subsystem-interactions.md) | Диаграммы взаимодействия подсистем |
| [extension-points.md](extension-points.md) | Точки расширения движка |
| [class-hierarchy.md](class-hierarchy.md) | Основные иерархии классов |
| [source-map.md](source-map.md) | Автосгенерированная карта подсистем и файлов |
| [source-files.md](source-files.md) | Автосгенерированный индекс исходных файлов |
| [../multithreading/index.md](../multithreading/index.md) | Потоки и синхронизация |
| [../memory-management/index.md](../memory-management/index.md) | Память, пулы, лимиты |
| [../engine-development/index.md](../engine-development/index.md) | Разработка движка |

## Практическая реализация

### Сценарий: проследить путь команды `/give` от ввода до юнита

1. **Текстовые команды.** Ввод с консоли/чата разбирает `CGame::ProcessCommandText()` → `CGame::ProcessAction()`; `/give` — synced-команда, поэтому она уходит через `CommandMessage`/`NETMSG_CCOMMAND` на сервер и возвращается всем клиентам. Подробности — [commands.md](commands.md), [../engine-development/adding-game-command.md](../engine-development/adding-game-command.md).
2. **Кадр сети и симуляции.** `CGame::Update()` вызывает `clientNet->Update()` и внутри synced-секции `ClientReadNet()`, который на `NETMSG_NEWFRAME`/`NETMSG_KEYFRAME` запускает `CGame::SimFrame()`. См. [game-loop.md](game-loop.md), [simulation-loop.md](simulation-loop.md).
3. **Создание юнита.** `SimFrame()` обновляет мир и вызывает Lua call-in'ы; `Spring.CreateUnit` в synced Lua приводит к загрузчику `CUnitLoader::LoadUnit()` и размещению объекта в `UnitMemPool`. См. [units-and-objects.md](units-and-objects.md), [lua-bindings.md](lua-bindings.md).
4. **Отрисовка.** `CGame::Draw()` вызывает `UpdateUnsynced()`, затем `CWorldDrawer::Draw()` в главном потоке под `CLoadLock`. См. [rendering-loop.md](rendering-loop.md).

### Как читать исходники: рекомендуемый порядок

1. Начните с `rts/System/Main.cpp` → `rts/System/SpringApp.cpp` (`Init`, `Startup`, `Run`, `Update`, `Kill`) —
   [Main.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Main.cpp#L28),
   [SpringApp.cpp:243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L243).
2. Далее `rts/Game/GameController.h` и `rts/Game/PreGame.cpp`/`Game.cpp`/`LoadScreen.cpp` — кто такой `activeController` и как происходит переход между контроллерами.
3. Для симуляции: `CGame::SimFrame()` в [Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741) и вызываемые им `CUnitHandler::Update()`, `CProjectileHandler::Update()`, `CFeatureHandler::Update()`, `IPathManager::Update()`.
4. Для Lua: `rts/Lua/LuaHandle.cpp`, `LuaHandleSynced.cpp`, `LuaRules.cpp`, `LuaGaia.cpp`, `LuaUI.cpp`, затем конкретные `Lua*Ctrl/Read/Defs` файлы.
5. Для сети: [network-subsystem.md](network-subsystem.md), `rts/Net/GameServer.cpp`, `rts/Net/NetCommands.cpp`.
6. Для поиска по коду используйте `rg`/декодеры; помните: всё, что читается/пишется в `CGame::SimFrame()` и вызовах synced Lua, должно быть детерминированным (см. [../networking/desync.md](../networking/desync.md)).

Удобные команды для навигации по закреплённому checkout:

```bash
# Найти определение класса или функции
rg -n "CGame::SimFrame|class CUnitHandler" rts/

# Найти все места, где вызывается событие/API
rg -n "eventHandler\.GameFrame|REGISTER_LUA_CFUNC" rts/
```

## Пример кода

Минимальный «скелет» главного цикла, с которого удобно начать чтение приложения, — `SpringApp::Run()` из [SpringApp.cpp:918](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L918):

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

Что здесь важно для чтения дальше:

- `Init()` один раз поднимает подсистемы (конфиг, VFS, рендер, звук, Lua-окружения); ошибка `Init()` сразу выставляет `gu->globalQuit`.
- `Update()` — один шаг главного цикла: обновляет контроллер (`activeController->Update()`) и рисует (`activeController->Draw()`); в игре за контроллером `CGame` стоят и сеть, и симуляция, и рендер.
- `Reload()` пересоздаёт игру/сервер/клиент без выхода из процесса; `globalQuit` завершает цикл и вызывает `Kill(true)`.
- Дальше смотрите [application-lifecycle.md](application-lifecycle.md) и [game-loop.md](game-loop.md).

## Описание параметров

У раздела нет пользовательских параметров игры, но есть ключевые точки навигации по исходникам:

| Ориентир | Где находится | Зачем смотреть | Статус |
|---|---|---|---|
| Точка входа | `rts/System/Main.cpp:83`, `SpringApp::Init/Startup/Run` | Понять порядок запуска и выбор сценария (меню, script, demo, save) | `VERIFIED_SOURCE` |
| Контроллер состояния | `CGameController`, `activeController` (`GameController.h:15`) | Понять, кто сейчас владеет `Update`/`Draw` | `VERIFIED_SOURCE` |
| Кадр симуляции | `CGame::SimFrame()` (`Game.cpp:1741`) | Найти порядок обновления мира и точку входа для synced-изменений | `VERIFIED_SOURCE` |
| Кадр рендера | `CGame::Draw()` (`Game.cpp:1488`) | Понять порядок `UpdateUnsynced` → world → screen → swap | `VERIFIED_SOURCE` |
| Lua-контексты | `CLuaHandle`, `CSplitLuaHandle`, `LuaRules/LuaGaia/LuaUI/LuaMenu/LuaIntro` | Понять, куда регистрируется API и какие права у скрипта | `VERIFIED_SOURCE` |
| VFS | `CVFSHandler`, `CArchiveScanner`, `CFileHandler` | Понять, откуда читаются определения/архивы | `VERIFIED_SOURCE` |
| Сеть | `CNetProtocol`, `CGameServer`, `UDPConnection` | Понять, как пакеты превращаются в кадры и команды | `VERIFIED_SOURCE` |

## Типичные ошибки при изучении и изменении движка

| Симптом/ошибка | Причина | Как проверить и исправить |
|---|---|---|
| Ожидание, что `CGame::Draw()` продвигает симуляцию | Симуляция идёт только в `SimFrame()` из `ClientReadNet()`; `Draw()` вызывает `UpdateUnsynced()` и рендер | Смотрите [game-loop.md](game-loop.md) и [simulation-loop.md](simulation-loop.md); не добавляйте synced-логику в `Draw()` |
| Synced-код читает время, ввод или `gu->*` | Эти данные локальны и различаются у клиентов → desync | Используйте `gs->frameNum`, `gs->speedFactor`, `gsRNG`; проверка — [simulation-loop.md](simulation-loop.md), [../networking/desync.md](../networking/desync.md) |
| Lua call-in не вызывается | Неверное имя/регистр метода или событие `UNSYNCED_BIT` у synced-клиента | Проверьте `WantsEvent`/`HasCallIn` и флаги в `Events.def`; см. [event-system.md](event-system.md) |
| Ссылка на исходник без pinned commit | Документация фиксирует версию `2026.11.11` | Всегда используйте commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` в ссылке |
| Неверная страница/класс при поиске | Классы с похожими именами (`Action` vs `Command`, `CPlayer` vs `GameParticipant`) | Сверяйтесь с [commands.md](commands.md) и [class-hierarchy.md](class-hierarchy.md) |
| Выводы о поведении без запуска | В рамках подготовки раздела сборка/запуск не выполнялись | Статусы `DOCUMENTED`/`PARTIAL`/`UNVERIFIED` не означают проверку исполнением; проверяйте на своём checkout |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Как устроены слои и почему так:**

    - **Платформа и системный слой** (`rts/System/**`) не знают о геймплее: конфиг (`CONFIG`/`ConfigHandler`), VFS и архивы, логи, время `spring_time`, потоки `ThreadPool`, платформенные обёртки и `CrashHandler`/`Watchdog`.
    - **Ядро приложения** (`rts/Game/**`) управляет состояниями через контроллеры и владеет загрузкой игры, вводом, командами, клиентским сетевым соединением и Lua-менеджерами. `CGame` — контроллер активной игры; он же вызывает `SimFrame()` и `Draw()`.
    - **Симуляция** (`rts/Sim/**`) детерминирована и работает только в synced-секции: `CUnitHandler`, `CFeatureHandler`, `CProjectileHandler`, `IPathManager`, `CTeamHandler`, `CPlayerHandler`, `CLosHandler`, `CQuadField` и ECS-реестр `Sim::registry`.
    - **Рендеринг** (`rts/Rendering/**`, `rts/Map/**`) — unsynced-подсистема, работающая в главном потоке; читает состояние симуляции и интерполирует трансформации между кадрами.
    - **Lua** (`rts/Lua/**`) встраивается в оба мира: `CSplitLuaHandle` создаёт пару synced/unsynced состояний для `LuaRules`/`LuaGaia`, а `LuaUI`/`LuaMenu`/`LuaIntro` живут только в unsynced-контексте.
    - **Сеть** (`rts/Net/**`, `rts/System/Net/**`) — relay-сервер (`CGameServer`) без симуляции и транспорт `UDPConnection`/`CLocalConnection` с протоколом `ProtocolDef`; клиентская сторона читает пакеты в `ClientReadNet` и отправляет команды через `CNetProtocol`.
    - **VFS и контент** (`rts/System/FileSystem/**`) — накладывают архивы мода/мутаторов/карты/базы и отдают файлы через `CFileHandler`; сканер `CArchiveScanner` знает метаданные и SHA-512 хэши архивов.

    **Где искать ответ на типовой вопрос:**

    | Вопрос | Страница |
    |---|---|
    | Почему приложение запускается именно так? | [entry-point-and-init.md](entry-point-and-init.md), [application-lifecycle.md](application-lifecycle.md) |
    | Сколько sim-кадров за один `Update()` и почему? | [game-loop.md](game-loop.md) |
    | В каком порядке обновляются юниты, пути и снаряды? | [simulation-loop.md](simulation-loop.md) |
    | Как добавляется новое событие/подписчик? | [event-system.md](event-system.md), [extension-points.md](extension-points.md) |
    | Как устроены команды `/...` и приказы юнитам? | [commands.md](commands.md) |
    | Какой путь проходит пакет от клиента до симуляции? | [network-subsystem.md](network-subsystem.md), [../multiplayer/architecture.md](../multiplayer/architecture.md) |
    | Как устроены архивы и поиск файлов? | [vfs.md](vfs.md) |

    **Ограничения и статус подготовки:**

    - В этом разделе нет вымышленных классов или файлов: каждая страница ссылается на реально существующие в pinned commit исходники. Поведение, не подтверждённое кодом/доками, помечается `PARTIAL`/`UNVERIFIED`.
    - Сборка/запуск тестов при подготовке страниц не выполнялись (если не указано иное); утверждения о компиляции примеров-патчей — `EXPERIMENTAL`/`DOCUMENTED`.
    - Состояние `HEAD` движка на момент анализа — `2026.11.11`; различия с `master` (5 коммитов вперёд, см. `ENGINE_VERSION.md` репозитория документации) не учитываются.

??? info "Источники и проверка достоверности"
    Все ссылки привязаны к commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (тег `2026.11.11`).

    Основные источники раздела: `rts/System/Main.cpp`, `rts/System/SpringApp.{h,cpp}`, `rts/Game/**`, `rts/Sim/**`, `rts/Rendering/**`, `rts/Lua/**`, `rts/Net/**`, `rts/System/Net/**`, `rts/ExternalAI/**`, `rts/System/FileSystem/**`, `rts/Rml/**`, а также `AGENTS.md`/`ENGINE_VERSION.md` репозитория документации.

    Ключевые pinned-ссылки:

    - [Main.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Main.cpp#L28) — точка входа `main`/`Run`.
    - [SpringApp.cpp:243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L243) — `SpringApp::Init()`.
    - [Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741) — `CGame::SimFrame()`.
    - [GameController.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameController.h#L15) — `activeController`.
    - [SpringApp.cpp:918](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L918) — `SpringApp::Run()`.
    - [EventHandler.cpp:63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.cpp#L63) — регистрация и порядок событий.

    Дополнительно см. автосгенерированные [source-map.md](source-map.md) и [source-files.md](source-files.md) (их обновляет генератор, а не ручная правка).

    Статус проверки: архитектурные утверждения и ссылки — `VERIFIED_SOURCE` по закреплённому коммиту; обзорные сведения и рекомендации по чтению — `DOCUMENTED`; сборка/запуск не выполнялись.

## Связанные материалы

- [Обзор архитектуры для начинающих](../introduction/architecture-overview.md) — более простое введение в устройство движка.
- [Разработка движка](../engine-development/index.md) — практические инструкции: сборка, тесты, добавление API/конфигов/команд.
- [Потоки и синхронизация](../multithreading/index.md) — `for_mt`, блокировки, фоновые задачи.
- [Память и пулы](../memory-management/index.md) — `MemPool`, лимиты, Lua GC.
- [Сеть и мультиплеер](../networking/index.md), [архитектура сети](../multiplayer/architecture.md), [desync](../networking/desync.md).
- [Lua и контексты выполнения](../lua/index.md), [справочник Lua API](../lua-api/index.md).
- [Конфигурация движка](../configuration/engine-config.md), [команды](../configuration/commands.md).

## Следующий шаг

[Перейти к разделу «Разработка движка» →](../engine-development/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Диагностика и устранение проблем](../troubleshooting/index.md){ .md-button }

[Далее: Разработка движка →](../engine-development/index.md){ .md-button .md-button--primary .lesson-next }

</div>
