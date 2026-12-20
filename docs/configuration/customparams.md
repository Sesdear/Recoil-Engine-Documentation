# `customParams` в определениях

`customParams` — стандартное поле определений `UnitDef`, `WeaponDef` и
`FeatureDef`, в которое игра может положить произвольные пары «ключ →
значение». Движок эти значения не интерпретирует: они читаются Lua-кодом
игры (гаджетами и виджетами) и нужны, чтобы связывать баланс, поведение и
визуальные признаки с типами юнитов, оружия и фич без хардкода имён.

## Что это такое

`customParams` — обычная вложенная Lua-таблица внутри определения. Например,
у типа юнита можно указать класс брони, горючесть и нестандартный бонус к
урону. При загрузке определений движок сохраняет такие пары как строки, а
затем отдаёт их в Lua через `UnitDefs[id].customParams`,
`WeaponDefs[id].customParams` и `FeatureDefs[id].customParams`.

Важно: `customParams` **не** меняет поведение движка сам по себе. Любые
правила (урон, захват, горючесть и т.п.) должен реализовать Lua-код игры или
движок рендера.

## Зачем это нужно

Представьте RTS-игру, где:

- лёгкая техника (`armor_class = "light"`) получает повышенный урон от
  огня;
- некоторые юниты горючи (`flammable = 1`);
- отдельные юниты можно захватить (`can_be_captured = true`);
- гаджет выдаёт бонус к урону по параметру `my_weapon_damage_bonus`.

Все эти признаки живут в определениях рядом с балансом, а гаджет читает их
при инициализации или при событии. Это удобнее, чем проверять имена юнитов
(`if unitDefName == "tank"`) в каждом месте кода.

## Как задаётся в определении

В файле юнита (`units/light_tank.lua`) добавьте вложенную таблицу
`customParams`:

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

Значения могут быть строками, числами и булевыми, но после загрузки движком
все они становятся строками (см. ниже). Ключи в примере намеренно
«плоские», без вложенных таблиц.

### Постобработка определений

