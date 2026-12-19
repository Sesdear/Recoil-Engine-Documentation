<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Карта подсистем движка

Карта подсистем Recoil Engine, сформированная по `inventory/engine-subsystems.json` и `inventory/source-files.json`. Количество файлов и строк отражает только `rts/**` без вендоренных библиотек (`rts/lib/` исключены из статистики подсистем).

| Подсистема | Каталоги | Файлов | Строк | Ключевые классы | Документация |
|---|---|---:|---:|---|---|
| **Lua bindings and script hosts** | `rts/Lua`<br>`rts/Rml/SolLua`<br>`rts/Sim/Units/Scripts` | 152 | 80206 | `CLuaHandle`, `CLuaHandleSynced`, `CSplitLuaHandle`, `CLuaRules`, `CLuaGaia`, `CLuaUI`, `CLuaMenu`, `CLuaIntro`, `CLuaUnitScript` | docs/lua/index.md; docs/lua-api/index.md; docs/engine-internals/lua-bindings.md |
| **Simulation core and game loop** | `rts/Game`<br>`rts/Sim`<br>`rts/System` | 901 | 196094 | `CGame`, `CWorld`, `CUnit`, `CUnitHandler`, `CProjectileHandler`, `CEventHandler`, `CGlobalSynced` | docs/engine-internals/game-loop.md; docs/engine-internals/simulation-loop.md |
| **Units, definitions and command AI** | `rts/Sim/Units`<br>`rts/Sim/Units/CommandAI`<br>`rts/Sim/Units/Scripts` | 69 | 25903 | `CUnit`, `CUnitDef`, `CUnitDefHandler`, `CUnitLoader`, `CUnitScript`, `CCobInstance`, `CLuaUnitScript`, `CCommandAI` | docs/units/index.md; docs/definitions/unitdefs/index.md; docs/animations/index.md |
| **Weapons, projectiles and damage** | `rts/Sim/Weapons`<br>`rts/Sim/Projectiles` | 89 | 14401 | `CWeapon`, `CWeaponDef`, `CWeaponDefHandler`, `CProjectile`, `CProjectileHandler`, `CExplosionGenerator` | docs/weapons/index.md; docs/projectiles/index.md; docs/definitions/weapondefs/index.md |
| **Features and wrecks** | `rts/Sim/Features` | 9 | 1695 | `CFeature`, `CFeatureDef`, `CFeatureDefHandler`, `CFeatureHandler` | docs/features/index.md; docs/definitions/featuredefs/index.md |
| **Movement types and pathfinding** | `rts/Sim/MoveTypes`<br>`rts/Sim/Path` | 99 | 27146 | `AMoveType`, `CGroundMoveType`, `CStrafeAirMoveType`, `CHoverAirMoveType`, `CScriptMoveType`, `CMoveDef`, `CMoveDefHandler`, `CPathManager`, `QTPFS` | docs/movement/index.md; docs/pathfinding/index.md; docs/definitions/movedefs/index.md |
| **Collision, spatial queries and physics** | `rts/Sim/Misc`<br>`rts/Sim/Objects` | 70 | 14496 | `CCollisionHandler`, `CCollisionVolume`, `CQuadField`, `CPlane`, `CSphere`, `CTri` | docs/collision/index.md; docs/physics/index.md |
| **Maps, terrain and map damage** | `rts/Map`<br>`rts/Rendering/Map`<br>`rts/Map/Generation` | 69 | 12735 | `CSMFMapFile`, `CSMFReadMap`, `CMapInfo`, `CReadMap`, `CSMFGroundDrawer`, `CMapDamage` | docs/maps/index.md; docs/terrain/index.md; docs/file-formats/smf.md |
| **Rendering, OpenGL and models** | `rts/Rendering`<br>`rts/Rendering/Models`<br>`rts/Rendering/Shaders`<br>`rts/Rendering/Textures`<br>`rts/Rendering/Env`<br>`rts/Rendering/Features` | 508 | 111940 | `CGlobalRendering`, `S3DModel`, `CModelLoader`, `CS3OParser`, `CGLTFParser`, `CAssParser`, `C3DOParser`, `CShader`, `CShaderHandler`, `CTextureHandler`, `S3DModelVAO` | docs/rendering/index.md; docs/shaders/index.md; docs/models/index.md; docs/textures/index.md |
| **Audio subsystem** | `rts/System/Sound` | 37 | 4727 | `ISound`, `CSound`, `NullSound`, `SoundChannels`, `CWeaponDef` | docs/audio/index.md |
| **Multiplayer, protocol and replays** | `rts/Net`<br>`rts/Net/Protocol`<br>`rts/System/Net`<br>`rts/System/LoadSave` | 53 | 12853 | `CNet`, `CNetServer`, `CNetClient`, `CConnection`, `CProtocol`, `CDemoRecorder`, `CDemoReader` | docs/multiplayer/index.md; docs/networking/index.md |
| **AI interfaces and unit AI** | `rts/ExternalAI`<br>`AI`<br>`rts/Sim/Units/CommandAI` | 43 | 20321 | `CSkirmishAIHandler`, `CGlobalAI`, `CCommandAI`, `CAirCAI`, `CGroundCAI`, `CBuilderCAI` | docs/artificial-intelligence/index.md |
| **Virtual file system, archives and formats** | `rts/System/FileSystem`<br>`tools/unitsync`<br>`rts/System/LoadSave` | 63 | 10960 | `CVFSHandler`, `CArchiveScanner`, `CFileHandler`, `CArchiveLoader`, `CZipArchive` | docs/file-formats/index.md; docs/engine-internals/vfs.md |
| **RmlUi, UI and input** | `rts/Rml`<br>`rts/Game/UI`<br>`rts/System/Input`<br>`rts/aGui` | 130 | 31388 | `CRmlUi`, `Rml::SolLua`, `CInputReceiver`, `CGuiHandler`, `CCommandColors` | docs/user-interface/index.md; docs/widgets/index.md; docs/gadgets/index.md |
| **Threading, memory and performance infrastructure** | `rts/System/Threading`<br>`rts/System/Misc`<br>`rts/System/Config`<br>`rts/System/Log`<br>`rts/System/Sync` | 68 | 11169 | `CThreadPool`, `spring::mutex`, `CMemPool`, `CLuaMemPool`, `CConfigHandler`, `CLogOutput` | docs/multithreading/index.md; docs/memory-management/index.md; docs/performance/index.md |

