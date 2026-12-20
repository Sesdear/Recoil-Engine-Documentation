<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 12-resource-extractor — ресурсодобывающие объекты и генераторы

**Каталог проекта:** [`examples/projects/12-resource-extractor/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/12-resource-extractor/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`economy_demo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/LuaRules/Gadgets/economy_demo.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/LuaRules/main.lua), [`economy_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/LuaUI/Widgets/economy_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/gamedata/modrules.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/modinfo.lua), [`mex.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/objects3d/mex.s3o), [`solar.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/objects3d/solar.s3o), [`tidal.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/objects3d/tidal.s3o), [`wind_turbine.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/objects3d/wind_turbine.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/tools/generate_assets.py), [`mex.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/units/mex.lua), [`solar.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/units/solar.lua), [`tidal.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/units/tidal.lua), [`wind_turbine.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/units/wind_turbine.lua), [`economy.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/unittextures/economy.tga), [`no_weapon.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/12-resource-extractor/weapons/no_weapon.lua)

## Назначение

Демонстрирует нативную экономику Recoil на уровне `UnitDef`:

- `mex` — металлоэкстрактор: `extractsMetal = 0.001`, `activateWhenBuilt =
  true`, `energyUse = 3`, здание 2×2 с `yardMap = "oo oo"`;
- `solar` — солнечная панель: `energyMake = 12`, `energyStorage = 100`;
- `tidal` — приливный генератор: `tidalGenerator = 1` (зависит от
  `Game.tidal` карты);
- `wind_turbine` — ветровой генератор: `windGenerator = 10`,
  `energyStorage = 25` (зависит от ветра карты);
- гаджет находит клетку металл-карты с максимумом металла
  (`Spring.GetMetalMapSize`, `Spring.GetMetalAmount`,
  `Game.metalMapSquareSize`), спавнит здания и логирует
  `Spring.GetTeamResources`, `Spring.GetUnitMetalExtraction`;
- HUD показывает `metal`/`energy`: запас, вместимость, `income`, `expense`,
  `pull`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/` (желательно с металл-картой и ненулевыми `tidalStrength` /
  ветром; на карте без металла `mex` будет давать 0).
- Python 3 + репозиторий документации (для перегенерации моделей).
- `zip`/`7z` для `pack.sh`.

## Структура

```text
12-resource-extractor/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── units/
│   ├── mex.lua                       # extractsMetal, energyUse, activateWhenBuilt
│   ├── solar.lua                     # energyMake, energyStorage
│   ├── tidal.lua                     # tidalGenerator
│   └── wind_turbine.lua              # windGenerator
├── weapons/
│   └── no_weapon.lua
├── objects3d/
│   ├── mex.s3o
│   ├── solar.s3o
│   ├── tidal.s3o
│   └── wind_turbine.s3o
├── unittextures/
│   └── economy.tga
├── tools/
│   └── generate_assets.py
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── economy_demo.lua          # поиск металла, спавн, лог экономики
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── economy_hud.lua
└── README.md
```

## Необходимые исходники и ресурсы

- Модели/текстура генерируются `tools/generate_assets.py`:

  ```bash
  python3 tools/generate_assets.py
  python3 ../../../tools/s3o/s3o_tool.py validate objects3d/mex.s3o
  ```

- Документация: [ресурсодобывающие здания](../units/unit-types-resource-extractors.md),
  [экономика](../economy/index.md), [ресурсы metal/energy](../economy/resources-metal-energy.md), [карты: mapinfo](../maps/mapinfo.md).

## Запуск и упаковка

```bash
cp -r examples/projects/12-resource-extractor /path/to/engine/games/12-resource-extractor.sdd

cd examples/projects/12-resource-extractor
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Resource Project 0.1.0" --map "<имя карты>"
```

## Как работает экономика

Проверено по `rts/Sim/Units/UnitDef.cpp` и `Unit.cpp` (`CUnit::SlowUpdate`):

| Поле `UnitDef` | Где используется | Формула/поведение |
|---|---|---|
| `energyMake` | `resourceMake.energy` | начисляется **безусловно** каждый slow-update: `resourceMake * 0.5` (slow-update = 15 кадров = 0.5 с при 30 FPS), т. е. фактически `energyMake` энергии/с |
| `metalMake` | `resourceMake.metal` | аналогично для металла |
| `makesMetal` | `makesResources.metal` | условная выработка: только если `activated` и оплачен `upkeep` (в проекте не используется) |
| `extractsMetal` | `CExtractorBuilding` | глубина добычи; `extractRange = mapInfo.extractorRadius * (extractsMetal > 0)` (по умолчанию `extractorRadius = 500` элмо); добыча идёт по клеткам металл-карты в радиусе и делится между перекрывающимися экстракторами |
| `energyUse` / `energyUpkeep` | `upkeep.energy` | условный расход при `activated` (`UseResources(positiveUpkeep * 0.5)`); у `mex` `energyUse = 3` |
| `windGenerator` | `CUnit::SlowUpdate` | `min(GetCurrentWindStrength(), windGenerator) * 0.5` при `activated` |
| `tidalGenerator` | `CUnit::SlowUpdate` | `tidalGenerator * (GetCurrentTidalStrength() * 0.5)` (в коде добавляется без проверки `activated`) |
| `energyStorage` / `metalStorage` | `storage` | прибавляется к хранилищу команды при завершении стройки (`FinishedBuilding`) |

`yardmap` для `footprintX = footprintZ = 2`: `xsize = zsize = 4`, низкое
разрешение — `(4/2) × (4/2) = 2 × 2 = 4` символа; строка `"oo oo"` (пробел
игнорируется) обозначает полностью занятую площадку (`o` = blocked).
`IsImmobileUnit()` требует отсутствия `canMove`/`speed` и `canFly`; пустой
`yardMap` не дал бы `IsBuildingUnit()`.

Особенности экстрактора:

- `UnitDef::IsExtractorUnit()` = `extractsMetal > 0 && extractRange > 0`;
- `CUnitHandler::NewUnit` создаёт `CExtractorBuilding` только для
  `IsBuildingUnit() && IsExtractorUnit()`;
- добыча появляется только если под экстрактором/в радиусе есть металл на
  металл-карте; `Spring.GetUnitMetalExtraction(unitID)` возвращает текущую
  `metalExtract` (обновляется при активации/пересчёте), `Spring.GetMetalAmount(x,z)`
  работает в координатах металл-карты (деленных на
  `Game.metalMapSquareSize`);
- при необходимости добычу можно переопределить через
  `Spring.SetUnitMetalExtraction(unitID, depth, range?)`.

Гаджет `economy_demo.lua`:

- для каждой не-Gaia команды выдаёт 500 metal / 500 energy и спавнит
  `solar`, `tidal`, `wind_turbine` со смещениями от старта;
- для первой команды ищет пик металл-карты: грубый проход с шагом 8 клеток
  через `Spring.GetMetalAmount`, затем уточнение ±8 клеток; мировые
  координаты = `cell * Game.metalMapSquareSize + cell/2`;
- если металла на карте нет — предупреждение и установка `mex` у старта;
- раз в 5 с логирует `metal`/`energy` (значение, storage, income, expense) и
  `mexExtraction`.

## Ожидаемый результат

- В логе: `spawned solar ...`, `spawned tidal ...`, `spawned wind_turbine ...`,
  `metal map peak: world=(...) amount=...`, `spawned mex ...`, затем статусы
  с ростом `energy` (солнце + прилив/ветер) и добычей металла (если `mex`
  стоит на металле).
- В HUD: запас и скорости metal/energy, а также `pull`/`expense`.
- Если карта без металла/приливов, часть дохода будет нулевой — это
  ожидаемо и видно в логе/`mexExtraction`.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/12-resource-extractor.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), поля
  `UnitDef` и формулы сверены с `UnitDef.cpp`, `Unit.cpp`,
  `ExtractorBuilding.cpp` (по исходникам и документации), API —
  с `inventory/lua-api.json`.
- **Модели проверены**: `generate_assets.py` + `s3o_tool.py`.
- **Упаковка проверена** (`./pack.sh sdz`); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: реальная добыча на металл-карте, влияние
  `Game.tidal`/ветра и размещение зданий не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/12-resource-extractor.sdz | head -30
```

## Источники и связанные разделы

- [Ресурсодобывающие здания и генераторы](../units/unit-types-resource-extractors.md)
- [Экономика](../economy/index.md), [ресурсы metal/energy](../economy/resources-metal-energy.md)
- [Карты: mapinfo (`extractorRadius`, `tidalStrength`, wind)](../maps/mapinfo.md)
- [Справочник `UnitDefs`](../definitions/unitdefs/reference.md)
- [`rts/Sim/Units/Unit.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp), [`rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp)

<div class="lesson-nav" markdown>

[← 11-factory — производственный завод](11-factory.md){ .md-button }

[Далее: 13-custom-economy — пользовательская экономика (Research Points) →](13-custom-economy.md){ .md-button .md-button--primary .lesson-next }

</div>
