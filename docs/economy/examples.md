# Примеры: энергосеть, топливо, цепочки, склады, торговля, налоги, tech tree

На этой странице собраны семь иллюстративных Lua-примеров для механик, которых нет в Recoil Engine `2026.11.11` нативно: энергосеть, топливо, производственная цепочка, склад, торговля, налоги и минимальное tech tree. Все примеры показывают, как использовать `RulesParams`, `customParams` и call-in'ы `LuaRules`; это учебные заготовки, а не готовые к продакшену системы.

??? info "Источники и проверка достоверности"

    **Статус:** `DOCUMENTED` (иллюстративные примеры; **в движке не запускались**). Все использованные API существуют в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`), но это **не нативные механики**, а Lua-реализация поверх `RulesParams` и call-in'ов. Перед использованием в реальной игре проверьте баланс, производительность и совместимость с сохранениями.

## Общие предпосылки

- Код размещается в `LuaRules/main.lua` (synced-контекст). В типовой игре `LuaRules/main.lua` подключает gadget-фреймворк, тогда call-in'ы имеют вид `function gadget:GameFrame(frame)` и т. д.; ниже показаны прямые глобальные call-in'ы движка (`function GameFrame(frame)`), которые валидны для `LuaRules` без обёртки.
- `UnitDefs[id].customParams` содержит строковые значения, поэтому числа извлекаются через `tonumber`.
- `Game.gameSpeed == 30` ([`LuaConstGame.cpp#L45-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L45-L46), `VERIFIED_SOURCE`), `UNIT_SLOWUPDATE_RATE == 15` кадров ([`GlobalConstants.h#L52-L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52-L60), `VERIFIED_SOURCE`).
- Правила доступа к `RulesParams` описаны в [custom-resources.md](custom-resources.md); без `public = true` параметры команды видны только своей команде/союзникам и `LuaRules` (FullRead).
- Для проверки в игре добавляйте `Spring.Echo("[tag] ...")` в начало каждого обработчика и ищите эти строки в `infolog.txt`.

## 1. Энергосеть (нативный энергобаланс + отдельная мощность)

Два уровня:

1. **Нативный `energy`** — `energyMake`, `energyUse`, `Spring.SetUnitResourcing` (см. [resources-metal-energy.md](resources-metal-energy.md)).
2. **Отдельная «мощность»** для зданий, которым нужна электросеть: считаем `powerProduced`/`powerUsed` по `UnitDef.customParams` и публикуем флаг `brownout` в `TeamRulesParam` (для UI достаточно `private`-доступа своей команды; `public` нужен только если данные должны быть видны всем).

```lua
-- Иллюстративно (не запускалось): простая сеть питания на TeamRulesParam.
-- customParams генератора: powerOut = "50"; потребителя: powerUse = "20".
local powerOut, powerUse = {}, {}   -- teamID -> { [unitID] = value }

local function paramNum(defID, key)
    local ud = UnitDefs[defID]
    return (ud and ud.customParams and tonumber(ud.customParams[key])) or 0
end

local function recompute(teamID)
    local prod, used = 0, 0
    for _, v in pairs(powerOut[teamID] or {}) do prod = prod + v end
    for _, v in pairs(powerUse[teamID] or {}) do used = used + v end
    Spring.SetTeamRulesParam(teamID, "powerProduced", prod)
    Spring.SetTeamRulesParam(teamID, "powerUsed", used)
    Spring.SetTeamRulesParam(teamID, "powerBalance", prod - used)
    Spring.SetTeamRulesParam(teamID, "brownout", used > prod and 1 or 0)
end

function UnitFinished(unitID, unitDefID, teamID)
    local p = paramNum(unitDefID, "powerOut")
    local u = paramNum(unitDefID, "powerUse")
    if p > 0 then
        powerOut[teamID] = powerOut[teamID] or {}
        powerOut[teamID][unitID] = p
    end
    if u > 0 then
        powerUse[teamID] = powerUse[teamID] or {}
        powerUse[teamID][unitID] = u
    end
    if p > 0 or u > 0 then recompute(teamID) end
end

function UnitDestroyed(unitID, unitDefID, teamID)
    local changed = false
    if powerOut[teamID] then powerOut[teamID][unitID] = nil; changed = true end
    if powerUse[teamID] then powerUse[teamID][unitID] = nil; changed = true end
    if changed then recompute(teamID) end
end
```

