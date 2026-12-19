# LuaIntro: загрузочный экран

`LuaIntro` управляет экраном загрузки игры: отображает прогресс, фон/логотип/музыку (в базовом контенте) и принимает ограниченный ввод, пока игра загружается. `LuaIntro` — unsynced-контекст с `SecondaryGLContext() == true`; движок загружает и уничтожает его в главном потоке, чтобы рисование шло в правильном OpenGL-контексте. [VERIFIED_SOURCE]

## Что это такое

**LuaIntro** — отдельное Lua-состояние для загрузочного экрана. Оно стартует после создания `CGame` и работает, пока идёт загрузка карты и игры; после загрузки уничтожается. В отличие от `LuaUI`, доступ к игровым данных и API сильно ограничен.

## Зачем это нужно

Без `LuaIntro` игрок видел бы пустой экран или статичную картинку. Контекст позволяет:

- рисовать индикатор загрузки и выводить текст `LoadProgress`;
- показывать логотип, фон и проигрывать музыку;
- обрабатывать базовый ввод и изменение размера окна.

## Как это работает

### Точка входа и загрузка

| Параметр | Значение |
|---|---|
| Entry | `LuaIntro/main.lua` |
| `LoadFile` mode | `SPRING_VFS_RAW_FIRST` (`r` + `M m e b`), т.е. raw-файлы имеют приоритет над архивами |
| Класс | `CLuaHandle("LuaIntro", LUA_HANDLE_ORDER_INTRO=3000, userMode=true, unsynced)` |
| Загрузка | `CLoadScreen::Init` → `CLuaIntro::LoadFreeHandler()` |
| Завершение | `CLoadScreen::Kill` → `luaIntro->Shutdown()` → `CLuaIntro::FreeHandler()` |
| Socket | не подключается (`InitLuaSocket` не вызывается) |
| RmlUi | отсутствует |

[VERIFIED_SOURCE]

После выполнения `LuaIntro/main.lua` движок вызывает глобальную `Initialize`, если она определена (`CLuaHandle::LoadCode`). [VERIFIED_SOURCE]

### Call-in'ы загрузочного экрана

- **`DrawLoadScreen()`** — вызывается из `CLoadScreen::Draw` после `ClearScreen`; перед вызовом `CLuaIntro::DrawLoadScreen` включает `LuaOpenGL::SetDrawingEnabled(L, true)` и `EnableCommon(DRAW_SCREEN)`, после вызова выключает. [VERIFIED_SOURCE]
- **`LoadProgress(message, replaceLastLine)`** — вызывается в `CLoadScreen::Update` для каждого сообщения из `loadMessages` (`SetLoadMessage` кладёт пару `(text, replaceLast)`); `CLuaIntro::LoadProgress` передаёт оба аргумента (`string`, `boolean`). [VERIFIED_SOURCE]
- **`Update()`** — `CLoadScreen::Draw` вызывает `luaIntro->Update()` (`CLuaHandle::Update`, глобальный call-in `Update`), затем `DrawGenesis()` и `DrawLoadScreen()`. [VERIFIED_SOURCE]
- **`DrawGenesis()`**, **`KeyPress`**, **`KeyRelease`**, **`ViewResize`**, **`Shutdown`** — `LoadScreen` напрямую вызывает `luaIntro->DrawGenesis()`, `KeyPress`, `KeyRelease`, `ViewResize` (через `ResizeEvent`), `Shutdown` при `Kill`; `CLuaIntro::GamePreload()` намеренно переопределён как пустой, чтобы не пересекаться с загрузкой. [VERIFIED_SOURCE]
- `LuaIntro` регистрируется в `eventHandler` (`AddClient`) после загрузки кода, но во время загрузки основным драйвером остаётся `CLoadScreen`/`LoadScreen`; не рассчитывайте на все обычные игровые call-in'ы в этот период. [VERIFIED_SOURCE]

### Базовый `LuaIntro/main.lua`

Штатный `cont/base/springcontent/LuaIntro/main.lua`:

- заполняет `LUA_NAME`, `LUA_DIRNAME`, `LUA_VERSION`, выставляет `VFS.DEF_MODE = VFS.RAW_FIRST`; [VERIFIED_SOURCE]
- настраивает log-section (`Spring.SetLogSectionFilterLevel(LUA_NAME, "info")` или fallback-обёртку `Spring.Log` при отсутствии функции); [VERIFIED_SOURCE]
- подключает `LuaHandler/Utilities/utils.lua` (в котором определяется Lua-хелпер `require`/`include`), затем `LuaHandler/handler.lua` — универсальный обработчик виджетов/аддонов для загрузочного экрана; [VERIFIED_SOURCE]
- логирует версию Lua/LuaUI (`LUA_VERSION .. " (" .. _VERSION .. ")"`). [VERIFIED_SOURCE]

