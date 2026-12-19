<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 06-tank-rotating-turret — танк с вращающейся башней

**Каталог проекта:** [`examples/projects/06-tank-rotating-turret/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/06-tank-rotating-turret/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`tank_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaRules/Gadgets/tank_demo.lua), [`unit_script.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaRules/Gadgets/unit_script.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaRules/main.lua), [`tank_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaUI/Widgets/tank_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/gamedata/movedefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/modinfo.lua), [`tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/objects3d/tank.s3o), [`target_dummy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/objects3d/target_dummy.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/pack.sh), [`tank.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/scripts/tank.lua), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/tools/generate_assets.py), [`tank.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/units/tank.lua), [`target_dummy.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/units/target_dummy.lua), [`tank.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/unittextures/tank.tga), [`no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/weapons/no_weapon.lua), [`tank_cannon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/06-tank-rotating-turret/weapons/tank_cannon.lua)

## Назначение

Первый проект с **Lua Unit Script (LUS)** и иерархией pieces модели:

- модель `tank.s3o`: `base` (корпус/гусеницы) -> `turret` (pivot `(0,10,-2)`)
  -> `barrel` (pivot `(0,4,6)` относительно башни);
- `scripts/tank.lua` реализует `AimFromWeapon1`, `QueryWeapon1`,
  `AimWeapon1`, `FireWeapon1`, `Killed`;
- гаджет-обёртка `LuaRules/Gadgets/unit_script.lua` загружает штатный
  framework `LuaGadgets/Gadgets/unit_script.lua` из basecontent и сканирует
  `scripts/*.lua`;
- `UnitDef` танка содержит `script = "tank.lua"`, `weapon` `tank_cannon`
  (`Cannon`), MoveDef `tank_small` (`speedModClass = 0`, Tank);
- гаджет `tank_demo.lua` спавнит танк и мишень, отдаёт `CMD.ATTACK`,
  логирует здоровье и `aimGood`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`; желательно минимум две команды (иначе мишень не на кого
  повесить — см. предупреждение в гаджете).
- Python 3 + репозиторий документации (для перегенерации модели).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
06-tank-rotating-turret/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   ├── modrules.lua
│   └── movedefs.lua                  # tank_small: speedModClass = 0
├── units/
│   ├── tank.lua                      # script = "tank.lua", weapons = tank_cannon
│   └── target_dummy.lua
├── weapons/
│   ├── tank_cannon.lua               # WeaponDef Cannon, turret = true
│   └── no_weapon.lua
├── scripts/
│   └── tank.lua                      # Lua Unit Script (Turn/WaitForTurn)
├── objects3d/
│   ├── tank.s3o                      # base -> turret -> barrel
│   └── target_dummy.s3o
├── unittextures/
│   └── tank.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       ├── unit_script.lua           # обёртка: VFS.Include framework из basecontent
│       └── tank_demo.lua             # спавн, атака, /spawntarget, лог
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── tank_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели/текстура генерируются `tools/generate_assets.py` (использует
  `tools/s3o/s3o.py` из репозитория документации). В модели 3 pieces с
  локальными смещениями; имена pieces совпадают с `piece("...")` в скрипте.

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/tank.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/tank.s3o
  ```

- Готовый пример Lua Unit Script из RecoilExampleMod: `Scripts/Duronscript.lua`
  (используется как ориентир по `Turn(turret, y_axis, heading)` и
  `Turn(barrel, x_axis, -pitch)`).
