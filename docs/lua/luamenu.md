# LuaMenu

`LuaMenu` — unsynced Lua-контекст для главного меню или лобби-экрана. Он может загружаться при запуске Recoil (если задан архив меню) и активироваться снова при возврате в меню или ошибках подключения. Это не `LuaUI` и не `LuaIntro`: у него собственный ограниченный API и своя точка входа `LuaMenu/main.lua`. [VERIFIED_SOURCE]

## Что это такое

**LuaMenu** — отдельное Lua-состояние на клиенте, работающее до начала матча и вне игровой симуляции. Оно рисует меню и обрабатывает ввод, но не имеет доступа к `UnitDefs`, `LuaSyncedCtrl` и `RmlUi`.

## Зачем это нужно

Если вы делаете собственный клиентский интерфейс меню (лобби, выбор карты, настройки) на Lua, `LuaMenu` даёт для этого минимальный набор функций: отрисовку через `gl`, работу с VFS, звуком, конфигом, окном и вводом. В отличие от `LuaUI`, он доступен до загрузки игры.

## Как это работает

### Создание и жизненный цикл

- `CLuaMenuController` создаётся в `SpringApp::Startup` с именем архива меню из `-menu`; если пусто/невалидно, берётся config `DefaultLuaMenu`. [VERIFIED_SOURCE]
- Если архив меню валиден, `Reset()` добавляет его с зависимостями в VFS, затем вызывается `CLuaMenu::LoadFreeHandler()`. [VERIFIED_SOURCE]
- При переходе в меню/ошибке `CLuaMenuController::Activate(msg)` вызывает `luaMenu->ActivateMenu(msg)`; при `CLoadScreen`/`PreGame` при событии загрузки игры — `luaMenu->ActivateGame()`. [VERIFIED_SOURCE]
- `CLuaMenuController::Update()` вызывает `eventHandler.CollectGarbage(false)`, обновление мыши/курсоров, `eventHandler.Update()`, `GetCurrentTooltip`; `Draw()` вызывает `luaMenu->AllowDraw()`, и если разрешено (или прошло 30 с), — `ClearScreen`, `eventHandler.DrawGenesis()`, `eventHandler.DrawScreen()`, `mouse->DrawCursor()`, `eventHandler.DrawScreenPost()`. [VERIFIED_SOURCE]

```mermaid
sequenceDiagram
    participant App as SpringApp/PreGame
    participant Ctl as CLuaMenuController
    participant Menu as LuaMenu (main.lua)
    Ctl->>Ctl: Reset(): VFS.AddArchiveWithDeps(menuArchive)
    Ctl->>Menu: CLuaMenu::LoadHandler() -> exec LuaMenu/main.lua -> Initialize()
    App->>Ctl: Activate(msg)
    Ctl->>Menu: ActivateMenu(msg)
    App->>Ctl: Update/Draw loop
    Ctl->>Menu: Update() (eventHandler.Update)
    Ctl->>Menu: AllowDraw()
    Ctl->>Menu: DrawGenesis/DrawScreen/DrawScreenPost
    App->>Ctl: ActivateGame() (when game loaded)
    Ctl->>Menu: ActivateGame()
```

### Точка входа и загрузка

| Параметр | Значение |
|---|---|
| Entry | `LuaMenu/main.lua` |
| `LoadFile` modes | `SPRING_VFS_MENU SPRING_VFS_MOD SPRING_VFS_BASE` = `e` + `M` + `b` (`eMb`) |
| Класс | `CLuaHandle("LuaMenu", LUA_HANDLE_ORDER_MENU=4000, userMode=true, synced=false)` |
| Socket | `LuaSocket` подключается при `LuaSocketEnabled` (default true) |
| Спец. call-in'ы | `Menu:ActivateMenu(msg)`, `Menu:ActivateGame()`, `Menu:AllowDraw()` |
| Логирование | `Spring.Echo`, `Spring.Log`, `LOG.*` |
| `loadstring` | стандартная функция Lua 5.1 (не заменяется `LoadStringData`; нет 3-го аргумента-окружения) |

[VERIFIED_SOURCE]

После выполнения чанка движок вызывает глобальную `Initialize`, если она определена (`LoadCode`). [VERIFIED_SOURCE]

### Специальные call-in'ы

- `ActivateMenu(msg: string)` — вызывается при активации меню без игры / с сообщением; если функции нет, ничего не происходит. [VERIFIED_SOURCE]
- `ActivateGame()` — вызывается при наличии загруженной игры; без функции — no-op. [VERIFIED_SOURCE]
- `AllowDraw()` — если функции нет или она вернула не boolean/`nil`, `luaL_optboolean(..., true)` возвращает `true`; если вернула `false`, `CLuaMenuController::Draw` рисует только раз в 30 секунд. [VERIFIED_SOURCE]

