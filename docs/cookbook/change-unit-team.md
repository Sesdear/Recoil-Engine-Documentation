# Передать юнит другой команде (given / captured)

**Статус:** `VERIFIED_SOURCE` для `Spring.TransferUnit`, `CUnit::ChangeTeam`, `AllowUnitTransfer`, `UnitGiven`/`UnitCaptured`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Передать юнит другой команде: подарить союзнику, передать по триггеру сценария или захватить (capture) без обычной механики захвата.

## Контекст

- Только **synced** (`LuaRules`/`LuaGaia`): `Spring.TransferUnit` находится в `LuaSyncedCtrl` ([`LuaSyncedCtrl.cpp#L1997`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1997)).
- Функция `Spring.SetUnitTeam` в `2026.11.11` **отсутствует**; используйте `Spring.TransferUnit`.
- Передача уважает лимит `maxThisUnit` для нового типа/команды и вызывает `AllowUnitTransfer(unitID, newTeamID, isCaptured)`; если кто-то вернёт `false`, передача не состоится ([`Unit.cpp#L1600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600)).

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

## Пояснение

Сигнатура ([`LuaSyncedCtrl.cpp#L1997`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1997)):

```text
Spring.TransferUnit(
    unitID,
    newTeamID,
    given?,            -- по умолчанию true: ChangeGiven (подарок); false: ChangeCaptured (захват)
    adjustUnitLimit?   -- по умолчанию false; true: перенести один слот maxUnits
) -> boolean successfulTransfer
```

- `given` можно задать только при наличии `FullCtrl` (в synced `LuaRules` обычно есть); иначе используется `true`. Если `newTeamID` невалиден или `ParseUnit` не нашёл юнит/нет прав — функция возвращает `nil`/не возвращает значений.
- `adjustUnitLimit = true`: перед `ChangeTeam` увеличивает `maxUnits` новой команды и уменьшает у старой; при неудаче изменения откатываются ([`LuaSyncedCtrl.cpp#L2034`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2034)). Используйте только если действительно хотите перенести лимит.
- `CUnit::ChangeTeam`:
  - проверяет `NumUnitsByTeamAndDef(newteam, def) >= maxThisUnit` (нельзя превысить лимит одинаковых юнитов);
  - вызывает `AllowUnitTransfer(unitID, unitDefID, oldTeam, newTeam, capture)` — можно запретить передачу в гаджете;
  - снимает выделение/группу, уведомляет `UnitTaken`/`UnitCaptured`, меняет владельца и союзную команду;
  - переносит `storage` от старой команды к новой (если юнит не строится);
  - сбрасывает команды (в `ChangeTeamReset`), останавливает атаки союзников по нему ([`Unit.cpp#L1600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600)).
- Call-in'ы: `UnitGiven(unitID, unitDefID, newTeam, oldTeam)` при `given=true` и `UnitTaken`/`UnitCaptured` (C++ eventHandler); если вы хотите получать уведомление в Lua, проверьте доступные call-in'ы (`UnitGiven`, `UnitTaken`, `UnitCaptured`) в [../lua-api/call-ins/callins-01.md](../lua-api/call-ins/callins-01.md).

### Проверка передачи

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

`AllowUnitTransfer` вызывается в synced-контексте до изменения команды; возврат `false` отменяет передачу.

## Ограничения

- `TransferUnit` синхронизируем: вызывайте только из synced-кода в детерминированном порядке.
- Передача юнита может изменить `resStorage` команд и их статистику; учитывайте это при балансе.
- После передачи старые приказы/очередь юнита сбрасываются; ID юнита сохраняется.
- `adjustUnitLimit = true` меняет `maxUnits` команд, но не проверяет, что у старой команды достаточно свободного лимита; при неудаче откат есть, но избегайте частых изменений лимита.
- Из LuaUI функции недоступны; для игрока-инициатора используйте команду/запрос в synced-гаджет с проверкой прав.

## Связанные разделы

- [assign-team.md](assign-team.md) · [../units/lifecycle.md](../units/lifecycle.md) · [../units/commands.md](../units/commands.md)
- [../lua-api/synced-control/spring-01.md](../lua-api/synced-control/spring-01.md) · [../lua-api/call-ins/synced-callins.md](../lua-api/call-ins/synced-callins.md)
