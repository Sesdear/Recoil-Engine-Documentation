# Отследить выстрел / появление снаряда

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `ProjectileCreated`/`ProjectileDestroyed`, `Script.SetWatchProjectile` и LUS call-in'ов `Shot`/`FireWeapon`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Узнать в Lua, что юнит выстрелил (для звука, эффекта, счётчика выстрелов, способности), или получить ID созданного снаряда.

## Контекст

- В Recoil `2026.11.11` **нет** отдельного call-in'а `UnitFired`/`WeaponFired` в списке движковых call-in'ов (`inventory/callins.json`); для событий выстрела используйте:
  1. **Lua unit script** call-in'ы `FireWeapon(weaponNum)` и `Shot(weaponNum)` (только synced, внутри скрипта юнита);
  2. **synced-гаджет** с `ProjectileCreated(proID, proOwnerID, weaponDefID)` и `ProjectileDestroyed(proID, ownerID, proWeaponDefID)`.
- `ProjectileCreated`/`ProjectileDestroyed` приходят только для `WeaponDefID`, зарегистрированных через `Script.SetWatchProjectile(weaponDefID, true)` (или `Script.SetWatchWeapon`, который включает сразу несколько дорогих call-in'ов) ([`LuaHandleSynced.cpp#L2307`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2307), [`LuaHandleSynced.cpp#L2345`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2345)).
- Для piece-снарядов (отстреливаемые обломки) watch регистрируется с `weaponDefID = -1`; тогда в call-in `weaponDefID` также равен `-1`. В примере отслеживается оружие `pulse_cannon` (из [урока 03](../tutorials/03-first-weapon.md)); замените имя на своё.

## Минимальный пример

### Вариант 1: synced-гаджет по снарядам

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

В `Initialize` гаджет находит `WeaponDefID` по имени `pulse_cannon` и включает watch. `ProjectileCreated` увеличивает счётчик выстрелов владельца, публикует его в `RulesParam` и пишет в лог; `ProjectileDestroyed` получает событие исчезновения снаряда, `Shutdown` снимает watch, `UnitDestroyed` очищает таблицу счётчиков.

### Вариант 2: событие в Lua unit script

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
- Внутри LUS `unitID` — переменная окружения конкретного юнита, а `Spring.*` доступен как глобальная таблица; при использовании `script.FireWeapon`/`script.Shot` в неправильно настроенном окружении проверяйте, что скрипт загружен через `unit_script.lua` или ваш аналог.

## Проверка результата

1. Запустите матч с гаджетом и юнитом, вооружённым `pulse_cannon` (например, `pulse_tank` из урока 03).
2. В `infolog.txt` при инициализации должно появиться `[shots] watching weaponDefID <id>`; если оружие не найдено — `[shots] weapon def not found: pulse_cannon`.
3. Заставьте юнит выстрелить (атака цели или приказ). Ожидаемо появятся строки `[shots] owner <unitID> projectile <proID> total 1`, затем `total 2` и т. д.
4. Проверьте `Spring.GetUnitRulesParam(unitID, "shots_fired")` из synced/LuaUI — счётчик должен совпадать с числом выстрелов.
5. После выгрузки/перезагрузки гаджета watch снимается в `Shutdown`; повторная загрузка снова вызывает `Initialize`.

## Пояснение

- `Script.SetWatchProjectile(weaponDefID, watch)` — включает/выключает call-in'ы `ProjectileCreated`/`ProjectileDestroyed` для данного `WeaponDefID` ([`LuaHandleSynced.cpp#L2345`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2345)). Watch действует только в synced-обработчике.
- `ProjectileCreated(proID, proOwnerID, weaponDefID)` вызывается при создании снаряда; для burst-снарядов `weaponDefID` может отсутствовать/быть `-1`, но `Spring.GetProjectileDefID(proID)`/`GetProjectileName` работают внутри call-in'а ([`LuaHandle.cpp#L2214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2214)).
- `ProjectileDestroyed(proID, ownerID, proWeaponDefID)` вызывается при удалении снаряда ([`LuaHandle.cpp#L2264`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2264)); для piece-снарядов `proWeaponDefID` может быть `-1`.
- `ProjectileCreated` приходит в synced-части; в LuaUI его получить нельзя (LuaUI не может зарегистрировать `Script.SetWatchProjectile`, и `watchProjectileDefs` в unsynced-обработчике пуст). Для отображения в HUD публикуйте счётчик через `RulesParam` (`{ public = true }`) и читайте в виджете.

??? note "Внутреннее устройство движка (C++): watch и unit script call-in'ы"
    - `SetWatchDef(Synced, Projectile)` (`LuaHandleSynced.cpp` L2345–L2357) регистрирует `Script.SetWatchProjectile`; `SetWatchWeapon` (`L2307–L2330`) документирует эквивалентность `SetWatchExplosion + SetWatchProjectile + SetWatchAllowTarget`. `GetWatchProjectile` возвращает состояние watch.
    - `CLuaHandle::ProjectileCreated` (`LuaHandle.cpp` L2225–L2261): если `watchProjectileDefs` пуст — возврат; если `!p->weapon && !p->piece` — возврат; для weapon проверяет `watchProjectileDefs[wd->id]`, для piece — `watchProjectileDefs[last]`; передаёт `(p->id, owner ? owner->id : -1, wd ? wd->id : -1)`. `ProjectileDestroyed` (`L2274–L2316`) аналогично передаёт `(p->id, ownerID, pwdefID)`.
    - `UnitScript` call-in'ы: `CLuaUnitScript::FireWeapon` (`LuaUnitScript.cpp` L1018) вызывает `LUAFN_FireWeapon` с `weaponNum + LUA_WEAPON_BASE_INDEX`; `Shot` (`L878–L883`) — `Call(LUAFN_Shot, weaponNum + LUA_WEAPON_BASE_INDEX)`. `unit_script.lua` включает `FireWeapon` в `thread_wrap`, а `Shot` — нет; `Wrap_AimWeapon`/`Wrap_Killed` отдельно оборачивают `AimWeapon`/`Killed`.
    - `LuaHandleSynced.cpp` L70–L125: synced-обработчик не добавляет `LuaUnsyncedRead`; `Script.SetWatchProjectile` и watch-списки работают в synced-обработчике `CLuaHandle`.
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Нет событий `ProjectileCreated` | Не вызван `Script.SetWatchProjectile`/неверный `WeaponDefID`/гаджет не synced | Проверьте лог `[shots] watching weaponDefID ...`, `IsSyncedCode()` и вызов watch в `Initialize` |
| `weapon def not found` | Имя `WATCHED_WEAPON_NAME` не совпадает с `WeaponDef.name` или оружие не загружено | Сверьте имя в `weapons/*.lua` и `WeaponDefs`; при необходимости ищите по `WeaponDefs` в `Initialize` |
| События приходят для всех снарядов | Вызван `SetWatchWeapon` (три вида call-in'ов) вместо `SetWatchProjectile` или watch для лишних ID | Используйте `Script.SetWatchProjectile` только для нужного `WeaponDefID` |
| `ProjectileCreated` в LuaUI не работает | Call-in требует synced-обработчика и watch; LuaUI не получает эти события | Перенесите трекер в synced `LuaRules/Gadgets`, публикуйте счётчик в `RulesParam` |
| Циклический watch после перезагрузки | Забыт `Shutdown` с `SetWatchProjectile(id, false)` | Снимайте watch в `Shutdown` |
| `FireWeapon`/`Shot` не вызываются | Скрипт юнита не загружен или не является LUS/LUS-фреймворк не подключён | Проверьте `UnitDef.script`, `unit_script.lua` и лог загрузки скрипта |
| `Shot` не даёт ID снаряда | В `CLuaUnitScript::Shot` нет передачи `ProjectileID` | Используйте `ProjectileCreated` в synced-гаджете, если нужен ID/работа со снарядом |
| Lua-ошибка `weaponNum` в `AimWeapon`/`Shot` | В unit script индексы оружий 1-based (`weaponNum + LUA_WEAPON_BASE_INDEX`) | Используйте переданный `weaponNum` как 1-based индекс в `Spring.*` API |

## Ограничения

- Регистрируйте `SetWatchProjectile` только для нужных `WeaponDefID`: это фильтр дорогих call-in'ов, и включение для всех оружий увеличивает нагрузку.
- В synced-контексте `ProjectileCreated`/`ProjectileDestroyed` вызываются для каждого снаряда отслеживаемого оружия; не выполняйте в них тяжёлых операций (создание таблиц, перебор юнитов).
- Не пытайтесь считать выстрелы в LuaUI через `ProjectileCreated`: для этого нужен synced-гаджет и передача данных через `RulesParam`/`SendToUnsynced`.
- `SetWatchProjectile`/`SetWatchWeapon` доступны только в synced-обработчике; в LuaUI их нет.

## Связанные разделы

- [spawn-projectile.md](spawn-projectile.md) · [../projectiles/lifecycle.md](../projectiles/lifecycle.md) · [../weapons/reload-burst-accuracy.md](../weapons/reload-burst-accuracy.md)
- [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md) · [../lua-api/call-ins/synced-callins.md](../lua-api/call-ins/synced-callins.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaHandleSynced.cpp` L70–L125, L2307–L2375; `rts/Lua/LuaHandle.cpp` L2212–L2316; `rts/Sim/Units/Scripts/LuaUnitScript.cpp` L878–L883, L1018; `rts/Sim/Units/Scripts/LuaScriptNames.cpp` L27–L61; `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`; `rts/Sim/Weapons/Weapon.cpp`.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
