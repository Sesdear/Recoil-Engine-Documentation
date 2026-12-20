# Обзор Lua-контекстов Recoil

На этой странице собрана карта всех Lua-контекстов Recoil: где какие файлы запускаются, когда создаётся контекст, какие права у кода и сколько API ему доступно. Если вы пишете гаджет, виджет или unit-скрипт и не понимаете, почему функция «есть в одном месте и отсутствует в другом», начните отсюда.

## Что это такое

В Recoil Lua выполняется не в одном глобальном окружении, а в нескольких независимых состояниях `lua_State`. У каждого — своя глобальная таблица `_G`, свои таблицы `Spring`, `Script`, `VFS` и свой набор разрешённых функций.

**Контекст** — это отдельное Lua-состояние. **Synced**-контекст участвует в детерминированной симуляции и выполняется на всех клиентах; **unsynced**-контекст работает локально на компьютере игрока (интерфейс, отрисовка, ввод). Подробнее о различиях — в [synced-vs-unsynced.md](synced-vs-unsynced.md).

## Зачем это нужно

Разные задачи требуют разных прав:

- игровая логика (`LuaRules` synced) должна одинаково выполняться на всех клиентах и уметь менять симуляцию;
- интерфейс (`LuaUI`) должен читать состояние игры с учётом видимости игрока, но **не** должен иметь прямого доступа к изменению юнитов и ресурсов;
- экран загрузки (`LuaIntro`) и меню (`LuaMenu`) работают до или вне матча, поэтому получают только урезанный набор функций;
- нейтральные объекты карты (`LuaGaia`) вынесены в отдельный split-контекст, похожий на `LuaRules`.

## Как это работает

### Сводная таблица

| Контекст | Класс/режим | Файлы входа | VFS-режим загрузки входа | Когда создаётся | Права (select team) |
|---|---|---|---|---|---|
| `LuaRules` synced | `CSyncedLuaHandle` (часть `CSplitLuaHandle`) | `LuaRules/main.lua` | `SPRING_VFS_MOD_BASE` (`Mb`) | `CGame::LoadLua` при загрузке игры | fullCtrl/fullRead/ALL/ALL/ALL (select = ALL) |
| `LuaRules` unsynced | `CUnsyncedLuaHandle` | `LuaRules/draw.lua` | `SPRING_VFS_MOD_BASE` (`Mb`) | сразу после synced в `LoadLua` | те же ALL/ALL/ALL |
| `LuaGaia` synced | `CSyncedLuaHandle` (часть `CSplitLuaHandle`) | `LuaGaia/main.lua` | `SPRING_VFS_MOD` + `SPRING_VFS_MAP_BASE` = `Mmb` | `CGame::LoadLua`, после LuaRules | fullCtrl/fullRead/ALL/ALL, select = GaiaTeamID |
| `LuaGaia` unsynced | `CUnsyncedLuaHandle` | `LuaGaia/draw.lua` | `Mmb` | сразу после synced | те же |
| `LuaUI` | `CLuaHandle` (unsynced, `userMode=true`) | `luaui.lua`, если существует; иначе `LuaUI/main.lua` | dev: `RAW_FIRST`; иначе `VFS.MOD` | `CGame::LoadLua` после LuaGaia | зависит от `UpdateTeams()`: godMode/spectator/team |
| `LuaMenu` | `CLuaHandle` (unsynced, `userMode=true`) | `LuaMenu/main.lua` | `SPRING_VFS_MENU SPRING_VFS_MOD SPRING_VFS_BASE` (`eMb`) | `CLuaMenuController` при старте/возврате в меню | `userMode=true`, права по `LuaMenu` |
| `LuaIntro` | `CLuaHandle` (unsynced, `userMode=true`) | `LuaIntro/main.lua` | `SPRING_VFS_RAW_FIRST` | `CLoadScreen::Init` | `userMode=true`, ограниченный API |
| Lua Unit Scripts | `CLuaUnitScript` (внутри synced `LuaRules`/`LuaGaia`) | `scripts/<scriptName>` через base-gadget `unit_script.lua` | зависит от `UNITSCRIPT_DIR`/`VFSMODE` (`ZIP_ONLY` или `RAW_ONLY` в dev) | при `UnitCreated` (после `LuaRules`/`LuaGaia` synced) | наследует права synced-handle |
| RmlUi/Sol2 | C++-биндинги поверх `lua_State` LuaUI | `RmlUi` таблица; документы `.rml` | `RAW_FIRST` через `VFSFileInterface` | при создании `LuaUI` (`InitializeRmlUi`) | права LuaUI |

