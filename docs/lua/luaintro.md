# LuaIntro: загрузочный экран

## Назначение

`LuaIntro` управляет экраном загрузки игры: отображает прогресс, фон/логотип/музыку (в базовом контенте) и принимает ограниченный ввод, пока игра загружается. `LuaIntro` — unsynced-контекст с `SecondaryGLContext() == true`; движок загружает и уничтожает его в главном потоке, чтобы рисование шло в правильном OpenGL-контексте. [VERIFIED_SOURCE] ([LuaIntro.h:12-33](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.h#L12), [LoadScreen.cpp:138-147](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L138))

## Точка входа и загрузка

| Параметр | Значение |
|---|---|
| Entry | `LuaIntro/main.lua` |
| `LoadFile` mode | `SPRING_VFS_RAW_FIRST` (`r` + `M m e b`), т.е. raw-файлы имеют приоритет над архивами |
| Класс | `CLuaHandle("LuaIntro", LUA_HANDLE_ORDER_INTRO=3000, userMode=true, unsynced)` |
| Загрузка | `CLoadScreen::Init` → `CLuaIntro::LoadFreeHandler()` |
| Завершение | `CLoadScreen::Kill` → `luaIntro->Shutdown()` → `CLuaIntro::FreeHandler()` |
| Socket | не подключается (`InitLuaSocket` не вызывается) |
| RmlUi | отсутствует |

[VERIFIED_SOURCE] ([LuaIntro.cpp:53-113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L53), [LuaIntro.cpp:289-298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L289), [LoadScreen.cpp:123-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L123), [LuaHandle.h:19-27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L19))

После выполнения `LuaIntro/main.lua` движок вызывает глобальную `Initialize`, если она определена (`CLuaHandle::LoadCode`). [VERIFIED_SOURCE] ([LuaHandle.cpp:535-553](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535))

## Call-in'ы загрузочного экрана

- **`DrawLoadScreen()`** — вызывается из `CLoadScreen::Draw` после `ClearScreen`; перед вызовом `CLuaIntro::DrawLoadScreen` включает `LuaOpenGL::SetDrawingEnabled(L, true)` и `EnableCommon(DRAW_SCREEN)`, после вызова выключает. [VERIFIED_SOURCE] ([LuaIntro.cpp:305-329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L305), [LoadScreen.cpp:318-323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L318))
- **`LoadProgress(message, replaceLastLine)`** — вызывается в `CLoadScreen::Update` для каждого сообщения из `loadMessages` (`SetLoadMessage` кладёт пару `(text, replaceLast)`); `CLuaIntro::LoadProgress` передаёт оба аргумента (`string`, `boolean`). [VERIFIED_SOURCE] ([LuaIntro.cpp:332-351](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L332), [LoadScreen.cpp:266-289](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L266), [LoadScreen.cpp:335-344](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L335))
- **`Update()`** — `CLoadScreen::Draw` вызывает `luaIntro->Update()` (`CLuaHandle::Update`, глобальный call-in `Update`), затем `DrawGenesis()` и `DrawLoadScreen()`. [VERIFIED_SOURCE] ([LoadScreen.cpp:318-322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L318), [LuaHandle.cpp:326-330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L326))
- **`DrawGenesis()`**, **`KeyPress`**, **`KeyRelease`**, **`ViewResize`**, **`Shutdown`** — `LoadScreen` напрямую вызывает `luaIntro->DrawGenesis()`, `KeyPress`, `KeyRelease`, `ViewResize` (через `ResizeEvent`), `Shutdown` при `Kill`; `CLuaIntro::GamePreload()` намеренно переопределён как пустой, чтобы не пересекаться с загрузкой. [VERIFIED_SOURCE] ([LoadScreen.cpp:238-263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L238), [LoadScreen.cpp:157-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L157), [LuaIntro.cpp:354-357](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L354))
- `LuaIntro` регистрируется в `eventHandler` (`AddClient`) после загрузки кода, но во время загрузки основным драйвером остаётся `CLoadScreen`/`LoadScreen`; не рассчитывайте на все обычные игровые call-in'ы в этот период. [VERIFIED_SOURCE] ([LuaIntro.cpp:110-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L110), [LoadScreen.cpp:318-323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L318))

### Базовый `LuaIntro/main.lua`

Штатный `cont/base/springcontent/LuaIntro/main.lua`:

- заполняет `LUA_NAME`, `LUA_DIRNAME`, `LUA_VERSION`, выставляет `VFS.DEF_MODE = VFS.RAW_FIRST`; [VERIFIED_SOURCE] ([LuaIntro/main.lua:13-19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/main.lua#L13))
- настраивает log-section (`Spring.SetLogSectionFilterLevel(LUA_NAME, "info")` или fallback-обёртку `Spring.Log` при отсутствии функции); [VERIFIED_SOURCE] ([LuaIntro/main.lua:26-39](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/main.lua#L26))
- подключает `LuaHandler/Utilities/utils.lua` (в котором определяется Lua-хелпер `require`/`include`), затем `LuaHandler/handler.lua` — универсальный обработчик виджетов/аддонов для загрузочного экрана; [VERIFIED_SOURCE] ([LuaIntro/main.lua:46-54](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/main.lua#L46), [utils.lua:22-58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/utils.lua#L22))
- логирует версию Lua/LuaUI (`LUA_VERSION .. " (" .. _VERSION .. ")"`). [VERIFIED_SOURCE] ([LuaIntro/main.lua:56-56](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/main.lua#L56))

## Ограниченный API

`CLuaIntro` вызывает `LuaLibs::OpenUnsynced(L)`, `AddBasicCalls`, `AddCommonModules` и добавляет только следующие группы:

### `Spring` (unsynced control — scoped)

`Echo`, `Log`, `LoadSoundDef`, `PlaySoundFile`, `StopSoundByFilename`, `PlaySoundStream`, `StopSoundStream`, `PauseSoundStream`, `SetSoundStreamVolume`, `SetSoundEffectParams`, `ExtractModArchiveFile`, `SetConfigInt`, `SetConfigFloat`, `SetConfigString`, `CreateDir`, `SetWMIcon`, `SetWMCaption`, `SetWindowGeometry`, `SetWindowMinimized`, `SetWindowMaximized`, `SetLogSectionFilterLevel`. [VERIFIED_SOURCE] ([LuaIntro.cpp:157-198](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L157))

### `Spring` (unsynced read — scoped)

`IsReplay`, `GetViewGeometry`, `GetWindowGeometry`, `GetScreenGeometry`, `GetMiniMapDualScreen`, `GetTeamColor`, `GetTeamOrigColor`, `GetLocalPlayerID`, `GetLocalTeamID`, `GetLocalAllyTeamID`, `GetSpectatingState`, `GetTimer`, `DiffTimers`, `GetSoundStreamTime`, `GetSoundEffectParams`, `GetMouseState`, `GetMouseCursor`, `GetKeyFromScanSymbol`, `GetKeyState`, `GetModKeyState`, `GetPressedKeys`, `GetPressedScans`, `GetInvertQueueKey`, `GetKeyCode`, `GetKeySymbol`, `GetScanSymbol`, `GetKeyBindings`, `GetActionHotKeys`, `GetLogSections`, `GetConfigInt`, `GetConfigFloat`, `GetConfigString`. [VERIFIED_SOURCE] ([LuaIntro.cpp:201-247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L201))

### `Spring` (limited synced read)

`AreHelperAIsEnabled`, `FixedAllies`, `GetGaiaTeamID`, `GetMapOptions`, `GetModOptions`, `GetSideData`, `GetAllyTeamStartBox`, `GetTeamStartPosition`, `GetPlayerList`, `GetTeamList`, `GetAllyTeamList`, `GetPlayerInfo`, `GetAIInfo`, `GetTeamInfo`, `GetTeamLuaAI`, `GetAllyTeamInfo`, `AreTeamsAllied`, `ArePlayersAllied`. [VERIFIED_SOURCE] ([LuaIntro.cpp:250-285](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L250))

### Остальные таблицы

- `VFS` unsynced (включая `Include`, `LoadFile`, `UseArchive`), zip reader/writer, `LuaArchive`, `LuaScream`, `gl`/`GL` (без удалённых `RemoveSomeOpenGLFunctions` функций), `Engine`, `Platform`, `Game`, `CMD`, `CMDTYPE`, `LOG`, `Encoding`, `math`-расширения, `table.new`. [VERIFIED_SOURCE] ([LuaIntro.cpp:76-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76), [LuaIntro.cpp:123-155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L123))
- `Script` — только `AddBasicCalls` + `LuaScream`; строка `LuaInterCall::PushEntriesUnsynced` закомментирована, поэтому `Script.LuaUI`/`Script.LuaRules`/`Script.LuaGaia` недоступны (по исходникам; runtime probe `LuaIntro` не охватывал). [VERIFIED_SOURCE] ([LuaIntro.cpp:86-87](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L86))

### Чего нет

- `UnitDefs`, `WeaponDefs`, `FeatureDefs`;
- `LuaSyncedCtrl`, полный `LuaSyncedRead` (только небольшой список выше; `Spring.GetUnitPosition` в рантайме `nil`);
- `RmlUi`, `LuaSocket`, `LuaInterCall`, `CallAsTeam`, `SendToUnsynced`, `SYNCED`;
- `require`, `package`, `loadlib` (но `dofile`/`loadfile` присутствуют как stdlib по исходникам; в штатном `LuaIntro/main.lua` Lua-хелпер `require` появляется после подключения `LuaHandler/Utilities/utils.lua`).

[VERIFIED_SOURCE] ([LuaIntro.cpp:76-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76), [LuaLibs.cpp:23-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L23))

### Отличие `debug`

`LuaIntro` открывает стандартную `debug` (`OpenUnsynced`), но **не** подключает `LuaDebugExtra`: `debug.traceback` есть, `debug.emulateKeyPress` отсутствует (по исходникам). [VERIFIED_SOURCE] ([LuaIntro.cpp:76-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76), [LuaLibs.cpp:38-43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L38))

## `Spring.Yield` и многопоточная загрузка

При `LoadingMT=1` загрузка игры идёт в отдельном потоке; `CLoadScreen::Init` запускает `CGameLoadThread`, а `CLoadScreen::Draw` рисует `LuaIntro` в главном потоке. В `LuaUnsyncedCtrl` есть `Spring.Yield()`: он освобождает `CLoadLock`/OpenGL-контекст и отдаёт управление, возвращая `true`, пока загрузка многопоточная/безопасная, или `false` при single-thread (тогда дальнейшие вызовы не нужны). [VERIFIED_SOURCE] ([LuaUnsyncedCtrl.cpp:5605-5635](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5605), [LoadScreen.cpp:123-155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L123))

`Spring.Yield` доступен в LuaRules unsynced / LuaGaia unsynced / LuaUI (через `LuaUnsyncedCtrl`), но не в списке `LoadUnsyncedCtrlFunctions` LuaIntro/LuaMenu (в LuaIntro он не регистрируется вручную). Базовые `widgets.lua`/`gadgets.lua` в этой версии не вызывают `Spring.Yield` при загрузке (в отличие от старого behavior-совета в doc-комментарии). [VERIFIED_SOURCE] ([LuaIntro.cpp:157-198](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L157), [LuaUnsyncedCtrl.cpp:5605-5618](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5605))

## Пример

```lua
-- LuaIntro/main.lua
local startedAt = nil
local lastMessage = ""

function Initialize()
  startedAt = os.clock()
  Spring.Echo("LuaIntro: start")
end

function LoadProgress(message, replaceLastLine)
  -- message приходит строкой из CLoadScreen::SetLoadMessage
  lastMessage = message or ""
end

function DrawLoadScreen()
  local vsx, vsy = gl.GetViewSizes()
  local elapsed = math.max(0, os.clock() - (startedAt or os.clock()))
  local progress = math.min(1, elapsed / 30) -- демонстрационная оценка, не реальный прогресс

  gl.Color(0.05, 0.05, 0.08, 1)
  gl.Rect(0, 0, vsx, vsy)

  gl.Color(1, 1, 1, 1)
  gl.Text(lastMessage ~= "" and lastMessage or "Loading...", vsx * 0.5, vsy * 0.55, 24, "oc")

  local barW = vsx * 0.6
  local x0 = (vsx - barW) * 0.5
  local y0 = vsy * 0.25
  gl.Color(0.2, 0.2, 0.25, 1)
  gl.Rect(x0, y0, x0 + barW, y0 + 12)
  gl.Color(0.4, 0.8, 1, 1)
  gl.Rect(x0, y0, x0 + barW * progress, y0 + 12)
end

function Shutdown()
  Spring.Echo("LuaIntro: shutdown")
end
```

Примечание: это упрощённая демонстрационная заглушка. В штатном `LuaIntro` прогресс не передаётся числом в `LoadProgress`: базовый аддон `LuaIntro/Addons/loadprogress.lua` оценивает его через `os.clock()` и кэш времени загрузки (`loadprogress_cached.lua`), а `main.lua`/`handler.lua` распределяет `LoadProgress(message, replaceLastLine)` по аддонам. [VERIFIED_SOURCE] ([loadprogress.lua:18-40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/Addons/loadprogress.lua#L18), [Addons/main.lua:19-24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/Addons/main.lua#L19), [Addons/main.lua:26-32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/Addons/main.lua#L26))

> Пример проверен статически, не запускался в движке; в штатном загрузочном экране используются `LuaHandler/handler.lua` и аддоны `LuaIntro/Addons/*.lua`. [VERIFIED_SOURCE] ([LuaIntro/main.lua:46-54](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/main.lua#L46))

## См. также

- [contexts-overview.md](contexts-overview.md)
- [luamenu.md](luamenu.md)
- [lua-cpp-interaction.md](lua-cpp-interaction.md)