## Практическая реализация загрузочного экрана

Разместите файл `LuaIntro/main.lua` в игре или в raw-файлах (raw имеет приоритет благодаря `RAW_FIRST`). Минимальный пример:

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

Разбор:

- `Initialize` сохраняет момент старта через `os.clock()` (`os` доступен в unsynced-контексте).
- `LoadProgress` получает текст сообщения и флаг замены последней строки; числового процента загрузки движок не передаёт.
- `DrawLoadScreen` рисует фон, текст и полосу прогресса; `gl.GetViewSizes` возвращает размеры окна.
- `Shutdown` вызывается при завершении загрузочного экрана.

Примечание: это упрощённая демонстрационная заглушка. В штатном `LuaIntro` прогресс не передаётся числом в `LoadProgress`: базовый аддон `LuaIntro/Addons/loadprogress.lua` оценивает его через `os.clock()` и кэш времени загрузки (`loadprogress_cached.lua`), а `main.lua`/`handler.lua` распределяет `LoadProgress(message, replaceLastLine)` по аддонам. [VERIFIED_SOURCE]

> Пример проверен статически, не запускался в движке; в штатном загрузочном экране используются `LuaHandler/handler.lua` и аддоны `LuaIntro/Addons/*.lua`. [VERIFIED_SOURCE]

## Ограниченный API

`CLuaIntro` вызывает `LuaLibs::OpenUnsynced(L)`, `AddBasicCalls`, `AddCommonModules` и добавляет только следующие группы:

### `Spring` (unsynced control — scoped)

`Echo`, `Log`, `LoadSoundDef`, `PlaySoundFile`, `StopSoundByFilename`, `PlaySoundStream`, `StopSoundStream`, `PauseSoundStream`, `SetSoundStreamVolume`, `SetSoundEffectParams`, `ExtractModArchiveFile`, `SetConfigInt`, `SetConfigFloat`, `SetConfigString`, `CreateDir`, `SetWMIcon`, `SetWMCaption`, `SetWindowGeometry`, `SetWindowMinimized`, `SetWindowMaximized`, `SetLogSectionFilterLevel`. [VERIFIED_SOURCE]

### `Spring` (unsynced read — scoped)

`IsReplay`, `GetViewGeometry`, `GetWindowGeometry`, `GetScreenGeometry`, `GetMiniMapDualScreen`, `GetTeamColor`, `GetTeamOrigColor`, `GetLocalPlayerID`, `GetLocalTeamID`, `GetLocalAllyTeamID`, `GetSpectatingState`, `GetTimer`, `DiffTimers`, `GetSoundStreamTime`, `GetSoundEffectParams`, `GetMouseState`, `GetMouseCursor`, `GetKeyFromScanSymbol`, `GetKeyState`, `GetModKeyState`, `GetPressedKeys`, `GetPressedScans`, `GetInvertQueueKey`, `GetKeyCode`, `GetKeySymbol`, `GetScanSymbol`, `GetKeyBindings`, `GetActionHotKeys`, `GetLogSections`, `GetConfigInt`, `GetConfigFloat`, `GetConfigString`. [VERIFIED_SOURCE]

### `Spring` (limited synced read)

`AreHelperAIsEnabled`, `FixedAllies`, `GetGaiaTeamID`, `GetMapOptions`, `GetModOptions`, `GetSideData`, `GetAllyTeamStartBox`, `GetTeamStartPosition`, `GetPlayerList`, `GetTeamList`, `GetAllyTeamList`, `GetPlayerInfo`, `GetAIInfo`, `GetTeamInfo`, `GetTeamLuaAI`, `GetAllyTeamInfo`, `AreTeamsAllied`, `ArePlayersAllied`. [VERIFIED_SOURCE]

### Остальные таблицы

- `VFS` unsynced (включая `Include`, `LoadFile`, `UseArchive`), zip reader/writer, `LuaArchive`, `LuaScream`, `gl`/`GL` (без удалённых `RemoveSomeOpenGLFunctions` функций), `Engine`, `Platform`, `Game`, `CMD`, `CMDTYPE`, `LOG`, `Encoding`, `math`-расширения, `table.new`. [VERIFIED_SOURCE]
- `Script` — только `AddBasicCalls` + `LuaScream`; строка `LuaInterCall::PushEntriesUnsynced` закомментирована, поэтому `Script.LuaUI`/`Script.LuaRules`/`Script.LuaGaia` недоступны (по исходникам; runtime probe `LuaIntro` не охватывал). [VERIFIED_SOURCE]

