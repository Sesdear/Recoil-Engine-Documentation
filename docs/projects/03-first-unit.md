<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 03-first-unit — первый юнит

**Каталог проекта:** [`examples/projects/03-first-unit/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/03-first-unit/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`first_unit_spawn.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/LuaRules/Gadgets/first_unit_spawn.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/LuaRules/main.lua), [`first_unit_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/LuaUI/Widgets/first_unit_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/gamedata/modrules.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/modinfo.lua), [`first_unit.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/objects3d/first_unit.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/tools/generate_assets.py), [`first_unit.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/units/first_unit.lua), [`first_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/unittextures/first_unit.tga), [`no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/weapons/no_weapon.lua)

## Назначение

Знакомит с минимальным `UnitDef` и спавном юнита из synced-гаджета.
Демонстрирует:

- размещение raw `UnitDef` в `units/*.lua` (загружается basecontent
  `gamedata/unitdefs.lua` через `VFS.DirList('units/', '*.lua')`);
- обязательность поля `objectname` и файла модели в `objects3d/` — без них
  basecontent удаляет определение юнита;
- процедурную S3O-модель из одного куба и TGA-текстуру;
- спавн через `Spring.CreateUnit`, чтение `Spring.GetUnitDefID`,
  `Spring.GetUnitHealth`, `Spring.GetUnitRadius`, `Spring.GetUnitHeight`;
- чат-команду `/firstunit`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`.
- Python 3 (только для перегенерации ассетов; готовые `.s3o`/`.tga` уже лежат
  в проекте). Для перегенерации нужен репозиторий документации с
  `tools/s3o/s3o.py`.
- `zip` или `7z` для `pack.sh`.

## Структура

```text
03-first-unit/
├── modinfo.lua                       # имя игры и modtype = 1
├── pack.sh                           # упаковка .sdz/.sd7 (генератор — если моделей нет)
├── gamedata/
│   └── modrules.lua
├── units/
│   └── first_unit.lua                # return { first_unit = { ... } }
├── weapons/
│   └── no_weapon.lua                 # заглушка noweapon для explodeAs/selfDestructAs
├── objects3d/
│   └── first_unit.s3o                # сгенерированная модель (1 piece, куб 16x24x16)
├── unittextures/
│   └── first_unit.tga                # 64x64 TGA (RGB + маска team color в A)
├── tools/
│   └── generate_assets.py            # процедурный генератор S3O/TGA через tools/s3o/s3o.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── first_unit_spawn.lua      # спавн при GameStart + чат-команда /firstunit
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── first_unit_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модель и текстура — собственные, генерируются `tools/generate_assets.py`
  (лицензия проекта — GPL-3.0-or-later; сторонние ассеты не используются).
  Формат S3O соответствует `rts/Rendering/Models/s3o.h` и
  `S3OParser.cpp`; TGA — несжатый 32-битный BGRA с origin сверху-слева.
- Перегенерация (из каталога проекта):

  ```bash
  python3 tools/generate_assets.py
  ```

  Скрипт импортирует `tools/s3o/s3o.py` из корня репозитория документации,
  записывает `objects3d/first_unit.s3o`, `unittextures/first_unit.tga` и
  валидирует модель (`s3o.validate_s3o`).
- Проверка геометрии/модели:

  ```bash
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/first_unit.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/first_unit.s3o
  ```

  Ожидается 1 piece `base`, 24 вершины, 36 индексов, bounds
  `(-8, 0, -8)..(8, 24, 8)`, radius ≈ 16.49, height 24. Предупреждение
  `no_texture2` ожидаемо: вторая текстура не задана, движок подставит
  непрозрачную dummy-текстуру.

## Запуск и упаковка

```bash
cp -r examples/projects/03-first-unit /path/to/engine/games/03-first-unit.sdd

cd examples/projects/03-first-unit
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "First Unit Project 0.1.0" --map "<имя карты>"
```

В игре: юнит `First Unit` появится возле стартовой позиции; `/firstunit`
спавнит ещё один для вашей команды.

## Разбор `UnitDef` и реализации

`units/first_unit.lua` возвращает таблицу `{ first_unit = unitDef }`.
Ключи читаются `LuaParser` без учёта регистра (все ключи вложенных таблиц
приводятся к нижнему регистру), значения `weapontype` — регистрозависимы.
Основные поля (сверено с `rts/Sim/Units/UnitDef.cpp`):

| Поле | Значение | Комментарий |
|---|---|---|
| `name` | `first_unit` | внутреннее имя; ключ таблицы `UnitDefNames` |
| `humanname` | `First Unit` | отображаемое имя |
| `objectname` | `first_unit.s3o` | файл в `objects3d/`; **обязателен** в basecontent `unitdefs.lua` |
| `script` | `none.lua` | `UnitDef::scriptName = "scripts/none.lua"`; без Lua-фреймворка и `.cob` используется `NullUnitScript` |
| `health` | `300` | современное имя; legacy-fallback — `maxDamage` |
| `metalcost` / `energycost` | `40` / `0` | современные имена (`buildCostMetal`/`buildCostEnergy` — fallback) |
| `buildtime` | `5` | должно быть `> 0` |
| `sightdistance` | `320` | радиус обзора (`losRadius`) |
| `footprintx`/`footprintz` | `1`/`1` | footprint здания/юнита (внутри `xsize = footprint * 2`) |
| `canmove` | `false` | `RequireMoveDef()` = `canMove && speed > 0 && !canFly`; MoveDef не нужен |
| `canattack` | `false` | юнит без оружия |
| `collisionvolumetype` | `box` | объём коллизии/выделения |
| `collisionvolumescales` | `18 26 18` | размеры box в элмо |
| `collisionvolumeoffsets` | `0 13 0` | центр box по высоте |
| `explodeas`/`selfdestructas` | `noweapon` | заглушка из `weapons/no_weapon.lua`, чтобы не было ошибки об отсутствии `NOWEAPON` |

Почему нужна модель: `cont/base/springcontent/gamedata/unitdefs.lua` после
загрузки `units/*.lua` проверяет `objectname` и наличие файла
`objects3d/<objectname>` (`.s3o`/`.3do`); без модели def удаляется с ошибкой
в лог. Поэтому «юнит без модели» в стандартной схеме невозможен — в проекте
используется минимальный процедурный куб.

Гаджет `LuaRules/Gadgets/first_unit_spawn.lua`:

- в `Initialize` регистрирует `gadgetHandler:AddChatAction("firstunit", ...)`
  и `Script.AddActionFallback("firstunit ", ...)` (нужен, чтобы движок
  передавал команду `/firstunit` в synced-обработчик);
- в `GameStart` для каждой не-Gaia команды берёт `Spring.GetTeamStartPosition`
  (fallback — центр карты), привязывает к сетке 16 элмо, вычисляет
  `Spring.GetGroundHeight` и вызывает
  `Spring.CreateUnit("first_unit", x, y, z, 0, teamID, false, false)`;
- логирует `unitID`, `defID`, здоровье, радиус и высоту.

HUD `first_unit_hud.lua` показывает время, ресурсы и подсказку.

## Ожидаемый результат

- В логе: `[03-first-unit] gadget initialized; chat action: /firstunit`,
  `spawned first_unit unitID=... health=300/300 radius=... height=24.0`,
  `GameStart: spawned N unit(s)`.
- В мире: неподвижные пилоны `First Unit` цвета команды; выбор юнита
  показывает его имя/здоровье стандартным UI движка (если есть).
- `/firstunit` добавляет ещё один юнит рядом со стартом.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/03-first-unit.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4; код совместим
  с Lua 5.1), поля `UnitDef` — с `rts/Sim/Units/UnitDef.cpp` и
  `inventory/unitdefs.json`, API гаджета — с `inventory/lua-api.json`.
- **Ассеты проверены**: `tools/generate_assets.py` выполнен, модель
  провалидирована `tools/s3o/s3o.py` (`errors=0`, одно ожидаемое
  предупреждение `no_texture2`).
- **Упаковка проверена** (`./pack.sh sdz`, листинг архива); тестовый архив
  удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: фактический спавн и отображение не проверены
  (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
python3 ../../../tools/s3o/s3o_tool.py validate objects3d/first_unit.s3o
./pack.sh sdz
7z l dist/03-first-unit.sdz | head -30
```

## Источники и связанные разделы

- [Unit Types Basics (движок)](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/unit-types-basics.md)
- [Справочник `UnitDefs`](../definitions/unitdefs/reference.md)
- [Что такое юнит](../units/what-is-unit.md), [жизненный цикл](../units/lifecycle.md)
- [S3O — спецификация](../models/s3o-spec.md), [S3O-инструменты](../models/s3o-tools.md)
- [Структура каталогов](../project-structure/directory-layout.md)
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp), [`cont/base/springcontent/gamedata/unitdefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua)

<div class="lesson-nav" markdown>

[← 02-minimal-game — минимальный игровой проект](02-minimal-game.md){ .md-button }

[Далее: 04-first-unit-model — юнит с процедурной S3O-моделью →](04-first-unit-model.md){ .md-button .md-button--primary .lesson-next }

</div>
