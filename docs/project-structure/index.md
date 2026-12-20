# Как устроен проект игры

Найдите `modinfo.lua`: папка, где он лежит, — корень игры. Все пути в уроках считаются от неё. Если движок не видит игру, сначала проверьте, что при распаковке не появилось лишнего уровня папок.

Этот раздел объясняет, из чего состоит проект Recoil-игры на диске и в виртуальной файловой системе (VFS), какие файлы обязательны, в каком порядке движок их загружает и как организовать код и ассеты. После изучения вы сможете создать минимальный проект, запустить его и понять, куда добавлять юнитов, правила, Lua-логику и интерфейс.

Все утверждения привязаны к коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (версия `2026.11.11`).

## Что это такое

**Проект игры** — это папка с расширением `.sdd` или архив `.sdz`/`.sd7`, который вы кладёте в каталог `games/` установленного движка. Внутри лежит обычный набор файлов и каталогов: метаданные игры `modinfo.lua`, описания юнитов и оружия, Lua-скрипты правил и интерфейса, модели, текстуры и звуки.

Движок не читает эти файлы по случайным путям. Он подключает корень игры как отдельную **секцию VFS** (виртуальной файловой системы) и ищет файлы по относительным путям, например `gamedata/defs.lua`, `LuaRules/main.lua` или `objects3d/tank.s3o`. То же самое происходит с картой и встроенными ресурсами движка (`base/springcontent.sdz`).

**Точка входа** (entry point) — файл, который движок запускает первым в своём Lua-окружении. Для правил игры это `LuaRules/main.lua` (синхронизированная часть) и `LuaRules/draw.lua` (локальная часть), для интерфейса — `LuaUI/main.lua`. Гаджеты и виджеты (`LuaRules/Gadgets/*.lua`, `LuaUI/Widgets/*.lua`) подключаются уже Lua-обработчиками из `basecontent`.

## Зачем это нужно

Представьте, что вы добавляете в RTS танк:

- его характеристики и ссылка на оружие лежат в `units/` или `gamedata/`;
- модель — в `objects3d/`, текстура — в `unittextures/`;
- игровая логика (например, выдача ресурса за постройку) — в гаджете `LuaRules/Gadgets/`;
- панель ресурсов — в виджете `LuaUI/Widgets/`.

Если положить модель не в `objects3d/` или ошибиться в имени файла, базовый загрузчик удалит `UnitDef` с сообщением `missing model file`. Если разместить код виджета прямо в `LuaUI/main.lua`, движок запустит файл как код окружения, но не вызовет `widget:DrawScreen()` — виджет должен лежать в `LuaUI/Widgets/` и загружаться обработчиком. Понимание структуры проекта экономит время на поиске таких ошибок и упрощает упаковку игры для игроков.

## Как это работает

```mermaid
flowchart TD
    A["games/MyGame.sdd|.sdz|.sd7"] --> S["ArchiveScanner:<br/>чтение modinfo.lua"]
    B["maps/MyMap.sdz|.sd7"] --> S
    C["base/springcontent.sdz"] --> S
    S --> V["VFS: секции Mod, Map, Base"]
    V --> D["gamedata/defs.lua:<br/>UnitDefs, WeaponDefs, FeatureDefs, ..."]
    V --> R["LuaRules/main.lua + draw.lua"]
    V --> U["LuaUI/main.lua"]
    R --> G["LuaRules/Gadgets/*.lua"]
    U --> W["LuaUI/Widgets/*.lua"]
```

Последовательность при запуске матча:

