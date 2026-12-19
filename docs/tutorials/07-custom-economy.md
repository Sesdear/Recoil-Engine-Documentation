---
hide:
  - footer
---

# Урок 07. Своя экономика

**Цели:** сделать «исследовательские очки» (произвольный ресурс) в synced-гаджете, начислять их за уничтожение врагов, публиковать через `RulesParam` и показывать в HUD; добавить трату очков на бонус металла.  
**Статус:** API сверены с `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`, `LuaRulesParams.h`; **в движке не запускалось** (`PARTIAL`).

## Предварительные знания

- Уроки [04-first-gadget.md](04-first-gadget.md), [06-hud-and-commands.md](06-hud-and-commands.md).
- [../gadgets/communication.md](../gadgets/communication.md), [../gadgets/synced-vs-unsynced.md](../gadgets/synced-vs-unsynced.md).

## Важно о ресурсах движка

В Recoil **нативно есть только metal и energy** (плюс storage), доступные через `Spring.GetTeamResources`, `Spring.AddTeamResource`, `Spring.SetTeamResource` ([`LuaSyncedRead.cpp#L1831`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1831), [`LuaSyncedCtrl.cpp#L1190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190)). Любая «третья валюта» — это соглашение игры: храните её в `RulesParam` (и/или `GG`/таблицах Lua) и реализуйте расход/начисление сами. Движок не покажет её в своём Resource Bar и не учтёт в storage.

## Шаги

### 1. Гаджет экономики `LuaRules/Gadgets/research_economy.lua`

```lua
-- LuaRules/Gadgets/research_economy.lua
function gadget:GetInfo()
    return {
        name    = "Research Economy",
        desc    = "Исследовательские очки: начисление, трата, отображение в UI",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local TICK_FRAMES = 30      -- раз в секунду
local RESEARCH_PER_TICK = 1 -- базовый доход
local KILL_REWARD = 5        -- за уничтожение вражеского юнита
local SPEND_COST = 10
local SPEND_METAL = 100

local research = {} -- teamID -> number (кэш и для синхронизации)

local function SetResearch(teamID, value)
    research[teamID] = value
    Spring.SetTeamRulesParam(teamID, "research", value, { public = true })
end

local function GetResearch(teamID)
    local v = research[teamID]
    if v == nil then
        v = tonumber(Spring.GetTeamRulesParam(teamID, "research")) or 0
        research[teamID] = v
    end
    return v
end

local function InitTeams()
    local gaia = Spring.GetGaiaTeamID()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia then
            SetResearch(teamID, 0)
        end
    end
end

function gadget:Initialize()
    InitTeams()

    gadgetHandler:AddChatAction("spend", function(cmd, line, words, playerID)
        local teamID
        for _, t in ipairs(Spring.GetTeamList()) do
            local leader = select(2, Spring.GetTeamInfo(t))
            if leader == playerID then
                teamID = t
                break
            end
        end
        if not teamID then
            Spring.Echo("[research] player has no team")
            return true
        end
        local cur = GetResearch(teamID)
        if cur < SPEND_COST then
            Spring.Echo("[research] not enough research:", cur, "/", SPEND_COST)
            return true
        end
        SetResearch(teamID, cur - SPEND_COST)
        Spring.AddTeamResource(teamID, "m", SPEND_METAL)
        Spring.Echo(string.format("[research] team %d spent %d research -> +%d metal",
            teamID, SPEND_COST, SPEND_METAL))
        return true
    end, " : тратит 10 research на +100 metal")
end

function gadget:GameFrame(frame)
    if frame % TICK_FRAMES ~= 0 then
        return
    end
    local gaia = Spring.GetGaiaTeamID()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia then
            SetResearch(teamID, GetResearch(teamID) + RESEARCH_PER_TICK)
        end
    end
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam, attackerID, attackerDefID, attackerTeamID)
    if attackerTeamID and attackerTeamID >= 0 and attackerTeamID ~= unitTeam then
        if Spring.AreTeamsAllied(attackerTeamID, unitTeam) then
            return
        end
        SetResearch(attackerTeamID, GetResearch(attackerTeamID) + KILL_REWARD)
    end
end

function gadget:Shutdown()
    gadgetHandler:RemoveChatAction("spend")
end
```

- `Spring.SetTeamRulesParam(teamID, name, value, losAccess)` / `GetTeamRulesParam` — штатный способ передать произвольное число в LuaUI ([`LuaSyncedCtrl.cpp#L1628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1628), [`LuaSyncedRead.cpp#L1178`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1178)); таблица `{ public = true }` разрешает чтение из LuaUI.
- Сигнатура `UnitDestroyed` в `LuaHandle.cpp`: `unitID, unitDefID, unitTeam, attackerID, attackerDefID, attackerTeam, weaponDefID` — шестой аргумент в примере назван `attackerTeamID` ([`LuaHandle.cpp#L1253`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1253)).
- `Spring.AreTeamsAllied` есть в `LuaSyncedRead` ([`LuaSyncedRead.cpp#L2373`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2373)).
- Храните `research` в synced-таблице и обновляйте RulesParam при изменении; не читайте RulesParam каждый кадр без нужды.

### 2. Отображение в HUD

Добавьте в свой HUD-виджет (урок 05/06):

```lua
function widget:DrawScreen()
    if Spring.IsGUIHidden() then return end
    local vsx, vsy = Spring.GetViewGeometry()
    local team = Spring.GetMyTeamID()
    local research = Spring.GetTeamRulesParam(team, "research") or 0
    gl.Color(1, 1, 1, 1)
    gl.Text(string.format("Research: %.0f", research), 20, vsy - 100, 14, "v")
end
```

`GetTeamRulesParam` — функция `LuaSyncedRead`, доступная в LuaUI ([`LuaUI.cpp#L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L128)). Для более сложного UI можно передавать значение в RmlUi data model (`dm.research = ...`).

### 3. Проверьте

1. Запустите игру, подождите несколько секунд: `/luarules spend` должен сообщать `not enough research`, затем списывать очки и начислять металл.
2. Уничтожьте вражеский юнит (например, `/cheat`, создайте врага и атакуйте) — счётчик вырастет на 5.
3. HUD показывает `Research: N`.

## Ожидаемый результат

- В `infolog.txt` видны сообщения об инициализации гаджета и результат `/luarules spend`.
- `GetTeamRulesParam(team, "research")` возвращает число, растущее на 1/с и +5 за уничтожение врага.
- Металл команды увеличивается на 100 при трате 10 research.

## Как проверить статически

```bash
luac -p LuaRules/Gadgets/research_economy.lua
```

## Типичные ошибки

- Забыли `return false` для unsynced: файл пытается вызвать `Spring.SetTeamRulesParam` в `draw.lua`, где этих функций нет.
- `losAccess` не `{ public = true }` — LuaUI не увидит значение (для команд по умолчанию `private`/`allied` маски, см. [`LuaRulesParams.h#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L14)).
- `UnitDestroyed` считает союзные или свои юниты — проверяйте `attackerTeamID ~= unitTeam` и `AreTeamsAllied`.
- `Spring.AddTeamResource` влияет на статистику дохода (income); для «тихой» установки используйте `Spring.SetTeamResource` ([`LuaSyncedCtrl.cpp#L1190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190), [`LuaSyncedCtrl.cpp#L1322`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1322)).
- После `/luarules reload` таблица `research` создаётся заново и `Initialize` обнуляет RulesParam; если нужна устойчивость к reload, читайте существующее значение перед обнулением.

## Ссылки

- [../cookbook/custom-resource.md](../cookbook/custom-resource.md) · [../cookbook/read-rules-params.md](../cookbook/read-rules-params.md) · [../gadgets/communication.md](../gadgets/communication.md)

<div class="lesson-nav" markdown>

[← HUD и команды](06-hud-and-commands.md){ .md-button }

[Далее: AI-противник →](08-ai-opponent.md){ .md-button .md-button--primary .lesson-next }

</div>
