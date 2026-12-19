# Включить и выключить маскировку (cloak)

**Статус:** `VERIFIED_SOURCE` для `Spring.SetUnitCloak`, `SetUnitStealth`, `SetUnitSonarStealth`, `GetUnitIsCloaked`, `AllowUnitCloak`/`AllowUnitDecloak`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`). Подробный разбор механики — [../units/cloaking-detection.md](../units/cloaking-detection.md).

## Задача

Скрыть юнит от вражеского LOS (cloak), включить/выключить невидимость для радара/сонара или запретить/разрешить маскировку по условию.

## Контекст

- `Spring.SetUnitCloak`, `SetUnitStealth`, `SetUnitSonarStealth`, `SetUnitAlwaysVisible` — **synced-only** (`LuaSyncedCtrl.cpp`).
- `Spring.GetUnitIsCloaked(unitID)` — synced-read (в LuaUI — для видимых/союзных юнитов, `ParseAllyUnit`).
- `Spring.SetUnitCloak` меняет только `wantCloak` (желание), а фактическое состояние `isCloaked` пересчитывается на следующем `SlowUpdateCloak` юнита (обычно раз в 15 кадров) с вызовом `AllowUnitCloak(unitID, enemyID)` ([`Unit.cpp#L2526`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2526)).
- В `2026.11.11` движок **не списывает** энергию за `cloakCost`/`cloakCostMoving` автоматически; если стоимость нужна, реализуйте её через `AllowUnitCloak`/`AllowUnitDecloak` и Resources API.

## Минимальный пример

```lua
-- LuaRules/Gadgets/cloak_example.lua
function gadget:GetInfo()
    return {
        name    = "Cloak Example",
        desc    = "Переключает маскировку выделенного/указанного юнита и проверяет условие",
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
    gadgetHandler:AddChatAction("cloak", function(cmd, line, words, playerID)
        local unitID = tonumber(words[1])
        local state = words[2]
        if not (unitID and (state == "on" or state == "off")) then
            Spring.Echo("[cloak] usage: /luarules cloak <unitID> on|off")
            return true
        end
        if not Spring.ValidUnitID(unitID) then
            Spring.Echo("[cloak] invalid unitID", unitID)
            return true
        end
        local ud = UnitDefs[Spring.GetUnitDefID(unitID)]
        if not ud or not ud.canCloak then
            Spring.Echo("[cloak] unit cannot cloak:", ud and ud.name or "?")
            return true
        end
        Spring.SetUnitCloak(unitID, state == "on")
        Spring.Echo(string.format("[cloak] unit %d wantCloak=%s (current=%s)",
            unitID, tostring(state == "on"), tostring(Spring.GetUnitIsCloaked(unitID))))
        return true
    end, " <unitID> on|off: включить/выключить маскировку")
end

-- Вызывается движком на SlowUpdateCloak, когда юнит хочет маскироваться.
function gadget:AllowUnitCloak(unitID, enemyID)
    local ud = UnitDefs[Spring.GetUnitDefID(unitID)]
    if not ud or not ud.canCloak then
        return false
    end
    -- Пример ограничения: маскировка недоступна, если у команды нет энергии.
    local teamID = Spring.GetUnitTeam(unitID)
    if teamID then
        local energy = Spring.GetTeamResources(teamID, "energy") or 0
        if energy <= 0 then
            return false
        end
    end
    return true
end

-- Вызывается при попытке снять маскировку (выстрел, ремонт и т. п.).
-- Верните false, чтобы сохранить маскировку даже при выстреле (decloakOnFire).
function gadget:AllowUnitDecloak(unitID, objectID, weaponNum)
    return true
end
```

## Пояснение

### `Spring.SetUnitCloak(unitID, cloak?, cloakArg?)`

Реализация в `2026.11.11` ([`LuaSyncedCtrl.cpp#L3024`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3024)):