## Крупнейшие каталоги исходников

| Каталог | Файлов | Строк | Doc-блоков |
|---|---:|---:|---:|
| `rts/Sim/Units` | 69 | 25903 | 76 |
| `rts/Game/UI` | 58 | 19676 | 42 |
| `rts/Rendering/Env` | 91 | 17756 | 0 |
| `rts/Sim/Path` | 66 | 16604 | 0 |
| `rts/Sim/Misc` | 64 | 13100 | 3 |
| `rts/Rendering/GL` | 44 | 10744 | 10 |
| `rts/Sim/MoveTypes` | 33 | 10542 | 0 |
| `rts/Lua/LuaSyncedRead.cpp` | 1 | 9557 | 327 |
| `rts/System/FileSystem` | 48 | 9144 | 10 |
| `rts/Rendering/Textures` | 37 | 9070 | 3 |
| `rts/System/Platform` | 63 | 8588 | 0 |
| `rts/Sim/Projectiles` | 48 | 8413 | 0 |
| `rts/Lua/LuaSyncedCtrl.cpp` | 1 | 8128 | 262 |
| `rts/Lua/LuaOpenGL.cpp` | 1 | 7850 | 272 |
| `rts/Rendering/Models` | 38 | 7422 | 2 |
| `rts/Map/SMF` | 18 | 6006 | 0 |
| `rts/Sim/Weapons` | 41 | 5988 | 0 |
| `rts/Lua/LuaUnsyncedCtrl.cpp` | 1 | 5636 | 219 |
| `rts/ExternalAI/SSkirmishAICallbackImpl.cpp` | 1 | 5570 | 0 |
| `rts/Lua/LuaUnsyncedRead.cpp` | 1 | 5562 | 242 |
| `rts/ExternalAI/Interface` | 8 | 5121 | 0 |
| `rts/Lua/LuaHandle.cpp` | 1 | 4916 | 184 |
| `rts/System/Sound` | 37 | 4727 | 4 |
| `rts/Rml/SolLua` | 27 | 4673 | 420 |
| `rts/System/creg` | 25 | 4520 | 0 |
| `rts/Rendering/Fonts` | 12 | 4493 | 29 |
| `rts/Game/UnsyncedGameCommands.cpp` | 1 | 4301 | 0 |
| `rts/System/Sync` | 22 | 4167 | 0 |
| `rts/Rendering/Units` | 4 | 3730 | 5 |
| `rts/Rml/Backends` | 9 | 3491 | 0 |
| `rts/System/ConcurrentQueue.h` | 1 | 3485 | 0 |
| `rts/Net/GameServer.cpp` | 1 | 3200 | 0 |
| `rts/Rendering/Shaders` | 10 | 2806 | 9 |
| `rts/System/Net` | 20 | 2721 | 0 |
| `rts/Game/Camera` | 17 | 2693 | 2 |
| `rts/Lua/LuaHandleSynced.cpp` | 1 | 2658 | 65 |
| `rts/Game/Game.cpp` | 1 | 2271 | 0 |
| `rts/Rendering/GlobalRendering.cpp` | 1 | 2265 | 0 |
| `rts/System/Log` | 23 | 2261 | 0 |
| `rts/Rendering/Common` | 10 | 2103 | 0 |

Полный список файлов и машинно-читаемые данные — в `inventory/source-files.json` и `inventory/engine-subsystems.json`.

## Связанные материалы

- [Внутренняя архитектура C++](index.md)
- [Индекс исходных файлов](source-files.md)
- [Разработка движка](../engine-development/index.md)
