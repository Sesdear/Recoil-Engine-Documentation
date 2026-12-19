<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 07-animated-unit — анимированный объект

**Каталог проекта:** [`examples/projects/07-animated-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/07-animated-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`animated_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaRules/Gadgets/animated_demo.lua), [`unit_script.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaRules/Gadgets/unit_script.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaRules/main.lua), [`animated_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaUI/Widgets/animated_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/gamedata/modrules.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/modinfo.lua), [`animated_beacon.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/objects3d/animated_beacon.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/pack.sh), [`animated_beacon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/scripts/animated_beacon.lua), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/tools/generate_assets.py), [`animated_beacon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/units/animated_beacon.lua), [`animated_beacon.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/unittextures/animated_beacon.tga), [`no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/07-animated-unit/weapons/no_weapon.lua)

## Назначение

Учебный пример анимации в Lua Unit Script: статичный маяк
`animated_beacon` с вращающимся ротором (`Spin`/`StopSpin`) и качающейся
стрелой (`Move`, `Turn`, `WaitForMove`, `WaitForTurn`, `StartThread`,
`Sleep`). Показывает:

- как связать pieces модели (`base`, `rotor`, `arm`, `tip`) со скриптом;
- как `Create()` запускает фоновый поток и непрерывное вращение;
- почему `WaitForMove`/`WaitForTurn`/`Sleep` можно вызывать только внутри
  потока (framework создаёт поток для `Create` и для `StartThread`);
- события `Create`, `Activate`, `Deactivate`, `Killed`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`.
- Python 3 + репозиторий документации (для перегенерации модели).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
07-animated-unit/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── units/
│   └── animated_beacon.lua           # статичный юнит, script = "animated_beacon.lua"
├── weapons/
│   └── no_weapon.lua
├── scripts/
│   └── animated_beacon.lua           # Spin + цикл Move/Turn/Wait/Sleep
├── objects3d/
│   └── animated_beacon.s3o           # base -> rotor, arm -> tip
├── unittextures/
│   └── animated_beacon.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       ├── unit_script.lua           # обёртка Lua Unit Script framework
│       └── animated_demo.lua         # спавн + /spawnbeacon
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── animated_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модель `animated_beacon.s3o` и текстура генерируются
  `tools/generate_assets.py` через `tools/s3o/s3o.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/animated_beacon.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/animated_beacon.s3o
  ```

  Pieces: `base` (куб 20×8×20), `rotor` (смещение `(0,8,0)`), `arm` (смещение
  `(0,8,0)`, геометрия вдоль `+X` от pivot), `tip` (смещение `(22,0,0)`
  относительно `arm`). Все части — rigid pieces; S3O не хранит скелет/скиннинг.

## Запуск и упаковка

```bash
cp -r examples/projects/07-animated-unit /path/to/engine/games/07-animated-unit.sdd

cd examples/projects/07-animated-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Animated Unit Project 0.1.0" --map "<имя карты>"
```

## Разбор скрипта

`scripts/animated_beacon.lua` (Lua Unit Script framework):

- В начале файла `piece("base")`, `piece("rotor")`, `piece("arm")`,
  `piece("tip")` получают 1-based индексы частей. Отсутствие piece в модели
  вызывает ошибку `piece not found` при `UnitCreated`.
- `script.Create()` вызывается фреймворком в отдельном потоке (движок сам
  `Create` для Lua-скрипта не вызывает). В нём:
  - `Spin(rotor, y_axis, math.rad(90))` — непрерывное вращение ротора
    (скорость в рад/с);
  - `StartThread(AnimateArm)` — запуск корутины с бесконечным циклом.
- `AnimateArm()`:
  1. `Move(arm, y_axis, 5, 1.0)` + `WaitForMove(arm, y_axis)` — подъём стрелы
     на 5 элмо и ожидание завершения;
  2. `Turn(arm, y_axis, math.rad(45), 1.5)` + `WaitForTurn(arm, y_axis)` —
     поворот на 45° вокруг Y;
  3. `Turn(tip, x_axis, math.rad(35), 2.0)` + `WaitForTurn(tip, x_axis)` —
     наклон наконечника вокруг X;
  4. обратные движения в исходное положение и `Sleep(300)`.
- `Activate()` / `Deactivate()` показывают управление вращением
  (`Spin`/`StopSpin`); для юнита без `activatewhenbuilt`/`onoffable` они
  могут не вызываться движком, поэтому основная анимация запускается из
  `Create`.
- `Killed()` возвращает `-1` — framework сам вызывает
  `Spring.UnitScript.SetDeathScriptFinished(-1)`.

События `AimWeapon`/`FireWeapon` (и `QueryWeapon`/`AimFromWeapon`) показаны в
проекте `06-tank-rotating-turret`; полный список call-in'ов — в
[events-callins.md](../animations/events-callins.md) и
[unit-script-callins.md](../lua-api/call-ins/unit-script-callins.md).

Ограничение Lua 5.1/фреймворка: `WaitForMove`, `WaitForTurn`, `Sleep`
используют `coroutine.yield`. Внутри `Create` и потоков `StartThread` это
корректно; если вызывать их напрямую из synced-гаджета или из call-in'а,
который не обёрнут в поток (`StartMoving`, `StopMoving` и т. п.), движок
выдаст ошибку `attempt to yield` / `not in a thread`.

## Ожидаемый результат

- В логе: загрузка framework и `scripts/animated_beacon.lua`, спавн
  `animated_beacon` для каждой не-Gaia команды.
- В мире: ротор непрерывно вращается; стрела периодически поднимается,
  поворачивается на 45°, наконечник наклоняется и возвращается обратно.
- `/spawnbeacon` добавляет ещё один маяк для команды игрока.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/07-animated-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4; синтаксис
  Lua 5.1-совместимый), имена call-in'ов и API `Spring.UnitScript` сверены с
  `LuaScriptNames.cpp`, `LuaUnitScript.cpp`, `unit_script.lua`,
  `unit_script_header.lua`, `inventory/lua-api.json`.
- **Модель проверена**: сгенерирована и провалидирована (`s3o_tool.py`),
  pieces и смещения проверены.
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактическая анимация и синхронизация потоков
  не проверялись (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/07-animated-unit.sdz | head -30
```

## Источники и связанные разделы

- [Lua Unit Scripts](../animations/lua-unit-scripts.md), [корутины](../lua/coroutines.md)
- [`Spring.UnitScript`](../lua-api/namespaces/spring-unitscript.md)
- [S3O — спецификация](../models/s3o-spec.md) (S3O не поддерживает скелетную анимацию)
- [Возможности и ограничения](../introduction/capabilities-and-limitations.md)
- [`cont/base/springcontent/gamedata/unit_script_header.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua), [`rts/Sim/Units/Scripts/LuaScriptNames.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.cpp)

<div class="lesson-nav" markdown>

[← 06-tank-rotating-turret — танк с вращающейся башней](06-tank-rotating-turret.md){ .md-button }

[Далее: 08-infantry-unit — пехотный юнит (KBot) →](08-infantry-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
