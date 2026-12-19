<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# FeatureDefs: autoreclaim — zsize

[← К справочнику](reference.md)

Сгенерированная справочная таблица; практическое руководство — [к разделу](index.md).

| Поле | Тип | Доступ | Изменяемо (editDefs) | Устарело | C++ доступ | Источник |
|---|---|---|---|---|---|---|
| `autoreclaim` | `boolean` | поле | да | нет | `fd.autoreclaim` | [rts/Lua/LuaFeatureDefs.cpp:367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L367) |
| `blocking` | `boolean` | поле | да | нет | `fd.collidable` | [rts/Lua/LuaFeatureDefs.cpp:368](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L368) |
| `burnable` | `boolean` | поле | да | нет | `fd.burnable` | [rts/Lua/LuaFeatureDefs.cpp:369](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L369) |
| `collisionVolume` | `function` | getter (`ColVolTable`) | нет | нет | `fd.collisionVolume` | [rts/Lua/LuaFeatureDefs.cpp:334](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L334) |
| `customParams` | `function` | getter (`CustomParamsTable`) | нет | нет | `fd.customParams` | [rts/Lua/LuaFeatureDefs.cpp:344](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L344) |
| `deathFeature` | `deprecated-key` | deprecated getter | нет | да | `` | [rts/Lua/LuaFeatureDefs.cpp:386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L386) |
| `deathFeatureID` | `integer` | поле | да | нет | `fd.deathFeatureDefID` | [rts/Lua/LuaFeatureDefs.cpp:347](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L347) |
| `destructable` | `boolean` | поле | да | нет | `fd.destructable` | [rts/Lua/LuaFeatureDefs.cpp:365](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L365) |
| `drawType` | `integer` | поле | да | нет | `fd.drawType` | [rts/Lua/LuaFeatureDefs.cpp:362](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L362) |
| `drawTypeString` | `function` | getter (`ModelDrawType`) | нет | нет | `fd` | [rts/Lua/LuaFeatureDefs.cpp:342](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L342) |
| `energy` | `number` | поле | да | нет | `fd.cost.energy` | [rts/Lua/LuaFeatureDefs.cpp:353](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L353) |
| `floating` | `boolean` | поле | да | нет | `fd.floating` | [rts/Lua/LuaFeatureDefs.cpp:370](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L370) |
| `geoThermal` | `boolean` | поле | да | нет | `fd.geoThermal` | [rts/Lua/LuaFeatureDefs.cpp:371](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L371) |
| `height` | `function` | getter (`ModelHeight`) | нет | нет | `fd` | [rts/Lua/LuaFeatureDefs.cpp:340](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L340) |
| `id` | `integer` | поле | да | нет | `fd.id` | [rts/Lua/LuaFeatureDefs.cpp:346](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L346) |
| `mass` | `number` | поле | да | нет | `fd.mass` | [rts/Lua/LuaFeatureDefs.cpp:357](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L357) |
| `maxHealth` | `number` | поле | да | нет | `fd.health` | [rts/Lua/LuaFeatureDefs.cpp:354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L354) |
| `maxx` | `deprecated-key` | deprecated getter | нет | да | `` | [rts/Lua/LuaFeatureDefs.cpp:383](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L383) |
| `maxy` | `deprecated-key` | deprecated getter | нет | да | `` | [rts/Lua/LuaFeatureDefs.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L384) |
| `maxz` | `deprecated-key` | deprecated getter | нет | да | `` | [rts/Lua/LuaFeatureDefs.cpp:385](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L385) |
| `metal` | `number` | поле | да | нет | `fd.cost.metal` | [rts/Lua/LuaFeatureDefs.cpp:352](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L352) |
| `midx` | `deprecated-key` | deprecated getter | нет | да | `` | [rts/Lua/LuaFeatureDefs.cpp:380](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L380) |
| `midy` | `deprecated-key` | deprecated getter | нет | да | `` | [rts/Lua/LuaFeatureDefs.cpp:381](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L381) |
| `midz` | `deprecated-key` | deprecated getter | нет | да | `` | [rts/Lua/LuaFeatureDefs.cpp:382](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L382) |
| `minx` | `deprecated-key` | deprecated getter | нет | да | `` | [rts/Lua/LuaFeatureDefs.cpp:377](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L377) |
| `miny` | `deprecated-key` | deprecated getter | нет | да | `` | [rts/Lua/LuaFeatureDefs.cpp:378](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L378) |
| `minz` | `deprecated-key` | deprecated getter | нет | да | `` | [rts/Lua/LuaFeatureDefs.cpp:379](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L379) |
| `model` | `function` | getter (`ModelTable`) | нет | нет | `fd` | [rts/Lua/LuaFeatureDefs.cpp:333](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L333) |
| `modelname` | `function` | getter (`ModelName`) | нет | нет | `fd` | [rts/Lua/LuaFeatureDefs.cpp:337](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L337) |
| `modelpath` | `function` | getter (`ModelPath`) | нет | нет | `fd` | [rts/Lua/LuaFeatureDefs.cpp:339](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L339) |
| `modeltype` | `function` | getter (`ModelType`) | нет | нет | `fd` | [rts/Lua/LuaFeatureDefs.cpp:338](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L338) |
| `name` | `string` | поле | да | нет | `fd.name` | [rts/Lua/LuaFeatureDefs.cpp:349](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L349) |
| `noSelect` | `boolean` | поле | да | нет | `fd.selectable` | [rts/Lua/LuaFeatureDefs.cpp:372](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L372) |
| `radius` | `function` | getter (`ModelRadius`) | нет | нет | `fd` | [rts/Lua/LuaFeatureDefs.cpp:341](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L341) |
| `reclaimable` | `boolean` | поле | да | нет | `fd.reclaimable` | [rts/Lua/LuaFeatureDefs.cpp:366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L366) |
| `reclaimTime` | `number` | поле | да | нет | `fd.reclaimTime` | [rts/Lua/LuaFeatureDefs.cpp:355](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L355) |
| `resurrectable` | `integer` | поле | да | нет | `fd.resurrectable` | [rts/Lua/LuaFeatureDefs.cpp:373](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L373) |
| `selectionVolume` | `function` | getter (`ColVolTable`) | нет | нет | `fd.selectionVolume` | [rts/Lua/LuaFeatureDefs.cpp:335](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L335) |
| `smokeTime` | `integer` | поле | да | нет | `fd.smokeTime` | [rts/Lua/LuaFeatureDefs.cpp:375](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L375) |
| `tooltip` | `string` | поле | да | нет | `fd.description` | [rts/Lua/LuaFeatureDefs.cpp:350](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L350) |
| `upright` | `boolean` | поле | да | нет | `fd.upright` | [rts/Lua/LuaFeatureDefs.cpp:364](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L364) |
| `xsize` | `integer` | поле | да | нет | `fd.xsize` | [rts/Lua/LuaFeatureDefs.cpp:359](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L359) |
| `zsize` | `integer` | поле | да | нет | `fd.zsize` | [rts/Lua/LuaFeatureDefs.cpp:360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L360) |

*Для строк с доступом `getter` тип `function` в таблице означает регистрацию через C++ функцию: при обращении к полю в Lua возвращается значение (boolean, string, number или таблица), а не функция.*
