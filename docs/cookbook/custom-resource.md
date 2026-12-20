# Ввести собственный ресурс (исследования, очки, топливо)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `RulesParam`, `GetTeamResources`, `AddTeamResource`, `UseTeamResource`, `SetTeamResource`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Добавить в игру ресурс, которого нет в движке (например, «research points», «supply», «influence»), начислять/тратить его и показывать в HUD.

## Контекст

- В Recoil `2026.11.11` нативно есть только **metal** и **energy** (плюс storage): `Spring.GetTeamResources(teamID, "metal"|"energy")`, `AddTeamResource`, `UseTeamResource`, `SetTeamResource` ([`LuaSyncedRead.cpp#L1831`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1831), [`LuaSyncedCtrl.cpp#L1190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190)).
- Собственный ресурс — это соглашение игры: храните его в synced-таблице гаджета и публикуйте в `TeamRulesParam`/`GameRulesParam` для LuaUI/других контекстов.
- Изменять ресурсы можно только в synced `LuaRules`/`LuaGaia`; чтение `GetTeamResources` в LuaUI ограничено союзными командами.

## Минимальный пример

Ниже — пример собственного ресурса research points: synced-гаджет и HUD-виджет.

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

Гаджет хранит `research[teamID]` в synced-таблице, начисляет `+1` каждые 30 кадров (`GameFrame`), публикует значение через `SetTeamRulesParam(..., { public = true })` и обрабатывает команду `/luarules research take` (показать значение) или `/luarules research` (потратить 10 research и 100 metal). При нехватке ресурса выводится сообщение и значение не меняется.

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

Виджет в `LuaUI` читает опубликованный `TeamRulesParam` своей команды и рисует строку `Research: ...` в левом верхнем углу (в графическом клиенте; headless `DrawScreen` не вызывает).

## Проверка результата

1. Запустите матч с гаджетом и виджетом; в `infolog.txt` не должно быть ошибок загрузки.
2. В чате выполните `/luarules research take` — ожидается строка вида `[research] team <id> research = <число>`; значение растёт примерно на 1 в секунду (30 кадров симуляции).
3. Выполните `/luarules research` (без `take`) при достаточном металле и research — в логе `[research] team <id>: -10 research -100 metal`, значение research уменьшается на 10.
4. При нехватке ресурса увидите `[research] not enough research: ...` или `[research] not enough metal: ...`.
5. В графическом клиенте в левом верхнем углу отображается строка `Research: <число>`; через `infolog.txt` можно проверить отсутствие ошибок Lua.

## Пояснение

### Базовые ресурсы движка

- `Spring.GetTeamResources(teamID, "metal"|"energy")` возвращает 9 значений: `current, storage, pull, income, expense, share, sent, received, excess` ([`LuaSyncedRead.cpp#L1846`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1846)). Если команда не союзная читателю (LuaUI), функция может не вернуть значений.
- `Spring.AddTeamResource(teamID, "metal"|"m"|"energy"|"e", amount)` начисляет ресурс и учитывает его как доход в статистике; отрицательный `amount` обрезается до 0 ([`LuaSyncedCtrl.cpp#L1190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190)).
- `Spring.UseTeamResource(teamID, type, amount)` списывает ресурс и возвращает `true`, если хватило; для металла/энергии увеличивает `resPull` ([`LuaSyncedCtrl.cpp#L1246`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1246)).
- `Spring.SetTeamResource(teamID, resource, amount)` устанавливает значение (обрезает по storage); поддерживает `"m"/"metal"`, `"e"/"energy"`, `"ms"/"metalStorage"`, `"es"/"energyStorage"` ([`LuaSyncedCtrl.cpp#L1329`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1329)).

### Хранение собственного ресурса

Synced-таблица `research[teamID]` — источник истины в текущем матче; `RulesParam` — публикация для LuaUI и других контекстов. Не полагайтесь на `GetTeamRulesParam` внутри synced-цикла каждый кадр: читайте кэш. При `GameStart`/`Initialize` и подгрузке сохранения синхронизируйте кэш с существующим param (если он есть).

Для событий/трат из LuaUI отправляйте запрос в synced-гаджет (`Spring.SendLuaRulesMsg("research:spend")`) и проверяйте права/стоимость в synced-коде; не пытайтесь менять `research` из LuaUI напрямую.

### Формат `losAccess`

Третий аргумент `SetTeamRulesParam`/`SetGameRulesParam`/`SetUnitRulesParam` — таблица флагов (`{ public = true }`, `{ allied = true }`, `{ inlos = true }`, `{ typed = true }`, `{ inradar = true }`), а не строка. Если передать строку `"public"`, движок не распознает таблицу и вызовет ветку `else` с `luaL_optint`, что приведёт к ошибке `number expected` (а не к корректной публичной маске). Поэтому в примере используется именно `{ public = true }`.

??? note "Внутреннее устройство движка (C++): RulesParam и сеть"
    - `Spring.SetTeamRulesParam`/`SetGameRulesParam`/`SetUnitRulesParam` вызывают `SetRulesParam` (`LuaSyncedCtrl.cpp` L1557–L1614): значение преобразуется в `float`/`bool`/`std::string`; `nil` удаляет параметр; при третьем аргументе-таблице формируется битовая маска `losMask`, начиная с `RULESPARAMLOS_PRIVATE`, с ключами `public`, `inlos`, `typed`, `inradar`, `allied` (`LuaRulesParams.h` L14–L29). Ветка `else` использует `luaL_optint` (для строки это ошибка типа).
    - `GetTeamResources` (`LuaSyncedRead.cpp` L1833–L1880) возвращает 9 значений: `currentLevel, storage, pull, income, expense, share, sent, received, excess`; доступ к ресурсам проверяется через `LuaUtils::IsAlliedTeam`.
    - `AddTeamResource` (`LuaSyncedCtrl.cpp` L1193–L1229) берёт `max(0, value)` и по первому символу `m`/`e` добавляет metal/energy; `UseTeamResource` (`L1246–L1320`) увеличивает `resPull` и возвращает `team->UseResources(...)`; `SetTeamResource` (`L1329–L1400`) обрезает значение по storage.
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `error`: `number expected` при `SetTeamRulesParam(..., "public")` | Третий аргумент `losAccess` передан строкой вместо таблицы | Используйте `{ public = true }` (таблица булевых флагов) |
| HUD показывает `Research: 0` | `TeamRulesParam` не опубликован или виджет читает не ту команду | Проверьте `SetResearch`/`SetTeamRulesParam` и `Spring.GetMyTeamID()`; убедитесь, что параметр с `{ public = true }` |
| `player has no team` | Игрок — наблюдатель или `leader` команды не совпадает с `playerID` | Проверьте `GetTeamInfo`/`GetTeamList`; в MP у игрока может быть отдельная команда |
| `not enough research` или `not enough metal` | Недостаточно ресурса для траты 10 research + 100 metal | Увеличьте доход/подождите; проверьте значения `INCOME_PER_TICK`/`SPEND_METAL` |
| Значение research не растёт | `GameFrame` не вызывается, гаджет не synced или `frame % TICK_FRAMES` не совпадает | Проверьте `IsSyncedCode`, загрузку гаджета и лог; помните, что `GameFrame` идёт с шагом 30 кадров/с |
| Ресурс не виден в стандартной панели | Движок отображает только встроенные metal/energy | Используйте свой HUD-виджет или RmlUi-панель; см. [ui-panel.md](ui-panel.md) |

## Ограничения

- Движок не отображает ваш ресурс в стандартной панели ресурсов и не учитывает его в storage/income; для него нужен собственный HUD или интеграция с вашим UI.
- `RulesParam` — не замена таблице для сложной логики; значения ограничены `number|string|boolean` (nil удаляет параметр) ([`LuaSyncedCtrl.cpp#L1569`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1569)).
- Не используйте `os.time`/`os.clock` в synced-начислениях, если они влияют на баланс; для случайности применяйте движковый synced `math.random` (в synced он заменён на `gsRNG`).
- `SetTeamRulesParam(..., { public = true })`: в `2026.11.11` третий аргумент `losAccess` разбирается как таблица флагов; передача строки `"public"` не поддерживается и приводит к ошибке типа, а не к публичной маске ([`LuaSyncedCtrl.cpp#L1584`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1584)).

## Связанные разделы

- [../economy/custom-resources.md](../economy/custom-resources.md) · [../economy/resources-metal-energy.md](../economy/resources-metal-energy.md) · [../economy/storage-and-income.md](../economy/storage-and-income.md)
- [read-rules-params.md](read-rules-params.md) · [../tutorials/07-custom-economy.md](../tutorials/07-custom-economy.md)

??? info "Источники и проверка достоверности"
    - `LuaSyncedCtrl.cpp` L1190–L1400, L1557–L1614; `LuaSyncedRead.cpp` L1831–L1880; `LuaRulesParams.h` L14–L29.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
