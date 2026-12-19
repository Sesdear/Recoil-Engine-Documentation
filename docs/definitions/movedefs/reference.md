<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# MoveDefs: справочник параметров

Ключи `MoveDefs` из `MoveDefHandler.cpp` (rts/Sim/MoveTypes/MoveDefHandler.cpp) и поля Lua-таблицы `UnitDefs[id].moveDef` из `MoveDefTable()` (rts/Lua/LuaUnitDefs.cpp). Машинно-читаемый индекс: `inventory/movedefs.json`. Руководство: [MoveDefs](index.md).

| Страница | Ключи |
|---|---|
| [allowDirectionalPathing — waterline](reference-01.md) | 33 |

## Lua-поля `UnitDefs[id].moveDef`

| Поле Lua (`UnitDefs[id].moveDef`) | Тип | C++ выражение | Источник |
|---|---|---|---|
| `id` | `number` | `md->pathType` | [rts/Lua/LuaUnitDefs.cpp:454](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L454) |
| `smClass` | `number` | `md->speedModClass` | [rts/Lua/LuaUnitDefs.cpp:455](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L455) |
| `xsize` | `number` | `md->xsize` | [rts/Lua/LuaUnitDefs.cpp:456](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L456) |
| `zsize` | `number` | `md->zsize` | [rts/Lua/LuaUnitDefs.cpp:457](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L457) |
| `depth` | `number` | `md->depth` | [rts/Lua/LuaUnitDefs.cpp:458](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L458) |
| `maxSlope` | `number` | `md->maxSlope` | [rts/Lua/LuaUnitDefs.cpp:459](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L459) |
| `slopeMod` | `number` | `md->slopeMod` | [rts/Lua/LuaUnitDefs.cpp:460](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L460) |
| `depthMod` | `number` | `md->depthModParams[MoveDef::DEPTHMOD_LIN_COEFF]` | [rts/Lua/LuaUnitDefs.cpp:461](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L461) |
| `crushStrength` | `number` | `md->crushStrength` | [rts/Lua/LuaUnitDefs.cpp:462](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L462) |
| `isSubmarine` | `boolean` | `md->isSubmarine` | [rts/Lua/LuaUnitDefs.cpp:463](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L463) |
| `heatMapping` | `boolean` | `md->heatMapping` | [rts/Lua/LuaUnitDefs.cpp:465](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L465) |
| `heatMod` | `number` | `md->heatMod` | [rts/Lua/LuaUnitDefs.cpp:466](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L466) |
| `heatProduced` | `number` | `md->heatProduced` | [rts/Lua/LuaUnitDefs.cpp:467](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L467) |
| `name` | `string` | `md->name` | [rts/Lua/LuaUnitDefs.cpp:469](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L469) |
