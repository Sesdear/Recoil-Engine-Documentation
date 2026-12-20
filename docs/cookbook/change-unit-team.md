# Передать юнит другой команде (given / captured)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Spring.TransferUnit`, `CUnit::ChangeTeam`, `AllowUnitTransfer`, `UnitGiven`/`UnitTaken`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Передать юнит другой команде: подарить союзнику, передать по триггеру сценария или захватить (capture) без обычной механики захвата.

## Контекст

- Только **synced** (`LuaRules`/`LuaGaia`): `Spring.TransferUnit` находится в `LuaSyncedCtrl` ([`LuaSyncedCtrl.cpp#L1997`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1997)).
- Функция `Spring.SetUnitTeam` в `2026.11.11` **отсутствует**; используйте `Spring.TransferUnit`.
- Передача уважает лимит `maxThisUnit` для нового типа/команды и вызывает `AllowUnitTransfer(unitID, unitDefID, oldTeam, newTeam, capture)`; если кто-то вернёт `false`, передача не состоится ([`Unit.cpp#L1600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600)).

## Минимальный пример

```lua
-- LuaRules/Gadgets/gift_unit.lua
function gadget:GetInfo()
    return {
        name    = "Gift Unit Example",
        desc    = "Передаёт выбранный юнит другой команде по команде /luarules gift <unitID> <teamID> [capture]",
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
    gadgetHandler:AddChatAction("gift", function(cmd, line, words, playerID)
        local unitID = tonumber(words[1])
        local newTeamID = tonumber(words[2])
        local captured = (words[3] == "capture")
        if not (unitID and newTeamID) then
            Spring.Echo("[gift] usage: /luarules gift <unitID> <teamID> [capture]")
            return true
        end
        if not Spring.ValidUnitID(unitID) then
            Spring.Echo("[gift] invalid unitID", unitID)
            return true
        end
        local oldTeamID = Spring.GetUnitTeam(unitID)
        if oldTeamID == newTeamID then
            Spring.Echo("[gift] unit already on team", newTeamID)
            return true
        end

        -- given = true (по умолчанию): подарок; false: захват.
        -- adjustUnitLimit = false: не переносить слот лимита.
        local ok = Spring.TransferUnit(unitID, newTeamID, not captured, false)
        Spring.Echo(string.format("[gift] unit %d team %d -> %d (%s): %s",
            unitID, oldTeamID, newTeamID, captured and "capture" or "given", ok and "ok" or "failed"))
        return true
    end, " <unitID> <teamID> [capture]: передать юнит")
end
```

Команда `/luarules gift <unitID> <teamID> [capture]` вызывает `Spring.TransferUnit`: третий аргумент `given` равен `true` для подарка и `false` для захвата; четвёртый `adjustUnitLimit` в примере равен `false`, поэтому лимиты `maxUnits` команд не переносятся. Результат (`true`/`false`/`nil`) выводится в лог.

## Проверка результата

1. Запустите матч с двумя командами, создайте юнит и узнайте его `unitID` (например, через `/give`/отладочный вывод или `Spring.GetAllUnits()`).
2. Выполните `/luarules gift <unitID> <teamID>` (или с `capture` в конце).
3. Ожидаемо в логе: `[gift] unit <id> team <old> -> <new> (given|capture): ok`; юнит поменял владельца, его цвет/команда обновились, старые приказы сброшены.
4. При неверном ID — `[gift] invalid unitID`; при совпадении команд — `[gift] unit already on team`; при запрете в `AllowUnitTransfer` или лимите `maxThisUnit` — `failed`.

## Пояснение

### Сигнатура

```text
Spring.TransferUnit(
    unitID,
    newTeamID,
    given?,            -- по умолчанию true: ChangeGiven (подарок); false: ChangeCaptured (захват)
    adjustUnitLimit?   -- по умолчанию false; true: перенести один слот maxUnits
) -> boolean successfulTransfer
```

Сигнатура: [`LuaSyncedCtrl.cpp#L1997`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1997).

- `given` можно задать только при наличии `FullCtrl` (в synced `LuaRules` обычно есть); иначе используется `true`. Если `newTeamID` невалиден или `ParseUnit` не нашёл юнит/нет прав — функция возвращает `nil`/не возвращает значений.
- `adjustUnitLimit = true`: перед `ChangeTeam` увеличивает `maxUnits` новой команды и уменьшает у старой; при неудаче изменения откатываются ([`LuaSyncedCtrl.cpp#L2034`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2034)). Используйте только если действительно хотите перенести лимит.

### Что происходит при передаче

`CUnit::ChangeTeam`:

- проверяет `NumUnitsByTeamAndDef(newteam, def) >= maxThisUnit` (нельзя превысить лимит одинаковых юнитов);
- вызывает `AllowUnitTransfer(unitID, unitDefID, oldTeam, newTeam, capture)` — можно запретить передачу в гаджете;
- снимает выделение/группу, уведомляет `UnitTaken`/`UnitCaptured`, меняет владельца и союзную команду;
- переносит `storage` от старой команды к новой (если юнит не строится);
- сбрасывает команды (в `ChangeTeamReset`), останавливает атаки союзников по нему.

### Call-in'ы и проверка передачи

`AllowUnitTransfer(unitID, unitDefID, oldTeam, newTeam, capture)` вызывается в synced-контексте до изменения команды; возврат `false` отменяет передачу. Пример запрета передачи юнитов с определённым `RulesParam`:

```lua
function gadget:AllowUnitTransfer(unitID, unitDefID, oldTeam, newTeam, capture)
    -- запрет передачи юнитов с определённым RulesParam
    local locked = Spring.GetUnitRulesParam(unitID, "locked_to_team")
    if locked and locked ~= 0 then
        return false
    end
    return true
end
```

Уведомления в Lua: `UnitTaken(unitID, unitDefID, oldTeam, newTeam)` вызывается до смены команды (юнит ещё принадлежит старой), `UnitGiven(unitID, unitDefID, newTeam, oldTeam)` — после смены (юнит уже в новой команде). В C++ `CUnit::ChangeTeam` вызывает оба события и для подарка, и для захвата; отдельного Lua call-in'а `UnitCaptured` нет (есть только C++ событие `eoh->UnitCaptured`). Если нужна проверка доступных call-in'ов, сверяйтесь с [../lua-api/call-ins/callins-01.md](../lua-api/call-ins/callins-01.md).

??? note "Внутреннее устройство движка (C++): ChangeTeam и уведомления"
    - `CUnit::ChangeTeam(int newteam, ChangeType type)` (`Unit.cpp` L1600–L1675): проверка `NumUnitsByTeamAndDef >= maxThisUnit`, вызов `eventHandler.AllowUnitTransfer(this, newteam, type == ChangeCaptured)`, снятие выделения/группы, `eventHandler.UnitTaken(this, oldteam, newteam)`, `eoh->UnitCaptured(*this, oldteam, newteam)`, перенос `storage` для недостроенных/готовых юнитов, смена `team`/`allyteam`, `unitHandler.ChangeUnitTeam`, `eventHandler.UnitGiven(this, oldteam, newteam)`, `eoh->UnitGiven(...)`, `ChangeTeamReset()` при несоюзных командах.
    - `ChangeTeamReset` (`Unit.cpp` L1678+) останавливает атаки союзников (`StopAttackingAllyTeam`), очищает очередь команд (включая build-очереди фабрик), сбрасывает `ONOFF`/`REPEAT` и `CLOAK`.
    - `Spring.TransferUnit` (`LuaSyncedCtrl.cpp` L1997–L2055) инкрементирует/декрементирует `maxUnits` при `adjustUnitLimit` с откатом при неудаче, проверяет рекурсию через `MAX_CMD_RECURSION_DEPTH` и возвращает `successfulTransfer` (`true`/`false`/`nil`).
    - Lua call-in'ы: `AllowUnitTransfer(unitID, unitDefID, oldTeam, newTeam, capture)`, `UnitTaken(unitID, unitDefID, oldTeam, newTeam)`, `UnitGiven(unitID, unitDefID, newTeam, oldTeam)`; `UnitCaptured` в списке Lua call-in'ов отсутствует.
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `[gift] unit ... failed` | Запрет в `AllowUnitTransfer`, превышен `maxThisUnit` или невалидная команда | Проверьте обработчики `AllowUnitTransfer`, `UnitDefs`/лимит `maxThisUnit`, допустимость `newTeamID` |
| Функция вернула `nil` | Неверный `unitID`/`teamID` или нет прав `ParseUnit` | Проверьте `Spring.ValidUnitID`, команду и контекст synced |
| Не приходит `UnitGiven`/`UnitTaken` | Гаджет не synced или обработчик не зарегистрирован | Реализуйте call-in в synced-гаджете; проверьте имя функции и загрузку |
| После передачи у юнита остались старые приказы | Ожидание неверно: `ChangeTeam` сбрасывает очередь при несоюзных командах | Выдайте приказы заново после передачи; учитывайте `ChangeTeamReset` |
| `attempt to call field 'SetUnitTeam'` | Функции `Spring.SetUnitTeam` нет в `2026.11.11` | Используйте `Spring.TransferUnit` |
| Не обновляются лимиты команд | `adjustUnitLimit` оставлен `false` | Передайте `true`, если нужно перенести слот `maxUnits`, и учитывайте откат при ошибке |

## Ограничения

- `TransferUnit` синхронизируем: вызывайте только из synced-кода в детерминированном порядке.
- Передача юнита может изменить `resStorage` команд и их статистику; учитывайте это при балансе.
- После передачи старые приказы/очередь юнита сбрасываются; ID юнита сохраняется.
- `adjustUnitLimit = true` меняет `maxUnits` команд, но не проверяет, что у старой команды достаточно свободного лимита; при неудаче откат есть, но избегайте частых изменений лимита.
- Из LuaUI функции недоступны; для игрока-инициатора используйте команду/запрос в synced-гаджет с проверкой прав.

## Связанные разделы

- [assign-team.md](assign-team.md) · [../units/lifecycle.md](../units/lifecycle.md) · [../units/commands.md](../units/commands.md)
- [../lua-api/synced-control/spring-01.md](../lua-api/synced-control/spring-01.md) · [../lua-api/call-ins/synced-callins.md](../lua-api/call-ins/synced-callins.md)

??? info "Источники и проверка достоверности"
    - `LuaSyncedCtrl.cpp` L1997–L2055; `Unit.cpp` L1600–L1750; `LuaHandle.cpp` L1291–L1345 (`UnitTaken`/`UnitGiven`); `LuaHandleSynced.cpp` L700–L735 (`AllowUnitTransfer`). Статус: `VERIFIED_SOURCE`.
    - Пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