Изменять или добавлять `customParams` можно и в посте
`gamedata/unitdefs_post.lua` (см.
[`unit-types-basics.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/unit-types-basics.md)).
Пример ниже сначала приводит ключи таблиц к нижнему регистру через
`lowerkeys`, а затем добавляет параметр:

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

> В Lua-таблицах `UnitDefs`/`WeaponDefs`/`FeatureDefs` поле называется
> `customParams` (верблюжий регистр). В исходных def-файлах игры ключи часто
> оставляют как есть, а после `lowerkeys` обращение идёт как
> `unitDef.customparams`. Имена ключей внутри `UnitDefs` зависят от того,
> применялся ли `lowerkeys` в вашем посте, — проверяйте свою игру.

## Как читать из Lua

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

Обратите внимание: `cp.flammable` — это строка `"1"`, поэтому для числа
используется `tonumber`. Булево `true` из определения приходит как строка
`"1"`, а `false` — как `"0"`.

## Описание параметров

| Параметр | Тип в определении | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `customParams` | table | пустая таблица / отсутствует | Контейнер произвольных пар «ключ → значение» для Lua-кода | `customParams = { armor_class = "light" }` |
| ключ (`flammable`, `armor_class`, ...) | string | — | Произвольное имя параметра; рекомендуется префикс игры/мода | `mymod_flammable = 1` |
| значение | string / number / boolean | — | Данные параметра; после загрузки движком становится строкой | `can_be_captured = true` → `"1"` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `cp.flammable == 1` всегда `false` | Движок хранит значения как строки | Используйте `tonumber(cp.flammable) == 1` или сравнение со строкой |
| Вложенная таблица в `customParams` пропала | `LuaTable::GetMap` сохраняет только скалярные строки/числа/булевы; таблицы игнорируются | Разложите данные на плоские ключи или храните сложные данные в отдельном Lua-файле/`modoptions` |
| `ud.customParams` равен `nil` после `lowerkeys` | `lowerkeys` переименовал поле в `customparams` | Обращайтесь к `ud.customparams` либо не применяйте `lowerkeys` к этому полю |
| Правило из `customParams` не работает | Движок не интерпретирует `customParams`; нужен Lua-гаджет/виджет | Реализуйте логику в Lua и проверьте вызов по событию |
| Тормоза в `UnitDamaged`/`GameFrame` | Каждое обращение `UnitDefs[id].customParams` создаёт новую Lua-таблицу (`CustomParamsTable`) и требует C++-поиска | Постройте кэш `defID -> value` один раз при инициализации ([../performance/level2-lua.md](../performance/level2-lua.md)) |
| Путаница с `modoptions`/`RulesParams` | Это разные механизмы: `modoptions` — опции матча, `RulesParams` — динамика во время матча, `customParams` — статические данные дефов | Сверьтесь с [modoptions.md](modoptions.md) и [../lua-api/index.md](../lua-api/index.md) |

## Рекомендации и ограничения

- `customParams` не влияет на движок: любые правила должен реализовать
  Lua-код (gadget/widget) или игра.
- Используйте понятные префиксы/пространства имён (например,
  `mymod_...`/`armor_class`), чтобы избегать конфликтов между играми и
  модами; документация `wupget.md` рекомендует использовать `customparams`
  для поведения вместо хардкода имён юнитов.
- Все значения — строки; не храните вложенные таблицы (они будут отброшены).
  Для сложных данных используйте отдельные Lua-файлы/таблицы или
  `modoptions`.
- `customParams` **не** заменяет:
  - `modinfo.lua` (метаданные архива; там `customParams` не читается);
  - `modoptions` (опции матча из start script);
  - `modrules` (правила движка);
  - `RulesParams` (динамические параметры времени игры).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    В pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` значения
    хранятся как `spring::unordered_map<std::string, std::string>`.

    | Def | Чтение из файла def | Хранение | Lua-доступ |
    |---|---|---|---|
    | UnitDef | `udTable.SubTable("customParams").GetMap(customParams)` ([`UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L716-L723)) | `SolidObjectDef::customParams` | `UnitDefs[id].customParams` ([`LuaUnitDefs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L593)) |
    | WeaponDef | `wdTable.SubTable("customParams").GetMap(customParams)` ([`WeaponDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L566)) | `WeaponDef::customParams` | `WeaponDefs[id].customParams` ([`LuaWeaponDefs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaWeaponDefs.cpp#L447)) |
    | FeatureDef | `fdTable.SubTable("customParams").GetMap(fd.customParams)` ([`FeatureDefHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L154)) | `SolidObjectDef::customParams` | `FeatureDefs[id].customParams` ([`LuaFeatureDefs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L344)) |

    Определение `WEAPONDUMMYTAG(table, customParams)` говорит: «A table of
    arbitrary string key-value pairs, for use by Lua gadgets (no engine
    meaning)» ([`WeaponDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L46)).

    `LuaTable::GetMap(spring::unordered_map<std::string, std::string>&)`
    ([`LuaParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaParser.cpp#L1368-L1390)):

    - ключи — только строки (`lua_israwstring`);
    - значения:
      - строки и **числа** (в Lua 5.1 `lua_isstring` истинно для чисел; число
        преобразуется через `lua_tostring`) сохраняются как строки;
      - `boolean` преобразуется в `"1"` (true) или `"0"` (false);
      - таблицы, функции, userdata игнорируются (не попадают в `customParams`).

    Следовательно, после чтения движком **все значения строковые**; при
    доступе из Lua `Defs[id].customParams.foo` вернёт строку (или `nil`), а не
    число/булево. Для числовых параметров используйте `tonumber(...)`; для
    флагов — сравнение со строкой `"1"`/`"true"` (или соглашение игры). В
    Lua-прослойке `CustomParamsTable` создаёт таблицу со строковыми значениями
    ([`LuaUnitDefs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L289-L301)).

??? info "Источники и проверка достоверности"
    Исходники pinned commit: `rts/Sim/Units/UnitDef.cpp`,
    `rts/Sim/Weapons/WeaponDef.cpp/.h`,
    `rts/Sim/Features/FeatureDefHandler.cpp`, `rts/Lua/LuaParser.cpp`,
    `rts/Lua/LuaUnitDefs.cpp`, `LuaWeaponDefs.cpp`, `LuaFeatureDefs.cpp`,
    `doc/site/content/docs/guides/getting-started/unit-types-basics.md`.
    Поведение `GetMap` и `CustomParamsTable` подтверждено по исходникам
    (`VERIFIED_SOURCE`).

## Связанные материалы

- [Внешний документ движка: `unit-types-basics.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/unit-types-basics.md)
- [modoptions.md](modoptions.md), [modrules.md](modrules.md),
  [modinfo.md](modinfo.md)
- [../lua/index.md](../lua/index.md), [../lua-api/index.md](../lua-api/index.md)
- [../performance/level2-lua.md](../performance/level2-lua.md)
