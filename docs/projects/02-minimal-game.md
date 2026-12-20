<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 02-minimal-game — минимальный игровой проект

**Каталог проекта:** [`examples/projects/02-minimal-game/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/02-minimal-game/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`minimal_match.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/LuaRules/Gadgets/minimal_match.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/LuaRules/main.lua), [`minimal_match_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/LuaUI/Widgets/minimal_match_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/gamedata/modrules.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/modinfo.lua), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/pack.sh)

## Назначение

Самостоятельная минимальная игра без юнитов: корректный `modinfo.lua`,
synced-гаджет матча (`GameStart`, `GameFrame`, `GameOver`), HUD-виджет и
минимальные `gamedata/`. Демонстрирует:

- выдачу стартовых ресурсов командам;
- публикацию состояния матча через `GameRulesParam`;
- таймер матча (60 с) и определение победителя/ничьей по ресурсам;
- завершение матча через `Spring.GameOver(winningAllyTeamIDs)`.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/` (`.sd7`/`.sdz`/`.sdd`).
- Для запуска матча достаточно одной команды; при нескольких командах
  логика победы сравнивает их ресурсы (при равенстве объявляется ничья).
- Для упаковки: `zip` или `7z`.

## Структура

```text
02-minimal-game/
├── modinfo.lua                       # name/shortname/version/modtype=1/depend
├── pack.sh                           # упаковка в dist/02-minimal-game.sdz|.sd7
├── gamedata/
│   └── modrules.lua                  # минимальные правила (constructionDecay = false)
├── LuaRules/
│   ├── main.lua                      # synced entry -> LuaGadgets/gadgets.lua
│   ├── draw.lua                      # unsynced entry
│   └── Gadgets/
│       └── minimal_match.lua         # старт, таймер, победитель, GameOver
├── LuaUI/
│   ├── main.lua                      # entry -> LuaHandler/handler.lua
│   └── Widgets/
│       └── minimal_match_hud.lua     # HUD: фаза, таймер, ресурсы, итог
└── README.md
```

## Необходимые исходники и ресурсы

Собственных ассетов нет. `gamedata/unitdefs.lua`, `weapondefs.lua`,
`movedefs.lua`, `featuredefs.lua` намеренно не переопределяются: базовый
`springcontent.sdz` содержит `gamedata/defs.lua`, который вызывает
`LoadDefs('unitDefs')` и т. п. и получает пустые таблицы, если в игре нет
`units/`, `weapons/`, `features/` и `gamedata/moveinfo.tdf`. Игра при этом
загружается — юнитов в матче просто нет.

Если нужна игра с юнитами, начните с проекта `03-first-unit` или шаблона
`examples/templates/rts-starter`. Карта нужна обязательно: без неё движок не
сможет начать матч.

## Запуск и упаковка

```bash
cp -r examples/projects/02-minimal-game /path/to/engine/games/02-minimal-game.sdd

cd examples/projects/02-minimal-game
./pack.sh sdz   # dist/02-minimal-game.sdz
./pack.sh sd7   # dist/02-minimal-game.sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Minimal Game Project 0.1.0" --map "<имя карты>"
```

## Как это работает

- `LuaRules/Gadgets/minimal_match.lua`:
  - `GameStart`: выставляет `Spring.SetTeamResource(teamID, "metal"/"energy", 500)`
    каждой не-Gaia команде, публикует `match_time_limit = 60`,
    `match_phase = "running"`, `match_result = ""` через
    `Spring.SetGameRulesParam(name, value, { public = true })`.
  - `GameFrame(frame)`: каждую секунду проверяет
    `Spring.GetGameSeconds()`; при `>= 60` считает сумму `metal + energy`
    каждой команды через `Spring.GetTeamResources`, выбирает максимальную,
    берёт `Spring.GetTeamAllyTeamID(teamID)` и вызывает
    `Spring.GameOver(winners)`. Если лидирует несколько команд — список
    победителей содержит несколько ally-team ID, что по семантике
    `Spring.GameOver` означает ничью; при равенстве всех команд — ничья.
  - `Shutdown`: пишет сообщение в лог.
- `LuaUI/Widgets/minimal_match_hud.lua`: в `DrawScreen` читает
  `Spring.GetMyTeamID`, `Spring.GetTeamResources`, `Spring.GetGameSeconds`,
  `Spring.GetGameRulesParam("match_phase" / "match_time_limit" /
  "match_result")` и рисует HUD через `gl.Color` / `gl.Text`. GameRulesParam
  читаются из любого Lua-контекста (см. `LuaSyncedRead::GetGameRulesParam`).
- `gamedata/modrules.lua` переопределяет только `constructionDecay`.

## Ожидаемый результат

- В логе: `[02-minimal-game] match started: N team(s), limit=60s, ...`,
  периодические `countdown: 50s`, `40s`, ... и в конце
  `match finished at 60.0s: ...`.
- В HUD: заголовок с фазой и временем, ресурсы `Metal/Energy`, таймер, при
  завершении — строка `Match finished: draw` (или `team X wins`).
- После 60 с симуляции вызывается `Spring.GameOver(...)`, матч завершается.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/02-minimal-game.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис `.lua` (`luac -p`, Lua 5.4;
  Lua-5.1-совместимый код), сигнатуры `SetTeamResource`, `SetGameRulesParam`,
  `GetGameRulesParam`, `GameOver`, `GetTeamAllyTeamID` сверены с
  `inventory/lua-api.json` и `rts/Lua/LuaSyncedCtrl.cpp`,
  `rts/Lua/LuaSyncedRead.cpp`.
- **Упаковка проверена** (`./pack.sh sdz`, листинг корня архива); тестовый
  архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: нет карты/графического запуска, поэтому
  фактическое завершение матча и HUD не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
./pack.sh sdz
7z l dist/02-minimal-game.sdz | head -30
```

## Источники и связанные разделы

- [hello-world](../getting-started/hello-world.md)
- [Структура каталогов](../project-structure/directory-layout.md), [порядок загрузки](../project-structure/load-order.md)
- [LuaRules и Gadgets](../lua/luarules.md), [LuaUI и виджеты](../lua/luaui.md)
- [Spring.GameOver](../lua-api/synced-control/spring-01.md), [Spring.SetGameRulesParam](../lua-api/synced-control/spring-02.md), [Spring.GetGameRulesParam](../lua-api/synced-read/spring-02.md)

<div class="lesson-nav" markdown>

[← 01-hello-world — проверка окружения и Hello World](01-hello-world.md){ .md-button }

[Далее: 03-first-unit — первый юнит →](03-first-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
