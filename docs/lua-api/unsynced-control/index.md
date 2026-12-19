<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Unsynced Control API

Функции управления клиентской частью: звук, ввод, UI, конфигурация.

Это справочная страница. Если вы только начинаете, сначала прочитайте [Lua и контексты выполнения](../../lua/index.md), затем откройте практические руководства по [Gadgets](../../gadgets/index.md) или [Widgets](../../widgets/index.md).

**Найдено записей:** 170 (уникальных имён: 165).

Контексты в таблице сокращены: `R:S` — LuaRules synced, `R:U` — LuaRules unsynced, `G:S` — LuaGaia synced, `G:U` — LuaGaia unsynced, `UI` — LuaUI, `Menu` — LuaMenu, `Intro` — LuaIntro. Полные условия и регистрации указаны в карточках функций; технические ссылки на C++ спрятаны в закрытый блок «Технические подробности и источники».

## Страницы

| Страница | Диапазон | Функций |
|---|---|---:|
| [Unsynced Control API — AddMapLight — SendLuaGaiaMsg](spring-01.md) | SendLuaGaiaMsg | 57 |
| [Unsynced Control API — SendLuaMenuMsg — SetGroundDecalTexture](spring-02.md) | SetGroundDecalTexture | 57 |
| [Unsynced Control API — SetGroundDecalTextureParams — Yield](spring-03.md) | Yield | 56 |

## Алфавитный указатель

