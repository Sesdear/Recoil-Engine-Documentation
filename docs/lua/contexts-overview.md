# Обзор Lua-контекстов Recoil

## Назначение

В Recoil Lua выполняется не в одном глобальном окружении, а в нескольких независимых `lua_State`, каждый со своим `_G`, API-таблицами и правами. Ниже — карта всех контекстов, точек входа и порядка инициализации.

## Сводная таблица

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

Источники: `LuaRules.cpp`, `LuaGaia.cpp`, `LuaUI.cpp`, `LuaMenu.cpp`, `LuaIntro.cpp`, `LuaHandleSynced.cpp`, `LuaHandle.cpp`, `LuaMenuController.cpp`, `LoadScreen.cpp`. [VERIFIED_SOURCE] ([LuaRules.cpp:22-70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [LuaGaia.cpp:18-72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18), [LuaUI.cpp:73-170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73), [LuaMenu.cpp:47-114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L47), [LuaIntro.cpp:53-113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L53))

## Диаграмма контекстов и каналов связи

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

1. **LuaMenu** создаётся контроллером меню (`CLuaMenuController::CLuaMenuController`) при старте `SpringApp`, если задан валидный архив меню (`-menu` или `DefaultLuaMenu`) — до загрузки игры; при входе в игру `LuaMenu` остаётся, но `ActivateGame` вызывается при переходе. [VERIFIED_SOURCE] ([LuaMenuController.cpp:23-36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L23), [LuaMenuController.cpp:66-85](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L66))
2. **LuaIntro** загружается в `CLoadScreen::Init` после создания `CGame` и (при `LoadingMT=1`) запуска потока загрузки игры; `CLuaIntro::LoadFreeHandler()` вызывается до `game->Load()` (single-thread) или параллельно с ним (MT). [VERIFIED_SOURCE] ([LoadScreen.cpp:123-155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L123))
3. **LuaRules** и **LuaGaia** загружаются в `CGame::LoadLua` после чтения карты/дефов/интерфейса и финализации; порядок: `LuaRules` (synced → unsynced), затем `LuaGaia` (synced → unsynced). [VERIFIED_SOURCE] ([Game.cpp:864-895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L864))
4. **LuaUI** загружается в том же `CGame::LoadLua`, после `LEAVE_SYNCED_CODE()`. [VERIFIED_SOURCE] ([Game.cpp:891-895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L891))
5. Для каждого handle после выполнения entry-чанка вызывается глобальная функция `Initialize` (если определена) — `CLuaHandle::LoadCode` вызывает `RunCallInTraceback(...LUA callin "Initialize")` сразу после загрузки кода; это происходит и для `LuaRules`/`LuaGaia`/`LuaUI`/`LuaMenu`/`LuaIntro`. [VERIFIED_SOURCE] ([LuaHandle.cpp:535-553](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535))
6. Базовые обработчики (`gadgets.lua`, `widgets.lua`) загружают отдельные аддоны и вызывают их `Initialize` (см. [luarules.md](luarules.md), [luaui.md](luaui.md)); движок не знает о гаджетах/виджетах как о сущностях — это конвенция базового контента/игры. [VERIFIED_SOURCE] ([widgets-and-gadgets.md:27-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md#L27), [gadgets.lua:145-194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145))
7. После загрузки Lua в `CGame::Load` идёт `eventHandler.GamePreload()` и принудительный `CollectGarbage(true)`; затем `GameStart`/`GameLoaded` вызываются событиями движка. [VERIFIED_SOURCE] ([Game.cpp:477-485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L477))

### Загрузка сохранения

В `CGame::Load` при наличии `saveFileHandler` вызывается `LoadLua(saveFileHandler != nullptr, false)`: первый аргумент `dryRun=true` — `InitSynced` не читает `main.lua`, а `Init` не вызывает `InitUnsynced` (`dryRun || InitUnsynced()`); затем `saveFileHandler->LoadGame()` восстанавливает Lua-состояния/данные, после чего `LoadLua(false, true)` инициализирует **только unsynced** части (`InitUnsynced` для существующих handle). [VERIFIED_SOURCE] ([Game.cpp:451-476](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L451), [LuaHandleSynced.cpp:2405-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405))

### Завершение

`CGame::KillLua` освобождает в порядке: `CLoadScreen` (включая `LuaIntro`), `LuaUI`, `LuaGaia`, `LuaRules`, затем `LuaOpenGL::Free()` и `creg::UnregisterAllCFunctions()`. [VERIFIED_SOURCE] ([Game.cpp:963-990](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L963))

## Точки входа и состав entry-файлов

### `LuaRules` (`LuaRules.cpp`)

- synced: `LuaRules/main.lua`, unsynced: `LuaRules/draw.lua`;
- оба читаются в моде `SPRING_VFS_MOD_BASE` (`M` + `b`); `LoadFile` добавляет `RAW` при dev mode; [VERIFIED_SOURCE] ([LuaRules.cpp:52-65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L52), [LuaHandleSynced.cpp:2521-2526](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2521))
- `CSplitLuaHandle::InitSynced` требует непустой `LuaRules/main.lua`, `InitUnsynced` требует непустой `LuaRules/draw.lua`; если любой пуст — `KillLua()` уничтожает **оба** состояния и handle становится невалидным. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:2405-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405))
- `CLuaRules::CanLoadHandler()` всегда `true`; `CLuaRules::AddSyncedCode` добавляет `Script.PermitHelperAIs`, `AddUnsyncedCode` — `Spring.UnitRendering` и `Spring.FeatureRendering`. [VERIFIED_SOURCE] ([LuaRules.cpp:38-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L38))

В базовом контенте `LuaRules/main.lua`/`draw.lua` отсутствуют: игра обязана предоставить их (обычно тонкие обёртки, подключающие `LuaGadgets/gadgets.lua`). Это видно по `cont/base/springcontent/CMakeLists.txt`: в базовом архиве есть `LuaGadgets/*`, но нет `LuaRules/main.lua`/`draw.lua`. [VERIFIED_SOURCE] ([CMakeLists.txt:110-150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/CMakeLists.txt#L110))

### `LuaGaia` (`LuaGaia.cpp`)

- synced: `LuaGaia/main.lua`, unsynced: `LuaGaia/draw.lua`;
- `GetInitFileModes()` возвращает `SPRING_VFS_MOD SPRING_VFS_MAP_BASE` (`Mmb`: mod, map, base);
- `CanLoadHandler()` требует `gs->useLuaGaia` (modoption `LuaGaia`, default `1`) и наличие **в секции Map** хотя бы одного из `LuaGaia/main.lua`/`LuaGaia/draw.lua` (`vfsHandler->FileExists(..., CVFSHandler::Map) == 1`); при этом `Init` загружает оба файла через `LoadFile` и требует оба непустыми. [VERIFIED_SOURCE] ([LuaGaia.cpp:58-72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L58), [GameSetup.cpp:634-635](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L634), [VFSHandler.h:31-46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.h#L31), [LuaHandleSynced.cpp:2405-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405))
- select team: `teamHandler.GaiaTeamID()`. [VERIFIED_SOURCE] ([LuaGaia.cpp:63-66](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L63))
- `AddSyncedCode`/`AddUnsyncedCode` — пустые (`return true`), поэтому `Spring.UnitRendering`/`FeatureRendering` и `Script.PermitHelperAIs` в LuaGaia отсутствуют (в инвентаризации это видно как эксклюзивные для LuaRules API). [VERIFIED_SOURCE] ([LuaGaia.h:21-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.h#L21), [LuaRules.cpp:81-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L81))

### `LuaUI` (`LuaUI.cpp` + `cont/luaui.lua`)

- `CLuaUI` (`LUA_HANDLE_ORDER_UI = 2000`, `userMode=true`, unsynced).
- Выбор entry: если `CFileHandler::FileExists("luaui.lua", mode)` — загружается `luaui.lua`, иначе `LuaUI/main.lua`; `mode = GetDevMode() ? SPRING_VFS_RAW_FIRST : SPRING_VFS_MOD`. [VERIFIED_SOURCE] ([LuaUI.cpp:92-96](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92))
- Штатный `cont/luaui.lua` устанавливает `LUAUI_DIRNAME = 'LuaUI/'` (или `LuaUI-<Engine.version>/` при наличии), `VFS.DEF_MODE = VFS.RAW_FIRST`, загружает `LUAUI_DIRNAME/main.lua` через `VFS.LoadFile(..., VFS.RAW_ONLY)` и `loadstring`, с `Script.Kill` при ошибке; `return` завершает `luaui.lua` после запуска main. [VERIFIED_SOURCE] ([luaui.lua:14-53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/luaui.lua#L14))
- Штатный `cont/LuaUI/main.lua` подключает `rml_setup.lua`, `utils.lua`, `setupdefs.lua`, `savetable.lua`, `debug.lua`, `fonts.lua`, `layout.lua`, `widgets.lua`, затем определяет глобальные call-in'ы, делегирующие `widgetHandler`. [VERIFIED_SOURCE] ([LuaUI/main.lua:14-25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14), [LuaUI/main.lua:70-180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L70))
- `LuaUI` первым делом вызывает `UpdateTeams()` (права), затем загружает API, `InitializeRmlUi()`, код entry; после загрузки `eventHandler.AddClient(this)` и обновляет call-in'ы `WorldTooltip`, `MapDrawCmd`, `DrawBuildSquare`. [VERIFIED_SOURCE] ([LuaUI.cpp:73-170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73))

### `LuaMenu` (`LuaMenu.cpp`)

- `CLuaMenu` (`LUA_HANDLE_ORDER_MENU = 4000`, `userMode=true`, unsynced);
- entry: `LuaMenu/main.lua`, `LoadFile` использует `SPRING_VFS_MENU SPRING_VFS_MOD SPRING_VFS_BASE` (`eMb`);
- создаётся `CLuaMenuController` при валидном архиве меню (`-menu`/`DefaultLuaMenu`); `ActivateMenu`/`ActivateGame`/`AllowDraw` — специальные call-in'ы. [VERIFIED_SOURCE] ([LuaMenu.cpp:47-133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L47), [LuaMenu.cpp:329-407](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L329), [LuaMenuController.cpp:23-36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L23))

### `LuaIntro` (`LuaIntro.cpp`)

- `CLuaIntro` (`LUA_HANDLE_ORDER_INTRO = 3000`, `userMode=true`, unsynced, `SecondaryGLContext() == true`);
- entry: `LuaIntro/main.lua`, `LoadFile` использует `SPRING_VFS_RAW_FIRST` (raw + mod/map/menu/base, raw имеет приоритет);
- загружается в `CLoadScreen::Init`; `CLoadScreen::Update` вызывает `luaIntro->Update()`, `DrawGenesis()`, `DrawLoadScreen()` и доставляет сообщения `LoadProgress`; `CLoadScreen::Kill` вызывает `Shutdown`/`FreeHandler`. [VERIFIED_SOURCE] ([LuaIntro.cpp:53-113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L53), [LuaIntro.cpp:289-298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L289), [LoadScreen.cpp:138-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L138), [LoadScreen.cpp:266-323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L266))

## Сколько API доступно в каждом контексте

По данным локальной инвентаризации `inventory/lua-api.json` (сгенерирована из pinned commit): [VERIFIED_SOURCE] (inventory)

| Контекст | Записей API | Уникальных имён | Эксклюзивные примеры |
|---|---:|---:|---|
| `rules.synced` | 1010 | 937 | `Script.PermitHelperAIs`, `Spring.PermitHelperAIs` |
| `rules.unsynced` | 1225 | 1113 | `Spring.UnitRendering.*`, `Spring.FeatureRendering.*` (34 функции) |
| `gaia.synced` | 1009 | 936 | — |
| `gaia.unsynced` | 1191 | 1079 | — |
| `ui` | 1293 | 1182 | `RmlUi.*` (103 метода/функции и т.д.), `RmlUi.CreateContext`, ... |
| `menu` | 591 | 517 | `Menu:ActivateMenu`, `Menu:ActivateGame`, `Menu:AllowDraw` |
| `intro` | 590 | 513 | `Intro:DrawLoadScreen`, `Intro:LoadProgress` |

Важно: контекст `ui` включает `RmlUi`, `rules.unsynced` — `Spring.UnitRendering`/`FeatureRendering`; API `LuaRules`/`LuaGaia` почти совпадают, кроме этих исключений и `Script.PermitHelperAIs`. [VERIFIED_SOURCE] (inventory + [LuaRules.cpp:81-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L81), [LuaUI.cpp:116-145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L116))

## Где живут `UnitDefs`, `WeaponDefs`, `FeatureDefs`

Эти таблицы создаются в каждом handle, где подключены `LuaUnitDefs::PushEntries`/`LuaWeaponDefs::PushEntries`/`LuaFeatureDefs::PushEntries`:

| Контекст | `UnitDefs`/`WeaponDefs`/`FeatureDefs` |
|---|---|
| LuaRules synced | да [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:505-507](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L505)) |
| LuaRules unsynced | да ([LuaHandleSynced.cpp:127-129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L127)) |
| LuaGaia synced/unsynced | да (тот же `CSplitLuaHandle::Init` и `CUnsyncedLuaHandle::Init`) |
| LuaUI | да ([LuaUI.cpp:123-125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L123)) |
| LuaMenu | **нет** [VERIFIED_SOURCE] ([LuaMenu.cpp:80-95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L80)) |
| LuaIntro | **нет** [VERIFIED_SOURCE] ([LuaIntro.cpp:76-95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76)) |

## Базовые обработчики (base content) — не часть движка

`cont/base/springcontent/LuaGadgets/gadgets.lua` и `cont/LuaUI/widgets.lua` — **Lua-конвенция** для загрузки гаджетов/виджетов и маршрутизации call-in'ов. Движок вызывает только глобальные call-in'ы в `_G`; игры могут заменить обработчик своим. [VERIFIED_SOURCE] ([widgets-and-gadgets.md:27-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md#L27), [gadgets.lua:145-194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145))

## См. также

- [synced-vs-unsynced.md](synced-vs-unsynced.md)
- [luarules.md](luarules.md), [luagaia.md](luagaia.md), [luaui.md](luaui.md), [luamenu.md](luamenu.md), [luaintro.md](luaintro.md)
- [unit-scripts.md](unit-scripts.md)