- Документация: [Lua Unit Scripts](../animations/lua-unit-scripts.md),
  [`Spring.UnitScript`](../lua-api/namespaces/spring-unitscript.md),
  [Call-in'ы unit script](../lua-api/call-ins/unit-script-callins.md).

## Запуск и упаковка

```bash
cp -r examples/projects/06-tank-rotating-turret /path/to/engine/games/06-tank-rotating-turret.sdd

cd examples/projects/06-tank-rotating-turret
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Tank Turret Project 0.1.0" --map "<имя карты>"
```

## Как подключается Lua Unit Script

1. В `units/tank.lua` задано `script = "tank.lua"`. `UnitDef.cpp` формирует
   `scriptName = "scripts/" + script` → `"scripts/tank.lua"`.
2. `CUnitScriptFactory::CreateScript` загружает COB только для расширения
   `.cob`; для `.lua` он возвращает `NullUnitScript`, а Lua-скрипт
   подключается фреймворком.
3. Гаджет `LuaRules/Gadgets/unit_script.lua`:

   ```lua
   UNITSCRIPT_DIR = "scripts/"
   return VFS.Include("LuaGadgets/Gadgets/unit_script.lua", gadget, VFS.BASE)
   ```

   Штатный фреймворк basecontent (`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`)
   в `Initialize` сканирует `UNITSCRIPT_DIR` и ищет для каждого `UnitDef` файл
   по `scriptName` (точное имя, basename, замена `.cob` → `.lua`). На
   `UnitCreated` он создаёт окружение с `piece()`, `script = {}`, алиасами
   `Turn`/`Spin`/`WaitForTurn`/`Sleep`/`StartThread`/`Signal` и вызывает
   `Spring.UnitScript.CreateScript(unitID, callins)`, затем запускает
   `script.Create()` в потоке.
4. `Wrap_AimWeapon` фреймворка запускает `AimWeapon` в корутине и после
   возврата `true`/`false` вызывает
   `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1/0)`.
   `thread_wrap` оборачивает `FireWeapon` в поток; `Killed` оборачивается с
   обязательным `SetDeathScriptFinished`.

## Разбор скрипта и модели

`scripts/tank.lua`:

- `piece("base")`, `piece("turret")`, `piece("barrel")` — 1-based индексы
  частей из `Spring.GetUnitPieceMap`.
- `AimFromWeapon1()` возвращает `turret` (откуда считается направление
  оружия), `QueryWeapon1()` — `barrel` (точка вылета/флара).
- `AimWeapon1(heading, pitch)`:
  `Signal(SIG_AIM)` отменяет предыдущий поток возврата; `SetSignalMask`
  помечает текущий; `Turn(turret, y_axis, heading, AIM_SPEED)` и
  `Turn(barrel, x_axis, -pitch, AIM_SPEED)`; `WaitForTurn` приостанавливает
  поток до завершения анимации (это безопасно, т.к. `Wrap_AimWeapon` уже в
  корутине). Затем `StartThread(RestoreAfterDelay)` и `return true`.
- `RestoreAfterDelay` через `Sleep(1500)` возвращает башню/ствол в 0; при
  новом прицеливании отменяется сигналом.
- `FireWeapon1()` — пустой обработчик события (можно добавить `EmitSfx`).
- `Killed()` возвращает `-1` (без обломка).

Модель `tank.s3o`: `turret` — дочерняя часть `base` со смещением
`(0, 10, -2)`; её вершины заданы относительно pivot башни, поэтому
`Turn(turret, y_axis, ...)` вращает башню вокруг локальной оси Y в точке
крепления. `barrel` — дочерняя часть `turret` со смещением `(0, 4, 6)`,
вершины вытянуты вдоль `+Z` (ствол смотрит вперёд), поэтому
`Turn(barrel, x_axis, -pitch, ...)` поднимает/опускает ствол.

`units/tank.lua` задаёт `movementclass = "tank_small"` (MoveDef в
`gamedata/movedefs.lua`: `speedmodclass = 0`, `footprintx/z = 2`,
`maxslope = 25`, `maxwaterdepth = 8`). `canMove = true`, `speed = 85`,
`turnRate = 900`. Ключи `weapons` — `{ name = "tank_cannon",
maxangledif = 360, maindir = {0,0,1} }`.

## Ожидаемый результат

- В логе: загрузка `Lua unit script framework`, `Loading unit script:
  scripts/tank.lua`, `spawned tank ...`, `attack order: tank=... -> target=...`.
- Танк поворачивает корпус к цели (MoveType ground), башня/ствол плавно
  наводятся (`AimWeapon1`), при выстреле `Cannon` наносит урон мишени.
- `status: tankHP=... aimGood=... targetHP=...` каждые 5 с.
- `/spawntarget` создаёт новую мишень и приказывает атаковать.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/06-tank-rotating-turret.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4; синтаксис
  Lua 5.1-совместимый), API/поля сверены с `UnitDef.cpp`, `WeaponDef.cpp`,
  `MoveDefHandler.cpp`, `LuaUnitScript.cpp`, `unit_script.lua`,
  `inventory/*.json`.
- **Модель проверена**: `generate_assets.py` выполнен, иерархия pieces
  (`base -> turret -> barrel`, смещения `(0,10,-2)` и `(0,4,6)`)
  подтверждена `s3o_tool.py`.
- **Упаковка проверена** (`./pack.sh sdz`, листинг архива); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактический поворот башни, наведение
  `Cannon` и стрельба не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
python3 ../../../tools/s3o/s3o_tool.py info objects3d/tank.s3o
./pack.sh sdz
7z l dist/06-tank-rotating-turret.sdz | head -30
```

## Источники и связанные разделы

- [Lua Unit Scripts](../animations/lua-unit-scripts.md), [анимации и unit scripts](../animations/index.md)
- [`Spring.UnitScript`](../lua-api/namespaces/spring-unitscript.md), [call-in'ы unit script](../lua-api/call-ins/unit-script-callins.md)
- [Танки](../units/unit-types-tanks.md), [движение](../units/movement-basics.md)
- [MoveDefs](../definitions/movedefs/reference.md), [UnitDefs](../definitions/unitdefs/reference.md)
- [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua), [`rts/Sim/Units/Scripts/LuaUnitScript.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp)

<div class="lesson-nav" markdown>

[← 05-first-weapon-unit — первый юнит с оружием](05-first-weapon-unit.md){ .md-button }

[Далее: 07-animated-unit — анимированный объект →](07-animated-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
