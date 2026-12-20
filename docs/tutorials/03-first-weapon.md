---
hide:
  - footer
---

# Урок 03. Первое оружие

**Результат:** у юнита появится оружие `pulse_cannon`, он сможет двигаться, наводиться на цель и стрелять. Мы добавим `WeaponDef`, `MoveDef` и Lua unit script с `AimWeapon`.

Продолжайте работать с папкой `Recoil/games/minimal-game.sdd` из [урока 02](02-first-unit.md).

??? info "Источники и проверка достоверности"

    **Статус:** API и формат сверены с `WeaponDef.cpp`, `LuaUnitScript.cpp`, `unit_script.lua`; **в движке не запускалось** (`PARTIAL`).

## Что это такое

**Оружие** в Recoil описывается отдельно от юнита — таблицей `WeaponDef`. В ней указывают тип оружия, дальность, урон, скорость перезарядки и визуальные параметры. Юнит лишь ссылается на нужное описание в поле `weapons`.

Чтобы ствол или турель могли поворачиваться и сообщать движку о готовности к выстрелу, нужен **скрипт юнита**. В этом уроке мы используем Lua unit script и штатный обработчик `unit_script.lua` из basecontent.

## Зачем это нужно

Неподвижная турель из урока 02 не может атаковать. В RTS-игре танк или башня должен:

- двигаться по местности;
- выбирать цель и наводить на неё оружие;
- стрелять с заданной скоростью и уроном.

Сделав один раз `WeaponDef` и скрипт, вы сможете переиспользовать их для разных юнитов и менять баланс в текстовых файлах.

## Как это работает

1. Движок загружает определения оружия из `weapons/*.lua` и юнита из `units/*.lua`.
2. Для мобильного юнита движок ищет `MoveDef` по имени из `movementclass`.
3. При появлении цели движок вызывает у скрипта юнита call-in `AimWeapon`.
4. Скрипт сообщает, что оружие наведено. В Lua unit script для этого выставляют состояние `aimReady = 1.0`; штатный `unit_script.lua` делает это автоматически, когда `AimWeapon` возвращает `true`.
5. Если оружие не подтвердило готовность, выстрел не происходит.

??? note "Внутреннее устройство движка (C++)"
    Последовательность выстрела в исходниках:

    - `Weapon.cpp` L397 — вызов `AimWeapon` скрипта юнита.
    - `unit_script.lua` L585 — обёртка `AimWeapon`: после возврата `true` выставляет `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0)`.
    - `LuaUnitScript.cpp` L120–L121 — обработка `aimReady` в Lua unit script; без framework `SetUnitWeaponState` нужно вызывать вручную.
    - `Weapon.cpp` L435 — `CWeapon::CanFire` не пропускает выстрел, пока `angleGood` (готовность наведения) равен `false`. Без `AimWeapon`, например с `CNullUnitScript`, оружие не стреляет.

    Дополнительно:

    - `WeaponDef.cpp` L29 — чтение тегов `WeaponDef`; регистр ключей не важен, а значения `weapontype` (`"Cannon"`, `"LaserCannon"`, `"MissileLauncher"`, ...) важны.
    - `UnitDef.cpp` L650 — `UnitDef::scriptName` формируется как `"scripts/" .. script`.
    - `UnitDef.cpp` L599 — мобильному юниту нужен `MoveDef` с именем из `movementClass`.
    - `unit_script.lua` L540 — при `Initialize` framework сканирует `scripts/` рекурсивно и находит скрипт по `scriptName` (точное совпадение, basename или замена `.cob` → `.lua`).

## Практическая реализация

Создайте или скопируйте в `minimal-game.sdd` следующие файлы:

```text
minimal-game.sdd/
├── weapons/
│   ├── noweapon.lua             # уже есть из урока 02
│   └── pulse_cannon.lua         # новое оружие
├── units/
│   ├── light_turret.lua         # из урока 02
│   └── pulse_tank.lua           # новый мобильный юнит
├── gamedata/
│   └── movedefs.lua             # класс движения ground_small
├── scripts/
│   └── pulse_tank.lua           # Lua unit script
└── LuaRules/Gadgets/
    └── unit_script_framework.lua # подключение unit_script.lua
```

