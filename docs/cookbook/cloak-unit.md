# Включить и выключить маскировку (cloak)

??? info "Источники и проверка достоверности"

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

`AllowUnitCloak` проверяет `canCloak` и наличие энергии у команды: при нулевой энергии маскировка не включится. `AllowUnitDecloak` в примере всегда разрешает снятие маскировки; возврат `false` можно использовать для запрета принудительного снятия (например, при выстреле).

## Проверка результата

1. Запустите матч, создайте юнит с `canCloak = true` (например, из своего `UnitDef` или `/give` подготовленного юнита) и выполните `/luarules cloak <unitID> on`.
2. Ожидаемо в логе появится `[cloak] unit <id> wantCloak=true (current=false|true)`. `current` может остаться `false` сразу после команды: фактическое состояние меняется на следующем `SlowUpdateCloak`, а не мгновенно.
3. Подождите несколько slow-update-циклов (обычно ~15 кадров) и проверьте состояние снова (`/luarules cloak <unitID> on` выведет `current=true`, если хватает энергии и нет запрета `AllowUnitCloak`). При энергии `0` маскировка не включится.
4. Выполните `/luarules cloak <unitID> off` — `wantCloak=false`, после slow-update `current=false`.
5. Для юнита без `canCloak` выводится `[cloak] unit cannot cloak: <name>`.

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

??? note "Внутреннее устройство движка (C++): cloak и события"
    - `CUnit::SlowUpdateCloak(bool stunCheck)` (`Unit.cpp` L2526–L2541) вычисляет `newCloak = wantCloak && GetNewCloakState(stunCheck)`, вызывает `eventHandler.UnitCloaked/UnitDecloaked` при изменении состояния и обновляет `isCloaked`.
    - `GetNewCloakState` (`Unit.cpp` L2505–L2523): `closestEnemy` = результат `CGameHelper::GetClosestEnemyUnitNoLosTest(this, midPos, decloakDistance, allyteam, unitDef->decloakSpherical, modInfo.decloakRequiresLineOfSight)`; при проверке оглушения `closestEnemy = this`; возвращает `eventHandler.AllowUnitCloak(this, closestEnemy)`.
    - `ScriptDecloak` (`Unit.cpp` L2563–L2584): если `!isCloaked`, возвращает `!wantCloak || AllowUnitDecloak(this, object, weapon)`; если `AllowUnitDecloak` false — оставляет `isCloaked`; иначе ставит `isCloaked=false` и вызывает `eventHandler.UnitDecloaked`.
    - `SetUnitCloak` (`LuaSyncedCtrl.cpp` L3024–L3052) не разбирает номерные режимы: `lua_isnumber` → `wantCloak = (value != 0)`; `cloakArg`-число пишет `decloakDistance`, boolean выбирает `fabs(unitDef->decloakDistance)` или значение из UnitDef.
    - `AllowUnitCloak(unitID, enemyID?)` и `AllowUnitDecloak(unitID, objectID?, weaponNum?)` — synced call-in'ы (`LuaHandleSynced.cpp` L947–L1024); `enemyID` может быть `nil`, при stun-check равен `unitID`.
    - `SetUnitStealth`/`SetUnitSonarStealth` выставляют `unit->stealth`/`unit->sonarStealth`; `SetUnitAlwaysVisible` использует `SetWorldObjectAlwaysVisible`.
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `wantCloak=true`, но `current=false` | Состояние пересчитывается только на `SlowUpdateCloak`; мешает `AllowUnitCloak` (нет энергии, `canCloak=false`, враг в радиусе) или оглушение | Подождите slow-update; проверьте `AllowUnitCloak` и ресурс энергии, `UnitDefs[id].canCloak` |
| Маскировка не включается у юнита с `canCloak=true` | В вашем `AllowUnitCloak` возвращается `false` или энергия команды `<= 0` | Проверьте возврат `AllowUnitCloak` и `Spring.GetTeamResources(teamID, "energy")` |
| Режимы `SetUnitCloak(unitID, 2/3/4)` не дают бесплатной/улучшенной маскировки | В `2026.11.11` числовые режимы 1..4 не реализованы: любое ненулевое число = `wantCloak=true` | Реализуйте нужное поведение через `AllowUnitCloak`/`AllowUnitDecloak` и `cloakCost` вручную |
| `[cloak] unit cannot cloak` | У `UnitDef` нет `canCloak = true` | Добавьте `canCloak = true` (или `cloakCost` при загрузке — `canCloak` наследуется от ненулевого `cloakCost`, см. `UnitDef.cpp` L387) |
| В LuaUI состояние врага не читается | `GetUnitIsCloaked` использует `ParseAllyUnit`; для чужого/невидимого юнита данных нет | Публикуйте нужное состояние через `RulesParam` из synced-гаджета |
| Энергия не списывается за маскировку | Движок не списывает `cloakCost`/`cloakCostMoving` автоматически в `2026.11.11` | Реализуйте списание в `AllowUnitCloak`/`AllowUnitDecloak` или в synced `GameFrame` с интервалом |

## Ограничения

- `canCloak = false` в UnitDef не мешает `SetUnitCloak` выставить `wantCloak`, но без вашего `AllowUnitCloak`/логики юнит может не маскироваться; проверяйте `ud.canCloak`.
- Не полагайтесь на числовые режимы 2–4 из doc-комментария: в `2026.11.11` они не реализованы.
- Не вызывайте `SetUnitCloak` из LuaUI; отправьте запрос synced-гаджету и проверьте права/стоимость.
- В мультиплеере изменение маскировки должно происходить синхронно; не используйте локальные настройки/время.

## Связанные разделы

- [../units/cloaking-detection.md](../units/cloaking-detection.md) · [../units/what-is-unit.md](../units/what-is-unit.md) · [../lua-api/synced-control/spring-01.md](../lua-api/synced-control/spring-01.md)
- [../lua-api/call-ins/synced-callins.md](../lua-api/call-ins/synced-callins.md) · [../weapons/targeting-and-aiming.md](../weapons/targeting-and-aiming.md)

??? info "Источники и проверка достоверности"
    - `LuaSyncedCtrl.cpp` L3024–L3100, L3169–L3180; `LuaSyncedRead.cpp` L3840–L3853; `Unit.cpp` L2505–L2585; `UnitDef.cpp` L230–L235, L387, L500–L503; `ModInfo.cpp` L123, L379; `LuaHandleSynced.cpp` L947–L1024.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`) и в движке не запускался (`PARTIAL`).
