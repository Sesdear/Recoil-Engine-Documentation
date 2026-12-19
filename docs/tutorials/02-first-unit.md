# Урок 02. Первый юнит

**Цели:** добавить собственный `UnitDef` в игру, подключить модель, заспавнить юнита и увидеть его в игре.  
**Статус:** пример статически сверен с `UnitDef.cpp`/`inventory/unitdefs.json`; **в движке не запускался** (`PARTIAL`).

## Предварительные знания

- Пройден [01-first-game.md](01-first-game.md); вы умеете запускать `minimal-game` и читать `infolog.txt`.
- Знакомство с форматом `UnitDef`: [../units/what-is-unit.md](../units/what-is-unit.md), [../definitions/unitdefs/index.md](../definitions/unitdefs/index.md).

## Как движок находит определения

Basecontent `gamedata/unitdefs.lua` сканирует `units/*.fbi`, затем `units/*.lua` (Lua-файлы перекрывают FBI), после чего выполняет `gamedata/unitdefs_post.lua` ([`unitdefs.lua#L51`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L51), [`unitdefs.lua#L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L75)). Каждый Lua-файл возвращает таблицу вида `{ [unitName] = { ... } }`; ключи внутри def читаются без учёта регистра.

Движок проверяет, что `objectname` задан и файл `objects3d/<objectname>` (или `.3do`/`.s3o`) существует; иначе unit def удаляется при загрузке ([`unitdefs.lua#L127`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L127)).

## Шаги

### 1. Добавьте модель

Скопируйте учебную модель и текстуру из шаблона `rts-starter` в свой `minimal-game.sdd`:

```bash
cp examples/templates/rts-starter/objects3d/starter_tank.s3o  /path/to/minimal-game.sdd/objects3d/
cp examples/templates/rts-starter/unittextures/starter_unit.tga /path/to/minimal-game.sdd/unittextures/
```

Можно также сгенерировать их скриптом `examples/templates/rts-starter/tools/generate_assets.py`.

### 2. Создайте `units/light_turret.lua`

```lua
-- units/light_turret.lua
return {
    light_turret = {
        name        = "Light Turret",
        description = "Учебная статичная турель (первый юнит).",
        objectname  = "starter_tank.s3o",
        script      = "none.lua", -- NullUnitScript: движок не ищет .cob

        health      = 450,
        metalcost   = 90,
        energycost  = 60,
        buildtime   = 120,

        canmove     = false,
        canattack   = false,
        canguard    = false,
        canpatrol   = false,

        footprintx  = 2,
        footprintz  = 2,
        yardmap     = "oooo oooo",

        sightdistance = 380,

        explodeas     = "noweapon",
        selfdestructas = "noweapon",

        customparams = {
            role = "tutorial_turret",
        },
    },
}
```

Пояснения:
- `script = "none.lua"` — движок обрабатывает только `.cob`-скрипты напрямую; для не-`.cob` возвращается `CNullUnitScript`, предупреждений о скрипте нет ([`UnitScriptFactory.cpp#L31`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L31)). В уроке 03 мы заменим это на Lua unit script.
- `canmove = false` и `speed = 0` по умолчанию → `RequireMoveDef()` ложно, `MoveDef` не нужен ([`UnitDef.h#L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L82)).
- `yardmap` + неподвижность делают юнит зданием (`IsBuildingUnit()`), но фабрикой он не станет без `isFactory`/`builder` ([`UnitDef.h#L68`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L68)).
- `explodeas`/`selfdestructas = "noweapon"` — нужна заготовка weapon def, иначе движок пишет ошибку о missing `NOWEAPON` ([`UnitDef.cpp#L655`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L655)). Добавьте `weapons/noweapon.lua`.

### 3. Добавьте `weapons/noweapon.lua`

```lua
-- weapons/noweapon.lua
return {
    noweapon = {
        name           = "No Weapon",
        weapontype     = "Cannon",
        range          = 1,
        reloadtime     = 1.0,
        weaponvelocity = 100,
        damage         = { default = 0 },
        size           = 1,
        rgbcolor       = [[0.2 0.2 0.2]],
    },
}
```

`gamedata/weapondefs.lua` сканирует `weapons/*.lua` и загружает таблицы «имя → def» ([`weapondefs.lua#L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/weapondefs.lua#L70)).

### 4. Добавьте логирование создания юнита

В `LuaRules/Gadgets/hello_world.lua` добавьте:

```lua
function gadget:UnitCreated(unitID, unitDefID, unitTeam, builderID)
    local ud = UnitDefs[unitDefID]
    Spring.Echo("[minimal-game] UnitCreated", unitID, ud and ud.name or "?", "team", unitTeam)
end
```

### 5. Запустите и заспавните юнита

1. Запустите игру как в уроке 01 с `--game "Minimal Recoil Game 0.1.0"`.
2. В чате включите читы (нужны для `/give`) и выдайте юнита:

```text
/cheat
/give light_turret
```

Команда `/give` — synced-команда, требующая cheat ([`inventory/commands.json`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L183)); она создаёт юнит на позиции курсора (или `@x,y,z`, если указать).

## Ожидаемый результат

- В `infolog.txt` нет ошибок `removed light_turret unit def` / `missing model file` / `Couldn't find WeaponDef NOWEAPON`.
- В логе появляется строка `[minimal-game] UnitCreated <id> light_turret team 0`.
- На карте появляется статичная модель танка без анимации (NullUnitScript).

## Как проверить статически

```bash
luac -p /path/to/minimal-game.sdd/units/light_turret.lua
luac -p /path/to/minimal-game.sdd/weapons/noweapon.lua
luac -p /path/to/minimal-game.sdd/LuaRules/Gadgets/hello_world.lua
```

## Типичные ошибки

| Проблема | Причина | Решение |
|---|---|---|
| `removed light_turret unit def, missing model file` | нет `objects3d/starter_tank.s3o` | скопируйте модель или измените `objectname` |
| `Couldn't find WeaponDef NOWEAPON` | нет `weapons/noweapon.lua` | добавьте weapon def `noweapon` |
| юнит не появляется | `/give` без `/cheat` или имя def с ошибкой | включите cheat; проверьте точное имя в логе |
| `WARNING: Couldn't find a MoveClass...` | `canmove = true` без `movementClass`/movedef | для статичного юнита оставьте `canmove = false`, для мобильного добавьте movedef |
| `isFactory` не работает | для фабрики нужны `builder`, `yardMap`, `buildOptions` | см. [../units/builders-and-factories.md](../units/builders-and-factories.md) |

**Проверьте имена полей:** ключи `UnitDef` в Lua-файле и в `UnitDefs[id]` различаются регистром/именами (`metalcost` → `metalCost`, `buildtime` → `buildTime`, `sightdistance` → `sightDistance`, `workertime` → `buildSpeed`); подробнее [../units/what-is-unit.md](../units/what-is-unit.md) и [../definitions/unitdefs/index.md](../definitions/unitdefs/index.md).

## Ссылки

- [../units/what-is-unit.md](../units/what-is-unit.md) · [../units/lifecycle.md](../units/lifecycle.md) · [../definitions/unitdefs/index.md](../definitions/unitdefs/index.md)
- [`UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L274), [`gamedata/unitdefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L51)
- [03-first-weapon.md](03-first-weapon.md) — следующий урок.
