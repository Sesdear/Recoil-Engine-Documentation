<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 05-first-weapon-unit — первый юнит с оружием

**Каталог проекта:** [`examples/projects/05-first-weapon-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/05-first-weapon-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`weapon_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/LuaRules/Gadgets/weapon_demo.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/LuaRules/main.lua), [`weapon_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/LuaUI/Widgets/weapon_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/gamedata/modrules.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/modinfo.lua), [`gun_turret.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/objects3d/gun_turret.s3o), [`target_dummy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/objects3d/target_dummy.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/tools/generate_assets.py), [`gun_turret.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/units/gun_turret.lua), [`target_dummy.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/units/target_dummy.lua), [`gun_turret.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/unittextures/gun_turret.tga), [`no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/weapons/no_weapon.lua), [`pulse_cannon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/05-first-weapon-unit/weapons/pulse_cannon.lua)

## Назначение

Пример `UnitDef` + `WeaponDef` и проверки стрельбы:

- `weapons/pulse_cannon.lua` — `LaserCannon` с `range`, `reloadtime`,
  `weaponvelocity`, `damage`, `duration`, `turret`, `tolerance`;
- `units/gun_turret.lua` — статичная турель, подключающая оружие через
  `weapons = { { name = "pulse_cannon" } }`;
- `units/target_dummy.lua` — мишень на другой команде;
- гаджет спавнит турель и мишень, отдаёт приказ
  `Spring.GiveOrderToUnit(turretID, CMD.ATTACK, { targetID }, 0)` и логирует
  здоровье/состояние перезарядки; чат-команда `/spawntarget` создаёт новую
  мишень.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`.
- **Минимум две команды** (или Gaia-команда), чтобы у турели была вражеская
  цель. Если в матче только одна не-Gaia команда и Gaia отсутствует, гаджет
  выведет предупреждение и не создаст мишень.
- Python 3 + репозиторий документации — только для перегенерации ассетов.
- `zip`/`7z` для `pack.sh`.

## Структура

```text
05-first-weapon-unit/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── units/
│   ├── gun_turret.lua                # турель с weapons = pulse_cannon
│   └── target_dummy.lua              # мишень без оружия
├── weapons/
│   ├── pulse_cannon.lua              # LaserCannon
│   └── no_weapon.lua                 # noweapon-заглушка
├── objects3d/
│   ├── gun_turret.s3o
│   └── target_dummy.s3o
├── unittextures/
│   └── gun_turret.tga                # общая текстура для обеих моделей
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── weapon_demo.lua           # спавн, CMD.ATTACK, /spawntarget, лог
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── weapon_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели `gun_turret.s3o` (24×22×26 с пушкой) и `target_dummy.s3o` (18×30×18)
  и текстура `gun_turret.tga` — собственные, генерируются
  `tools/generate_assets.py` через `tools/s3o/s3o.py`.

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/gun_turret.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/target_dummy.s3o
  ```

- Справочники: [WeaponDef reference](../definitions/weapondefs/reference.md),
  [гайд по WeaponDef](../weapons/weapon-definition-guide.md),
  [типы оружия](../weapons/weapon-types.md).

## Запуск и упаковка

```bash
cp -r examples/projects/05-first-weapon-unit /path/to/engine/games/05-first-weapon-unit.sdd

