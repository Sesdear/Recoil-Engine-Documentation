# Шаблоны проектов

В репозитории документации созданы два шаблона в `examples/templates/`: минимальный рабочий каркас `minimal-game` и расширенный каркас RTS `rts-starter`. Оба написаны для Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) и проверены запуском в `spring-headless` официального релиза `2026.11.11` с встроенным генератором пустой карты (`InitBlank=1`) через `scripts/run_runtime_smoke.py`.

**Статус проверки:** `VERIFIED_RUNTIME` (2026-12-19) для загрузки игры, defs, LuaRules/LuaUI и первого кадра симуляции; `VERIFIED_TEST` для синтаксиса Lua (`luac -p`) и упаковки `pack.sh`; `VERIFIED_SOURCE` для форматов и полей определений. Headless не выполняет OpenGL-отрисовку (`DrawScreen`), поэтому визуальная часть HUD, текстуры на GPU и длительный бой не проверялись.

Логи runtime-проверок: `reports/runtime/minimal-game-headless.log` (маркеры: инициализация гаджета, `GameStart`, виджет, `GameFrame=0`) и `reports/runtime/rts-starter-headless.log` (загрузка S3O/defs, инициализация гаджета и HUD, спавн `aurora_builder`, `GameFrame=0`).

## 1. minimal-game

**Назначение:** минимальный рабочий каркас игры без юнитов: точки входа LuaRules/LuaUI, synced-гаджет, HUD-виджет, минимальные `modrules.lua` и скрипт упаковки. Подходит для первых экспериментов с Lua и как основа для уроков.

### Состав

```text
examples/templates/minimal-game/
├── modinfo.lua                     # name, shortname, version, modtype=1, depend={"Spring Cursors"}
├── gamedata/modrules.lua           # минимальное правило constructionDecay=false
├── LuaRules/main.lua               # synced entry: VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
├── LuaRules/draw.lua               # unsynced entry: то же
├── LuaRules/Gadgets/hello_world.lua# GetInfo, Initialize, GameStart, GameFrame, Shutdown
├── LuaUI/main.lua                  # entry: LuaHandler/handler.lua из basecontent
├── LuaUI/Widgets/hello_hud.lua     # GetInfo, Initialize, DrawScreen, Shutdown
├── README.md                       # документация шаблона
└── pack.sh                         # dist/minimal-game.sdz | .sd7
```

### Как это работает

- `modinfo.lua` регистрирует игру в `ArchiveScanner` (обязательные `name`, `modtype = 1`); движок автоматически добавляет зависимость `Spring content v1` и явную `Spring Cursors` (курсоры из basecontent).
- `LuaRules/main.lua` и `LuaRules/draw.lua` подключают универсальный обработчик `LuaGadgets/gadgets.lua` из `VFS.BASE`. Он сканирует `LuaRules/Gadgets/hello_world.lua` и вызывает call-in'ы.
- `LuaUI/main.lua` задаёт `LUA_NAME`/`LUA_DIRNAME`/`LUA_VERSION`, включает `VFS.DEF_MODE = VFS.RAW_FIRST`, подключает `LuaHandler/Utilities/utils.lua` и `LuaHandler/handler.lua` (оба из basecontent), который загружает `LuaUI/Widgets/hello_hud.lua`.
- Гаджет в `Initialize`/`GameStart`/`GameFrame` пишет в лог; виджет в `DrawScreen(vsx, vsy)` рисует строку с временем и ресурсами через `gl.Color`/`gl.Text`.
- В шаблоне нет unitdefs: базовый `gamedata/unitdefs.lua` из basecontent просканирует пустой `units/` и вернёт `{}`. Это допустимо для проверки загрузки Lua, но для матча с юнитами используйте `rts-starter`.
- `gamedata/modrules.lua` возвращает `{ construction = { constructionDecay = false } }` — пример собственных правил; он переопределяет base-парсер `modrules.tdf` (в шаблоне TDF нет).

### Запуск

```bash
# .sdd для разработки
cp -r examples/templates/minimal-game /path/to/engine/games/minimal-game.sdd

# или упаковка
cd examples/templates/minimal-game && ./pack.sh sdz

/path/to/engine/spring --isolation --isolation-dir /path/to/engine \
  --write-dir /tmp/recoil-wd \
  --game "Minimal Recoil Game 0.1.0" --map "<имя карты>"
```