### Чего нет

- `UnitDefs`, `WeaponDefs`, `FeatureDefs`;
- `LuaSyncedCtrl`, полный `LuaSyncedRead` (только небольшой список выше; `Spring.GetUnitPosition` в рантайме `nil`);
- `RmlUi`, `LuaSocket`, `LuaInterCall`, `CallAsTeam`, `SendToUnsynced`, `SYNCED`;
- `require`, `package`, `loadlib` (но `dofile`/`loadfile` присутствуют как stdlib по исходникам; в штатном `LuaIntro/main.lua` Lua-хелпер `require` появляется после подключения `LuaHandler/Utilities/utils.lua`). [VERIFIED_SOURCE]

### Отличие `debug`

`LuaIntro` открывает стандартную `debug` (`OpenUnsynced`), но **не** подключает `LuaDebugExtra`: `debug.traceback` есть, `debug.emulateKeyPress` отсутствует (по исходникам). [VERIFIED_SOURCE]

### `Spring.Yield` и многопоточная загрузка

При `LoadingMT=1` загрузка игры идёт в отдельном потоке; `CLoadScreen::Init` запускает `CGameLoadThread`, а `CLoadScreen::Draw` рисует `LuaIntro` в главном потоке. В `LuaUnsyncedCtrl` есть `Spring.Yield()`: он освобождает `CLoadLock`/OpenGL-контекст и отдаёт управление, возвращая `true`, пока загрузка многопоточная/безопасная, или `false` при single-thread (тогда дальнейшие вызовы не нужны). [VERIFIED_SOURCE]