[VERIFIED_SOURCE]

### Карта контекстов и каналов связи

```mermaid
flowchart TB
    subgraph RS["Synced (симуляция)"]
        R_MAIN["LuaRules/main.lua\n(Gadgets, synced)"]
        G_MAIN["LuaGaia/main.lua\n(Gadgets, synced)"]
        US["CLuaUnitScript\nвнутри LuaRules/LuaGaia synced"]
    end
    subgraph RU["Unsynced (клиент)"]
        R_DRAW["LuaRules/draw.lua\n(Gadgets, unsynced)"]
        G_DRAW["LuaGaia/draw.lua\n(Gadgets, unsynced)"]
        UI["LuaUI\nluaui.lua / LuaUI/main.lua\nWidgets"]
        MENU["LuaMenu\nLuaMenu/main.lua"]
        INTRO["LuaIntro\nLuaIntro/main.lua"]
        RML["RmlUi/Sol2\nвнутри LuaUI"]
    end

    R_MAIN <-->|"SendToUnsynced / RecvFromSynced"| R_DRAW
    G_MAIN <-->|"SendToUnsynced / RecvFromSynced"| G_DRAW
    R_MAIN -.->|"SYNCED proxy"| R_DRAW
    G_MAIN -.->|"SYNCED proxy"| G_DRAW
    R_MAIN -->|"Spring.UnitScript.*"| US
    G_MAIN -->|"Spring.UnitScript.*"| US
    UI -->|"Script.LuaUI"| UI
    R_DRAW -->|"Script.LuaUI"| UI
    G_DRAW -->|"Script.LuaUI"| UI
    UI -->|"Spring.SendLuaRulesMsg"| R_MAIN
    UI -->|"Spring.SendLuaGaiaMsg"| G_MAIN
    MENU -->|"Spring.SendLuaUIMsg"| UI
    R_DRAW -->|"Script.LuaRules (сам себя)"| R_DRAW
    R_MAIN -->|"Script.LuaRules (сам себя)"| R_MAIN
```

Стрелки `Script.LuaXYZ` и сообщения описаны в [synced-vs-unsynced.md](synced-vs-unsynced.md) и [lua-cpp-interaction.md](lua-cpp-interaction.md).

## Порядок инициализации и завершения

### Обычный запуск игры (не сохранение)

1. **LuaMenu** создаётся контроллером меню (`CLuaMenuController::CLuaMenuController`) при старте `SpringApp`, если задан валидный архив меню (`-menu` или `DefaultLuaMenu`), — до загрузки игры; при входе в игру `LuaMenu` остаётся, но `ActivateGame` вызывается при переходе. [VERIFIED_SOURCE]
2. **LuaIntro** загружается в `CLoadScreen::Init` после создания `CGame` и (при `LoadingMT=1`) запуска потока загрузки игры; `CLuaIntro::LoadFreeHandler()` вызывается до `game->Load()` (single-thread) или параллельно с ним (MT). [VERIFIED_SOURCE]
3. **LuaRules** и **LuaGaia** загружаются в `CGame::LoadLua` после чтения карты/дефов/интерфейса и финализации; порядок: `LuaRules` (synced → unsynced), затем `LuaGaia` (synced → unsynced). [VERIFIED_SOURCE]
4. **LuaUI** загружается в том же `CGame::LoadLua`, после `LEAVE_SYNCED_CODE()`. [VERIFIED_SOURCE]
5. Для каждого handle после выполнения entry-чанка вызывается глобальная функция `Initialize` (если определена): `CLuaHandle::LoadCode` вызывает `RunCallInTraceback(... "Initialize")` сразу после загрузки кода; это происходит для `LuaRules`/`LuaGaia`/`LuaUI`/`LuaMenu`/`LuaIntro`. [VERIFIED_SOURCE]
6. Базовые обработчики (`gadgets.lua`, `widgets.lua`) загружают отдельные аддоны и вызывают их `Initialize` (см. [luarules.md](luarules.md), [luaui.md](luaui.md)); движок не знает о гаджетах/виджетах как о сущностях — это конвенция базового контента/игры. [VERIFIED_SOURCE]
7. После загрузки Lua в `CGame::Load` идёт `eventHandler.GamePreload()` и принудительный `CollectGarbage(true)`; затем `GameStart`/`GameLoaded` вызываются событиями движка. [VERIFIED_SOURCE]