Порядок действий:

1. Создайте `weapons/pulse_cannon.lua`.
2. Создайте `units/pulse_tank.lua` и проверьте, что нужный `MoveDef` (`ground_small`) доступен.
3. Добавьте `LuaRules/Gadgets/unit_script_framework.lua`, который подключает штатный Lua unit script framework.
4. Создайте `scripts/pulse_tank.lua` с функциями `Create`, `AimWeapon`, `FireWeapon`, `Killed`.
5. Запустите игру, выдайте юнита и проверьте стрельбу.

Код всех файлов приведён в разделе [«Пример кода»](#пример-кода) ниже.

### Как проверить в игре

В чате матча выполните:

```text
/cheat
/give pulse_tank
```

Затем создайте цель (например, `/give light_turret` для команды 1 после переключения `/team` или разместите юнита вручную) либо подведите врага и дайте приказ атаковать.

Проверьте в `infolog.txt`:

- загрузка `unit_script.lua` и `scripts/pulse_tank.lua`;
- отсутствие ошибок `Couldn't find WeaponDef pulse_cannon`, `Couldn't find UnitDef`, `MoveClass`;
- появление снаряда или луча при атаке.

### Проверка синтаксиса без запуска

```bash
luac -p units/pulse_tank.lua weapons/pulse_cannon.lua scripts/pulse_tank.lua \
        LuaRules/Gadgets/unit_script_framework.lua
```

## Пример кода

### 1. Описание оружия `weapons/pulse_cannon.lua`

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

`weapontype = "LaserCannon"` выбирает класс оружия и логику выстрела. `range`, `reloadtime` и `damage` задают дальность, темп и урон. Если добавить `soundstart`, имя звука должно существовать в `gamedata/sounds.lua` или таблице `sounds` игры.

### 2. Мобильный юнит `units/pulse_tank.lua`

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

Поле `weapons` связывает юнита с определением `pulse_cannon`. Для мобильного юнита нужен `MoveDef` с именем из `movementclass`; используйте `weapons/noweapon.lua` из урока 02 для полей `explodeas` и `selfdestructas`.

### 3. Класс движения `gamedata/movedefs.lua`

Скопируйте `gamedata/movedefs.lua` из `examples/templates/rts-starter` или добавьте минимальный `ground_small`:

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

`speedmodclass = 0` соответствует классу движения «танк»; `maxslope` и `maxwaterdepth` ограничивают проходимость по рельефу и воде.

### 4. Подключение framework `LuaRules/Gadgets/unit_script_framework.lua`

```lua
-- Загружаем штатный unit_script.lua из basecontent в окружение этого гаджета.
return VFS.Include("LuaGadgets/Gadgets/unit_script.lua", gadget, VFS.ZIP_ONLY)
```

Этот гаджет подключает штатный `unit_script.lua`. Он при `Initialize` находит `scripts/pulse_tank.lua` по `scriptName` и регистрирует call-in'ы юнита.

### 5. Скрипт юнита `scripts/pulse_tank.lua`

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

В framework `AimWeapon` выполняется в отдельном потоке и после возврата `true` выставляет `aimReady = 1.0`. Без framework пришлось бы вызывать `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0)` вручную. Возврат `1` из `Killed` включает появление обломка; в примере возвращается `0`, поэтому юнит исчезает без обломка.

## Описание параметров

### WeaponDef (`weapons/pulse_cannon.lua`)

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `weapontype` | string | — | Класс оружия; значение чувствительно к регистру и определяет поведение | `"LaserCannon"` |
| `range` | number | — | Дальность стрельбы | `340` |
| `reloadtime` | number | — | Интервал между выстрелами, секунды | `0.9` |
| `weaponvelocity` | number | — | Скорость снаряда | `900` |
| `duration` | number | — | Время жизни луча/снаряда подходящего класса | `0.03` |
| `damage` | table | — | Урон по категориям брони | `{ default = 35 }` |
| `areaofeffect` | number | — | Радиус поражения | `0` |
| `turret` | bool | — | Оружие наводится как турель | `true` |
| `tolerance` | number | — | Допуск при наведении | `5000` |
| `targetmoveerror` | number | — | Ошибка упреждения движущейся цели | `0.1` |
| `rgbcolor` | string/table | — | Цвет визуального эффекта | `[[0.35 0.75 1.0]]` |
| `soundstart` | string | — | Звук выстрела; имя должно существовать в звуках игры | не задан |

### UnitDef и MoveDef

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `movementclass` | string | — | Имя `MoveDef` для мобильного юнита | `"ground_small"` |
| `script` | string | — | Имя файла Lua unit script; движок ищет его в `scripts/` | `"pulse_tank.lua"` |
| `speed` | number | — | Скорость движения в elmo/s | `96` |
| `turnrate` | number | — | Скорость поворота | `700` |
| `maxacc` / `maxdec` | number | — | Ускорение и замедление | `0.5` |
| `weapons` | table | — | Список ссылок на `WeaponDef` | `{ { name = "pulse_cannon" } }` |
| `maxslope` | number | — | Максимальный уклон, преодолимый MoveDef | `30` |
| `maxwaterdepth` | number | — | Максимальная глубина воды | `12` |
| `speedmodclass` | number | — | Класс местности для расчёта скорости | `0` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Танк не стреляет | нет `AimWeapon`/`aimReady` | подключите Lua unit script или вызывайте `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0)` |
| `Couldn't find WeaponDef pulse_cannon` | имя в `weapons` не совпадает с ключом `pulse_cannon` | проверьте ключ в `weapons/pulse_cannon.lua` и запись в `weapons = { ... }` |
| Танк не двигается, ошибка `MoveClass` | нет `MoveDef` с именем `ground_small` | добавьте `gamedata/movedefs.lua` или скопируйте файл из `rts-starter` |
| Ошибка `piece not found` | скрипт вызывает `piece("turret")`, а в модели нет такой части | не используйте `piece()` или назовите части модели правильно |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - [`Weapon.cpp` L397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L397) — вызов `AimWeapon` скрипта юнита при наведении.
    - [`Weapon.cpp` L435](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L435) — `CWeapon::CanFire` проверяет `angleGood`; без `AimWeapon` выстрел не происходит.
    - [`unit_script.lua` L585](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L585) — framework выставляет `aimReady` после возврата `true` из `AimWeapon`.
    - [`LuaUnitScript.cpp` L120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L120) и [L121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L121) — обработка `aimReady` в Lua unit script.
    - [`WeaponDef.cpp` L29](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L29) — чтение тегов `WeaponDef` и чувствительность значений `weapontype`.
    - [`UnitDef.cpp` L650](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L650) — путь `scripts/<script>` для `scriptName`.
    - [`UnitDef.cpp` L599](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L599) — привязка `movementClass` к `MoveDef`.
    - [`unit_script.lua` L540](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L540) — скан `scripts/` и регистрация call-in'ов.

??? info "Источники и проверка достоверности"
    - API и формат сверены с `WeaponDef.cpp`, `LuaUnitScript.cpp`, `unit_script.lua`.
    - Пошаговый запуск в движке не выполнялся (`PARTIAL`).
    - Связанные разделы: [Lua Unit Scripts](../animations/lua-unit-scripts.md), [WeaponDefs](../definitions/weapondefs/index.md), [UnitDefs](../definitions/unitdefs/index.md).

## Связанные материалы

- [Урок 01. Первая игра](01-first-game.md)
- [Урок 02. Первый юнит](02-first-unit.md)
- [Оружие](../weapons/index.md)
- [Руководство по WeaponDef](../definitions/weapondefs/index.md)
- [Lua Unit Scripts](../animations/lua-unit-scripts.md)
- [Повернуть башню / навести оружие](../cookbook/rotate-turret.md)
- [Отследить выстрел / появление снаряда](../cookbook/shot-event.md)

## Следующий шаг

Научитесь добавлять собственную игровую логику в synced-гаджет: переходите к [уроку 04 «Первый гаджет»](04-first-gadget.md).

<div class="lesson-nav" markdown>

[← Первый юнит](02-first-unit.md){ .md-button }

[Далее: Первый гаджет →](04-first-gadget.md){ .md-button .md-button--primary .lesson-next }

</div>
