<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 04-first-unit-model — юнит с процедурной S3O-моделью

**Каталог проекта:** [`examples/projects/04-first-unit-model/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/04-first-unit-model/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`model_unit_spawn.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/LuaRules/Gadgets/model_unit_spawn.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/LuaRules/main.lua), [`model_unit_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/LuaUI/Widgets/model_unit_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/gamedata/modrules.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/modinfo.lua), [`model_unit.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/objects3d/model_unit.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/tools/generate_assets.py), [`model_unit.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/units/model_unit.lua), [`model_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/unittextures/model_unit.tga), [`no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/04-first-unit-model/weapons/no_weapon.lua)

## Назначение

Подробный пример юнита с собственной S3O-моделью из двух pieces, TGA-текстурой
и `collisionVolume`. Демонстрирует:

- бинарный формат S3O: заголовок (`radius`, `height`, `midpos`, `texture1`),
  дерево pieces (`base` -> `top` со смещением), вершины с позицией/нормалью/UV,
  индексы треугольников;
- UV-развёртку и семантику текстур S3O: `texture1` RGB = диффузный цвет,
  альфа = маска team color; `texture2` не задана (движок создаёт непрозрачную
  dummy-текстуру);
- проверку геометрии через `tools/s3o/s3o_tool.py`;
- `UnitDef` с `objectname`, `script`, `collisionVolume*` и getter'ами
  `UnitDefs[id].radius` / `.height` (они вычисляются по модели, а не задаются
  ключами `UnitDef`);
- логирование списка pieces через `Spring.GetUnitPieceMap` и размеров через
  `Spring.GetUnitRadius` / `Spring.GetUnitHeight`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/`.
- Python 3 и репозиторий документации (для перегенерации ассетов; готовые
  файлы уже в проекте).
- `zip` или `7z` для `pack.sh`.

## Структура

```text
04-first-unit-model/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── units/
│   └── model_unit.lua                # UnitDef с objectname/script/collisionVolume
├── weapons/
│   └── no_weapon.lua                 # noweapon-заглушка
├── objects3d/
│   └── model_unit.s3o                # 2 pieces: base + top
├── unittextures/
│   └── model_unit.tga                # 64x64, RGB + alpha-маска team color
├── tools/
│   └── generate_assets.py            # генерация и валидация S3O/TGA
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── model_unit_spawn.lua      # спавн + лог pieces/radius/height
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── model_unit_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модель/текстура — собственные, генерируются скриптом
  `tools/generate_assets.py` (сторонние ассеты не используются).
- Генератор использует библиотеку `tools/s3o/s3o.py` из корня репозитория
  документации (writer/reader/validator формата Recoil 2026.11.11):

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py info objects3d/model_unit.s3o
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/model_unit.s3o
  ```

  Ожидаемая структура: pieces `base` (24 вершины, 36 индексов, offset 0) и
  `top` (48 вершин, 72 индекса, offset `(0, 10, 0)`), bounds
  `(-13, 0, -17)..(13, 26, 17)`, radius ≈ 25.04, height 26.0.
- Описание формата и ограничений S3O: [s3o-spec.md](../models/s3o-spec.md),
  [s3o-tools.md](../models/s3o-tools.md).

## Запуск и упаковка

```bash
cp -r examples/projects/04-first-unit-model /path/to/engine/games/04-first-unit-model.sdd

cd examples/projects/04-first-unit-model
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "First Unit Model Project 0.1.0" --map "<имя карты>"
```

Чат-команда `/modelunit` спавнит дополнительный `model_unit` возле старта.

## Как устроена модель

`tools/generate_assets.py` строит `S3OModel` через `tools/s3o/s3o.py`:

- `base` — коробка 26×10×34 элмо с центром на высоте 5 (низ на `y = 0`,
  origin модели на земле);
- `top` — дочерняя часть с локальными вершинами 14×14×18 (центр `y = 7`),
  смещение относительно родителя `(0, 10, 0)`, плюс маленькая антенна;
- в заголовке `radius = calc_draw_radius()`, `height = calc_draw_height()`,
  `midpos` — центр bounds; текстура `model_unit.tga` ищется движком в VFS или
  в `unittextures/` (`S3OTextureHandler.cpp`);
- нормали граней направлены наружу, индексы задают по два треугольника на
  грань (primitiveType 0 — triangles); UV каждой грани — весь диапазон
  `[0..1]`, поэтому на текстуре виден шахматный рисунок и полоса team color.

Альфа-канал `texture1` в Recoil — это **маска team color**, а не прозрачность:
шейдер смешивает `texColor1.rgb` с цветом команды по `texColor1.a`. Поэтому в
TGA альфа равна 255 только на полосе-акценте, а на остальной поверхности 0.
Вторая текстура (`texture2`) отвечает за self-illumination/reflectivity/opacity;
при её отсутствии движок подставляет чёрный dummy с альфой 1 (непрозрачный),
поэтому валидатор выдаёт информационное предупреждение `no_texture2`.

## Разбор `UnitDef`

`units/model_unit.lua`:

| Поле | Значение | Примечание |
|---|---|---|
| `objectname` | `model_unit.s3o` | путь относительно `objects3d/` |
| `script` | `none.lua` | без Lua Unit Script framework используется `NullUnitScript` |
| `health` | `420` | максимум здоровья; legacy-fallback — `maxDamage` |
| `collisionvolumetype` | `box` | тип объёма (`SolidObjectDef::ParseCollisionVolume`) |
| `collisionvolumescales` | `30 26 36` | размеры box в элмо |
| `collisionvolumeoffsets` | `0 13 0` | смещение центра box |
| `footprintx`/`footprintz` | `2`/`2` | footprint; `xsize = 4` |
| `explodeas`/`selfdestructas` | `noweapon` | заглушка оружия |

Важно: ключей `radius`/`height` в raw `UnitDef` **нет** — `UnitDefs[id].radius`
и `UnitDefs[id].height` в Lua являются getter'ами (`ModelRadius` /
`ModelHeight` в `LuaUnitDefs.cpp`), читающими загруженную модель. Размеры
модели задаются заголовком S3O (`radius`, `height`, `midpos`); если они
`<= 0.01`, `CS3OParser` вычисляет их по bounds. Также можно использовать
вложенную таблицу `collisionVolume = { type = "box", scales = ..., offsets = ... }`
(см. `SolidObjectDef.cpp`), но в проекте показан эквивалентный плоский вариант
`collisionVolumeType`/`Scales`/`Offsets`.