1. Движок сканирует каталоги `games/`, `maps/`, `base/` и `packages/` в каталогах данных.
2. Для игры читается `modinfo.lua`: обязательные поля `name` и `modtype` (`1` — обычная игра). Для карты аналогично используется `mapinfo.lua`.
3. При запуске с `--game` и `--map` архивы игры и карты монтируются в VFS. Базовые файлы движка доступны как fallback из секции `Base`.
4. Загружается `gamedata/defs.lua` (ваша версия из игры или базовая из `springcontent.sdz`), которая собирает таблицы `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `ArmorDefs`, `MoveDefs`.
5. Запускаются `LuaRules/main.lua` (synced) и `LuaRules/draw.lua` (unsynced), затем `LuaUI/main.lua`. Если точки входа подключают обработчики `luagadgets/gadgets.lua` и `LuaHandler/handler.lua`, те сканируют каталоги `Gadgets/` и `Widgets/`.

Основные каталоги проекта:

| Путь | Что там лежит | Кто использует |
|---|---|---|
| `modinfo.lua` | Имя, версия, тип игры, зависимости | `ArchiveScanner` |
| `gamedata/` | Загрузчики и таблицы определений, правила матча | Загрузчик defs, `CModInfo` |
| `units/`, `weapons/`, `features/` | Файлы определений юнитов, оружия и фич | Базовые `unitdefs.lua`, `weapondefs.lua`, `featuredefs.lua` |
| `LuaRules/main.lua`, `LuaRules/draw.lua` | Точки входа synced/unsynced Lua-правил | `CLuaRules` |
| `LuaRules/Gadgets/` | Гаджеты — игровая логика | Обработчик `gadgets.lua` |
| `LuaUI/main.lua` | Точка входа клиентского интерфейса | `CLuaUI` |
| `LuaUI/Widgets/` | Виджеты — HUD, панели, ввод | Обработчик `handler.lua` |
| `objects3d/`, `unittextures/`, `unitpics/` | Модели, текстуры, иконки юнитов | Загрузчики моделей и текстур |

Файлы ищутся через VFS по относительным путям с прямым разделителем `/`; новые имена лучше сразу писать в нижнем регистре. Подробнее см. [naming-rules.md](naming-rules.md) и [directory-layout.md](directory-layout.md).

## Практическая реализация

### 1. Создайте минимальный проект

Самый надёжный способ — скопировать готовый каркас `minimal-game` из репозитория документации и переименовать его в свою игру:

```bash
cp -r examples/templates/minimal-game /path/to/Recoil/games/MyGame.sdd
```

Если вы создаёте проект вручную, подготовьте структуру каталогов и файлы:

```bash
mkdir -p games/MyGame.sdd/gamedata
mkdir -p games/MyGame.sdd/units
mkdir -p games/MyGame.sdd/LuaRules/Gadgets
mkdir -p games/MyGame.sdd/LuaUI/Widgets
```

Итоговая минимальная раскладка:

```text
games/MyGame.sdd/
├── modinfo.lua                     # обязательно: name, modtype = 1
├── gamedata/
│   └── modrules.lua                # необязательно; пример собственных правил
├── units/                          # сюда кладутся UnitDef-файлы (*.lua / *.fbi)
├── LuaRules/
│   ├── main.lua                    # synced-точка входа
│   ├── draw.lua                    # unsynced-точка входа (нужна вместе с main.lua)
│   └── Gadgets/
│       └── hello_world.lua         # пример synced-гаджета
└── LuaUI/
    ├── main.lua                    # точка входа LuaUI
    └── Widgets/
        └── hello_hud.lua           # пример HUD-виджета
```

Каталог `units/` на первом этапе может быть пустым: базовый `gamedata/unitdefs.lua` просканирует его и вернёт пустую таблицу. Первого юнита можно добавить по уроку [02-first-unit.md](../tutorials/02-first-unit.md) или взять примеры из `examples/templates/rts-starter`.

### 2. Заполните `modinfo.lua`

```lua
-- games/MyGame.sdd/modinfo.lua
local modinfo = {
    name        = "Minimal Recoil Game",
    shortname   = "MRG",
    description = "Минимальная игра: synced-гаджет и HUD без юнитов.",
    version     = "0.1.0",
    modtype     = 1, -- 1 = обычная игра (primary)
    depend = {
        "Spring Cursors", -- курсоры из basecontent
    },
}