**Как это работает.** При постройке здания с `customParams.powerOut` или `powerUse` гаджет регистрирует его в таблице и пересчитывает суммарные значения. При уничтожении запись удаляется. Флаг `brownout` можно показывать в UI через `GetTeamRulesParam` или использовать в `AllowUnitBuildStep`.

**Отключение стройки при дефиците мощности.** Можно сделать через `AllowUnitBuildStep`: если у строящегося здания есть `powerUse`, а `powerBalance` команды отрицателен — вернуть `false`. Помните, что `AllowUnitBuildStep` вызывается на каждом шаге каждого строителя, поэтому держите проверку максимально дешёвой и не блокируйте критически важные здания без альтернативы ([`LuaHandleSynced.cpp#L739-L774`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L739-L774), [`Unit.cpp#L2093-L2109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2093-L2109), `VERIFIED_SOURCE`).

## 2. Топливо юнита

```lua
-- Иллюстративно (не запускалось): топливо в UnitRulesParam.
-- customParams: maxFuel = "100", fuelBurn = "4" (в секунду при движении).
local tracked = {}  -- unitID -> { team = teamID, burn = rate }

local function maxFuelOf(unitID)
    local defID = Spring.GetUnitDefID(unitID)
    local ud = defID and UnitDefs[defID]
    local cp = ud and ud.customParams
    return (cp and tonumber(cp.maxFuel)) or 0
end

function UnitFinished(unitID, unitDefID, teamID)
    local ud = UnitDefs[unitDefID]
    local cp = ud and ud.customParams
    local maxFuel = (cp and tonumber(cp.maxFuel)) or 0
    if maxFuel > 0 then
        local burn = (cp and tonumber(cp.fuelBurn)) or 1
        tracked[unitID] = { team = teamID, burn = burn }
        Spring.SetUnitRulesParam(unitID, "fuel", maxFuel)   -- private: враг не видит
        Spring.SetUnitRulesParam(unitID, "fuelMax", maxFuel)
    end
end

function UnitDestroyed(unitID)
    tracked[unitID] = nil
end

function GameFrame(frame)
    if frame % 15 ~= 0 then return end                 -- 0.5 c
    local dt = 15 / Game.gameSpeed
    for unitID, data in pairs(tracked) do
        if not Spring.ValidUnitID(unitID) then
            tracked[unitID] = nil
        else
            local fuel = Spring.GetUnitRulesParam(unitID, "fuel") or 0
            local vx, vy, vz, speed = Spring.GetUnitVelocity(unitID)
            local moving = (speed or 0) > 0.1
            if moving and fuel > 0 then
                fuel = math.max(0, fuel - data.burn * dt)
                Spring.SetUnitRulesParam(unitID, "fuel", fuel)
                if fuel <= 0 then
                    -- Полностью остановить юнит; дальнейшие приказы блокируйте в AllowCommand.
                    Spring.GiveOrderToUnit(unitID, CMD.STOP, {}, 0)
                end
            end
        end
    end
end

function AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams,
                      cmdOptions, cmdTag, playerID, fromSynced, fromLua)
    local data = tracked[unitID]
    if data and cmdID == CMD.MOVE then
        local fuel = Spring.GetUnitRulesParam(unitID, "fuel") or 0
        if fuel <= 0 then return false end
    end
    return true
end
```

**Пояснения.** `Spring.GetUnitVelocity` возвращает `vx, vy, vz, speed` ([`LuaSyncedRead.cpp#L508-L518`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L508-L518), `VERIFIED_SOURCE`); `AllowCommand` получает 10 аргументов, включая `playerID`, `fromSynced`, `fromLua` (см. [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md)). Для заправки добавьте здания с `customParams.refuelRate` и раз в секунду ищите юниты в радиусе через `Spring.GetUnitsInCylinder(x, z, radius, teamID)` ([`LuaSyncedRead.cpp#L3086-L3110`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3086-L3110), `VERIFIED_SOURCE`). Нативного топлива в движке нет ([`LuaSyncedRead.cpp#L5890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5890), `UNSUPPORTED`).

**Что проверить.** Выдайте юниту с `maxFuel = "100"`, `fuelBurn = "4"`, прикажите двигаться: значение `fuel` в `GetUnitRulesParam` должно уменьшаться примерно на 4 в секунду и по достижении нуля юнит остановится, а `CMD.MOVE` начнёт отклоняться в `AllowCommand`.

## 3. Производственная цепочка (руда → слитки)

```lua
-- Иллюстративно (не запускалось): цепочка ore -> ingots.
-- Здание-добытчик: customParams.oreRate = "2"
-- Плавильня: customParams.ingotRate = "1", smeltCostOre = "2"
local producers, smelters = {}, {}  -- teamID -> { [unitID] = rate/cost }

local function cpNum(defID, key, def)
    local ud = UnitDefs[defID]
    return (ud and ud.customParams and tonumber(ud.customParams[key])) or def or 0
end

local function getTeamNum(teamID, key)
    return Spring.GetTeamRulesParam(teamID, key) or 0
end

function UnitFinished(unitID, unitDefID, teamID)
    local oreRate = cpNum(unitDefID, "oreRate")
    if oreRate > 0 then
        producers[teamID] = producers[teamID] or {}
        producers[teamID][unitID] = oreRate
    end
    local smeltRate = cpNum(unitDefID, "ingotRate")
    if smeltRate > 0 then
        smelters[teamID] = smelters[teamID] or {}
        smelters[teamID][unitID] = { rate = smeltRate, oreCost = cpNum(unitDefID, "smeltCostOre", 1) }
    end
end

function UnitDestroyed(unitID, unitDefID, teamID)
    if producers[teamID] then producers[teamID][unitID] = nil end
    if smelters[teamID] then smelters[teamID][unitID] = nil end
end

local INGOT_CAP = 1000
function GameFrame(frame)
    if frame % 30 ~= 0 then return end                 -- раз в секунду
    for _, teamID in ipairs(Spring.GetTeamList()) do
        local ore = getTeamNum(teamID, "ore")
        local ingots = getTeamNum(teamID, "ingots")

        for _, rate in pairs(producers[teamID] or {}) do
            ore = ore + rate
        end

        for _, s in pairs(smelters[teamID] or {}) do
            local wantOre = s.oreCost * s.rate
            if ore >= wantOre then
                ore = ore - wantOre
                ingots = math.min(INGOT_CAP, ingots + s.rate)
            end
        end

        Spring.SetTeamRulesParam(teamID, "ore", ore)
        Spring.SetTeamRulesParam(teamID, "ingots", ingots)
    end
end
```

Для отображения в UI прочитайте `Spring.GetTeamRulesParam(myTeamID, "ore")` из LuaUI (своя команда видит приватные параметры) или `Spring.GetTeamRulesParam(teamID, "ingots")` из LuaRules. См. также [custom-resources.md](custom-resources.md).

**Что проверить.** Постройте добытчик `oreRate = "2"` и плавильню `ingotRate = "1"`, `smeltCostOre = "2"`; раз в секунду `ore` должен расти на 2 и сразу тратиться на выплавку, а `ingots` — увеличиваться на 1, пока не достигнет `INGOT_CAP`.

## 4. Склад и переполнение

Нативные склады `metal`/`energy` меняются через `Spring.SetTeamResource(teamID, "ms"|"es", value)` ([`LuaSyncedCtrl.cpp#L1329-L1370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1329-L1370), `VERIFIED_SOURCE`). Для собственного ресурса храните `cap` и теряйте излишек:

```lua
-- Иллюстративно (не запускалось): склад для ресурса ingots с учётом зданий-складов.
-- customParams.ingotStorage = "500" (у склада)
local storageCap = {}
local function capOf(teamID) return storageCap[teamID] or 500 end

local function adjustCap(teamID, delta)
    storageCap[teamID] = math.max(0, capOf(teamID) + delta)
    local have = Spring.GetTeamRulesParam(teamID, "ingots") or 0
    if have > storageCap[teamID] then
        Spring.SetTeamRulesParam(teamID, "ingots", storageCap[teamID])
    end
    Spring.SetTeamRulesParam(teamID, "ingotsCap", storageCap[teamID])
end

function UnitFinished(unitID, unitDefID, teamID)
    local ud = UnitDefs[unitDefID]
    local add = ud and ud.customParams and tonumber(ud.customParams.ingotStorage) or 0
    if add > 0 then adjustCap(teamID, add) end
end

function UnitDestroyed(unitID, unitDefID, teamID)
    local ud = UnitDefs[unitDefID]
    local sub = ud and ud.customParams and tonumber(ud.customParams.ingotStorage) or 0
    if sub > 0 then adjustCap(teamID, -sub) end
end
```

Нативный излишек металла/энергии можно перехватывать через `ResourceExcess`, но тогда статистику нужно обновлять самому через `Spring.AddTeamResourceExcessStats` (см. раздел «Переполнение» в [storage-and-income.md](storage-and-income.md)).

## 5. Торговля между командами

```lua
-- Иллюстративно (не запускалось): продажа ingots за нативный metal.
-- Цена публична, чтобы её видел UI обеих команд.
local PRICE_METAL_PER_INGOT = 3

function Initialize()
    Spring.SetGameRulesParam("ingotPriceMetal", PRICE_METAL_PER_INGOT)
end

-- Вызывать из synced-кода (например, из CommandFallback/GameFrame по заявке UI).
function SellIngots(sellerTeam, buyerTeam, amount)
    amount = math.floor(amount)
    if amount <= 0 or sellerTeam == buyerTeam then return false end
    local have = Spring.GetTeamRulesParam(sellerTeam, "ingots") or 0
    if have < amount then return false end

    local price = (Spring.GetGameRulesParam("ingotPriceMetal") or PRICE_METAL_PER_INGOT) * amount
    if not Spring.UseTeamResource(buyerTeam, "metal", price) then
        return false
    end

    -- Нативный металл переводим продавцу без AllowResourceTransfer (прямой synced-перевод).
    Spring.ShareTeamResource(buyerTeam, sellerTeam, "metal", price)
    Spring.SetTeamRulesParam(sellerTeam, "ingots", have - amount)
    Spring.SetTeamRulesParam(buyerTeam, "ingots",
        (Spring.GetTeamRulesParam(buyerTeam, "ingots") or 0) + amount)
    return true
end
```

`Spring.UseTeamResource` вернёт `false`, если у покупателя не хватает металла; `Spring.ShareTeamResource` не вызывает `AllowResourceTransfer` и ограничивает сумму остатком отправителя ([`LuaSyncedCtrl.cpp#L1246-L1320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1246-L1320), [`LuaSyncedCtrl.cpp#L1455-L1527`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1455-L1527), `VERIFIED_SOURCE`). Для торговли с врагами вводите дипломатические проверки (`Spring.AreTeamsAllied` / правила игры) самостоятельно.

## 6. Налоги/общий фонд

```lua
-- Иллюстративно (не запускалось): 10% металла раз в секунду в фонд команды 0.
-- На практике лучше собирать долю дохода, а не остатка, и делать исключения для новичков.
local TAX_RATE = 0.10
local FUND_TEAM = 0

function GameFrame(frame)
    if frame % 30 ~= 0 then return end
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= FUND_TEAM then
            local m = Spring.GetTeamResources(teamID, "metal") or 0
            local tax = math.floor(m * TAX_RATE)
            if tax > 0 and Spring.UseTeamResource(teamID, "metal", tax) then
                Spring.AddTeamResource(FUND_TEAM, "metal", tax)
            end
        end
    end
end
```

`Spring.AddTeamResource` применяет `incomeMultiplier` команды-получателя; если фонд не должен получать бонус дохода, используйте `Spring.SetTeamResource(fundTeam, "metal", current + tax)` с предварительным чтением `Spring.GetTeamResources` ([`Team.cpp#L130-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L146), [`LuaSyncedCtrl.cpp#L1190-L1222`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190-L1222), `VERIFIED_SOURCE`). Для собственного ресурса ведите отдельный `TeamRulesParam("taxFund", ...)`.

## 7. Tech tree (минимальный пример)

```lua
-- Иллюстративно (не запускалось): исследование "adv_factory" за 500 metal
-- открывает постройку юнита, у которого customParams.requiresTech = "adv_factory".
-- В LuaRules (synced):
local TECH_COST = { adv_factory = 500 }

local function hasTech(teamID, tech)
    if not tech or tech == "" then return true end
    return Spring.GetTeamRulesParam(teamID, "tech_" .. tech) == true
end

function AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams,
                      cmdOptions, cmdTag, playerID, fromSynced, fromLua)
    if cmdID >= 0 then return true end          -- только build-заказы имеют отрицательный ID
    local targetDefID = -cmdID
    local ud = UnitDefs[targetDefID]
    local req = ud and ud.customParams and ud.customParams.requiresTech
    return hasTech(unitTeam, req)
end

function Research(teamID, tech)
    local cost = TECH_COST[tech]
    if not cost then return false end
    if hasTech(teamID, tech) then return true end
    if not Spring.UseTeamResource(teamID, "metal", cost) then return false end
    -- public=true: о технологиях врагов/союзников/UI можно узнать (уберите, если нужно скрыть).
    Spring.SetTeamRulesParam(teamID, "tech_" .. tech, true, { public = true })
    return true
end
```

Полноценный вариант с кнопкой исследования, прогрессом, `InsertUnitCmdDesc`/`RemoveUnitCmdDesc` и бонусами юнитов — в [../game-mechanics/tech-tree-research-upgrades.md](../game-mechanics/tech-tree-research-upgrades.md). `AllowCommand` блокирует любой build-заказ с отрицательным `cmdID` до получения технологии; `UseTeamResource` списывает стоимость ([`LuaHandleSynced.cpp#L610-L652`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L610-L652), [`LuaSyncedCtrl.cpp#L1246-L1320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1246-L1320), `VERIFIED_SOURCE`).

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `customParams.powerOut` | string | — | Мощность генератора | `"50"` |
| `customParams.powerUse` | string | — | Потребление потребителя | `"20"` |
| `customParams.maxFuel` | string | — | Максимальный запас топлива | `"100"` |
| `customParams.fuelBurn` | string | `"1"` в примере | Расход топлива в секунду при движении | `"4"` |
| `customParams.oreRate` | string | — | Добыча руды в секунду | `"2"` |
| `customParams.ingotRate` | string | — | Выплавка слитков в секунду | `"1"` |
| `customParams.smeltCostOre` | string | `"1"` в примере | Сколько руды на единицу слитка | `"2"` |
| `customParams.ingotStorage` | string | — | Прибавка к складу слитков | `"500"` |
| `customParams.requiresTech` | string | — | Технология, требуемая для постройки | `"adv_factory"` |
| `TICK` / интервал `GameFrame` | int | `15`/`30` кадров | Период обновления (0.5/1 с при 30 Гц) | `if frame % 30 ~= 0 then return end` |
| `PRICE_METAL_PER_INGOT`, `TAX_RATE`, `FUND_TEAM` | number/int | задаются в коде | Параметры торговли и налога | `TAX_RATE = 0.10`, `FUND_TEAM = 0` |

## Проверка в игре

1. Скопируйте нужный фрагмент в `LuaRules/main.lua` или оформите отдельным synced-гаджетом.
2. Добавьте тестовым зданиям в `units/*.lua` соответствующие `customParams` (помните, что значения — строки).
3. Запустите матч, создайте здания через `/cheat` + `/give`, наблюдайте в `infolog.txt` значения, которые печатает ваш обработчик, или откройте их в LuaUI через `Spring.GetTeamRulesParam`.
4. Проверьте каждую механику отдельно: изменение `powerBalance`/`brownout` при постройке и уничтожении потребителей; убыль `fuel` при движении; рост `ore`/`ingots`; срабатывание лимита `ingotsCap`; успешный и неуспешный `SellIngots`; списание налога и запрет `AllowCommand` для закрытого tech tree.
5. После перезапуска `.ssf`-сохранения значения `RulesParams` должны восстановиться; для `.slsf` добавьте сериализацию Lua-таблиц (`aiTeams`, `producers` и т. п.) через `Callins:Save`/`Load` (см. [../game-mechanics/missions-campaigns-save.md](../game-mechanics/missions-campaigns-save.md)).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `tonumber(customParams[key])` возвращает `nil` | Значение в `customParams` хранится как строка, но ключ отсутствует или назван с другим регистром | Проверьте точное имя ключа и наличие `UnitDefs[id].customParams`; задавайте значение по умолчанию |
| Параметры не видны в LuaUI | `TeamRulesParam`/`UnitRulesParam` по умолчанию приватны; к тому же UI не имеет FullRead | Для UI своей команды приватный параметр виден; для чужих добавляйте `public` только если это безопасно |
| `TeamRulesParam` «теряется» после сохранения `.slsf` | Lua-таблицы и часть состояния не сериализуются старым форматом автоматически | Используйте `.ssf` или реализуйте `Callins:Save`/`Load` |
| Тяжёлые лаги в матче | Перебор всех юнитов/команд в `GameFrame` каждый кадр или запись параметров каждый кадр | Троттлите `GameFrame` (`frame % 30`), поддерживайте списки по `UnitFinished`/`UnitDestroyed`, кэшируйте `UnitDefs` |
| Торговля/налог оставляет команду без ресурсов | Списание процентной доли остатка в `GameFrame` | Списывайте долю дохода или проверяйте `UseTeamResource`; для двух ресурсов используйте табличную форму |
| `AllowCommand` получает не 9 аргументов | В движке фактически 10 аргументов, `playerID` — 8-й | Объявляйте функцию с 10 параметрами, как в примерах выше |
| `Spring.GetUnitFuel` не работает | Нативного топлива нет, функция — заглушка | Реализуйте топливо через `UnitRulesParam` |
| Desync из-за `math.random`/`os.time` | В synced-коде нельзя использовать реальное время и несинхронизированные источники | Используйте `GameFrame(frame)`/`GetGameFrame()`, детерминированный порядок обхода; `math.random` в synced Lua подменяется движком на `gsRNG` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **`RulesParams` и сохраняемость.** `TeamRulesParam`/`GameRulesParam`/`UnitRulesParam` хранят `std::variant<bool, float, std::string>` и имеют маску `losAccess` (`PRIVATE`, `ALLIED`, `INLOS`, `TYPED`, `INRADAR`, `PUBLIC`). В `.ssf` они сериализуются через `creg` (`modParams` в `CSolidObject`/`CTeam`/`CPlayer`, `gameParams` в `CGameStateCollector`), поэтому значения переживают загрузку нативного сохранения ([`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35), [`Team.cpp#L47-L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L47-L57), [`CregLoadSaveHandler.cpp#L113-L114`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.cpp#L113-L114), `VERIFIED_SOURCE`).

    **Почему все примеры требуют Lua.** В C++ жёстко зашиты только `metal` и `energy` (`SResourcePack::MAX_RESOURCES = 2`); топливо, рынок, налоги, мощности и исследования не имеют нативных структур и реализуются в `LuaRules` поверх `RulesParams` и call-in'ов ([`Resource.h#L11-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h#L11-L24), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - `RulesParams` и сериализация: [`LuaRulesParams.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35), [`LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1557-L1607), [`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1007-L1202), [`CregLoadSaveHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.cpp#L113-L114).
    - API экономики и команд: [`LuaSyncedCtrl.cpp#L1190-L1370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190-L1370), [`LuaSyncedCtrl.cpp#L1455-L1527`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1455-L1527), [`LuaSyncedRead.cpp#L508-L518`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L508-L518), [`LuaHandleSynced.cpp#L610-L774`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L610-L774).
    - `VERIFIED_SOURCE`: API, типы и ограничения подтверждены по pinned-исходникам; `DOCUMENTED`: все семь примеров — иллюстративные Lua-механики, не являющиеся частью движка и не запускавшиеся в нём.

## Связанные материалы

- [custom-resources.md](custom-resources.md) — правила доступа, типы и ограничения `RulesParams`, базовый шаблон ресурса.
- [resources-metal-energy.md](resources-metal-energy.md), [storage-and-income.md](storage-and-income.md), [construction-costs.md](construction-costs.md), [production.md](production.md) — нативная экономика.
- [../game-mechanics/tech-tree-research-upgrades.md](../game-mechanics/tech-tree-research-upgrades.md) — полноценное tech tree с кнопками и улучшениями.
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md) — пользовательские команды и `AllowCommand`.
- [../game-mechanics/missions-campaigns-save.md](../game-mechanics/missions-campaigns-save.md) — сохранение пользовательского состояния.

## Следующий шаг

[Перейти к разделу «Строительство» →](../construction/index.md)
