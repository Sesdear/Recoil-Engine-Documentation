<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# MoveDefs: allowDirectionalPathing — waterline

[← К справочнику](reference.md)

| Ключ | Тип | По умолчанию | Источник |
|---|---|---|---|
| `allowDirectionalPathing` | `boolean` | `allowDirectionalPathing` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:347](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L347) |
| `allowRawMovement` | `boolean` | `false` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:255](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L255) |
| `allowTerrainCollisions` | `boolean` | `true` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:254](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L254) |
| `avoidMobilesOnPath` | `boolean` | `true` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:253](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L253) |
| `crushStrength` | `number` | `10.0f` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:211](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L211) |
| `depthMod` | `number` | `0.1f` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L226) |
| `depthModParams.constantCoeff` | `number` | `1.0f` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L227) |
| `depthModParams.linearCoeff` | `number` | `moveDefTable.GetFloat("depthMod", 0.1f` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L226) |
| `depthModParams.maxHeight` | `number` | `std::numeric_limits<float>::max(` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:223](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L223) |
| `depthModParams.maxScale` | `number` | `std::numeric_limits<float>::max(` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:224](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L224) |
| `depthModParams.minHeight` | `number` | `0.0f` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:222](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L222) |
| `depthModParams.quadraticCoeff` | `number` | `0.0f` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L225) |
| `flowMapping` | `boolean` | `true` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:258](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L258) |
| `flowMod` | `number` | `1.0f` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L261) |
| `footprintX` | `integer` | `1` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:308](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L308) |
| `footprintZ` | `integer` | `xsizeDef` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:309](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L309) |
| `heatMapping` | `boolean` | `false` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:257](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L257) |
| `heatMod` | `number` | `(1.0f / (GAME_SPEED * 2` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L260) |
| `heatProduced` | `integer` | `GAME_SPEED * 2` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:271](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L271) |
| `height` | `integer` | `defaultHeight` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:345](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L345) |
| `maxSlope` | `number` | `60.0f` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:233](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L233) |
| `maxWaterDepth` | `number` | `GetDefaultMaxWaterDepth(` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L217) |
| `minWaterDepth` | `number` | `GetDefaultMinWaterDepth(` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:216](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L216) |
| `name` | `string` | `""` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L210) |
| `overrideUnitWaterline` | `boolean` | `overrideUnitWaterline` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:337](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L337) |
| `preferShortestPath` | `boolean` | `preferShortestPath` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:348](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L348) |
| `slopeMod` | `number` | `4.0f / (maxSlope + 0.001f` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:284](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L284) |
| `speedModClass` | `integer` | `-1` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L100) |
| `speedModMults.mobileBusyMult` | `number` | `1.0f /*0.10f*/` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:249](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L249) |
| `speedModMults.mobileIdleMult` | `number` | `1.0f /*0.35f*/` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L250) |
| `speedModMults.mobileMoveMult` | `number` | `1.0f /*0.65f*/` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:251](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L251) |
| `subMarine` | `boolean` | `false` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L245) |
| `waterline` | `integer` | `defaultWaterline` | [rts/Sim/MoveTypes/MoveDefHandler.cpp:336](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L336) |