return modinfo
```

`modinfo.lua` должен лежать в **корне** архива или папки `.sdd` и возвращать таблицу. Поле `modtype = 1` сообщает сканеру, что это игра; движок сам добавит зависимость `Spring content v1` (`springcontent.sdz`).

### 3. Подключите обработчики в точках входа

`LuaRules/main.lua` и `LuaRules/draw.lua` содержат одинаковый вызов обработчика гаджетов из `basecontent`:

```lua
-- LuaRules/main.lua (synced) и LuaRules/draw.lua (unsynced)
VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
```

Обработчик сканирует `LuaRules/Gadgets/` и вызывает call-in'ы каждого гаджета. Для `LuaRules` нужны оба файла: `CLuaRules` использует split-обработчик, и без `draw.lua` synced-часть не инициализируется полностью.

`LuaUI/main.lua` подключает универсальный обработчик виджетов:

```lua
-- LuaUI/main.lua
LUA_NAME    = Script.GetName()
LUA_DIRNAME = Script.GetName() .. "/"
LUA_VERSION = Script.GetName() .. " v1.0"

_G[("%s_DIRNAME"):format(LUA_NAME:upper())] = LUA_DIRNAME
_G[("%s_VERSION"):format(LUA_NAME:upper())] = LUA_VERSION

VFS.DEF_MODE = VFS.RAW_FIRST

if Spring.SetLogSectionFilterLevel then
    Spring.SetLogSectionFilterLevel(LUA_NAME, "info")
end

