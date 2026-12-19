# Hello World: первый минимальный проект

В этом руководстве используется готовый шаблон
[`minimal-game`](../project-structure/templates.md) (файлы —
`examples/templates/minimal-game`):
он содержит `modinfo.lua`, точки входа `LuaRules/main.lua` и
`LuaRules/draw.lua`, synced-гаджет `LuaRules/Gadgets/hello_world.lua`,
`LuaUI/main.lua` и HUD-виджет `LuaUI/Widgets/hello_hud.lua`.

> Важно: `LuaRules/main.lua` и `LuaUI/main.lua` — это **точки входа
> окружений**, а не сами гаджет/виджет. Движок загружает `main.lua`/
> `draw.lua` как код окружения; гаджеты и виджеты лежат в подкаталогах
> `Gadgets/` и `Widgets/` и подключаются обработчиками из basecontent.
> Подробности — в [lua-code-organization.md](../project-structure/lua-code-organization.md).

> Источники: `rts/Lua/LuaRules.cpp` L22-L65;
> `rts/Lua/LuaUI.cpp` L90-L95;
> `cont/base/springcontent/LuaGadgets/gadgets.lua` L26-L45, L145-L270;
> `cont/base/springcontent/LuaHandler/handler.lua` L232-L270;
> `doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md`
> L22-L45. `VERIFIED_SOURCE` / `DOCUMENTED`.

## 1. Подготовьте установку движка и карту

Нужны:

1. бинарник `spring` (или сборка) версии `2026.11.11`;
2. карта в `.sd7`/`.sdz`/`.sdd`, лежащая в `maps/` вашего data-dir;
3. шаблон `minimal-game`, скопированный в `games/` как `.sdd`.

```bash
# Из корня репозитория документации
cp -r examples/templates/minimal-game /path/to/engine/games/minimal-game.sdd
# Карту скопируйте в /path/to/engine/maps/MYMAP.sd7
```

Альтернатива — упаковать шаблон в архив:

```bash
cd examples/templates/minimal-game
./pack.sh sdz   # dist/minimal-game.sdz (ZIP)
./pack.sh sd7   # dist/minimal-game.sd7 (7z/LZMA, non-solid)
```

`pack.sh` проверен созданием обоих архивов; файлы в корне архива
(`modinfo.lua`, `LuaRules/`, `LuaUI/`, `gamedata/`) видны в листинге.
Упаковка использует `zip`/`7z` и не требует движка.

> Источники: `rts/System/FileSystem/ArchiveLoader.cpp` L20-L90 (`.sdz`/`.sd7`);
> `rts/System/FileSystem/Archives/DirArchive.cpp` L15-L50 (`.sdd`);
> `examples/templates/minimal-game/pack.sh`; результат проверки
> `./pack.sh sdz` / `./pack.sh sd7` — `VERIFIED_TEST` (только упаковка).

## 2. Запустите

```bash
cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Minimal Recoil Game 0.1.0" --map "<имя карты>"
```

Имя игры — это `name` + пробел + `version` из `modinfo.lua`
(`"Minimal Recoil Game"` + `"0.1.0"`). Имя карты — её отображаемое имя
(`mapinfo.lua`). Если `--game`/`--map` не указаны, откроется меню (в
headless — ошибка). `--write-dir` обязателен, если каталог установки не
доступен на запись; в portable-установке рядом с бинарником уже есть
`springsettings.cfg` и `libunitsync.so`, поэтому каталог установки может
стать write-dir автоматически.

> Источники: `rts/System/SpringApp.cpp` L719-L735;
> `rts/System/FileSystem/DataDirLocater.cpp` L391-L444, L520-L545;
> `rts/System/FileSystem/ArchiveScanner.cpp` L129-L200.
> `VERIFIED_SOURCE`.

## 3. Что должно произойти

В `infolog.txt` (в write dir) и консоли:

- `LuaUI Entry Point: "LuaUI/main.lua"` и/или загрузка через
  `luaui.lua`, если он есть в `VFS.ZIP`/devmode;
