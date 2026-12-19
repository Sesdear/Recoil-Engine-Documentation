<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Call-ins (события движка в Lua)

**Call-in** — функция Lua, которую вызывает движок в ответ на событие (в отличие от **call-out** — функции движка, вызываемой из Lua). Call-in'ы определяются как глобальные функции в соответствующем Lua-контексте; если функция не определена, событие игнорируется.

Классы из doc-комментариев:

| Класс | Где реализован | Контексты |
|---|---|---|
| `Callins` | `CLuaHandle` (rts/Lua/LuaHandle.cpp) | LuaRules (synced), LuaRules (unsynced), LuaGaia (synced), LuaGaia (unsynced), LuaUI, LuaMenu, LuaIntro |
| `SyncedCallins` | `CSyncedLuaHandle` (rts/Lua/LuaHandleSynced.cpp) | LuaRules (synced), LuaGaia (synced) |
| `UnsyncedCallins` | `CUnsyncedLuaHandle` (rts/Lua/LuaHandleSynced.cpp) | LuaRules (unsynced), LuaGaia (unsynced) |
| `Menu` / `Intro` / `UI` | `CLuaMenu`, `CLuaIntro`, `CLuaUI` | menu / intro / ui |

> Примечание: принадлежность к классу `Callins` означает, что событие объявлено в базовом `CLuaHandle`; для synced-контекстов фактически срабатывают только синхронизированные события (движок регистрирует клиентов событий с учётом synced/unsynced). Подробности жизненного цикла и частоты вызовов см. в разделах [Lua → контексты](../../lua/contexts-overview.md), [Widgets](../../widgets/lifecycle.md) и [Gadgets](../../gadgets/lifecycle.md).

## Страницы справочника

