<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 11-factory — производственный завод

**Каталог проекта:** [`examples/projects/11-factory/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/11-factory/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`factory_gameplay.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/LuaRules/Gadgets/factory_gameplay.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/LuaRules/main.lua), [`factory_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/LuaUI/Widgets/factory_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/gamedata/movedefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/modinfo.lua), [`builder.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/objects3d/builder.s3o), [`factory.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/objects3d/factory.s3o), [`tank_product.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/objects3d/tank_product.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/tools/generate_assets.py), [`factory.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/units/factory.lua), [`factory_builder.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/units/factory_builder.lua), [`factory_tank.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/units/factory_tank.lua), [`factory.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/unittextures/factory.tga), [`no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/11-factory/weapons/no_weapon.lua)

## Назначение

Учебный пример фабрики и мобильного строителя:

- `factory` — здание 4×4 с `builder = true`, `workertime = 50`,
  `builddistance = 180`, `yardmap = "oocc oocc oocc oocc"`,
  `buildoptions = { "factory_tank" }`; движок автоматически делает его
  фабрикой (`IsFactoryUnit()`);
- `factory_builder` — мобильный строитель, который может построить фабрику
  (`buildoptions = { "factory" }`);
- `factory_tank` — продукт фабрики (мобильный танк без оружия);
- гаджет выдаёт ресурсы, спавнит строителя и фабрику, ставит первый
  `factory_tank` в очередь штатной командой фабрики (отрицательный ID
  `-unitDefID`) и логирует очередь/ресурсы; чат-команда `/queue_tank`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/` (нужно ровное место под фабрику 4×4; `Spring.CreateUnit`
  вызывается с `flattenGround = true`).
- Python 3 + репозиторий документации (для перегенерации моделей).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
11-factory/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   ├── modrules.lua
│   └── movedefs.lua                  # factory_bot (KBot), factory_tank_move (Tank)
├── units/
│   ├── factory.lua                   # 4x4, builder + yardmap => isFactory
│   ├── factory_builder.lua           # мобильный строитель
│   └── factory_tank.lua              # продукт фабрики
├── weapons/
│   └── no_weapon.lua
├── objects3d/
│   ├── factory.s3o
│   ├── builder.s3o
│   └── tank_product.s3o
├── unittextures/
│   └── factory.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── factory_gameplay.lua      # ресурсы, спавн, очередь, /queue_tank
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── factory_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели/текстура генерируются `tools/generate_assets.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/factory.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/builder.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/tank_product.s3o
  ```

- Документация: [здания и фабрики](../units/unit-types-buildings-factories.md),
  [строители и фабрики](../units/builders-and-factories.md),
  [команды](../units/commands.md), [экономика](../economy/index.md).

## Запуск и упаковка

```bash
cp -r examples/projects/11-factory /path/to/engine/games/11-factory.sdd

cd examples/projects/11-factory
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Factory Project 0.1.0" --map "<имя карты>"
```

## Как работает фабрика

### `UnitDef` фабрики

В `units/factory.lua`:

- `canmove` отсутствует/`false`, `speed` не задан → `IsImmobileUnit()`;
- `footprintx = footprintz = 4` → `xsize = zsize = 8` клеток движка
  (`SPRING_FOOTPRINT_SCALE = 2`); низкое разрешение yardmap имеет размер
  `(xsize/2) × (zsize/2) = 4 × 4 = 16` символов (`CreateYardMap`);
- `yardmap = "oocc oocc oocc oocc"` — `o` = заблокировано, `c` = двор
  (buildable + pathable, `YARDMAP_YARD`); пробелы игнорируются;
- `builder = true`, `workertime = 50`, `builddistance = 180` →
  `IsBuilderUnit()`; вместе с `IsBuildingUnit()` это даёт
  `canBeFactory = true`, и `isfactory` устанавливается в `true`
  (`UnitDef.cpp`; в проекте также задано явно);
- `buildoptions = { "factory_tank" }` — `CFactoryCAI` создаёт для каждого
  элемента команду с ID `-unitDefID` (отрицательный ID).

### Очередь и производство

- `factory_builder` (`builder = true`, `workertime = 25`,
  `builddistance = 160`, `buildoptions = { "factory" }`) может построить
  фабрику штатным `CBuilderAI`: приказ `CMD` постройки выдаётся из UI или
  через `Spring.GiveOrderToUnit(builderID, -factoryDefID, {x, y, z}, 0)`.
- Фабрика строит `factory_tank` через `CFactoryCAI`/`CFactory`:
  - гаджет вызывает
    `Spring.GiveOrderToUnit(factoryID, -UnitDefNames["factory_tank"].id, {}, 0)`;
  - команда попадает в очередь фабрики (`Spring.GetFactoryCommands`);
  - `CFactory` тратит `metalCost`/`energyCost` и накапливает
    `buildProgress` с мощностью `unitDef->buildSpeed` (из `workertime`,
    делится на `GAME_SPEED`), затем выпускает готовый юнит через
    `FinishBuild`/`UnitFromFactory` (поиск свободного места и выезд);
  - отмена/повтор идут через `CMD.STOP` и очередь `CFactoryCAI`.
- Гаджет авто-ставит один танк в очередь на 90-м кадре (3 с) и логирует
  `queueLen`, число танков и ресурсы команды; `/queue_tank` добавляет ещё
  один заказ для фабрики игрока.

### Модели

- `factory.s3o` — корпус 96×24×112 + надстройка + ворота; bounds
  `(-48,0,-56)..(48,36,60)`, что соответствует footprint 4×4 (64×64 элмо с
  запасом по модели).
- `builder.s3o` и `tank_product.s3o` — простые модели для строителя и
  продукта.

## Ожидаемый результат

- В логе: `team N: builder=... factory=... resources=2000/2000`,
  через 3 с `queue factory_tank: ... ok=true queueLen=1 ...`, далее
  статусы `factoryQueue=0 tanks=1 ...` (танк построен и выехал).
- В мире: у старта стоят строитель и фабрика; фабрика строит нанокадр и
  выпускает танк, который выезжает из двора.
- `/queue_tank` заказывает дополнительный танк; строитель может построить
  ещё одну фабрику (если хватает ресурсов и места).

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/11-factory.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля
  UnitDef/MoveDef сверены с `UnitDef.cpp`, `UnitDef.h`,
  `MoveDefHandler.cpp`, `Factory.cpp`/`FactoryCAI.cpp` (по исходникам),
  API — с `inventory/lua-api.json`.
- **Модели проверены**: `generate_assets.py` + `s3o_tool.py` (0 ошибок,
  ожидаемое предупреждение `no_texture2`).
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактическое размещение фабрики 4×4, очередь
  `CFactoryCAI`, расход ресурсов и выезд танка не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/11-factory.sdz | head -30
```

## Источники и связанные разделы

- [Здания и фабрики](../units/unit-types-buildings-factories.md)
- [Строители и фабрики](../units/builders-and-factories.md)
- [Команды](../units/commands.md)
- [Экономика](../economy/index.md), [очереди фабрик (production)](../economy/production.md)
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp), [`rts/Sim/Units/CommandAI/FactoryCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp)

<div class="lesson-nav" markdown>

[← 10-naval-unit — морской юнит (корабль и подлодка)](10-naval-unit.md){ .md-button }

[Далее: 12-resource-extractor — ресурсодобывающие объекты и генераторы →](12-resource-extractor.md){ .md-button .md-button--primary .lesson-next }

</div>
