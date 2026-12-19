# Source Map

Карта соответствия документации исходникам Recoil Engine 2026.11.11
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Машинно-читаемые версии:
`inventory/engine-subsystems.json`, `inventory/source-files.json`.

## Основные подсистемы C++

| Подсистема | Исходники | Ключевые классы | Документация |
|---|---|---|---|
| Lua bindings и хосты | `rts/Lua/`, `rts/Rml/SolLua/`, `rts/Sim/Units/Scripts/` | `CLuaHandle`, `CLuaHandleSynced`, `CSplitLuaHandle`, `CLuaRules`, `CLuaGaia`, `CLuaUI`, `CLuaMenu`, `CLuaIntro`, `CLuaUnitScript`, `LuaSyncedRead/Ctrl`, `LuaUnsyncedRead/Ctrl` | `docs/lua/`, `docs/lua-api/`, `docs/engine-internals/lua-bindings.md` |
| Симуляция и game loop | `rts/Game/`, `rts/Sim/`, `rts/System/` | `CGame`, `CGameSetup`, `CEventHandler`, `CGlobalSynced`, `CUnitHandler`, `CProjectileHandler` | `docs/engine-internals/`, `docs/game-mechanics/` |
| Юниты и определения | `rts/Sim/Units/`, `rts/Sim/Units/CommandAI/`, `rts/Sim/Units/Scripts/` | `CUnit`, `CUnitDef`, `CUnitDefHandler`, `CUnitLoader`, `CCommandAI`, `CBuilderCAI`, `CFactoryCAI`, `CLuaUnitScript`, `CCobInstance` | `docs/units/`, `docs/definitions/unitdefs/`, `docs/animations/` |
| Оружие и снаряды | `rts/Sim/Weapons/`, `rts/Sim/Projectiles/` | `CWeapon`, `CWeaponDef`, `CWeaponDefHandler`, `CProjectile`, `CProjectileHandler`, `CExplosionGenerator` | `docs/weapons/`, `docs/projectiles/`, `docs/definitions/weapondefs/` |
| Features | `rts/Sim/Features/` | `CFeature`, `CFeatureDef`, `CFeatureDefHandler`, `CFeatureHandler` | `docs/features/`, `docs/definitions/featuredefs/` |
| Передвижение и pathfinding | `rts/Sim/MoveTypes/`, `rts/Sim/Path/` | `AMoveType`, `CGroundMoveType`, `CStrafeAirMoveType`, `CHoverAirMoveType`, `CScriptMoveType`, `CMoveDef`, `CMoveDefHandler`, `QTPFS` | `docs/movement/`, `docs/pathfinding/`, `docs/definitions/movedefs/` |
| Коллизии и пространственные структуры | `rts/Sim/Misc/`, `rts/Sim/Objects/` | `CCollisionHandler`, `CCollisionVolume`, `CQuadField`, `CPlane`, `CSphere`, `CTri` | `docs/collision/`, `docs/physics/` |
| Карты и ландшафт | `rts/Map/`, `rts/Map/SMF/`, `rts/Rendering/Map/` | `CSMFMapFile`, `CSMFReadMap`, `CMapInfo`, `CReadMap`, `CMapDamage` | `docs/maps/`, `docs/terrain/`, `docs/file-formats/` |
| Рендеринг, модели, текстуры | `rts/Rendering/`, `rts/Rendering/Models/`, `rts/Rendering/Shaders/`, `rts/Rendering/Textures/`, `rts/Rendering/Env/` | `CGlobalRendering`, `S3DModel`, `CModelLoader`, `CS3OParser`, `CGLTFParser`, `CAssParser`, `C3DOParser`, `CShader`, `CTextureHandler` | `docs/rendering/`, `docs/shaders/`, `docs/models/`, `docs/textures/`, `docs/materials/` |
| Звук | `rts/System/Sound/` | `ISound`, `CSound`, `SoundChannels`, `SoundItem` | `docs/audio/` |
| Сеть и replay | `rts/Net/`, `rts/System/Net/`, `rts/System/LoadSave/` | `CNet`, `CNetServer`, `CNetClient`, `UDPConnection`, `CDemoRecorder`, `CDemoReader` | `docs/multiplayer/`, `docs/networking/` |
| AI | `rts/ExternalAI/`, `AI/`, `rts/Sim/Units/CommandAI/` | `CSkirmishAIHandler`, `CGlobalAI`, `CCommandAI`, интерфейсы `ExternalAI/Interface/` | `docs/artificial-intelligence/` |
| VFS и архивы | `rts/System/FileSystem/`, `tools/unitsync/` | `CVFSHandler`, `CArchiveScanner`, `CFileHandler`, загрузчики архивов | `docs/file-formats/`, `docs/engine-internals/vfs.md` |
| UI, RmlUi, ввод | `rts/Rml/`, `rts/Game/UI/`, `rts/System/Input/`, `rts/aGui/` | `Rml::SolLua`, `CInputReceiver`, `CGuiHandler`, `CCommandColors` | `docs/user-interface/`, `docs/widgets/`, `docs/gadgets/` |
| Потоки, память, конфигурация, логи | `rts/System/Threading/`, `rts/System/Misc/`, `rts/System/Config/`, `rts/System/Log/`, `rts/System/Sync/` | `CThreadPool`, `CLuaMemPool`, `CConfigHandler`, `ILog`, `ConfigVariable` | `docs/multithreading/`, `docs/memory-management/`, `docs/configuration/`, `docs/debugging/` |