| Функция | Контексты | Страница |
|---|---|---|
| [`Spring.AddMapLight`](spring-01.md#fn-spring-addmaplight) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.AddModelLight`](spring-01.md#fn-spring-addmodellight) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.AddUnitIcon`](spring-01.md#fn-spring-adduniticon) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.AddWorldIcon`](spring-01.md#fn-spring-addworldicon) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.AddWorldText`](spring-01.md#fn-spring-addworldtext) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.AddWorldUnit`](spring-01.md#fn-spring-addworldunit) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.AssignMouseCursor`](spring-01.md#fn-spring-assignmousecursor) | G:S, G:U, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.ClearWatchDogTimer`](spring-01.md#fn-spring-clearwatchdogtimer) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.CreateDir`](spring-01.md#fn-spring-createdir) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.CreateGroundDecal`](spring-01.md#fn-spring-creategrounddecal) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.DeselectUnit`](spring-01.md#fn-spring-deselectunit) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.DeselectUnitArray`](spring-01.md#fn-spring-deselectunitarray) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.DeselectUnitMap`](spring-01.md#fn-spring-deselectunitmap) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.DestroyGroundDecal`](spring-01.md#fn-spring-destroygrounddecal) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.DrawUnitCommands`](spring-01.md#fn-spring-drawunitcommands) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.DrawUnitCommands`](spring-01.md#fn-spring-drawunitcommands-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.DrawUnitCommands`](spring-01.md#fn-spring-drawunitcommands-3) (перегрузка 3) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.Echo`](spring-01.md#fn-spring-echo) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.ExtractModArchiveFile`](spring-01.md#fn-spring-extractmodarchivefile) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.ForceLayoutUpdate`](spring-01.md#fn-spring-forcelayoutupdate) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.ForceTesselationUpdate`](spring-01.md#fn-spring-forcetesselationupdate) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.FreeUnitIcon`](spring-01.md#fn-spring-freeuniticon) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GarbageCollectCtrl`](spring-01.md#fn-spring-garbagecollectctrl) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GiveOrder`](spring-01.md#fn-spring-giveorder) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.LoadCmdColorsConfig`](spring-01.md#fn-spring-loadcmdcolorsconfig) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.LoadCtrlPanelConfig`](spring-01.md#fn-spring-loadctrlpanelconfig) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.LoadModelTextures`](spring-01.md#fn-spring-loadmodeltextures) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.LoadSoundDef`](spring-01.md#fn-spring-loadsounddef) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.Log`](spring-01.md#fn-spring-log) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.MarkerAddLine`](spring-01.md#fn-spring-markeraddline) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.MarkerAddPoint`](spring-01.md#fn-spring-markeraddpoint) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.MarkerErasePosition`](spring-01.md#fn-spring-markereraseposition) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.PauseDollyCamera`](spring-01.md#fn-spring-pausedollycamera) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.PauseSoundStream`](spring-01.md#fn-spring-pausesoundstream) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.Ping`](spring-01.md#fn-spring-ping) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.PlaySoundFile`](spring-01.md#fn-spring-playsoundfile) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.PlaySoundStream`](spring-01.md#fn-spring-playsoundstream) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.PreloadFeatureDefModel`](spring-01.md#fn-spring-preloadfeaturedefmodel) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.PreloadSoundItem`](spring-01.md#fn-spring-preloadsounditem) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.PreloadUnitDefModel`](spring-01.md#fn-spring-preloadunitdefmodel) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.Quit`](spring-01.md#fn-spring-quit) | G:S, G:U, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.Reload`](spring-01.md#fn-spring-reload) | G:S, G:U, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.ReplaceMouseCursor`](spring-01.md#fn-spring-replacemousecursor) | G:S, G:U, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.RequestStartPosition`](spring-01.md#fn-spring-requeststartposition) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.Restart`](spring-01.md#fn-spring-restart) | G:S, G:U, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.ResumeDollyCamera`](spring-01.md#fn-spring-resumedollycamera) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.RunDollyCamera`](spring-01.md#fn-spring-rundollycamera) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.SDLSetTextInputRect`](spring-01.md#fn-spring-sdlsettextinputrect) | G:S, G:U, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.SDLStartTextInput`](spring-01.md#fn-spring-sdlstarttextinput) | G:S, G:U, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.SDLStopTextInput`](spring-01.md#fn-spring-sdlstoptextinput) | G:S, G:U, Menu, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.SelectUnit`](spring-01.md#fn-spring-selectunit) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.SelectUnitArray`](spring-01.md#fn-spring-selectunitarray) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.SelectUnitMap`](spring-01.md#fn-spring-selectunitmap) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.SendAllyChat`](spring-01.md#fn-spring-sendallychat) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.SendCommands`](spring-01.md#fn-spring-sendcommands) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.SendCommands`](spring-01.md#fn-spring-sendcommands-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.SendLuaGaiaMsg`](spring-01.md#fn-spring-sendluagaiamsg) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.SendLuaMenuMsg`](spring-02.md#fn-spring-sendluamenumsg) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SendLuaRulesMsg`](spring-02.md#fn-spring-sendluarulesmsg) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SendLuaUIMsg`](spring-02.md#fn-spring-sendluauimsg) | G:S, G:U, Menu, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SendMessage`](spring-02.md#fn-spring-sendmessage) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SendMessageToAllyTeam`](spring-02.md#fn-spring-sendmessagetoallyteam) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SendMessageToPlayer`](spring-02.md#fn-spring-sendmessagetoplayer) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SendMessageToSpectators`](spring-02.md#fn-spring-sendmessagetospectators) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SendMessageToTeam`](spring-02.md#fn-spring-sendmessagetoteam) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SendPrivateChat`](spring-02.md#fn-spring-sendprivatechat) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SendPublicChat`](spring-02.md#fn-spring-sendpublicchat) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SendSkirmishAIMessage`](spring-02.md#fn-spring-sendskirmishaimessage) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SendSpectatorChat`](spring-02.md#fn-spring-sendspectatorchat) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetActiveCommand`](spring-02.md#fn-spring-setactivecommand) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetActiveCommand`](spring-02.md#fn-spring-setactivecommand-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetAtmosphere`](spring-02.md#fn-spring-setatmosphere) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetAutoShowMetal`](spring-02.md#fn-spring-setautoshowmetal) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetBoxSelectionByEngine`](spring-02.md#fn-spring-setboxselectionbyengine) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetBuildFacing`](spring-02.md#fn-spring-setbuildfacing) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetBuildSpacing`](spring-02.md#fn-spring-setbuildspacing) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetCameraOffset`](spring-02.md#fn-spring-setcameraoffset) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetCameraState`](spring-02.md#fn-spring-setcamerastate) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetCameraTarget`](spring-02.md#fn-spring-setcameratarget) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetClipboard`](spring-02.md#fn-spring-setclipboard) | G:S, G:U, Menu, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetConfigFloat`](spring-02.md#fn-spring-setconfigfloat) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetConfigInt`](spring-02.md#fn-spring-setconfigint) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetConfigString`](spring-02.md#fn-spring-setconfigstring) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetCustomCommandDrawData`](spring-02.md#fn-spring-setcustomcommanddrawdata) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetCustomPaletteColor`](spring-02.md#fn-spring-setcustompalettecolor) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDollyCameraCurve`](spring-02.md#fn-spring-setdollycameracurve) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDollyCameraLookCurve`](spring-02.md#fn-spring-setdollycameralookcurve) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDollyCameraLookPosition`](spring-02.md#fn-spring-setdollycameralookposition) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDollyCameraLookUnit`](spring-02.md#fn-spring-setdollycameralookunit) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDollyCameraMode`](spring-02.md#fn-spring-setdollycameramode) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDollyCameraPosition`](spring-02.md#fn-spring-setdollycameraposition) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDollyCameraRelativeMode`](spring-02.md#fn-spring-setdollycamerarelativemode) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDrawGround`](spring-02.md#fn-spring-setdrawground) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDrawGroundDeferred`](spring-02.md#fn-spring-setdrawgrounddeferred) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDrawModelsDeferred`](spring-02.md#fn-spring-setdrawmodelsdeferred) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDrawSelectionInfo`](spring-02.md#fn-spring-setdrawselectioninfo) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDrawSky`](spring-02.md#fn-spring-setdrawsky) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetDrawWater`](spring-02.md#fn-spring-setdrawwater) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetEngineBuildSquareRendering`](spring-02.md#fn-spring-setenginebuildsquarerendering) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetFeatureAlwaysUpdateMatrix`](spring-02.md#fn-spring-setfeaturealwaysupdatematrix) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetFeatureEngineDrawMask`](spring-02.md#fn-spring-setfeatureenginedrawmask) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetFeatureFade`](spring-02.md#fn-spring-setfeaturefade) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetFeatureNoDraw`](spring-02.md#fn-spring-setfeaturenodraw) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetFeaturePaletteIndex`](spring-02.md#fn-spring-setfeaturepaletteindex) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetFeatureSelectionVolumeData`](spring-02.md#fn-spring-setfeatureselectionvolumedata) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetGroundDecalAlpha`](spring-02.md#fn-spring-setgrounddecalalpha) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetGroundDecalCreationFrame`](spring-02.md#fn-spring-setgrounddecalcreationframe) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetGroundDecalGlowParams`](spring-02.md#fn-spring-setgrounddecalglowparams) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetGroundDecalMisc`](spring-02.md#fn-spring-setgrounddecalmisc) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetGroundDecalNormal`](spring-02.md#fn-spring-setgrounddecalnormal) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetGroundDecalPosAndDims`](spring-02.md#fn-spring-setgrounddecalposanddims) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetGroundDecalQuadPosAndHeight`](spring-02.md#fn-spring-setgrounddecalquadposandheight) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetGroundDecalRotation`](spring-02.md#fn-spring-setgrounddecalrotation) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetGroundDecalTexture`](spring-02.md#fn-spring-setgrounddecaltexture) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.SetGroundDecalTextureParams`](spring-03.md#fn-spring-setgrounddecaltextureparams) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetGroundDecalTint`](spring-03.md#fn-spring-setgrounddecaltint) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetGroundDecalUserData`](spring-03.md#fn-spring-setgrounddecaluserdata) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetLastMessagePosition`](spring-03.md#fn-spring-setlastmessageposition) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetLogSectionFilterLevel`](spring-03.md#fn-spring-setlogsectionfilterlevel) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetLosViewColors`](spring-03.md#fn-spring-setlosviewcolors) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetMapLightTrackingState`](spring-03.md#fn-spring-setmaplighttrackingstate) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetMapRenderingParams`](spring-03.md#fn-spring-setmaprenderingparams) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetMapShader`](spring-03.md#fn-spring-setmapshader) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetMapShadingTexture`](spring-03.md#fn-spring-setmapshadingtexture) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetMapSquareTexture`](spring-03.md#fn-spring-setmapsquaretexture) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetMiniMapRotation`](spring-03.md#fn-spring-setminimaprotation) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetModelLightTrackingState`](spring-03.md#fn-spring-setmodellighttrackingstate) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetMouseCursor`](spring-03.md#fn-spring-setmousecursor) | G:S, G:U, Menu, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetNanoProjectileParams`](spring-03.md#fn-spring-setnanoprojectileparams) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetShareLevel`](spring-03.md#fn-spring-setsharelevel) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetShockFrontFactors`](spring-03.md#fn-spring-setshockfrontfactors) | UI | [spring-03.md](spring-03.md) |
| [`Spring.SetSkyBoxTexture`](spring-03.md#fn-spring-setskyboxtexture) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetSoundEffectParams`](spring-03.md#fn-spring-setsoundeffectparams) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetSoundStreamVolume`](spring-03.md#fn-spring-setsoundstreamvolume) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetSunDirection`](spring-03.md#fn-spring-setsundirection) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetSunLighting`](spring-03.md#fn-spring-setsunlighting) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetTeamColor`](spring-03.md#fn-spring-setteamcolor) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitAlwaysUpdateMatrix`](spring-03.md#fn-spring-setunitalwaysupdatematrix) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitDefIcon`](spring-03.md#fn-spring-setunitdeficon) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitDefImage`](spring-03.md#fn-spring-setunitdefimage) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitEngineDrawMask`](spring-03.md#fn-spring-setunitenginedrawmask) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitGroup`](spring-03.md#fn-spring-setunitgroup) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitIcon`](spring-03.md#fn-spring-setuniticon) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitIconDraw`](spring-03.md#fn-spring-setuniticondraw) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitLeaveTracks`](spring-03.md#fn-spring-setunitleavetracks) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitNoDraw`](spring-03.md#fn-spring-setunitnodraw) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitNoGroup`](spring-03.md#fn-spring-setunitnogroup) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitNoMinimap`](spring-03.md#fn-spring-setunitnominimap) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitNoSelect`](spring-03.md#fn-spring-setunitnoselect) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitPaletteIndex`](spring-03.md#fn-spring-setunitpaletteindex) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetUnitSelectionVolumeData`](spring-03.md#fn-spring-setunitselectionvolumedata) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetVideoCapturingMode`](spring-03.md#fn-spring-setvideocapturingmode) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetVideoCapturingTimeOffset`](spring-03.md#fn-spring-setvideocapturingtimeoffset) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetWaterParams`](spring-03.md#fn-spring-setwaterparams) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetWindowGeometry`](spring-03.md#fn-spring-setwindowgeometry) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetWindowMaximized`](spring-03.md#fn-spring-setwindowmaximized) | G:S, G:U, Intro, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetWindowMinimized`](spring-03.md#fn-spring-setwindowminimized) | G:S, G:U, Intro, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetWMCaption`](spring-03.md#fn-spring-setwmcaption) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.SetWMIcon`](spring-03.md#fn-spring-setwmicon) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.ShareResources`](spring-03.md#fn-spring-shareresources) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.ShareResources`](spring-03.md#fn-spring-shareresources-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.Start`](spring-03.md#fn-spring-start) | G:S, G:U, Menu, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.StopSoundByFilename`](spring-03.md#fn-spring-stopsoundbyfilename) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.StopSoundStream`](spring-03.md#fn-spring-stopsoundstream) | G:S, G:U, Intro, Menu, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.UnbindAll`](spring-03.md#fn-spring-unbindall) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.UnitIconSetDraw`](spring-03.md#fn-spring-uniticonsetdraw) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.UpdateMapLight`](spring-03.md#fn-spring-updatemaplight) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.UpdateModelLight`](spring-03.md#fn-spring-updatemodellight) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.WarpMouse`](spring-03.md#fn-spring-warpmouse) | G:S, G:U, Menu, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.Yield`](spring-03.md#fn-spring-yield) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