VFS.Include("LuaHandler/Utilities/utils.lua", nil, VFS.DEF_MODE)
include "LuaHandler/handler.lua"
```

### 4. Добавьте первый гаджет и виджет

```lua
-- LuaRules/Gadgets/hello_world.lua
function gadget:GetInfo()
    return {
        name    = "Hello World",
        desc    = "Пишет сообщения о старте и раз в 10 секунд — число юнитов.",
        author  = "Author",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local LOG_INTERVAL_FRAMES = 30 * 10 -- 30 кадров симуляции в секунду

function gadget:Initialize()
    Spring.Echo("[mygame] synced gadget initialized")
end

function gadget:GameStart()
    Spring.Echo("[mygame] GameStart, teams:", #Spring.GetTeamList(), "units:", #Spring.GetAllUnits())
end

function gadget:GameFrame(frame)
    if frame % LOG_INTERVAL_FRAMES ~= 0 then
        return
    end
    Spring.Echo(string.format("[mygame] frame=%d time=%.1fs units=%d",
        frame, Spring.GetGameSeconds(), #Spring.GetAllUnits()))
end
```

`gadgetHandler:IsSyncedCode()` отсекает unsynced-экземпляр: файл гаджета загружается и в `main.lua`, и в `draw.lua`, но логика должна выполняться один раз в синхронизированном окружении. Возврат `false` на верхнем уровне — штатный способ «тихо не загружать» этот экземпляр.

```lua
-- LuaUI/Widgets/hello_hud.lua
function widget:GetInfo()
    return {
        name    = "Hello HUD",
        desc    = "Выводит строку состояния с ресурсами команды.",
        author  = "Author",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

function widget:Initialize()
    Spring.Echo("[mygame] LuaUI widget initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
    local teamID = Spring.GetMyTeamID()
    local metal, metalStorage = Spring.GetTeamResources(teamID, "metal")
    local energy, energyStorage = Spring.GetTeamResources(teamID, "energy")
    local text = string.format("t=%ds  metal=%d/%d  energy=%d/%d",
        math.floor(Spring.GetGameSeconds() or 0),
        math.floor(metal or 0), math.floor(metalStorage or 0),
        math.floor(energy or 0), math.floor(energyStorage or 0))

    gl.Color(1.0, 1.0, 1.0, 0.95)
    gl.Text(text, viewSizeX * 0.5, 24, 16, "cs")
end
```

Виджет работает только в `LuaUI` (unsynced): он читает данные, видимые локальному игроку, и рисует их через `gl`. Игровые изменения должны выполняться в synced-гаджете.

### 5. Проверьте запуск

Скопируйте проект в `games/MyGame.sdd`, убедитесь, что карта лежит в `maps/`, и запустите:

=== "Linux"

    ```bash
    ./spring --game "Minimal Recoil Game 0.1.0" --map "<имя карты>"
    ```

=== "Windows (PowerShell)"

    ```powershell
    .\spring.exe --game "Minimal Recoil Game 0.1.0" --map "<имя карты>"
    ```

Ожидаемый результат:

- в `infolog.txt` (в write-dir, обычно в корне установки или в `--write-dir`) появились строки `[mygame] synced gadget initialized`, `[mygame] LuaUI widget initialized`, `[mygame] GameStart, ...` и периодические `[mygame] frame=... units=...`;
- на экране видна строка HUD с временем и ресурсами;
- в логе нет ошибок вида `Failed to load: LuaUI/main.lua`, `missing model file` или `removed ... unitDef`.

## Описание параметров

Поля `modinfo.lua` (ключи читаются без учёта регистра):

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `name` | string | — (обязателен) | Отображаемое имя игры; из него и `version` формируется имя для `--game` | `name = "Minimal Recoil Game"` |
| `version` | string | — (не задано явно) | Версия игры; добавляется к имени для выбора в лобби/CLI | `version = "0.1.0"` |
| `modtype` | number или string, приводимая к int | — (обязателен) | Тип архива: `0` hidden, `1` primary-игра, `3` map, `4` base, `5` menu | `modtype = 1` |
| `shortname` | string | — | Короткое имя для лобби/идентификации | `shortname = "MRG"` |
| `description` | string | — | Описание игры | `description = "Учебная игра"` |
| `depend` | array of strings | — (пусто) | Имена архивов-зависимостей; для primary/hidden игра автоматически получает `Spring content v1` | `depend = { "Spring Cursors" }` |
| `replace` | array of strings | — (пусто) | Имена заменяемых архивов при сканировании | `replace = { "Old Game 1.0" }` |
| `onlyLocal` | boolean | — | Ограничение локальным режимом для сетевых проверок | `onlyLocal = false` |
| `mapfile` | string | — (только карты) | Путь к `.smf` внутри архива карты | `mapfile = "maps/MyMap.smf"` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Игры нет в списке или `--game` не находит её | `modinfo.lua` лежит не в корне, отсутствуют `name`/`modtype` или неверное имя в `--game` | Проверьте корень архива (`modinfo.lua` рядом с `gamedata/`), поля `name`/`version`/`modtype` и строку `--game "Name Version"` |
| `Failed to load: LuaUI/main.lua` или интерфейс не работает | Нет `LuaUI/main.lua`, ошибка синтаксиса или обработчик не подключён | Откройте `infolog.txt` и `LuaUI/main.lua`; проверьте вызов `include "LuaHandler/handler.lua"` и путь к виджету |
| Виджет не вызывается, хотя файл есть | Код `function widget:GetInfo()` положен прямо в `LuaUI/main.lua` или неверное имя каталога | Перенесите виджет в `LuaUI/Widgets/*.lua`; `main.lua` должен подключать обработчик, который сканирует этот каталог |
| Гаджет не загружается в synced-части | Нет проверки `gadgetHandler:IsSyncedCode()` или файл лежит не в `LuaRules/Gadgets/` | Проверьте путь и добавьте возврат `false` в unsynced-ветке; смотрите строки `Loaded SYNCED gadget` в логе |
| UnitDef удалён при загрузке | Нет `objectname` или файла модели в `objects3d/` | Сверьте имя и расширение модели; в логе будет `removed ... unitDef, missing model file` |
| Архив не распознан как игра | Неверный формат (например, обычный `.zip`/`.7z` без расширения `.sdz`/`.sd7`) или solid-сжатие `.sd7` | Переименуйте/упакуйте в `.sdz`/`.sd7`; для `.sd7` отключите solid (`-ms=off`), см. [archives.md](archives.md) |
| Файл «не найден» на Linux, но работает на Windows | Несовпадение регистра или разделителей пути | Используйте нижний регистр и `/`; см. [naming-rules.md](naming-rules.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - **Секции VFS.** `CVFSHandler` делит файлы на секции `Mod` (игры и их зависимости), `Map`, `Menu`, `Base` (basecontent). Режим поиска — строка букв, читаемая слева направо: `M` — игра/мод (`VFS.GAME`/`VFS.MOD`), `m` — карта (`VFS.MAP`), `e` — меню (`VFS.MENU`), `b` — base (`VFS.BASE`), `r` — loose-файлы (`VFS.RAW`), `p` — исходный cwd. `VFS.ZIP = "Mmeb"`, `VFS.RAW_FIRST = "rMmeb"`, `VFS.ZIP_FIRST = "Mmebr"` ([`VFSModes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSModes.h#L6), [`LuaVFS.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L85)).
    - **Сканирование и монтирование.** `ArchiveScanner` обходит `base/`, `maps/`, `games/`, `packages/` в каталогах данных; архивы с `modinfo.lua` классифицируются по `modtype`, с `mapinfo.lua` — как карты с зависимостью `Map Helper v1`. При старте матча `CPreGame` добавляет карту (`AddArchiveWithDeps(map, false)`), затем mutators с `overwrite=true` и игру (`AddArchiveWithDeps(game, false)`); `CVFSHandler::ReserveArchives` заранее добавляет `Spring content v1` в секцию Base ([`DataDirLocater.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391), [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L441), [`PreGame.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L248), [`VFSHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.cpp#L132)).
    - **Загрузка defs и Lua.** `CGame::Load` вызывает `gamedata/defs.lua` в режиме `SPRING_VFS_MOD_BASE` (игра, затем base), проверяет наличие `UnitDefs`, `FeatureDefs`, `WeaponDefs`, `ArmorDefs`, `MoveDefs`; затем `LoadLua` создаёт `LuaRules` (split synced/unsynced), `LuaGaia` (если разрешена) и `LuaUI`. `CLuaRules` выполняет `LuaRules/main.lua` и `LuaRules/draw.lua`; `CLuaUI` выполняет `LuaUI/main.lua` или `luaui.lua`. `LuaRules`, `LuaUI` сами по себе не ищут файлы `Gadgets/`/`Widgets/` — это делают Lua-обработчики из `basecontent` ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356), [`LuaRules.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [`LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90)).
    - **Порядок и переопределения.** `AddArchiveWithDeps(root, false)` добавляет root первым и при `overwrite=false` не перезаписывает уже существующие имена; не полагайтесь на переопределение файлов между архивами одной секции. Подробнее о расхождении комментария в `LuaVFS.cpp` и фактическом порядке — в [load-order.md](load-order.md) и [archives.md](archives.md).

??? info "Источники и проверка достоверности"
    - Структура каталогов, секции VFS и порядок загрузки сверены по исходникам коммита `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`).
    - Каркас `examples/templates/minimal-game` проверен headless-запуском `2026.11.11` (см. `reports/runtime/minimal-game-headless.log` и [../getting-started/hello-world.md](../getting-started/hello-world.md)); визуальная отрисовка HUD в headless не проверялась.
    - Версия движка и закреплённый коммит: `2026.11.11`, `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/System/FileSystem/VFSModes.h L6`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSModes.h#L6)
    - [`rts/Lua/LuaVFS.cpp L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L85)
    - [`rts/Game/Game.cpp L356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356)

## Связанные материалы

- Подробная карта каталогов: [directory-layout.md](directory-layout.md)
- Порядок загрузки: [load-order.md](load-order.md)
- Имена и пути: [naming-rules.md](naming-rules.md)
- Форматы архивов и VFS: [archives.md](archives.md)
- Организация Lua-кода: [lua-code-organization.md](lua-code-organization.md)
- Ассеты: [assets-organization.md](assets-organization.md)
- Упаковка и распространение: [packaging-and-distribution.md](packaging-and-distribution.md)
- Шаблоны проектов: [templates.md](templates.md)
- Первый урок: [../getting-started/hello-world.md](../getting-started/hello-world.md)
- Справочник определений: [../definitions/index.md](../definitions/index.md)
- Справочник Lua API: [../lua-api/index.md](../lua-api/index.md) и [../lua/index.md](../lua/index.md)

## Следующий шаг

Изучите [раздел о Lua](../lua/index.md), чтобы перейти от структуры файлов к языку и окружениям, или сразу откройте [учебник по первому юниту](../tutorials/02-first-unit.md).

<div class="lesson-nav" markdown>

[← Установка и сборка](../installation/index.md){ .md-button }

[Далее: Lua →](../lua/index.md){ .md-button .md-button--primary .lesson-next }

</div>
