# Урок 01. Первая игра

**Цели:** понять минимальную структуру игры Recoil, научиться запускать шаблон `minimal-game`, читать `infolog.txt` и проверять загрузку Lua-окружений.  
**Статус:** шаблон `minimal-game` проверен headless smoke-тестом по [../getting-started/hello-world.md](../getting-started/hello-world.md) (`VERIFIED_RUNTIME` для загрузки Lua); инструкции этого урока в движке отдельно не перепроверялись (`PARTIAL`).

## Предварительные знания

- Базовый синтаксис Lua (таблицы, функции, `local`).
- Умение работать в терминале.
- Установленный движок `2026.11.11` (см. [../installation/index.md](../installation/index.md)) и хотя бы одна карта в `maps/`.

## Шаги

### 1. Возьмите минимальный шаблон

В репозитории документации уже есть готовый каркас: `examples/templates/minimal-game/` (README шаблона в репозитории документации: `examples/templates/minimal-game/README.md`). Его состав:

| Файл | Роль | Источник |
|---|---|---|
| `modinfo.lua` | имя, версия, `modtype = 1`, зависимости | [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L745) |
| `LuaRules/main.lua` | synced точка входа `LuaRules` | [`LuaRules.cpp#L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22) |
| `LuaRules/draw.lua` | unsynced точка входа `LuaRules` (обязательна) | [`LuaRules.cpp#L23`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L23) |
| `LuaRules/Gadgets/hello_world.lua` | пример гаджета | `cont/base/springcontent/LuaGadgets/gadgets.lua` |
| `LuaUI/main.lua` | точка входа LuaUI, подключает `LuaHandler` | [`LuaUI.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92) |
| `LuaUI/Widgets/hello_hud.lua` | пример HUD-виджета | `cont/base/springcontent/LuaHandler/handler.lua` |

Скопируйте его в каталог игр движка как `.sdd`:

```bash
cp -r examples/templates/minimal-game /path/to/engine-dir/games/minimal-game.sdd
```

`minimal-game` подключает `LuaHandler/handler.lua` для `LuaUI` и `LuaGadgets/gadgets.lua` для `LuaRules` — это менеджеры аддонов из basecontent, а не часть C++-ядра (`examples/templates/minimal-game/LuaRules/main.lua` и `examples/templates/minimal-game/LuaUI/main.lua`).

### 2. Проверьте `modinfo.lua`

```lua
-- modinfo.lua
local modinfo = {
    name        = "Minimal Recoil Game",
    shortname   = "MRG",
    description = "Минимальный шаблон игры",
    version     = "0.1.0",
    modtype     = 1, -- primary game
    depend      = { "Spring Cursors" },
}
return modinfo
```

Движок требует `name` и `modtype`; для primary/hidden игр автоматически добавляется зависимость `"Spring content v1"` (`springcontent.sdz`), откуда берутся базовые `gamedata/defs.lua`, `modrules.lua`, обработчики и `LuaIntro` ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L745); пример — `examples/templates/minimal-game/modinfo.lua`).

### 3. Запустите игру

```bash
cd /path/to/engine-dir
./spring --isolation --isolation-dir "$PWD" \
         --write-dir /tmp/opencode/recoil-wd \
         --game "Minimal Recoil Game 0.1.0" --map "<имя карты>"
```

- `--isolation --isolation-dir` ограничивает поиск игр/карт каталогом движка;
- `--write-dir` задаёт каталог для `infolog.txt`, настроек, скриншотов;
- имя игры — `name + " " + version` (`"Minimal Recoil Game 0.1.0"`), имя карты — её отображаемое имя (`mapinfo.lua`).
- Для запуска без графики используйте `spring-headless` (без OpenGL HUD) — подробнее [../multiplayer/dedicated-server.md](../multiplayer/dedicated-server.md).

### 4. Проверьте результат

В `infolog.txt` (и консоли) должны появиться строки:

- `LuaUI Entry Point: "LuaUI/main.lua"` или информация о загрузке `luaui.lua` ([`LuaUI.cpp#L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L96));
- `[minimal-game] synced gadget initialized`;
- `[minimal-game] GameStart, teams: ... units: 0`;
- периодические `[minimal-game] frame=... time=...s units=0`;
- сообщения `LuaUI v1.0` и загрузки виджета `Hello HUD` (при активном `LuaHandler`).

## Полный минимальный код (для справки)

`LuaRules/main.lua` и `LuaRules/draw.lua` (в шаблоне оба файла подключают один и тот же менеджер гаджетов):

```lua
VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
```

`LuaRules/Gadgets/hello_world.lua`:

```lua
function gadget:GetInfo()
    return {
        name    = "Hello World",
        desc    = "Печатает сообщения о старте и число юнитов",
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

function gadget:Initialize()
    Spring.Echo("[minimal-game] synced gadget initialized")
end

function gadget:GameStart()
    Spring.Echo("[minimal-game] GameStart, teams:", #Spring.GetTeamList(), "units:", #Spring.GetAllUnits())
end

function gadget:Shutdown()
    Spring.Echo("[minimal-game] synced gadget shutdown")
end
```

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| `loading failed`, LuaRules не запускается | отсутствует или пуст `LuaRules/draw.lua` | создайте непустой `draw.lua` ([`LuaHandleSynced.cpp#L2435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2435)) |
| LuaUI не загружается, нет виджетов | нет `luaui.lua`/`LuaUI/main.lua` в нужном VFS-режиме или ошибка в `main.lua` | проверьте `infolog.txt`, положите `LuaUI/main.lua` в игру ([`LuaUI.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92)) |
| игра не найдена | имя в `--game` не совпадает с `name + " " + version` | используйте точное имя или выберите в меню |
| карта не найдена | карта не в `maps/` или неверное отображаемое имя | проверьте `mapinfo.lua` карты / положите архив в `maps/` |

## Как проверить без движка

```bash
find examples/templates/minimal-game -name '*.lua' -print0 | xargs -0 -n1 luac -p
cd examples/templates/minimal-game && ./pack.sh sdz && 7z l dist/minimal-game.sdz | head
```

## Ссылки

- [../getting-started/hello-world.md](../getting-started/hello-world.md) — разбор шаблона и результаты headless-проверки.
- [../project-structure/templates.md](../project-structure/templates.md) · [../project-structure/lua-code-organization.md](../project-structure/lua-code-organization.md)
- [02-first-unit.md](02-first-unit.md) — следующий урок.
