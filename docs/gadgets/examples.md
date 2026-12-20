# Примеры гаджетов

??? info "Источники и проверка достоверности"

    **Статус:** примеры синтаксически проверены (`luac -p`, Lua 5.4; код совместим с Lua 5.1), в движке **не запускались** (`PARTIAL`). Имена API сверены с `inventory/lua-api.json` и исходниками `2026.11.11`.

Ниже — четыре типовых synced-гаджета для `LuaRules/Gadgets/`: экономика, спавн, условие победы и публикация данных в UI. Для каждого указано, какие API используются, как проверить результат в игре и что учесть в сетевом матче.

## 1. Счётчик ресурсов и периодический доход

**Задача:** начислять каждой живой команде дополнительный металл и энергию раз в секунду и публиковать счётчик в `GameRulesParam`.

```lua
-- LuaRules/Gadgets/economy_bonus.lua
function gadget:GetInfo()
    return {
        name    = "Economy Bonus",
        desc    = "+1 metal/s and +2 energy/s for each living team",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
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

**Используемые API:** `Spring.GetTeamList`, `Spring.GetGaiaTeamID`, `Spring.AddTeamResource`, `Spring.SetGameRulesParam`. `Spring.AddTeamResource` учитывается в статистике как доход; для установки ресурса без дохода используйте `Spring.SetTeamResource`.

**Проверка:** в матче металл и энергия каждой команды растут на 1 и 2 в секунду; в LuaUI `Spring.GetGameRulesParam("economy_bonus_total_metal")` увеличивается. Значение `TICK_FRAMES = 30` — это 30 симуляционных кадров; при другом `GameFrame`/скорости игры интервал масштабируется вместе с симуляцией.

## 2. Автоматический спавн стартового юнита

**Задача:** в начале матча создать по одному стартовому юниту на стартовой позиции каждой не-Gaia команды, если мир пуст.

```lua
-- LuaRules/Gadgets/auto_spawn.lua
function gadget:GetInfo()
    return {
        name    = "Auto Spawn",
        desc    = "Spawns one unit per team on GameStart",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 10,
        enabled = true,
    }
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
            local x, y, z, valid = Spring.GetTeamStartPosition(teamID)
            if valid and x and z then
                y = Spring.GetGroundHeight(x, z)
                local unitID = Spring.CreateUnit(UNIT_NAME, x, y, z, "south", teamID)
                if unitID then
                    Spring.SetUnitRulesParam(unitID, "starter", 1, { public = true })
                end
            end
        end
    end
end
```

**Используемые API:** `Spring.GetAllUnits`, `Spring.GetTeamList`, `Spring.GetGaiaTeamID`, `Spring.GetTeamStartPosition` (возвращает `x, y, z, valid`), `Spring.GetGroundHeight`, `Spring.CreateUnit` (возвращает `UnitID` или `nil`), `Spring.SetUnitRulesParam`.

**Проверка:** после старта матча у каждой команды появляется юнит `aurora_builder`; в `infolog.txt` нет ошибок загрузки модели/`UnitDef`; если юнит уже стоял на карте (сценарий/сейв), гаджет ничего не делает. Официальный пример с похожей логикой — `cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua`.

## 3. Правила победы

**Задача:** завершить игру, когда в живых остался только один альянс (AllyTeam).

```lua
-- LuaRules/Gadgets/win_condition.lua
function gadget:GetInfo()
    return {
        name    = "Last Ally Team Standing",
        desc    = "GameOver when one allyteam remains",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 100,
        enabled = true,
    }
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
        if teamID ~= gaia and (Spring.GetTeamUnitCount(teamID) or 0) > 0 then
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
        gameOverSent = true
        Spring.GameOver(winners)
    end
end

function gadget:GameStart()
    CheckWinner()
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
    CheckWinner()
