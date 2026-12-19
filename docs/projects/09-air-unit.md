<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 09-air-unit — воздушный юнит (гоншип)

**Каталог проекта:** [`examples/projects/09-air-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/09-air-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`air_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaRules/Gadgets/air_demo.lua), [`unit_script.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaRules/Gadgets/unit_script.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaRules/main.lua), [`air_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaUI/Widgets/air_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/gamedata/modrules.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/modinfo.lua), [`gunship.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/objects3d/gunship.s3o), [`target_dummy.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/objects3d/target_dummy.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/pack.sh), [`gunship.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/scripts/gunship.lua), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/tools/generate_assets.py), [`sky_gunship.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/units/sky_gunship.lua), [`target_dummy.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/units/target_dummy.lua), [`gunship.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/unittextures/gunship.tga), [`gunship_cannon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/weapons/gunship_cannon.lua), [`no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/09-air-unit/weapons/no_weapon.lua)

## Назначение

Воздушный юнит `sky_gunship` (вертолёт-гоншип) с `canFly = true` и
`hoverAttack = true`. Проект демонстрирует:

- воздушные поля `UnitDef` и выбор типа движения (`CHoverAirMoveType` вместо
  `CStrafeAirMoveType`);
- отсутствие необходимости в `movementClass`/MoveDef для воздушного юнита
  (`RequireMoveDef()` требует `!canFly`);
- модель `gunship.s3o` с вращающимся ротором и наводящейся пушкой
  (`scripts/gunship.lua`);
- спавн в воздухе (`Spring.CreateUnit(..., groundY + cruiseAltitude, ...)`),
  приказ атаки по наземной мишени, логирование `Spring.GetUnitMoveTypeData`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`; желательно две команды (или Gaia) для мишени.
- Python 3 + репозиторий документации (для перегенерации модели).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
09-air-unit/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── units/
│   ├── sky_gunship.lua               # canFly=true, hoverAttack=true
│   └── target_dummy.lua
├── weapons/
│   ├── gunship_cannon.lua            # LaserCannon
│   └── no_weapon.lua
├── scripts/
│   └── gunship.lua                   # Spin ротора + AimWeapon1
├── objects3d/
│   ├── gunship.s3o                   # body -> rotor, gun
│   └── target_dummy.s3o
├── unittextures/
│   └── gunship.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       ├── unit_script.lua
│       └── air_demo.lua              # спавн в воздухе, атака, /spawntarget
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── air_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модель/текстура генерируются `tools/generate_assets.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/gunship.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/gunship.s3o
  ```

  Pieces: `body` (корпус 16×10×34), `rotor` (смещение `(0,12,0)`, две
  перекладины), `gun` (смещение `(0,2,14)`, ствол вдоль `+Z`).

## Запуск и упаковка

```bash
cp -r examples/projects/09-air-unit /path/to/engine/games/09-air-unit.sdd

