# Уничтожить юнит

**Статус:** `VERIFIED_SOURCE` для `Spring.DestroyUnit` и call-in'а `UnitDestroyed`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Убрать юнит из игры из synced-кода: по правилу игры, при выходе игрока, для очистки тестовых объектов или «тихого» удаления без взрыва.

## Контекст

- Только **synced** (`LuaRules/Gadgets/*.lua`).
- Функция требует контроля над юнитом (`ParseUnit` проверяет права управления командой юнита).
- После удаления движок вызывает `UnitDestroyed(unitID, unitDefID, unitTeam, attackerID, attackerDefID, attackerTeam, weaponDefID)`.

## Минимальный пример

```lua
-- LuaRules/Gadgets/cleanup_example.lua
function gadget:GetInfo()
    return {
        name    = "Cleanup Example",
        desc    = "Удаляет помеченные юниты без взрыва",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

function gadget:Initialize()
    gadgetHandler:AddChatAction("clearmarked", function(cmd, line, words, playerID)
        local removed = 0
        for _, unitID in ipairs(Spring.GetAllUnits()) do
            local value = Spring.GetUnitRulesParam(unitID, "remove_me")
            if value and value ~= 0 then
                Spring.DestroyUnit(unitID, false, true, nil, true)
                removed = removed + 1
            end
        end
        Spring.Echo("[cleanup] removed", removed, "units")
        return true
    end, " : удалить юниты с RulesParam remove_me")
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam, attackerID, attackerDefID, attackerTeam, weaponDefID)
    local ud = UnitDefs[unitDefID]
    Spring.Echo(string.format("[cleanup] destroyed %s (id=%d, team=%d)",
        ud and ud.name or "?", unitID, unitTeam))
end
```

## Пояснение

Сигнатура ([`LuaSyncedCtrl.cpp#L1953`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1953)):

```text
Spring.DestroyUnit(
    unitID,
    selfd?,                -- true: как self-destruct (по умолчанию false)
    reclaimed?,            -- true: без DeathSequence и обломков; ресурсы НЕ возвращаются
    attackerID?,           -- UnitsID атакующего или nil
    cleanupImmediately?    -- true: удалить безусловно и сразу освободить UnitID
) -> nil
```

- `reclaimed = true` отключает анимацию смерти и обломки, но не начисляет ресурсы команде (это не `reclaim`-команда) ([`LuaSyncedCtrl.cpp#L1948`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1948)).
- `cleanupImmediately = true` — усиленная версия `reclaimed`: юнит удаляется безусловно, а ID становится доступен для повторного использования немедленно, а не через несколько кадров. Не используйте его без необходимости: другие гаджеты могут ещё хранить ID в этот же кадр.
- Внутри вызывается `ForcedKillUnit`; это штатное удаление, поэтому срабатывают `UnitDestroyed` и связанные события. Повторный вызов `DestroyUnit` для уже удалённого юнита ничем не опасен: `ParseUnit` вернёт `nil`.
- Рекурсивные вызовы `DestroyUnit` ограничены `MAX_CMD_RECURSION_DEPTH`; не удаляйте юнитов изнутри `UnitDestroyed` без крайней необходимости.

### Отличие от `CMD.SELFD` и `KillTeam`

- `Spring.GiveOrderToUnit(unitID, CMD.SELFD, {}, {})` запускает обычное самоуничтожение с учётом `selfDestructAs`, задержки и скрипта юнита.
- `Spring.DestroyUnit(unitID, true, false)` — принудительное удаление «как self-destruct», но без очереди команд.
- `Spring.KillTeam(teamID)` уничтожает все юниты команды; проверяйте права и не вызывайте его случайно в `GameStart`.

Если нужно нанести урон (с обработкой брони, щитов, `UnitPreDamaged`), используйте [modify-health.md](modify-health.md) (`Spring.AddUnitDamage`), а не `DestroyUnit`.

## Ограничения

- Из LuaUI `Spring.DestroyUnit` недоступен; отправьте запрос в synced-гаджет через `Spring.SendLuaRulesMsg` или отдайте команду `CMD.SELFD`.
- В LuaRules unsynced (`draw.lua`) функции нет.
- `DestroyUnit` синхронизируемый: вызывайте его в одинаковом порядке на всех клиентах; не используйте локальные условия (мышь, камера, время ОС).

## Связанные разделы

- [create-unit.md](create-unit.md) · [modify-health.md](modify-health.md) · [detect-unit-created.md](detect-unit-created.md)
- [../units/lifecycle.md](../units/lifecycle.md) · [../gadgets/gadget-api.md](../gadgets/gadget-api.md)
