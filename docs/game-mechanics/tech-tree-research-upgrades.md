# Технологии, исследования и улучшения (tech tree)

**Статус:** нативной системы исследований/технологий/улучшений в Recoil Engine `2026.11.11` **нет** — `UNSUPPORTED`. Ниже описаны проверенные по исходникам примитивы, из которых строится tech tree в synced Lua (`EXPERIMENTAL`: рабочий паттерн, но не запускавшийся в движке и не являющийся частью движка), и границы применимости.

## Что есть в движке, а чего нет

| Возможность | Нативная поддержка | Примитивы для реализации |
|---|---|---|
| Стоимость/время постройки юнита | Да (`UnitDef`) | — |
| Очередь производства | Да (`CFactoryCAI`) | — |
| **Исследование технологии за ресурсы/время** | **Нет** | `TeamRulesParam`, `GameFrame`, `GetTeamResources`/`UseTeamResource`, `Spring.Echo`/UI |
| **Дерево зависимостей (prerequisites)** | **Нет** | Таблицы Lua + `TeamRulesParam`/`UnitRulesParam` |
| **Скрытие/разблокировка кнопок постройки** | Частично: кнопки можно добавлять/удалять через `InsertUnitCmdDesc`/`RemoveUnitCmdDesc` | `HandleBuildOptionInsertion`/`Removal`, `AllowCommand`, `AllowUnitCreation` |
| **Улучшения юнитов (урон, здоровье, скорость, броня, радиус)** | Частично: есть Lua-сеттеры | `SetUnitMaxHealth`, `SetUnitWeaponState`, `SetUnitWeaponDamages`, `SetUnitArmored`, `SetUnitBuildSpeed`, `SetUnitSensorRadius`, `SetUnitResourcing`, `SetUnitExperience` |
| **Улучшения на уровне команды (доход и т. п.)** | Частично | `SetTeamResource`/склад, `SetTeamShareLevel`, `TeamRulesParam` + пересчёт в Lua |
| **Сохранение открытых технологий** | Только через `RulesParams`/Lua | `.ssf` сериализует LuaRules state; `.slsf` требует `Callins:Save/Load` |

## Как реализовать tech tree

```mermaid
flowchart TD
    T["Игрок жмёт \"Исследовать\"<br/>(UI-кнопка / команда / здание)"]
    T --> V{"Проверка в LuaRules:<br/>prerequisites, стоимость, лимит"}
    V -->|нет| F["Отказ (Spring.Echo / RulesParam)"]
    V -->|да| C["UseTeamResource(team, metal/energy)<br/>или списание в AllowUnitBuildStep"]
    C --> P["TeamRulesParam: tech_xxx = true<br/>researchProgress = 0..1"]
    P --> U["Обновление UI/кнопок:<br/>InsertUnitCmdDesc(-unitDefID)<br/>или AllowCommand/AllowUnitCreation"]
    P --> B["Применить бонусы:<br/>SetUnitMaxHealth / SetUnitWeaponState и др."]
    U --> G["Будущие заказы проверяются в AllowCommand/AllowUnitCreation"]
    B --> S["Состояние сохраняется в LuaRules<br/>(.ssf) или через Save/Load (.slsf)"]
```

### 1. Хранение состояния технологии