Ожидаемо в `infolog.txt`/консоли: сообщения `[minimal-game] ...`; на экране — HUD-строка. Точные ожидаемые строки перечислены в `examples/templates/minimal-game/README.md` и [../getting-started/hello-world.md](../getting-started/hello-world.md).

### Проверка и ограничения

- `find examples/templates/minimal-game -name '*.lua' -print0 | xargs -0 -n1 luac -p` — пройдено (`VERIFIED_TEST`, синтаксис Lua 5.4; код совместим с Lua 5.1).
- `./pack.sh sdz` и `./pack.sh sd7` — пройдено; в архивах в корне лежит `modinfo.lua` (`VERIFIED_TEST`).
- **`VERIFIED_RUNTIME` (headless 2026.11.11, 2026-12-19):** загружены LuaRules/LuaUI, подтверждены `[minimal-game] synced gadget initialized`, `GameStart, teams: 1, units: 0`, `LuaUI widget initialized`, `frame=0`; лог — `reports/runtime/minimal-game-headless.log`. `DrawScreen` в headless не вызывается. Формат `GetInfo` использует `desc` (обработчики читают `desc`, а не `description` из примера Wiki).

??? note "Внутреннее устройство движка (C++): minimal-game"
    - `ArchiveScanner.cpp` L74–L87, L221–L247 — чтение `modinfo.lua` и классификация `modtype`.
    - `LuaRules.cpp` L22–L65; `LuaUI.cpp` L74–L140; `LuaHandleSynced.cpp` L2405–L2470 — загрузка `main.lua`/`draw.lua` и split-обработчика.
    - `cont/base/springcontent/LuaGadgets/gadgets.lua` L26–L45, L145–L380; `LuaHandler/handler.lua`; `LuaHandler/config.lua` — сканирование `Gadgets/` и `Widgets/`, `GetInfo`, вызовы call-in'ов.
    - `examples/templates/minimal-game/*`; `rts/Lua/LuaOpenGL.cpp` — `gl.Color`/`gl.Text`.
    - Статус: `VERIFIED_SOURCE` / `VERIFIED_TEST` (синтаксис, упаковка) / `VERIFIED_RUNTIME` (headless-запуск Lua; не OpenGL-отрисовка).

## 2. rts-starter

**Назначение:** расширенный каркас RTS с двумя фракциями, юнитами/оружием/фабриками/генераторами, feature, movedefs, сгенерированными S3O-моделями/текстурами, synced-гаджетом и HUD-виджетом.

### Состав

```text
examples/templates/rts-starter/
├── modinfo.lua                     # RTS Starter 0.1.0, modtype=1, depend Spring Cursors
├── gamedata/
│   ├── unitdefs.lua                # 8 unitdefs: Aurora/Ember × builder/tank/factory/generator
│   ├── weapondefs.lua              # noweapon, aurora_cannon, ember_cannon (LaserCannon)
│   ├── movedefs.lua                # ground_small, ground_large (SpeedModClass Tank=0)
│   ├── featuredefs.lua             # starter_rock
│   └── modrules.lua                # constructionDecay=false
├── LuaRules/
│   ├── main.lua / draw.lua         # entry -> luagadgets/gadgets.lua (VFS.BASE)
│   └── Gadgets/starter_gameplay.lua# спавн builder'ов, старт ресурсов, лог раз в 30с
├── LuaUI/
│   ├── main.lua                    # entry -> LuaHandler/handler.lua
│   └── Widgets/starter_hud.lua     # HUD: ресурсы/время/подсказка
├── objects3d/*.s3o                 # 5 кубов-заглушек (сгенерированы)
├── unittextures/starter_unit.tga   # 8x8 TGA (сгенерирована)
├── tools/generate_assets.py        # процедурная генерация S3O/TGA
├── pack.sh                         # упаковка .sdz/.sd7 (генерирует ассеты при необходимости)
└── README.md
```

### Что определено

| Фракция | Builder | Tank | Factory | Generator |
|---|---|---|---|---|
| `aurora` | `aurora_builder` | `aurora_tank` (`aurora_cannon`) | `aurora_factory` → `aurora_tank` | `aurora_generator` |
| `ember` | `ember_builder` | `ember_tank` (`ember_cannon`) | `ember_factory` → `ember_tank` | `ember_generator` |

