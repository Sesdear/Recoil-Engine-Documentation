# Ввести собственный ресурс (исследования, очки, топливо)

**Статус:** `VERIFIED_SOURCE` для `RulesParam`, `GetTeamResources`, `AddTeamResource`, `UseTeamResource`, `SetTeamResource`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Добавить в игру ресурс, которого нет в движке (например, «research points», «supply», «influence»), начислять/тратить его и показывать в HUD.

## Контекст

- В Recoil `2026.11.11` нативно есть только **metal** и **energy** (плюс storage): `Spring.GetTeamResources(teamID, "metal"|"energy")`, `AddTeamResource`, `UseTeamResource`, `SetTeamResource` ([`LuaSyncedRead.cpp#L1831`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1831), [`LuaSyncedCtrl.cpp#L1190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190)).
- Собственный ресурс — это соглашение игры: храните его в synced-таблице гаджета и публикуйте в `TeamRulesParam`/`GameRulesParam` для LuaUI/других контекстов.
- Изменять ресурсы можно только в synced `LuaRules`/`LuaGaia`; чтение `GetTeamResources` в LuaUI ограничено союзными командами.

## Минимальный пример: research points

### Synced-гаджет

```lua
-- LuaRules/Gadgets/research_resource.lua
function gadget:GetInfo()
    return {
        name    = "Research Resource",
        desc    = "Собственный ресурс research: доход, трата, публикация в UI",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local CMD_SPEND = 6001
local TICK_FRAMES = 30 -- 1 секунда при 30 Гц
local INCOME_PER_TICK = 1
local SPEND_COST = 10
local SPEND_METAL = 100

local research = {} -- teamID -> number (synced-кэш)

local function SetResearch(teamID, value)
    research[teamID] = value
    -- Публикуем для LuaUI и других читателей; losAccess — таблица флагов.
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

function gadget:GameStart()
    local gaia = Spring.GetGaiaTeamID()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia then
            SetResearch(teamID, GetResearch(teamID))
        end
    end
end

function gadget:GameFrame(frame)
    if frame % TICK_FRAMES ~= 0 then
        return
    end
    local gaia = Spring.GetGaiaTeamID()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia then
            SetResearch(teamID, GetResearch(teamID) + INCOME_PER_TICK)
        end
    end
end

function gadget:Initialize()
    gadgetHandler:AddChatAction("research", function(cmd, line, words, playerID)
        -- Находим команду игрока (в MP у игрока одна команда)
        local teamID
        for _, tID in ipairs(Spring.GetTeamList()) do
            local leader = select(2, Spring.GetTeamInfo(tID))
            if leader == playerID then
                teamID = tID
                break
            end
        end
        if not teamID then
            Spring.Echo("[research] player", playerID, "has no team")
            return true
        end

        if words[1] == "take" then
            Spring.Echo("[research] team", teamID, "research =", GetResearch(teamID))
            return true
        end

        local cur = GetResearch(teamID)
        if cur < SPEND_COST then
            Spring.Echo("[research] not enough research:", cur, "/", SPEND_COST)
            return true
        end
        -- Сначала проверяем и списываем металл, затем research (атомарно для логики)
        local teamMetal = Spring.GetTeamResources(teamID, "metal") or 0
        if teamMetal < SPEND_METAL then
            Spring.Echo("[research] not enough metal:", teamMetal, "/", SPEND_METAL)
            return true
        end
        Spring.UseTeamResource(teamID, "metal", SPEND_METAL)
        SetResearch(teamID, cur - SPEND_COST)
        Spring.Echo(string.format("[research] team %d: -%d research -%d metal", teamID, SPEND_COST, SPEND_METAL))
        return true
    end, " [take] | spend: потратить 10 research + 100 metal")
end
```

### Виджет HUD

```lua
-- LuaUI/Widgets/research_display.lua
function widget:GetInfo()
    return {
        name    = "Research Display",
        desc    = "Показывает research текущей команды",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then
        return
    end
    local vsx, vsy = Spring.GetViewGeometry()
    local teamID = Spring.GetMyTeamID()
    local research = Spring.GetTeamRulesParam(teamID, "research") or 0
    gl.Color(1, 1, 1, 1)
    gl.Text(string.format("Research: %.0f", research), 20, vsy - 70, 14, "v")
end
```

## Пояснение

### Базовые ресурсы движка

- `Spring.GetTeamResources(teamID, "metal"|"energy")` возвращает 9 значений: `current, storage, pull, income, expense, share, sent, received, excess` ([`LuaSyncedRead.cpp#L1846`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1846)). Если команда не союзная читателю (LuaUI), функция может не вернуть значений.
- `Spring.AddTeamResource(teamID, "metal"|"m"|"energy"|"e", amount)` начисляет ресурс и учитывает его как доход в статистике; `amount` отрицательный обрезается до 0 ([`LuaSyncedCtrl.cpp#L1190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190)).
- `Spring.UseTeamResource(teamID, type, amount)` списывает ресурс и возвращает `true`, если хватило; для металла/энергии увеличивает `resPull` ([`LuaSyncedCtrl.cpp#L1246`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1246)).
- `Spring.SetTeamResource(teamID, resource, amount)` устанавливает значение (обрезает по storage); поддерживает `"m"/"metal"`, `"e"/"energy"`, `"ms"/"metalStorage"`, `"es"/"energyStorage"` ([`LuaSyncedCtrl.cpp#L1329`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1329)).

### Хранение собственного ресурса

Synced-таблица `research[teamID]` — источник истины в текущем матче; `RulesParam` — публикация для LuaUI и других контекстов. Не полагайтесь на `GetTeamRulesParam` внутри synced-цикла каждый кадр: читайте кэш. При `GameStart`/`Initialize` и подгрузке сохранения синхронизируйте кэш с существующим param (если он есть).

Для событий/трат из LuaUI отправляйте запрос в synced-гаджет (`Spring.SendLuaRulesMsg("research:spend")`) и проверяйте права/стоимость в synced-коде; не пытайтесь менять `research` из LuaUI напрямую.

## Ограничения

- Движок не отображает ваш ресурс в стандартной панели ресурсов и не учитывает его в storage/income; для него нужен собственный HUD или интеграция с вашим UI.
- `RulesParam` — не замена таблице для сложной логики; значения ограничены `number|string|boolean` (nil удаляет параметр) ([`LuaSyncedCtrl.cpp#L1569`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1569)).
- Не используйте `os.time`/`math.random` в synced-начислениях, если они влияют на баланс; для случайности применяйте synced `math.random` движка.
- `SetTeamRulesParam(..., { public = true })`: в `2026.11.11` третий аргумент `losAccess` разбирается как таблица флагов; передача строки `"public"` приведёт к некорректной маске и параметр может стать нечитаемым ([`LuaSyncedCtrl.cpp#L1584`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1584)).

## Связанные разделы

- [../economy/custom-resources.md](../economy/custom-resources.md) · [../economy/resources-metal-energy.md](../economy/resources-metal-energy.md) · [../economy/storage-and-income.md](../economy/storage-and-income.md)
- [read-rules-params.md](read-rules-params.md) · [../tutorials/07-custom-economy.md](../tutorials/07-custom-economy.md)
