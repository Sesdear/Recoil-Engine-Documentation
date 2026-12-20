---
hide:
  - footer
---

# Урок 07. Своя экономика

**Результат:** вы сделаете собственный ресурс «исследовательские очки» в synced-гаджете, будете начислять его за уничтожение врагов, передавать в HUD через `RulesParam` и тратить на бонус металла.

Продолжайте работать с `minimal-game.sdd` после [урока 04](04-first-gadget.md) и [урока 06](06-hud-and-commands.md).

??? info "Источники и проверка достоверности"

    **Статус:** API сверены с `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`, `LuaRulesParams.h`; **в движке не запускалось** (`PARTIAL`).

## Что это такое

В Recoil **нативно есть только metal и energy** (плюс storage). Доступ к ним дают `Spring.GetTeamResources`, `Spring.AddTeamResource`, `Spring.SetTeamResource`.

Любая «третья валюта» — это соглашение вашей игры. Её хранят в Lua-таблице synced-гаджета и публикуют в `RulesParam`, чтобы интерфейс мог прочитать значение. Движок не покажет такой ресурс в своём Resource Bar и не учтёт его в storage.

## Зачем это нужно

Собственный ресурс добавляет стратегическую глубину:

- исследования открывают новые технологии;
- очки копятся за бои и тратятся на бонусы;
- игрок видит прогресс в HUD.

В этом уроке research начисляется автоматически раз в секунду, даётся за уничтожение вражеского юнита и тратится командой `/luarules spend` на металл. Такой пример легко заменить на технологии, топливо или очки опыта.

## Как это работает

1. Synced-гаджет `research_economy.lua` создаёт таблицу `research[teamID]` и при инициализации обнуляет `RulesParam` для всех команд, кроме Gaia.
2. Каждые 30 кадров (1 секунда симуляции) `GameFrame` добавляет `RESEARCH_PER_TICK` к значению каждой команды.
3. `UnitDestroyed` проверяет, что атакующая команда существует, отличается от уничтоженной и не является союзником. Тогда атакующая команда получает `KILL_REWARD`.
4. `SetResearch` одновременно обновляет локальную таблицу и вызывает `Spring.SetTeamRulesParam(teamID, "research", value, { public = true })`.
5. Таблица `{ public = true }` разрешает LuaUI читать значение через `Spring.GetTeamRulesParam`. Для команд по умолчанию используются более строгие маски (`private`/`allied`).
6. Чат-команда `/luarules spend` находит команду игрока, проверяет баланс, списывает `SPEND_COST` и добавляет `SPEND_METAL` металла через `Spring.AddTeamResource`.
7. HUD-виджет из урока 05/06 читает `RulesParam` и рисует текущее значение.

??? note "Внутреннее устройство движка (C++)"
    - [`LuaSyncedRead.cpp` L1831](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1831) и [`LuaSyncedCtrl.cpp` L1190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190) — нативные ресурсы metal/energy и функции чтения/изменения.
    - [`LuaSyncedCtrl.cpp` L1628](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1628) и [`LuaSyncedRead.cpp` L1178](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1178) — запись и чтение `RulesParam` команды.
    - [`LuaHandle.cpp` L1253](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1253) — сигнатура `UnitDestroyed`: `unitID, unitDefID, unitTeam, attackerID, attackerDefID, attackerTeam, weaponDefID`; шестой аргумент в примере назван `attackerTeamID`.
    - [`LuaSyncedRead.cpp` L2373](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2373) — `Spring.AreTeamsAllied`.
    - [`LuaUI.cpp` L128](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L128) — `GetTeamRulesParam` из `LuaSyncedRead` доступна в LuaUI.
    - [`LuaRulesParams.h` L14](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L14) — маски доступа к `RulesParam`.
    - [`LuaSyncedCtrl.cpp` L1190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190) и [L1322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1322) — `AddTeamResource` влияет на статистику дохода, `SetTeamResource` устанавливает значение «тихо».

## Практическая реализация