### Загрузка сохранения

В `CGame::Load` при наличии `saveFileHandler` вызывается `LoadLua(saveFileHandler != nullptr, false)`: первый аргумент `dryRun=true` — `InitSynced` не читает `main.lua`, а `Init` не вызывает `InitUnsynced` (`dryRun || InitUnsynced()`); затем `saveFileHandler->LoadGame()` восстанавливает Lua-состояния/данные, после чего `LoadLua(false, true)` инициализирует **только unsynced** части (`InitUnsynced` для существующих handle). [VERIFIED_SOURCE]

### Завершение

`CGame::KillLua` освобождает в порядке: `CLoadScreen` (включая `LuaIntro`), `LuaUI`, `LuaGaia`, `LuaRules`, затем `LuaOpenGL::Free()` и `creg::UnregisterAllCFunctions()`. [VERIFIED_SOURCE]

## Точки входа и состав файлов

### `LuaRules`

- synced: `LuaRules/main.lua`, unsynced: `LuaRules/draw.lua`;
- оба обязательны: `InitSynced`/`InitUnsynced` требуют непустой код; если одного файла нет или он пуст, `KillLua()` уничтожает **оба** состояния. [VERIFIED_SOURCE]
- в базовом контенте `LuaRules/main.lua`/`draw.lua` отсутствуют: игра обязана предоставить их (обычно тонкие обёртки, подключающие `LuaGadgets/gadgets.lua`). [VERIFIED_SOURCE]
- `CanLoadHandler()` всегда `true`; `Script.PermitHelperAIs` — только synced `LuaRules`, `Spring.UnitRendering`/`Spring.FeatureRendering` — только unsynced `LuaRules`. [VERIFIED_SOURCE]

### `LuaGaia`

- synced: `LuaGaia/main.lua`, unsynced: `LuaGaia/draw.lua`;
- `CanLoadHandler()` требует modoption `LuaGaia` (`gs->useLuaGaia`, по умолчанию `1`) и наличия хотя бы одного из файлов **в секции Map** (архив карты); после этого `Init` загружает оба файла и требует оба непустыми. [VERIFIED_SOURCE]
- select team: `teamHandler.GaiaTeamID()`. [VERIFIED_SOURCE]
- `AddSyncedCode`/`AddUnsyncedCode` пустые: `Script.PermitHelperAIs`, `Spring.UnitRendering` и `Spring.FeatureRendering` в LuaGaia отсутствуют. [VERIFIED_SOURCE]

### `LuaUI`

- `luaui.lua`, если он существует в выбранном режиме; иначе `LuaUI/main.lua`. Режим: `LuaDevMode ? SPRING_VFS_RAW_FIRST : SPRING_VFS_MOD`. [VERIFIED_SOURCE]
- `UpdateTeams()` (права) вызывается до загрузки API, `InitializeRmlUi()` и кода entry; после загрузки `eventHandler.AddClient(this)` и обновляются call-in'ы `WorldTooltip`, `MapDrawCmd`, `DrawBuildSquare`. [VERIFIED_SOURCE]
- штатный `cont/luaui.lua` задаёт `LUAUI_DIRNAME = 'LuaUI/'` (или `LuaUI-<Engine.version>/`), `VFS.DEF_MODE = VFS.RAW_FIRST`, загружает `LUAUI_DIRNAME/main.lua` через `VFS.LoadFile(..., VFS.RAW_ONLY)` и `loadstring`, а при ошибке вызывает `Script.Kill`. [VERIFIED_SOURCE]
- штатный `cont/LuaUI/main.lua` подключает `rml_setup.lua`, `utils.lua`, `setupdefs.lua`, `savetable.lua`, `debug.lua`, `fonts.lua`, `layout.lua`, `widgets.lua` и определяет глобальные call-in'ы, делегирующие `widgetHandler`. [VERIFIED_SOURCE]

