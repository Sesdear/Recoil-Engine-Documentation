# `customParams` в определениях

`customParams` — стандартное поле UnitDef/WeaponDef/FeatureDef, содержимое
которого движок не интерпретирует: это произвольные пары «ключ → значение»
для игры (читаются из Lua-гаджетов/виджетов). В pinned commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` значения хранятся как
`spring::unordered_map<std::string, std::string>`.

## Где поддерживается

| Def | Чтение из файла def | Хранение | Lua-доступ |
|---|---|---|---|
| UnitDef | `udTable.SubTable("customParams").GetMap(customParams)` ([`UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L716-L723)) | `SolidObjectDef::customParams` | `UnitDefs[id].customParams` ([`LuaUnitDefs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L593)) |
| WeaponDef | `wdTable.SubTable("customParams").GetMap(customParams)` ([`WeaponDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L566)) | `WeaponDef::customParams` | `WeaponDefs[id].customParams` ([`LuaWeaponDefs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaWeaponDefs.cpp#L447)) |
| FeatureDef | `fdTable.SubTable("customParams").GetMap(fd.customParams)` ([`FeatureDefHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L154)) | `SolidObjectDef::customParams` | `FeatureDefs[id].customParams` ([`LuaFeatureDefs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L344)) |

Определение `WEAPONDUMMYTAG(table, customParams)` говорит: «A table of arbitrary
string key-value pairs, for use by Lua gadgets (no engine meaning)»
([`WeaponDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L46)).

## Типы и преобразования

`LuaTable::GetMap(spring::unordered_map<std::string, std::string>&)`
([`LuaParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaParser.cpp#L1368-L1390)):

- ключи — только строки (`lua_israwstring`);
- значения:
  - строки и **числа** (в Lua 5.1 `lua_isstring` истинно для чисел; число
    преобразуется через `lua_tostring`) сохраняются как строки;
  - `boolean` преобразуется в `"1"` (true) или `"0"` (false);
  - таблицы, функции, userdata игнорируются (не попадают в `customParams`).

Следовательно, после чтения движком **все значения строковые**; при доступе
из Lua `Defs[id].customParams.foo` вернёт строку (или `nil`), а не число/булево.
Для числовых параметров используйте `tonumber(...)`; для флагов — сравнение
со строкой `"1"`/`"true"` (или соглашение игры). В Lua-прослойке
`CustomParamsTable` создаёт таблицу со строковыми значениями
([`LuaUnitDefs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L289-L301)).

## Пример в def

```lua
-- units/light_tank.lua
return {
    light_tank = {
        health = 100,
        maxVelocity = 1,
        customParams = {
            flammable = 1,
            armor_class = "light",
            can_be_captured = true,
            my_weapon_damage_bonus = 0.25,
        },
    },
}
```

В посте `gamedata/unitdefs_post.lua` (см.
[`unit-types-basics.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/unit-types-basics.md)):

```lua
for unitDefName, unitDef in pairs(UnitDefs) do
    UnitDefs[unitDefName] = lowerkeys(unitDef)
end
for unitDefName, unitDef in pairs(UnitDefs) do
    if unitDef.customparams then
        unitDef.customparams.tech_level_required = 4
    end
end
```

## Чтение в Lua

```lua
local function unitCustomParams(unitID)
    local defID = Spring.GetUnitDefID(unitID)
    if not defID then return nil end
    local ud = UnitDefs[defID]
    return ud and ud.customParams or nil
end

local cp = unitCustomParams(someUnitID)
if cp then
    local flammable = tonumber(cp.flammable) == 1
    local cls = cp.armor_class -- строка или nil
    Spring.Echo("flammable:", flammable, "class:", cls)
end
```

> В Lua-таблицах `UnitDefs`/`WeaponDefs`/`FeatureDefs` поле называется
> `customParams` (верблюжий регистр), а в исходных def-файлах игры ключи часто
> оставляют как есть (обращение в Lua — `unitDef.customparams` после
> `lowerkeys`). Имена ключей в Lua `UnitDefs` зависят от того, применялся ли
> `lowerkeys` в посте; проверяйте свою игру.

## Рекомендации и ограничения

- `customParams` не влияет на движок: любые правила должен реализовать
  Lua-код (gadget/widget) или игра.
- Используйте понятные префиксы/пространства имён (например,
  `mymod_...`/`armor_class`), чтобы избегать конфликтов между играми и
  модами; документация `wupget.md` рекомендует использовать customparams для
  поведения вместо хардкода имён юнитов.
- Все значения — строки; не храните вложенные таблицы (они будут отброшены).
  Для сложных данных используйте отдельные Lua-файлы/таблицы или
  `modoptions`.
- `customParams` **не** заменяет:
  - `modinfo.lua` (метаданные архива; там `customParams` не читается);
  - `modoptions` (опции матча из start script);
  - `modrules` (правила движка);
  - `RulesParams` (динамические параметры времени игры).
- В частых callin'ах (`UnitDamaged`, `UnitCreated`, `GameFrame`) не
  обращайтесь к `UnitDefs[id].customParams` каждый раз: это создаёт новую
  Lua-таблицу при каждом обращении (`CustomParamsTable`) и требует C++-поиска.
  Постройте кэш `defID -> value` один раз при инициализации
  ([../performance/level2-lua.md](../performance/level2-lua.md)).

## Связанные разделы

- [../guides/getting-started/unit-types-basics.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/unit-types-basics.md)
  (внешний документ движка)
- [modoptions.md](modoptions.md), [modrules.md](modrules.md),
  [modinfo.md](modinfo.md)
- [../lua/index.md](../lua/index.md), [../lua-api/index.md](../lua-api/index.md)
- [../performance/level2-lua.md](../performance/level2-lua.md)

## Источники

`rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Weapons/WeaponDef.cpp/.h`,
`rts/Sim/Features/FeatureDefHandler.cpp`, `rts/Lua/LuaParser.cpp`,
`rts/Lua/LuaUnitDefs.cpp`, `LuaWeaponDefs.cpp`, `LuaFeatureDefs.cpp`,
`doc/site/content/docs/guides/getting-started/unit-types-basics.md`.