- `cloak` boolean: `wantCloak = true/false`.
- `cloak` number: `wantCloak = (number != 0)`. **Числовые режимы 1..4 из doc-комментария (`free cloak`, `no decloaking`, `ultimate`) в коде отсутствуют** — все ненулевые числа просто включают `wantCloak`; полагаться на режимы 2–4 нельзя (`PARTIAL`/несоответствие документации исходнику).
- `cloakArg` number → записывается в `unit->decloakDistance` (радиус, при приближении врага снимается маскировка; elmos).
- `cloakArg` boolean: `true` → `abs(unitDef->decloakDistance)`, `false` → `unitDef->decloakDistance` (значение из UnitDef, может быть отрицательным для специальной логики).
- Функция возвращает `nil`; изменение применяется на следующем `SlowUpdateCloak`, а не мгновенно.

### Условия и стоимость

- `AllowUnitCloak(unitID, enemyID)` вызывается в `GetNewCloakState`: `enemyID` — ближайший враг в радиусе `decloakDistance` (или сам юнит при проверке оглушения). Возврат `false` не даёт юниту замаскироваться.
- `AllowUnitDecloak(unitID, objectID, weaponNum)` вызывается при попытке снять маскировку (`ScriptDecloak`): при выстреле (`decloakOnFire`), ремонте/рекламе/строительстве. Возврат `false` сохраняет маскировку (`isCloaked = false` не выставляется). При этом `wantCloak` не сбрасывается, и на следующем slow-update юнит снова может замаскироваться, если `AllowUnitCloak` разрешает ([`Unit.cpp#L2563`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2563)).
- Чтобы списывать энергию за маскировку, в `AllowUnitCloak`/`AllowUnitDecloak` (или в `GameFrame` для уже замаскированных) проверяйте `Spring.GetTeamResources(teamID, "energy")` и списывайте `Spring.UseTeamResource(teamID, "energy", cost)`. Не делайте это в `GetUnitIsCloaked`-цикле каждый кадр: используйте slow-update-хуки/интервал.

### Радарная и сонарная невидимость

```lua
Spring.SetUnitStealth(unitID, true)       -- не виден радару (если не beingBuilt)
Spring.SetUnitSonarStealth(unitID, true)  -- не виден сонару под водой
Spring.SetUnitAlwaysVisible(unitID, true) -- всегда виден (перекрывает cloak при modInfo.alwaysVisibleOverridesCloaked)
```

- `SetUnitStealth`/`SetUnitSonarStealth` просто выставляют `unit->stealth`/`unit->sonarStealth` ([`LuaSyncedCtrl.cpp#L3060`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3060), [`LuaSyncedCtrl.cpp#L3078`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3078)).
- Это не то же самое, что cloak: stealth скрывает от радара, но юнит остаётся видимым в LOS; cloak скрывает от LOS (и, соответственно, от автонаведения).
- `SetUnitAlwaysVisible` — synced-функция ([`LuaSyncedCtrl.cpp#L3169`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3169)); не используйте как замену cloak для игровых правил, это флаг видимости.

### Чтение состояния

`Spring.GetUnitIsCloaked(unitID)` возвращает `isCloaked` или `nil`, если юнит не найден/недоступен ([`LuaSyncedRead.cpp#L3840`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3840)). В LuaUI для вражеского замаскированного юнита вызов может не вернуть значение (`ParseAllyUnit`).

## Ограничения

- `canCloak = false` в UnitDef не мешает `SetUnitCloak` выставить `wantCloak`, но без вашего `AllowUnitCloak`/логики юнит может не маскироваться; проверяйте `ud.canCloak`.
- Не полагайтесь на числовые режимы 2–4 из doc-комментария: в `2026.11.11` они не реализованы.
- Не вызывайте `SetUnitCloak` из LuaUI; отправьте запрос synced-гаджету и проверьте права/стоимость.
- В мультиплеере изменение маскировки должно происходить синхронно; не используйте локальные настройки/время.

## Связанные разделы

- [../units/cloaking-detection.md](../units/cloaking-detection.md) · [../units/what-is-unit.md](../units/what-is-unit.md) · [../lua-api/synced-control/spring-01.md](../lua-api/synced-control/spring-01.md)
- [../lua-api/call-ins/synced-callins.md](../lua-api/call-ins/synced-callins.md) · [../weapons/targeting-and-aiming.md](../weapons/targeting-and-aiming.md)