- загрузка гаджета `Hello World` обработчиком `LuaGadgets/gadgets.lua`;
- сообщение `[minimal-game] synced gadget initialized`;
- `[minimal-game] GameStart, teams: ... units: ...`;
- каждые 300 кадров (10 с симуляции) строка
  `[minimal-game] frame=... time=...s units=...`;
- в HUD сверху — строка `[minimal-game] t=... metal=... energy=...`.

`world`-сцена может быть пуста по юнитам (в шаблоне нет unit defs): это
нормально для проверки загрузки Lua-окружений. Для игры с юнитами см.
[`rts-starter`](../project-structure/templates.md) (папка
`examples/templates/rts-starter`).

> Источники: `cont/base/springcontent/LuaGadgets/gadgets.lua` L145-L270;
> `cont/base/springcontent/LuaHandler/handler.lua` L232-L270;
> `rts/Lua/LuaUI.cpp` L90-L115; `examples/templates/minimal-game/README.md`.
> `VERIFIED_RUNTIME` (headless 2026.11.11, 2026-12-19): шаблон
> `minimal-game` запущен через `scripts/run_runtime_smoke.py` с генератором
> пустой карты (`InitBlank=1`); подтверждены инициализация гаджета,
> `GameStart`, HUD-виджет и `GameFrame=0` (лог:
> `reports/runtime/minimal-game-headless.log`). OpenGL-отрисовка HUD в
> headless не выполняется; синтаксис и упаковка проверены (`VERIFIED_TEST`).

## 4. Разбор файлов шаблона

### `modinfo.lua`

```lua
local modinfo = {
    name      = "Minimal Recoil Game",
    shortname = "MRG",
    version   = "0.1.0",
    modtype   = 1,
    depend    = { "Spring Cursors" },
}
return modinfo
```

`ArchiveScanner` требует `name` и `modtype` (`IsValid`); `modtype = 1` —
primary game. Для primary/hidden игры движок автоматически добавляет
зависимость `Spring content v1` (`springcontent.sdz`), откуда берутся
базовые `gamedata/defs.lua`, `modrules.lua`, обработчики и `LuaIntro`.

> Источники: `rts/System/FileSystem/ArchiveScanner.cpp` L74-L87, L221-L247,
> L795-L805; `examples/templates/minimal-game/modinfo.lua` (файл примера).
> `VERIFIED_SOURCE`.

### `LuaRules/main.lua` и `LuaRules/draw.lua`

Оба файла подключают стандартный обработчик гаджетов:

```lua
VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
```

`LuaRules/main.lua` — synced-окружение, `draw.lua` — unsynced. Обработчик
сканирует `LuaRules/Gadgets/*.lua` и вызывает у каждого гаджета
`GetInfo()`, `Initialize()` и call-ins. Без `draw.lua`
`CSplitLuaHandle::Init` не завершит инициализацию (вернёт ошибку).

> Источники: `rts/Lua/LuaRules.cpp` L22-L65;
> `rts/Lua/LuaHandleSynced.cpp` L2405-L2475;
> `cont/base/springcontent/LuaGadgets/gadgets.lua` L26-L45, L145-L180.
> `VERIFIED_SOURCE`.

### Гаджет `LuaRules/Gadgets/hello_world.lua`

```lua
function gadget:GetInfo()
    return {
        name = "Hello World",
        desc = "Печатает сообщения...",
        layer = 0,
        enabled = true,
        -- author, date, license
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

function gadget:GameFrame(frame)
    if frame % (30 * 10) == 0 then
        Spring.Echo(..., Spring.GetGameSeconds())
    end
end
```

`FinalizeGadget` читает поля `name`, `desc`, `author`, `license`,
`layer`, `enabled` (именно `desc`, а не `description`). Возврат `false` на
верхнем уровне скрипта в unsynced-окружении означает «тихо не загружать».