Гаджет `model_unit_spawn.lua` в `GameStart` спавнит юнит для каждой не-Gaia
команды и печатает в лог `Spring.GetUnitPieceMap(unitID)` (имена `base`, `top`
и их индексы), `Spring.GetUnitRadius`, `Spring.GetUnitHeight`.

## Ожидаемый результат

- В логе:
  `spawned model_unit unitID=... radius=25.04 height=26.00 pieces=[base=0, top=1]`.
- В мире: зелёно-серая двухъярусная модель с цветной полосой команды; при
  наведении/выделении используется `collisionVolume` 30×26×36.
- `/modelunit` добавляет ещё один юнит.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/04-first-unit-model.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Статически проверено**: синтаксис Lua (`luac -p`), поля `UnitDef` сверены с
  `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Objects/SolidObjectDef.cpp`,
  `rts/Sim/Units/UnitDef.h`, `rts/Lua/LuaUnitDefs.cpp`.
- **Модель проверена**: `python3 tools/generate_assets.py` выполнен; модель
  прочитана и провалидирована `tools/s3o/s3o.py` (`errors=0`, ожидаемое
  предупреждение `no_texture2`), UV/нормали/иерархия проверены в скрипте.
- **Упаковка проверена** (`./pack.sh sdz`, листинг корня архива); архив
  удалён после проверки.
- **Полный матч с реальной картой и рендерингом не проверялся**: визуальный рендер, ориентация UV и поведение
  collision volume в матче не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
python3 ../../../tools/s3o/s3o_tool.py validate objects3d/model_unit.s3o
./pack.sh sdz
7z l dist/04-first-unit-model.sdz | head -30
```

## Источники и связанные разделы

- [S3O — спецификация](../models/s3o-spec.md), [S3O-инструменты](../models/s3o-tools.md)
- [Справочник `UnitDefs`](../definitions/unitdefs/reference.md)
- [Юнит: что это и из чего состоит](../units/what-is-unit.md)
- [Коллизии и объёмы](../collision/volumes.md)
- [`rts/Rendering/Models/s3o.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/s3o.h), [`rts/Rendering/Models/S3OParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp), [`rts/Rendering/Textures/S3OTextureHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp)

<div class="lesson-nav" markdown>

[← 03-first-unit — первый юнит](03-first-unit.md){ .md-button }

[Далее: 05-first-weapon-unit — первый юнит с оружием →](05-first-weapon-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
