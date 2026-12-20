<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 01-hello-world — проверка окружения и Hello World

**Каталог проекта:** [`examples/projects/01-hello-world/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/01-hello-world/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`hello_world.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/LuaRules/Gadgets/hello_world.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/LuaRules/main.lua), [`hello_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/LuaUI/Widgets/hello_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/gamedata/modrules.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/modinfo.lua), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/pack.sh)

## Назначение

Минимальный самостоятельный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): проверяет, что движок видит
игру, поднимает `LuaRules` (synced + unsynced) и `LuaUI`, загружает гаджет и
HUD-виджет. Гаджет печатает `Hello World` при старте и периодически выводит
номер кадра/время, виджет рисует приветствие и ресурсы команды.

Юнитов, моделей и собственных `gamedata`-определений в проекте нет — это
намеренно самый маленький запускаемый каркас.

## Требования

- Recoil Engine `2026.11.11` (бинарник `spring` / `spring-headless`).
- Карта в формате `.sd7`/`.sdz`/`.sdd`, положенная в `maps/` data-dir
  движка. Без карты матч не запустится; контент карты в проект не входит.
- Базовый контент движка `springcontent.sdz` (`modtype = 1` автоматически
  добавляет зависимость `"Spring content v1"`).
- Для упаковки: `zip` (формат `.sdz`) или `7z` (формат `.sd7`).

## Структура

```text
01-hello-world/
├── modinfo.lua                       # name/shortname/version/modtype=1/depend
├── pack.sh                           # упаковка в dist/01-hello-world.sdz|.sd7
├── gamedata/
│   └── modrules.lua                  # constructionDecay = false
├── LuaRules/
│   ├── main.lua                      # synced-точка входа -> LuaGadgets/gadgets.lua
│   ├── draw.lua                      # unsynced-точка входа (обязательна)
│   └── Gadgets/
│       └── hello_world.lua           # Gadget: GetInfo, Initialize, GameStart, GameFrame, Shutdown
├── LuaUI/
│   ├── main.lua                      # точка входа LuaUI -> LuaHandler/handler.lua
│   └── Widgets/
│       └── hello_hud.lua             # Widget: GetInfo, Initialize, DrawScreen, Shutdown
└── README.md
```

## Необходимые исходники и ресурсы

- Собственных моделей/текстур/звуков нет.
- Исходники движка для сверки API и поведения (не изменяются):
  - `rts/Lua/LuaRules.cpp` — точки входа `LuaRules/main.lua` и `LuaRules/draw.lua`;
  - `rts/Lua/LuaUI.cpp` — выбор `luaui.lua` / `LuaUI/main.lua`;
  - `cont/base/springcontent/LuaGadgets/gadgets.lua` — загрузка гаджетов;
  - `cont/base/springcontent/LuaHandler/handler.lua` — загрузка виджетов;
  - `cont/base/springcontent/LuaGadgets/system.lua` — глобалы окружения гаджета;
  - `rts/System/FileSystem/ArchiveScanner.cpp` — обязательные поля `modinfo.lua`.
- Карту возьмите, например, из репозитория карт Beyond All Reason
  (<https://www.beyondallreason.info/maps>) или используйте любую совместимую
  `.sd7`/`.sdz`/`.sdd` карту.

## Запуск и упаковка

Вариант для разработки — каталог `.sdd` в `games/`:

```bash
cp -r examples/projects/01-hello-world /path/to/engine/games/01-hello-world.sdd
# карта: /path/to/engine/maps/<map>.sd7 или .sdz
```

Упаковка (не требует движка):

```bash
cd examples/projects/01-hello-world
./pack.sh sdz   # dist/01-hello-world.sdz (ZIP)
./pack.sh sd7   # dist/01-hello-world.sd7 (7z/LZMA, non-solid)
```

Запуск (имя игры = `name + " " + version` из `modinfo.lua`):

```bash
./spring --isolation --isolation-dir /path/to/engine \
         --write-dir /tmp/recoil-wd \
         --game "Hello World Project 0.1.0" --map "<имя карты>"
```

При запуске без `--game/--map` откроется меню (нужен графический режим).
Для headless-запуска укажите игру и карту явно.

## Как это работает

- `modinfo.lua` — обязательные теги `name` и `modtype` (`ArchiveScanner.cpp`).
  `modtype = 1` — primary game; движок сам подключает `springcontent.sdz`.
- `LuaRules/main.lua` и `LuaRules/draw.lua` — **точки входа окружений**, а не
  сами гаджеты. Оба файла подключают
  `VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)`. Без `draw.lua`
  split-обработчик `LuaRules` не инициализируется.
- `LuaRules/Gadgets/hello_world.lua` — synced-гаджет. В unsynced-части
  возвращает `false` (тихий отказ). В `GameStart` печатает `Hello World!`,
  число команд и юнитов; в `GameFrame(frame)` раз в 150 кадров (5 с) печатает
  `frame`, время и число увиденных кадров. Используются `Spring.Echo`,
  `Spring.GetTeamList`, `Spring.GetAllUnits`, `Spring.GetGameSeconds`.
- `LuaUI/main.lua` поднимает универсальный обработчик
  `LuaHandler/handler.lua` и подключает `LuaUI/Widgets/*.lua`.
- `LuaUI/Widgets/hello_hud.lua` в `DrawScreen(viewSizeX, viewSizeY)` рисует
  строку `Hello World from LuaUI!` и время/ресурсы через `gl.Color` и
  `gl.Text` (вызовы `gl` допустимы только в Draw-call-in'ах).
- `gamedata/modrules.lua` переопределяет `construction.constructionDecay = false`.

## Ожидаемый результат

- В `infolog.txt` / консоли:
  - сообщение о загрузке гаджета `Hello World`;
  - `[01-hello-world] synced gadget initialized`;
  - `[01-hello-world] Hello World! GameStart; teams: N units: 0`;
  - каждые 5 с: `[01-hello-world] frame=... time=... frames_seen=... units=0`;
  - `[01-hello-world] LuaUI widget initialized` в логе LuaUI.
- В верхней части экрана — строки `Hello World from LuaUI!` и
  `[01-hello-world] t=... metal=... energy=...`.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/01-hello-world.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис всех `.lua` (`luac -p`, установленный
  Lua 5.4; код написан в Lua-5.1-совместимом синтаксисе), поля `modinfo.lua`
  сверены с `ArchiveScanner.cpp`, call-in'ы и API — с исходниками
  `LuaRules.cpp` / `LuaUI.cpp` / `LuaHandle.cpp` и `inventory/lua-api.json`.
- **Упаковка проверена**: `./pack.sh sdz` создаёт архив с `modinfo.lua` в
  корне; тестовый архив после проверки удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: в окружении подготовки нет карты и
  графического запуска, поэтому фактический матч и отрисовка HUD не
  проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
./pack.sh sdz
7z l dist/01-hello-world.sdz | head -30
```

## Источники и связанные разделы

- [hello-world (руководство)](../getting-started/hello-world.md)
- [Структура каталогов](../project-structure/directory-layout.md)
- [Архивы и упаковка](../project-structure/archives.md)
- [LuaRules и Gadgets](../lua/luarules.md)
- [LuaUI и виджеты](../lua/luaui.md), [Widgets](../widgets/index.md)
- [Spring.Echo](../lua-api/index.md)

<div class="lesson-nav" markdown>

[← К списку проектов](index.md){ .md-button }

[Далее: 02-minimal-game — минимальный игровой проект →](02-minimal-game.md){ .md-button .md-button--primary .lesson-next }

</div>
