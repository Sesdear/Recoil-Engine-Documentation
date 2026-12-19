<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Константы CMDTYPE

[← Все пространства имён](index.md) · Контексты: LuaRules (synced), LuaRules (unsynced), LuaGaia (synced), LuaGaia (unsynced), LuaUI, LuaIntro

| Константа | Тип | Значение / выражение | Описание | Источник |
|---|---|---|---|---|
| `CMDTYPE.CUSTOM` | `integer` | — | Expect with `CMD_INTERNAL`. | [rts/Lua/LuaConstCMDTYPE.cpp:46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L46) |
| `CMDTYPE.ICON` | `integer` | — | Expect 0 parameters in return. | [rts/Lua/LuaConstCMDTYPE.cpp:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L22) |
| `CMDTYPE.ICON_AREA` | `integer` | — | Expect 4 parameters in return (mappos+radius). | [rts/Lua/LuaConstCMDTYPE.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L28) |
| `CMDTYPE.ICON_BUILDING` | `integer` | — | Expect 3 parameters in return (mappos). | [rts/Lua/LuaConstCMDTYPE.cpp:44](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L44) |
| `CMDTYPE.ICON_FRONT` | `integer` | — | Expect 3 or 6 parameters in return (middle and right side of front if a front was defined). | [rts/Lua/LuaConstCMDTYPE.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L34) |
| `CMDTYPE.ICON_MAP` | `integer` | — | Expect 3 parameters in return (mappos). | [rts/Lua/LuaConstCMDTYPE.cpp:26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L26) |
| `CMDTYPE.ICON_MODE` | `integer` | — | Expect 1 parameter in return (number selected mode). | [rts/Lua/LuaConstCMDTYPE.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L24) |
| `CMDTYPE.ICON_UNIT` | `integer` | — | Expect 1 parameters in return (unitid). | [rts/Lua/LuaConstCMDTYPE.cpp:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L30) |
| `CMDTYPE.ICON_UNIT_FEATURE_OR_AREA` | `integer` | — | Expect 1 parameter in return (unitid or Game.maxUnits+featureid) or 4 parameters in return (mappos+radius). | [rts/Lua/LuaConstCMDTYPE.cpp:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L42) |
| `CMDTYPE.ICON_UNIT_OR_AREA` | `integer` | — | Expect 1 parameter in return (unitid) or 4 parameters in return (mappos+radius). | [rts/Lua/LuaConstCMDTYPE.cpp:36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L36) |
| `CMDTYPE.ICON_UNIT_OR_MAP` | `integer` | — | Expect 1 parameters in return (unitid) or 3 parameters in return (mappos). | [rts/Lua/LuaConstCMDTYPE.cpp:32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L32) |
| `CMDTYPE.ICON_UNIT_OR_RECTANGLE` | `integer` | — | Expect 1 parameter in return (unitid) or 3 parameters in return (mappos) or 6 parameters in return (startpos+endpos). | [rts/Lua/LuaConstCMDTYPE.cpp:48](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L48) |
| `CMDTYPE.NEXT` | `integer` | — | Expect command page used with `CMD_INTERNAL`. | [rts/Lua/LuaConstCMDTYPE.cpp:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L38) |
| `CMDTYPE.NUMBER` | `integer` | — | Expect 1 parameter in return (number). | [rts/Lua/LuaConstCMDTYPE.cpp:50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L50) |
| `CMDTYPE.PREV` | `integer` | — | Expect command page used with `CMD_INTERNAL`. | [rts/Lua/LuaConstCMDTYPE.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L40) |

*Значения приведены как выражения C++/литералы из doc-комментариев и регистрации; часть значений вычисляется во время выполнения (например, `Engine.version`, `Game.mapSizeX`).*
