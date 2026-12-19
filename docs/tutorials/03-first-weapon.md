---
hide:
  - footer
---

# Урок 03. Первое оружие

**Цели:** добавить `WeaponDef`, привязать его к юниту и оживить оружие через Lua unit script (`AimWeapon`).  
**Статус:** API и формат сверены с `WeaponDef.cpp`, `LuaUnitScript.cpp`, `unit_script.lua`; **в движке не запускалось** (`PARTIAL`).

## Предварительные знания

- Уроки [01](01-first-game.md), [02](02-first-unit.md).
- Представление о Callins/Lua unit scripts: [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md), [../definitions/weapondefs/index.md](../definitions/weapondefs/index.md).

## Как работает выстрел

1. Движок ищет цель/команду и вызывает `AimWeapon` скрипта юнита ([`Weapon.cpp#L397`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L397)).
2. `AimWeapon` должен сообщить движку, что оружие готово: в COB это возврат из функции, в **Lua unit script** — `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0)` или обёртка `unit_script.lua`, которая делает это автоматически по возврату `true` ([`unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L585), [`LuaUnitScript.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L120)).
3. Без `AimWeapon` (например, с `CNullUnitScript`) `angleGood` остаётся `false`, и `CWeapon::CanFire` не пропускает выстрел ([`Weapon.cpp#L435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L435)). Поэтому для стреляющего юнита нужен скрипт.

## Шаги

### 1. Создайте `weapons/pulse_cannon.lua`

```lua
-- weapons/pulse_cannon.lua
return {
    pulse_cannon = {
        name           = "Pulse Cannon",
        weapontype     = "LaserCannon",
        range          = 340,
        reloadtime     = 0.9,
        weaponvelocity = 900,
        duration       = 0.03,
        damage         = { default = 35 },
        areaofeffect   = 0,
        turret         = true,
        tolerance      = 5000,
        targetmoveerror = 0.1,
        rgbcolor       = [[0.35 0.75 1.0]],
    },
}
```

Теги читаются `WeaponDef::WeaponDef`; регистр ключей не важен, а **значения** `weapontype` (`"Cannon"`, `"LaserCannon"`, `"MissileLauncher"`, ...) важны ([`WeaponDef.cpp#L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L29)). Если добавите `soundstart`, имя звука должно существовать в `gamedata/sounds.lua`/`sounds` игры.

### 2. Создайте юнит с оружием `units/pulse_tank.lua`

```lua
-- units/pulse_tank.lua
return {
    pulse_tank = {
        name        = "Pulse Tank",
        description = "Учебный танк с импульсной пушкой.",
        objectname  = "starter_tank.s3o",
        script      = "pulse_tank.lua", -- scripts/pulse_tank.lua

        health      = 520,
        metalcost   = 140,
        energycost  = 160,
        buildtime   = 180,

        canmove     = true,
        speed       = 96,          -- elmo/s (современное поле; см. UnitDef.cpp)
        turnrate    = 700,
        maxacc      = 0.5,
        maxdec      = 0.5,
        footprintx  = 2,
        footprintz  = 2,
        movementclass = "ground_small",

        canattack   = true,
        canguard    = true,
        canpatrol   = true,
        sightdistance = 460,

        weapons = {
            { name = "pulse_cannon" },
        },

        explodeas      = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

Вам нужен movedef `ground_small` (см. `examples/templates/rts-starter/gamedata/movedefs.lua`) и `weapons/noweapon.lua` из урока 02. Скопируйте `gamedata/movedefs.lua` из `rts-starter` или добавьте свой:

```lua
-- gamedata/movedefs.lua
return {
    {
        name          = "ground_small",
        footprintx    = 2,
        footprintz    = 2,
        maxslope      = 30,
        maxwaterdepth = 12,
        speedmodclass = 0, -- Tank
    },
}
```

`UnitDef::scriptName = "scripts/" .. script` ([`UnitDef.cpp#L650`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L650)), поэтому файл скрипта — `scripts/pulse_tank.lua`. Для мобильного юнита нужен `MoveDef` с именем из `movementClass` ([`UnitDef.cpp#L599`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L599)).

### 3. Подключите штатный framework Lua unit scripts

Создайте `LuaRules/Gadgets/unit_script_framework.lua`:

```lua
-- Загружаем штатный unit_script.lua из basecontent в окружение этого гаджета.
return VFS.Include("LuaGadgets/Gadgets/unit_script.lua", gadget, VFS.ZIP_ONLY)
```

`unit_script.lua` при `Initialize` сканирует `scripts/` рекурсивно, находит `scripts/pulse_tank.lua` по `scriptName` (точное совпадение/basename/замена `.cob` → `.lua`) и регистрирует call-in'ы юнита ([`unit_script.lua#L540`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L540)).

### 4. Создайте `scripts/pulse_tank.lua`

```lua
-- scripts/pulse_tank.lua (Lua unit script, framework unit_script.lua)
-- Для простоты модель не содержит вращающейся турели: AimWeapon просто
-- подтверждает готовность. Framework сам выставит aimReady=1.0 по возврату true.

function script.Create()
end

function script.AimWeapon(weaponNum, heading, pitch)
    return true
end

function script.FireWeapon(weaponNum)
end

function script.Killed(recentDamage, maxHealth)
    return 0 -- без обломка; framework вызовет SetDeathScriptFinished(0)
end
```

Обратите внимание: `AimWeapon` в framework оборачивается в поток и после возврата вызывает `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0/0.0)` ([`unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L585)). Без framework вам пришлось бы вызывать `SetUnitWeaponState` вручную ([`LuaUnitScript.cpp#L121`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L121)).

### 5. Проверьте в игре

```text
/cheat
/give pulse_tank
```

Затем создайте цель (например, `/give light_turret` для команды 1 после переключения `/team` или разместите юнита вручную) либо подведите врага и дайте приказ атаковать. В логе `infolog.txt` проверьте:
- загрузка `unit_script.lua` и `scripts/pulse_tank.lua`;
- отсутствие ошибок `Couldn't find WeaponDef pulse_cannon` / `Couldn't find UnitDef` / `MoveClass`;
- появление снаряда/луча при атаке.

## Ожидаемый результат

Танк двигается, наводится на врага и стреляет `LaserCannon`; при уничтожении исчезает без обломка (или с обломком, если вернуть `1` из `Killed`). Внешний вид выстрела определяется `WeaponDef` (`rgbcolor`, `texture*` и т. п.).

## Как проверить статически

```bash
luac -p units/pulse_tank.lua weapons/pulse_cannon.lua scripts/pulse_tank.lua \
        LuaRules/Gadgets/unit_script_framework.lua
```

## Типичные ошибки

| Проблема | Причина | Решение |
|---|---|---|
| Танк не стреляет | нет `AimWeapon`/`aimReady` | подключите Lua unit script или вызовите `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0)` |
| `WeaponDef pulse_cannon` не найден | имя в `weapons` не совпадает с ключом | проверьте ключ (`pulse_cannon`) и `weapons/pulse_cannon.lua` |
| Танк не двигается / ошибка MoveClass | нет movedef `ground_small` | добавьте `gamedata/movedefs.lua` |
| Ошибка `piece not found` | скрипт вызывает `piece("turret")`, а в модели нет такой части | не используйте `piece()` или назовите части в модели правильно |

## Ссылки

- [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md) · [../weapons/index.md](../weapons/index.md) · [../definitions/weapondefs/index.md](../definitions/weapondefs/index.md)
- [../cookbook/rotate-turret.md](../cookbook/rotate-turret.md) · [../cookbook/shot-event.md](../cookbook/shot-event.md)

<div class="lesson-nav" markdown>

[← Первый юнит](02-first-unit.md){ .md-button }

[Далее: Первый гаджет →](04-first-gadget.md){ .md-button .md-button--primary .lesson-next }

</div>
