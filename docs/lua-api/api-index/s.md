<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Указатель API: S

[← Назад к указателю](index.md)

| Функция | Тип | Контексты | Описание |
|---|---|---|---|
| [`Script.CreateScream`](../namespaces/script.md#fn-script-createscream) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Script.DelayByFrames`](../namespaces/script.md#fn-script-delaybyframes) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetCallInList`](../namespaces/script.md#fn-script-getcallinlist) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetCtrlTeam`](../namespaces/script.md#fn-script-getctrlteam) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetFullCtrl`](../namespaces/script.md#fn-script-getfullctrl) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetFullRead`](../namespaces/script.md#fn-script-getfullread) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetGlobal`](../namespaces/script.md#fn-script-getglobal) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetName`](../namespaces/script.md#fn-script-getname) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetReadAllyTeam`](../namespaces/script.md#fn-script-getreadallyteam) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetReadTeam`](../namespaces/script.md#fn-script-getreadteam) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetRegistry`](../namespaces/script.md#fn-script-getregistry) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetSelectTeam`](../namespaces/script.md#fn-script-getselectteam) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetSynced`](../namespaces/script.md#fn-script-getsynced) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.GetWatchAllowTarget`](../namespaces/script.md#fn-script-getwatchallowtarget) | callable | G:S, R:S | Query whether weapon targeting callins are registered for a weaponDefID. |
| [`Script.GetWatchExplosion`](../namespaces/script.md#fn-script-getwatchexplosion) | callable | G:S, R:S, UI | Query whether explosion callins are registered for a weaponDefID. |
| [`Script.GetWatchFeature`](../namespaces/script.md#fn-script-getwatchfeature) | callable | G:S, R:S | Query whether any callins are registered for a featureDefID. |
| [`Script.GetWatchProjectile`](../namespaces/script.md#fn-script-getwatchprojectile) | callable | G:S, R:S | Query whether projectile callins are registered for a weaponDefID. |
| [`Script.GetWatchUnit`](../namespaces/script.md#fn-script-getwatchunit) | callable | G:S, R:S | Query whether any callins are registered for a unitDefID. |
| [`Script.GetWatchWeapon`](../namespaces/script.md#fn-script-getwatchweapon) | callable | G:S, R:S | Query whether any callins are registered for a weaponDefID. |
| [`Script.IsEngineMinVersion`](../namespaces/script.md#fn-script-isengineminversion) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.Kill`](../namespaces/script.md#fn-script-kill) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Script.PermitHelperAIs`](../namespaces/script.md#fn-script-permithelperais) | callable | R:S |  |
| [`Script.SetWatchAllowTarget`](../namespaces/script.md#fn-script-setwatchallowtarget) | callable | G:S, R:S | Register or deregister weaponDefID for weapon targeting callins. |
| [`Script.SetWatchExplosion`](../namespaces/script.md#fn-script-setwatchexplosion) | callable | G:S, R:S, UI | Register or deregister weaponDefID for explosion callins. |
| [`Script.SetWatchFeature`](../namespaces/script.md#fn-script-setwatchfeature) | callable | G:S, R:S | Register or deregister featureDefID for expensive callins. |
| [`Script.SetWatchProjectile`](../namespaces/script.md#fn-script-setwatchprojectile) | callable | G:S, R:S | Register or deregister weaponDefID for expensive projectile callins. |
| [`Script.SetWatchUnit`](../namespaces/script.md#fn-script-setwatchunit) | callable | G:S, R:S | Register or deregister unitDefID for expensive callins. |
| [`Script.SetWatchWeapon`](../namespaces/script.md#fn-script-setwatchweapon) | callable | G:S, R:S | Register or deregister weaponDefID for all expensive callins. |
| [`Script.UpdateCallIn`](../namespaces/script.md#fn-script-updatecallin) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`SendToUnsynced`](../call-outs/globals.md#fn-sendtounsynced) | callable | G:S, R:S | Invoke `UnsyncedCallins:RecvFromSynced` callin with the given arguments. |
| [`Spring.AddFeatureDamage`](../synced-control/spring-01.md#fn-spring-addfeaturedamage) | callable | G:S, R:S | Apply damage to feature |
| [`Spring.AddGrass`](../synced-control/spring-01.md#fn-spring-addgrass) | callable | G:S, R:S |  |
| [`Spring.AddHeightMap`](../synced-control/spring-01.md#fn-spring-addheightmap) | callable | G:S, R:S | Can only be called in `Spring.SetHeightMapFunc` |
| [`Spring.AddMapLight`](../unsynced-control/spring-01.md#fn-spring-addmaplight) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.AddModelLight`](../unsynced-control/spring-01.md#fn-spring-addmodellight) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.AddObjectDecal`](../synced-control/spring-01.md#fn-spring-addobjectdecal) | callable | G:S, R:S |  |
| [`Spring.AddOriginalHeightMap`](../synced-control/spring-01.md#fn-spring-addoriginalheightmap) | callable | G:S, R:S |  |
| [`Spring.AddSmoothMesh`](../synced-control/spring-01.md#fn-spring-addsmoothmesh) | callable | G:S, R:S | Can only be called in `Spring.SetSmoothMeshFunc`. |
| [`Spring.AddTeamResource`](../synced-control/spring-01.md#fn-spring-addteamresource) | callable | G:S, R:S | Adds metal or energy resources to the specified team. |
| [`Spring.AddTeamResourceExcessStats`](../synced-control/spring-01.md#fn-spring-addteamresourceexcessstats) | callable | G:S, R:S | Records resource excess for a team without moving resources. |
| [`Spring.AddUnitDamage`](../synced-control/spring-01.md#fn-spring-addunitdamage) | callable | G:S, R:S |  |
| [`Spring.AddUnitExperience`](../synced-control/spring-01.md#fn-spring-addunitexperience) | callable | G:S, R:S |  |
| [`Spring.AddUnitIcon`](../unsynced-control/spring-01.md#fn-spring-adduniticon) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.AddUnitImpulse`](../synced-control/spring-01.md#fn-spring-addunitimpulse) | callable | G:S, R:S |  |
| [`Spring.AddUnitResource`](../synced-control/spring-01.md#fn-spring-addunitresource) | callable | G:S, R:S |  |
| [`Spring.AddUnitSeismicPing`](../synced-control/spring-01.md#fn-spring-addunitseismicping) | callable | G:S, R:S |  |
| [`Spring.AddWorldIcon`](../unsynced-control/spring-01.md#fn-spring-addworldicon) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.AddWorldText`](../unsynced-control/spring-01.md#fn-spring-addworldtext) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.AddWorldUnit`](../unsynced-control/spring-01.md#fn-spring-addworldunit) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.AdjustHeightMap`](../synced-control/spring-01.md#fn-spring-adjustheightmap) | callable | G:S, R:S | Add height to a point in the world. |
| [`Spring.AdjustHeightMap` (2)](../synced-control/spring-01.md#fn-spring-adjustheightmap-2) | callable | G:S, R:S | Add height to a rectangle in the world. |
| [`Spring.AdjustOriginalHeightMap`](../synced-control/spring-01.md#fn-spring-adjustoriginalheightmap) | callable | G:S, R:S | Add height to a point in the original map height cache. |
| [`Spring.AdjustOriginalHeightMap` (2)](../synced-control/spring-01.md#fn-spring-adjustoriginalheightmap-2) | callable | G:S, R:S | Add height to a rectangle area in the original map height cache. |
| [`Spring.AdjustSmoothMesh`](../synced-control/spring-01.md#fn-spring-adjustsmoothmesh) | callable | G:S, R:S |  |
| [`Spring.AdjustSmoothMesh` (2)](../synced-control/spring-01.md#fn-spring-adjustsmoothmesh-2) | callable | G:S, R:S |  |
| [`Spring.AreHelperAIsEnabled`](../synced-read/spring-01.md#fn-spring-arehelperaisenabled) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.ArePlayersAllied`](../synced-read/spring-01.md#fn-spring-areplayersallied) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.AreTeamsAllied`](../synced-read/spring-01.md#fn-spring-areteamsallied) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.AssignMouseCursor`](../unsynced-control/spring-01.md#fn-spring-assignmousecursor) | callable | G:S, G:U, Menu, R:S, R:U, UI | Changes/creates the cursor of a single CursorCmd. |
| [`Spring.AssignPlayerToTeam`](../synced-control/spring-01.md#fn-spring-assignplayertoteam) | callable | G:S, R:S | Assigns a player to a team. |
| [`Spring.BuggerOff`](../synced-control/spring-01.md#fn-spring-buggeroff) | callable | G:S, R:S |  |
| [`Spring.CallCOBScript`](../synced-control/spring-01.md#fn-spring-callcobscript) | callable | G:S, R:S |  |
| [`Spring.ClearFeaturesPreviousDrawFlag`](../unsynced-read/spring-01.md#fn-spring-clearfeaturespreviousdrawflag) | callable | G:U, R:U, UI |  |
| [`Spring.ClearUnitGoal`](../synced-control/spring-01.md#fn-spring-clearunitgoal) | callable | G:S, R:S |  |
| [`Spring.ClearUnitsPreviousDrawFlag`](../unsynced-read/spring-01.md#fn-spring-clearunitspreviousdrawflag) | callable | G:U, R:U, UI |  |
| [`Spring.ClearWatchDogTimer`](../unsynced-control/spring-01.md#fn-spring-clearwatchdogtimer) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.ClosestBuildPos`](../synced-read/spring-01.md#fn-spring-closestbuildpos) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.CreateDir`](../unsynced-control/spring-01.md#fn-spring-createdir) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Spring.CreateFeature`](../synced-control/spring-01.md#fn-spring-createfeature) | callable | G:S, R:S |  |
| [`Spring.CreateFeatureWreck`](../synced-control/spring-01.md#fn-spring-createfeaturewreck) | callable | G:S, R:S | Create a wreck from a feature |
| [`Spring.CreateGroundDecal`](../unsynced-control/spring-01.md#fn-spring-creategrounddecal) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.CreateUnit`](../synced-control/spring-01.md#fn-spring-createunit) | callable | G:S, R:S |  |
| [`Spring.CreateUnitWreck`](../synced-control/spring-01.md#fn-spring-createunitwreck) | callable | G:S, R:S | Create a wreck from a unit |
| [`Spring.DeleteProjectile`](../synced-control/spring-01.md#fn-spring-deleteprojectile) | callable | G:S, R:S | Silently removes projectiles (no explosion). |
| [`Spring.DeselectUnit`](../unsynced-control/spring-01.md#fn-spring-deselectunit) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.DeselectUnitArray`](../unsynced-control/spring-01.md#fn-spring-deselectunitarray) | callable | G:S, G:U, R:S, R:U, UI | Deselects multiple units. |
| [`Spring.DeselectUnitMap`](../unsynced-control/spring-01.md#fn-spring-deselectunitmap) | callable | G:S, G:U, R:S, R:U, UI | Deselects multiple units. |
| [`Spring.DestroyFeature`](../synced-control/spring-01.md#fn-spring-destroyfeature) | callable | G:S, R:S |  |
| [`Spring.DestroyGroundDecal`](../unsynced-control/spring-01.md#fn-spring-destroygrounddecal) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.DestroyUnit`](../synced-control/spring-01.md#fn-spring-destroyunit) | callable | G:S, R:S |  |
| [`Spring.DiffTimers`](../unsynced-read/spring-01.md#fn-spring-difftimers) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.DrawUnitCommands`](../unsynced-control/spring-01.md#fn-spring-drawunitcommands) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.DrawUnitCommands` (2)](../unsynced-control/spring-01.md#fn-spring-drawunitcommands-2) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.DrawUnitCommands` (3)](../unsynced-control/spring-01.md#fn-spring-drawunitcommands-3) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.Echo`](../unsynced-control/spring-01.md#fn-spring-echo) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Prints values in the spring chat console. Useful for debugging. |
| [`Spring.EditUnitCmdDesc`](../synced-control/spring-01.md#fn-spring-editunitcmddesc) | callable | G:S, R:S |  |
| [`Spring.ExtractModArchiveFile`](../unsynced-control/spring-01.md#fn-spring-extractmodarchivefile) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Spring.FeatureRendering.ClearDeferredMaterialUniform`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-cleardeferredmaterialuniform) | callable | R:U |  |
| [`Spring.FeatureRendering.ClearForwardMaterialUniform`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-clearforwardmaterialuniform) | callable | R:U |  |
| [`Spring.FeatureRendering.Debug`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-debug) | callable | R:U | Print debug info about the object's material data. |
| [`Spring.FeatureRendering.GetLODCount`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-getlodcount) | callable | R:U | Get the number of LOD levels and the current LOD. |
| [`Spring.FeatureRendering.GetMaterial`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-getmaterial) | callable | R:U | Get a material reference for a LOD level. |
| [`Spring.FeatureRendering.SetDeferredMaterialUniform`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setdeferredmaterialuniform) | callable | R:U |  |
| [`Spring.FeatureRendering.SetFeatureLuaDraw`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setfeatureluadraw) | callable | R:U | Enable or disable custom Lua drawing for a feature. |
| [`Spring.FeatureRendering.SetForwardMaterialUniform`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setforwardmaterialuniform) | callable | R:U |  |
| [`Spring.FeatureRendering.SetLODCount`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setlodcount) | callable | R:U | Set the number of LOD levels. |
| [`Spring.FeatureRendering.SetLODDistance`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setloddistance) | callable | R:U | Set the LOD transition distance for a given level (scaled for 45-degree FOV). |
| [`Spring.FeatureRendering.SetLODLength`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setlodlength) | callable | R:U | Set the LOD transition length for a given level. |
| [`Spring.FeatureRendering.SetMaterial`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setmaterial) | callable | R:U | Set a material for a LOD level. |
| [`Spring.FeatureRendering.SetMaterialDisplayLists`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setmaterialdisplaylists) | callable | R:U | Set display lists for a material. |
| [`Spring.FeatureRendering.SetMaterialLastLOD`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setmateriallastlod) | callable | R:U | Set the last LOD level that uses a given material. |
| [`Spring.FeatureRendering.SetPieceList`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setpiecelist) | callable | R:U | Set a display list for a piece at a given LOD and material. |
| [`Spring.FeatureRendering.SetProjectileLuaDraw`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setprojectileluadraw) | callable | R:U | Enable or disable custom Lua drawing for a projectile. |
| [`Spring.FeatureRendering.SetUnitLuaDraw`](../namespaces/spring-featurerendering.md#fn-spring-featurerendering-setunitluadraw) | callable | R:U | Enable or disable custom Lua drawing for a unit. |
| [`Spring.FindUnitCmdDesc`](../synced-read/spring-01.md#fn-spring-findunitcmddesc) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.FixedAllies`](../synced-read/spring-01.md#fn-spring-fixedallies) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.ForceLayoutUpdate`](../unsynced-control/spring-01.md#fn-spring-forcelayoutupdate) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.ForceTesselationUpdate`](../unsynced-control/spring-01.md#fn-spring-forcetesselationupdate) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.ForceUnitCollisionUpdate`](../synced-control/spring-01.md#fn-spring-forceunitcollisionupdate) | callable | G:S, R:S | Prevent collision checks from working on outdated data |
| [`Spring.FreePathNodeCostsArray`](../synced-read/spring-01.md#fn-spring-freepathnodecostsarray) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.FreeUnitIcon`](../unsynced-control/spring-01.md#fn-spring-freeuniticon) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GameOver`](../synced-control/spring-01.md#fn-spring-gameover) | callable | G:S, R:S | Declare game over. |
| [`Spring.GarbageCollectCtrl`](../unsynced-control/spring-01.md#fn-spring-garbagecollectctrl) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetActionHotKeys`](../unsynced-read/spring-01.md#fn-spring-getactionhotkeys) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetActiveCmdDesc`](../unsynced-read/spring-01.md#fn-spring-getactivecmddesc) | callable | G:U, R:U, UI |  |
| [`Spring.GetActiveCmdDescs`](../unsynced-read/spring-01.md#fn-spring-getactivecmddescs) | callable | G:U, R:U, UI |  |
| [`Spring.GetActiveCommand`](../unsynced-read/spring-01.md#fn-spring-getactivecommand) | callable | G:U, R:U, UI |  |
| [`Spring.GetActivePage`](../unsynced-read/spring-01.md#fn-spring-getactivepage) | callable | G:U, R:U, UI |  |
| [`Spring.GetAIInfo`](../synced-read/spring-01.md#fn-spring-getaiinfo) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetAllFeatures`](../synced-read/spring-01.md#fn-spring-getallfeatures) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetAllGroundDecals`](../unsynced-read/spring-01.md#fn-spring-getallgrounddecals) | callable | G:U, R:U, UI |  |
| [`Spring.GetAllIconDataArray`](../unsynced-read/spring-01.md#fn-spring-getallicondataarray) | callable | G:U, R:U, UI | Get icon data |
| [`Spring.GetAllProjectiles`](../synced-read/spring-01.md#fn-spring-getallprojectiles) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetAllUnits`](../synced-read/spring-01.md#fn-spring-getallunits) | callable | G:S, G:U, R:S, R:U, UI | Get a list of all unitIDs |
| [`Spring.GetAllyTeamInfo`](../synced-read/spring-01.md#fn-spring-getallyteaminfo) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetAllyTeamList`](../synced-read/spring-01.md#fn-spring-getallyteamlist) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetAllyTeamStartBox`](../synced-read/spring-01.md#fn-spring-getallyteamstartbox) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetBoxSelectionByEngine`](../unsynced-read/spring-01.md#fn-spring-getboxselectionbyengine) | callable | G:U, R:U, UI | Get if selection box is handled by engine. |
| [`Spring.GetBuildFacing`](../unsynced-read/spring-01.md#fn-spring-getbuildfacing) | callable | G:U, R:U, UI |  |
| [`Spring.GetBuildSpacing`](../unsynced-read/spring-01.md#fn-spring-getbuildspacing) | callable | G:U, R:U, UI |  |
| [`Spring.GetCameraDirection`](../unsynced-read/spring-01.md#fn-spring-getcameradirection) | callable | G:U, R:U, UI |  |
| [`Spring.GetCameraFOV`](../unsynced-read/spring-01.md#fn-spring-getcamerafov) | callable | G:U, R:U, UI |  |
| [`Spring.GetCameraNames`](../unsynced-read/spring-01.md#fn-spring-getcameranames) | callable | G:U, R:U, UI | Get available cameras. |
| [`Spring.GetCameraPosition`](../unsynced-read/spring-01.md#fn-spring-getcameraposition) | callable | G:U, R:U, UI |  |
| [`Spring.GetCameraRotation`](../unsynced-read/spring-01.md#fn-spring-getcamerarotation) | callable | G:U, R:U, UI | Get camera rotation in radians. |
| [`Spring.GetCameraState`](../unsynced-read/spring-01.md#fn-spring-getcamerastate) | callable | G:U, R:U, UI |  |
| [`Spring.GetCameraState` (2)](../unsynced-read/spring-01.md#fn-spring-getcamerastate-2) | callable | G:U, R:U, UI |  |
| [`Spring.GetCameraVectors`](../unsynced-read/spring-01.md#fn-spring-getcameravectors) | callable | G:U, R:U, UI |  |
| [`Spring.GetCEGID`](../synced-read/spring-01.md#fn-spring-getcegid) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetClipboard`](../unsynced-read/spring-01.md#fn-spring-getclipboard) | callable | G:U, Menu, R:U, UI |  |
| [`Spring.GetClosestEnemyUnit`](../synced-read/spring-01.md#fn-spring-getclosestenemyunit) | callable | G:S, G:U, R:S, R:U, UI | Returns the enemy unit closest to a position. |
| [`Spring.GetClosestValidPosition`](../synced-read/spring-01.md#fn-spring-getclosestvalidposition) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetCmdDescIndex`](../unsynced-read/spring-01.md#fn-spring-getcmddescindex) | callable | G:U, R:U, UI |  |
| [`Spring.GetCOBScriptID`](../synced-control/spring-01.md#fn-spring-getcobscriptid) | callable | G:S, R:S |  |
| [`Spring.GetCommandQueue`](../synced-read/spring-01.md#fn-spring-getcommandqueue) | callable | G:S, G:U, R:S, R:U, UI | Get the commands for a unit. |
| [`Spring.GetCommandQueue` (2)](../synced-read/spring-01.md#fn-spring-getcommandqueue-2) | callable | G:S, G:U, R:S, R:U, UI | Get the count of commands for a unit. |
| [`Spring.GetConfigFloat`](../unsynced-read/spring-01.md#fn-spring-getconfigfloat) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetConfigInt`](../unsynced-read/spring-01.md#fn-spring-getconfigint) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetConfigParams`](../unsynced-read/spring-01.md#fn-spring-getconfigparams) | callable | G:U, Menu, R:U, UI |  |
| [`Spring.GetConfigString`](../unsynced-read/spring-01.md#fn-spring-getconfigstring) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetConsoleBuffer`](../unsynced-read/spring-01.md#fn-spring-getconsolebuffer) | callable | G:U, R:U, UI |  |
| [`Spring.GetCurrentTooltip`](../unsynced-read/spring-01.md#fn-spring-getcurrenttooltip) | callable | G:U, R:U, UI |  |
| [`Spring.GetCustomPaletteColor`](../unsynced-read/spring-01.md#fn-spring-getcustompalettecolor) | callable | G:U, R:U, UI |  |
| [`Spring.GetDefaultCommand`](../unsynced-read/spring-01.md#fn-spring-getdefaultcommand) | callable | G:U, R:U, UI |  |
| [`Spring.GetDisplayTiming`](../unsynced-read/spring-01.md#fn-spring-getdisplaytiming) | callable | G:U, R:U, UI | Get what the presented frame time is computed from |
| [`Spring.GetDrawFrame`](../unsynced-read/spring-01.md#fn-spring-getdrawframe) | callable | G:U, Menu, R:U, UI |  |
| [`Spring.GetDrawSeconds`](../unsynced-read/spring-01.md#fn-spring-getdrawseconds) | callable | G:U, R:U, UI |  |
| [`Spring.GetDrawSelectionInfo`](../unsynced-read/spring-01.md#fn-spring-getdrawselectioninfo) | callable | G:U, R:U, UI |  |
| [`Spring.GetDualViewGeometry`](../unsynced-read/spring-01.md#fn-spring-getdualviewgeometry) | callable | G:U, R:U, UI | Get dual view geometry (minimap when enabled) |
| [`Spring.GetFacingFromHeading`](../synced-read/spring-01.md#fn-spring-getfacingfromheading) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFactoryBuggerOff`](../synced-read/spring-01.md#fn-spring-getfactorybuggeroff) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFactoryCommandCount`](../synced-read/spring-01.md#fn-spring-getfactorycommandcount) | callable | G:S, G:U, R:S, R:U, UI | Get the number of commands in a factory queue. |
| [`Spring.GetFactoryCommands`](../synced-read/spring-01.md#fn-spring-getfactorycommands) | callable | G:S, G:U, R:S, R:U, UI | Get the number or list of commands for a factory |
| [`Spring.GetFactoryCommands` (2)](../synced-read/spring-01.md#fn-spring-getfactorycommands-2) | callable | G:S, G:U, R:S, R:U, UI | Get the count of commands for a factory. |
| [`Spring.GetFactoryCounts`](../synced-read/spring-01.md#fn-spring-getfactorycounts) | callable | G:S, G:U, R:S, R:U, UI | Gets the build queue of a factory |
| [`Spring.GetFeatureAllyTeam`](../synced-read/spring-01.md#fn-spring-getfeatureallyteam) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureAlwaysUpdateMatrix`](../unsynced-read/spring-01.md#fn-spring-getfeaturealwaysupdatematrix) | callable | G:U, R:U, UI |  |
| [`Spring.GetFeatureBlocking`](../synced-read/spring-01.md#fn-spring-getfeatureblocking) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureCollisionVolumeData`](../synced-read/spring-01.md#fn-spring-getfeaturecollisionvolumedata) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureDefID`](../synced-read/spring-01.md#fn-spring-getfeaturedefid) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureDirection`](../synced-read/spring-01.md#fn-spring-getfeaturedirection) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureDrawFlag`](../unsynced-read/spring-01.md#fn-spring-getfeaturedrawflag) | callable | G:U, R:U, UI |  |
| [`Spring.GetFeatureEngineDrawMask`](../unsynced-read/spring-01.md#fn-spring-getfeatureenginedrawmask) | callable | G:U, R:U, UI |  |
| [`Spring.GetFeatureFireTime`](../synced-read/spring-01.md#fn-spring-getfeaturefiretime) | callable | G:S, G:U, R:S, R:U, UI | Get the feature current fire timer. |
| [`Spring.GetFeatureHeading`](../synced-read/spring-01.md#fn-spring-getfeatureheading) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureHealth`](../synced-read/spring-01.md#fn-spring-getfeaturehealth) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureHeight`](../synced-read/spring-01.md#fn-spring-getfeatureheight) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureLastAttackedPiece`](../synced-read/spring-01.md#fn-spring-getfeaturelastattackedpiece) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureLuaDraw`](../unsynced-read/spring-01.md#fn-spring-getfeatureluadraw) | callable | G:U, R:U, UI |  |
| [`Spring.GetFeatureMass`](../synced-read/spring-01.md#fn-spring-getfeaturemass) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureNoDraw`](../unsynced-read/spring-01.md#fn-spring-getfeaturenodraw) | callable | G:U, R:U, UI |  |
| [`Spring.GetFeatureNoSelect`](../synced-read/spring-01.md#fn-spring-getfeaturenoselect) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturePaletteIndex`](../unsynced-read/spring-01.md#fn-spring-getfeaturepaletteindex) | callable | G:U, R:U, UI | Returns the custom palette index for a feature, or nil if using team color. |
| [`Spring.GetFeaturePieceCollisionVolumeData`](../synced-read/spring-01.md#fn-spring-getfeaturepiececollisionvolumedata) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturePieceDirection`](../synced-read/spring-01.md#fn-spring-getfeaturepiecedirection) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturePieceInfo`](../synced-read/spring-01.md#fn-spring-getfeaturepieceinfo) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturePieceList`](../synced-read/spring-01.md#fn-spring-getfeaturepiecelist) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturePieceMap`](../synced-read/spring-01.md#fn-spring-getfeaturepiecemap) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturePieceMatrix`](../synced-read/spring-01.md#fn-spring-getfeaturepiecematrix) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturePiecePosDir`](../synced-read/spring-01.md#fn-spring-getfeaturepieceposdir) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturePiecePosition`](../synced-read/spring-01.md#fn-spring-getfeaturepieceposition) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturePosition`](../synced-read/spring-01.md#fn-spring-getfeatureposition) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureRadius`](../synced-read/spring-01.md#fn-spring-getfeatureradius) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureReclaimable`](../synced-read/spring-01.md#fn-spring-getfeaturereclaimable) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureResources`](../synced-read/spring-01.md#fn-spring-getfeatureresources) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureResurrect`](../synced-read/spring-01.md#fn-spring-getfeatureresurrect) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureRootPiece`](../synced-read/spring-01.md#fn-spring-getfeaturerootpiece) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureRotation`](../synced-read/spring-01.md#fn-spring-getfeaturerotation) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureRulesParam`](../synced-read/spring-01.md#fn-spring-getfeaturerulesparam) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureRulesParams`](../synced-read/spring-01.md#fn-spring-getfeaturerulesparams) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureSelectionVolumeData`](../unsynced-read/spring-01.md#fn-spring-getfeatureselectionvolumedata) | callable | G:U, R:U, UI |  |
| [`Spring.GetFeatureSeparation`](../synced-read/spring-01.md#fn-spring-getfeatureseparation) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturesInCylinder`](../synced-read/spring-01.md#fn-spring-getfeaturesincylinder) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturesInRectangle`](../synced-read/spring-01.md#fn-spring-getfeaturesinrectangle) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeaturesInScreenRectangle`](../unsynced-read/spring-01.md#fn-spring-getfeaturesinscreenrectangle) | callable | G:U, R:U, UI | Get features inside a rectangle area on the map |
| [`Spring.GetFeaturesInSphere`](../synced-read/spring-01.md#fn-spring-getfeaturesinsphere) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureSmokeTime`](../synced-read/spring-01.md#fn-spring-getfeaturesmoketime) | callable | G:S, G:U, R:S, R:U, UI | Get the feature current smoke timer. |
| [`Spring.GetFeatureTeam`](../synced-read/spring-01.md#fn-spring-getfeatureteam) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFeatureTransformMatrix`](../unsynced-read/spring-01.md#fn-spring-getfeaturetransformmatrix) | callable | G:U, R:U, UI |  |
| [`Spring.GetFeatureTransformMatrix` (2)](../unsynced-read/spring-01.md#fn-spring-getfeaturetransformmatrix-2) | callable | G:U, R:U, UI |  |
| [`Spring.GetFeatureVelocity`](../synced-read/spring-01.md#fn-spring-getfeaturevelocity) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetFPS`](../unsynced-read/spring-01.md#fn-spring-getfps) | callable | G:U, R:U, UI |  |
| [`Spring.GetFrameTimeOffset`](../unsynced-read/spring-01.md#fn-spring-getframetimeoffset) | callable | G:U, R:U, UI |  |
| [`Spring.GetFrameTimer`](../unsynced-read/spring-01.md#fn-spring-getframetimer) | callable | G:U, R:U, UI | Get a timer for the start of the frame |
| [`Spring.GetFullBuildQueue`](../synced-read/spring-01.md#fn-spring-getfullbuildqueue) | callable | G:S, G:U, R:S, R:U, UI | Returns the build queue |
| [`Spring.GetGaiaTeamID`](../synced-read/spring-01.md#fn-spring-getgaiateamid) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetGameFrame`](../synced-read/spring-01.md#fn-spring-getgameframe) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetGameName`](../unsynced-read/spring-01.md#fn-spring-getgamename) | callable | G:U, Menu, R:U, UI |  |
| [`Spring.GetGameRulesParam`](../synced-read/spring-01.md#fn-spring-getgamerulesparam) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetGameRulesParams`](../synced-read/spring-01.md#fn-spring-getgamerulesparams) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetGameSeconds`](../synced-read/spring-01.md#fn-spring-getgameseconds) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetGameSecondsInterpolated`](../unsynced-read/spring-01.md#fn-spring-getgamesecondsinterpolated) | callable | G:U, R:U, UI | Gets game time for drawing purposes |
| [`Spring.GetGameSpeed`](../unsynced-read/spring-01.md#fn-spring-getgamespeed) | callable | G:U, R:U, UI |  |
| [`Spring.GetGameState`](../unsynced-read/spring-01.md#fn-spring-getgamestate) | callable | G:U, R:U, UI |  |
| [`Spring.GetGatherMode`](../unsynced-read/spring-01.md#fn-spring-getgathermode) | callable | G:U, R:U, UI |  |
| [`Spring.GetGlobalLos`](../synced-read/spring-01.md#fn-spring-getgloballos) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetGrass`](../synced-read/spring-01.md#fn-spring-getgrass) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetGroundBlocked`](../synced-read/spring-01.md#fn-spring-getgroundblocked) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetGroundDecalAlpha`](../unsynced-read/spring-01.md#fn-spring-getgrounddecalalpha) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalCreationFrame`](../unsynced-read/spring-01.md#fn-spring-getgrounddecalcreationframe) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalGlowParams`](../unsynced-read/spring-01.md#fn-spring-getgrounddecalglowparams) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalMiddlePos`](../unsynced-read/spring-01.md#fn-spring-getgrounddecalmiddlepos) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalMisc`](../unsynced-read/spring-01.md#fn-spring-getgrounddecalmisc) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalNormal`](../unsynced-read/spring-01.md#fn-spring-getgrounddecalnormal) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalOwner`](../unsynced-read/spring-01.md#fn-spring-getgrounddecalowner) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalQuadPos`](../unsynced-read/spring-01.md#fn-spring-getgrounddecalquadpos) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalRotation`](../unsynced-read/spring-01.md#fn-spring-getgrounddecalrotation) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalSizeAndHeight`](../unsynced-read/spring-01.md#fn-spring-getgrounddecalsizeandheight) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalTexture`](../unsynced-read/spring-01.md#fn-spring-getgrounddecaltexture) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalTextureParams`](../unsynced-read/spring-02.md#fn-spring-getgrounddecaltextureparams) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalTextures`](../unsynced-read/spring-02.md#fn-spring-getgrounddecaltextures) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalTint`](../unsynced-read/spring-02.md#fn-spring-getgrounddecaltint) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalType`](../unsynced-read/spring-02.md#fn-spring-getgrounddecaltype) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundDecalUserData`](../unsynced-read/spring-02.md#fn-spring-getgrounddecaluserdata) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroundExtremes`](../synced-read/spring-01.md#fn-spring-getgroundextremes) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetGroundHeight`](../synced-read/spring-01.md#fn-spring-getgroundheight) | callable | G:S, G:U, R:S, R:U, UI | Get ground height |
| [`Spring.GetGroundInfo`](../synced-read/spring-02.md#fn-spring-getgroundinfo) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetGroundNormal`](../synced-read/spring-02.md#fn-spring-getgroundnormal) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetGroundOrigHeight`](../synced-read/spring-02.md#fn-spring-getgroundorigheight) | callable | G:S, G:U, R:S, R:U, UI | Get ground height as it was at game start |
| [`Spring.GetGroupList`](../unsynced-read/spring-02.md#fn-spring-getgrouplist) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroupUnits`](../unsynced-read/spring-02.md#fn-spring-getgroupunits) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroupUnitsCount`](../unsynced-read/spring-02.md#fn-spring-getgroupunitscount) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroupUnitsCounts`](../unsynced-read/spring-02.md#fn-spring-getgroupunitscounts) | callable | G:U, R:U, UI |  |
| [`Spring.GetGroupUnitsSorted`](../unsynced-read/spring-02.md#fn-spring-getgroupunitssorted) | callable | G:U, R:U, UI |  |
| [`Spring.GetHeadingFromFacing`](../synced-read/spring-02.md#fn-spring-getheadingfromfacing) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetHeadingFromVector`](../synced-read/spring-02.md#fn-spring-getheadingfromvector) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetIconData`](../unsynced-read/spring-02.md#fn-spring-geticondata) | callable | G:U, R:U, UI | Get icon data |
| [`Spring.GetInvertQueueKey`](../unsynced-read/spring-02.md#fn-spring-getinvertqueuekey) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetKeyBindings`](../unsynced-read/spring-02.md#fn-spring-getkeybindings) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetKeyCode`](../unsynced-read/spring-02.md#fn-spring-getkeycode) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetKeyFromScanSymbol`](../unsynced-read/spring-02.md#fn-spring-getkeyfromscansymbol) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetKeyState`](../unsynced-read/spring-02.md#fn-spring-getkeystate) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetKeySymbol`](../unsynced-read/spring-02.md#fn-spring-getkeysymbol) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetLastMessagePositions`](../unsynced-read/spring-02.md#fn-spring-getlastmessagepositions) | callable | G:U, R:U, UI |  |
| [`Spring.GetLastSwapBuffersDuration`](../unsynced-read/spring-02.md#fn-spring-getlastswapbuffersduration) | callable | G:U, R:U, UI | Get how long the last buffer swap took |
| [`Spring.GetLastSwapBuffersEnd`](../unsynced-read/spring-02.md#fn-spring-getlastswapbuffersend) | callable | G:U, R:U, UI | Get a timer for when the last buffer swap finished |
| [`Spring.GetLastUpdateSeconds`](../unsynced-read/spring-02.md#fn-spring-getlastupdateseconds) | callable | G:U, R:U, UI |  |
| [`Spring.GetLocalAllyTeamID`](../unsynced-read/spring-02.md#fn-spring-getlocalallyteamid) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetLocalPlayerID`](../unsynced-read/spring-02.md#fn-spring-getlocalplayerid) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetLocalTeamID`](../unsynced-read/spring-02.md#fn-spring-getlocalteamid) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetLogSections`](../unsynced-read/spring-02.md#fn-spring-getlogsections) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetLosViewColors`](../unsynced-read/spring-02.md#fn-spring-getlosviewcolors) | callable | G:U, R:U, UI |  |
| [`Spring.GetLuaMemUsage`](../unsynced-read/spring-02.md#fn-spring-getluamemusage) | callable | G:U, Menu, R:U, UI |  |
| [`Spring.GetMapDrawMode`](../unsynced-read/spring-02.md#fn-spring-getmapdrawmode) | callable | G:U, R:U, UI |  |
| [`Spring.GetMapOption`](../synced-read/spring-02.md#fn-spring-getmapoption) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetMapOptions`](../synced-read/spring-02.md#fn-spring-getmapoptions) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetMapSquareTexture`](../unsynced-read/spring-02.md#fn-spring-getmapsquaretexture) | callable | G:U, R:U, UI |  |
| [`Spring.GetMapStartPositions`](../synced-read/spring-02.md#fn-spring-getmapstartpositions) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetMenuName`](../unsynced-read/spring-02.md#fn-spring-getmenuname) | callable | G:U, R:U, UI |  |
| [`Spring.GetMetalAmount`](../synced-read/spring-02.md#fn-spring-getmetalamount) | callable | G:S, G:U, R:S, R:U, UI | Returns the amount of metal on a single square. |
| [`Spring.GetMetalExtraction`](../synced-read/spring-02.md#fn-spring-getmetalextraction) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetMetalMapSize`](../synced-read/spring-02.md#fn-spring-getmetalmapsize) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetMiniMapDualScreen`](../unsynced-read/spring-02.md#fn-spring-getminimapdualscreen) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetMiniMapGeometry`](../unsynced-read/spring-02.md#fn-spring-getminimapgeometry) | callable | G:U, R:U, UI | Get minimap geometry |
| [`Spring.GetMiniMapRotation`](../unsynced-read/spring-02.md#fn-spring-getminimaprotation) | callable | G:U, R:U, UI | Get minimap rotation |
| [`Spring.GetModelGBufferEmissiveFormat`](../unsynced-read/spring-02.md#fn-spring-getmodelgbufferemissiveformat) | callable | G:U, R:U, UI | Format of the emissive attachment of the model deferred buffer (`$model_gbuffer_emittex`): |
| [`Spring.GetModelPieceList`](../synced-read/spring-02.md#fn-spring-getmodelpiecelist) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetModelPieceMap`](../synced-read/spring-02.md#fn-spring-getmodelpiecemap) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetModelRootPiece`](../synced-read/spring-02.md#fn-spring-getmodelrootpiece) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetModKeyState`](../unsynced-read/spring-02.md#fn-spring-getmodkeystate) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetModOption`](../synced-read/spring-02.md#fn-spring-getmodoption) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetModOptions`](../synced-read/spring-02.md#fn-spring-getmodoptions) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetMouseButtonsPressed`](../unsynced-read/spring-02.md#fn-spring-getmousebuttonspressed) | callable | G:U, R:U, UI |  |
| [`Spring.GetMouseCursor`](../unsynced-read/spring-02.md#fn-spring-getmousecursor) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetMouseStartPosition`](../unsynced-read/spring-02.md#fn-spring-getmousestartposition) | callable | G:U, R:U, UI |  |
| [`Spring.GetMouseState`](../unsynced-read/spring-02.md#fn-spring-getmousestate) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetMyAllyTeamID`](../unsynced-read/spring-02.md#fn-spring-getmyallyteamid) | callable | G:U, R:U, UI | Alias of GetLocalAllyTeamID |
| [`Spring.GetMyPlayerID`](../unsynced-read/spring-02.md#fn-spring-getmyplayerid) | callable | G:U, R:U, UI | Alias of GetLocalPlayerID |
| [`Spring.GetMyTeamID`](../unsynced-read/spring-02.md#fn-spring-getmyteamid) | callable | G:U, R:U, UI | Alias of GetLocalTeamID |
| [`Spring.GetNanoProjectileParams`](../unsynced-read/spring-02.md#fn-spring-getnanoprojectileparams) | callable | G:U, R:U, UI |  |
| [`Spring.GetNumDisplays`](../unsynced-read/spring-02.md#fn-spring-getnumdisplays) | callable | G:U, R:U, UI |  |
| [`Spring.GetPathNodeCost`](../synced-read/spring-02.md#fn-spring-getpathnodecost) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetPathNodeCosts`](../synced-read/spring-02.md#fn-spring-getpathnodecosts) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetPieceProjectileName`](../synced-read/spring-02.md#fn-spring-getpieceprojectilename) | callable | G:S, G:U, R:S, R:U, UI | Returns the name of the model piece from which a piece projectile was spawned. Returns nil for ot... |
| [`Spring.GetPieceProjectileParams`](../synced-read/spring-02.md#fn-spring-getpieceprojectileparams) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetPixelDir`](../unsynced-read/spring-02.md#fn-spring-getpixeldir) | callable | G:U, R:U, UI |  |
| [`Spring.GetPlayerControlledUnit`](../synced-read/spring-02.md#fn-spring-getplayercontrolledunit) | callable | G:S, G:U, R:S, R:U, UI | Returns unit controlled by player on FPS mode |
| [`Spring.GetPlayerInfo`](../synced-read/spring-02.md#fn-spring-getplayerinfo) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetPlayerList`](../synced-read/spring-02.md#fn-spring-getplayerlist) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetPlayerRoster`](../unsynced-read/spring-02.md#fn-spring-getplayerroster) | callable | G:U, R:U, UI |  |
| [`Spring.GetPlayerRulesParam`](../synced-read/spring-02.md#fn-spring-getplayerrulesparam) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetPlayerRulesParams`](../synced-read/spring-02.md#fn-spring-getplayerrulesparams) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetPlayerStatistics`](../unsynced-read/spring-02.md#fn-spring-getplayerstatistics) | callable | G:U, R:U, UI |  |
| [`Spring.GetPlayerTraffic`](../unsynced-read/spring-02.md#fn-spring-getplayertraffic) | callable | G:U, R:U, UI |  |
| [`Spring.GetPositionLosState`](../synced-read/spring-02.md#fn-spring-getpositionlosstate) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetPresentedUpdateSeconds`](../unsynced-read/spring-02.md#fn-spring-getpresentedupdateseconds) | callable | G:U, R:U, UI | Get the seconds this draw frame advances by on screen |
| [`Spring.GetPressedKeys`](../unsynced-read/spring-02.md#fn-spring-getpressedkeys) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetPressedScans`](../unsynced-read/spring-02.md#fn-spring-getpressedscans) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetPrevFrameSyncChecksum`](../unsynced-read/spring-02.md#fn-spring-getprevframesyncchecksum) | callable | G:U, R:U, UI | Returns the engine's sync checksum for the previous simframe, |
| [`Spring.GetProfilerRecordNames`](../unsynced-read/spring-02.md#fn-spring-getprofilerrecordnames) | callable | G:U, R:U, UI |  |
| [`Spring.GetProfilerTimeRecord`](../unsynced-read/spring-02.md#fn-spring-getprofilertimerecord) | callable | G:U, R:U, UI |  |
| [`Spring.GetProjectileAllyTeamID`](../synced-read/spring-02.md#fn-spring-getprojectileallyteamid) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectileDamages`](../synced-read/spring-02.md#fn-spring-getprojectiledamages) | callable | G:S, G:U, R:S, R:U, UI | `tag` is one of: |
| [`Spring.GetProjectileDefID`](../synced-read/spring-02.md#fn-spring-getprojectiledefid) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectileDirection`](../synced-read/spring-02.md#fn-spring-getprojectiledirection) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectileGravity`](../synced-read/spring-02.md#fn-spring-getprojectilegravity) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectileIsIntercepted`](../synced-read/spring-02.md#fn-spring-getprojectileisintercepted) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectileOwnerID`](../synced-read/spring-02.md#fn-spring-getprojectileownerid) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectilePosition`](../synced-read/spring-02.md#fn-spring-getprojectileposition) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectilesInRectangle`](../synced-read/spring-02.md#fn-spring-getprojectilesinrectangle) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectilesInSphere`](../synced-read/spring-02.md#fn-spring-getprojectilesinsphere) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectileTarget`](../synced-read/spring-02.md#fn-spring-getprojectiletarget) | callable | G:S, G:U, R:S, R:U, UI | `targetTypeInt` is one of: |
| [`Spring.GetProjectileTeamID`](../synced-read/spring-02.md#fn-spring-getprojectileteamid) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectileTimeToLive`](../synced-read/spring-02.md#fn-spring-getprojectiletimetolive) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectileType`](../synced-read/spring-02.md#fn-spring-getprojectiletype) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetProjectileVelocity`](../synced-read/spring-02.md#fn-spring-getprojectilevelocity) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetRadarErrorParams`](../synced-read/spring-02.md#fn-spring-getradarerrorparams) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetRealBuildQueue`](../synced-read/spring-02.md#fn-spring-getrealbuildqueue) | callable | G:S, G:U, R:S, R:U, UI | Returns the build queue cleaned of things the unit can't build itself |
| [`Spring.GetRenderFeatures`](../unsynced-read/spring-02.md#fn-spring-getrenderfeatures) | callable | G:U, R:U, UI |  |
| [`Spring.GetRenderFeatures` (2)](../unsynced-read/spring-02.md#fn-spring-getrenderfeatures-2) | callable | G:U, R:U, UI |  |
| [`Spring.GetRenderFeaturesDrawFlagChanged`](../unsynced-read/spring-02.md#fn-spring-getrenderfeaturesdrawflagchanged) | callable | G:U, R:U, UI |  |
| [`Spring.GetRenderFeaturesDrawFlagChanged` (2)](../unsynced-read/spring-02.md#fn-spring-getrenderfeaturesdrawflagchanged-2) | callable | G:U, R:U, UI |  |
| [`Spring.GetRenderUnits`](../unsynced-read/spring-02.md#fn-spring-getrenderunits) | callable | G:U, R:U, UI |  |
| [`Spring.GetRenderUnits` (2)](../unsynced-read/spring-02.md#fn-spring-getrenderunits-2) | callable | G:U, R:U, UI |  |
| [`Spring.GetRenderUnitsDrawFlagChanged`](../unsynced-read/spring-02.md#fn-spring-getrenderunitsdrawflagchanged) | callable | G:U, R:U, UI |  |
| [`Spring.GetRenderUnitsDrawFlagChanged` (2)](../unsynced-read/spring-02.md#fn-spring-getrenderunitsdrawflagchanged-2) | callable | G:U, R:U, UI |  |
| [`Spring.GetReplayFilePath`](../unsynced-read/spring-02.md#fn-spring-getreplayfilepath) | callable | G:U, Menu, R:U, UI | If a replay is currently being watched, returns its file path. |
| [`Spring.GetReplayLength`](../unsynced-read/spring-02.md#fn-spring-getreplaylength) | callable | G:U, R:U, UI |  |
| [`Spring.GetReplayRecordingFilePath`](../unsynced-read/spring-02.md#fn-spring-getreplayrecordingfilepath) | callable | G:U, Menu, R:U, UI | If a replay is being recorded, returns its projected file path. |
| [`Spring.GetScanSymbol`](../unsynced-read/spring-03.md#fn-spring-getscansymbol) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetSceneTargetInfo`](../unsynced-read/spring-03.md#fn-spring-getscenetargetinfo) | callable | G:U, R:U, UI | State of the HDR scene target and its display pass. |
| [`Spring.GetScreenGeometry`](../unsynced-read/spring-03.md#fn-spring-getscreengeometry) | callable | G:U, Intro, Menu, R:U, UI | Get screen geometry |
| [`Spring.GetSelectedGroup`](../unsynced-read/spring-03.md#fn-spring-getselectedgroup) | callable | G:U, R:U, UI |  |
| [`Spring.GetSelectedUnits`](../unsynced-read/spring-03.md#fn-spring-getselectedunits) | callable | G:U, R:U, UI |  |
| [`Spring.GetSelectedUnitsCount`](../unsynced-read/spring-03.md#fn-spring-getselectedunitscount) | callable | G:U, R:U, UI | Returns the amount of selected units |
| [`Spring.GetSelectedUnitsCounts`](../unsynced-read/spring-03.md#fn-spring-getselectedunitscounts) | callable | G:U, R:U, UI | Get an aggregate count of selected units per unitDefID |
| [`Spring.GetSelectedUnitsSorted`](../unsynced-read/spring-03.md#fn-spring-getselectedunitssorted) | callable | G:U, R:U, UI | Get selected units aggregated by unitDefID |
| [`Spring.GetSelectionBox`](../unsynced-read/spring-03.md#fn-spring-getselectionbox) | callable | G:U, R:U, UI | Get vertices from currently active selection box |
| [`Spring.GetSideData`](../synced-read/spring-02.md#fn-spring-getsidedata) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetSideData` (2)](../synced-read/spring-02.md#fn-spring-getsidedata-2) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetSideData` (3)](../synced-read/spring-02.md#fn-spring-getsidedata-3) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetSmoothMeshHeight`](../synced-read/spring-02.md#fn-spring-getsmoothmeshheight) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetSoundDevices`](../unsynced-read/spring-03.md#fn-spring-getsounddevices) | callable | G:U, R:U, UI |  |
| [`Spring.GetSoundEffectParams`](../unsynced-read/spring-03.md#fn-spring-getsoundeffectparams) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetSoundStreamTime`](../unsynced-read/spring-03.md#fn-spring-getsoundstreamtime) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetSpectatingState`](../unsynced-read/spring-03.md#fn-spring-getspectatingstate) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetSyncedGCInfo`](../unsynced-read/spring-03.md#fn-spring-getsyncedgcinfo) | callable | G:U, R:U, UI |  |
| [`Spring.GetTeamAllyTeamID`](../synced-read/spring-02.md#fn-spring-getteamallyteamid) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTeamColor`](../unsynced-read/spring-03.md#fn-spring-getteamcolor) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetTeamDamageStats`](../synced-read/spring-02.md#fn-spring-getteamdamagestats) | callable | G:S, G:U, R:S, R:U, UI | Gets team damage dealt/received totals |
| [`Spring.GetTeamInfo`](../synced-read/spring-02.md#fn-spring-getteaminfo) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetTeamList`](../synced-read/spring-02.md#fn-spring-getteamlist) | callable | G:S, G:U, Intro, R:S, R:U, UI | Get all team IDs. |
| [`Spring.GetTeamList` (2)](../synced-read/spring-02.md#fn-spring-getteamlist-2) | callable | G:S, G:U, Intro, R:S, R:U, UI | Get team IDs in a specific ally team. |
| [`Spring.GetTeamLuaAI`](../synced-read/spring-02.md#fn-spring-getteamluaai) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetTeamMaxUnits`](../synced-read/spring-02.md#fn-spring-getteammaxunits) | callable | G:S, G:U, R:S, R:U, UI | Returns a team's unit cap. |
| [`Spring.GetTeamOrigColor`](../unsynced-read/spring-03.md#fn-spring-getteamorigcolor) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`Spring.GetTeamResources`](../synced-read/spring-02.md#fn-spring-getteamresources) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTeamResourceStats`](../synced-read/spring-02.md#fn-spring-getteamresourcestats) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTeamRulesParam`](../synced-read/spring-02.md#fn-spring-getteamrulesparam) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTeamRulesParams`](../synced-read/spring-02.md#fn-spring-getteamrulesparams) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTeamStartPosition`](../synced-read/spring-02.md#fn-spring-getteamstartposition) | callable | G:S, G:U, Intro, R:S, R:U, UI |  |
| [`Spring.GetTeamStatsHistory`](../synced-read/spring-02.md#fn-spring-getteamstatshistory) | callable | G:S, G:U, R:S, R:U, UI | Get the number of history entries. |
| [`Spring.GetTeamStatsHistory` (2)](../synced-read/spring-02.md#fn-spring-getteamstatshistory-2) | callable | G:S, G:U, R:S, R:U, UI | Get team stats history. |
| [`Spring.GetTeamUnitCount`](../synced-read/spring-02.md#fn-spring-getteamunitcount) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTeamUnitDefCount`](../synced-read/spring-02.md#fn-spring-getteamunitdefcount) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTeamUnits`](../synced-read/spring-02.md#fn-spring-getteamunits) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTeamUnitsByDefs`](../synced-read/spring-02.md#fn-spring-getteamunitsbydefs) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTeamUnitsCounts`](../synced-read/spring-02.md#fn-spring-getteamunitscounts) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTeamUnitsSorted`](../synced-read/spring-02.md#fn-spring-getteamunitssorted) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTeamUnitStats`](../synced-read/spring-02.md#fn-spring-getteamunitstats) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTerrainTypeData`](../synced-read/spring-02.md#fn-spring-getterraintypedata) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTidal`](../synced-read/spring-02.md#fn-spring-gettidal) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetTimer`](../unsynced-read/spring-03.md#fn-spring-gettimer) | callable | G:U, Intro, Menu, R:U, UI | Get a timer with millisecond resolution |
| [`Spring.GetTimerMicros`](../unsynced-read/spring-03.md#fn-spring-gettimermicros) | callable | G:U, R:U, UI | Get a timer with microsecond resolution |
| [`Spring.GetUICommands`](../unsynced-read/spring-03.md#fn-spring-getuicommands) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitAllyTeam`](../synced-read/spring-02.md#fn-spring-getunitallyteam) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitAlwaysUpdateMatrix`](../unsynced-read/spring-03.md#fn-spring-getunitalwaysupdatematrix) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitArmored`](../synced-read/spring-02.md#fn-spring-getunitarmored) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitArrayCentroid`](../synced-read/spring-03.md#fn-spring-getunitarraycentroid) | callable | G:S, G:U, R:S, R:U, UI | Returns the centroid of an array of units |
| [`Spring.GetUnitBasePosition`](../synced-read/spring-03.md#fn-spring-getunitbaseposition) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitBlocking`](../synced-read/spring-03.md#fn-spring-getunitblocking) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitBuildeeRadius`](../synced-read/spring-03.md#fn-spring-getunitbuildeeradius) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitBuildFacing`](../synced-read/spring-03.md#fn-spring-getunitbuildfacing) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitBuildParams`](../synced-read/spring-03.md#fn-spring-getunitbuildparams) | callable | G:S, G:U, R:S, R:U, UI | Get the build range of an allied builder unit. |
| [`Spring.GetUnitBuildParams` (2)](../synced-read/spring-03.md#fn-spring-getunitbuildparams-2) | callable | G:S, G:U, R:S, R:U, UI | Get whether an allied builder unit's range tests are 3D. |
| [`Spring.GetUnitCmdDescs`](../synced-read/spring-03.md#fn-spring-getunitcmddescs) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitCollisionVolumeData`](../synced-read/spring-03.md#fn-spring-getunitcollisionvolumedata) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitCommandCount`](../synced-read/spring-03.md#fn-spring-getunitcommandcount) | callable | G:S, G:U, R:S, R:U, UI | Get the number of commands in a unit's queue. |
| [`Spring.GetUnitCommands`](../synced-read/spring-03.md#fn-spring-getunitcommands) | callable | G:S, G:U, R:S, R:U, UI | Get the commands for a unit. |
| [`Spring.GetUnitCommands` (2)](../synced-read/spring-03.md#fn-spring-getunitcommands-2) | callable | G:S, G:U, R:S, R:U, UI | Get the count of commands for a unit. |
| [`Spring.GetUnitCosts`](../synced-read/spring-03.md#fn-spring-getunitcosts) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitCostTable`](../synced-read/spring-03.md#fn-spring-getunitcosttable) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitCurrentBuildPower`](../synced-read/spring-03.md#fn-spring-getunitcurrentbuildpower) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitCurrentCommand`](../synced-read/spring-03.md#fn-spring-getunitcurrentcommand) | callable | G:S, G:U, R:S, R:U, UI | Get a command from a units command queue. |
| [`Spring.GetUnitDefDimensions`](../synced-read/spring-03.md#fn-spring-getunitdefdimensions) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitDefID`](../synced-read/spring-03.md#fn-spring-getunitdefid) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitDirection`](../synced-read/spring-03.md#fn-spring-getunitdirection) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitDrawFlag`](../unsynced-read/spring-03.md#fn-spring-getunitdrawflag) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitEffectiveBuildRange`](../synced-read/spring-03.md#fn-spring-getuniteffectivebuildrange) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitEngineDrawMask`](../unsynced-read/spring-03.md#fn-spring-getunitenginedrawmask) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitEstimatedPath`](../synced-read/spring-03.md#fn-spring-getunitestimatedpath) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitExperience`](../synced-read/spring-03.md#fn-spring-getunitexperience) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitFeatureSeparation`](../synced-read/spring-03.md#fn-spring-getunitfeatureseparation) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitFlanking`](../synced-read/spring-03.md#fn-spring-getunitflanking) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitFuel`](../synced-read/spring-03.md#fn-spring-getunitfuel) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitGroup`](../unsynced-read/spring-03.md#fn-spring-getunitgroup) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitHarvestStorage`](../synced-read/spring-03.md#fn-spring-getunitharveststorage) | callable | G:S, G:U, R:S, R:U, UI | Get a unit's carried resources |
| [`Spring.GetUnitHeading`](../synced-read/spring-03.md#fn-spring-getunitheading) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitHealth`](../synced-read/spring-03.md#fn-spring-getunithealth) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitHeight`](../synced-read/spring-03.md#fn-spring-getunitheight) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitIcon`](../unsynced-read/spring-03.md#fn-spring-getuniticon) | callable | G:U, R:U, UI | Get unit icon name |
| [`Spring.GetUnitIconData`](../unsynced-read/spring-03.md#fn-spring-getuniticondata) | callable | G:U, R:U, UI | Get unit icon data |
| [`Spring.GetUnitInBuildStance`](../synced-read/spring-03.md#fn-spring-getunitinbuildstance) | callable | G:S, G:U, R:S, R:U, UI | Is builder in build stance |
| [`Spring.GetUnitIsActive`](../synced-read/spring-03.md#fn-spring-getunitisactive) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitIsBeingBuilt`](../synced-read/spring-03.md#fn-spring-getunitisbeingbuilt) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitIsBuilding`](../synced-read/spring-03.md#fn-spring-getunitisbuilding) | callable | G:S, G:U, R:S, R:U, UI | Checks whether a unit is currently building another (NOT for checking if it's a structure) |
| [`Spring.GetUnitIsCloaked`](../synced-read/spring-03.md#fn-spring-getunitiscloaked) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitIsDead`](../synced-read/spring-03.md#fn-spring-getunitisdead) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitIsStunned`](../synced-read/spring-03.md#fn-spring-getunitisstunned) | callable | G:S, G:U, R:S, R:U, UI | Checks whether a unit is disabled and can't act |
| [`Spring.GetUnitIsTransporting`](../synced-read/spring-03.md#fn-spring-getunitistransporting) | callable | G:S, G:U, R:S, R:U, UI | Get units being transported |
| [`Spring.GetUnitLastAttackedPiece`](../synced-read/spring-03.md#fn-spring-getunitlastattackedpiece) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitLastAttacker`](../synced-read/spring-03.md#fn-spring-getunitlastattacker) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitLeavesGhost`](../synced-read/spring-03.md#fn-spring-getunitleavesghost) | callable | G:S, G:U, R:S, R:U, UI | Get whether unit leaves static radar ghosts. |
| [`Spring.GetUnitLosState`](../synced-read/spring-03.md#fn-spring-getunitlosstate) | callable | G:S, G:U, R:S, R:U, UI | Get unit los state (bitmask) |
| [`Spring.GetUnitLosState` (2)](../synced-read/spring-03.md#fn-spring-getunitlosstate-2) | callable | G:S, G:U, R:S, R:U, UI | Get unit los state (table) |
| [`Spring.GetUnitLuaDraw`](../unsynced-read/spring-03.md#fn-spring-getunitluadraw) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitMapCentroid`](../synced-read/spring-03.md#fn-spring-getunitmapcentroid) | callable | G:S, G:U, R:S, R:U, UI | Returns the centroid of a map of units |
| [`Spring.GetUnitMass`](../synced-read/spring-03.md#fn-spring-getunitmass) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitMaxRange`](../synced-read/spring-03.md#fn-spring-getunitmaxrange) | callable | G:S, G:U, R:S, R:U, UI | Get a unit's engagement range |
| [`Spring.GetUnitMaxWantedSpeed`](../synced-read/spring-03.md#fn-spring-getunitmaxwantedspeed) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitMetalExtraction`](../synced-read/spring-03.md#fn-spring-getunitmetalextraction) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitMoveDefID`](../synced-read/spring-03.md#fn-spring-getunitmovedefid) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitMoveTypeData`](../synced-read/spring-03.md#fn-spring-getunitmovetypedata) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitNanoPieces`](../synced-read/spring-03.md#fn-spring-getunitnanopieces) | callable | G:S, G:U, R:S, R:U, UI | Get construction FX attachment points |
| [`Spring.GetUnitNearestAlly`](../synced-read/spring-03.md#fn-spring-getunitnearestally) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitNearestEnemy`](../synced-read/spring-03.md#fn-spring-getunitnearestenemy) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitNeutral`](../synced-read/spring-03.md#fn-spring-getunitneutral) | callable | G:S, G:U, R:S, R:U, UI | Checks if a unit is neutral (NOT Gaia!) |
| [`Spring.GetUnitNoDraw`](../unsynced-read/spring-03.md#fn-spring-getunitnodraw) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitNoGroup`](../unsynced-read/spring-03.md#fn-spring-getunitnogroup) | callable | G:U, R:U, UI | Check if a unit is not allowed to be added to a group by a player. |
| [`Spring.GetUnitNoMinimap`](../unsynced-read/spring-03.md#fn-spring-getunitnominimap) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitNoSelect`](../unsynced-read/spring-03.md#fn-spring-getunitnoselect) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitPaletteIndex`](../unsynced-read/spring-03.md#fn-spring-getunitpaletteindex) | callable | G:U, R:U, UI | Returns the custom palette index for a unit, or nil if using team color. |
| [`Spring.GetUnitPhysicalState`](../synced-control/spring-01.md#fn-spring-getunitphysicalstate) | callable | G:S, R:S |  |
| [`Spring.GetUnitPieceCollisionVolumeData`](../synced-read/spring-03.md#fn-spring-getunitpiececollisionvolumedata) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitPieceDirection`](../synced-read/spring-03.md#fn-spring-getunitpiecedirection) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitPieceInfo`](../synced-read/spring-03.md#fn-spring-getunitpieceinfo) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitPieceList`](../synced-read/spring-03.md#fn-spring-getunitpiecelist) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitPieceMap`](../synced-read/spring-03.md#fn-spring-getunitpiecemap) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitPieceMatrix`](../synced-read/spring-03.md#fn-spring-getunitpiecematrix) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitPiecePosDir`](../synced-read/spring-03.md#fn-spring-getunitpieceposdir) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitPiecePosition`](../synced-read/spring-03.md#fn-spring-getunitpieceposition) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitPosErrorParams`](../synced-read/spring-03.md#fn-spring-getunitposerrorparams) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitPosition`](../synced-read/spring-03.md#fn-spring-getunitposition) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitRadius`](../synced-read/spring-03.md#fn-spring-getunitradius) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitReclaimable`](../synced-read/spring-03.md#fn-spring-getunitreclaimable) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitResources`](../synced-read/spring-03.md#fn-spring-getunitresources) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitRootPiece`](../synced-read/spring-03.md#fn-spring-getunitrootpiece) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitRotation`](../synced-read/spring-03.md#fn-spring-getunitrotation) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitRulesParam`](../synced-read/spring-03.md#fn-spring-getunitrulesparam) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitRulesParams`](../synced-read/spring-03.md#fn-spring-getunitrulesparams) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitScriptNames`](../synced-read/spring-03.md#fn-spring-getunitscriptnames) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitScriptPiece`](../synced-read/spring-03.md#fn-spring-getunitscriptpiece) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitScriptPiece` (2)](../synced-read/spring-04.md#fn-spring-getunitscriptpiece-2) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitSeismicSignature`](../synced-read/spring-04.md#fn-spring-getunitseismicsignature) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitSelectionVolumeData`](../unsynced-read/spring-03.md#fn-spring-getunitselectionvolumedata) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitSelfDTime`](../synced-read/spring-04.md#fn-spring-getunitselfdtime) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitSensorRadius`](../synced-read/spring-04.md#fn-spring-getunitsensorradius) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitSeparation`](../synced-read/spring-04.md#fn-spring-getunitseparation) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitShieldState`](../synced-read/spring-04.md#fn-spring-getunitshieldstate) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitsInBox`](../synced-read/spring-04.md#fn-spring-getunitsinbox) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitsInCylinder`](../synced-read/spring-04.md#fn-spring-getunitsincylinder) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitsInPlanes`](../synced-read/spring-04.md#fn-spring-getunitsinplanes) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitsInRectangle`](../synced-read/spring-04.md#fn-spring-getunitsinrectangle) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitsInScreenRectangle`](../unsynced-read/spring-03.md#fn-spring-getunitsinscreenrectangle) | callable | G:U, R:U, UI | Get units inside a rectangle area on the map |
| [`Spring.GetUnitsInSphere`](../synced-read/spring-04.md#fn-spring-getunitsinsphere) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitStates`](../synced-read/spring-04.md#fn-spring-getunitstates) | callable | G:S, G:U, R:S, R:U, UI | Gets various states for the given unit. |
| [`Spring.GetUnitStockpile`](../synced-read/spring-04.md#fn-spring-getunitstockpile) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitStorage`](../synced-read/spring-04.md#fn-spring-getunitstorage) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitTeam`](../synced-read/spring-04.md#fn-spring-getunitteam) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitTooltip`](../synced-read/spring-04.md#fn-spring-getunittooltip) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitTransformMatrix`](../unsynced-read/spring-03.md#fn-spring-getunittransformmatrix) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitTransformMatrix` (2)](../unsynced-read/spring-03.md#fn-spring-getunittransformmatrix-2) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitTransporter`](../synced-read/spring-04.md#fn-spring-getunittransporter) | callable | G:S, G:U, R:S, R:U, UI | Get the transport carrying the unit |
| [`Spring.GetUnitTravel`](../synced-read/spring-04.md#fn-spring-getunittravel) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitVectors`](../synced-read/spring-04.md#fn-spring-getunitvectors) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitVelocity`](../synced-read/spring-04.md#fn-spring-getunitvelocity) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitViewPosition`](../unsynced-read/spring-03.md#fn-spring-getunitviewposition) | callable | G:U, R:U, UI |  |
| [`Spring.GetUnitWeaponCanFire`](../synced-read/spring-04.md#fn-spring-getunitweaponcanfire) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponDamages`](../synced-read/spring-04.md#fn-spring-getunitweapondamages) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponHaveFreeLineOfFire`](../synced-read/spring-04.md#fn-spring-getunitweaponhavefreelineoffire) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponHaveFreeLineOfFire` (2)](../synced-read/spring-04.md#fn-spring-getunitweaponhavefreelineoffire-2) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponHaveFreeLineOfFire` (3)](../synced-read/spring-04.md#fn-spring-getunitweaponhavefreelineoffire-3) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponHaveFreeLineOfFire` (4)](../synced-read/spring-04.md#fn-spring-getunitweaponhavefreelineoffire-4) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponState`](../synced-read/spring-04.md#fn-spring-getunitweaponstate) | callable | G:S, G:U, R:S, R:U, UI | Check the state of a unit's weapon |
| [`Spring.GetUnitWeaponTarget`](../synced-read/spring-04.md#fn-spring-getunitweapontarget) | callable | G:S, G:U, R:S, R:U, UI | Checks a weapon's target |
| [`Spring.GetUnitWeaponTarget` (2)](../synced-read/spring-04.md#fn-spring-getunitweapontarget-2) | callable | G:S, G:U, R:S, R:U, UI | Checks a weapon's target |
| [`Spring.GetUnitWeaponTarget` (3)](../synced-read/spring-04.md#fn-spring-getunitweapontarget-3) | callable | G:S, G:U, R:S, R:U, UI | Checks a weapon's target |
| [`Spring.GetUnitWeaponTarget` (4)](../synced-read/spring-04.md#fn-spring-getunitweapontarget-4) | callable | G:S, G:U, R:S, R:U, UI | Checks a weapon's target |
| [`Spring.GetUnitWeaponTestRange`](../synced-read/spring-04.md#fn-spring-getunitweapontestrange) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponTestRange` (2)](../synced-read/spring-04.md#fn-spring-getunitweapontestrange-2) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponTestTarget`](../synced-read/spring-04.md#fn-spring-getunitweapontesttarget) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponTestTarget` (2)](../synced-read/spring-04.md#fn-spring-getunitweapontesttarget-2) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponTryTarget`](../synced-read/spring-04.md#fn-spring-getunitweapontrytarget) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponTryTarget` (2)](../synced-read/spring-04.md#fn-spring-getunitweapontrytarget-2) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWeaponVectors`](../synced-read/spring-04.md#fn-spring-getunitweaponvectors) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetUnitWorkerTask`](../synced-read/spring-04.md#fn-spring-getunitworkertask) | callable | G:S, G:U, R:S, R:U, UI | Checks a builder's current task |
| [`Spring.GetVectorFromHeading`](../synced-read/spring-04.md#fn-spring-getvectorfromheading) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetVideoCapturingMode`](../unsynced-read/spring-03.md#fn-spring-getvideocapturingmode) | callable | G:U, R:U, UI |  |
| [`Spring.GetVidMemUsage`](../unsynced-read/spring-03.md#fn-spring-getvidmemusage) | callable | G:U, R:U, UI |  |
| [`Spring.GetViewGeometry`](../unsynced-read/spring-03.md#fn-spring-getviewgeometry) | callable | G:U, Intro, Menu, R:U, UI | Get main view geometry (map and game rendering) |
| [`Spring.GetVisibleFeatures`](../unsynced-read/spring-03.md#fn-spring-getvisiblefeatures) | callable | G:U, R:U, UI |  |
| [`Spring.GetVisibleProjectiles`](../unsynced-read/spring-03.md#fn-spring-getvisibleprojectiles) | callable | G:U, R:U, UI |  |
| [`Spring.GetVisibleUnits`](../unsynced-read/spring-03.md#fn-spring-getvisibleunits) | callable | G:U, R:U, UI |  |
| [`Spring.GetWaterLevel`](../synced-read/spring-04.md#fn-spring-getwaterlevel) | callable | G:S, G:U, R:S, R:U, UI | Get water level in a specific position |
| [`Spring.GetWaterMode`](../unsynced-read/spring-03.md#fn-spring-getwatermode) | callable | G:U, R:U, UI |  |
| [`Spring.GetWaterPlaneLevel`](../synced-read/spring-04.md#fn-spring-getwaterplanelevel) | callable | G:S, G:U, R:S, R:U, UI | Get water plane height |
| [`Spring.GetWind`](../synced-read/spring-04.md#fn-spring-getwind) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GetWindowDisplayMode`](../unsynced-read/spring-03.md#fn-spring-getwindowdisplaymode) | callable | G:U, R:U, UI | Get main window display mode |
| [`Spring.GetWindowGeometry`](../unsynced-read/spring-03.md#fn-spring-getwindowgeometry) | callable | G:U, Intro, Menu, R:U, UI | Get main window geometry |
| [`Spring.GiveOrder`](../unsynced-control/spring-01.md#fn-spring-giveorder) | callable | G:S, G:U, R:S, R:U, UI | Give order to selected units. |
| [`Spring.GiveOrderArrayToUnit`](../synced-control/spring-01.md#fn-spring-giveorderarraytounit) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GiveOrderArrayToUnit` (2)](../synced-control/spring-01.md#fn-spring-giveorderarraytounit-2) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GiveOrderArrayToUnitArray`](../synced-control/spring-01.md#fn-spring-giveorderarraytounitarray) | callable | G:S, G:U, R:S, R:U, UI | When `pairwise` is `false`, assign all commands to each unit. |
| [`Spring.GiveOrderArrayToUnitArray` (2)](../synced-control/spring-01.md#fn-spring-giveorderarraytounitarray-2) | callable | G:S, G:U, R:S, R:U, UI | When `pairwise` is `false`, assign all commands to each unit. |
| [`Spring.GiveOrderArrayToUnitMap`](../synced-control/spring-01.md#fn-spring-giveorderarraytounitmap) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GiveOrderArrayToUnitMap` (2)](../synced-control/spring-01.md#fn-spring-giveorderarraytounitmap-2) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GiveOrderToUnit`](../synced-control/spring-01.md#fn-spring-giveordertounit) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GiveOrderToUnit` (2)](../synced-control/spring-01.md#fn-spring-giveordertounit-2) | callable | G:S, G:U, R:S, R:U, UI | Give order to specific unit. |
| [`Spring.GiveOrderToUnitArray`](../synced-control/spring-01.md#fn-spring-giveordertounitarray) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.GiveOrderToUnitArray` (2)](../synced-control/spring-01.md#fn-spring-giveordertounitarray-2) | callable | G:S, G:U, R:S, R:U, UI | Give order to an array of units. |
| [`Spring.GiveOrderToUnitMap`](../synced-control/spring-01.md#fn-spring-giveordertounitmap) | callable | G:S, G:U, R:S, R:U, UI | Give order to multiple units, specified by table keys. |
| [`Spring.GiveOrderToUnitMap` (2)](../synced-control/spring-01.md#fn-spring-giveordertounitmap-2) | callable | G:S, G:U, R:S, R:U, UI | Give order to multiple units, specified by table keys. |
| [`Spring.HaveAdvShading`](../unsynced-read/spring-03.md#fn-spring-haveadvshading) | callable | G:U, R:U, UI |  |
| [`Spring.HaveShadows`](../unsynced-read/spring-03.md#fn-spring-haveshadows) | callable | G:U, R:U, UI |  |
| [`Spring.InitPathNodeCostsArray`](../synced-read/spring-04.md#fn-spring-initpathnodecostsarray) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.InsertUnitCmdDesc`](../synced-control/spring-01.md#fn-spring-insertunitcmddesc) | callable | G:S, R:S | Insert a command description at a specific index. |
| [`Spring.InsertUnitCmdDesc` (2)](../synced-control/spring-01.md#fn-spring-insertunitcmddesc-2) | callable | G:S, R:S | Insert a command description at the last position. |
| [`Spring.IsAABBInView`](../unsynced-read/spring-03.md#fn-spring-isaabbinview) | callable | G:U, R:U, UI |  |
| [`Spring.IsAboveMiniMap`](../unsynced-read/spring-03.md#fn-spring-isaboveminimap) | callable | G:U, R:U, UI |  |
| [`Spring.IsBackgroundWindow`](../unsynced-read/spring-03.md#fn-spring-isbackgroundwindow) | callable | G:U, R:U, UI | Whether the engine was started with `--background-window`. |
| [`Spring.IsCheatingEnabled`](../synced-read/spring-04.md#fn-spring-ischeatingenabled) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsDevLuaEnabled`](../synced-read/spring-04.md#fn-spring-isdevluaenabled) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsEditDefsEnabled`](../synced-read/spring-04.md#fn-spring-iseditdefsenabled) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsGameOver`](../synced-read/spring-04.md#fn-spring-isgameover) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsGodModeEnabled`](../synced-read/spring-04.md#fn-spring-isgodmodeenabled) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsGUIHidden`](../unsynced-read/spring-03.md#fn-spring-isguihidden) | callable | G:U, Menu, R:U, UI |  |
| [`Spring.IsNoCostEnabled`](../synced-read/spring-04.md#fn-spring-isnocostenabled) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsPosInAirLos`](../synced-read/spring-04.md#fn-spring-isposinairlos) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsPosInLos`](../synced-read/spring-04.md#fn-spring-isposinlos) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsPosInMap`](../synced-read/spring-04.md#fn-spring-isposinmap) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsPosInRadar`](../synced-read/spring-04.md#fn-spring-isposinradar) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsReplay`](../unsynced-read/spring-03.md#fn-spring-isreplay) | callable | G:U, Intro, R:U, UI |  |
| [`Spring.IsSphereInView`](../unsynced-read/spring-03.md#fn-spring-issphereinview) | callable | G:U, R:U, UI |  |
| [`Spring.IsUnitAllied`](../unsynced-read/spring-03.md#fn-spring-isunitallied) | callable | G:U, R:U, UI |  |
| [`Spring.IsUnitIcon`](../unsynced-read/spring-03.md#fn-spring-isuniticon) | callable | G:U, R:U, UI |  |
| [`Spring.IsUnitInAirLos`](../synced-read/spring-04.md#fn-spring-isunitinairlos) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsUnitInJammer`](../synced-read/spring-04.md#fn-spring-isunitinjammer) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsUnitInLos`](../synced-read/spring-04.md#fn-spring-isunitinlos) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsUnitInRadar`](../synced-read/spring-04.md#fn-spring-isunitinradar) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.IsUnitInView`](../unsynced-read/spring-03.md#fn-spring-isunitinview) | callable | G:U, R:U, UI |  |
| [`Spring.IsUnitSelected`](../unsynced-read/spring-03.md#fn-spring-isunitselected) | callable | G:U, R:U, UI |  |
| [`Spring.IsUnitVisible`](../unsynced-read/spring-03.md#fn-spring-isunitvisible) | callable | G:U, R:U, UI |  |
| [`Spring.IsUserWriting`](../unsynced-read/spring-03.md#fn-spring-isuserwriting) | callable | G:U, R:U, UI |  |
| [`Spring.KillTeam`](../synced-control/spring-01.md#fn-spring-killteam) | callable | G:S, R:S | Will declare a team to be dead (no further orders can be assigned to such teams units). |
| [`Spring.LevelHeightMap`](../synced-control/spring-01.md#fn-spring-levelheightmap) | callable | G:S, R:S | Set the height of a point in the world. |
| [`Spring.LevelHeightMap` (2)](../synced-control/spring-01.md#fn-spring-levelheightmap-2) | callable | G:S, R:S | Set the height of a rectangle area in the world. |
| [`Spring.LevelOriginalHeightMap`](../synced-control/spring-01.md#fn-spring-leveloriginalheightmap) | callable | G:S, R:S | Set the height of a point in the original map height cache. |
| [`Spring.LevelOriginalHeightMap` (2)](../synced-control/spring-01.md#fn-spring-leveloriginalheightmap-2) | callable | G:S, R:S | Set the height of a rectangle area in the original map height cache. |
| [`Spring.LevelSmoothMesh`](../synced-control/spring-01.md#fn-spring-levelsmoothmesh) | callable | G:S, R:S |  |
| [`Spring.LevelSmoothMesh` (2)](../synced-control/spring-01.md#fn-spring-levelsmoothmesh-2) | callable | G:S, R:S |  |
| [`Spring.LoadCmdColorsConfig`](../unsynced-control/spring-01.md#fn-spring-loadcmdcolorsconfig) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.LoadCtrlPanelConfig`](../unsynced-control/spring-01.md#fn-spring-loadctrlpanelconfig) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.LoadModelTextures`](../unsynced-control/spring-01.md#fn-spring-loadmodeltextures) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.LoadSoundDef`](../unsynced-control/spring-01.md#fn-spring-loadsounddef) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Loads a SoundDefs file, the format is the same as in `gamedata/sounds.lua`. |
| [`Spring.Log`](../unsynced-control/spring-01.md#fn-spring-log) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Logs a message to the logfile/console. |
| [`Spring.MarkerAddLine`](../unsynced-control/spring-01.md#fn-spring-markeraddline) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.MarkerAddPoint`](../unsynced-control/spring-01.md#fn-spring-markeraddpoint) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.MarkerErasePosition`](../unsynced-control/spring-01.md#fn-spring-markereraseposition) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.MoveCtrl.Disable`](../namespaces/spring-movectrl.md#fn-spring-movectrl-disable) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.Enable`](../namespaces/spring-movectrl.md#fn-spring-movectrl-enable) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.GetTag`](../namespaces/spring-movectrl.md#fn-spring-movectrl-gettag) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.IsEnabled`](../namespaces/spring-movectrl.md#fn-spring-movectrl-isenabled) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetAirMoveTypeData`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setairmovetypedata) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetAirMoveTypeData` (2)](../namespaces/spring-movectrl.md#fn-spring-movectrl-setairmovetypedata-2) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetAirMoveTypeData` (3)](../namespaces/spring-movectrl.md#fn-spring-movectrl-setairmovetypedata-3) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetAirMoveTypeData` (4)](../namespaces/spring-movectrl.md#fn-spring-movectrl-setairmovetypedata-4) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetCollideStop`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setcollidestop) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetDrag`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setdrag) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetExtrapolate`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setextrapolate) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetGravity`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setgravity) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetGroundMoveTypeData`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setgroundmovetypedata) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetGroundMoveTypeData` (2)](../namespaces/spring-movectrl.md#fn-spring-movectrl-setgroundmovetypedata-2) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetGroundMoveTypeData` (3)](../namespaces/spring-movectrl.md#fn-spring-movectrl-setgroundmovetypedata-3) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetGroundMoveTypeData` (4)](../namespaces/spring-movectrl.md#fn-spring-movectrl-setgroundmovetypedata-4) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetGroundOffset`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setgroundoffset) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetGunshipMoveTypeData`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setgunshipmovetypedata) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetGunshipMoveTypeData` (2)](../namespaces/spring-movectrl.md#fn-spring-movectrl-setgunshipmovetypedata-2) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetGunshipMoveTypeData` (3)](../namespaces/spring-movectrl.md#fn-spring-movectrl-setgunshipmovetypedata-3) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetHeading`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setheading) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetLimits`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setlimits) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetLimitsStop`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setlimitsstop) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetMoveDef`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setmovedef) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetNoBlocking`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setnoblocking) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetPhysics`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setphysics) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetPosition`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setposition) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetProgressState`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setprogressstate) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetRelativeVelocity`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setrelativevelocity) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetRotation`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setrotation) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetRotationOffset`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setrotationoffset) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetRotationVelocity`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setrotationvelocity) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetShotStop`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setshotstop) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetSlopeStop`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setslopestop) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetTag`](../namespaces/spring-movectrl.md#fn-spring-movectrl-settag) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetTrackGround`](../namespaces/spring-movectrl.md#fn-spring-movectrl-settrackground) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetTrackLimits`](../namespaces/spring-movectrl.md#fn-spring-movectrl-settracklimits) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetTrackSlope`](../namespaces/spring-movectrl.md#fn-spring-movectrl-settrackslope) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetVelocity`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setvelocity) | callable | G:S, R:S |  |
| [`Spring.MoveCtrl.SetWindFactor`](../namespaces/spring-movectrl.md#fn-spring-movectrl-setwindfactor) | callable | G:S, R:S |  |
| [`Spring.PauseDollyCamera`](../unsynced-control/spring-01.md#fn-spring-pausedollycamera) | callable | G:S, G:U, R:S, R:U, UI | Pause Dolly Camera |
| [`Spring.PauseSoundStream`](../unsynced-control/spring-01.md#fn-spring-pausesoundstream) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Pause any SoundStream currently running. |
| [`Spring.Ping`](../unsynced-control/spring-01.md#fn-spring-ping) | callable | G:S, G:U, R:S, R:U, UI | Send a ping request to the server |
| [`Spring.PlaySoundFile`](../unsynced-control/spring-01.md#fn-spring-playsoundfile) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Spring.PlaySoundStream`](../unsynced-control/spring-01.md#fn-spring-playsoundstream) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Allows to play an Ogg Vorbis (.OGG) and mp3 compressed sound file. |
| [`Spring.Pos2BuildPos`](../synced-read/spring-04.md#fn-spring-pos2buildpos) | callable | G:S, G:U, R:S, R:U, UI | Snaps a position to the building grid |
| [`Spring.PreloadFeatureDefModel`](../unsynced-control/spring-01.md#fn-spring-preloadfeaturedefmodel) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.PreloadSoundItem`](../unsynced-control/spring-01.md#fn-spring-preloadsounditem) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.PreloadUnitDefModel`](../unsynced-control/spring-01.md#fn-spring-preloadunitdefmodel) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.Quit`](../unsynced-control/spring-01.md#fn-spring-quit) | callable | G:S, G:U, Menu, R:S, R:U, UI | Closes the application |
| [`Spring.RebuildSmoothMesh`](../synced-control/spring-01.md#fn-spring-rebuildsmoothmesh) | callable | G:S, R:S |  |
| [`Spring.Reload`](../unsynced-control/spring-01.md#fn-spring-reload) | callable | G:S, G:U, Menu, R:S, R:U, UI |  |
| [`Spring.RemoveGrass`](../synced-control/spring-01.md#fn-spring-removegrass) | callable | G:S, R:S |  |
| [`Spring.RemoveObjectDecal`](../synced-control/spring-01.md#fn-spring-removeobjectdecal) | callable | G:S, R:S |  |
| [`Spring.RemoveUnitCmdDesc`](../synced-control/spring-01.md#fn-spring-removeunitcmddesc) | callable | G:S, R:S |  |
| [`Spring.ReplaceMouseCursor`](../unsynced-control/spring-01.md#fn-spring-replacemousecursor) | callable | G:S, G:U, Menu, R:S, R:U, UI | Mass replace all occurrences of the cursor in all CursorCmds. |
| [`Spring.RequestPath`](../synced-read/spring-04.md#fn-spring-requestpath) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.RequestStartPosition`](../unsynced-control/spring-01.md#fn-spring-requeststartposition) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.Restart`](../unsynced-control/spring-01.md#fn-spring-restart) | callable | G:S, G:U, Menu, R:S, R:U, UI |  |
| [`Spring.ResumeDollyCamera`](../unsynced-control/spring-01.md#fn-spring-resumedollycamera) | callable | G:S, G:U, R:S, R:U, UI | Resume Dolly Camera |
| [`Spring.RevertHeightMap`](../synced-control/spring-01.md#fn-spring-revertheightmap) | callable | G:S, R:S | Restore map height at a point in the world. |
| [`Spring.RevertHeightMap` (2)](../synced-control/spring-01.md#fn-spring-revertheightmap-2) | callable | G:S, R:S | Restore map height of a rectangle area in the world. |
| [`Spring.RevertOriginalHeightMap`](../synced-control/spring-01.md#fn-spring-revertoriginalheightmap) | callable | G:S, R:S | Restore original map height at a point in the world. |
| [`Spring.RevertOriginalHeightMap` (2)](../synced-control/spring-01.md#fn-spring-revertoriginalheightmap-2) | callable | G:S, R:S | Restore original map height over a rectangle in the world. |
| [`Spring.RevertSmoothMesh`](../synced-control/spring-01.md#fn-spring-revertsmoothmesh) | callable | G:S, R:S |  |
| [`Spring.RevertSmoothMesh` (2)](../synced-control/spring-01.md#fn-spring-revertsmoothmesh-2) | callable | G:S, R:S |  |
| [`Spring.RunDollyCamera`](../unsynced-control/spring-01.md#fn-spring-rundollycamera) | callable | G:S, G:U, R:S, R:U, UI | Runs Dolly Camera |
| [`Spring.SDLSetTextInputRect`](../unsynced-control/spring-01.md#fn-spring-sdlsettextinputrect) | callable | G:S, G:U, Menu, R:S, R:U, UI |  |
| [`Spring.SDLStartTextInput`](../unsynced-control/spring-01.md#fn-spring-sdlstarttextinput) | callable | G:S, G:U, Menu, R:S, R:U, UI |  |
| [`Spring.SDLStopTextInput`](../unsynced-control/spring-01.md#fn-spring-sdlstoptextinput) | callable | G:S, G:U, Menu, R:S, R:U, UI |  |
| [`Spring.SelectUnit`](../unsynced-control/spring-01.md#fn-spring-selectunit) | callable | G:S, G:U, R:S, R:U, UI | Selects a single unit |
| [`Spring.SelectUnitArray`](../unsynced-control/spring-01.md#fn-spring-selectunitarray) | callable | G:S, G:U, R:S, R:U, UI | Selects multiple units, or appends to selection. Accepts a table with unitIDs as values |
| [`Spring.SelectUnitMap`](../unsynced-control/spring-01.md#fn-spring-selectunitmap) | callable | G:S, G:U, R:S, R:U, UI | Selects multiple units, or appends to selection. Accepts a table with unitIDs as keys |
| [`Spring.SendAllyChat`](../unsynced-control/spring-01.md#fn-spring-sendallychat) | callable | G:S, G:U, R:S, R:U, UI | Sends a chat message to the sender's ally team (if a spectator, to other spectators). |
| [`Spring.SendCommands`](../unsynced-control/spring-01.md#fn-spring-sendcommands) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SendCommands` (2)](../unsynced-control/spring-01.md#fn-spring-sendcommands-2) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SendLuaGaiaMsg`](../unsynced-control/spring-01.md#fn-spring-sendluagaiamsg) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SendLuaMenuMsg`](../unsynced-control/spring-02.md#fn-spring-sendluamenumsg) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SendLuaRulesMsg`](../unsynced-control/spring-02.md#fn-spring-sendluarulesmsg) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SendLuaUIMsg`](../unsynced-control/spring-02.md#fn-spring-sendluauimsg) | callable | G:S, G:U, Menu, R:S, R:U, UI |  |
| [`Spring.SendMessage`](../unsynced-control/spring-02.md#fn-spring-sendmessage) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SendMessageToAllyTeam`](../unsynced-control/spring-02.md#fn-spring-sendmessagetoallyteam) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SendMessageToPlayer`](../unsynced-control/spring-02.md#fn-spring-sendmessagetoplayer) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SendMessageToSpectators`](../unsynced-control/spring-02.md#fn-spring-sendmessagetospectators) | callable | G:S, G:U, R:S, R:U, UI | Send a message to spectators. |
| [`Spring.SendMessageToTeam`](../unsynced-control/spring-02.md#fn-spring-sendmessagetoteam) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SendPrivateChat`](../unsynced-control/spring-02.md#fn-spring-sendprivatechat) | callable | G:S, G:U, R:S, R:U, UI | Sends a private chat message to a specific player ID. |
| [`Spring.SendPublicChat`](../unsynced-control/spring-02.md#fn-spring-sendpublicchat) | callable | G:S, G:U, R:S, R:U, UI | Sends a chat message to everyone (players and spectators). |
| [`Spring.SendSkirmishAIMessage`](../unsynced-control/spring-02.md#fn-spring-sendskirmishaimessage) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SendSpectatorChat`](../unsynced-control/spring-02.md#fn-spring-sendspectatorchat) | callable | G:S, G:U, R:S, R:U, UI | Sends a chat message to spectators. Works even if you're a player. |
| [`Spring.SetActiveCommand`](../unsynced-control/spring-02.md#fn-spring-setactivecommand) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetActiveCommand` (2)](../unsynced-control/spring-02.md#fn-spring-setactivecommand-2) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetAlly`](../synced-control/spring-01.md#fn-spring-setally) | callable | G:S, R:S | Changes the value of the (one-sided) alliance between: firstAllyTeamID -> secondAllyTeamID. |
| [`Spring.SetAllyTeamStartBox`](../synced-control/spring-01.md#fn-spring-setallyteamstartbox) | callable | G:S, R:S | Changes the start box position of an allyTeam. |
| [`Spring.SetAtmosphere`](../unsynced-control/spring-02.md#fn-spring-setatmosphere) | callable | G:S, G:U, R:S, R:U, UI | Set atmosphere parameters |
| [`Spring.SetAutoShowMetal`](../unsynced-control/spring-02.md#fn-spring-setautoshowmetal) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetBoxSelectionByEngine`](../unsynced-control/spring-02.md#fn-spring-setboxselectionbyengine) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetBuildFacing`](../unsynced-control/spring-02.md#fn-spring-setbuildfacing) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetBuildSpacing`](../unsynced-control/spring-02.md#fn-spring-setbuildspacing) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetCameraOffset`](../unsynced-control/spring-02.md#fn-spring-setcameraoffset) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetCameraState`](../unsynced-control/spring-02.md#fn-spring-setcamerastate) | callable | G:S, G:U, R:S, R:U, UI | Set camera state. |
| [`Spring.SetCameraTarget`](../unsynced-control/spring-02.md#fn-spring-setcameratarget) | callable | G:S, G:U, R:S, R:U, UI | For Spring Engine XZ represents horizontal, from north west corner of map and Y vertical, from wa... |
| [`Spring.SetCheatingEnabled`](../synced-control/spring-01.md#fn-spring-setcheatingenabled) | callable | G:S, R:S | Changes whether activating cheats is allowed. |
| [`Spring.SetClipboard`](../unsynced-control/spring-02.md#fn-spring-setclipboard) | callable | G:S, G:U, Menu, R:S, R:U, UI |  |
| [`Spring.SetConfigFloat`](../unsynced-control/spring-02.md#fn-spring-setconfigfloat) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Spring.SetConfigInt`](../unsynced-control/spring-02.md#fn-spring-setconfigint) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Spring.SetConfigString`](../unsynced-control/spring-02.md#fn-spring-setconfigstring) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Spring.SetCustomCommandDrawData`](../unsynced-control/spring-02.md#fn-spring-setcustomcommanddrawdata) | callable | G:S, G:U, R:S, R:U, UI | Register your custom cmd so it gets visible in the unit's cmd queue |
| [`Spring.SetCustomPaletteColor`](../unsynced-control/spring-02.md#fn-spring-setcustompalettecolor) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetDollyCameraCurve`](../unsynced-control/spring-02.md#fn-spring-setdollycameracurve) | callable | G:S, G:U, R:S, R:U, UI | Sets Dolly Camera movement Curve |
| [`Spring.SetDollyCameraLookCurve`](../unsynced-control/spring-02.md#fn-spring-setdollycameralookcurve) | callable | G:S, G:U, R:S, R:U, UI | Sets Dolly Camera Look Curve |
| [`Spring.SetDollyCameraLookPosition`](../unsynced-control/spring-02.md#fn-spring-setdollycameralookposition) | callable | G:S, G:U, R:S, R:U, UI | Sets Dolly Camera Look Position |
| [`Spring.SetDollyCameraLookUnit`](../unsynced-control/spring-02.md#fn-spring-setdollycameralookunit) | callable | G:S, G:U, R:S, R:U, UI | Sets target unit for Dolly Camera to look towards |
| [`Spring.SetDollyCameraMode`](../unsynced-control/spring-02.md#fn-spring-setdollycameramode) | callable | G:S, G:U, R:S, R:U, UI | Sets Dolly Camera movement mode |
| [`Spring.SetDollyCameraPosition`](../unsynced-control/spring-02.md#fn-spring-setdollycameraposition) | callable | G:S, G:U, R:S, R:U, UI | Sets Dolly Camera Position |
| [`Spring.SetDollyCameraRelativeMode`](../unsynced-control/spring-02.md#fn-spring-setdollycamerarelativemode) | callable | G:S, G:U, R:S, R:U, UI | Sets Dolly Camera movement curve to world relative or look target relative |
| [`Spring.SetDrawGround`](../unsynced-control/spring-02.md#fn-spring-setdrawground) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetDrawGroundDeferred`](../unsynced-control/spring-02.md#fn-spring-setdrawgrounddeferred) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetDrawModelsDeferred`](../unsynced-control/spring-02.md#fn-spring-setdrawmodelsdeferred) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetDrawSelectionInfo`](../unsynced-control/spring-02.md#fn-spring-setdrawselectioninfo) | callable | G:S, G:U, R:S, R:U, UI | Disables the "Selected Units x" box in the GUI. |
| [`Spring.SetDrawSky`](../unsynced-control/spring-02.md#fn-spring-setdrawsky) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetDrawWater`](../unsynced-control/spring-02.md#fn-spring-setdrawwater) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetEngineBuildSquareRendering`](../unsynced-control/spring-02.md#fn-spring-setenginebuildsquarerendering) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetExperienceGrade`](../synced-control/spring-01.md#fn-spring-setexperiencegrade) | callable | G:S, R:S | Defines how often `Callins.UnitExperience` will be called. |
| [`Spring.SetFactoryBuggerOff`](../synced-control/spring-01.md#fn-spring-setfactorybuggeroff) | callable | G:S, R:S |  |
| [`Spring.SetFeatureAlwaysUpdateMatrix`](../unsynced-control/spring-02.md#fn-spring-setfeaturealwaysupdatematrix) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetFeatureAlwaysVisible`](../synced-control/spring-01.md#fn-spring-setfeaturealwaysvisible) | callable | G:S, R:S |  |
| [`Spring.SetFeatureBlocking`](../synced-control/spring-01.md#fn-spring-setfeatureblocking) | callable | G:S, R:S |  |
| [`Spring.SetFeatureCollisionVolumeData`](../synced-control/spring-01.md#fn-spring-setfeaturecollisionvolumedata) | callable | G:S, R:S |  |
| [`Spring.SetFeatureDirection`](../synced-control/spring-01.md#fn-spring-setfeaturedirection) | callable | G:S, R:S |  |
| [`Spring.SetFeatureDirection` (2)](../synced-control/spring-01.md#fn-spring-setfeaturedirection-2) | callable | G:S, R:S |  |
| [`Spring.SetFeatureEngineDrawMask`](../unsynced-control/spring-02.md#fn-spring-setfeatureenginedrawmask) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetFeatureFade`](../unsynced-control/spring-02.md#fn-spring-setfeaturefade) | callable | G:S, G:U, R:S, R:U, UI | Control whether a feature will fade or not when zoomed out. |
| [`Spring.SetFeatureFireTime`](../synced-control/spring-02.md#fn-spring-setfeaturefiretime) | callable | G:S, R:S | Set the fire timer for a feature. |
| [`Spring.SetFeatureHeadingAndUpDir`](../synced-control/spring-02.md#fn-spring-setfeatureheadingandupdir) | callable | G:S, R:S |  |
| [`Spring.SetFeatureHealth`](../synced-control/spring-02.md#fn-spring-setfeaturehealth) | callable | G:S, R:S |  |
| [`Spring.SetFeatureMass`](../synced-control/spring-02.md#fn-spring-setfeaturemass) | callable | G:S, R:S |  |
| [`Spring.SetFeatureMaxHealth`](../synced-control/spring-02.md#fn-spring-setfeaturemaxhealth) | callable | G:S, R:S |  |
| [`Spring.SetFeatureMidAndAimPos`](../synced-control/spring-02.md#fn-spring-setfeaturemidandaimpos) | callable | G:S, R:S |  |
| [`Spring.SetFeatureMoveCtrl`](../synced-control/spring-02.md#fn-spring-setfeaturemovectrl) | callable | G:S, R:S | Enable feature movement control. |
| [`Spring.SetFeatureMoveCtrl` (2)](../synced-control/spring-02.md#fn-spring-setfeaturemovectrl-2) | callable | G:S, R:S | Disable feature movement control. |
| [`Spring.SetFeatureNoDraw`](../unsynced-control/spring-02.md#fn-spring-setfeaturenodraw) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetFeatureNoSelect`](../synced-control/spring-02.md#fn-spring-setfeaturenoselect) | callable | G:S, R:S |  |
| [`Spring.SetFeaturePaletteIndex`](../unsynced-control/spring-02.md#fn-spring-setfeaturepaletteindex) | callable | G:S, G:U, R:S, R:U, UI | Sets a custom color for a feature from the palette. Custom assignments are permanent |
| [`Spring.SetFeaturePhysics`](../synced-control/spring-02.md#fn-spring-setfeaturephysics) | callable | G:S, R:S |  |
| [`Spring.SetFeaturePieceCollisionVolumeData`](../synced-control/spring-02.md#fn-spring-setfeaturepiececollisionvolumedata) | callable | G:S, R:S |  |
| [`Spring.SetFeaturePieceMatrix`](../synced-control/spring-02.md#fn-spring-setfeaturepiecematrix) | callable | G:S, R:S | Sets the local (i.e. parent-relative) matrix of the given piece, for a feature. |
| [`Spring.SetFeaturePieceVisible`](../synced-control/spring-02.md#fn-spring-setfeaturepiecevisible) | callable | G:S, R:S |  |
| [`Spring.SetFeaturePosition`](../synced-control/spring-02.md#fn-spring-setfeatureposition) | callable | G:S, R:S |  |
| [`Spring.SetFeatureRadiusAndHeight`](../synced-control/spring-02.md#fn-spring-setfeatureradiusandheight) | callable | G:S, R:S |  |
| [`Spring.SetFeatureReclaim`](../synced-control/spring-02.md#fn-spring-setfeaturereclaim) | callable | G:S, R:S |  |
| [`Spring.SetFeatureReclaimable`](../synced-control/spring-02.md#fn-spring-setfeaturereclaimable) | callable | G:S, R:S |  |
| [`Spring.SetFeatureResources`](../synced-control/spring-02.md#fn-spring-setfeatureresources) | callable | G:S, R:S |  |
| [`Spring.SetFeatureResurrect`](../synced-control/spring-02.md#fn-spring-setfeatureresurrect) | callable | G:S, R:S |  |
| [`Spring.SetFeatureRotation`](../synced-control/spring-02.md#fn-spring-setfeaturerotation) | callable | G:S, R:S |  |
| [`Spring.SetFeatureRulesParam`](../synced-control/spring-02.md#fn-spring-setfeaturerulesparam) | callable | G:S, R:S |  |
| [`Spring.SetFeatureSelectionVolumeData`](../unsynced-control/spring-02.md#fn-spring-setfeatureselectionvolumedata) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetFeatureSmokeTime`](../synced-control/spring-02.md#fn-spring-setfeaturesmoketime) | callable | G:S, R:S | Set the smoke timer for a feature. |
| [`Spring.SetFeatureUseAirLos`](../synced-control/spring-02.md#fn-spring-setfeatureuseairlos) | callable | G:S, R:S |  |
| [`Spring.SetFeatureVelocity`](../synced-control/spring-02.md#fn-spring-setfeaturevelocity) | callable | G:S, R:S | Set the velocity of a Feature |
| [`Spring.SetGameRulesParam`](../synced-control/spring-02.md#fn-spring-setgamerulesparam) | callable | G:S, R:S |  |
| [`Spring.SetGlobalLos`](../synced-control/spring-02.md#fn-spring-setgloballos) | callable | G:S, R:S | Changes access to global line of sight for a team and its allies. |
| [`Spring.SetGodMode`](../synced-control/spring-02.md#fn-spring-setgodmode) | callable | G:S, R:S | Toggles 'god mode', i.e. whether control of teams other than one's own is allowed. |
| [`Spring.SetGroundDecalAlpha`](../unsynced-control/spring-02.md#fn-spring-setgrounddecalalpha) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetGroundDecalCreationFrame`](../unsynced-control/spring-02.md#fn-spring-setgrounddecalcreationframe) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetGroundDecalGlowParams`](../unsynced-control/spring-02.md#fn-spring-setgrounddecalglowparams) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetGroundDecalMisc`](../unsynced-control/spring-02.md#fn-spring-setgrounddecalmisc) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetGroundDecalNormal`](../unsynced-control/spring-02.md#fn-spring-setgrounddecalnormal) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetGroundDecalPosAndDims`](../unsynced-control/spring-02.md#fn-spring-setgrounddecalposanddims) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetGroundDecalQuadPosAndHeight`](../unsynced-control/spring-02.md#fn-spring-setgrounddecalquadposandheight) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetGroundDecalRotation`](../unsynced-control/spring-02.md#fn-spring-setgrounddecalrotation) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetGroundDecalTexture`](../unsynced-control/spring-02.md#fn-spring-setgrounddecaltexture) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetGroundDecalTextureParams`](../unsynced-control/spring-03.md#fn-spring-setgrounddecaltextureparams) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetGroundDecalTint`](../unsynced-control/spring-03.md#fn-spring-setgrounddecaltint) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetGroundDecalUserData`](../unsynced-control/spring-03.md#fn-spring-setgrounddecaluserdata) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetHeightMap`](../synced-control/spring-02.md#fn-spring-setheightmap) | callable | G:S, R:S |  |
| [`Spring.SetHeightMapFunc`](../synced-control/spring-02.md#fn-spring-setheightmapfunc) | callable | G:S, R:S |  |
| [`Spring.SetLastMessagePosition`](../unsynced-control/spring-03.md#fn-spring-setlastmessageposition) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetLogSectionFilterLevel`](../unsynced-control/spring-03.md#fn-spring-setlogsectionfilterlevel) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Spring.SetLosViewColors`](../unsynced-control/spring-03.md#fn-spring-setlosviewcolors) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetMapLightTrackingState`](../unsynced-control/spring-03.md#fn-spring-setmaplighttrackingstate) | callable | G:S, G:U, R:S, R:U, UI | Set a map-illuminating light to start/stop tracking the position of a moving object (unit or proj... |
| [`Spring.SetMapRenderingParams`](../unsynced-control/spring-03.md#fn-spring-setmaprenderingparams) | callable | G:S, G:U, R:S, R:U, UI | Allows to change map rendering params at runtime. |
| [`Spring.SetMapShader`](../unsynced-control/spring-03.md#fn-spring-setmapshader) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetMapShadingTexture`](../unsynced-control/spring-03.md#fn-spring-setmapshadingtexture) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetMapSquareTerrainType`](../synced-control/spring-02.md#fn-spring-setmapsquareterraintype) | callable | G:S, R:S |  |
| [`Spring.SetMapSquareTexture`](../unsynced-control/spring-03.md#fn-spring-setmapsquaretexture) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetMetalAmount`](../synced-control/spring-02.md#fn-spring-setmetalamount) | callable | G:S, R:S | Sets the amount of metal on a single square. |
| [`Spring.SetMiniMapRotation`](../unsynced-control/spring-03.md#fn-spring-setminimaprotation) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetModelLightTrackingState`](../unsynced-control/spring-03.md#fn-spring-setmodellighttrackingstate) | callable | G:S, G:U, R:S, R:U, UI | Set a model-illuminating light to start/stop tracking the position of a moving object (unit or pr... |
| [`Spring.SetMouseCursor`](../unsynced-control/spring-03.md#fn-spring-setmousecursor) | callable | G:S, G:U, Menu, R:S, R:U, UI |  |
| [`Spring.SetNanoProjectileParams`](../unsynced-control/spring-03.md#fn-spring-setnanoprojectileparams) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetNoPause`](../synced-control/spring-02.md#fn-spring-setnopause) | callable | G:S, R:S |  |
| [`Spring.SetOriginalHeightMap`](../synced-control/spring-02.md#fn-spring-setoriginalheightmap) | callable | G:S, R:S |  |
| [`Spring.SetOriginalHeightMapFunc`](../synced-control/spring-02.md#fn-spring-setoriginalheightmapfunc) | callable | G:S, R:S |  |
| [`Spring.SetPathNodeCost`](../synced-read/spring-04.md#fn-spring-setpathnodecost) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetPathNodeCosts`](../synced-read/spring-04.md#fn-spring-setpathnodecosts) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetPieceProjectileParams`](../synced-control/spring-02.md#fn-spring-setpieceprojectileparams) | callable | G:S, R:S | Set piece projectile params |
| [`Spring.SetPlayerReadyState`](../synced-control/spring-02.md#fn-spring-setplayerreadystate) | callable | G:S, R:S | Set the ready state of a player. |
| [`Spring.SetPlayerRulesParam`](../synced-control/spring-02.md#fn-spring-setplayerrulesparam) | callable | G:S, R:S |  |
| [`Spring.SetProjectileAlwaysVisible`](../synced-control/spring-02.md#fn-spring-setprojectilealwaysvisible) | callable | G:S, R:S |  |
| [`Spring.SetProjectileCEG`](../synced-control/spring-02.md#fn-spring-setprojectileceg) | callable | G:S, R:S |  |
| [`Spring.SetProjectileCollision`](../synced-control/spring-02.md#fn-spring-setprojectilecollision) | callable | G:S, R:S |  |
| [`Spring.SetProjectileDamages`](../synced-control/spring-02.md#fn-spring-setprojectiledamages) | callable | G:S, R:S |  |
| [`Spring.SetProjectileGravity`](../synced-control/spring-02.md#fn-spring-setprojectilegravity) | callable | G:S, R:S |  |
| [`Spring.SetProjectileIgnoreTrackingError`](../synced-control/spring-02.md#fn-spring-setprojectileignoretrackingerror) | callable | G:S, R:S |  |
| [`Spring.SetProjectileIsIntercepted`](../synced-control/spring-02.md#fn-spring-setprojectileisintercepted) | callable | G:S, R:S |  |
| [`Spring.SetProjectileMoveControl`](../synced-control/spring-02.md#fn-spring-setprojectilemovecontrol) | callable | G:S, R:S | Set whether engine should process position and speed for a projectile |
| [`Spring.SetProjectilePosition`](../synced-control/spring-02.md#fn-spring-setprojectileposition) | callable | G:S, R:S | Set the position of a projectile |
| [`Spring.SetProjectileSpinAngle`](../synced-control/spring-02.md#fn-spring-setprojectilespinangle) | callable | G:S, R:S |  |
| [`Spring.SetProjectileSpinSpeed`](../synced-control/spring-02.md#fn-spring-setprojectilespinspeed) | callable | G:S, R:S |  |
| [`Spring.SetProjectileSpinVec`](../synced-control/spring-02.md#fn-spring-setprojectilespinvec) | callable | G:S, R:S |  |
| [`Spring.SetProjectileTarget`](../synced-control/spring-02.md#fn-spring-setprojectiletarget) | callable | G:S, R:S | Set projectile target (object) |
| [`Spring.SetProjectileTarget` (2)](../synced-control/spring-02.md#fn-spring-setprojectiletarget-2) | callable | G:S, R:S | Set projectile target (position) |
| [`Spring.SetProjectileTimeToLive`](../synced-control/spring-02.md#fn-spring-setprojectiletimetolive) | callable | G:S, R:S | Set Time To Live for a projectile |
| [`Spring.SetProjectileUseAirLos`](../synced-control/spring-02.md#fn-spring-setprojectileuseairlos) | callable | G:S, R:S |  |
| [`Spring.SetProjectileVelocity`](../synced-control/spring-02.md#fn-spring-setprojectilevelocity) | callable | G:S, R:S | Set the velocity of a projectile |
| [`Spring.SetRadarErrorParams`](../synced-control/spring-02.md#fn-spring-setradarerrorparams) | callable | G:S, R:S |  |
| [`Spring.SetShareLevel`](../unsynced-control/spring-03.md#fn-spring-setsharelevel) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetShockFrontFactors`](../unsynced-control/spring-03.md#fn-spring-setshockfrontfactors) | callable | UI |  |
| [`Spring.SetSkyBoxTexture`](../unsynced-control/spring-03.md#fn-spring-setskyboxtexture) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetSmoothMesh`](../synced-control/spring-02.md#fn-spring-setsmoothmesh) | callable | G:S, R:S | Can only be called in `Spring.SetSmoothMeshFunc`. |
| [`Spring.SetSmoothMeshFunc`](../synced-control/spring-02.md#fn-spring-setsmoothmeshfunc) | callable | G:S, R:S |  |
| [`Spring.SetSoundEffectParams`](../unsynced-control/spring-03.md#fn-spring-setsoundeffectparams) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Spring.SetSoundStreamVolume`](../unsynced-control/spring-03.md#fn-spring-setsoundstreamvolume) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Set volume for SoundStream |
| [`Spring.SetSquareBuildingMask`](../synced-control/spring-02.md#fn-spring-setsquarebuildingmask) | callable | G:S, R:S | See also buildingMask unitdef tag. |
| [`Spring.SetSunDirection`](../unsynced-control/spring-03.md#fn-spring-setsundirection) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetSunLighting`](../unsynced-control/spring-03.md#fn-spring-setsunlighting) | callable | G:S, G:U, R:S, R:U, UI | Modify sun lighting parameters. |
| [`Spring.SetTeamColor`](../unsynced-control/spring-03.md#fn-spring-setteamcolor) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetTeamResource`](../synced-control/spring-02.md#fn-spring-setteamresource) | callable | G:S, R:S |  |
| [`Spring.SetTeamRulesParam`](../synced-control/spring-02.md#fn-spring-setteamrulesparam) | callable | G:S, R:S |  |
| [`Spring.SetTeamShareLevel`](../synced-control/spring-02.md#fn-spring-setteamsharelevel) | callable | G:S, R:S | Changes the resource amount for a team beyond which resources aren't stored but transferred to ot... |
| [`Spring.SetTeamStartPosition`](../synced-control/spring-02.md#fn-spring-setteamstartposition) | callable | G:S, R:S | Set the starting position of a team. |
| [`Spring.SetTerrainTypeData`](../synced-control/spring-02.md#fn-spring-setterraintypedata) | callable | G:S, R:S |  |
| [`Spring.SetTidal`](../synced-control/spring-02.md#fn-spring-settidal) | callable | G:S, R:S | Set tidal strength |
| [`Spring.SetUnitAlwaysUpdateMatrix`](../unsynced-control/spring-03.md#fn-spring-setunitalwaysupdatematrix) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitAlwaysVisible`](../synced-control/spring-02.md#fn-spring-setunitalwaysvisible) | callable | G:S, R:S |  |
| [`Spring.SetUnitArmored`](../synced-control/spring-02.md#fn-spring-setunitarmored) | callable | G:S, R:S |  |
| [`Spring.SetUnitBlocking`](../synced-control/spring-02.md#fn-spring-setunitblocking) | callable | G:S, R:S |  |
| [`Spring.SetUnitBuildeeRadius`](../synced-control/spring-02.md#fn-spring-setunitbuildeeradius) | callable | G:S, R:S |  |
| [`Spring.SetUnitBuildParams`](../synced-control/spring-02.md#fn-spring-setunitbuildparams) | callable | G:S, R:S |  |
| [`Spring.SetUnitBuildSpeed`](../synced-control/spring-02.md#fn-spring-setunitbuildspeed) | callable | G:S, R:S |  |
| [`Spring.SetUnitCloak`](../synced-control/spring-02.md#fn-spring-setunitcloak) | callable | G:S, R:S |  |
| [`Spring.SetUnitCollisionVolumeData`](../synced-control/spring-02.md#fn-spring-setunitcollisionvolumedata) | callable | G:S, R:S | ```cpp |
| [`Spring.SetUnitCosts`](../synced-control/spring-02.md#fn-spring-setunitcosts) | callable | G:S, R:S |  |
| [`Spring.SetUnitCrashing`](../synced-control/spring-02.md#fn-spring-setunitcrashing) | callable | G:S, R:S |  |
| [`Spring.SetUnitDefIcon`](../unsynced-control/spring-03.md#fn-spring-setunitdeficon) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitDefImage`](../unsynced-control/spring-03.md#fn-spring-setunitdefimage) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitDirection`](../synced-control/spring-02.md#fn-spring-setunitdirection) | callable | G:S, R:S |  |
| [`Spring.SetUnitDirection` (2)](../synced-control/spring-02.md#fn-spring-setunitdirection-2) | callable | G:S, R:S |  |
| [`Spring.SetUnitEngineDrawMask`](../unsynced-control/spring-03.md#fn-spring-setunitenginedrawmask) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitExperience`](../synced-control/spring-03.md#fn-spring-setunitexperience) | callable | G:S, R:S |  |
| [`Spring.SetUnitFlanking`](../synced-control/spring-03.md#fn-spring-setunitflanking) | callable | G:S, R:S |  |
| [`Spring.SetUnitFuel`](../synced-control/spring-03.md#fn-spring-setunitfuel) | callable | G:S, R:S |  |
| [`Spring.SetUnitGroup`](../unsynced-control/spring-03.md#fn-spring-setunitgroup) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitHarvestStorage`](../synced-control/spring-03.md#fn-spring-setunitharveststorage) | callable | G:S, R:S | See also harvestStorage UnitDef tag. |
| [`Spring.SetUnitHeadingAndUpDir`](../synced-control/spring-03.md#fn-spring-setunitheadingandupdir) | callable | G:S, R:S |  |
| [`Spring.SetUnitHealth`](../synced-control/spring-03.md#fn-spring-setunithealth) | callable | G:S, R:S |  |
| [`Spring.SetUnitIcon`](../unsynced-control/spring-03.md#fn-spring-setuniticon) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitIconDraw`](../unsynced-control/spring-03.md#fn-spring-setuniticondraw) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitLandGoal`](../synced-control/spring-03.md#fn-spring-setunitlandgoal) | callable | G:S, R:S | Used in conjunction with Spring.UnitAttach et al. to re-implement old airbase & fuel system in Lua. |
| [`Spring.SetUnitLeavesGhost`](../synced-control/spring-03.md#fn-spring-setunitleavesghost) | callable | G:S, R:S | Set whether unit leaves static radar ghosts. |
| [`Spring.SetUnitLeaveTracks`](../unsynced-control/spring-03.md#fn-spring-setunitleavetracks) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitLoadingTransport`](../synced-control/spring-03.md#fn-spring-setunitloadingtransport) | callable | G:S, R:S | Disables collisions between the two units to allow colvol intersection during the approach. |
| [`Spring.SetUnitLosMask`](../synced-control/spring-03.md#fn-spring-setunitlosmask) | callable | G:S, R:S | Set visibility status mask for a unit and team |
| [`Spring.SetUnitLosState`](../synced-control/spring-03.md#fn-spring-setunitlosstate) | callable | G:S, R:S | Set current visibility status for a unit and team |
| [`Spring.SetUnitMass`](../synced-control/spring-03.md#fn-spring-setunitmass) | callable | G:S, R:S |  |
| [`Spring.SetUnitMaxHealth`](../synced-control/spring-03.md#fn-spring-setunitmaxhealth) | callable | G:S, R:S |  |
| [`Spring.SetUnitMaxRange`](../synced-control/spring-03.md#fn-spring-setunitmaxrange) | callable | G:S, R:S |  |
| [`Spring.SetUnitMetalExtraction`](../synced-control/spring-03.md#fn-spring-setunitmetalextraction) | callable | G:S, R:S |  |
| [`Spring.SetUnitMidAndAimPos`](../synced-control/spring-03.md#fn-spring-setunitmidandaimpos) | callable | G:S, R:S |  |
| [`Spring.SetUnitMoveGoal`](../synced-control/spring-03.md#fn-spring-setunitmovegoal) | callable | G:S, R:S | Used by default commands to get in build-, attackrange etc. |
| [`Spring.SetUnitNanoPieces`](../synced-control/spring-03.md#fn-spring-setunitnanopieces) | callable | G:S, R:S |  |
| [`Spring.SetUnitNeutral`](../synced-control/spring-03.md#fn-spring-setunitneutral) | callable | G:S, R:S |  |
| [`Spring.SetUnitNoDraw`](../unsynced-control/spring-03.md#fn-spring-setunitnodraw) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitNoGroup`](../unsynced-control/spring-03.md#fn-spring-setunitnogroup) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitNoMinimap`](../unsynced-control/spring-03.md#fn-spring-setunitnominimap) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitNoSelect`](../unsynced-control/spring-03.md#fn-spring-setunitnoselect) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitPaletteIndex`](../unsynced-control/spring-03.md#fn-spring-setunitpaletteindex) | callable | G:S, G:U, R:S, R:U, UI | Sets a custom color for a unit from the palette. Custom assignments are permanent |
| [`Spring.SetUnitPhysicalStateBit`](../synced-control/spring-03.md#fn-spring-setunitphysicalstatebit) | callable | G:S, R:S |  |
| [`Spring.SetUnitPhysics`](../synced-control/spring-03.md#fn-spring-setunitphysics) | callable | G:S, R:S |  |
| [`Spring.SetUnitPieceCollisionVolumeData`](../synced-control/spring-03.md#fn-spring-setunitpiececollisionvolumedata) | callable | G:S, R:S |  |
| [`Spring.SetUnitPieceMatrix`](../synced-control/spring-03.md#fn-spring-setunitpiecematrix) | callable | G:S, R:S | Sets the local (i.e. parent-relative) matrix of the given piece. |
| [`Spring.SetUnitPieceParent`](../synced-control/spring-03.md#fn-spring-setunitpieceparent) | callable | G:S, R:S | Changes the pieces hierarchy of a unit by attaching a piece to a new parent. |
| [`Spring.SetUnitPieceVisible`](../synced-control/spring-03.md#fn-spring-setunitpiecevisible) | callable | G:S, R:S |  |
| [`Spring.SetUnitPosErrorParams`](../synced-control/spring-03.md#fn-spring-setunitposerrorparams) | callable | G:S, R:S | Sets a unit's radar wobble |
| [`Spring.SetUnitPosition`](../synced-control/spring-03.md#fn-spring-setunitposition) | callable | G:S, R:S | Set unit position (2D) |
| [`Spring.SetUnitPosition` (2)](../synced-control/spring-03.md#fn-spring-setunitposition-2) | callable | G:S, R:S | Set unit position (3D) |
| [`Spring.SetUnitRadiusAndHeight`](../synced-control/spring-03.md#fn-spring-setunitradiusandheight) | callable | G:S, R:S |  |
| [`Spring.SetUnitReclaimable`](../synced-control/spring-03.md#fn-spring-setunitreclaimable) | callable | G:S, R:S |  |
| [`Spring.SetUnitResourcing`](../synced-control/spring-03.md#fn-spring-setunitresourcing) | callable | G:S, R:S |  |
| [`Spring.SetUnitResourcing` (2)](../synced-control/spring-03.md#fn-spring-setunitresourcing-2) | callable | G:S, R:S |  |
| [`Spring.SetUnitRotation`](../synced-control/spring-03.md#fn-spring-setunitrotation) | callable | G:S, R:S |  |
| [`Spring.SetUnitRulesParam`](../synced-control/spring-03.md#fn-spring-setunitrulesparam) | callable | G:S, R:S |  |
| [`Spring.SetUnitSeismicSignature`](../synced-control/spring-03.md#fn-spring-setunitseismicsignature) | callable | G:S, R:S |  |
| [`Spring.SetUnitSelectionVolumeData`](../unsynced-control/spring-03.md#fn-spring-setunitselectionvolumedata) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetUnitSelfDTime`](../synced-control/spring-03.md#fn-spring-setunitselfdtime) | callable | G:S, R:S | Start, restart or cancel a unit's self-destruct countdown, whether or not its unit def has `canSe... |
| [`Spring.SetUnitSensorRadius`](../synced-control/spring-03.md#fn-spring-setunitsensorradius) | callable | G:S, R:S |  |
| [`Spring.SetUnitShieldRechargeDelay`](../synced-control/spring-03.md#fn-spring-setunitshieldrechargedelay) | callable | G:S, R:S |  |
| [`Spring.SetUnitShieldState`](../synced-control/spring-03.md#fn-spring-setunitshieldstate) | callable | G:S, R:S |  |
| [`Spring.SetUnitSonarStealth`](../synced-control/spring-03.md#fn-spring-setunitsonarstealth) | callable | G:S, R:S |  |
| [`Spring.SetUnitStealth`](../synced-control/spring-03.md#fn-spring-setunitstealth) | callable | G:S, R:S |  |
| [`Spring.SetUnitStockpile`](../synced-control/spring-03.md#fn-spring-setunitstockpile) | callable | G:S, R:S |  |
| [`Spring.SetUnitStorage`](../synced-control/spring-03.md#fn-spring-setunitstorage) | callable | G:S, R:S |  |
| [`Spring.SetUnitStorage` (2)](../synced-control/spring-03.md#fn-spring-setunitstorage-2) | callable | G:S, R:S |  |
| [`Spring.SetUnitTarget`](../synced-control/spring-03.md#fn-spring-setunittarget) | callable | G:S, R:S | Defines a unit's target. |
| [`Spring.SetUnitTarget` (2)](../synced-control/spring-03.md#fn-spring-setunittarget-2) | callable | G:S, R:S |  |
| [`Spring.SetUnitTooltip`](../synced-control/spring-03.md#fn-spring-setunittooltip) | callable | G:S, R:S |  |
| [`Spring.SetUnitTravel`](../synced-control/spring-03.md#fn-spring-setunittravel) | callable | G:S, R:S |  |
| [`Spring.SetUnitUseAirLos`](../synced-control/spring-03.md#fn-spring-setunituseairlos) | callable | G:S, R:S |  |
| [`Spring.SetUnitUseWeapons`](../synced-control/spring-03.md#fn-spring-setunituseweapons) | callable | G:S, R:S |  |
| [`Spring.SetUnitVelocity`](../synced-control/spring-03.md#fn-spring-setunitvelocity) | callable | G:S, R:S | Set the velocity of a Unit |
| [`Spring.SetUnitWeaponDamages`](../synced-control/spring-03.md#fn-spring-setunitweapondamages) | callable | G:S, R:S |  |
| [`Spring.SetUnitWeaponDamages` (2)](../synced-control/spring-03.md#fn-spring-setunitweapondamages-2) | callable | G:S, R:S |  |
| [`Spring.SetUnitWeaponState`](../synced-control/spring-03.md#fn-spring-setunitweaponstate) | callable | G:S, R:S |  |
| [`Spring.SetUnitWeaponState` (2)](../synced-control/spring-03.md#fn-spring-setunitweaponstate-2) | callable | G:S, R:S |  |
| [`Spring.SetVideoCapturingMode`](../unsynced-control/spring-03.md#fn-spring-setvideocapturingmode) | callable | G:S, G:U, R:S, R:U, UI | This doesn't actually record the game in any way, it just regulates the framerate and interpolati... |
| [`Spring.SetVideoCapturingTimeOffset`](../unsynced-control/spring-03.md#fn-spring-setvideocapturingtimeoffset) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.SetWaterParams`](../unsynced-control/spring-03.md#fn-spring-setwaterparams) | callable | G:S, G:U, R:S, R:U, UI | Does not need cheating enabled. |
| [`Spring.SetWind`](../synced-control/spring-03.md#fn-spring-setwind) | callable | G:S, R:S | Set wind strength |
| [`Spring.SetWindowGeometry`](../unsynced-control/spring-03.md#fn-spring-setwindowgeometry) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`Spring.SetWindowMaximized`](../unsynced-control/spring-03.md#fn-spring-setwindowmaximized) | callable | G:S, G:U, Intro, R:S, R:U, UI | Does nothing and returns false when the engine was started with `--background-window`. |
| [`Spring.SetWindowMinimized`](../unsynced-control/spring-03.md#fn-spring-setwindowminimized) | callable | G:S, G:U, Intro, R:S, R:U, UI | Does nothing and returns false when the engine was started with `--background-window`. |
| [`Spring.SetWMCaption`](../unsynced-control/spring-03.md#fn-spring-setwmcaption) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Set the window title for the process |
| [`Spring.SetWMIcon`](../unsynced-control/spring-03.md#fn-spring-setwmicon) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Sets the icon for the process which is seen in the OS task-bar and other places (default: spring-... |
| [`Spring.ShareResources`](../unsynced-control/spring-03.md#fn-spring-shareresources) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.ShareResources` (2)](../unsynced-control/spring-03.md#fn-spring-shareresources-2) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.ShareTeamResource`](../synced-control/spring-03.md#fn-spring-shareteamresource) | callable | G:S, R:S | Transfers resources between two teams. |
| [`Spring.SolveNURBSCurve`](../unsynced-read/spring-03.md#fn-spring-solvenurbscurve) | callable | G:U, R:U, UI |  |
| [`Spring.SpawnCEG`](../synced-control/spring-03.md#fn-spring-spawnceg) | callable | G:S, R:S |  |
| [`Spring.SpawnExplosion`](../synced-control/spring-03.md#fn-spring-spawnexplosion) | callable | G:S, R:S |  |
| [`Spring.SpawnProjectile`](../synced-control/spring-03.md#fn-spring-spawnprojectile) | callable | G:S, R:S |  |
| [`Spring.SpawnSFX`](../synced-control/spring-03.md#fn-spring-spawnsfx) | callable | G:S, R:S | Equal to the UnitScript versions of EmitSFX, but takes position and direction arguments (in eithe... |
| [`Spring.Start`](../unsynced-control/spring-03.md#fn-spring-start) | callable | G:S, G:U, Menu, R:S, R:U, UI | Launches a new Spring instance without terminating the existing one. |
| [`Spring.StopSoundByFilename`](../unsynced-control/spring-03.md#fn-spring-stopsoundbyfilename) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Stops every playing instance of a sound started with `Spring.PlaySoundFile`. |
| [`Spring.StopSoundStream`](../unsynced-control/spring-03.md#fn-spring-stopsoundstream) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Terminates any SoundStream currently running. |
| [`Spring.TestBuildOrder`](../synced-read/spring-04.md#fn-spring-testbuildorder) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.TestBuildOrderOverlap`](../synced-read/spring-04.md#fn-spring-testbuildorderoverlap) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.TestDisplayTransforms`](../unsynced-read/spring-03.md#fn-spring-testdisplaytransforms) | callable | G:U, R:U, UI | Runs a 0..64 brightness ramp through every display curve on the GPU and compares it with the CPU ... |
| [`Spring.TestMoveOrder`](../synced-read/spring-04.md#fn-spring-testmoveorder) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.TraceRayBetweenPositions`](../synced-read/spring-04.md#fn-spring-traceraybetweenpositions) | callable | G:S, G:U, R:S, R:U, UI | Traces a ray between two positions |
| [`Spring.TraceRayGroundBetweenPositions`](../synced-read/spring-04.md#fn-spring-traceraygroundbetweenpositions) | callable | G:S, G:U, R:S, R:U, UI | Checks for a ground collision between two positions |
| [`Spring.TraceRayGroundInDirection`](../synced-read/spring-04.md#fn-spring-traceraygroundindirection) | callable | G:S, G:U, R:S, R:U, UI | Checks for a ground collision in given direction |
| [`Spring.TraceRayInDirection`](../synced-read/spring-04.md#fn-spring-tracerayindirection) | callable | G:S, G:U, R:S, R:U, UI | Traces a ray from a position in a direction |
| [`Spring.TraceScreenRay`](../unsynced-read/spring-03.md#fn-spring-tracescreenray) | callable | G:U, R:U, UI | Get information about a ray traced from screen to world position |
| [`Spring.TransferFeature`](../synced-control/spring-03.md#fn-spring-transferfeature) | callable | G:S, R:S | Feature Control |
| [`Spring.TransferTeamMaxUnits`](../synced-control/spring-03.md#fn-spring-transferteammaxunits) | callable | G:S, R:S | Transfer capacity of units from one team to another |
| [`Spring.TransferUnit`](../synced-control/spring-03.md#fn-spring-transferunit) | callable | G:S, R:S |  |
| [`Spring.UnbindAll`](../unsynced-control/spring-03.md#fn-spring-unbindall) | callable | G:S, G:U, R:S, R:U, UI | Completely unbinds all key bindings without setting fallback bootstrap keys. |
| [`Spring.UnitAttach`](../synced-control/spring-03.md#fn-spring-unitattach) | callable | G:S, R:S |  |
| [`Spring.UnitDetach`](../synced-control/spring-03.md#fn-spring-unitdetach) | callable | G:S, R:S |  |
| [`Spring.UnitDetachFromAir`](../synced-control/spring-03.md#fn-spring-unitdetachfromair) | callable | G:S, R:S |  |
| [`Spring.UnitFinishCommand`](../synced-control/spring-03.md#fn-spring-unitfinishcommand) | callable | G:S, R:S |  |
| [`Spring.UnitIconGetDraw`](../unsynced-read/spring-03.md#fn-spring-uniticongetdraw) | callable | G:U, R:U, UI |  |
| [`Spring.UnitIconSetDraw`](../unsynced-control/spring-03.md#fn-spring-uniticonsetdraw) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.UnitRendering.ClearDeferredMaterialUniform`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-cleardeferredmaterialuniform) | callable | R:U |  |
| [`Spring.UnitRendering.ClearForwardMaterialUniform`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-clearforwardmaterialuniform) | callable | R:U |  |
| [`Spring.UnitRendering.Debug`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-debug) | callable | R:U | Print debug info about the object's material data. |
| [`Spring.UnitRendering.GetLODCount`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-getlodcount) | callable | R:U | Get the number of LOD levels and the current LOD. |
| [`Spring.UnitRendering.GetMaterial`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-getmaterial) | callable | R:U | Get a material reference for a LOD level. |
| [`Spring.UnitRendering.SetDeferredMaterialUniform`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setdeferredmaterialuniform) | callable | R:U |  |
| [`Spring.UnitRendering.SetFeatureLuaDraw`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setfeatureluadraw) | callable | R:U | Enable or disable custom Lua drawing for a feature. |
| [`Spring.UnitRendering.SetForwardMaterialUniform`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setforwardmaterialuniform) | callable | R:U |  |
| [`Spring.UnitRendering.SetLODCount`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setlodcount) | callable | R:U | Set the number of LOD levels. |
| [`Spring.UnitRendering.SetLODDistance`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setloddistance) | callable | R:U | Set the LOD transition distance for a given level (scaled for 45-degree FOV). |
| [`Spring.UnitRendering.SetLODLength`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setlodlength) | callable | R:U | Set the LOD transition length for a given level. |
| [`Spring.UnitRendering.SetMaterial`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setmaterial) | callable | R:U | Set a material for a LOD level. |
| [`Spring.UnitRendering.SetMaterialDisplayLists`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setmaterialdisplaylists) | callable | R:U | Set display lists for a material. |
| [`Spring.UnitRendering.SetMaterialLastLOD`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setmateriallastlod) | callable | R:U | Set the last LOD level that uses a given material. |
| [`Spring.UnitRendering.SetPieceList`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setpiecelist) | callable | R:U | Set a display list for a piece at a given LOD and material. |
| [`Spring.UnitRendering.SetProjectileLuaDraw`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setprojectileluadraw) | callable | R:U | Enable or disable custom Lua drawing for a projectile. |
| [`Spring.UnitRendering.SetUnitLuaDraw`](../namespaces/spring-unitrendering.md#fn-spring-unitrendering-setunitluadraw) | callable | R:U | Enable or disable custom Lua drawing for a unit. |
| [`Spring.UnitScript.AttachUnit`](../namespaces/spring-unitscript.md#fn-spring-unitscript-attachunit) | callable | G:S, R:S | Attach a unit to a piece of another unit. |
| [`Spring.UnitScript.CallAsUnit`](../namespaces/spring-unitscript.md#fn-spring-unitscript-callasunit) | callable | G:S, R:S | Execute a function in the context of a unit's script environment. |
| [`Spring.UnitScript.CreateScript`](../namespaces/spring-unitscript.md#fn-spring-unitscript-createscript) | callable | G:S, R:S | Create a Lua unit script for the given unit, replacing any existing script. |
| [`Spring.UnitScript.DropUnit`](../namespaces/spring-unitscript.md#fn-spring-unitscript-dropunit) | callable | G:S, R:S | Drop a transported unit. |
| [`Spring.UnitScript.EmitSfx`](../namespaces/spring-unitscript.md#fn-spring-unitscript-emitsfx) | callable | G:S, R:S | Emit a special effect at a piece. Must be called from within a UnitScript callin. |
| [`Spring.UnitScript.Explode`](../namespaces/spring-unitscript.md#fn-spring-unitscript-explode) | callable | G:S, R:S | Explode a piece with the given flags. |
| [`Spring.UnitScript.GetActiveUnitID`](../namespaces/spring-unitscript.md#fn-spring-unitscript-getactiveunitid) | callable | G:S, R:S | Get the unit ID of the currently executing unit script. |
| [`Spring.UnitScript.GetPiecePosDir`](../namespaces/spring-unitscript.md#fn-spring-unitscript-getpieceposdir) | callable | G:S, R:S | Get the world-space emit position and direction of a piece. |
| [`Spring.UnitScript.GetPieceRotation`](../namespaces/spring-unitscript.md#fn-spring-unitscript-getpiecerotation) | callable | G:S, R:S | Get the rotation of a piece in radians. |
| [`Spring.UnitScript.GetPieceScale`](../namespaces/spring-unitscript.md#fn-spring-unitscript-getpiecescale) | callable | G:S, R:S | Get the scale factor of a piece. |
| [`Spring.UnitScript.GetPieceTranslation`](../namespaces/spring-unitscript.md#fn-spring-unitscript-getpiecetranslation) | callable | G:S, R:S | Get the local translation of a piece relative to its rest position. |
| [`Spring.UnitScript.GetUnitCOBValue`](../namespaces/spring-unitscript.md#fn-spring-unitscript-getunitcobvalue) | callable | G:S, R:S | Get a COB/script value for a unit (synced gadget API). |
| [`Spring.UnitScript.GetUnitValue`](../namespaces/spring-unitscript.md#fn-spring-unitscript-getunitvalue) | callable | G:S, R:S | Get a COB/script value. Must be called from within a UnitScript callin. |
| [`Spring.UnitScript.IsInMove`](../namespaces/spring-unitscript.md#fn-spring-unitscript-isinmove) | callable | G:S, R:S | Check if a piece is currently moving. |
| [`Spring.UnitScript.IsInScale`](../namespaces/spring-unitscript.md#fn-spring-unitscript-isinscale) | callable | G:S, R:S | Check if a piece is currently scaling. |
| [`Spring.UnitScript.IsInSpin`](../namespaces/spring-unitscript.md#fn-spring-unitscript-isinspin) | callable | G:S, R:S | Check if a piece is currently spinning. |
| [`Spring.UnitScript.IsInTurn`](../namespaces/spring-unitscript.md#fn-spring-unitscript-isinturn) | callable | G:S, R:S | Check if a piece is currently turning. |
| [`Spring.UnitScript.Move`](../namespaces/spring-unitscript.md#fn-spring-unitscript-move) | callable | G:S, R:S | Move a piece along an axis. If speed is 0 or omitted, moves instantly. |
| [`Spring.UnitScript.MultiExplode`](../namespaces/spring-unitscript.md#fn-spring-unitscript-multiexplode) | callable | G:S, R:S |  |
| [`Spring.UnitScript.MultiMove`](../namespaces/spring-unitscript.md#fn-spring-unitscript-multimove) | callable | G:S, R:S |  |
| [`Spring.UnitScript.MultiScale`](../namespaces/spring-unitscript.md#fn-spring-unitscript-multiscale) | callable | G:S, R:S |  |
| [`Spring.UnitScript.MultiSetPieceVisibility`](../namespaces/spring-unitscript.md#fn-spring-unitscript-multisetpiecevisibility) | callable | G:S, R:S |  |
| [`Spring.UnitScript.MultiSpin`](../namespaces/spring-unitscript.md#fn-spring-unitscript-multispin) | callable | G:S, R:S |  |
| [`Spring.UnitScript.MultiStopSpin`](../namespaces/spring-unitscript.md#fn-spring-unitscript-multistopspin) | callable | G:S, R:S |  |
| [`Spring.UnitScript.MultiTurn`](../namespaces/spring-unitscript.md#fn-spring-unitscript-multiturn) | callable | G:S, R:S |  |
| [`Spring.UnitScript.Scale`](../namespaces/spring-unitscript.md#fn-spring-unitscript-scale) | callable | G:S, R:S | Scale a piece. If speed is 0 or omitted, scales instantly. |
| [`Spring.UnitScript.SetDeathScriptFinished`](../namespaces/spring-unitscript.md#fn-spring-unitscript-setdeathscriptfinished) | callable | G:S, R:S | Signal that the Killed callin has finished. Must be called from Killed. |
| [`Spring.UnitScript.SetPieceVisibility`](../namespaces/spring-unitscript.md#fn-spring-unitscript-setpiecevisibility) | callable | G:S, R:S | Set visibility of a piece. Must be called from within a UnitScript callin. |
| [`Spring.UnitScript.SetUnitCOBValue`](../namespaces/spring-unitscript.md#fn-spring-unitscript-setunitcobvalue) | callable | G:S, R:S | Set a COB/script value for a unit (synced gadget API). |
| [`Spring.UnitScript.SetUnitValue`](../namespaces/spring-unitscript.md#fn-spring-unitscript-setunitvalue) | callable | G:S, R:S | Set a COB/script value. Must be called from within a UnitScript callin. |
| [`Spring.UnitScript.ShowFlare`](../namespaces/spring-unitscript.md#fn-spring-unitscript-showflare) | callable | G:S, R:S | Show a flare at a piece. |
| [`Spring.UnitScript.Spin`](../namespaces/spring-unitscript.md#fn-spring-unitscript-spin) | callable | G:S, R:S | Start spinning a piece around an axis. |
| [`Spring.UnitScript.StopSpin`](../namespaces/spring-unitscript.md#fn-spring-unitscript-stopspin) | callable | G:S, R:S | Stop spinning a piece. |
| [`Spring.UnitScript.Turn`](../namespaces/spring-unitscript.md#fn-spring-unitscript-turn) | callable | G:S, R:S | Turn a piece to an angle. If speed is 0 or omitted, turns instantly. |
| [`Spring.UnitScript.UpdateCallIn`](../namespaces/spring-unitscript.md#fn-spring-unitscript-updatecallin) | callable | G:S, R:S | Update or remove a callIn on a unit script. |
| [`Spring.UnitScript.WaitForMove`](../namespaces/spring-unitscript.md#fn-spring-unitscript-waitformove) | callable | G:S, R:S | Check whether the calling thread needs to wait for a move to finish. |
| [`Spring.UnitScript.WaitForScale`](../namespaces/spring-unitscript.md#fn-spring-unitscript-waitforscale) | callable | G:S, R:S | Check whether the calling thread needs to wait for a scale to finish. |
| [`Spring.UnitScript.WaitForTurn`](../namespaces/spring-unitscript.md#fn-spring-unitscript-waitforturn) | callable | G:S, R:S | Check whether the calling thread needs to wait for a turn to finish. |
| [`Spring.UnitWeaponFire`](../synced-control/spring-03.md#fn-spring-unitweaponfire) | callable | G:S, R:S |  |
| [`Spring.UnitWeaponHoldFire`](../synced-control/spring-03.md#fn-spring-unitweaponholdfire) | callable | G:S, R:S |  |
| [`Spring.UpdateMapLight`](../unsynced-control/spring-03.md#fn-spring-updatemaplight) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.UpdateModelLight`](../unsynced-control/spring-03.md#fn-spring-updatemodellight) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.UseTeamResource`](../synced-control/spring-03.md#fn-spring-useteamresource) | callable | G:S, R:S | Consumes metal or energy resources of the specified team. |
| [`Spring.UseTeamResource` (2)](../synced-control/spring-03.md#fn-spring-useteamresource-2) | callable | G:S, R:S | Consumes metal and/or energy resources of the specified team. |
| [`Spring.UseUnitResource`](../synced-control/spring-03.md#fn-spring-useunitresource) | callable | G:S, R:S |  |
| [`Spring.UseUnitResource` (2)](../synced-control/spring-03.md#fn-spring-useunitresource-2) | callable | G:S, R:S |  |
| [`Spring.ValidFeatureID`](../synced-read/spring-04.md#fn-spring-validfeatureid) | callable | G:S, G:U, R:S, R:U, UI |  |
| [`Spring.ValidUnitID`](../synced-read/spring-04.md#fn-spring-validunitid) | callable | G:S, G:U, R:S, R:U, UI | Get whether a unitID is valid |
| [`Spring.WarpMouse`](../unsynced-control/spring-03.md#fn-spring-warpmouse) | callable | G:S, G:U, Menu, R:S, R:U, UI | Does not move the system pointer while the window has no focus and the pointer is |
| [`Spring.WorldToScreenCoords`](../unsynced-read/spring-03.md#fn-spring-worldtoscreencoords) | callable | G:U, R:U, UI |  |
| [`Spring.Yield`](../unsynced-control/spring-03.md#fn-spring-yield) | callable | G:S, G:U, R:S, R:U, UI | Relinquish control of the game loading thread and OpenGL context back to the UI (LuaIntro). |
