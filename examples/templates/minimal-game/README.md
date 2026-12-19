# minimal-game — минимальный шаблон игры Recoil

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
  Лог: [`reports/runtime/minimal-game-headless.log`](../../../reports/runtime/minimal-game-headless.log).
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

Связанные страницы документации: [hello-world](../../../docs/getting-started/hello-world.md),
[project-structure](../../../docs/project-structure/templates.md),
[Lua code organization](../../../docs/project-structure/lua-code-organization.md).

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