end
```

**Используемые API:** `Spring.GetTeamList`, `Spring.GetGaiaTeamID`, `Spring.GetTeamAllyTeamID`, `Spring.GetTeamUnitCount`, `Spring.GameOver(winningAllyTeamIDs)`. `Spring.GameOver` принимает **массив ID союзных команд (AllyTeamID)** и возвращает число принятых команд; без аргументов — ничья/неопределённый исход. Штатный образец с более полным учётом игроков, AI и `teamdeathmode` — `cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua`.

**Проверка:** уничтожьте все юниты одной из двух команд (например, `/destroy` или `/killteam` при наличии соответствующих команд) — матч завершится с победой оставшегося альянса. Для команд без юнитов на старте `aliveCount` может быть 0 — условие не сработает, пока не останется ровно один альянс с юнитами.

## 4. Синхронизация данных в UI

**Задача:** synced-гаджет считает уничтоженные вражеские юниты и публикует счёт команды-атакующего в TeamRulesParam для LuaUI.

```lua
-- LuaRules/Gadgets/score_sync.lua (synced + unsynced в одном файле)
function gadget:GetInfo()
    return {
        name    = "Score Sync",
        desc    = "Sends score to LuaUI via TeamRulesParams",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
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

**Чтение в LuaUI-виджете:**

```lua
local function GetScore(teamID)
    return Spring.GetTeamRulesParam(teamID, "score") or 0
end
```

**Проверка:** в логе появляется `Score sync unsynced side ready`; уничтожьте вражеский юнит юнитом команды — `Spring.GetTeamRulesParam(teamID, "score")` увеличится. Публичный параметр `{ public = true }` виден всем; без флага параметр `private` и LuaUI его не увидит. Подробнее — [synced-vs-unsynced.md](synced-vs-unsynced.md) и [communication.md](communication.md).

## 5. Официальные примеры в исходниках

| Файл | Тема |
|---|---|
| [`LuaGadgets/Gadgets/game_spawn.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua) | спавн стартовых юнитов, установка ресурсов через `SetTeamResource`/`AddTeamResource` |
| [`LuaGadgets/Gadgets/game_end.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua) | условия победы, `GameOver` |
| [`LuaGadgets/Gadgets/unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua) | фреймворк Lua unit scripts |
| [`LuaGadgets/Gadgets/cmd_doline.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/cmd_doline.lua) | чат-команды, `loadstring` в отладочных командах |
| [`LuaGadgets/Gadgets/cmd_nocost.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/cmd_nocost.lua) | `AddChatAction`, `Script.AddActionFallback`, `SetUnitCosts` |
| [`LuaGadgets/Gadgets/share_control.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/share_control.lua), `share_levels.lua`, `share_no_builders.lua` | шаринг юнитов/ресурсов |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Spring.GetTeamStartPosition` вернул `0, 0, 0, false` | Стартовая позиция команды не задана (например, до выбора старта) | Проверяйте четвёртое значение `valid`, а не только `x`/`z`; для `StartPosType` с выбором позиции спавн лучше выполнять после старта/готовности |
| `Spring.CreateUnit` возвращает `nil` | Имя юнита не существует в `UnitDefs` или позиция вне карты | Проверьте `UnitDefs`/`gamedata/unitdefs.lua`, координаты `x/y/z` и команду |
| `Spring.AddTeamResource` не меняет ресурсы | Вызов из unsynced-части или неверный тип ресурса | Вызывайте в synced; тип — `"m"`/`"e"` (или `"metal"`/`"energy"` для `SetTeamResource`) |
| `Spring.GameOver` не завершает игру | Передан не массив AllyTeamID или пустой список | Передайте `{allyTeamID}`; проверьте, что игра не завершена ранее |
| LuaUI не видит счёт | `TeamRulesParam` создан без `{ public = true }` | Добавьте таблицу `losAccess`; см. [synced-vs-unsynced.md](synced-vs-unsynced.md) |
| Гаджет выполняется и в unsynced, и падает | Нет раннего `if not gadgetHandler:IsSyncedCode() then return false end` | Добавьте проверку в начало файла (после `GetInfo`) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `Spring.AddTeamResource` проверяет `teamHandler.IsValidTeam(teamID)` и `CanControlTeam(L, teamID)`, затем `switch(type[0])` поддерживает `'m'` и `'e'` и вызывает `team->AddResources({...})` ([`LuaSyncedCtrl.cpp#L1190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190)).
    - `Spring.SetTeamResource` принимает `"m"`/`"metal"`, `"e"`/`"energy"`, `"ms"`/`"metalStorage"`, `"es"`/`"energyStorage"`; `Spring.SetGameRulesParam` — `LuaSyncedCtrl.cpp#L1614` ([`LuaSyncedCtrl.cpp#L1329`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1329), [`LuaSyncedCtrl.cpp#L1614`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1614)).
    - `Spring.CreateUnit` возвращает `UnitID?` (`nil` при ошибке); `GetTeamStartPosition` пушит `x`, `y`, `z`, `HasValidStartPos()`; `GetTeamStartPosition` возвращает 0 значений, если команда невалидна/не союзная ([`LuaSyncedCtrl.cpp#L1853`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1853), [`LuaSyncedRead.cpp#L1594`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1594)).
    - `Spring.GameOver` принимает таблицу, фильтрует числа по `teamHandler.ValidAllyTeam`, вызывает `game->GameEnd(winningAllyTeams)` и возвращает число принятых AllyTeamID ([`LuaSyncedCtrl.cpp#L1128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1128)).
    - `game_spawn.lua` использует `SetTeamResource` для обнуления запаса и `AddTeamResource` для стартовых ресурсов, чтобы они учитывались как доход ([`game_spawn.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua)).
    - `game_end.lua` вызывает `GameOver(winners)` со списком AllyTeamID в конце проверки ([`game_end.lua#L247`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L247)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: API и сигнатуры сверены с исходниками движка и `inventory/lua-api.json` на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: примеры проверены `luac -p`, но не запускались в движке; отдельные значения (скорость роста, число юнитов, исход матча) зависят от карты и настроек матча.

## Связанные материалы

- [Обзор Gadgets](index.md) · [Жизненный цикл](lifecycle.md) · [Gadget API](gadget-api.md)
- [Synced и unsynced](synced-vs-unsynced.md) · [Обмен данными](communication.md) · [Производительность](performance.md)
- [Проект 17-custom-gadget](../projects/17-custom-gadget.md) · [Проект 19-custom-command](../projects/19-custom-command.md)
- [Урок 04. Первый гаджет](../tutorials/04-first-gadget.md)

## Следующий шаг

Ознакомьтесь с [производительностью гаджетов](performance.md) и переходите к [справочнику Lua API](../lua-api/index.md) или [рендерингу](../rendering/index.md).

<div class="lesson-nav" markdown>

[← Обмен данными](communication.md){ .md-button }

[Далее: Производительность →](performance.md){ .md-button .md-button--primary .lesson-next }

</div>
