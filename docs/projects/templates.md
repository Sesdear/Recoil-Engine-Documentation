<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# Шаблоны игровых проектов

| Пример | Описание | Статус | Каталог |
|---|---|---|---|
| minimal-game — минимальный шаблон игры Recoil | Шаблон демонстрирует минимальный рабочий каркас игры для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): корректный modinfo.lua, точки входа LuaRules/main.lua + LuaRules/draw.lua, synced-гаджет, точку входа LuaUI/main.lua и unsynced HUD... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись | [`examples/templates/minimal-game/`](https://github.com/Sesdear/Recoil-Engine-Documentation-/tree/main/examples/templates/minimal-game/) |
| rts-starter — расширенный шаблон RTS для Recoil | Учебный каркас полноценной RTS-игры для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): две фракции Aurora и Ember, у каждой мобильный builder, танк tank с оружием, фабрика factory 4×4 и генератор generator 2×2; synced-гаджет спавнит ст... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись | [`examples/templates/rts-starter/`](https://github.com/Sesdear/Recoil-Engine-Documentation-/tree/main/examples/templates/rts-starter/) |

## minimal-game — минимальный шаблон игры Recoil


Каталог: [`examples/templates/minimal-game/`](https://github.com/Sesdear/Recoil-Engine-Documentation-/tree/main/examples/templates/minimal-game/) · Статус: headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись


Шаблон демонстрирует минимальный рабочий каркас игры для Recoil Engine
`2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): корректный
`modinfo.lua`, точки входа `LuaRules/main.lua` + `LuaRules/draw.lua`,
synced-гаджет, точку входа `LuaUI/main.lua` и unsynced HUD-виджет.

## Состав

| Путь | Назначение |
|---|---|
| `modinfo.lua` | Метаданные архива игры (`name`, `shortname`, `version`, `modtype = 1`, `depend`). |
| `gamedata/modrules.lua` | Минимальное переопределение правил матча (`constructionDecay = false`). Остальные `gamedata/*` (`defs.lua`, `unitdefs.lua`, `weapondefs.lua`, `modrules.lua` и т. д.) приходят из `springcontent.sdz`. |
| `LuaRules/main.lua` | Synced-точка входа LuaRules. Подключает `luagadgets/gadgets.lua` из `VFS.BASE`. |
| `LuaRules/draw.lua` | Unsynced-точка входа LuaRules. Обязательна: без неё `CSplitLuaHandle::Init` не поднимет LuaRules. |
| `LuaRules/Gadgets/hello_world.lua` | Gadget с `GetInfo()`, `Initialize`, `GameStart`, `GameFrame`, `Shutdown`. |
| `LuaUI/main.lua` | Точка входа LuaUI, поднимающая универсальный `LuaHandler/handler.lua` из basecontent. |
| `LuaUI/Widgets/hello_hud.lua` | Widget с `GetInfo()`, `Initialize`, `DrawScreen`, `Shutdown`. |
| `pack.sh` | Упаковка в `dist/minimal-game.sdz` (ZIP) или `.sd7` (7-Zip/LZMA, не-solid). |

Важно: в Recoil `LuaRules/main.lua` и `LuaUI/main.lua` — это **точки входа
окружения**, а не сами гаджет/виджет. Гаджеты и виджеты кладутся в
`LuaRules/Gadgets/*.lua` и `LuaUI/Widgets/*.lua` и обрабатываются
`LuaGadgets/gadgets.lua` / `LuaHandler/handler.lua` из basecontent.
Поля `GetInfo()` в обработчике: `name`, `desc`, `author`, `date`,
`license`, `layer`, `enabled` (`description` в примере из Wiki-гайда
обработчиком не читается; используется `desc`).

## Требования движка

- `modinfo.lua` должен содержать `name` и `modtype` — это обязательные теги
  (`ArchiveScanner.cpp`, `ArchiveData::IsValid`).
- Для игры с `modtype = 1` движок автоматически добавляет зависимость
  `"Spring content v1"` (`springcontent.sdz`), поэтому базовые
  `gamedata/defs.lua`, `gamedata/modrules.lua`, `gamedata/unitdefs.lua`,
  `gamedata/armordefs.lua` и обработчики доступны через `VFS.BASE`.
- Минимальный шаблон не определяет юнитов: `gamedata/unitdefs.lua` из
  basecontent просканирует отсутствующую/пустую папку `units/` и вернёт
  пустую таблицу. Это допустимо для проверки загрузки Lua, но для матча с
  юнитами используйте `rts-starter` или добавьте `units/*.lua`.
- У игры нет собственных `LuaGaia/*` и `LuaMenu/*`; это необязательные
  окружения. `LuaIntro` по умолчанию берётся из `springcontent.sdz`.
- Карта в шаблон не входит: её нужно отдельно положить в `maps/`
  (`.sd7`/`.sdz`/`.sdd`).

## Запуск

1. Скопируйте каталог шаблона в `games/minimal-game.sdd` рядом с
   бинарником движка (портативная установка) или распакуйте архив:

   ```bash
   ./pack.sh sdz   # dist/minimal-game.sdz
   ./pack.sh sd7   # dist/minimal-game.sd7
   ```

2. Запустите движок с указанием игры и карты:

   ```bash
   ./spring --isolation --isolation-dir /path/to/engine-dir \
            --write-dir /tmp/recoil-wd \
            --game "Minimal Recoil Game 0.1.0" --map "<имя карты>"
   ```

   Точное имя версии (`name + " " + version`) формирует `ArchiveScanner`;
   также можно выбрать игру в меню, если запустить `./spring` без
   `--game/--map`.

3. Ожидаемый результат:
   - в `infolog.txt` и консоли видны строки `[minimal-game] synced gadget
     initialized`, `GameStart, teams: ... units: 0`, периодические сообщения
     `frame=... time=... units=0`;
   - вверху экрана — строка HUD с временем матча и металлом/энергией;
   - в консоли LuaUI — сообщения `LuaUI v1.0` и загрузки виджета
     `Hello HUD`.

## Статус тестирования

- **`VERIFIED_RUNTIME` (headless 2026.11.11, 2026-12-19).** Шаблон запущен
  в `spring-headless` официального релиза 2026.11.11 с встроенным
  генератором пустой карты (`InitBlank=1`, `BlankTest`). В логе
  подтверждены: `[minimal-game] synced gadget initialized`,
  `[minimal-game] GameStart, teams: 1, units: 0`, `[minimal-game] LuaUI
  widget initialized` и `[minimal-game] frame=0 time=0.0s units=0`.
  Воспроизводимая команда:
  `python3 scripts/run_runtime_smoke.py --engine-dir <release-dir>
  --project-dir examples/templates/minimal-game
  --game-type "Minimal Recoil Game 0.1.0" --markers ...`.
  Лог: [`reports/runtime/minimal-game-headless.log`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/reports/runtime/minimal-game-headless.log).
- В headless-режиме `DrawScreen`/OpenGL-вызовы не выполняются, поэтому
  визуальная отрисовка HUD (`gl.Text`) в рантайме не проверялась.
  Наблюдалось нефатальное предупреждение basecontent
  `Failed to load: BlockUserWidgets.lua` (файл отсутствует в релизном
  архиве 2026.11.11); обработчик виджетов продолжает работу и загружает
  `Hello HUD`.
- Проверены статически: формат `modinfo.lua` по `ArchiveScanner.cpp`,
  схема загрузки `LuaRules`/`LuaUI` по `rts/Lua/*.cpp` и basecontent,
  имена call-in по `rts/Lua/LuaHandle.cpp` и `inventory/callins.json`,
  синтаксис всех Lua-файлов (`luac -p`).
- Упаковка `pack.sh` проверена созданием архива и листингом его корня.

## Проверка синтаксиса

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
./pack.sh sdz
```

Обратите внимание: `luac` в системе может быть Lua 5.4, тогда как движок
использует Lua 5.1 с изменениями Recoil (`rts/lib/lua/include/lua.h`).
Шаблон написан на синтаксисе, совместимом с Lua 5.1 (без `goto`, `//`,
bitwise-операторов и т. п.), но `luac -p` проверяет только синтаксис
установленной версии Lua.

## Источники

- `rts/Lua/LuaRules.cpp` — имена точек входа и режим VFS (`VERIFIED_SOURCE`).
- `rts/Lua/LuaUI.cpp` — выбор `luaui.lua` / `LuaUI/main.lua` (`VERIFIED_SOURCE`).
- `rts/Lua/LuaHandleSynced.cpp` — требование обеих точек входа split-обработчика (`VERIFIED_SOURCE`).
- `cont/base/springcontent/LuaGadgets/gadgets.lua` — загрузка гаджетов и поля `GetInfo()` (`VERIFIED_SOURCE`).
- `cont/base/springcontent/LuaHandler/handler.lua`, `config.lua` — загрузка виджетов (`VERIFIED_SOURCE`).
- `rts/System/FileSystem/ArchiveScanner.cpp` — обязательные поля `modinfo.lua` и автоматическая зависимость `springcontent.sdz` (`VERIFIED_SOURCE`).
- `doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md` — обзор Gadget/Widget (`DOCUMENTED`).

Связанные страницы документации: [hello-world](../getting-started/hello-world.md),
[project-structure](../project-structure/templates.md),
[Lua code organization](../project-structure/lua-code-organization.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`rts/Lua/LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp)
- [`rts/lib/lua/include/lua.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h)
- [`rts/Lua/LuaRules.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp)
- [`rts/Lua/LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp)
- [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp)
- [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua)
- [`cont/base/springcontent/LuaHandler/handler.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua)
- [`rts/System/FileSystem/ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp)

## rts-starter — расширенный шаблон RTS для Recoil


Каталог: [`examples/templates/rts-starter/`](https://github.com/Sesdear/Recoil-Engine-Documentation-/tree/main/examples/templates/rts-starter/) · Статус: headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись


Учебный каркас полноценной RTS-игры для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): две фракции **Aurora** и
**Ember**, у каждой мобильный `builder`, танк `tank` с оружием, фабрика
`factory` 4×4 и генератор `generator` 2×2; synced-гаджет спавнит строителей и
выдаёт стартовые ресурсы, LuaUI-виджет рисует HUD; определены movedef,
featuredef, weapondef и сгенерированы минимальные S3O-модели.

## Требования

- Recoil Engine `2026.11.11` (проверочный бинарник; для запуска нужны
  `spring`/`spring-headless`, карта в `maps/` и доступный write-dir).
- Python 3 — только для перегенерации учебных S3O/TGA-ассетов
  (`tools/generate_assets.py`); для запуска уже сгенерированных файлов не
  нужен.
- `zip` или `7z` — для упаковки `pack.sh`.

## Структура

```text
rts-starter/
├── modinfo.lua                    # name/shortname/version/modtype=1/depend
├── gamedata/
│   ├── unitdefs.lua               # 8 unit defs (2 фракции × 4 типа)
│   ├── weapondefs.lua             # noweapon + aurora_cannon + ember_cannon
│   ├── movedefs.lua               # ground_small, ground_large
│   ├── featuredefs.lua            # starter_rock
│   └── modrules.lua               # constructionDecay = false
├── LuaRules/
│   ├── main.lua                   # synced entry -> luagadgets/gadgets.lua (VFS.BASE)
│   ├── draw.lua                   # unsynced entry -> тот же обработчик
│   └── Gadgets/
│       └── starter_gameplay.lua   # GetInfo, GameStart, GameFrame, Shutdown
├── LuaUI/
│   ├── main.lua                   # entry -> LuaHandler/handler.lua (basecontent)
│   └── Widgets/
│       └── starter_hud.lua        # GetInfo, Initialize, DrawScreen, Shutdown
├── objects3d/                     # *.s3o, генерируются tools/generate_assets.py
├── unittextures/                  # starter_unit.tga (генерируется)
├── tools/
│   └── generate_assets.py         # процедурная генерация S3O-кубов и TGA
├── pack.sh                        # упаковка в dist/rts-starter.sdz|.sd7
└── README.md
```

## Что определено

| Фракция | Builder | Tank | Factory | Generator |
|---|---|---|---|---|
| Aurora (`aurora`) | `aurora_builder` | `aurora_tank` + `aurora_cannon` | `aurora_factory` → `aurora_tank` | `aurora_generator` |
| Ember (`ember`) | `ember_builder` | `ember_tank` + `ember_cannon` | `ember_factory` → `ember_tank` | `ember_generator` |

- **Builder** (`builder = true`, `workertime = 10`, `builddistance = 120`,
  `buildoptions = { factory, generator }`): мобильный, Movedef `ground_small`.
- **Tank** (`canattack = true`, `weapons = {{ name = "<faction>_cannon" }}`):
  оружие `weapontype = "LaserCannon"` с `range`, `reloadtime`, `damage`.
- **Factory** (4×4, `yardmap = "oooo oooo oooo oooo"`, `builder = true`,
  `buildoptions = { "<faction>_tank" }`): по правилам движка
  (`UnitDef::UnitDef`, `IsFactoryUnit`) неподвижное здание с `yardmap` и
  `builder` становится фабрикой (`isFactory` автоматически).
- **Generator** (2×2, `yardmap = "oooo"`): `energymake = 6`,
  `metalmake = 1`, `metalstorage = 500`, `energystorage = 500`.
- **Feature** `starter_rock`: `objects3d/starter_rock.s3o`, `metal = 25`,
  `reclaimable = true`.
- **Gadget** `starter_gameplay.lua`: в `GameStart` (если ещё нет юнитов)
  для каждой команды, кроме Gaia, выбирает фракцию по `side` из
  `Spring.GetTeamInfo(teamID)` (5-й возврат; иначе — по чётности `teamID`),
  выставляет `ms/es` и стартовые 1000 металла/энергии, создаёт builder через
  `Spring.CreateUnit` на стартовой позиции команды. Раз в 30 секунд пишет в
  лог число юнитов. В unsynced-окружении гаджет не загружается
  (`if not gadgetHandler:IsSyncedCode() then return false end`).
- **Widget** `starter_hud.lua`: в `DrawScreen(viewSizeX, viewSizeY)` берёт
  `Spring.GetMyTeamID()`, `Spring.GetTeamResources(teamID, "metal"/"energy")`
  и рисует строки через `gl.Color` / `gl.Text`.
- **Анимации**: `script = "none.lua"` — движок не загружает `.cob`, поэтому
  используется `NullUnitScript`. Чтобы добавить анимации, подключите
  `LuaGadgets/Gadgets/unit_script.lua` из basecontent (или свой LUS-фреймворк)
  и укажите `script = "scripts/<unit>.lua"`.

## Запуск

```bash
cd examples/templates/rts-starter
python3 tools/generate_assets.py     # если ассеты ещё не сгенерированы
./pack.sh sdz                        # dist/rts-starter.sdz

# Вариант для разработки: каталог как .sdd в games/ портативной установки
cp -r . "<engine>/games/rts-starter.sdd"

# Запуск с явными game/map (имена — "<name> <version>")
./spring --game "RTS Starter 0.1.0" --map "<имя карты>"
```

Ожидаемое поведение:
- для каждой не-Gaia команды появляется один builder своей фракции и
  1000 металла / 1000 энергии;
- вверху экрана виден HUD `RTS Starter | t = ...`, строка ресурсов и
  подсказка;
- в `infolog.txt` есть строки `[rts-starter] gadget initialized`,
  `spawned <unit> ...`, `team ... -> faction ...` и периодический статус;
- builder может построить Generator и Factory; Factory производит Tank;
  Tank воюет `LaserCannon` (для проверки боя нужны две команды/противник или
  `/give`).

## Статус тестирования

- **`VERIFIED_RUNTIME` (headless 2026.11.11, 2026-12-19).** Шаблон запущен
  в `spring-headless` официального релиза 2026.11.11 с встроенным
  генератором пустой карты (`InitBlank=1`, `BlankTest`). В логе
  подтверждены загрузка S3O-моделей и определений без ошибок, строки
  `[rts-starter], gadget initialized`, `[rts-starter] HUD widget initialized`,
  `[rts-starter] spawned aurora_builder (unitID=10432) for team 0`,
  `[rts-starter] frame=0 time=0s units=1`. Воспроизводимая команда:
  `python3 scripts/run_runtime_smoke.py --engine-dir <release-dir>
  --project-dir examples/templates/rts-starter
  --game-type "RTS Starter 0.1.0" --markers "gadget initialized"
  "HUD widget initialized" "spawned"`.
  Лог: [`reports/runtime/rts-starter-headless.log`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/reports/runtime/rts-starter-headless.log).
- Ограничения headless-проверки: отрисовка HUD (`DrawScreen`/OpenGL),
  графические эффекты и длительный бой не выполнялись; проверены загрузка,
  инициализация LuaRules/LuaUI, спавн стартового юнита и первый
  симуляционный кадр. Нефатальное предупреждение
  `Failed to load: BlockUserWidgets.lua` (отсутствует в релизном basecontent
  2026.11.11) не препятствует загрузке `Starter HUD`.
- Проверено статически:
  - синтаксис всех `.lua` через `luac -p` (Lua 5.4; код написан в
    Lua-5.1-совместимом синтаксисе, как и движковый Lua 5.1 с правками
    Recoil — `rts/lib/lua/include/lua.h`);
  - имена call-in (`GetInfo`, `Initialize`, `GameStart`, `GameFrame`,
    `DrawScreen`, `Shutdown`) и поля `GetInfo` (`name`, `desc`, `layer`,
    `enabled`, ...) сверены с `LuaHandle.cpp`, `LuaGadgets/gadgets.lua`,
    `LuaHandler/handler.lua` и `inventory/callins.json`;
  - имена/типы полей unit/weapon/movedef/feature сверены с
    `UnitDef.cpp`, `WeaponDef.cpp`, `MoveDefHandler.cpp`,
    `FeatureDefHandler.cpp` и `inventory/{unit,weapon,move,feature}defs.json`;
  - S3O-модели собраны по `rts/Rendering/Models/s3o.h` и `S3OParser.cpp`;
    размеры заголовка/-piece/vertex пересчитаны в `generate_assets.py`;
  - упаковка `pack.sh` проверена (архив распаковывается, `modinfo.lua` в корне).
- Риски, не проверенные запуском: конкретные значения урона/баланса,
  поведение `Spring.GetTeamResources` в HUD до старта матча, размещение
  зданий 4×4 yardmap на конкретной карте, отсутствие unit-скриптов (юниты
  будут без анимаций, но с `NullUnitScript`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 tools/generate_assets.py
./pack.sh sdz
7z l dist/rts-starter.sdz | head -30
```

## Источники

- `doc/site/content/docs/guides/getting-started/unit-types-basics.md` — raw defs vs `UnitDefs` (`DOCUMENTED`).
- `rts/Sim/Units/UnitDef.cpp` — чтение unit def, `IsBuilderUnit`, `IsFactoryUnit`, `yardmap` (`VERIFIED_SOURCE`).
- `rts/Sim/Weapons/WeaponDef.cpp` — теги weapon def, `weaponType` (`VERIFIED_SOURCE`).
- `rts/Sim/MoveTypes/MoveDefHandler.cpp` — формат `MoveDefs` (`VERIFIED_SOURCE`).
- `rts/Sim/Features/FeatureDefHandler.cpp` — поля feature def (`VERIFIED_SOURCE`).
- `rts/Rendering/Models/s3o.h`, `S3OParser.cpp` — бинарный S3O (`VERIFIED_SOURCE`).
- `rts/Lua/LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`, `LuaUnsyncedRead.cpp`, `LuaOpenGL.cpp` — используемые Lua API (`VERIFIED_SOURCE`).
- `cont/base/springcontent/LuaGadgets/gadgets.lua`, `LuaHandler/handler.lua`, `config.lua` — обработчики аддонов (`VERIFIED_SOURCE`).

См. также: [minimal-game](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/examples/templates/minimal-game/README.md),
[шаблоны](../project-structure/templates.md),
[организация ассетов](../project-structure/assets-organization.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`rts/lib/lua/include/lua.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h)
- [`rts/Rendering/Models/s3o.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/s3o.h)
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp)
- [`rts/Sim/Weapons/WeaponDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp)
- [`rts/Sim/MoveTypes/MoveDefHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp)
- [`rts/Sim/Features/FeatureDefHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp)
- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp)
- [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua)

