<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Константы Engine

[← Все пространства имён](index.md) · Контексты: LuaRules (synced), LuaRules (unsynced), LuaGaia (synced), LuaGaia (unsynced), LuaUI, LuaMenu, LuaIntro

| Константа | Тип | Значение / выражение | Описание | Источник |
|---|---|---|---|---|
| `Engine.buildFlags` | `string` | `SpringVersion::GetAdditional()` | Gets additional engine buildflags, e.g. "Debug" or "Sync-Debug" | [rts/Lua/LuaConstEngine.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L40) |
| `Engine.commitsNumber` | `string` | `SpringVersion::GetCommits()` | Number of commits after the latest named release, non-zero indicates a "dev" build | [rts/Lua/LuaConstEngine.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L40) |
| `Engine.featureSupport` | `FeatureSupport` | — | Table containing various engine features as keys; use for cross-version compat | [rts/Lua/LuaConstEngine.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L40) |
| `Engine.gameSpeed` | `integer` | `GAME_SPEED` | Number of simulation gameframes per second | [rts/Lua/LuaConstEngine.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L40) |
| `Engine.textColorCodes` | `TextColorCode` | — | Table containing keys that represent the color code operations during font rendering | [rts/Lua/LuaConstEngine.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L40) |
| `Engine.version` | `string` | `SpringVersion::GetSync()` | "Major.Minor.PatchSet" for releases, "Major.Minor.PatchSet-CommitNum-gHash branch" otherwise | [rts/Lua/LuaConstEngine.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L40) |
| `Engine.versionFull` | `string` | `SpringVersion::GetFull()` | "Major.Minor.PatchSet" for releases, "Major.Minor.PatchSet-CommitNum-gHash branch" otherwise. Will also include (buildFlags), if there're any. | [rts/Lua/LuaConstEngine.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L40) |
| `Engine.versionMajor` | `string` | `SpringVersion::GetMajor()` | Major part of the named release version | [rts/Lua/LuaConstEngine.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L40) |
| `Engine.versionMinor` | `string` | `SpringVersion::GetMinor()` | Minor part of the named release version | [rts/Lua/LuaConstEngine.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L40) |
| `Engine.versionPatchSet` | `string` | `SpringVersion::GetPatchSet()` | Build number of the named release version | [rts/Lua/LuaConstEngine.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L40) |
| `Engine.wordSize` | `integer` | `(!CLuaHandle::GetHandleSynced(L))? Platform::NativeWordSize() * 8: 0` | Indicates the build type always 64 these days | [rts/Lua/LuaConstEngine.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L40) |

*Значения приведены как выражения C++/литералы из doc-комментариев и регистрации; часть значений вычисляется во время выполнения (например, `Engine.version`, `Game.mapSizeX`).*
