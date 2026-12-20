# Реагировать на создание и уничтожение юнита

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для call-in'ов `UnitCreated`, `UnitFinished`, `UnitDestroyed`, `AllowUnitCreation`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Выполнить действие при появлении юнита: выдать приказ, начислить ресурс, записать данные, показать уведомление в UI, запретить создание юнита по условию.

## Контекст

- В **synced** `LuaRules/Gadgets/*.lua` события приходят для всех юнитов и содержат полные данные; используйте их для игровой логики.
- В **LuaUI/виджетах** `UnitCreated`/`UnitDestroyed` тоже доступны (call-in есть в контексте `ui`), но только для видимых/известных клиенту юнитов и с учётом LOS; UI-события могут приходить с задержкой/не для всех юнитов.
- `AllowUnitCreation` — только synced; возврат `false` запрещает создание. Он вызывается при постройке строителем (`CBuilderCAI::ExecuteBuildCmd`, 7 аргументов) и при заказе фабрики (`CFactory::QueueBuild`, 3 аргумента без координат), но **не** при `Spring.CreateUnit`.
- В примере отслеживаются юниты `light_turret` и `pulse_tank` из уроков 02–03; замените имена на свои, если нужно.

## Минимальный пример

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

`UnitCreated` печатает событие появления, `UnitFinished` публикует `RulesParam` и печатает завершение, `UnitDestroyed` логирует гибель и данные атакующего, если они доступны. Для чужих юнитов в LuaUI часть данных атакующего может отсутствовать.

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

### Пример для LuaUI (уведомление)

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

Не пытайтесь менять игровое состояние (создавать/уничтожать юнитов, менять здоровье) в этом виджете: эти API доступны только в synced-контексте; для реакции на событие отправьте сообщение в `LuaRules` (`Spring.SendLuaRulesMsg`) и обработайте его в synced-гаджете. Уведомление в LuaUI может не прийти для юнита, который ни разу не был виден, и может задерживаться относительно synced-кадра.

## Проверка результата

1. Запустите матч с гаджетом и создайте/постройте отслеживаемый юнит (`light_turret` или `pulse_tank`).
2. Ожидаемо в `infolog.txt`: `[tracker] created <name> id=<id> team=<team> builder=<id|nil>`, затем `[tracker] finished <name> <id> team <team>` (для готового юнита — вскоре после `UnitCreated`).
3. Уничтожьте юнит (например, уроном/командой) — появится `[tracker] destroyed <name> id=<id> team=<team> attacker=<id|nil>`.
4. Для проверки запрета установите команде `tanks_unlocked=1` через `Spring.SetTeamRulesParam(teamID, "tanks_unlocked", 1)` из synced-кода и попробуйте построить `pulse_tank`; при отсутствии флага фабрика/строитель не начнёт постройку и в логе появится `[tracker] tank creation blocked for team <team>`.
5. В LuaUI-примере нажмите создать видимого юнита — должно появиться `[ui] new unit: <name> team <team>`; для невидимого врага уведомления может не быть.

## Пояснение

