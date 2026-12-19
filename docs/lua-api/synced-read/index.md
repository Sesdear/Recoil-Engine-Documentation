<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Synced Read API

Функции чтения синхронизированного состояния (LuaRules/Gaia synced, а также доступные в других контекстах через общие модули).

Это справочная страница. Если вы только начинаете, сначала прочитайте [Lua и контексты выполнения](../../lua/index.md), затем откройте практические руководства по [Gadgets](../../gadgets/index.md) или [Widgets](../../widgets/index.md).

**Найдено записей:** 287 (уникальных имён: 268).

Контексты в таблице сокращены: `R:S` — LuaRules synced, `R:U` — LuaRules unsynced, `G:S` — LuaGaia synced, `G:U` — LuaGaia unsynced, `UI` — LuaUI, `Menu` — LuaMenu, `Intro` — LuaIntro. Полные условия и регистрации указаны в карточках функций; технические ссылки на C++ спрятаны в закрытый блок «Технические подробности и источники».

## Страницы

| Страница | Диапазон | Функций |
|---|---|---:|
| [Synced Read API — AreHelperAIsEnabled — GetGroundHeight](spring-01.md) | GetGroundHeight | 72 |
| [Synced Read API — GetGroundInfo — GetUnitArmored](spring-02.md) | GetUnitArmored | 72 |
| [Synced Read API — GetUnitArrayCentroid — GetUnitScriptPiece](spring-03.md) | GetUnitScriptPiece | 72 |
| [Synced Read API — GetUnitScriptPiece — ValidUnitID](spring-04.md) | ValidUnitID | 71 |

## Алфавитный указатель

