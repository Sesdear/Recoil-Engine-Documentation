<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Константы VFS

[← Все пространства имён](index.md) · Контексты: LuaRules (synced), LuaRules (unsynced), LuaGaia (synced), LuaGaia (unsynced), LuaUI, LuaMenu, LuaIntro

| Константа | Тип | Значение / выражение | Описание | Источник |
|---|---|---|---|---|
| `VFS.BASE` | `string` | `"b"` |  | [rts/Lua/LuaVFS.cpp:160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L160) |
| `VFS.GAME` | `string` | `"M"` |  | [rts/Lua/LuaVFS.cpp:156](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L156) |
| `VFS.MAP` | `string` | `"m"` |  | [rts/Lua/LuaVFS.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L158) |
| `VFS.MENU` | `string` | `"e"` |  | [rts/Lua/LuaVFS.cpp:162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L162) |
| `VFS.MOD` | `string` | `"M"` | Older spelling for `VFS.GAME` | [rts/Lua/LuaVFS.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L171) |
| `VFS.RAW` | `string` | `"r"` | Only select uncompressed files. | [rts/Lua/LuaVFS.cpp:154](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L154) |
| `VFS.RAW_FIRST` | `string` | `"rMmeb"` | Try uncompressed files first, then compressed. | [rts/Lua/LuaVFS.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L166) |
| `VFS.RAW_ONLY` | `string` | `"r"` |  | [rts/Lua/LuaVFS.cpp:176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L176) |
| `VFS.ZIP` | `string` | `"Mmeb"` | Only select compressed files (`.sdz`, `.sd7`). | [rts/Lua/LuaVFS.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L164) |
| `VFS.ZIP_FIRST` | `string` | `"Mmebr"` | Try compressed files first, then uncompressed. | [rts/Lua/LuaVFS.cpp:168](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L168) |
| `VFS.ZIP_ONLY` | `string` | `"Mmeb"` |  | [rts/Lua/LuaVFS.cpp:181](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L181) |

*Значения приведены как выражения C++/литералы из doc-комментариев и регистрации; часть значений вычисляется во время выполнения (например, `Engine.version`, `Game.mapSizeX`).*