cd examples/projects/09-air-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Air Unit Project 0.1.0" --map "<имя карты>"
```

## Воздушные поля `UnitDef`

Проверено по `rts/Sim/Units/UnitDef.cpp`, `UnitDef.h`, `MoveTypeFactory.cpp`:

| Поле | Значение в проекте | Смысл |
|---|---|---|
| `canfly` | `true` | `IsAirUnit() = pathType == -1 && canfly`; MoveDef не требуется |
| `hoverattack` | `true` | `IsHoveringAirUnit() = IsAirUnit() && (IsBuilderUnit() || IsTransportUnit() || hoverAttack)` → `CHoverAirMoveType` и `CMobileCAI` (висение, стрельба в движении) |
| `airstrafe` | `true` | боковое смещение/поведение при развороте в `CHoverAirMoveType` |
| `bankingallowed` | `true` | визуальный крен |
| `cruisealtitude` | `110` | `wantedHeight` — желаемая высота над землёй (в `CHoverAirMoveType` добавляется джиттер 0..5) |
| `airhoverfactor` | `-1` | `dlHoverFactor < 0` → `DontLand()` ложно, посадка разрешена |
| `speed`/`maxacc`/`maxdec`/`turnrate` | `120`/`0.35`/`0.35`/`2000` | скорость/ускорение/торможение/скорость поворота |
| `canmove` | `true` | разрешает приказы движения; `RequireMoveDef()` всё равно `false`, т.к. `canFly = true` |

Отличия от самолёта (`CStrafeAirMoveType`): у самолёта `canFly = true` и
`hoverAttack = false` (и он не строитель/не транспорт) — он не может висеть,
летает по инерции, использует `CAirCAI`, часто требует `canLoopbackAttack`,
`turnRadius`, `wingDrag` и т. п. Если бы мы хотели самолёт-истребитель, то
задали бы `hoverattack = false`, `airStrafe = true`, `canloopbackattack =
true` и оружейный `Turret = false`/`onlyForward`.

Про `canSubmerge`: в `UnitDef.cpp` `canSubmerge = GetBool("canSubmerge", false)
&& canfly` — это флаг **авиации** (ныряние под воду), а не подлодок. У
подлодок используется `MoveDef::subMarine` (см. проект 10).

## Скрипт и гаджет

- `scripts/gunship.lua`: в `Create` вызывает
  `Spin(rotor, y_axis, math.rad(720))` (ротор вращается постоянно);
  `AimWeapon1` поворачивает `gun` вокруг `y_axis` на `heading`, ждёт
  `WaitForTurn` и возвращает `true`; `RestoreAfterDelay` через `Sleep(1500)`
  возвращает пушку в 0 (отменяется `Signal(SIG_AIM)` при новом прицеливании).
  `AimFromWeapon1`/`QueryWeapon1` возвращают `gun`.
- `LuaRules/Gadgets/air_demo.lua` спавнит `sky_gunship` в точке
  `groundY + 110` (с `flattenGround = false`), мишень `target_dummy` на земле
  в 284 элмо, отдаёт `CMD.ATTACK { targetID }`. Каждые 5 с логирует
  позицию/здоровье и `Spring.GetUnitMoveTypeData(gunshipID).name` (должно быть
  `"gunship"`). `/spawntarget` создаёт новую мишень.

## Ожидаемый результат

- В логе: `spawned sky_gunship ... pos=(..., ..., ...)`, `spawned target_dummy`,
  `attack order`, статусы вида `moveType=gunship hp=600/600 ...`.
- В мире: гоншип висит/летает на высоте ~110 элмо, вращает ротор, наводит
  пушку и стреляет по мишени; `Cannon`/`LaserCannon` наносит урон.
- `/spawntarget` — новая мишень.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/09-air-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля
  `UnitDef` сверены с `UnitDef.cpp`, `UnitDef.h`, `MoveTypeFactory.cpp`,
  `HoverAirMoveType.cpp` (по документации исходников), API — с
  `inventory/lua-api.json`.
- **Модель проверена**: `generate_assets.py` + `s3o_tool.py` (0 ошибок,
  ожидаемое `no_texture2`).
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактический полёт, висение, наведение и
  стрельба не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/09-air-unit.sdz | head -30
```

## Источники и связанные разделы

- [Самолёты (Strafe Air)](../units/unit-types-aircraft.md)
- [Гоншипы и вертолёты (Hover Air)](../units/unit-types-gunships-helicopters.md)
- [Движение: основы](../units/movement-basics.md)
- [Lua Unit Scripts](../animations/lua-unit-scripts.md)
- [`rts/Sim/Units/UnitDef.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h), [`rts/Sim/MoveTypes/MoveTypeFactory.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp), [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp)

<div class="lesson-nav" markdown>

[← 08-infantry-unit — пехотный юнит (KBot)](08-infantry-unit.md){ .md-button }

[Далее: 10-naval-unit — морской юнит (корабль и подлодка) →](10-naval-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