| Функция | Контексты | Страница |
|---|---|---|
| [`Spring.AreHelperAIsEnabled`](spring-01.md#fn-spring-arehelperaisenabled) | G:S, G:U, Intro, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.ArePlayersAllied`](spring-01.md#fn-spring-areplayersallied) | G:S, G:U, Intro, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.AreTeamsAllied`](spring-01.md#fn-spring-areteamsallied) | G:S, G:U, Intro, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.ClosestBuildPos`](spring-01.md#fn-spring-closestbuildpos) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.FindUnitCmdDesc`](spring-01.md#fn-spring-findunitcmddesc) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.FixedAllies`](spring-01.md#fn-spring-fixedallies) | G:S, G:U, Intro, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.FreePathNodeCostsArray`](spring-01.md#fn-spring-freepathnodecostsarray) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetAIInfo`](spring-01.md#fn-spring-getaiinfo) | G:S, G:U, Intro, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetAllFeatures`](spring-01.md#fn-spring-getallfeatures) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetAllProjectiles`](spring-01.md#fn-spring-getallprojectiles) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetAllUnits`](spring-01.md#fn-spring-getallunits) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetAllyTeamInfo`](spring-01.md#fn-spring-getallyteaminfo) | G:S, G:U, Intro, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetAllyTeamList`](spring-01.md#fn-spring-getallyteamlist) | G:S, G:U, Intro, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetAllyTeamStartBox`](spring-01.md#fn-spring-getallyteamstartbox) | G:S, G:U, Intro, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetCEGID`](spring-01.md#fn-spring-getcegid) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetClosestEnemyUnit`](spring-01.md#fn-spring-getclosestenemyunit) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetClosestValidPosition`](spring-01.md#fn-spring-getclosestvalidposition) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetCommandQueue`](spring-01.md#fn-spring-getcommandqueue) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetCommandQueue`](spring-01.md#fn-spring-getcommandqueue-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFacingFromHeading`](spring-01.md#fn-spring-getfacingfromheading) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFactoryBuggerOff`](spring-01.md#fn-spring-getfactorybuggeroff) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFactoryCommandCount`](spring-01.md#fn-spring-getfactorycommandcount) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFactoryCommands`](spring-01.md#fn-spring-getfactorycommands) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFactoryCommands`](spring-01.md#fn-spring-getfactorycommands-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFactoryCounts`](spring-01.md#fn-spring-getfactorycounts) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureAllyTeam`](spring-01.md#fn-spring-getfeatureallyteam) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureBlocking`](spring-01.md#fn-spring-getfeatureblocking) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureCollisionVolumeData`](spring-01.md#fn-spring-getfeaturecollisionvolumedata) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureDefID`](spring-01.md#fn-spring-getfeaturedefid) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureDirection`](spring-01.md#fn-spring-getfeaturedirection) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureFireTime`](spring-01.md#fn-spring-getfeaturefiretime) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureHeading`](spring-01.md#fn-spring-getfeatureheading) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureHealth`](spring-01.md#fn-spring-getfeaturehealth) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureHeight`](spring-01.md#fn-spring-getfeatureheight) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureLastAttackedPiece`](spring-01.md#fn-spring-getfeaturelastattackedpiece) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureMass`](spring-01.md#fn-spring-getfeaturemass) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureNoSelect`](spring-01.md#fn-spring-getfeaturenoselect) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturePieceCollisionVolumeData`](spring-01.md#fn-spring-getfeaturepiececollisionvolumedata) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturePieceDirection`](spring-01.md#fn-spring-getfeaturepiecedirection) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturePieceInfo`](spring-01.md#fn-spring-getfeaturepieceinfo) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturePieceList`](spring-01.md#fn-spring-getfeaturepiecelist) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturePieceMap`](spring-01.md#fn-spring-getfeaturepiecemap) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturePieceMatrix`](spring-01.md#fn-spring-getfeaturepiecematrix) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturePiecePosDir`](spring-01.md#fn-spring-getfeaturepieceposdir) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturePiecePosition`](spring-01.md#fn-spring-getfeaturepieceposition) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturePosition`](spring-01.md#fn-spring-getfeatureposition) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureRadius`](spring-01.md#fn-spring-getfeatureradius) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureReclaimable`](spring-01.md#fn-spring-getfeaturereclaimable) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureResources`](spring-01.md#fn-spring-getfeatureresources) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureResurrect`](spring-01.md#fn-spring-getfeatureresurrect) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureRootPiece`](spring-01.md#fn-spring-getfeaturerootpiece) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureRotation`](spring-01.md#fn-spring-getfeaturerotation) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureRulesParam`](spring-01.md#fn-spring-getfeaturerulesparam) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureRulesParams`](spring-01.md#fn-spring-getfeaturerulesparams) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureSeparation`](spring-01.md#fn-spring-getfeatureseparation) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturesInCylinder`](spring-01.md#fn-spring-getfeaturesincylinder) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturesInRectangle`](spring-01.md#fn-spring-getfeaturesinrectangle) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeaturesInSphere`](spring-01.md#fn-spring-getfeaturesinsphere) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureSmokeTime`](spring-01.md#fn-spring-getfeaturesmoketime) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureTeam`](spring-01.md#fn-spring-getfeatureteam) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFeatureVelocity`](spring-01.md#fn-spring-getfeaturevelocity) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetFullBuildQueue`](spring-01.md#fn-spring-getfullbuildqueue) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetGaiaTeamID`](spring-01.md#fn-spring-getgaiateamid) | G:S, G:U, Intro, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetGameFrame`](spring-01.md#fn-spring-getgameframe) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetGameRulesParam`](spring-01.md#fn-spring-getgamerulesparam) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetGameRulesParams`](spring-01.md#fn-spring-getgamerulesparams) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetGameSeconds`](spring-01.md#fn-spring-getgameseconds) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetGlobalLos`](spring-01.md#fn-spring-getgloballos) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetGrass`](spring-01.md#fn-spring-getgrass) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetGroundBlocked`](spring-01.md#fn-spring-getgroundblocked) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetGroundExtremes`](spring-01.md#fn-spring-getgroundextremes) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetGroundHeight`](spring-01.md#fn-spring-getgroundheight) | G:S, G:U, R:S, R:U, UI | [spring-01.md](spring-01.md) |
| [`Spring.GetGroundInfo`](spring-02.md#fn-spring-getgroundinfo) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetGroundNormal`](spring-02.md#fn-spring-getgroundnormal) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetGroundOrigHeight`](spring-02.md#fn-spring-getgroundorigheight) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetHeadingFromFacing`](spring-02.md#fn-spring-getheadingfromfacing) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetHeadingFromVector`](spring-02.md#fn-spring-getheadingfromvector) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetMapOption`](spring-02.md#fn-spring-getmapoption) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetMapOptions`](spring-02.md#fn-spring-getmapoptions) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetMapStartPositions`](spring-02.md#fn-spring-getmapstartpositions) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetMetalAmount`](spring-02.md#fn-spring-getmetalamount) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetMetalExtraction`](spring-02.md#fn-spring-getmetalextraction) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetMetalMapSize`](spring-02.md#fn-spring-getmetalmapsize) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetModelPieceList`](spring-02.md#fn-spring-getmodelpiecelist) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetModelPieceMap`](spring-02.md#fn-spring-getmodelpiecemap) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetModelRootPiece`](spring-02.md#fn-spring-getmodelrootpiece) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetModOption`](spring-02.md#fn-spring-getmodoption) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetModOptions`](spring-02.md#fn-spring-getmodoptions) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetPathNodeCost`](spring-02.md#fn-spring-getpathnodecost) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetPathNodeCosts`](spring-02.md#fn-spring-getpathnodecosts) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetPieceProjectileName`](spring-02.md#fn-spring-getpieceprojectilename) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetPieceProjectileParams`](spring-02.md#fn-spring-getpieceprojectileparams) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetPlayerControlledUnit`](spring-02.md#fn-spring-getplayercontrolledunit) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetPlayerInfo`](spring-02.md#fn-spring-getplayerinfo) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetPlayerList`](spring-02.md#fn-spring-getplayerlist) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetPlayerRulesParam`](spring-02.md#fn-spring-getplayerrulesparam) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetPlayerRulesParams`](spring-02.md#fn-spring-getplayerrulesparams) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetPositionLosState`](spring-02.md#fn-spring-getpositionlosstate) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileAllyTeamID`](spring-02.md#fn-spring-getprojectileallyteamid) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileDamages`](spring-02.md#fn-spring-getprojectiledamages) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileDefID`](spring-02.md#fn-spring-getprojectiledefid) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileDirection`](spring-02.md#fn-spring-getprojectiledirection) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileGravity`](spring-02.md#fn-spring-getprojectilegravity) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileIsIntercepted`](spring-02.md#fn-spring-getprojectileisintercepted) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileOwnerID`](spring-02.md#fn-spring-getprojectileownerid) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectilePosition`](spring-02.md#fn-spring-getprojectileposition) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectilesInRectangle`](spring-02.md#fn-spring-getprojectilesinrectangle) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectilesInSphere`](spring-02.md#fn-spring-getprojectilesinsphere) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileTarget`](spring-02.md#fn-spring-getprojectiletarget) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileTeamID`](spring-02.md#fn-spring-getprojectileteamid) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileTimeToLive`](spring-02.md#fn-spring-getprojectiletimetolive) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileType`](spring-02.md#fn-spring-getprojectiletype) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetProjectileVelocity`](spring-02.md#fn-spring-getprojectilevelocity) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetRadarErrorParams`](spring-02.md#fn-spring-getradarerrorparams) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetRealBuildQueue`](spring-02.md#fn-spring-getrealbuildqueue) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetSideData`](spring-02.md#fn-spring-getsidedata) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetSideData`](spring-02.md#fn-spring-getsidedata-2) (перегрузка 2) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetSideData`](spring-02.md#fn-spring-getsidedata-3) (перегрузка 3) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetSmoothMeshHeight`](spring-02.md#fn-spring-getsmoothmeshheight) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamAllyTeamID`](spring-02.md#fn-spring-getteamallyteamid) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamDamageStats`](spring-02.md#fn-spring-getteamdamagestats) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamInfo`](spring-02.md#fn-spring-getteaminfo) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamList`](spring-02.md#fn-spring-getteamlist) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamList`](spring-02.md#fn-spring-getteamlist-2) (перегрузка 2) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamLuaAI`](spring-02.md#fn-spring-getteamluaai) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamMaxUnits`](spring-02.md#fn-spring-getteammaxunits) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamResources`](spring-02.md#fn-spring-getteamresources) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamResourceStats`](spring-02.md#fn-spring-getteamresourcestats) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamRulesParam`](spring-02.md#fn-spring-getteamrulesparam) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamRulesParams`](spring-02.md#fn-spring-getteamrulesparams) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamStartPosition`](spring-02.md#fn-spring-getteamstartposition) | G:S, G:U, Intro, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamStatsHistory`](spring-02.md#fn-spring-getteamstatshistory) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamStatsHistory`](spring-02.md#fn-spring-getteamstatshistory-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamUnitCount`](spring-02.md#fn-spring-getteamunitcount) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamUnitDefCount`](spring-02.md#fn-spring-getteamunitdefcount) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamUnits`](spring-02.md#fn-spring-getteamunits) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamUnitsByDefs`](spring-02.md#fn-spring-getteamunitsbydefs) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamUnitsCounts`](spring-02.md#fn-spring-getteamunitscounts) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamUnitsSorted`](spring-02.md#fn-spring-getteamunitssorted) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTeamUnitStats`](spring-02.md#fn-spring-getteamunitstats) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTerrainTypeData`](spring-02.md#fn-spring-getterraintypedata) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetTidal`](spring-02.md#fn-spring-gettidal) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetUnitAllyTeam`](spring-02.md#fn-spring-getunitallyteam) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetUnitArmored`](spring-02.md#fn-spring-getunitarmored) | G:S, G:U, R:S, R:U, UI | [spring-02.md](spring-02.md) |
| [`Spring.GetUnitArrayCentroid`](spring-03.md#fn-spring-getunitarraycentroid) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitBasePosition`](spring-03.md#fn-spring-getunitbaseposition) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitBlocking`](spring-03.md#fn-spring-getunitblocking) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitBuildeeRadius`](spring-03.md#fn-spring-getunitbuildeeradius) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitBuildFacing`](spring-03.md#fn-spring-getunitbuildfacing) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitBuildParams`](spring-03.md#fn-spring-getunitbuildparams) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitBuildParams`](spring-03.md#fn-spring-getunitbuildparams-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitCmdDescs`](spring-03.md#fn-spring-getunitcmddescs) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitCollisionVolumeData`](spring-03.md#fn-spring-getunitcollisionvolumedata) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitCommandCount`](spring-03.md#fn-spring-getunitcommandcount) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitCommands`](spring-03.md#fn-spring-getunitcommands) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitCommands`](spring-03.md#fn-spring-getunitcommands-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitCosts`](spring-03.md#fn-spring-getunitcosts) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitCostTable`](spring-03.md#fn-spring-getunitcosttable) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitCurrentBuildPower`](spring-03.md#fn-spring-getunitcurrentbuildpower) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitCurrentCommand`](spring-03.md#fn-spring-getunitcurrentcommand) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitDefDimensions`](spring-03.md#fn-spring-getunitdefdimensions) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitDefID`](spring-03.md#fn-spring-getunitdefid) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitDirection`](spring-03.md#fn-spring-getunitdirection) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitEffectiveBuildRange`](spring-03.md#fn-spring-getuniteffectivebuildrange) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitEstimatedPath`](spring-03.md#fn-spring-getunitestimatedpath) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitExperience`](spring-03.md#fn-spring-getunitexperience) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitFeatureSeparation`](spring-03.md#fn-spring-getunitfeatureseparation) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitFlanking`](spring-03.md#fn-spring-getunitflanking) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitFuel`](spring-03.md#fn-spring-getunitfuel) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitHarvestStorage`](spring-03.md#fn-spring-getunitharveststorage) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitHeading`](spring-03.md#fn-spring-getunitheading) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitHealth`](spring-03.md#fn-spring-getunithealth) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitHeight`](spring-03.md#fn-spring-getunitheight) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitInBuildStance`](spring-03.md#fn-spring-getunitinbuildstance) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitIsActive`](spring-03.md#fn-spring-getunitisactive) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitIsBeingBuilt`](spring-03.md#fn-spring-getunitisbeingbuilt) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitIsBuilding`](spring-03.md#fn-spring-getunitisbuilding) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitIsCloaked`](spring-03.md#fn-spring-getunitiscloaked) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitIsDead`](spring-03.md#fn-spring-getunitisdead) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitIsStunned`](spring-03.md#fn-spring-getunitisstunned) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitIsTransporting`](spring-03.md#fn-spring-getunitistransporting) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitLastAttackedPiece`](spring-03.md#fn-spring-getunitlastattackedpiece) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitLastAttacker`](spring-03.md#fn-spring-getunitlastattacker) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitLeavesGhost`](spring-03.md#fn-spring-getunitleavesghost) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitLosState`](spring-03.md#fn-spring-getunitlosstate) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitLosState`](spring-03.md#fn-spring-getunitlosstate-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitMapCentroid`](spring-03.md#fn-spring-getunitmapcentroid) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitMass`](spring-03.md#fn-spring-getunitmass) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitMaxRange`](spring-03.md#fn-spring-getunitmaxrange) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitMaxWantedSpeed`](spring-03.md#fn-spring-getunitmaxwantedspeed) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitMetalExtraction`](spring-03.md#fn-spring-getunitmetalextraction) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitMoveDefID`](spring-03.md#fn-spring-getunitmovedefid) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitMoveTypeData`](spring-03.md#fn-spring-getunitmovetypedata) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitNanoPieces`](spring-03.md#fn-spring-getunitnanopieces) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitNearestAlly`](spring-03.md#fn-spring-getunitnearestally) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitNearestEnemy`](spring-03.md#fn-spring-getunitnearestenemy) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitNeutral`](spring-03.md#fn-spring-getunitneutral) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitPieceCollisionVolumeData`](spring-03.md#fn-spring-getunitpiececollisionvolumedata) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitPieceDirection`](spring-03.md#fn-spring-getunitpiecedirection) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitPieceInfo`](spring-03.md#fn-spring-getunitpieceinfo) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitPieceList`](spring-03.md#fn-spring-getunitpiecelist) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitPieceMap`](spring-03.md#fn-spring-getunitpiecemap) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitPieceMatrix`](spring-03.md#fn-spring-getunitpiecematrix) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitPiecePosDir`](spring-03.md#fn-spring-getunitpieceposdir) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitPiecePosition`](spring-03.md#fn-spring-getunitpieceposition) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitPosErrorParams`](spring-03.md#fn-spring-getunitposerrorparams) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitPosition`](spring-03.md#fn-spring-getunitposition) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitRadius`](spring-03.md#fn-spring-getunitradius) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitReclaimable`](spring-03.md#fn-spring-getunitreclaimable) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitResources`](spring-03.md#fn-spring-getunitresources) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitRootPiece`](spring-03.md#fn-spring-getunitrootpiece) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitRotation`](spring-03.md#fn-spring-getunitrotation) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitRulesParam`](spring-03.md#fn-spring-getunitrulesparam) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitRulesParams`](spring-03.md#fn-spring-getunitrulesparams) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitScriptNames`](spring-03.md#fn-spring-getunitscriptnames) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitScriptPiece`](spring-03.md#fn-spring-getunitscriptpiece) | G:S, G:U, R:S, R:U, UI | [spring-03.md](spring-03.md) |
| [`Spring.GetUnitScriptPiece`](spring-04.md#fn-spring-getunitscriptpiece-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitSeismicSignature`](spring-04.md#fn-spring-getunitseismicsignature) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitSelfDTime`](spring-04.md#fn-spring-getunitselfdtime) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitSensorRadius`](spring-04.md#fn-spring-getunitsensorradius) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitSeparation`](spring-04.md#fn-spring-getunitseparation) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitShieldState`](spring-04.md#fn-spring-getunitshieldstate) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitsInBox`](spring-04.md#fn-spring-getunitsinbox) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitsInCylinder`](spring-04.md#fn-spring-getunitsincylinder) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitsInPlanes`](spring-04.md#fn-spring-getunitsinplanes) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitsInRectangle`](spring-04.md#fn-spring-getunitsinrectangle) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitsInSphere`](spring-04.md#fn-spring-getunitsinsphere) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitStates`](spring-04.md#fn-spring-getunitstates) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitStockpile`](spring-04.md#fn-spring-getunitstockpile) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitStorage`](spring-04.md#fn-spring-getunitstorage) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitTeam`](spring-04.md#fn-spring-getunitteam) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitTooltip`](spring-04.md#fn-spring-getunittooltip) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitTransporter`](spring-04.md#fn-spring-getunittransporter) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitTravel`](spring-04.md#fn-spring-getunittravel) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitVectors`](spring-04.md#fn-spring-getunitvectors) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitVelocity`](spring-04.md#fn-spring-getunitvelocity) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponCanFire`](spring-04.md#fn-spring-getunitweaponcanfire) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponDamages`](spring-04.md#fn-spring-getunitweapondamages) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponHaveFreeLineOfFire`](spring-04.md#fn-spring-getunitweaponhavefreelineoffire) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponHaveFreeLineOfFire`](spring-04.md#fn-spring-getunitweaponhavefreelineoffire-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponHaveFreeLineOfFire`](spring-04.md#fn-spring-getunitweaponhavefreelineoffire-3) (перегрузка 3) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponHaveFreeLineOfFire`](spring-04.md#fn-spring-getunitweaponhavefreelineoffire-4) (перегрузка 4) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponState`](spring-04.md#fn-spring-getunitweaponstate) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponTarget`](spring-04.md#fn-spring-getunitweapontarget) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponTarget`](spring-04.md#fn-spring-getunitweapontarget-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponTarget`](spring-04.md#fn-spring-getunitweapontarget-3) (перегрузка 3) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponTarget`](spring-04.md#fn-spring-getunitweapontarget-4) (перегрузка 4) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponTestRange`](spring-04.md#fn-spring-getunitweapontestrange) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponTestRange`](spring-04.md#fn-spring-getunitweapontestrange-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponTestTarget`](spring-04.md#fn-spring-getunitweapontesttarget) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponTestTarget`](spring-04.md#fn-spring-getunitweapontesttarget-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponTryTarget`](spring-04.md#fn-spring-getunitweapontrytarget) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponTryTarget`](spring-04.md#fn-spring-getunitweapontrytarget-2) (перегрузка 2) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWeaponVectors`](spring-04.md#fn-spring-getunitweaponvectors) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetUnitWorkerTask`](spring-04.md#fn-spring-getunitworkertask) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetVectorFromHeading`](spring-04.md#fn-spring-getvectorfromheading) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetWaterLevel`](spring-04.md#fn-spring-getwaterlevel) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetWaterPlaneLevel`](spring-04.md#fn-spring-getwaterplanelevel) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.GetWind`](spring-04.md#fn-spring-getwind) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.InitPathNodeCostsArray`](spring-04.md#fn-spring-initpathnodecostsarray) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsCheatingEnabled`](spring-04.md#fn-spring-ischeatingenabled) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsDevLuaEnabled`](spring-04.md#fn-spring-isdevluaenabled) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsEditDefsEnabled`](spring-04.md#fn-spring-iseditdefsenabled) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsGameOver`](spring-04.md#fn-spring-isgameover) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsGodModeEnabled`](spring-04.md#fn-spring-isgodmodeenabled) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsNoCostEnabled`](spring-04.md#fn-spring-isnocostenabled) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsPosInAirLos`](spring-04.md#fn-spring-isposinairlos) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsPosInLos`](spring-04.md#fn-spring-isposinlos) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsPosInMap`](spring-04.md#fn-spring-isposinmap) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsPosInRadar`](spring-04.md#fn-spring-isposinradar) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsUnitInAirLos`](spring-04.md#fn-spring-isunitinairlos) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsUnitInJammer`](spring-04.md#fn-spring-isunitinjammer) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsUnitInLos`](spring-04.md#fn-spring-isunitinlos) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.IsUnitInRadar`](spring-04.md#fn-spring-isunitinradar) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.Pos2BuildPos`](spring-04.md#fn-spring-pos2buildpos) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.RequestPath`](spring-04.md#fn-spring-requestpath) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.SetPathNodeCost`](spring-04.md#fn-spring-setpathnodecost) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.SetPathNodeCosts`](spring-04.md#fn-spring-setpathnodecosts) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.TestBuildOrder`](spring-04.md#fn-spring-testbuildorder) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.TestBuildOrderOverlap`](spring-04.md#fn-spring-testbuildorderoverlap) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.TestMoveOrder`](spring-04.md#fn-spring-testmoveorder) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.TraceRayBetweenPositions`](spring-04.md#fn-spring-traceraybetweenpositions) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.TraceRayGroundBetweenPositions`](spring-04.md#fn-spring-traceraygroundbetweenpositions) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.TraceRayGroundInDirection`](spring-04.md#fn-spring-traceraygroundindirection) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.TraceRayInDirection`](spring-04.md#fn-spring-tracerayindirection) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.ValidFeatureID`](spring-04.md#fn-spring-validfeatureid) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
| [`Spring.ValidUnitID`](spring-04.md#fn-spring-validunitid) | G:S, G:U, R:S, R:U, UI | [spring-04.md](spring-04.md) |