## Практическая реализация меню

Разместите файл `LuaMenu/main.lua` в архиве меню (передаётся через `-menu` или выбирается как `DefaultLuaMenu`). Минимальный пример:

```lua
-- LuaMenu/main.lua
local elapsed = 0
local lastMsg = ""

function Initialize()
  Spring.Echo("LuaMenu initialized")
end

function ActivateMenu(msg)
  lastMsg = msg or ""
  elapsed = 0
end

function ActivateGame()
  Spring.Echo("LuaMenu: game started")
end

function AllowDraw()
  return true -- рисовать каждый кадр; false ограничит частоту раз в 30 с
end

function Update(dt)
  elapsed = elapsed + (dt or 0)
end

function DrawScreen()
  local vsx, vsy = gl.GetViewSizes()
  gl.Color(0.05, 0.05, 0.08, 1)
  gl.Rect(0, 0, vsx, vsy)
  gl.Color(1, 1, 1, 1)
  gl.Text("Recoil LuaMenu", vsx * 0.5, vsy * 0.55, 24, "oc")
  if #lastMsg > 0 then
    gl.Text(lastMsg, vsx * 0.5, vsy * 0.45, 16, "oc")
  end
end

function Shutdown()
  Spring.Echo("LuaMenu shutdown")
end
```

Разбор:

- `gl.GetViewSizes`, `gl.Color`, `gl.Rect`, `gl.Text` входят в `gl`-таблицу LuaMenu (после `RemoveSomeOpenGLFunctions` они не удаляются). [VERIFIED_SOURCE]
- `Update(dt)` вызывается через `CLuaMenuController::Update` → `eventHandler.Update()` (если глобальная функция `Update` определена). [VERIFIED_SOURCE]
- `AllowDraw()` управляет частотой отрисовки: `false` ограничивает её одним кадром раз в 30 секунд.
- `ActivateMenu`/`ActivateGame` позволяют переключать состояние при переходе между меню и загрузкой игры.

> Пример проверен статически, но не запускался в реальном меню; для боевого меню используйте существующий RmlUi/GL-стек игры или собственный обработчик.

## Ограниченный API

`CLuaMenu` **не** использует `LuaSyncedCtrl`, `LuaSyncedRead` целиком, `LuaInterCall` или RmlUi. Набор собирается вручную:

### `Spring` (unsynced control, только scoped-функции)

`Echo`, `Log`, `LoadSoundDef`, `PlaySoundFile`, `StopSoundByFilename`, `PlaySoundStream`, `StopSoundStream`, `PauseSoundStream`, `SetSoundStreamVolume`, `SetSoundEffectParams`, `ExtractModArchiveFile`, `SetConfigInt`, `SetConfigFloat`, `SetConfigString`, `CreateDir`, `SetWMIcon`, `SetWMCaption`, `SetWindowGeometry`, `SetClipboard`, `AssignMouseCursor`, `ReplaceMouseCursor`, `SetMouseCursor`, `WarpMouse`, `SetLogSectionFilterLevel`, `Restart`, `Reload`, `Quit`, `Start`, `SDLSetTextInputRect`, `SDLStartTextInput`, `SDLStopTextInput`; плюс `SendLuaUIMsg(msg)` (локальная отправка в LuaUI: `luaUI->RecvLuaMsg(msg, 0)`). [VERIFIED_SOURCE]

### `Spring` (unsynced read)

`GetLuaMemUsage`, `GetViewGeometry`, `GetWindowGeometry`, `GetScreenGeometry`, `GetMiniMapDualScreen`, `GetDrawFrame`, `IsGUIHidden`, `GetTeamColor`, `GetTeamOrigColor`, `GetLocalPlayerID`, `GetLocalTeamID`, `GetLocalAllyTeamID`, `GetSpectatingState`, `GetTimer`, `DiffTimers`, `GetSoundStreamTime`, `GetSoundEffectParams`, `GetClipboard`, `GetMouseState`, `GetMouseCursor`, `GetKeyFromScanSymbol`, `GetKeyState`, `GetModKeyState`, `GetPressedKeys`, `GetPressedScans`, `GetInvertQueueKey`, `GetKeyCode`, `GetKeySymbol`, `GetScanSymbol`, `GetKeyBindings`, `GetActionHotKeys`, `GetLogSections`, `GetConfigParams`, `GetGameName`, `GetReplayFilePath`, `GetReplayRecordingFilePath`, `GetConfigInt`, `GetConfigFloat`, `GetConfigString`. [VERIFIED_SOURCE]

### Остальные таблицы