> Источники: `cont/base/springcontent/LuaGadgets/gadgets.lua` L197-L270,
> L352-L380; `rts/Lua/LuaHandle.cpp` (call-ins `GameFrame`/`GameStart`);
> `inventory/callins.json` (`Callins:GameFrame`, `Callins:GameStart`).
> `VERIFIED_SOURCE`.

### `LuaUI/main.lua` и виджет

`LuaUI/main.lua` задаёт `LUA_NAME`, `LUA_DIRNAME`, `LUA_VERSION`, режим
`VFS.DEF_MODE = VFS.RAW_FIRST`, подключает `LuaHandler/Utilities/utils.lua`
и `LuaHandler/handler.lua`. Обработчик сканирует `LuaUI/Widgets/*.lua` и
поддерживает перезагрузку/включение/выключение виджетов.

Виджет `LuaUI/Widgets/hello_hud.lua` реализует `widget:GetInfo()` и
`widget:DrawScreen(viewSizeX, viewSizeY)`. Внутри используются
`Spring.GetMyTeamID()`, `Spring.GetTeamResources(teamID, "metal"/"energy")`,
`Spring.GetGameSeconds()`, `gl.Color` и `gl.Text(text, x, y, size, "cs")`
(опции `c` — центр по X, `s` — тень).

> Источники: `rts/Lua/LuaUI.cpp` L74-L140;
> `cont/base/springcontent/LuaHandler/handler.lua`, `config.lua` L35-L60;
> `rts/Lua/LuaSyncedRead.cpp` L1833-L1870 (`GetTeamResources`);
> `rts/Lua/LuaOpenGL.cpp` L1565-L1675 (`gl.Text`), L3143-L3185 (`gl.Color`);
> `rts/Lua/LuaHandle.cpp` L3108-L3125 (`DrawScreen`).
> `VERIFIED_SOURCE`.

## 5. Следующие шаги

- Добавить определения юнитов: см. [rts-starter](../project-structure/templates.md)
  и [../definitions/index.md](../definitions/index.md).
- Настроить редактор: [editor-setup.md](editor-setup.md).
- Изучить VFS и упаковку: [../project-structure/archives.md](../project-structure/archives.md),
  [../project-structure/packaging-and-distribution.md](../project-structure/packaging-and-distribution.md).

## Статус проверки

`VERIFIED_RUNTIME`: шаблон `minimal-game` успешно загружен и запущен в
`spring-headless` 2026.11.11 с встроенной пустой картой (подтверждены
`synced gadget initialized`, `GameStart`, `LuaUI widget initialized`,
`frame=0`; см. `reports/runtime/minimal-game-headless.log`). Синтаксис Lua
проверен `luac -p`, упаковка `.sdz`/`.sd7` проверена, структура и имена API
сверены с исходниками (`VERIFIED_SOURCE`/`VERIFIED_TEST`). Визуальная
отрисовка HUD в headless-режиме не проверялась.

> Источники: `examples/templates/minimal-game/README.md`;
> `inventory/runtime/help.txt`; исходники, перечисленные выше.
> `VERIFIED_SOURCE` / `VERIFIED_TEST` (синтаксис/упаковка) /
> `VERIFIED_RUNTIME` (headless-запуск).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`rts/Lua/LuaRules.cpp L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22)
- [`rts/Lua/LuaUI.cpp L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90)
- [`cont/base/springcontent/LuaGadgets/gadgets.lua L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26)
- [`cont/base/springcontent/LuaHandler/handler.lua L232`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L232)
- [`rts/System/FileSystem/ArchiveLoader.cpp L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L20)
- [`rts/System/FileSystem/Archives/DirArchive.cpp L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/DirArchive.cpp#L15)
- [`rts/System/SpringApp.cpp L719`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L719)
- [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)
- [`rts/System/FileSystem/ArchiveScanner.cpp L129`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L129)
- [`rts/Lua/LuaHandleSynced.cpp L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405)
- [`rts/Lua/LuaHandle.cpp L3108`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3108)
- [`rts/Lua/LuaSyncedRead.cpp L1833`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833)
- [`rts/Lua/LuaOpenGL.cpp L1565`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1565)