cd examples/projects/05-first-weapon-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "First Weapon Unit Project 0.1.0" --map "<имя карты>"
```

Для проверки в матче с одной командой можно использовать `/give` или
подключить второго игрока/AI; также работает чат-команда `/spawntarget`.

## Разбор `WeaponDef`

`weapons/pulse_cannon.lua` (ключи приводятся `LuaParser` к нижнему регистру;
значение `weapontype` регистрозависимо и должно совпадать с
`WeaponLoader.cpp` — `"LaserCannon"`):

| Поле | Значение | Что делает |
|---|---|---|
| `weapontype` | `LaserCannon` | создаёт `CLaserCannon` (небаллистический снаряд-лазер) |
| `range` | `360` | максимальная дальность наведения (элмо) |
| `reloadtime` | `1.0` | секунд между выстрелами (начинает отсчёт с первого выстрела очереди) |
| `weaponvelocity` | `700` | скорость снаряда, элмо/с; внутренний тег `projectilespeed` (`weaponVelocity` — внешнее имя) |
| `duration` | `0.04` | визуальная длина луча LaserCannon (доля от `speed`, только визуал) |
| `damage` | `{ default = 30 }` | таблица урона по классам брони; `default` — для остальных |
| `areaofeffect` | `0` | диаметр области урона (в `WeaponDef` масштабируется на 0.5 в `DynDamageArray`) |
| `turret` | `true` | оружие наводится независимо от корпуса (`onlyForward = false`) |
| `tolerance` | `5000` | внешнее имя `maxAngle` (16-битные угловые единицы); применяется при `turret=false` |
| `targetmoveerror` | `0.1` | ошибка упреждения по движущейся цели |
| `avoidfeature` | `false` | не избегать фич (иначе снаряд может взорваться о камень) |
| `rgbcolor` | `{0.35, 0.75, 1.0}` | цвет снаряда (таблица `float3` или строка `"r g b"`) |

`units/gun_turret.lua` подключает оружие:

```lua
weapons = {
    { name = "pulse_cannon" }, -- имя WeaponDef; можно добавить maxAngleDif, mainDir и др.
},
```

`turret = true` задаётся именно в `WeaponDef`, а не в элементе `UnitDef.weapons`
(в элементе `weapons` читаются `name`, `slaveTo`, `maxAngleDif`, `mainDir`,
`badTargetCategory`, `onlyTargetCategory`, `fastAutoRetargeting` и др. —
см. `UnitDefWeapon` в `UnitDef.cpp`).

Гаджет `weapon_demo.lua`:

- выбирает владельца (первая не-Gaia команда) и врага (следующая не-Gaia
  команда, иначе Gaia);
- спавнит `gun_turret` и `target_dummy` на расстоянии 256 элмо;
- отдаёт приказ `Spring.GiveOrderToUnit(turretID, CMD.ATTACK, { targetID }, 0)`
  (для команды по объекту параметр — ID юнита; см. `CMD.ATTACK`);
- каждые 5 с логирует `Spring.GetUnitHealth` и
  `Spring.GetUnitWeaponState(turretID, 1, "reloadTime")`; если мишень
  уничтожена, спавнит новую;
- `/spawntarget` — новая мишень и повторный приказ атаки.

## Ожидаемый результат

- В логе: `spawned gun_turret ...`, `spawned target_dummy ...`,
  `GiveOrderToUnit(turret=..., CMD.ATTACK, {...}) -> true`, далее
  `GiveOrderToUnit`/`status` строки с уменьшающимся `targetHP`.
- Турель стреляет синими импульсами (`LaserCannon`) по мишени; без
  Lua-скрипта сама модель башни не вращается (см. проект 06), но движок
  наводит оружие логически и производит выстрелы.
- Мишень теряет здоровье; после смерти гаджет создаёт новую мишень.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/05-first-weapon-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля
  `WeaponDef` сверены с `rts/Sim/Weapons/WeaponDef.cpp`,
  `WeaponLoader.cpp`, `inventory/weapondefs.json`; API приказа/чтения —
  с `inventory/lua-api.json`.
- **Ассеты проверены**: `generate_assets.py` выполнен, обе модели
  провалидированы `tools/s3o/s3o.py` (0 ошибок, ожидаемое предупреждение
  `no_texture2`).
- **Упаковка проверена** (`./pack.sh sdz`, листинг архива); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: попадание/урон, наведение `LaserCannon` и
  поведение при отсутствии врага не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/05-first-weapon-unit.sdz | head -30
```

## Источники и связанные разделы

- [Как составить `WeaponDef`](../weapons/weapon-definition-guide.md)
- [Примеры оружия](../weapons/examples.md), [типы оружия](../weapons/weapon-types.md)
- [Наведение и стрельба](../weapons/targeting-and-aiming.md), [урон и броня](../weapons/damage-and-armor.md)
- [Справочник `WeaponDefs`](../definitions/weapondefs/reference.md)
- [Юниты: команды](../units/commands.md)

<div class="lesson-nav" markdown>

[← 04-first-unit-model — юнит с процедурной S3O-моделью](04-first-unit-model.md){ .md-button }

[Далее: 06-tank-rotating-turret — танк с вращающейся башней →](06-tank-rotating-turret.md){ .md-button .md-button--primary .lesson-next }

</div>