1. Создайте synced-гаджет `LuaRules/Gadgets/research_economy.lua` с кодом из [«Примера кода»](#пример-кода).
2. Добавьте вывод `research` в свой HUD-виджет из урока 05/06 (второй блок кода).
3. Запустите игру и подождите несколько секунд: `/luarules spend` сначала должен сообщать `not enough research`, затем списывать очки и начислять металл.
4. Уничтожьте вражеский юнит (например, включите `/cheat`, создайте врага и атакуйте) — счётчик вырастет на 5.
5. Убедитесь, что HUD показывает `Research: N`.

### Как проверить без движка

```bash
luac -p LuaRules/Gadgets/research_economy.lua
```

### Ожидаемый результат

- В `infolog.txt` видны сообщения об инициализации гаджета и результат `/luarules spend`.
- `Spring.GetTeamRulesParam(team, "research")` возвращает число, растущее на 1 в секунду и увеличивающееся на 5 за уничтожение врага.
- Металл команды увеличивается на 100 при трате 10 research.

## Пример кода

### 1. Synced-гаджет `LuaRules/Gadgets/research_economy.lua`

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

### 2. Вывод ресурса в HUD

Добавьте этот код в свой HUD-виджет (урок 05/06):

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

`GetTeamRulesParam` — функция `LuaSyncedRead`, доступная в LuaUI. Храните `research` в synced-таблице и обновляйте `RulesParam` при изменении; не читайте `RulesParam` каждый кадр без необходимости. Для более сложного UI можно передавать значение в RmlUi data model (`dm.research = ...`).

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `TICK_FRAMES` | number | — | Интервал начисления в кадрах (30 кадров = 1 секунда) | `30` |
| `RESEARCH_PER_TICK` | number | — | Базовый доход research за тик | `1` |
| `KILL_REWARD` | number | — | Награда за уничтожение вражеского юнита | `5` |
| `SPEND_COST` | number | — | Стоимость бонуса в research | `10` |
| `SPEND_METAL` | number | — | Сколько металла даёт трата очков | `100` |
| `Spring.SetTeamRulesParam` | `teamID, name, value, losAccess` | — | Публикация значения для LuaUI | `SetTeamRulesParam(teamID, "research", value, { public = true })` |
| `Spring.AddTeamResource` | `teamID, "m", amount` | — | Добавляет металл и учитывает доход | `Spring.AddTeamResource(teamID, "m", SPEND_METAL)` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Ошибка вызова `SetTeamRulesParam` в `draw.lua` | забыли `return false` для unsynced-части | добавьте `if not gadgetHandler:IsSyncedCode() then return false end` |
| LuaUI не видит значение | `losAccess` не `{ public = true }` | для команд по умолчанию используются `private`/`allied` маски; передайте `{ public = true }` |
| `UnitDestroyed` начисляет награду союзникам или самому себе | не проверены `attackerTeamID ~= unitTeam` и `AreTeamsAllied` | добавьте обе проверки, как в примере |
| Искажается статистика дохода | используется `Spring.AddTeamResource` вместо тихой установки | для «тихой» установки применяйте `Spring.SetTeamResource` |
| После `/luarules reload` счётчики обнуляются | таблица `research` создаётся заново, а `Initialize` обнуляет `RulesParam` | если нужна устойчивость к reload, читайте существующее значение перед обнулением |

## Технические подробности

??? info "Источники и проверка достоверности"
    - API сверены с `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`, `LuaRulesParams.h`.
    - Запуск в движке не выполнялся (`PARTIAL`).
    - Дополнительно: [Связь между synced и unsynced](../gadgets/communication.md), [Synced и unsynced](../gadgets/synced-vs-unsynced.md), [Пользовательский ресурс](../cookbook/custom-resource.md).

## Связанные материалы

- [Пользовательский ресурс (cookbook)](../cookbook/custom-resource.md)
- [Читать и записывать RulesParams](../cookbook/read-rules-params.md)
- [Обмен данными между окружениями](../gadgets/communication.md)
- [Synced и unsynced](../gadgets/synced-vs-unsynced.md)
- [Экономика: ресурсы metal и energy](../economy/resources-metal-energy.md)

## Следующий шаг

Добавьте в игру автоматического противника: переходите к [уроку 08 «Простой AI-противник»](08-ai-opponent.md).

<div class="lesson-nav" markdown>

[← HUD и команды](06-hud-and-commands.md){ .md-button }

[Далее: AI-противник →](08-ai-opponent.md){ .md-button .md-button--primary .lesson-next }

</div>
