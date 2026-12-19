# Примеры Gadget'ов

**Статус:** примеры синтаксически проверены (`luac -p`, Lua 5.4; код совместим с Lua 5.1), в движке **не запускались** (`PARTIAL`). Имена API сверены с `inventory/lua-api.json` и исходниками `2026.11.11`.

## 1. Счётчик ресурсов и периодический доход

Задача: начислять команде дополнительный металл/энергию и хранить счётчик в RulesParam для UI.

```lua
-- LuaRules/Gadgets/economy_bonus.lua
function gadget:GetInfo()
    return {
        name = "Economy Bonus",
        desc = "+1 metal/s and +2 energy/s for each living team",
        author = "Me",
        license = "GPL-3.0-or-later",
        layer = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local TICK_FRAMES = 30 -- 30 sim frames == 1 second at 30 Hz
local METAL_PER_TICK = 1
local ENERGY_PER_TICK = 2

function gadget:Initialize()
    GG.economyBonus = GG.economyBonus or { totalMetal = 0 }
end

function gadget:GameFrame(frame)
    if frame % TICK_FRAMES ~= 0 then
        return
    end

    local gaia = Spring.GetGaiaTeamID()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia then
            Spring.AddTeamResource(teamID, "m", METAL_PER_TICK)
            Spring.AddTeamResource(teamID, "e", ENERGY_PER_TICK)
        end
    end

    GG.economyBonus.totalMetal = GG.economyBonus.totalMetal + METAL_PER_TICK
    Spring.SetGameRulesParam("economy_bonus_total_metal", GG.economyBonus.totalMetal)
end
```

Используемые API: `Spring.GetTeamList`, `Spring.GetGaiaTeamID`, `Spring.AddTeamResource`, `Spring.SetGameRulesParam` ([`LuaSyncedCtrl.cpp#L1190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190), [`LuaSyncedCtrl.cpp#L1614`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1614)). `AddTeamResource` учитывается в статистике как доход; для установки без дохода используйте `Spring.SetTeamResource`.

## 2. Автоматический спавн стартового юнита

```lua
-- LuaRules/Gadgets/auto_spawn.lua
function gadget:GetInfo()
    return { name = "Auto Spawn", desc = "Spawns one unit per team on GameStart",
             author = "Me", license = "GPL-3.0-or-later", layer = 10, enabled = true }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local UNIT_NAME = "aurora_builder" -- имя unit def должно существовать

function gadget:GameStart()
    if #Spring.GetAllUnits() > 0 then
        return
    end
    local gaia = Spring.GetGaiaTeamID()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia then
            local x, y, z = Spring.GetTeamStartPosition(teamID)
            if x and z then
                y = y or Spring.GetGroundHeight(x, z)
                local unitID = Spring.CreateUnit(UNIT_NAME, x, y, z, "south", teamID)
                if unitID then
                    Spring.SetUnitRulesParam(unitID, "starter", 1, { public = true })
                end
            end
        end
    end
end
```

`Spring.CreateUnit` возвращает `UnitID` или `nil` ([`LuaSyncedCtrl.cpp#L1853`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1853)); `GetTeamStartPosition` может вернуть `nil` при отсутствии стартовой позиции. Официальный пример с аналогичной логикой — `cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua`.

## 3. Правила победы

```lua
-- LuaRules/Gadgets/win_condition.lua
function gadget:GetInfo()
    return { name = "Last Ally Team Standing", desc = "GameOver when one allyteam remains",
             author = "Me", license = "GPL-3.0-or-later", layer = 100, enabled = true }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local gameOverSent = false

local function CheckWinner()
    if gameOverSent then
        return
    end
    local gaia = Spring.GetGaiaTeamID()
    local aliveAllyTeams = {}
    local aliveCount = 0
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia and Spring.GetTeamUnitCount(teamID) > 0 then
            local allyTeamID = Spring.GetTeamAllyTeamID(teamID)
            if allyTeamID and not aliveAllyTeams[allyTeamID] then
                aliveAllyTeams[allyTeamID] = true
                aliveCount = aliveCount + 1
            end
        end
    end
    if aliveCount == 1 then
        local winners = {}
        for allyTeamID in pairs(aliveAllyTeams) do
            winners[#winners + 1] = allyTeamID
        end
        gameOverSent = Spring.GameOver(winners) ~= nil
    end
end

function gadget:GameStart()
    CheckWinner()
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
    CheckWinner()
end
```

`Spring.GameOver(winningAllyTeamIDs)` принимает **массив ID союзных команд (AllyTeamID)** и возвращает число команд, которым объявлена победа; без аргументов — ничья/неопределённый исход ([`LuaSyncedCtrl.cpp#L1119`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1119)). Штатный образец с более полным учётом игроков, AI и настроек `teamdeathmode` — [`game_end.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua) (там вызывается `GameOver(winners)` со списком AllyTeamID, [`game_end.lua#L247`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L247)). `Spring.GetTeamAllyTeamID(teamID)` и `Spring.GetTeamUnitCount(teamID)` — synced-read API ([`LuaSyncedRead.cpp#L1816`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1816)).

## 4. Синхронизация данных в UI

```lua
-- LuaRules/Gadgets/score_sync.lua (synced + unsynced в одном файле)
function gadget:GetInfo()
    return { name = "Score Sync", desc = "Sends score to LuaUI via RulesParams",
             author = "Me", license = "GPL-3.0-or-later", layer = 0, enabled = true }
end

if gadgetHandler:IsSyncedCode() then
    function gadget:UnitDestroyed(unitID, unitDefID, unitTeam, attackerID, attackerDefID, attackerTeamID)
        if attackerTeamID and attackerTeamID >= 0 and attackerTeamID ~= unitTeam then
            local prev = Spring.GetTeamRulesParam(attackerTeamID, "score") or 0
            Spring.SetTeamRulesParam(attackerTeamID, "score", prev + 1, { public = true })
        end
    end
else
    function gadget:Initialize()
        Spring.Echo("Score sync unsynced side ready")
    end
end
```

В LuaUI счёт читается через `Spring.GetTeamRulesParam(teamID, "score")` (для команд/юнитов — `Spring.GetUnitRulesParam`). Публичный параметр `{ public = true }` виден всем; без него LuaUI может не увидеть значение. См. [synced-vs-unsynced.md](synced-vs-unsynced.md) и [communication.md](communication.md).

## 5. Официальные примеры в исходниках

| Файл | Тема |
|---|---|
| [`LuaGadgets/Gadgets/game_spawn.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua) | спавн стартовых юнитов, установка ресурсов |
| [`LuaGadgets/Gadgets/game_end.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua) | условия победы, `GameOver` |
| [`LuaGadgets/Gadgets/cmd_doline.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/cmd_doline.lua) | чат-команды, `loadstring` в отладочных командах |
| [`LuaGadgets/Gadgets/cmd_nocost.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/cmd_nocost.lua) | `AddChatAction`, `Script.AddActionFallback`, `SetUnitCosts` |
| [`LuaGadgets/Gadgets/share_control.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/share_control.lua), `share_levels.lua`, `share_no_builders.lua` | шаринг юнитов/ресурсов |
| [`LuaGadgets/Gadgets/unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua) | фреймворк Lua unit scripts |

## Ссылки

- [index.md](index.md) · [lifecycle.md](lifecycle.md) · [gadget-api.md](gadget-api.md) · [synced-vs-unsynced.md](synced-vs-unsynced.md) · [communication.md](communication.md)