Простейший вариант — `TeamRulesParam` (bool/число/строка) ([`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35), `VERIFIED_SOURCE`; подробнее — [../economy/custom-resources.md](../economy/custom-resources.md)):

- `tech_<id> = true` — технология открыта;
- `researching_<id> = 0..1` — прогресс;
- `upgrade_<id>_level = N` — уровень улучшения.

Не храните таблицы в `RulesParam` — только скаляры. Для сложных данных используйте несколько параметров или сериализуйте JSON/строку вручную.

### 2. Исследование как процесс (за ресурсы и время)

В движке нет объекта «исследование», поэтому прогресс ведётся в `GameFrame` (лучше раз в секунду или раз в 15 кадров) и списывается через `Spring.UseTeamResource`. Альтернатива — привязать исследование к зданию/юниту и проверять его присутствие/`beingBuilt`, но это дополнительная логика мода.

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
local TECHS = {
    advanced_tank = {
        costMetal = 800, costEnergy = 1200,
        time = 30,                       -- секунд
        requires = {},                   -- список ID технологий
        unlocks = { "advancedtank" },    -- имена UnitDef
    },
    plasma_weapons = {
        costMetal = 500, costEnergy = 800,
        time = 20,
        requires = { "advanced_tank" },
        unlocks = {},
    },
}

local active = {}   -- teamID -> techID
local progress = {} -- teamID -> { [techID] = 0..1 }

local function hasTech(teamID, techID)
    return Spring.GetTeamRulesParam(teamID, "tech_" .. techID) == true
end

local function canResearch(teamID, techID)
    local def = TECHS[techID]
    if not def or hasTech(teamID, techID) then return false end
    if active[teamID] then return false end
    for _, req in ipairs(def.requires) do
        if not hasTech(teamID, req) then return false end
    end

    local curM, curE = Spring.GetTeamResources(teamID, "metal"),
                       Spring.GetTeamResources(teamID, "energy")
    if curM < def.costMetal or curE < def.costEnergy then return false end

    local okM = Spring.UseTeamResource(teamID, "metal", def.costMetal)
    local okE = okM and Spring.UseTeamResource(teamID, "energy", def.costEnergy)
    if okM and not okE then
        -- Вернуть металл при частичной неудаче: AddTeamResource учитывает incomeMultiplier,
        -- SetTeamResource — нет; для точного возврата используйте SetTeamResource.
        local now = Spring.GetTeamResources(teamID, "metal")
        Spring.SetTeamResource(teamID, "metal", now + def.costMetal)
        return false
    end
    if not (okM and okE) then return false end

    active[teamID] = techID
    progress[teamID] = progress[teamID] or {}
    progress[teamID][techID] = 0
    Spring.SetTeamRulesParam(teamID, "researching", techID)
    Spring.SetTeamRulesParam(teamID, "researchProgress", 0)
    return true
end

local function finishResearch(teamID, techID)
    Spring.SetTeamRulesParam(teamID, "tech_" .. techID, true)
    Spring.SetTeamRulesParam(teamID, "researching", nil)
    Spring.SetTeamRulesParam(teamID, "researchProgress", nil)
    active[teamID] = nil
    progress[teamID][techID] = 1
    -- Здесь же можно уведомить UI/применить бонусы.
end

function GameFrame(frame)
    if frame % 30 ~= 0 then return end   -- раз в секунду (GAME_SPEED = 30)
    local dt = 1
    for teamID, techID in pairs(active) do
        local def = TECHS[techID]
        local p = (progress[teamID][techID] or 0) + dt / def.time
        if p >= 1 then
            finishResearch(teamID, techID)
        else
            progress[teamID][techID] = p
            Spring.SetTeamRulesParam(teamID, "researchProgress", p)
        end
    end
end

function StartResearch(teamID, techID)
    if not canResearch(teamID, techID) then return false end
    Spring.Echo("Research started: " .. techID)
    return true
end
```

Проверено: `Spring.GetTeamResources` возвращает 9 значений, из которых первое — текущее количество; `Spring.UseTeamResource` списывает один ресурс и возвращает `true/false`; `SetTeamResource` устанавливает значение напрямую ([../economy/storage-and-income.md](../economy/storage-and-income.md), [`LuaSyncedCtrl.cpp#L1190-L1370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190-L1370), `VERIFIED_SOURCE`).

> Замечание к примеру: `Spring.GetTeamResources` в реальности возвращает 9 значений; запись `local curM = Spring.GetTeamResources(...)` берёт только первое — это корректно. При частичной неудаче списания возврат металла через `SetTeamResource` не учитывает `incomeMultiplier` и статистику и может быть зажат складом — для продакшена лучше сначала проверить оба ресурса (`Spring.UseTeamResource` с таблицей `{metal=..., energy=...}` списывает только если хватает обоих, см. [../economy/storage-and-income.md](../economy/storage-and-income.md)). В примере показан базовый подход с раздельными списаниями.

### 3. Разблокировка кнопок постройки

Два взаимодополняющих механизма:

**A. Динамическое добавление/удаление описания команды.** `Spring.InsertUnitCmdDesc(unitID, cmdDesc [, index])` и `Spring.RemoveUnitCmdDesc(unitID [, index])` — synced, требуют `FullCtrl` ([`LuaSyncedCtrl.cpp#L8071-L8128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8071-L8128), `VERIFIED_SOURCE`). При вставке описания с `id = -unitDefID` вызывается `HandleBuildOptionInsertion`, который добавляет `cmdID` в `CFactoryCAI::buildOptions` (или `CBuilderCAI::buildOptions`); при удалении — `HandleBuildOptionRemoval`, очищающий соответствующие заказы из очереди ([`CommandAI.cpp#L487-L560`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L487-L560), `VERIFIED_SOURCE`).

`SCommandDescription` (Lua-таблица) поддерживает поля `id, type, name, action, tooltip, texture, cursor, queueing, hidden, disabled, showUnique, onlyTexture, params` ([`ParseCommandDescription`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7980-L8025), [`LuaUtils::PushCommandDesc`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1595-L1627), `VERIFIED_SOURCE`). `nonQueingCommands` (при `queueing=false`) получает ID, и такие команды сразу уходят в `CommandFallback` ([`CommandAI.cpp#L464-L474`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L464-L474), [`CommandAI.cpp#L941-L948`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L941-L948), `VERIFIED_SOURCE`).

**B. Серверная валидация заказов.** Даже если кнопка осталась в `buildOptions`, запретить заказ можно в `AllowCommand` (10 аргументов) или `AllowUnitCreation` ([`LuaHandleSynced.cpp#L610-L700`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L610-L700), `VERIFIED_SOURCE`; подробнее — [custom-commands-and-events.md](custom-commands-and-events.md)).

```lua
-- Иллюстративно; не запускалось. Продолжение примера выше.
local GATED_DEFS = {
    -- unitDefID -> techID
}
-- Заполняется по UnitDefNames[...] при Initialize:
local function initGates()
    for techID, def in pairs(TECHS) do
        if def.unlocks then
            for _, defName in ipairs(def.unlocks) do
                local ud = UnitDefNames[defName]
                if ud then GATED_DEFS[ud.id] = techID end
            end
        end
    end
end

function AllowUnitCreation(unitDefID, builderID, builderTeam)
    local need = GATED_DEFS[unitDefID]
    if need and not hasTech(builderTeam, need) then
        return false, true      -- запретить и удалить заказ из очереди
    end
    return true, true
end

function AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions,
                      cmdTag, playerID, fromSynced, fromLua)
    if cmdID < 0 then
        local need = GATED_DEFS[-cmdID]
        if need and not hasTech(unitTeam, need) then
            return false
        end
    end
    return true
end

function Initialize()
    initGates()
end
```

`AllowUnitCreation` вызывается из `CFactory::QueueBuild` с 3 аргументами (без координат) и из `CBuilderCAI::ExecuteBuildCmd` с 7 аргументами; возвращает `allow, dropOrder` ([`LuaHandleSynced.cpp#L652-L700`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L652-L700), `VERIFIED_SOURCE`).

### 4. Улучшения (upgrades) юнитов

Нативных «множителей улучшений» нет; изменения применяются к конкретным юнитам через Lua-сеттеры или к `UnitDef` до старта (при `editDefsEnabled` и только в отдельных контекстах). Основные функции:

| Функция | Что меняет | Источник | Статус |
|---|---|---|---|
| `Spring.SetUnitMaxHealth(unitID, maxHealth)` | `maxHealth` (текущее здоровье зажимается) | [`LuaSyncedCtrl.cpp#L2407-L2425`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2407-L2425) | `VERIFIED_SOURCE` |
| `Spring.SetUnitHealth(unitID, health \| table)` | `health`, `capture`, `paralyze`, `build` | [`LuaSyncedCtrl.cpp#L2358-L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2358-L2405) | `VERIFIED_SOURCE` |
| `Spring.SetUnitArmored(unitID, armored [, mult])` | Включает/выключает `armoredState` и множитель `armoredMultiple` (отдельного `SetUnitArmor` в API нет — `UNSUPPORTED`) | [`LuaSyncedCtrl.cpp#L2840-L2865`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2840-L2865) | `VERIFIED_SOURCE` |
| `Spring.SetUnitWeaponState(unitID, weaponNum, table \| key, value)` | Параметры оружия (`reloadTime`, `range`, `accuracy`, `burst` и др.); `weaponNum` с 1 | [`LuaSyncedCtrl.cpp#L2444-L2625`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2444-L2625) | `VERIFIED_SOURCE` |
| `Spring.SetUnitWeaponDamages(unitID, weaponNum, { ... } \| key, value)` | Урон по типам брони, `paralyzeDamageTime`, `craterMult`, `dynDamage*` и др.; `weaponNum` с 1 либо `"explode"`/`"selfDestruct"` | [`LuaSyncedCtrl.cpp#L2630-L2770`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2630-L2770) | `VERIFIED_SOURCE` |
| `Spring.SetUnitBuildSpeed(unitID, ...)` | Скорости строителя/фабрики | [`LuaSyncedCtrl.cpp#L3286-L3325`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3286-L3325) | `VERIFIED_SOURCE` |
| `Spring.SetUnitSensorRadius(unitID, type, radius)` | LOS/airLos/radar/sonar/seismic/jammer | [`LuaSyncedCtrl.cpp#L3964-L4009`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3964-L4009) | `VERIFIED_SOURCE` |
| `Spring.SetUnitResourcing(unitID, ...)` | Доход/расход ресурсов (ключи `[u\|c][u\|m][m\|e]`) | [../economy/resources-metal-energy.md](../economy/resources-metal-energy.md) | `VERIFIED_SOURCE` |
| `Spring.SetUnitExperience(unitID, xp)` / `AddUnitExperience` | Опыт и производные бонусы | [`LuaSyncedCtrl.cpp#L2808-L2840`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2808-L2840) | `VERIFIED_SOURCE` |

Пример применения улучшения к существующим и новым юнитам:

```lua
-- Иллюстративно; не запускалось.
local function applyUpgradeToUnit(unitID, upgradeID)
    if upgradeID == "armor1" then
        local hp, maxHp = Spring.GetUnitHealth(unitID)
        Spring.SetUnitMaxHealth(unitID, maxHp * 1.2)
        Spring.SetUnitArmored(unitID, true, 0.8)   -- -20% входящего урона (armoredMultiple)
    elseif upgradeID == "range1" then
        local defID = Spring.GetUnitDefID(unitID)
        local ud = defID and UnitDefs[defID]
        local weapons = (ud and ud.weapons) or {}
        -- weaponNum в Lua API 1-based (LUA_WEAPON_BASE_INDEX = 1).
        for w = 1, #weapons do
            local range = Spring.GetUnitWeaponState(unitID, w, "range")
            if range then
                Spring.SetUnitWeaponState(unitID, w, { range = range * 1.15 })
            end
        end
    end
end
```

> Проверьте формат `WeaponState`/`WeaponDamages` по `inventory/lua-api.json` и вашей версии игры. `Spring.GetUnitWeaponCount` в `LuaSyncedRead` отсутствует — количество оружий берите из `UnitDefs[defID].weapons` (`#weapons`). `GetUnitWeaponState` без имени состояния возвращает 5 устаревших значений, а с именем (`"range"`, `"reloadTime"` и т. п.) — одно число; пример выше использует именованный вариант ([`LuaSyncedRead.cpp#L5191-L5270`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5191-L5270), `VERIFIED_SOURCE`).

## Ограничения и подводные камни

| Проблема | Детали | Статус |
|---|---|---|
| Нет нативной системы исследований | Все проверки, таймеры, стоимость и эффекты — ваш Lua-код | `UNSUPPORTED` (нативно) |
| `AllowCommand` / `AllowUnitBuildStep` вызываются очень часто | Кэшируйте результаты технологий в таблицах Lua и `TeamRulesParam`, не пересчитывайте дерево в каждом вызове | `VERIFIED_SOURCE` (частота вызовов) |
| `InsertUnitCmdDesc` требует `FullCtrl` | В `LuaRules` доступно при стандартных правах; в `LuaUI` — нет (LuaUI не синхронизирован) | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L8071-L8076`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8071-L8076) |
| Сохранение в `.slsf` | Lua-состояние не сериализуется автоматически; сохраняйте технологии через `Callins:Save/Load` (LuaZip) или используйте `.ssf`, где LuaRules state сохраняется | `VERIFIED_SOURCE` (см. [missions-campaigns-save.md](missions-campaigns-save.md)) |
| Изменение `UnitDef` на лету | `UnitDefs[...]` защищены от записи, если `editDefsEnabled == false`; менять `UnitDef` в бою — плохая практика | `VERIFIED_SOURCE` [`LuaUnitDefs.cpp#L158-L178`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L158-L178) |
| Бонусы к юнитам не откатываются при потере технологии | Нужно хранить базовые значения и пересчитывать/откатывать вручную | `EXPERIMENTAL` (Lua-паттерн) |

## Связанные разделы

- [index.md](index.md), [support-matrix.md](support-matrix.md).
- [custom-commands-and-events.md](custom-commands-and-events.md) — `AllowCommand`, `AllowUnitCreation`, `InsertUnitCmdDesc`.
- [../economy/custom-resources.md](../economy/custom-resources.md) — `RulesParams` и пользовательские ресурсы.
- [../economy/storage-and-income.md](../economy/storage-and-income.md) — списание ресурсов.
- [experience-veterancy-statuses.md](experience-veterancy-statuses.md) — статусы/баффы.
- [../construction/repair-reclaim-assist.md](../construction/repair-reclaim-assist.md) — `SetUnitBuildSpeed`, `SetUnitResourcing`.