| Call-in | Аргументы | Когда вызывается |
|---|---|---|
| `AllowUnitCreation` | `unitDefID, builderID, builderTeam [, x, y, z, facing]` | перед созданием юнита штатной постройкой (фабрика передаёт 3 аргумента, строитель — 7); возвращает `allow, dropOrder` |
| `UnitCreated` | `unitID, unitDefID, unitTeam, builderID?` | после создания юнита; `builderID` отсутствует, если создан не строителем ([`LuaHandle.cpp#L1123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1123)) |
| `UnitFinished` | `unitID, unitDefID, unitTeam` | когда юнит достроен (для готовых юнитов — сразу после `UnitCreated`) |
| `UnitDestroyed` | `unitID, unitDefID, unitTeam, attackerID?, attackerDefID?, attackerTeam?, weaponDefID` | при уничтожении; данные атакующего зависят от видимости/LOS ([`LuaHandle.cpp#L1255`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1255)) |

- `UnitCreated` вызывается и для нанофрейма (когда начинается постройка), и для готового юнита через `CreateUnit` (`UnitFinished` для готового юнита приходит в том же кадре/следом). Если вам нужен только готовый юнит, отслеживайте `UnitFinished`, а не `UnitCreated`.
- `AllowUnitCreation` вызывается в двух местах: `CFactory::QueueBuild` передаёт `buildInfo = nullptr`, поэтому в Lua приходят только `unitDefID, builderID, builderTeam`; `CBuilderCAI::ExecuteBuildCmd` передаёт `&build`, поэтому приходят все 7 аргументов с `x,y,z,facing`. `Spring.CreateUnit` этот call-in не вызывает.
- Для событий столкновений/`UnitMoveFailed` движок использует `Script.SetWatchUnit(unitDefID, true)` как фильтр дорогих call-in'ов ([`LuaHandleSynced.cpp#L2279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2279)); для `UnitCreated`/`UnitDestroyed` регистрация watch не требуется.
- В LuaUI `UnitDestroyed` может не прийти для юнита, который ни разу не был виден; не используйте LuaUI-события для подсчёта юнитов врага — берите данные из `RulesParam` или synced-логики.

??? note "Внутреннее устройство движка (C++): UnitCreated/Finished/Destroyed"
    - `CUnit::Init` (`Unit.cpp` L402–L414) вызывает `eventHandler.UnitCreated(this, builder)` и `eoh->UnitCreated(...)`, затем для готового (`!beingBuilt`) юнита — `FinishedBuilding(true)`, которая вызывает `eventHandler.UnitFinished(this)` (`Unit.cpp` L429–L465). `CLuaHandle::UnitCreated` передаёт 3 или 4 аргумента (4 — при наличии `builder`), `UnitFinished` — 3 (`LuaHandle.cpp` L1123–L1163).
    - `CLuaHandle::UnitDestroyed` (`LuaHandle.cpp` L1253–L1289) передаёт 7 аргументов: `unitID, unitDefID, unitTeam, attackerID?, attackerDefID?, attackerTeam?, weaponDefID`; поля атакующего могут быть `nil`/скрыты правилами видимости.
    - `CSyncedLuaHandle::AllowUnitCreation` (`LuaHandleSynced.cpp` L654–L700): при `buildInfo != nullptr` передаёт 7 аргументов (`unitDefID, builderID, builderTeam, x, y, z, facing`), иначе 3; возвращает `{allow, dropOrder}`. Вызовы находятся в `CFactory::QueueBuild` (`Factory.cpp` L326, `buildInfo=nullptr`) и `CBuilderCAI::ExecuteBuildCmd` (`BuilderCAI.cpp` L688, `&build`). В `LuaSyncedCtrl::CreateUnit` вызова `AllowUnitCreation` нет.
    - `UnitCreated`/`UnitFinished`/`UnitDestroyed` — базовые call-in'ы `CLuaHandle`, поэтому доступны и в LuaUI, но для LuaUI данные фильтруются видимостью/LOS; `AllowUnitCreation` зарегистрирован только в synced-обработчике (`LuaHandleSynced.cpp`).
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Нет сообщений `[tracker] created/finished` | Гаджет не synced, неверные имена в `WATCHED` или `UnitDef` не загрузился | Проверьте `IsSyncedCode()`, имена `UnitDefs`, лог загрузки гаджета и `UnitCreated` |
| `AllowUnitCreation` не блокирует `Spring.CreateUnit` | `CreateUnit` не вызывает `AllowUnitCreation` | Проверяйте условие перед `CreateUnit` или обрабатывайте `UnitCreated` |
| Блокировка постройки фабрикой не срабатывает | В `AllowUnitCreation` используются `x/y/z/facing`, которые для фабрики `nil`; или неверный индекс `builderTeam` | Используйте только первые 3 аргумента для общих проверок; проверяйте `builderTeam` как 3-й аргумент |
| После возврата `false` заказ пропал/застрял | Неверный второй возврат `dropOrder` | `return false, true` — удалить заказ; `return false, false` — оставить в очереди и повторить позже |
| `UnitDestroyed` в LuaUI не приходит для врага | LuaUI видит только известных клиенту юнитов; событие зависит от LOS | Не используйте LuaUI для подсчёта врагов; публикуйте данные через `RulesParam`/synced-логику |
| В LuaUI-виджете ошибка при попытке изменить юнита | В LuaUI недоступны synced-функции (`CreateUnit`, `DestroyUnit`, `SetUnitHealth`) | Отправьте `Spring.SendLuaRulesMsg` в synced-гаджет и обработайте там |

## Ограничения

- Не делайте в `UnitCreated` тяжёлых операций на каждого юнита (перебор всех юнитов/юнитдефов); при массовом спавне это заметно влияет на симуляцию.
- Создание/удаление юнитов внутри `UnitCreated` может привести к рекурсии; при необходимости откладывайте действие на `GameFrame`.
- `UnitCreated`/`UnitDestroyed` в synced-коде вызываются в детерминированном порядке, но не полагайтесь на порядок между разными гаджетами без учёта `layer`.
- `AllowUnitCreation` не защищает от скриптового `Spring.CreateUnit`; для такого спавна проверки должны быть в вашем коде.

## Связанные разделы

- [../units/lifecycle.md](../units/lifecycle.md) · [../gadgets/lifecycle.md](../gadgets/lifecycle.md) · [../gadgets/gadget-api.md](../gadgets/gadget-api.md)
- [create-unit.md](create-unit.md) · [destroy-unit.md](destroy-unit.md) · [../lua-api/call-ins/callins-01.md](../lua-api/call-ins/callins-01.md)

??? info "Источники и проверка достоверности"
    - `LuaHandleSynced.cpp` L652–L700, L2279; `Factory.cpp` L313–L335; `BuilderCAI.cpp` L606–L720; `LuaHandle.cpp` L1121–L1163, L1253–L1289; `Unit.cpp` L402–L465; `LuaSyncedCtrl.cpp` L1853–L1950.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