### `LuaMenu`

- entry: `LuaMenu/main.lua`; `LoadFile` использует `SPRING_VFS_MENU SPRING_VFS_MOD SPRING_VFS_BASE` (`eMb`); [VERIFIED_SOURCE]
- создаётся `CLuaMenuController` при валидном архиве меню (`-menu`/`DefaultLuaMenu`); специальные call-in'ы — `ActivateMenu(msg)`, `ActivateGame()`, `AllowDraw()`. [VERIFIED_SOURCE]

### `LuaIntro`

- entry: `LuaIntro/main.lua`; `LoadFile` использует `SPRING_VFS_RAW_FIRST` (raw имеет приоритет); [VERIFIED_SOURCE]
- загружается в `CLoadScreen::Init`; `CLoadScreen::Update` вызывает `luaIntro->Update()`, `DrawGenesis()`, `DrawLoadScreen()` и доставляет сообщения `LoadProgress`; `CLoadScreen::Kill` вызывает `Shutdown`/`FreeHandler`. [VERIFIED_SOURCE]

## Сколько API доступно в каждом контексте

По данным локальной инвентаризации `inventory/lua-api.json` (сгенерирована из pinned commit): [VERIFIED_SOURCE] (inventory)

| Контекст | Записей API | Уникальных имён | Эксклюзивные примеры |
|---|---:|---:|---|
| `rules.synced` | 1010 | 937 | `Script.PermitHelperAIs` |
| `rules.unsynced` | 1225 | 1113 | `Spring.UnitRendering.*`, `Spring.FeatureRendering.*` (34 функции) |
| `gaia.synced` | 1009 | 936 | — |
| `gaia.unsynced` | 1191 | 1079 | — |
| `ui` | 1293 | 1182 | `RmlUi.*` (103 метода/функции и т.д.), `RmlUi.CreateContext`, ... |
| `menu` | 591 | 517 | `Menu:ActivateMenu`, `Menu:ActivateGame`, `Menu:AllowDraw` |
| `intro` | 590 | 513 | `Intro:DrawLoadScreen`, `Intro:LoadProgress` |

Важно: контекст `ui` включает `RmlUi`, `rules.unsynced` — `Spring.UnitRendering`/`FeatureRendering`; API `LuaRules`/`LuaGaia` почти совпадают, кроме этих исключений и `Script.PermitHelperAIs`. [VERIFIED_SOURCE] (inventory)

## Где живут `UnitDefs`, `WeaponDefs`, `FeatureDefs`

Эти таблицы создаются в контекстах, где подключены `LuaUnitDefs::PushEntries`/`LuaWeaponDefs::PushEntries`/`LuaFeatureDefs::PushEntries`:

| Контекст | `UnitDefs`/`WeaponDefs`/`FeatureDefs` |
|---|---|
| LuaRules synced | да [VERIFIED_SOURCE] |
| LuaRules unsynced | да [VERIFIED_SOURCE] |
| LuaGaia synced/unsynced | да (тот же `CSplitLuaHandle::Init` и `CUnsyncedLuaHandle::Init`) |
| LuaUI | да [VERIFIED_SOURCE] |
| LuaMenu | **нет** [VERIFIED_SOURCE] |
| LuaIntro | **нет** [VERIFIED_SOURCE] |

## Базовые обработчики (base content) — не часть движка

