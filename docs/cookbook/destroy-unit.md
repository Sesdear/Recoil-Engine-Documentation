# Уничтожить юнит

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Spring.DestroyUnit` и call-in'а `UnitDestroyed`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Убрать юнит из игры из synced-кода: по правилу игры, при выходе игрока, для очистки тестовых объектов или «тихого» удаления без взрыва.

## Контекст

- Только **synced** (`LuaRules/Gadgets/*.lua`).
- Функция требует контроля над юнитом (`ParseUnit` проверяет права управления командой юнита).
- После удаления движок вызывает `UnitDestroyed(unitID, unitDefID, unitTeam, attackerID, attackerDefID, attackerTeam, weaponDefID)`.
- Удаление синхронизируемо: вызывайте его в одинаковом порядке на всех клиентах.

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

Команда `/luarules clearmarked` перебирает все юниты, находит помеченные `RulesParam remove_me`, вызывает `Spring.DestroyUnit(unitID, false, true, nil, true)` (без self-destruct, с `reclaimed=true`, без атакующего, с немедленной очисткой) и логирует число удалённых. `UnitDestroyed` выводит информацию по каждому уничтоженному юниту.

## Проверка результата

1. Запустите матч и создайте пару юнитов (например, `/cheat`, затем `/give <unit>`). Для проверки пометьте один юнит из synced-гаджета/временного кода: `Spring.SetUnitRulesParam(unitID, "remove_me", 1)`.
2. Выполните `/luarules clearmarked`. Ожидаемо в логе: `[cleanup] removed 1 units` (или фактическое число помеченных юнитов) и для каждого удалённого — `[cleanup] destroyed <name> (id=<id>, team=<team>)`.
3. Помеченный юнит исчезает без анимации смерти и обломков; повторный вызов `clearmarked` выведет `[cleanup] removed 0 units`.
4. Убедитесь, что `UnitDestroyed` не запускает новые `DestroyUnit` рекурсивно и что удаление не ломает логику других гаджетов.

## Пояснение

### Сигнатура

Сигнатура ([`LuaSyncedCtrl.cpp#L1953`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1953)):

```text
Spring.DestroyUnit(
    unitID,
    selfd?,                -- true: как self-destruct (по умолчанию false)
    reclaimed?,            -- true: без DeathSequence и обломков; ресурсы НЕ возвращаются
    attackerID?,           -- UnitID атакующего или nil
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

??? note "Внутреннее устройство движка (C++): DestroyUnit и UnitDestroyed"
    - `LuaSyncedCtrl::DestroyUnit` (`LuaSyncedCtrl.cpp` L1953–L1994) проверяет `ParseUnit`, читает `selfd` (2-й аргумент, default `false`), `reclaimed` (3-й, default `false`), `cleanupImmediately` (5-й, default `false` -> `recycleID`), при необходимости парсит `attackerID` (4-й аргумент, `nil` допустим), проверяет `inDestroyUnit >= MAX_CMD_RECURSION_DEPTH`, вызывает `unit->ForcedKillUnit(attacker, selfDestr, reclaimed, -CSolidObject::DAMAGE_KILLED_LUA)`, а при `recycleID` — `unitHandler.GarbageCollectUnit(unit->id)` для немедленного возврата ID.
    - `ForcedKillUnit` уведомляет `eventHandler.UnitDestroyed` с аргументами `(unitID, unitDefID, unitTeam, attackerID, attackerDefID, attackerTeam, weaponDefID)`; `CLuaHandle::UnitDestroyed` передаёт 7 значений (`LuaHandle.cpp` L1253–L1289). Атакующие поля могут быть ограничены видимостью/LOS.
    - `UnitDestroyed` очищает зависимости/регистрации юнита; при `recycleID` освобождение ID происходит сразу, иначе — через несколько кадров.
    - `Spring.KillTeam` обходит команды/юниты команды; `CMD.SELFD` проходит обычную очередь команд и задержку self-destruct (см. `CommandAI`/`Unit::KillUnit`).
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Ничего не удаляется, `removed 0 units` | Юниты не помечены `remove_me` или параметр равен `0`/не установлен | Проверьте `Spring.SetUnitRulesParam(unitID, "remove_me", 1)` и `Spring.GetUnitRulesParam` до очистки |
| Команда `clearmarked` не реагирует | Гаджет не synced/не загружен | Проверьте `IsSyncedCode()`, `AddChatAction` и лог загрузки |
| После удаления у других гаджетов ошибки по `unitID` | Использован `cleanupImmediately=true`: ID сразу переиспользуется | Используйте `cleanupImmediately=false` (`Spring.DestroyUnit(unitID, false, true, nil, false)`) и обрабатывайте `UnitDestroyed` |
| `attempt to call field 'DestroyUnit'` из LuaUI | Функция доступна только в synced | Отправьте `Spring.SendLuaRulesMsg` в synced-гаджет или используйте `CMD.SELFD` |
| Юнит исчез, но ресурсы не вернулись | `reclaimed=true` не возвращает ресурсы (это не reclaim-команда) | Для возврата ресурсов используйте механику reclaim или начисляйте ресурсы явно |
| Ошибка рекурсии при удалении из `UnitDestroyed` | `DestroyUnit` вызывается рекурсивно глубже `MAX_CMD_RECURSION_DEPTH` | Не удаляйте юнитов из `UnitDestroyed`; откладывайте действия на `GameFrame` |

## Ограничения

- Из LuaUI `Spring.DestroyUnit` недоступен; отправьте запрос в synced-гаджет через `Spring.SendLuaRulesMsg` или отдайте команду `CMD.SELFD`.
- В LuaRules unsynced (`draw.lua`) функции нет.
- `DestroyUnit` синхронизируемый: вызывайте его в одинаковом порядке на всех клиентах; не используйте локальные условия (мышь, камера, время ОС).
- `cleanupImmediately = true` немедленно освобождает `UnitID` — другие гаджеты могут хранить старый ID в этот кадр.

## Связанные разделы

- [create-unit.md](create-unit.md) · [modify-health.md](modify-health.md) · [detect-unit-created.md](detect-unit-created.md)
- [../units/lifecycle.md](../units/lifecycle.md) · [../gadgets/gadget-api.md](../gadgets/gadget-api.md)

??? info "Источники и проверка достоверности"
    - `LuaSyncedCtrl.cpp` L1948–L1994; `LuaHandle.cpp` L1253–L1289; `Unit.cpp` (`ForcedKillUnit`/`KillUnit`); `LuaSyncedCtrl.cpp` (`KillTeam`).
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
