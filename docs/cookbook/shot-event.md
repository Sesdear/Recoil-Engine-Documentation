# Отследить выстрел / появление снаряда

**Статус:** `VERIFIED_SOURCE` для `ProjectileCreated`/`ProjectileDestroyed`, `Script.SetWatchProjectile` и LUS call-in'ов `Shot`/`FireWeapon`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Узнать в Lua, что юнит выстрелил (для звука, эффекта, счётчика выстрелов, способности), или получить ID созданного снаряда.

## Контекст

- В Recoil `2026.11.11` **нет** отдельного call-in'а `UnitFired`/`WeaponFired` в списке движковых call-in'ов (`inventory/callins.json`); для событий выстрела используйте:
  1. **Lua unit script** call-in'ы `FireWeapon(weaponNum)` и `Shot(weaponNum)` (только synced, внутри скрипта юнита);
  2. **synced-гаджет** с `ProjectileCreated(proID, proOwnerID, weaponDefID)` и `ProjectileDestroyed(proID, ownerID, proWeaponDefID)`.
- `ProjectileCreated`/`ProjectileDestroyed` приходят только для `WeaponDefID`, зарегистрированных через `Script.SetWatchProjectile(weaponDefID, true)` (или `Script.SetWatchWeapon`, который включает сразу несколько дорогих call-in'ов) ([`LuaHandleSynced.cpp#L2307`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2307), [`LuaHandleSynced.cpp#L2345`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2345)).

## Вариант 1: synced-гаджет по снарядам

```lua
-- LuaRules/Gadgets/shot_tracker.lua
function gadget:GetInfo()
    return {
        name    = "Shot Tracker",
        desc    = "Считает выстрелы pulse_cannon через ProjectileCreated",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local WATCHED_WEAPON_NAME = "pulse_cannon"
local watchedWeaponDefID
local shots = {}

local function FindWeaponDefIDByName(name)
    for weaponDefID, wd in pairs(WeaponDefs) do
        if wd.name == name then
            return weaponDefID
        end
    end
    return nil
end

function gadget:Initialize()
    watchedWeaponDefID = FindWeaponDefIDByName(WATCHED_WEAPON_NAME)
    if watchedWeaponDefID then
        Script.SetWatchProjectile(watchedWeaponDefID, true)
        Spring.Echo("[shots] watching weaponDefID", watchedWeaponDefID)
    else
        Spring.Echo("[shots] weapon def not found:", WATCHED_WEAPON_NAME)
    end
end

function gadget:Shutdown()
    if watchedWeaponDefID then
        Script.SetWatchProjectile(watchedWeaponDefID, false)
    end
end

function gadget:ProjectileCreated(proID, proOwnerID, weaponDefID)
    if weaponDefID ~= watchedWeaponDefID then
        return
    end
    shots[proOwnerID] = (shots[proOwnerID] or 0) + 1
    Spring.SetUnitRulesParam(proOwnerID, "shots_fired", shots[proOwnerID], { public = true })
    Spring.Echo("[shots] owner", proOwnerID, "projectile", proID, "total", shots[proOwnerID])
end

function gadget:ProjectileDestroyed(proID, ownerID, proWeaponDefID)
    if proWeaponDefID ~= watchedWeaponDefID then
        return
    end
    -- снаряд исчез (попадание/истечение TTL); здесь можно снять визуальный эффект
end

function gadget:UnitDestroyed(unitID)
    shots[unitID] = nil
end
```

### Пояснение

- `Script.SetWatchProjectile(weaponDefID, watch)` — включает/выключает call-in'ы `ProjectileCreated`/`ProjectileDestroyed` для данного `WeaponDefID` ([`LuaHandleSynced.cpp#L2345`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2345)).
- `ProjectileCreated(proID, proOwnerID, weaponDefID)` вызывается при создании снаряда; для burst-снарядов `weaponDefID` может отсутствовать/быть `-1`, но `Spring.GetProjectileDefID(proID)`/`GetProjectileName` работают внутри call-in'а ([`LuaHandle.cpp#L2214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2214)).
- `ProjectileDestroyed(proID, ownerID, proWeaponDefID)` вызывается при удалении снаряда ([`LuaHandle.cpp#L2264`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2264)); для piece-снарядов `proWeaponDefID` может быть `-1`.
- `ProjectileCreated` приходит в synced-части; в LuaUI его получить нельзя. Для отображения в HUD публикуйте счётчик через `RulesParam` (`{ public = true }`) и читайте в виджете.

## Вариант 2: событие в Lua unit script

В Lua unit script (framework `unit_script.lua`) доступны:

```lua
function script.FireWeapon(weaponNum)
    -- вызывается движком при выстреле (Weapon.cpp -> script->FireWeapon)
    -- используется для анимации отдачи/вспышки
end

function script.Shot(weaponNum)
    -- вызывается движком после выстрела (Weapon.cpp -> script->Shot)
    Spring.SetUnitRulesParam(unitID, "last_shot_frame", Spring.GetGameFrame(), { public = true })
end
```

- Сигнатуры и наличие: `FireWeapon` и `Shot` перечислены в `LuaScriptNames.cpp`; `CLuaUnitScript::Shot(weaponNum)` передаёт в call-in `weaponNum + LUA_WEAPON_BASE_INDEX` ([`LuaUnitScript.cpp#L878`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L878)).
- `FireWeapon` также входит в `thread_wrap` framework'а (`unit_script.lua`), поэтому внутри него можно использовать `WaitForTurn`/`WaitForMove`/`Sleep`.
- `Shot` получает только `weaponNum`: в `CLuaUnitScript::Shot` нет передачи `ProjectileID` (в исходнике оставлен комментарий о желательности этого), поэтому для работы с конкретным снарядом используйте `ProjectileCreated` в synced-гаджете.

## Ограничения

- Регистрируйте `SetWatchProjectile` только для нужных `WeaponDefID`: это фильтр дорогих call-in'ов, и включение для всех оружий увеличивает нагрузку.
- В synced-контексте `ProjectileCreated`/`ProjectileDestroyed` вызываются для каждого снаряда отслеживаемого оружия; не выполняйте в них тяжёлых операций (создание таблиц, перебор юнитов).
- Не пытайтесь считать выстрелы в LuaUI через `ProjectileCreated`: для этого нужен synced-гаджет и передача данных через `RulesParam`/`SendToUnsynced`.

## Связанные разделы

- [spawn-projectile.md](spawn-projectile.md) · [../projectiles/lifecycle.md](../projectiles/lifecycle.md) · [../weapons/reload-burst-accuracy.md](../weapons/reload-burst-accuracy.md)
- [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md) · [../lua-api/call-ins/synced-callins.md](../lua-api/call-ins/synced-callins.md)