`cont/base/springcontent/LuaGadgets/gadgets.lua` и `cont/LuaUI/widgets.lua` — **Lua-конвенция** для загрузки гаджетов/виджетов и маршрутизации call-in'ов. Движок вызывает только глобальные call-in'ы в `_G`; игры могут заменить обработчик своим. [VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как исправить |
|---|---|---|
| `LuaRules` не загрузился после правки `main.lua` | Нет `LuaRules/draw.lua` или он пуст — уничтожаются оба состояния. | Создайте оба файла и подключите обработчик гаджетов. |
| `LuaUI` ничего не рисует | Нет `luaui.lua`/`LuaUI/main.lua` или entry пуст — `KillLua()`. | Проверьте entry-файл и его режим загрузки. |
| `UnitDefs == nil` в `LuaMenu`/`LuaIntro` | Эти таблицы подключаются только в `LuaRules`/`LuaGaia`/`LuaUI`. | Не используйте defs в menu/intro; передавайте данные из доступных источников. |
| `LuaGaia` не запустилась | Нет файлов в секции Map или modoption `LuaGaia` выключен. | Положите `LuaGaia/main.lua` и `LuaGaia/draw.lua` в архив карты. |
| `Spring.UnitRendering` отсутствует в `LuaGaia` | Это эксклюзив unsynced `LuaRules`. | Используйте `LuaRules` или проверяйте наличие функции. |
| Изменения raw-файлов не видны | Без `LuaDevMode` входы split-контекстов читаются из архивов VFS. | Включите `LuaDevMode` локально или пересоберите архив. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **`LuaRules` (`LuaRules.cpp`).** Оба входа читаются в `SPRING_VFS_MOD_BASE` (`M` + `b`); `LoadFile` добавляет `RAW` при dev mode. `CSplitLuaHandle::InitSynced` требует непустой `LuaRules/main.lua`, `InitUnsynced` — `LuaRules/draw.lua`; пустой файл приводит к `KillLua()` и уничтожению обоих состояний. `CLuaRules::CanLoadHandler()` всегда `true`; `CLuaRules::AddSyncedCode` добавляет `Script.PermitHelperAIs`, `AddUnsyncedCode` — `Spring.UnitRendering` и `Spring.FeatureRendering`. В базовом контенте `LuaRules/main.lua`/`draw.lua` отсутствуют: в `cont/base/springcontent/LuaGadgets/*` есть обработчик, но нет entry-файлов.

    **`LuaGaia` (`LuaGaia.cpp`).** `GetInitFileModes()` возвращает `SPRING_VFS_MOD SPRING_VFS_MAP_BASE` (`Mmb`). `CanLoadHandler()` требует `gs->useLuaGaia` (modoption `LuaGaia`, default `1`) и наличие хотя бы одного из `LuaGaia/main.lua`/`LuaGaia/draw.lua` в `CVFSHandler::Map`; при этом `Init` загружает оба файла через `LoadFile` и требует оба непустыми. `selectTeam` — `teamHandler.GaiaTeamID()`. `AddSyncedCode`/`AddUnsyncedCode` — `return true` (пустые), поэтому `Spring.UnitRendering`/`FeatureRendering`/`Script.PermitHelperAIs` отсутствуют.

    **`LuaUI` (`LuaUI.cpp` + `cont/luaui.lua`).** `CLuaUI` имеет `LUA_HANDLE_ORDER_UI = 2000`, `userMode=true`, unsynced. Выбор entry: если `CFileHandler::FileExists("luaui.lua", mode)` — загружается `luaui.lua`, иначе `LuaUI/main.lua`; `mode = GetDevMode() ? SPRING_VFS_RAW_FIRST : SPRING_VFS_MOD`. Штатный `cont/luaui.lua` устанавливает `LUAUI_DIRNAME = 'LuaUI/'` (или `LuaUI-<Engine.version>/` при наличии), `VFS.DEF_MODE = VFS.RAW_FIRST`, загружает `LUAUI_DIRNAME/main.lua` через `VFS.LoadFile(..., VFS.RAW_ONLY)` и `loadstring`, при ошибке вызывает `Script.Kill`; `return` завершает `luaui.lua` после запуска main. Штатный `cont/LuaUI/main.lua` подключает `rml_setup.lua`, `utils.lua`, `setupdefs.lua`, `savetable.lua`, `debug.lua`, `fonts.lua`, `layout.lua`, `widgets.lua`, затем определяет глобальные call-in'ы, делегирующие `widgetHandler`. `LuaUI` первым делом вызывает `UpdateTeams()`, затем загружает API, `InitializeRmlUi()`, код entry; после загрузки — `eventHandler.AddClient(this)` и обновление `WorldTooltip`, `MapDrawCmd`, `DrawBuildSquare`.

    **`LuaMenu` (`LuaMenu.cpp`).** `CLuaMenu` — `LUA_HANDLE_ORDER_MENU = 4000`, `userMode=true`, unsynced; entry `LuaMenu/main.lua`, `LoadFile` в `SPRING_VFS_MENU SPRING_VFS_MOD SPRING_VFS_BASE` (`eMb`); создаётся `CLuaMenuController` при валидном архиве меню; вызывает спец. call-in'ы `ActivateMenu`/`ActivateGame`/`AllowDraw`.

    **`LuaIntro` (`LuaIntro.cpp`).** `CLuaIntro` — `LUA_HANDLE_ORDER_INTRO = 3000`, `userMode=true`, unsynced, `SecondaryGLContext() == true`; entry `LuaIntro/main.lua`, `LoadFile` в `SPRING_VFS_RAW_FIRST`; загружается в `CLoadScreen::Init`; `CLoadScreen::Update` вызывает `luaIntro->Update()`, `DrawGenesis()`, `DrawLoadScreen()` и доставляет сообщения `LoadProgress`; `CLoadScreen::Kill` вызывает `Shutdown`/`FreeHandler`.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Entry, VFS-режимы и обработчики: [LuaRules.cpp:22-70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [LuaGaia.cpp:18-72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18), [LuaUI.cpp:73-170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73), [LuaMenu.cpp:47-114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L47), [LuaIntro.cpp:53-113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L53).
    - Порядок загрузки и завершения: [Game.cpp:864-895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L864), [Game.cpp:891-895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L891), [Game.cpp:451-476](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L451), [Game.cpp:477-485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L477), [Game.cpp:963-990](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L963), [LuaHandle.cpp:535-553](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535), [LuaHandleSynced.cpp:2405-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405).
    - `LuaMenuController` и `LoadScreen`: [LuaMenuController.cpp:23-36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L23), [LuaMenuController.cpp:66-85](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L66), [LoadScreen.cpp:123-155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L123), [LoadScreen.cpp:138-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L138), [LoadScreen.cpp:266-323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L266).
    - `LuaRules`: [LuaRules.cpp:22-70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [LuaRules.cpp:38-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L38), [LuaRules.cpp:52-65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L52), [LuaHandleSynced.cpp:2521-2526](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2521), [CMakeLists.txt:110-150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/CMakeLists.txt#L110).
    - `LuaGaia`: [LuaGaia.cpp:58-72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L58), [LuaGaia.cpp:63-66](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L63), [LuaGaia.h:21-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.h#L21), [GameSetup.cpp:634-635](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L634), [VFSHandler.h:31-46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.h#L31).
    - `LuaUI`: [LuaUI.cpp:92-96](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92), [LuaUI.cpp:73-170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73), [luaui.lua:14-53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/luaui.lua#L14), [LuaUI/main.lua:14-25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14), [LuaUI/main.lua:70-180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L70).
    - `LuaMenu`/`LuaIntro`: [LuaMenu.cpp:47-133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L47), [LuaMenu.cpp:329-407](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L329), [LuaIntro.cpp:53-113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L53), [LuaIntro.cpp:289-298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L289).
    - `UnitDefs`/`WeaponDefs`/`FeatureDefs`: [LuaHandleSynced.cpp:505-507](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L505), [LuaHandleSynced.cpp:127-129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L127), [LuaUI.cpp:123-125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L123), [LuaMenu.cpp:80-95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L80), [LuaIntro.cpp:76-95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76).
    - Базовые обработчики: [widgets-and-gadgets.md:27-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md#L27), [gadgets.lua:145-194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145).
    - Инвентаризация API: `inventory/lua-api.json`; исключения `LuaRules`/`LuaGaia`: [LuaRules.cpp:81-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L81), [LuaUI.cpp:116-145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L116).

## См. также

- [synced-vs-unsynced.md](synced-vs-unsynced.md) — изоляция, обмен данными и права.
- [luarules.md](luarules.md), [luagaia.md](luagaia.md), [luaui.md](luaui.md), [luamenu.md](luamenu.md), [luaintro.md](luaintro.md) — отдельные контексты.
- [unit-scripts.md](unit-scripts.md) — unit-скрипты внутри synced `LuaRules`/`LuaGaia`.
- [lua-cpp-interaction.md](lua-cpp-interaction.md) — как C++ создаёт состояния и регистрирует API.