- **Builder**: `builder = true`, `workertime = 10`, `builddistance = 120`, `buildoptions = { factory, generator }`, `movementclass = "ground_small"`, `speed = 78`.
- **Tank**: `canattack = true`, `weapons = { { name = "<faction>_cannon" } }`, `movementclass = "ground_small"`, `speed = 96`.
- **Factory**: неподвижное здание 4×4 с `yardmap = "oooo oooo oooo oooo"`, `builder = true`, `workertime = 20`, `buildoptions = { tank }`. По `UnitDef` (L681–L688) сочетание immobile + `yardmap` + `builder` автоматически даёт `IsFactoryUnit() == true`.
- **Generator**: здание 2×2 (`yardmap = "oooo oooo"`), `energymake = 6`, `metalmake = 1`, `metalstorage = 500`, `energystorage = 500`.
- **WeaponDefs**: `noweapon` (заглушка для `explodeAs`/`selfDestructAs`), `aurora_cannon`/`ember_cannon` типа `LaserCannon` (`range`, `reloadtime`, `weaponvelocity`, `damage`, `rgbcolor`).
- **Movedefs**: `ground_small` (2×2, `maxslope=30`, `maxwaterdepth=12`, `speedmodclass=0` = Tank) и `ground_large` (4×4, `maxslope=20`, `crushstrength=20`). Имена совпадают с `movementClass` unitdefs.
- **FeatureDef**: `starter_rock` (`object = "starter_rock.s3o"`, `reclaimable = true`, `reclaimtime = 30`, `metal = 25`).
- **Gadget** `starter_gameplay.lua`:
  - synced-only (`if not gadgetHandler:IsSyncedCode() then return false end`);
  - в `GameStart`, если `#Spring.GetAllUnits() == 0`, для каждой команды кроме Gaia: выбирает фракцию по `side` из `Spring.GetTeamInfo(teamID)` (5-й возврат; иначе по чётности `teamID`), выставляет `ms`/`m`/`es`/`e` (1000 металла/энергии), спавнит builder на стартовой позиции (`Spring.GetTeamStartPosition` → `Spring.GetGroundHeight` → `Spring.CreateUnit`);
  - в `GameFrame` каждые 900 кадров (30 с) пишет в лог число юнитов.
- **Widget** `starter_hud.lua`: в `DrawScreen(viewSizeX, viewSizeY)` читает `Spring.GetMyTeamID`, `Spring.GetTeamResources(teamID, "metal"/"energy")`, `Spring.GetGameSeconds` и рисует три строки через `gl.Color`/`gl.Text`.

??? note "Внутреннее устройство движка (C++): определения и формат S3O"
    - Форматы и поля: `rts/Sim/Units/UnitDef.cpp` L300–L460, L640–L690; `UnitDef.h` L67–L76; `rts/Sim/Weapons/WeaponDef.cpp` L29–L40; `rts/Sim/MoveTypes/MoveDefHandler.cpp` L97–L165; `rts/Sim/Features/FeatureDefHandler.cpp` L100–L180.
    - Используемый Lua API: `rts/Lua/LuaSyncedRead.cpp` L1586–L1605, L1761–L1810, L1833–L1870, L7854–L7865; `rts/Lua/LuaSyncedCtrl.cpp` L1193–L1340, L1854–L1930.
    - S3O: `rts/Rendering/Models/s3o.h`; `S3OParser.cpp`.
    - Источники: `examples/templates/rts-starter/gamedata/*.lua`, `LuaRules/Gadgets/starter_gameplay.lua`, `LuaUI/Widgets/starter_hud.lua`. Статусы: `VERIFIED_SOURCE` (форматы/поля); `VERIFIED_RUNTIME` — headless-запуск `2026.11.11` загрузил определения и заспавнил `aurora_builder` без ошибок парсинга defs/моделей (визуальный рендер не проверялся; лог `reports/runtime/rts-starter-headless.log`).

### Процедурная генерация ассетов

`tools/generate_assets.py` (Python 3, только стандартная библиотека) создаёт учебные ассеты:

- `unittextures/starter_unit.tga` — 8×8 несжатый 32-битный TGA (BGRA, top-left, alpha=230 как маска teamcolor);
- для каждого имени из `MODELS` создаёт `.s3o`-куб с размерами: `starter_builder` 26×22×30, `starter_tank` 30×16×38, `starter_factory` 96×48×120, `starter_generator` 44×36×44, `starter_rock` 26×18×26;
- укладывает заголовок `S3OHeader` (52 байта), `Piece` (52 байта), строку имени `base`, 24 вершины (6 граней × 4) и 36 индексов треугольников, затем строку имени текстуры.