## Ключевые точки входа и API-регистрации

| Назначение | Файл |
|---|---|
| Регистрация Synced Read | `rts/Lua/LuaSyncedRead.cpp` (`PushEntries`) |
| Регистрация Synced Control | `rts/Lua/LuaSyncedCtrl.cpp` (`PushEntries`) |
| Регистрация Unsynced Read | `rts/Lua/LuaUnsyncedRead.cpp` (`PushEntries`) |
| Регистрация Unsynced Control | `rts/Lua/LuaUnsyncedCtrl.cpp` (`PushEntries`) |
| Инициализация контекстов Lua | `rts/Lua/LuaHandleSynced.cpp`, `LuaRules.cpp`, `LuaGaia.cpp`, `LuaUI.cpp`, `LuaMenu.cpp`, `LuaIntro.cpp` |
| Unit Scripts API | `rts/Sim/Units/Scripts/LuaUnitScript.cpp`, `LuaScriptNames.cpp` |
| OpenGL API | `rts/Lua/LuaOpenGL.cpp`, `LuaShaders.cpp`, `LuaFBOs.cpp`, `LuaVBO.cpp`, `LuaVAO.cpp`, `LuaFonts.cpp` |
| RmlUi Lua bindings | `rts/Rml/SolLua/RmlSolLua.cpp`, `rts/Rml/SolLua/bind/*.cpp` |
| Конфигурация | `rts/System/Config/ConfigVariable.h` (`CONFIG(...)`) |
| Definition tags (`WeaponDefs`) | `rts/Sim/Weapons/WeaponDef.cpp` (`DEFTAG`/`WEAPONTAG`) |
| Lua-поля определений | `rts/Lua/LuaUnitDefs.cpp`, `LuaWeaponDefs.cpp`, `LuaFeatureDefs.cpp` |
| Парсинг UnitDef/FeatureDef/MoveDef | `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Features/FeatureDef.cpp`, `rts/Sim/MoveTypes/MoveDefHandler.cpp` |
| S3O | `rts/Rendering/Models/s3o.h`, `S3OParser.cpp`, `S3OTextureHandler.*` |
| SMF | `rts/Map/SMF/SMFFormat.h`, `SMFMapFile.cpp`, `SMFReadMap.cpp`, `MapInfo.cpp` |

## Runtime-источники 2026.11.11

`inventory/runtime/`: `help.txt`, `version.txt`, `headless-version.txt`,
`configs.json` (347 переменных), `weapondef-tags.json` (182 тега),
`synced-commands.json` (20), `unsynced-commands.json` (195),
`ai-interfaces.json`, `skirmish-ais.json` (`BARb`, `CampaignAI`, `CircuitAI`,
`NullAI`). `ceg-classes.json` пуст: `spring --list-ceg-classes` завершился
segfault в официальном бинарнике 2026.11.11.