- `VFS` unsynced (`PushUnsynced`: `RAW`, `Include`, `LoadFile`, `FileExists`, `DirList`, `SubDirs`, `GetFileAbsolutePath`, `GetArchiveContainingFile`, `UseArchive`, `CompressFolder`) + zip reader/writer + `LuaArchive` + `LuaVFSDownload`; [VERIFIED_SOURCE]
- `gl`, `GL`; перед загрузкой `RemoveSomeOpenGLFunctions` убирает `gl.DrawMiniMap`, `SlaveMiniMap`, `ConfigMiniMap`, `Unit`, `UnitRaw`, `UnitShape`, `UnitMultMatrix`, `UnitPiece`, `UnitPieceMatrix`, `UnitPieceMultMatrix`, `Feature`, `FeatureShape`, `DrawListAtUnit`, `DrawFuncAtUnit`, `DrawGroundCircle`, `DrawGroundQuad`, `GetGlobalTexNames`, `GetGlobalTexCoords`, `GetShadowMapParams`. [VERIFIED_SOURCE]
- `Engine`, `Platform`, `Script` (только `AddBasicCalls` + `LuaScream::PushEntries`), `LOG`, `Encoding`, `math`-расширения, `table.new`. [VERIFIED_SOURCE]

### Чего нет

- `UnitDefs`, `WeaponDefs`, `FeatureDefs`;
- `RmlUi`;
- `Script.LuaUI`/`Script.LuaRules`/`Script.LuaGaia` (нет `LuaInterCall`);
- `LuaSyncedCtrl`, `LuaSyncedRead`, `CallAsTeam`, `SendToUnsynced`, `SYNCED`;
- `require`, `package`, `loadlib`; но `dofile`/`loadfile` присутствуют как функции базовой библиотеки (как и в LuaUI/LuaIntro; `LuaMenu` не вызывает их удаление). [VERIFIED_SOURCE]

### `Script` в LuaMenu

Доступны базовые функции из `AddBasicCalls` (`Script.Kill`, `UpdateCallIn`, `GetName`, `GetSynced`, `GetFullCtrl`, `GetFullRead`, `GetCtrlTeam`, `GetReadTeam`, `GetReadAllyTeam`, `GetSelectTeam`, `GetGlobal`, `GetRegistry`, `GetCallInList`, `DelayByFrames`, `IsEngineMinVersion`, `NO_ACCESS_TEAM`, `ALL_ACCESS_TEAM`) и `Script.CreateScream` из `LuaScream`. `Script.GetSynced()` вернёт `false`. [VERIFIED_SOURCE]

## Отличия от LuaUI/LuaIntro

| | LuaMenu | LuaUI | LuaIntro |
|---|---|---|---|
| Назначение | меню/лобби | игровой UI | загрузочный экран |
| Entry | `LuaMenu/main.lua` | `luaui.lua`/`LuaUI/main.lua` | `LuaIntro/main.lua` |
| `Spring` API | вручную отобранные scoped-функции | полный набор unsynced + synced read + UICommand | небольшой набор unsynced + ограниченный synced read |
| `UnitDefs`/`WeaponDefs`/`FeatureDefs` | нет | да | нет |
| RmlUi | нет | да | нет |
| `Script.LuaUI` | нет (есть `Spring.SendLuaUIMsg`) | да (`Script.LuaUI`) | нет |
| `LuaInterCall` | нет | только `LuaUI` | нет (закомментирован) |
| `LuaSocket` | да при `LuaSocketEnabled` | да при `LuaSocketEnabled` | нет |

[VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `LuaMenu` не загрузился | Невалидный архив меню или нет `LuaMenu/main.lua`. | Проверьте `-menu`/`DefaultLuaMenu` и наличие файла. |
| `UnitDefs` равен `nil` | В `LuaMenu` таблицы определений не подключаются. | Не используйте defs в меню. |
| `RmlUi` равен `nil` | RmlUi доступен только в `LuaUI`. | Для меню используйте `gl` или собственный стек. |
| `Script.LuaUI` равен `nil` | `LuaInterCall` в `LuaMenu` не подключается. | Используйте `Spring.SendLuaUIMsg(msg)`. |
| Меню не перерисовывается | `AllowDraw()` вернула `false`; отрисовка раз в 30 с. | Возвращайте `true`, если нужна отрисовка каждый кадр. |
| `loadstring(code, name, env)` игнорирует `env` | В `LuaMenu` стандартная Lua 5.1 `loadstring` без 3-го аргумента. | Используйте `loadstring(code, name)` и `setfenv(fn, env)` вручную. |
| `Spring.CallAsTeam`/`SendToUnsynced` отсутствуют | Это API split-контекстов, а не меню. | Используйте доступные функции `Spring` из списка выше. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **`CLuaMenuController` (`rts/Menu/LuaMenuController.cpp`).** Создаётся в `SpringApp::Startup` с именем архива из `-menu` или `DefaultLuaMenu`. `Reset()` добавляет архив с зависимостями в VFS и вызывает `CLuaMenu::LoadFreeHandler()`; `Activate(msg)` — `luaMenu->ActivateMenu(msg)`; `Update()` — сборка мусора, ввод/курсор, `eventHandler.Update()`, `GetCurrentTooltip`; `Draw()` — `AllowDraw()`, `ClearScreen`, `DrawGenesis`, `DrawScreen`, `DrawCursor`, `DrawScreenPost`.

    **`CLuaMenu` (`rts/Lua/LuaMenu.cpp`).** `LUA_HANDLE_ORDER_MENU = 4000`, `userMode=true`, unsynced. `LoadFile` в режиме `SPRING_VFS_MENU | SPRING_VFS_MOD | SPRING_VFS_BASE`. `LuaLibs::OpenUnsynced(L)`, при `luaSocketEnabled` — `InitLuaSocket(L)`, затем `AddBasicCalls`, `AddCommonModules`, вручную отобранные функции `LuaUnsyncedCtrl`/`LuaUnsyncedRead` через `REGISTER_SCOPED_LUA_CFUNC`, `LuaScream`, `LuaVFS::PushUnsynced`, zip reader/writer, `LuaArchive`, `LuaOpenGL::PushEntries`, `RemoveSomeOpenGLFunctions`, `LOG`, `LuaVFSDownload`; `loadstring` не заменяется. Специальные call-in'ы `ActivateMenu`/`ActivateGame`/`AllowDraw` вызываются через `RunCallIn`/`RunCallInTraceback`.

    **`LuaSocket`.** Подключается только при `LuaSocketEnabled`; сетевые ограничения реализованы в `CLuaSocketRestrictions` (`restrictions.cpp`).

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Назначение и жизненный цикл: [LuaMenu.cpp:47-114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L47), [LuaMenuController.cpp:23-36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L23), [widgets-and-gadgets.md:19-19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md#L19), [SpringApp.cpp:721](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L721), [LuaMenuController.cpp:18-36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L18), [LuaMenuController.cpp:34-64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L34), [LuaMenuController.cpp:66-80](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L66), [PreGame.cpp:140-161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L140), [LoadScreen.cpp:50-55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L50), [LuaMenuController.cpp:92-134](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L92).
    - Точка входа и call-in'ы: [LuaMenu.cpp:47-133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L47), [LuaMenu.cpp:329-407](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L329), [LuaHandle.h:19-27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L19), [LuaHandle.cpp:535-553](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535), [LuaMenu.cpp:329-347](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L329), [LuaMenu.cpp:350-367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L350), [LuaMenu.cpp:370-398](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L370), [LuaMenuController.cpp:115-133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L115).
    - API: [LuaMenu.cpp:169-223](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L169), [LuaMenu.cpp:401-408](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L401), [LuaMenu.cpp:225-278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L225), [LuaMenu.cpp:88-95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L88), [LuaVFS.cpp:226-246](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L226), [LuaMenu.cpp:101-166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L101), [LuaMenu.cpp:77-95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L77), [LuaHandle.cpp:4514-4557](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4514), [LuaMenu.cpp:70-95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L70), [LuaLibs.cpp:38-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L38), [LuaMenu.cpp:87-87](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L87), [LuaHandle.cpp:4514-4547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4514), [LuaScream.cpp:10-15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaScream.cpp#L10), [LuaMenu.cpp:70-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L70), [LuaUI.cpp:104-152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L104), [LuaIntro.cpp:69-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L69), [LuaMenu.cpp:169-278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L169).
    - Пример и gl: [LuaMenu.cpp:92-93](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L92), [LuaOpenGL.cpp:1318-1327](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1318), [LuaOpenGL.cpp:2988-3004](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2988), [LuaMenuController.cpp:92-107](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L92), [LuaHandle.cpp:686-707](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L686).
    - `LuaSocket`: [LuaMenu.cpp:58-73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L58), [restrictions.cpp:25-49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/luasocket/src/restrictions.cpp#L25).

## Связанные материалы

- [luaintro.md](luaintro.md) — загрузочный экран.
- [luaui.md](luaui.md) — игровой интерфейс.
- [contexts-overview.md](contexts-overview.md) — карта контекстов и порядок загрузки.
- [implementation.md](implementation.md) — библиотеки и dev mode.

## Следующий шаг

Перейдите к [LuaIntro: загрузочному экрану](luaintro.md).