Скрипт был запущен: файлы сгенерированы (по ~1041 байт каждый `.s3o`, TGA 274 байт). Структура сверена с `S3OParser::Load`/`LoadPiece` и `s3o.h`; ранее парсер движка на этих файлах отдельным unit-тестом не проверялся, но при headless-запуске `rts-starter` движок загрузил S3O-модели и определения без ошибок парсера (OpenGL-текстуры в headless не рендерятся). При желании замените кубы реальными моделями Blender/S3O Kit с теми же именами.

??? info "Источники и проверка достоверности (генератор ассетов)"
    - `examples/templates/rts-starter/tools/generate_assets.py`; `rts/Rendering/Models/s3o.h` L8–L97; `rts/Rendering/Models/S3OParser.cpp` L39–L185; тесты `tests/test_s3o.py`.
    - Статус: `VERIFIED_TEST` (генерация файлов/синтаксис Python; тесты S3O-инструментов) / `VERIFIED_RUNTIME` (косвенно: `spring-headless` загрузил игру и заспавнил юнита с S3O-моделью без ошибок парсера; OpenGL-текстуры не рендерятся).

### Запуск и ожидаемое поведение

```bash
cp -r examples/templates/rts-starter /path/to/engine/games/rts-starter.sdd
cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
  --game "RTS Starter 0.1.0" --map "<имя карты>"
```

Ожидается:

- для каждой не-Gaia команды — один builder соответствующей фракции (или по чётности `teamID`, если `side` пуст) и 1000 металла/энергии;
- HUD вверху экрана с временем, ресурсами и подсказкой;
- в логе — `[rts-starter] gadget initialized`, `spawned ...`, `team ... -> faction ...`, периодические `frame=... time=... units=...`;
- builder может строить Generator (2×2) и Factory (4×4); Factory строит Tank; Tank вооружён `LaserCannon`. Для проверки боя нужны две команды или `/give` (cheat).

Ограничения шаблона:

- **Нет unit-скриптов анимации**: `script = "none.lua"` — движок пропускает не-Cob скрипт (`UnitScriptFactory::CreateScript` возвращает `NullUnitScript`). Юниты функциональны без анимаций; для анимаций подключите LUS/COB.
- **Нет UI-меню постройки/иконок**: используется стандартный интерфейс движка; `buildpic` не задан, поэтому иконки могут отсутствовать/использовать заглушку. Добавьте `unitpics/*.png` и `buildpic`.
- **Модели — кубы**; раскраска/форма условны. Замените файлы в `objects3d/` и `unittextures/`.
- **Баланс и типы** подобраны для демонстрации, не для соревновательной игры.
- **Не проверено**: размещение зданий 4×4 на конкретной карте (нужен подходящий рельеф/площадка), длительный бой/баланс, визуальная отрисовка HUD и текстур (headless не выполняет OpenGL-рендер). Спавн стартового builder'а и первый кадр симуляции подтверждены runtime-логом.

??? info "Источники и проверка достоверности (rts-starter)"
    - `examples/templates/rts-starter/README.md`; `rts/Sim/Units/Scripts/UnitScriptFactory.cpp` L28–L48; `rts/Game/Game.cpp` L356–L480; `rts/Lua/LuaSyncedCtrl.cpp` L1854–L1930.
    - Статус: `VERIFIED_RUNTIME` (headless-запуск `2026.11.11`: инициализация гаджета и HUD, спавн `aurora_builder`, `frame=0 units=1`; лог `reports/runtime/rts-starter-headless.log`); визуальный рендер и длительный бой не проверялись.

## 3. Как расширять шаблоны

