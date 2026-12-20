<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 01-hello-world — проверка окружения и Hello World

**Каталог проекта:** [`examples/projects/01-hello-world/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/01-hello-world/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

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

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/hello_world.lua`"

    ```lua
    -- Synced-гаджет проекта 01-hello-world.
    -- Обработчик basecontent (LuaGadgets/gadgets.lua) вызывает GetInfo(),
    -- Initialize(), GameStart(), GameFrame() и Shutdown().
    -- Гаджет только для synced-части LuaRules: в unsynced он тихо не грузится.

    function gadget:GetInfo()
        return {
            name    = "Hello World",
            desc    = "Печатает Hello World при старте и периодически — номер кадра.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    if not gadgetHandler:IsSyncedCode() then
        return false
    end

    local LOG_TAG = "[01-hello-world]"
    local STATUS_INTERVAL_FRAMES = 30 * 5 -- каждые 5 секунд симуляции (30 FPS)
    local framesSeen = 0

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "synced gadget initialized")
    end

    function gadget:GameStart()
        local teams = Spring.GetTeamList()
        Spring.Echo(LOG_TAG, "Hello World! GameStart; teams:", #teams, "units:", #Spring.GetAllUnits())
    end

    function gadget:GameFrame(frame)
        framesSeen = framesSeen + 1

        if frame % STATUS_INTERVAL_FRAMES ~= 0 then
            return
        end

        Spring.Echo(string.format(
            "%s frame=%d time=%.1fs frames_seen=%d units=%d",
            LOG_TAG, frame, Spring.GetGameSeconds() or 0, framesSeen, #Spring.GetAllUnits()
        ))
    end

    function gadget:Shutdown()
        Spring.Echo(LOG_TAG, "synced gadget shutdown")
    end
    ```

??? example "`LuaRules/draw.lua`"

    ```lua
    -- Несинхронизированная точка входа LuaRules (draw.lua).
    -- CSplitLuaHandle требует обе точки входа: без draw.lua LuaRules целиком
    -- не инициализируется (rts/Lua/LuaHandleSynced.cpp).
    -- Гаджеты загружаются тем же обработчиком; для synced-логики используется
    -- gadgetHandler:IsSyncedCode().
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaRules/main.lua`"

    ```lua
    -- Синхронизированная точка входа LuaRules.
    -- Движок загружает этот файл с режимом VFS.GAME .. VFS.BASE (rts/Lua/LuaRules.cpp).
    -- Подключаем стандартный обработчик гаджетов из basecontent
    -- (cont/base/springcontent/LuaGadgets/gadgets.lua).
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaUI/Widgets/hello_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 01-hello-world.
    -- Менеджер LuaHandler из basecontent вызывает GetInfo(), Initialize(),
    -- DrawScreen(viewSizeX, viewSizeY) и Shutdown().
    -- API: Spring.GetMyTeamID, Spring.GetTeamResources, Spring.GetGameSeconds (LuaSyncedRead),
    -- gl.Color/gl.Text (LuaOpenGL; только внутри DrawScreen).

    function widget:GetInfo()
        return {
            name    = "Hello HUD",
            desc    = "Выводит приветствие и базовое состояние команды на экран.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    function widget:Initialize()
        Spring.Echo("[01-hello-world] LuaUI widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal = Spring.GetTeamResources(teamID, "metal") or 0
        local energy = Spring.GetTeamResources(teamID, "energy") or 0
        local seconds = Spring.GetGameSeconds() or 0

        gl.Color(0.55, 0.85, 1.0, 0.95)
        gl.Text("Hello World from LuaUI!", viewSizeX * 0.5, 28, 20, "cs")

        gl.Color(1.0, 1.0, 1.0, 0.9)
        gl.Text(string.format(
            "[01-hello-world] t=%ds  metal=%d  energy=%d",
            math.floor(seconds), math.floor(metal), math.floor(energy)
        ), viewSizeX * 0.5, 58, 14, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[01-hello-world] LuaUI widget shutdown")
    end
    ```

??? example "`LuaUI/main.lua`"

    ```lua
    --------------------------------------------------------------------------------
    -- Точка входа LuaUI для минимального шаблона.
    -- Адаптировано из точки входа RecoilExampleMod и basecontent:
    --   rts/Lua/LuaUI.cpp (загрузка luaui.lua или LuaUI/main.lua)
    --   cont/base/springcontent/LuaHandler/handler.lua (универсальный обработчик)
    -- Движок сам по себе не считает этот файл виджетом: он лишь запускает
    -- окружение LuaUI. Виджеты лежат в LuaUI/Widgets/*.lua.
    --------------------------------------------------------------------------------

    LUA_NAME    = Script.GetName()
    LUA_DIRNAME = Script.GetName() .. "/"
    LUA_VERSION = Script.GetName() .. " v1.0"

    _G[("%s_DIRNAME"):format(LUA_NAME:upper())] = LUA_DIRNAME
    _G[("%s_VERSION"):format(LUA_NAME:upper())] = LUA_VERSION

    VFS.DEF_MODE = VFS.RAW_FIRST

    if Spring.SetLogSectionFilterLevel then
        Spring.SetLogSectionFilterLevel(LUA_NAME, "info")
    else
        local origSpringLog = Spring.Log
        Spring.Log = function(name, level, ...)
            if type(level) == "string" and level == "info" then
                Spring.Echo(("[%s]"):format(name), ...)
            else
                origSpringLog(name, level, ...)
            end
        end
    end

    -- Утилиты и универсальный addon-обработчик из basecontent (springcontent.sdz).
    VFS.Include("LuaHandler/Utilities/utils.lua", nil, VFS.DEF_MODE)
    include "LuaHandler/handler.lua"

    Spring.Log(LUA_NAME, "info", LUA_VERSION .. " (" .. _VERSION .. ")")
    ```

??? example "`gamedata/modrules.lua`"

    ```lua
    -- Минимальный пример собственных mod rules.
    -- Движок читает gamedata/modrules.lua в CModInfo::Init()
    -- (rts/Sim/Misc/ModInfo.cpp). В basecontent есть fallback-версия, которая
    -- разбирает legacy modrules.tdf; этот файл её переопределяет.
    -- Все поля необязательны и читаются через SubTable с значениями по умолчанию.
    return {
        construction = {
            constructionDecay = false,
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    -- Метаданные игры 'Hello World Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "Hello World Project",
        shortname   = "HELLO01",
        game        = "Hello World Project",
        shortgame   = "HELLO01",
        description = "Проверка окружения: минимальные LuaRules/LuaUI.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/hello_world.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/LuaRules/Gadgets/hello_world.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/LuaRules/main.lua)
    - [`LuaUI/Widgets/hello_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/LuaUI/Widgets/hello_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/gamedata/modrules.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/modinfo.lua)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/01-hello-world/pack.sh)

<div class="lesson-nav" markdown>

[← К списку проектов](index.md){ .md-button }

[Далее: 02-minimal-game — минимальный игровой проект →](02-minimal-game.md){ .md-button .md-button--primary .lesson-next }

</div>
