# Реагировать на создание и уничтожение юнита

**Статус:** `VERIFIED_SOURCE` для call-in'ов `UnitCreated`, `UnitFinished`, `UnitDestroyed`, `AllowUnitCreation`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Выполнить действие при появлении юнита: выдать приказ, начислить ресурс, записать данные, показать уведомление в UI, запретить создание юнита по условию.

## Контекст

- В **synced** `LuaRules/Gadgets/*.lua` события приходят для всех юнитов и содержат полные данные; используйте их для игровой логики.
- В **LuaUI/виджетах** `UnitCreated`/`UnitDestroyed` тоже доступны (call-in есть в контексте `ui`), но только для видимых/известных клиенту юнитов и с учётом LOS; UI-события могут приходить с задержкой/не для всех юнитов.
- `AllowUnitCreation` — только synced; возврат `false` запрещает создание.

## Минимальный пример (synced-гаджет)

```lua
-- LuaRules/Gadgets/unit_tracker.lua
function gadget:GetInfo()
    return {
        name    = "Unit Tracker",
        desc    = "Логирует появление/гибель юнитов и начисляет бонус за постройку",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local WATCHED = {
    light_turret = true,
    pulse_tank = true,
}

local function IsWatched(unitDefID)
    local ud = UnitDefs[unitDefID]
    return ud and WATCHED[ud.name] or false
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam, builderID)
    if not IsWatched(unitDefID) then
        return
    end
    local ud = UnitDefs[unitDefID]
    Spring.Echo(string.format("[tracker] created %s id=%d team=%d builder=%s",
        ud.name, unitID, unitTeam, tostring(builderID)))
end

function gadget:UnitFinished(unitID, unitDefID, unitTeam)
    if not IsWatched(unitDefID) then
        return
    end
    local ud = UnitDefs[unitDefID]
    Spring.SetUnitRulesParam(unitID, "finished", 1, { public = true })
    Spring.Echo("[tracker] finished", ud.name, unitID, "team", unitTeam)
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam, attackerID, attackerDefID, attackerTeam, weaponDefID)
    if not IsWatched(unitDefID) then
        return
    end
    local ud = UnitDefs[unitDefID]
    Spring.Echo(string.format("[tracker] destroyed %s id=%d team=%d attacker=%s",
        ud.name, unitID, unitTeam, tostring(attackerID)))
end
```

### Запрет создания по условию

```lua
function gadget:AllowUnitCreation(unitDefID, builderID, builderTeam, x, y, z, facing)
    local ud = UnitDefs[unitDefID]
    if ud and ud.name == "pulse_tank" then
        -- пример: запретить создание, пока у команды нет постройки-условия
        local unlocked = Spring.GetTeamRulesParam(builderTeam, "tanks_unlocked")
        if not unlocked or unlocked == 0 then
            Spring.Echo("[tracker] tank creation blocked for team", builderTeam)
            return false, true -- allow = false, dropOrder = true
        end
    end
    return true
end
```

`AllowUnitCreation` возвращает два значения: `allow` (boolean) и `dropOrder` (boolean) ([`LuaHandleSynced.cpp#L654`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L654)). Если `allow = false`: `dropOrder = true` — пропустить/удалить заказ (фабрика переходит к следующему заказу или отменяет постройку), `dropOrder = false` — сохранить заказ и повторить попытку позже ([`Factory.cpp#L326`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L326), [`BuilderCAI.cpp#L688`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L688)). Не используйте `AllowUnitCreation` для тяжёлых вычислений: вызов происходит при каждой попытке создать юнит.

## Пример для LuaUI (уведомление)

```lua
-- LuaUI/Widgets/unit_notifications.lua
function widget:GetInfo()
    return {
        name    = "Unit Notifications",
        desc    = "Показывает в чате появление новых юнитов",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

function widget:UnitCreated(unitID, unitDefID, unitTeam, builderID)
    local ud = UnitDefs[unitDefID]
    Spring.Echo("[ui] new unit:", ud and ud.name or "?", "team", unitTeam)
end
```

Не пытайтесь менять игровое состояние (создавать/уничтожать юнитов, менять здоровье) в этом виджете: эти API доступны только в synced-контексте; для реакции на событие отправьте сообщение в `LuaRules` (`Spring.SendLuaRulesMsg`) и обработайте его в synced-гаджете.

## Пояснение

| Call-in | Аргументы | Когда вызывается |
|---|---|---|
| `AllowUnitCreation` | `unitDefID, builderID, builderTeam, x, y, z, facing` | перед созданием юнита (включая `Spring.CreateUnit` и постройку); возвращает `allow, dropOrder` |
| `UnitCreated` | `unitID, unitDefID, unitTeam, builderID?` | после создания юнита; `builderID` отсутствует, если создан не строителем ([`LuaHandle.cpp#L1123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1123)) |
| `UnitFinished` | `unitID, unitDefID, unitTeam` | когда юнит достроен (для готовых юнитов — сразу после `UnitCreated`) |
| `UnitDestroyed` | `unitID, unitDefID, unitTeam, attackerID?, attackerDefID?, attackerTeam?, weaponDefID` | при уничтожении; данные атакующего зависят от видимости/LOS ([`LuaHandle.cpp#L1255`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1255)) |

- `UnitCreated` вызывается и для нанофрейма (когда начинается постройка), и для готового юнита через `CreateUnit` (`UnitFinished` для готового юнита приходит в том же кадре/следом). Если вам нужен только готовый юнит, отслеживайте `UnitFinished`, а не `UnitCreated`.
- Для событий столкновений/`UnitMoveFailed` движок использует `Script.SetWatchUnit(unitDefID, true)` как фильтр дорогих call-in'ов ([`LuaHandleSynced.cpp#L2279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2279)); для `UnitCreated`/`UnitDestroyed` регистрация watch не требуется.
- В LuaUI `UnitDestroyed` может не прийти для юнита, который ни разу не был виден; не используйте LuaUI-события для подсчёта юнитов врага — берите данные из `RulesParam` или synced-логики.

## Ограничения

- Не делайте в `UnitCreated` тяжёлых операций на каждого юнита (перебор всех юнитов/юнитдефов); при массовом спавне это заметно влияет на симуляцию.
- Создание/удаление юнитов внутри `UnitCreated` может привести к рекурсии; при необходимости откладывайте действие на `GameFrame`.
- `UnitCreated`/`UnitDestroyed` в synced-коде вызываются в детерминированном порядке, но не полагайтесь на порядок между разными гаджетами без учёта `layer`.

## Связанные разделы

- [../units/lifecycle.md](../units/lifecycle.md) · [../gadgets/lifecycle.md](../gadgets/lifecycle.md) · [../gadgets/gadget-api.md](../gadgets/gadget-api.md)
- [create-unit.md](create-unit.md) · [destroy-unit.md](destroy-unit.md) · [../lua-api/call-ins/callins-01.md](../lua-api/call-ins/callins-01.md)