| Страница | Записей |
|---|---:|
| [Callins (базовые события Lua handle) — ActiveCommandChanged … GameFramePost](callins-01.md) | 45 |
| [Callins (базовые события Lua handle) — GameID … TextEditing](callins-02.md) | 45 |
| [Callins (базовые события Lua handle) — TextInput … WorldTooltip](callins-03.md) | 45 |
| [SyncedCallins — синхронизированные call-in'ы](synced-callins.md) | 28 |
| [UnsyncedCallins — несинхронизированные call-in'ы](unsynced-callins.md) | 6 |
| [Menu / Intro / UI call-in'ы](menu-intro-ui.md) | 6 |
| [Unit Script call-in'ы](unit-script-callins.md) | 40 |

## Алфавитный указатель call-in'ов

| Call-in | Класс | Контексты | Страница |
|---|---|---|---|
| [`Callins:ActiveCommandChanged`](callins-01.md#fn-callins-activecommandchanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:AddConsoleLine`](callins-01.md#fn-callins-addconsoleline) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:AllowQuit`](callins-01.md#fn-callins-allowquit) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:CameraPositionChanged`](callins-01.md#fn-callins-camerapositionchanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:CameraRotationChanged`](callins-01.md#fn-callins-camerarotationchanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:CommandNotify`](callins-01.md#fn-callins-commandnotify) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DefaultCommand`](callins-01.md#fn-callins-defaultcommand) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DownloadFailed`](callins-01.md#fn-callins-downloadfailed) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DownloadFinished`](callins-01.md#fn-callins-downloadfinished) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DownloadProgress`](callins-01.md#fn-callins-downloadprogress) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DownloadQueued`](callins-01.md#fn-callins-downloadqueued) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DownloadStarted`](callins-01.md#fn-callins-downloadstarted) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawBuildSquare`](callins-01.md#fn-callins-drawbuildsquare) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawFeaturesPostDeferred`](callins-01.md#fn-callins-drawfeaturespostdeferred) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawGenesis`](callins-01.md#fn-callins-drawgenesis) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawGroundDeferred`](callins-01.md#fn-callins-drawgrounddeferred) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawGroundPostDeferred`](callins-01.md#fn-callins-drawgroundpostdeferred) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawGroundPostForward`](callins-01.md#fn-callins-drawgroundpostforward) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawGroundPreDeferred`](callins-01.md#fn-callins-drawgroundpredeferred) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawGroundPreForward`](callins-01.md#fn-callins-drawgroundpreforward) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawInMiniMap`](callins-01.md#fn-callins-drawinminimap) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawInMiniMapBackground`](callins-01.md#fn-callins-drawinminimapbackground) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawPreDecals`](callins-01.md#fn-callins-drawpredecals) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawSceneDisplay`](callins-01.md#fn-callins-drawscenedisplay) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawScreen`](callins-01.md#fn-callins-drawscreen) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawScreenEffects`](callins-01.md#fn-callins-drawscreeneffects) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawScreenPost`](callins-01.md#fn-callins-drawscreenpost) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawShadowFeaturesLua`](callins-01.md#fn-callins-drawshadowfeatureslua) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawShadowPassTransparent`](callins-01.md#fn-callins-drawshadowpasstransparent) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawShadowUnitsLua`](callins-01.md#fn-callins-drawshadowunitslua) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawUnitsPostDeferred`](callins-01.md#fn-callins-drawunitspostdeferred) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawWaterPost`](callins-01.md#fn-callins-drawwaterpost) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawWorld`](callins-01.md#fn-callins-drawworld) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawWorldPreParticles`](callins-01.md#fn-callins-drawworldpreparticles) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawWorldPreUnit`](callins-01.md#fn-callins-drawworldpreunit) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawWorldReflection`](callins-01.md#fn-callins-drawworldreflection) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawWorldRefraction`](callins-01.md#fn-callins-drawworldrefraction) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:DrawWorldShadow`](callins-01.md#fn-callins-drawworldshadow) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:Explosion`](callins-01.md#fn-callins-explosion) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:FeatureCreated`](callins-01.md#fn-callins-featurecreated) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:FeatureDamaged`](callins-01.md#fn-callins-featuredamaged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:FeatureDestroyed`](callins-01.md#fn-callins-featuredestroyed) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:FontsChanged`](callins-01.md#fn-callins-fontschanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:GameFrame`](callins-01.md#fn-callins-gameframe) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:GameFramePost`](callins-01.md#fn-callins-gameframepost) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-01.md](callins-01.md) |
| [`Callins:GameID`](callins-02.md#fn-callins-gameid) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:GameLoaded`](callins-02.md#fn-callins-gameloaded) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:GameOver`](callins-02.md#fn-callins-gameover) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:GamePaused`](callins-02.md#fn-callins-gamepaused) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:GamePreload`](callins-02.md#fn-callins-gamepreload) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:GameProgress`](callins-02.md#fn-callins-gameprogress) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:GameSetup`](callins-02.md#fn-callins-gamesetup) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:GameStart`](callins-02.md#fn-callins-gamestart) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:GetTooltip`](callins-02.md#fn-callins-gettooltip) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:GotChatMsg`](callins-02.md#fn-callins-gotchatmsg) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:GroupChanged`](callins-02.md#fn-callins-groupchanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:Initialize`](callins-02.md#fn-callins-initialize) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:IsAbove`](callins-02.md#fn-callins-isabove) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:KeyBindingsChanged`](callins-02.md#fn-callins-keybindingschanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:KeyMapChanged`](callins-02.md#fn-callins-keymapchanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:KeyPress`](callins-02.md#fn-callins-keypress) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:KeyRelease`](callins-02.md#fn-callins-keyrelease) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:Load`](callins-02.md#fn-callins-load) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:LoadCode`](callins-02.md#fn-callins-loadcode) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:MapDrawCmd`](callins-02.md#fn-callins-mapdrawcmd) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:MapDrawCmd`](callins-02.md#fn-callins-mapdrawcmd-2) (2) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:MapDrawCmd`](callins-02.md#fn-callins-mapdrawcmd-3) (3) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:MiniMapGeometryChanged`](callins-02.md#fn-callins-minimapgeometrychanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:MiniMapRotationChanged`](callins-02.md#fn-callins-minimaprotationchanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:MiniMapStateChanged`](callins-02.md#fn-callins-minimapstatechanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:MouseMove`](callins-02.md#fn-callins-mousemove) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:MousePress`](callins-02.md#fn-callins-mousepress) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:MouseRelease`](callins-02.md#fn-callins-mouserelease) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:MouseWheel`](callins-02.md#fn-callins-mousewheel) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:NanoParticleUpdate`](callins-02.md#fn-callins-nanoparticleupdate) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:PlayerAdded`](callins-02.md#fn-callins-playeradded) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:PlayerChanged`](callins-02.md#fn-callins-playerchanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:PlayerRemoved`](callins-02.md#fn-callins-playerremoved) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:ProjectileCreated`](callins-02.md#fn-callins-projectilecreated) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:ProjectileDestroyed`](callins-02.md#fn-callins-projectiledestroyed) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:RecvLuaMsg`](callins-02.md#fn-callins-recvluamsg) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:RecvSkirmishAIMessage`](callins-02.md#fn-callins-recvskirmishaimessage) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:RenderUnitDestroyed`](callins-02.md#fn-callins-renderunitdestroyed) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:Save`](callins-02.md#fn-callins-save) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:Shutdown`](callins-02.md#fn-callins-shutdown) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:StockpileChanged`](callins-02.md#fn-callins-stockpilechanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:SunChanged`](callins-02.md#fn-callins-sunchanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:TeamChanged`](callins-02.md#fn-callins-teamchanged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:TeamDied`](callins-02.md#fn-callins-teamdied) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:TextEditing`](callins-02.md#fn-callins-textediting) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-02.md](callins-02.md) |
| [`Callins:TextInput`](callins-03.md#fn-callins-textinput) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitArrivedAtGoal`](callins-03.md#fn-callins-unitarrivedatgoal) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitCloaked`](callins-03.md#fn-callins-unitcloaked) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitCmdDone`](callins-03.md#fn-callins-unitcmddone) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitCommand`](callins-03.md#fn-callins-unitcommand) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitConstructionDecayed`](callins-03.md#fn-callins-unitconstructiondecayed) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitCreated`](callins-03.md#fn-callins-unitcreated) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitDamaged`](callins-03.md#fn-callins-unitdamaged) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitDecloaked`](callins-03.md#fn-callins-unitdecloaked) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitDestroyed`](callins-03.md#fn-callins-unitdestroyed) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitEnteredAir`](callins-03.md#fn-callins-unitenteredair) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitEnteredLos`](callins-03.md#fn-callins-unitenteredlos) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitEnteredRadar`](callins-03.md#fn-callins-unitenteredradar) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitEnteredUnderwater`](callins-03.md#fn-callins-unitenteredunderwater) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitEnteredWater`](callins-03.md#fn-callins-unitenteredwater) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitExperience`](callins-03.md#fn-callins-unitexperience) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitFeatureCollision`](callins-03.md#fn-callins-unitfeaturecollision) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitFinished`](callins-03.md#fn-callins-unitfinished) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitFromFactory`](callins-03.md#fn-callins-unitfromfactory) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitGiven`](callins-03.md#fn-callins-unitgiven) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitHarvestStorageFull`](callins-03.md#fn-callins-unitharveststoragefull) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitIdle`](callins-03.md#fn-callins-unitidle) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitLeftAir`](callins-03.md#fn-callins-unitleftair) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitLeftLos`](callins-03.md#fn-callins-unitleftlos) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitLeftRadar`](callins-03.md#fn-callins-unitleftradar) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitLeftUnderwater`](callins-03.md#fn-callins-unitleftunderwater) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitLeftWater`](callins-03.md#fn-callins-unitleftwater) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitLoaded`](callins-03.md#fn-callins-unitloaded) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitMoveFailed`](callins-03.md#fn-callins-unitmovefailed) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitReverseBuilt`](callins-03.md#fn-callins-unitreversebuilt) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitSeismicPing`](callins-03.md#fn-callins-unitseismicping) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitSelfDestructCancelled`](callins-03.md#fn-callins-unitselfdestructcancelled) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitSelfDestructStarted`](callins-03.md#fn-callins-unitselfdestructstarted) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitStunned`](callins-03.md#fn-callins-unitstunned) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitTaken`](callins-03.md#fn-callins-unittaken) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitUnitCollision`](callins-03.md#fn-callins-unitunitcollision) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnitUnloaded`](callins-03.md#fn-callins-unitunloaded) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UnsyncedHeightMapUpdate`](callins-03.md#fn-callins-unsyncedheightmapupdate) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:Update`](callins-03.md#fn-callins-update) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:UpdateTimeOffset`](callins-03.md#fn-callins-updatetimeoffset) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:ViewResize`](callins-03.md#fn-callins-viewresize) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:WorldTooltip`](callins-03.md#fn-callins-worldtooltip) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:WorldTooltip`](callins-03.md#fn-callins-worldtooltip-2) (2) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:WorldTooltip`](callins-03.md#fn-callins-worldtooltip-3) (3) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Callins:WorldTooltip`](callins-03.md#fn-callins-worldtooltip-4) (4) | Callins | G:S, G:U, Intro, Menu, R:S, R:U, UI | [callins-03.md](callins-03.md) |
| [`Intro:DrawLoadScreen`](menu-intro-ui.md#fn-intro-drawloadscreen) | Intro | Intro | [menu-intro-ui.md](menu-intro-ui.md) |
| [`Intro:LoadProgress`](menu-intro-ui.md#fn-intro-loadprogress) | Intro | Intro | [menu-intro-ui.md](menu-intro-ui.md) |
| [`Menu:ActivateGame`](menu-intro-ui.md#fn-menu-activategame) | Menu | Menu | [menu-intro-ui.md](menu-intro-ui.md) |
| [`Menu:ActivateMenu`](menu-intro-ui.md#fn-menu-activatemenu) | Menu | Menu | [menu-intro-ui.md](menu-intro-ui.md) |
| [`Menu:AllowDraw`](menu-intro-ui.md#fn-menu-allowdraw) | Menu | Menu | [menu-intro-ui.md](menu-intro-ui.md) |
| [`SyncedCallins:AllowBuilderHoldFire`](synced-callins.md#fn-syncedcallins-allowbuilderholdfire) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowCommand`](synced-callins.md#fn-syncedcallins-allowcommand) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowDirectUnitControl`](synced-callins.md#fn-syncedcallins-allowdirectunitcontrol) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowFeatureBuildStep`](synced-callins.md#fn-syncedcallins-allowfeaturebuildstep) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowFeatureCreation`](synced-callins.md#fn-syncedcallins-allowfeaturecreation) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowResourceLevel`](synced-callins.md#fn-syncedcallins-allowresourcelevel) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowResourceTransfer`](synced-callins.md#fn-syncedcallins-allowresourcetransfer) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowStartPosition`](synced-callins.md#fn-syncedcallins-allowstartposition) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowUnitBuildStep`](synced-callins.md#fn-syncedcallins-allowunitbuildstep) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowUnitCaptureStep`](synced-callins.md#fn-syncedcallins-allowunitcapturestep) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowUnitCloak`](synced-callins.md#fn-syncedcallins-allowunitcloak) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowUnitCreation`](synced-callins.md#fn-syncedcallins-allowunitcreation) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowUnitDecloak`](synced-callins.md#fn-syncedcallins-allowunitdecloak) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowUnitKamikaze`](synced-callins.md#fn-syncedcallins-allowunitkamikaze) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowUnitTransfer`](synced-callins.md#fn-syncedcallins-allowunittransfer) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowUnitTransport`](synced-callins.md#fn-syncedcallins-allowunittransport) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowUnitTransportLoad`](synced-callins.md#fn-syncedcallins-allowunittransportload) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowUnitTransportUnload`](synced-callins.md#fn-syncedcallins-allowunittransportunload) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowWeaponInterceptTarget`](synced-callins.md#fn-syncedcallins-allowweaponintercepttarget) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowWeaponTarget`](synced-callins.md#fn-syncedcallins-allowweapontarget) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:AllowWeaponTargetCheck`](synced-callins.md#fn-syncedcallins-allowweapontargetcheck) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:CommandFallback`](synced-callins.md#fn-syncedcallins-commandfallback) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:FeaturePreDamaged`](synced-callins.md#fn-syncedcallins-featurepredamaged) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:MoveCtrlNotify`](synced-callins.md#fn-syncedcallins-movectrlnotify) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:ResourceExcess`](synced-callins.md#fn-syncedcallins-resourceexcess) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:ShieldPreDamaged`](synced-callins.md#fn-syncedcallins-shieldpredamaged) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:TerraformComplete`](synced-callins.md#fn-syncedcallins-terraformcomplete) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`SyncedCallins:UnitPreDamaged`](synced-callins.md#fn-syncedcallins-unitpredamaged) | SyncedCallins | G:S, R:S | [synced-callins.md](synced-callins.md) |
| [`UI:ConfigureLayout`](menu-intro-ui.md#fn-ui-configurelayout) | UI | UI | [menu-intro-ui.md](menu-intro-ui.md) |
| [`UnsyncedCallins:DrawFeature`](unsynced-callins.md#fn-unsyncedcallins-drawfeature) | UnsyncedCallins | G:U, R:U | [unsynced-callins.md](unsynced-callins.md) |
| [`UnsyncedCallins:DrawMaterial`](unsynced-callins.md#fn-unsyncedcallins-drawmaterial) | UnsyncedCallins | G:U, R:U | [unsynced-callins.md](unsynced-callins.md) |
| [`UnsyncedCallins:DrawProjectile`](unsynced-callins.md#fn-unsyncedcallins-drawprojectile) | UnsyncedCallins | G:U, R:U | [unsynced-callins.md](unsynced-callins.md) |
| [`UnsyncedCallins:DrawShield`](unsynced-callins.md#fn-unsyncedcallins-drawshield) | UnsyncedCallins | G:U, R:U | [unsynced-callins.md](unsynced-callins.md) |
| [`UnsyncedCallins:DrawUnit`](unsynced-callins.md#fn-unsyncedcallins-drawunit) | UnsyncedCallins | G:U, R:U | [unsynced-callins.md](unsynced-callins.md) |
| [`UnsyncedCallins:RecvFromSynced`](unsynced-callins.md#fn-unsyncedcallins-recvfromsynced) | UnsyncedCallins | G:U, R:U | [unsynced-callins.md](unsynced-callins.md) |

## Unit Script call-in'ы

Отдельный список из 40 имён: [unit-script-callins.md](unit-script-callins.md).

## Связанные материалы

- [Курс Lua и контексты выполнения](../../lua/index.md)
- [Gadgets → жизненный цикл](../../gadgets/lifecycle.md)
- [Widgets → жизненный цикл](../../widgets/lifecycle.md)
- [Анимации: call-in'ы Unit Scripts](../../animations/events-callins.md)
