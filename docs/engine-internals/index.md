# Внутренняя архитектура Recoil Engine (C++)

> Все ссылки на исходники привязаны к commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (тег `2026.11.11`).
> Статусы: `VERIFIED_SOURCE` — проверено по коду, `DOCUMENTED` — по документации/комментариям репозитория,
> `PARTIAL` — частично, `EXPERIMENTAL` — экспериментальный путь.

## 1. Назначение раздела

Раздел описывает, как устроен движок изнутри: от точки входа и жизненного цикла приложения до игрового цикла,
симуляции, событий, Lua-биндингов, VFS, сети, аудио/AI и точек расширения. Материал рассчитан на C++-разработчиков
и авторов модов, которым нужно понимать, где искать код и какие контракты нельзя нарушать.

Смежные разделы документации:
- [source-map.md](source-map.md) — карта исходников (сгенерированная/сопровождаемая отдельно);
- [source-files.md](source-files.md) — инвентаризация файлов;
- [../introduction/architecture-overview.md](../introduction/architecture-overview.md) — обзор для начинающих;
- [../multiplayer/index.md](../multiplayer/index.md), [../networking/index.md](../networking/index.md) — сеть;
- [../lua/memory-gc.md](../lua/memory-gc.md) — память Lua и GC;
- [../configuration/engine-config.md](../configuration/engine-config.md) — конфигурационные переменные;
- [../units/index.md](../units/index.md), [../weapons/index.md](../weapons/index.md) — геймплейные сущности.

## 2. Карта архитектуры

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

## 3. Слои и каталоги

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

## 4. Как читать исходники

1. Начните с `rts/System/Main.cpp` → `rts/System/SpringApp.cpp` (`Init`, `Startup`, `Run`, `Update`, `Kill`) —
   [Main.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Main.cpp#L28),
   [SpringApp.cpp:243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L243).
2. Далее `rts/Game/GameController.h` и `rts/Game/PreGame.cpp`/`Game.cpp`/`LoadScreen.cpp` — кто такой
   `activeController` и как происходит переход между контроллерами.
3. Для симуляции: `CGame::SimFrame()` в [Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741)
   и вызываемые им `CUnitHandler::Update()`, `CProjectileHandler::Update()`, `CFeatureHandler::Update()`,
   `IPathManager::Update()`.
4. Для Lua: `rts/Lua/LuaHandle.cpp`, `LuaHandleSynced.cpp`, `LuaRules.cpp`, `LuaGaia.cpp`, `LuaUI.cpp`, затем
   конкретные `Lua*Ctrl/Read/Defs` файлы.
5. Для сети: [network-subsystem.md](network-subsystem.md), `rts/Net/GameServer.cpp`, `rts/Net/NetCommands.cpp`.
6. Для поиска по коду используйте `rg`/декодеры; помните, что `synchronized state` — всё, что читается/пишется в
   `CGame::SimFrame()` и вызовах synced Lua, должно быть детерминированным (см.
   [../networking/desync.md](../networking/desync.md)).

## 5. Статусы и ограничения

- В этом разделе нет вымышленных классов или файлов: каждая страница ссылается на реально существующие в pinned
  commit исходники. Поведение, не подтверждённое кодом/доками, помечается `PARTIAL`/`UNVERIFIED`.
- Сборка/запуск тестов при подготовке страниц не выполнялись (если не указано иное); утверждения о
  компиляции примеров-патчей — `EXPERIMENTAL`/`DOCUMENTED`.
- Состояние `HEAD` движка на момент анализа — `2026.11.11`; различия с `master` (5 коммитов вперёд, см.
  `ENGINE_VERSION.md` репозитория документации) не учитываются.

## 6. Страницы раздела

| Страница | Тема |
|---|---|
| [entry-point-and-init.md](entry-point-and-init.md) | Точка входа, CLI, конфиг, порядок инициализации, crash handler |
| [application-lifecycle.md](application-lifecycle.md) | Контроллеры, загрузка, старт, завершение, reload |
| [game-loop.md](game-loop.md) | Главный цикл, update/draw, интерполяция, тайминги |
| [simulation-loop.md](simulation-loop.md) | Порядок симуляции, юниты, пути, снаряды, событийный driven update |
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
| [../multithreading/index.md](../multithreading/index.md) | Потоки и синхронизация |
| [../memory-management/index.md](../memory-management/index.md) | Память, пулы, лимиты |
| [../engine-development/index.md](../engine-development/index.md) | Разработка движка |