`Spring.Yield` доступен в LuaRules unsynced / LuaGaia unsynced / LuaUI (через `LuaUnsyncedCtrl`), но не в списке `LoadUnsyncedCtrlFunctions` LuaIntro/LuaMenu (в LuaIntro он не регистрируется вручную). Базовые `widgets.lua`/`gadgets.lua` в этой версии не вызывают `Spring.Yield` при загрузке (в отличие от старого behavior-совета в doc-комментарии). [VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Загрузочный экран не появился | Нет `LuaIntro/main.lua` или ошибка в нём. | Проверьте `infolog.txt` и путь `LuaIntro/main.lua`; помните, что `RAW_FIRST` даёт приоритет raw-файлам. |
| `Spring.GetUnitPosition` равен `nil` | В LuaIntro подключён только ограниченный synced read. | Используйте только функции из списков выше. |
| `Script.LuaUI` равен `nil` | `LuaInterCall` в LuaIntro закомментирован. | Планируйте передачу данных иначе (например, через файл/настройки или `LuaMenu`/`LuaUI`). |
| `debug.emulateKeyPress` отсутствует | `LuaDebugExtra` в LuaIntro не подключается. | Доступен только `debug.traceback` и стандартная `debug`. |
| Ошибка при рисовании в `DrawLoadScreen` | Используется функция `gl`, недоступная или вызванная вне контекста отрисовки. | Проверяйте наличие функции и рисуйте только в `DrawLoadScreen`/`DrawGenesis`. |
| `LoadProgress` не показывает процент | Движок передаёт только текст сообщения и флаг замены строки. | Оценивайте прогресс по `os.clock()` или используйте штатные аддоны. |
| `require` отсутствует сразу в `Initialize`/`main.lua` | Хелпер `require` появляется только после подключения `LuaHandler/Utilities/utils.lua`. | Используйте `VFS.Include` или подключайте штатный `utils.lua`. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **`CLuaIntro` (`rts/Lua/LuaIntro.cpp`).** `LUA_HANDLE_ORDER_INTRO = 3000`, `userMode=true`, unsynced, `SecondaryGLContext() == true`. Entry `LuaIntro/main.lua` читается `LoadFile` в режиме `SPRING_VFS_RAW_FIRST`. `LuaLibs::OpenUnsynced`, `AddBasicCalls`, `AddCommonModules`; `LoadUnsyncedCtrlFunctions` и `LoadUnsyncedReadFunctions` регистрируют вручную отобранные функции через `REGISTER_SCOPED_LUA_CFUNC`; ограниченный набор `LuaSyncedRead` (`AreHelperAIsEnabled` и др.) также регистрируется вручную. Подключаются `LuaVFS::PushUnsynced`, zip reader/writer, `LuaArchive`, `LuaScream`, `LuaOpenGL::PushEntries`, `Engine`, `Platform`, `Game`, `CMD`, `CMDTYPE`, `LOG`, `Encoding`, `math`-расширения, `table.new`. `LuaInterCall::PushEntriesUnsynced` закомментирован; `LuaDebugExtra` не вызывается; `RmlUi` и `LuaSocket` не подключаются.

    **`CLoadScreen` (`rts/Game/LoadScreen.cpp`).** `Init` создаёт `CGame`, при `LoadingMT=1` запускает `CGameLoadThread`, затем вызывает `CLuaIntro::LoadFreeHandler()` до или параллельно с `game->Load()`. `Update` передаёт сообщения `LoadProgress`; `Draw` вызывает `luaIntro->Update()`, `DrawGenesis()`, `DrawLoadScreen()`; `Kill` вызывает `Shutdown`/`FreeHandler`. `CLuaIntro::GamePreload()` переопределён пустым.

    **`Spring.Yield` (`LuaUnsyncedCtrl.cpp`).** Освобождает `CLoadLock`/OpenGL-контекст и возвращает `true`, пока загрузка многопоточная, иначе `false`. В `LuaIntro` не входит в список scoped-функций.

    **Базовый контент.** `cont/base/springcontent/LuaIntro/main.lua` задаёт `LUA_NAME`/`LUA_DIRNAME`/`LUA_VERSION`, `VFS.DEF_MODE = VFS.RAW_FIRST`, настраивает log-section, подключает `LuaHandler/Utilities/utils.lua` и `LuaHandler/handler.lua`; `LuaIntro/Addons/loadprogress.lua` оценивает прогресс по `os.clock()` и кэшу.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Назначение, загрузка и завершение: [LuaIntro.h:12-33](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.h#L12), [LoadScreen.cpp:138-147](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L138), [LuaIntro.cpp:53-113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L53), [LuaIntro.cpp:289-298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L289), [LoadScreen.cpp:123-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L123), [LuaHandle.h:19-27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L19), [LuaHandle.cpp:535-553](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535).
    - Call-in'ы: [LuaIntro.cpp:305-329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L305), [LoadScreen.cpp:318-323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L318), [LuaIntro.cpp:332-351](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L332), [LoadScreen.cpp:266-289](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L266), [LoadScreen.cpp:335-344](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L335), [LoadScreen.cpp:318-322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L318), [LuaHandle.cpp:326-330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L326), [LoadScreen.cpp:238-263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L238), [LoadScreen.cpp:157-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L157), [LuaIntro.cpp:354-357](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L354), [LuaIntro.cpp:110-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L110).
    - Базовый `main.lua`: [LuaIntro/main.lua:13-19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/main.lua#L13), [LuaIntro/main.lua:26-39](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/main.lua#L26), [LuaIntro/main.lua:46-54](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/main.lua#L46), [LuaIntro/main.lua:52-55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/main.lua#L52), [utils.lua:22-58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/utils.lua#L22), [LuaIntro/main.lua:56-56](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/main.lua#L56).
    - API: [LuaIntro.cpp:157-198](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L157), [LuaIntro.cpp:201-247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L201), [LuaIntro.cpp:250-285](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L250), [LuaIntro.cpp:76-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76), [LuaIntro.cpp:123-155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L123), [LuaIntro.cpp:86-87](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L86), [LuaIntro.cpp:76-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76), [LuaIntro.cpp:69-73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L69), [LuaLibs.cpp:23-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L23), [LuaLibs.cpp:38-43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L38), [LuaIntro.cpp:76-95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76).
    - `Spring.Yield`: [LuaUnsyncedCtrl.cpp:5605-5635](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5605), [LoadScreen.cpp:123-155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L123), [LuaIntro.cpp:157-198](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L157), [LuaUnsyncedCtrl.cpp:5605-5618](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5605).
    - Пример и штатный прогресс: [loadprogress.lua:18-40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/Addons/loadprogress.lua#L18), [Addons/main.lua:19-24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/Addons/main.lua#L19), [Addons/main.lua:26-32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/Addons/main.lua#L26).

## Связанные материалы

- [contexts-overview.md](contexts-overview.md) — карта контекстов и порядок загрузки.
- [luamenu.md](luamenu.md) — главное меню.
- [lua-cpp-interaction.md](lua-cpp-interaction.md) — как C++ вызывает Lua.
- [examples/README.md](examples/README.md) — примеры для других контекстов.

## Следующий шаг

Перейдите к [Lua Unit Scripts](unit-scripts.md), чтобы изучить анимации и оружие юнитов.