1. **Новый юнит**: добавьте unitdef в `gamedata/unitdefs.lua` (или перейдите на `units/<name>.lua` + base loader), модель в `objects3d/`, при необходимости оружие в `weapondefs.lua`, и добавьте его в `buildoptions` builder'а/фабрики. Проверьте, что `movementclass` существует в `movedefs.lua`.
2. **Свои правила**: правьте `gamedata/modrules.lua` (секции читаются `CModInfo::Init`; значения по умолчанию — в `rts/Sim/Misc/ModInfo.cpp`).
3. **Логика**: добавляйте гаджеты в `LuaRules/Gadgets/` (synced) и виджеты в `LuaUI/Widgets/`; для разделения окружений используйте `gadgetHandler:IsSyncedCode()` и сообщения (`SendToUnsynced`, `Spring.SendLua*Msg`).
4. **Ассеты**: замените сгенерированные кубы/текстуру реальными моделями; для сложных моделей используйте glTF (см. гайд Blender/glTF) или S3O Kit.
5. **Упаковка**: обновите `version` в `modinfo.lua`, запустите `pack.sh sdz`/`sd7`, проверьте архив и матч.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `removed ... unitDef, missing model file` | В `gamedata/unitdefs.lua` указан `objectname`, которого нет в `objects3d/` | Сгенерируйте ассеты (`python3 tools/generate_assets.py`) или исправьте имя файла |
| Запуск `--game "RTS Starter 0.1.0"` не находит игру | Игра не в `games/` или имя/версия не совпадают с `modinfo.lua` | Скопируйте папку как `games/rts-starter.sdd` и проверьте `name`/`version` |
| В логе нет спавна builder'а | Условие `#Spring.GetAllUnits() == 0` не выполнено (в матче уже есть юниты) или `GameStart` не загрузился | Проверьте, что матч новый и в логе есть `Loaded SYNCED gadget`; проверьте `modinfo`/`LuaRules` |
| Виджет HUD не виден | Headless не рисует `DrawScreen`; в графическом клиенте — ошибка в `LuaUI/main.lua`/виджете | Запустите обычный `spring` с картой, посмотрите `infolog.txt` и ошибки LuaUI |
| `pack.sh` не находит `python3`/`zip`/`7z` | Не установлена утилита для генерации ассетов или упаковки | Установите Python 3 и `zip`/`7z` либо используйте готовые сгенерированные файлы |
| Юниты не атакуют | `script = "none.lua"` даёт `NullUnitScript` без `AimWeapon`/`aimReady` | Подключите LUS-фреймворк и скрипт с `AimWeapon`, либо используйте юнит с готовым скриптом; см. [../tutorials/03-first-weapon.md](../tutorials/03-first-weapon.md) |

??? info "Источники и проверка достоверности (расширение шаблонов)"
    - `cont/base/springcontent/gamedata/unitdefs.lua`; `rts/Sim/Misc/ModInfo.cpp` L162–L260; `rts/Lua/LuaHandleSynced.cpp`; `examples/templates/minimal-game/README.md`; `examples/templates/rts-starter/README.md`. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/Lua/LuaRules.cpp L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22)
    - [`rts/Lua/LuaUI.cpp L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L74)
    - [`cont/base/springcontent/LuaGadgets/gadgets.lua L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26)
    - [`cont/base/springcontent/LuaHandler/handler.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua)
    - [`cont/base/springcontent/LuaHandler/config.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua)
    - [`rts/System/FileSystem/ArchiveScanner.cpp L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L74)
    - [`rts/Sim/Units/UnitDef.cpp L300`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L300)
    - [`rts/Sim/Units/UnitDef.h L67`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L67)
    - [`rts/Sim/Weapons/WeaponDef.cpp L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L29)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp L97`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L97)
    - [`rts/Sim/Features/FeatureDefHandler.cpp L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L100)
    - [`rts/Lua/LuaSyncedRead.cpp L1586`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1586)
    - [`rts/Lua/LuaSyncedCtrl.cpp L1193`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1193)
    - [`rts/Rendering/Models/s3o.h L8`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/s3o.h#L8)
    - [`rts/Rendering/Models/S3OParser.cpp L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L39)
    - [`rts/Sim/Units/Scripts/UnitScriptFactory.cpp L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L28)
    - [`rts/Game/Game.cpp L356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356)
    - [`rts/Sim/Misc/ModInfo.cpp L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L162)
    - [`cont/base/springcontent/gamedata/unitdefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua)
    - [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp)

## Связанные материалы

- [../getting-started/hello-world.md](../getting-started/hello-world.md) — первый минимальный проект.
- [lua-code-organization.md](lua-code-organization.md) — точки входа и организация гаджетов/виджетов.
- [packaging-and-distribution.md](packaging-and-distribution.md) — упаковка и публикация.
- [../models/index.md](../models/index.md) — модели и S3O.
- [../projects/index.md](../projects/index.md) — практические проекты 01–26.
