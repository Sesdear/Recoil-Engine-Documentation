<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 08-infantry-unit — пехотный юнит (KBot)

**Каталог проекта:** [`examples/projects/08-infantry-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/08-infantry-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`infantry_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaRules/Gadgets/infantry_demo.lua), [`unit_script.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaRules/Gadgets/unit_script.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaRules/main.lua), [`infantry_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaUI/Widgets/infantry_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/gamedata/movedefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/modinfo.lua), [`infantry.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/objects3d/infantry.s3o), [`target_dummy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/objects3d/target_dummy.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/pack.sh), [`infantry.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/scripts/infantry.lua), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/tools/generate_assets.py), [`light_infantry.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/units/light_infantry.lua), [`target_dummy.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/units/target_dummy.lua), [`infantry.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/unittextures/infantry.tga), [`infantry_rifle.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/weapons/infantry_rifle.lua), [`no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/08-infantry-unit/weapons/no_weapon.lua)

## Назначение

Пехотный юнит `light_infantry` с MoveDef класса `KBot`
(`speedModClass = 1`), моделью из rigid pieces и Lua Unit Script:

- `StartMoving`/`StopMoving` запускают/останавливают анимацию шага
  (`Turn` ног вокруг X + `WaitForTurn` в потоке с `Signal`/`SetSignalMask`);
- `AimWeapon1`/`FireWeapon1` — стрельба из `Rifle` с отдачей ствола
  (`Move(rifle, z_axis, ...)` + `Sleep`);
- гаджет спавнит пехотинца, даёт `CMD.MOVE` (чтобы включилась анимация шага),
  затем через 4 с — `CMD.ATTACK` по мишени `target_dummy`.

Проект показывает ограничение формата S3O: **скелетной/скиннинговой анимации
нет**; движение конечностей делается поворотами отдельных pieces.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`; минимум две команды (или Gaia) для мишени.
- Python 3 + репозиторий документации (для перегенерации модели).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
08-infantry-unit/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   ├── modrules.lua
│   └── movedefs.lua                  # infantry_bot: speedModClass = 1 (KBot)
├── units/
│   ├── light_infantry.lua            # KBot + weapons = infantry_rifle
│   └── target_dummy.lua
├── weapons/
│   ├── infantry_rifle.lua            # Rifle, hitscan, turret = false
│   └── no_weapon.lua
├── scripts/
│   └── infantry.lua                  # шаг + отдача
├── objects3d/
│   ├── infantry.s3o                  # torso -> leg_left/leg_right/arm_right/rifle
│   └── target_dummy.s3o
├── unittextures/
│   └── infantry.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       ├── unit_script.lua
│       └── infantry_demo.lua         # спавн, MOVE -> ATTACK, /spawntarget
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── infantry_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели/текстура — собственные, генерируются `tools/generate_assets.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/infantry.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/infantry.s3o
  ```

  Pieces: `torso` (root, 12×14×8, центр `y=18`), `leg_left` (pivot `(-3,11,0)`),
  `leg_right` (pivot `(3,11,0)`), `arm_right` (pivot `(7,22,0)`), `rifle`
  (pivot `(6,19,2)`, вытянут вдоль `+Z`). Bounds `(-6,0,-4)..(8.5,25,12)`.

## Запуск и упаковка

```bash
cp -r examples/projects/08-infantry-unit /path/to/engine/games/08-infantry-unit.sdd

cd examples/projects/08-infantry-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Infantry Unit Project 0.1.0" --map "<имя карты>"
```

## Разбор `UnitDef`, MoveDef и скрипта

### Movement: KBot

`gamedata/movedefs.lua`:

```lua
{ name = "infantry_bot", footprintx = 1, footprintz = 1,
  maxslope = 45, maxwaterdepth = 8, speedmodclass = 1, crushstrength = 0 }
