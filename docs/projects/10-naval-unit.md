<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 10-naval-unit — морской юнит (корабль и подлодка)

**Каталог проекта:** [`examples/projects/10-naval-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/10-naval-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`naval_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/LuaRules/Gadgets/naval_demo.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/LuaRules/main.lua), [`naval_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/LuaUI/Widgets/naval_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/gamedata/movedefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/modinfo.lua), [`boat.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/objects3d/boat.s3o), [`sub.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/objects3d/sub.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/tools/generate_assets.py), [`minisub.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/units/minisub.lua), [`patrol_boat.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/units/patrol_boat.lua), [`naval.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/unittextures/naval.tga), [`boat_cannon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/weapons/boat_cannon.lua), [`no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/weapons/no_weapon.lua), [`torpedo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/10-naval-unit/weapons/torpedo.lua)

## Назначение

Демонстрирует водные юниты и `MoveDef` класса `Ship`:

- `patrol_boat` — надводный корабль (`movementclass = "ship_small"`,
  `speedmodclass = 3`, `minwaterdepth = 0`, `waterline = 0`), оружие
  `boat_cannon` (`Cannon`);
- `minisub` — подлодка (`movementclass = "sub_small"`, `speedmodclass = 3`,
  `submarine = true`, `minwaterdepth = 8`, `waterline = 14`), оружие
  `torpedo` (`TorpedoLauncher`, `waterweapon = true`, `submissile = false`,
  `firesubmersed = true`);
- гаджет ищет на карте воду достаточной глубины (через
  `Spring.GetGroundHeight`), спавнит юнитов и предупреждает, если воды нет;
- HUD и лог показывают требование карты с водой.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- **Карта с водой**: глубина не менее 8 элмо (для `minisub`); на сухой карте
  гаджет не заспавнит юнитов и напишет предупреждение в лог.
- Python 3 + репозиторий документации (для перегенерации моделей).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
10-naval-unit/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   ├── modrules.lua
│   └── movedefs.lua                  # ship_small (Ship), sub_small (Ship + subMarine)
├── units/
│   ├── patrol_boat.lua
│   └── minisub.lua
├── weapons/
│   ├── boat_cannon.lua               # Cannon
│   ├── torpedo.lua                   # TorpedoLauncher
│   └── no_weapon.lua
├── objects3d/
│   ├── boat.s3o
│   └── sub.s3o
├── unittextures/
│   └── naval.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── naval_demo.lua            # поиск воды, спавн, лог MoveType
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── naval_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели/текстура генерируются `tools/generate_assets.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/boat.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/sub.s3o
  ```

- `gamedata/movedefs.lua` — массив таблиц; `gamedata/defs.lua` вызывает
  `LoadDefs('moveDefs')`, `MoveDefHandler` читает ключи без учёта регистра.

## Запуск и упаковка

```bash
cp -r examples/projects/10-naval-unit /path/to/engine/games/10-naval-unit.sdd

cd examples/projects/10-naval-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Naval Unit Project 0.1.0" --map "<карта с водой>"
```

## Разбор MoveDef и ограничений

`MoveDefHandler.cpp` для `speedModClass = Ship (3)`:

- `depth = minWaterDepth`;
- `isSubmarine = moveDefTable.GetBool("subMarine", false)`;
- `FloatOnWater()` истинно для `Hover` и `Ship`;
- `followGround = false` (в отличие от Tank/KBot);
- `waterline` читается как `int`; для Ship по умолчанию `1`, для подлодки —
  `xsize * SQUARE_SIZE` (если не задано).

`ShipSpeedMod` (`MoveMath/ShipMoveMath.cpp`) возвращает 0 (клетка
непроходима), если `-height < moveDef.depth`; направленный вариант также
блокирует `height >= 0` (сушу) и мелководье при движении вверх по склону.
Таким образом:

- `ship_small`: `minwaterdepth = 0` — проходима любая вода (глубина > 0);
  `waterline = 0` — корабль на уровне воды;
- `sub_small`: `minwaterdepth = 8` — нужна глубина не менее 8 элмо;
  `waterline = 14` — подлодка погружена; `submarine = true` включает
  `isSubmarine` (подводные коллизии, поведение `CMoveMath`).

Важно: `canSubmerge` в `UnitDef` — **не** про подлодки: `UnitDef.cpp` читает
его как `GetBool("canSubmerge", false) && canfly`, то есть это флаг авиации.
Для подлодки используется только `MoveDef.subMarine`.

Оружие:

- `torpedo`: `weapontype = "TorpedoLauncher"`; для такого типа движок
  принудительно выставляет `waterweapon = true`; `firesubmersed = true`
  позволяет стрелять из-под воды; `submissile = false` — торпеда работает
  только под водой. `tracks = true` требует `turnrate > 0` (задано `5000`).
- `boat_cannon`: обычная `Cannon` с `turret = true`, `range = 420`,
  `weaponvelocity = 400`, `damage = { default = 80 }`.

Гаджет `naval_demo.lua`:

- ищет воду сначала рядом со стартовой позицией (смещения до 256 элмо),
  затем сканирует карту с шагом 256 элмо; условие `GetGroundHeight(x,z) <= -8`;
- если вода не найдена: `WARNING: на карте не найдена вода глубиной >= 8 ...`
  и спавн пропускается;
- иначе спавнит `patrol_boat` и `minisub` на двух водных точках и раз в 10 с
  логирует позицию/тип движения.

## Ожидаемый результат

- На карте с водой в логе: `found water: p1=(...) p2=(...)`,
  `spawned patrol_boat ... depth=...`, `spawned minisub ... depth=...`,
  периодический `status: boat pos=(...) moveType=ground` (корабль —
  `CGroundMoveType` с водным MoveMath).
- На карте без воды: одно предупреждение и отсутствие юнитов.
- В HUD — подсказка о необходимости воды и ресурсы команды.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/10-naval-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля
  UnitDef/WeaponDef/MoveDef сверены с `UnitDef.cpp`, `MoveDefHandler.cpp`,
  `ShipMoveMath.cpp`, `TorpedoLauncher.cpp` (по исходникам и документации
  репозитория), `WeaponDef.cpp`.
- **Модели проверены**: `generate_assets.py` + `s3o_tool.py`.
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: плавание, глубины, торпеды и коллизии
  подлодки не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/10-naval-unit.sdz | head -30
```

## Источники и связанные разделы

- [Морские юниты (корабль)](../units/unit-types-naval.md)
- [Подводные лодки](../units/unit-types-submarines.md)
- [MoveDef reference](../definitions/movedefs/reference.md)
- [Движение: основы](../units/movement-basics.md)
- [`rts/Sim/MoveTypes/MoveDefHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp), [`rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp)

<div class="lesson-nav" markdown>

[← 09-air-unit — воздушный юнит (гоншип)](09-air-unit.md){ .md-button }

[Далее: 11-factory — производственный завод →](11-factory.md){ .md-button .md-button--primary .lesson-next }

</div>