```

`UnitDef::RequireMoveDef()` истинно при `canMove && speed > 0 && !canFly`;
`UnitDef.cpp` ищет `movementClass` в `MoveDefHandler` и создаёт
`CGroundMoveType`. `speedModClass = 1` (KBot) определяет скорость по
`kbotSpeed` из типов местности карты и `followGround = true`. `footprintX/Z =
1` даёт маленький footprint 1×1 клетку.

`units/light_infantry.lua`: `canmove = true`, `speed = 55`, `rspeed = 30`,
`maxacc = 0.25`, `maxdec = 0.3`, `turnrate = 2500`, `footprintx/z = 1`,
`movementclass = "infantry_bot"`, `health = 180`, `weapons =
{ { name = "infantry_rifle" } }`, `script = "infantry.lua"`,
`objectname = "infantry.s3o"`.

### Оружие

`weapons/infantry_rifle.lua`: `weapontype = "Rifle"`, `range = 260`,
`reloadtime = 0.8`, `damage = { default = 18 }`, `turret = false`
(оружие стреляет по направлению корпуса; движок разворачивает юнит к цели),
`tolerance = 5000`. `Rifle` — мгновенное попадание (hitscan), без снаряда.

### Скрипт

`scripts/infantry.lua`:

- `WalkLoop()` под `SetSignalMask(SIG_WALK)` попеременно поворачивает
  `leg_left`/`leg_right` вокруг `x_axis` на ±28° со скоростью 2.5 рад/с и
  ждёт завершения `WaitForTurn`.
- `StartMoving()` вызывается движком **не в корутине** (в `thread_wrap` этот
  call-in закомментирован), поэтому он только вызывает `Signal(SIG_WALK)` и
  `StartThread(WalkLoop)`.
- `StopMoving()` также не в корутине: он отменяет поток сигналом и запускает
  `Turn(..., 0, ...)` без `WaitForTurn`, чтобы не было yield вне потока.
- `AimFromWeapon1()`/`QueryWeapon1()` возвращают `rifle`; `AimWeapon1`
  возвращает `true` (framework выставит `aimReady = 1`), `FireWeapon1`
  (framework оборачивает в поток) делает отдачу `Move(rifle, z_axis, -2, ...)`
  → `Sleep(80)` → возврат в 0.
- `Killed` возвращает `-1`.

Ограничения движка: S3O хранит только статическую геометрию pieces, без
skin/skeleton/анимационных клипов; поэтому «шаг» — это вращение rigid pieces
ног. Для сложных скелетных анимаций в Recoil используются другие форматы
(например, glTF/Assimp) или Lua ObjectRendering; см.
[capabilities-and-limitations.md](../introduction/capabilities-and-limitations.md),
[s3o-spec.md](../models/s3o-spec.md).

## Ожидаемый результат

- При старте пехотинец появляется у старта и получает `CMD.MOVE` на 110 элмо
  вперёд — ноги начинают попеременно поворачиваться (`StartMoving`), после
  остановки возвращаются в 0 (`StopMoving`).
- Через 4 с гаджет отдаёт `CMD.ATTACK` по мишени; пехотинец разворачивается и
  стреляет (`Rifle`, 18 урона каждые 0.8 с), ствол дёргается при выстреле.
- В логе — `spawned light_infantry`, `attack order`, статусы с `pos`/`hp`.
- `/spawntarget` создаёт новую мишень.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/08-infantry-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля UnitDef/
  WeaponDef/MoveDef сверены с `UnitDef.cpp`, `WeaponDef.cpp`,
  `MoveDefHandler.cpp`, `LuaUnitScript.cpp`, `unit_script.lua`.
- **Модель проверена**: `generate_assets.py` выполнен, иерархия pieces
  подтверждена `s3o_tool.py`.
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактическая анимация шага, отдача и стрельба
  `Rifle` не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/08-infantry-unit.sdz | head -30
```

## Источники и связанные разделы

- [Пехота (KBot)](../units/unit-types-infantry.md)
- [Движение: основы](../units/movement-basics.md)
- [Lua Unit Scripts](../animations/lua-unit-scripts.md), [корутины](../lua/coroutines.md)
- [S3O — спецификация](../models/s3o-spec.md), [возможности и ограничения](../introduction/capabilities-and-limitations.md)
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp), [`rts/Sim/MoveTypes/MoveDefHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp)

<div class="lesson-nav" markdown>

[← 07-animated-unit — анимированный объект](07-animated-unit.md){ .md-button }

[Далее: 09-air-unit — воздушный юнит (гоншип) →](09-air-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
