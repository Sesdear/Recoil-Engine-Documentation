<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 02-minimal-game — минимальный игровой проект

**Каталог проекта:** [`examples/projects/02-minimal-game/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/02-minimal-game/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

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

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/minimal_match.lua`"

    ```lua
    -- Synced-гаджет проекта 02-minimal-game.
    -- Реализует простую логику матча без юнитов:
    --   * в GameStart выдаёт командам стартовые ресурсы и публикует правила матча;
    --   * в GameFrame отсчитывает MATCH_SECONDS и по истечении объявляет победителя
    --     (команду с максимальной суммой metal+energy; при равенстве — ничью);
    --   * завершает матч через Spring.GameOver(winningAllyTeamIDs).

    function gadget:GetInfo()
        return {
            name    = "Minimal Match",
            desc    = "Старт матча, таймер 60 секунд и объявление победителя/ничьей.",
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

    local LOG_TAG = "[02-minimal-game]"
    local MATCH_SECONDS = 60
    local START_METAL = 500
    local START_ENERGY = 500

    local matchEnded = false
    local lastSecondLogged = -1
    local PUBLIC = { public = true }

    local function IsGaia(teamID)
        return teamID == Spring.GetGaiaTeamID()
    end

    local function GiveStartingResources(teamID)
        Spring.SetTeamResource(teamID, "metal", START_METAL)
        Spring.SetTeamResource(teamID, "energy", START_ENERGY)
    end

    local function TeamScore(teamID)
        local metal = Spring.GetTeamResources(teamID, "metal") or 0
        local energy = Spring.GetTeamResources(teamID, "energy") or 0
        return metal + energy
    end

    local function FinishMatch()
        if matchEnded then
            return
        end
        matchEnded = true

        local bestScore = -1
        local bestTeam = nil
        local winners = {}
        local seenAllyTeams = {}

        for _, teamID in ipairs(Spring.GetTeamList()) do
            if not IsGaia(teamID) then
                local score = TeamScore(teamID)
                local allyTeamID = Spring.GetTeamAllyTeamID(teamID)

                if score > bestScore then
                    bestScore = score
                    bestTeam = teamID
                    winners = {}
                    seenAllyTeams = {}
                end

                if score == bestScore and allyTeamID ~= nil and not seenAllyTeams[allyTeamID] then
                    seenAllyTeams[allyTeamID] = true
                    winners[#winners + 1] = allyTeamID
                end
            end
        end

        local isDraw = (#winners ~= 1)
        local resultText
        if isDraw then
            resultText = "draw"
        else
            resultText = string.format("team %d wins", bestTeam or -1)
        end

        Spring.SetGameRulesParam("match_phase", "finished", PUBLIC)
        Spring.SetGameRulesParam("match_result", resultText, PUBLIC)
        Spring.Echo(string.format("%s match finished at %.1fs: %s (score=%.0f, allyTeams=%d)",
            LOG_TAG, Spring.GetGameSeconds() or 0, resultText, bestScore, #winners))

        Spring.GameOver(winners)
    end

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "minimal match gadget initialized")
    end

    function gadget:GameStart()
        matchEnded = false
        lastSecondLogged = -1

        Spring.SetGameRulesParam("match_time_limit", MATCH_SECONDS, PUBLIC)
        Spring.SetGameRulesParam("match_phase", "running", PUBLIC)
        Spring.SetGameRulesParam("match_result", "", PUBLIC)

        local teamCount = 0
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if not IsGaia(teamID) then
                teamCount = teamCount + 1
                GiveStartingResources(teamID)
            end
        end

        Spring.Echo(string.format("%s match started: %d team(s), limit=%ds, start metal=%d energy=%d",
            LOG_TAG, teamCount, MATCH_SECONDS, START_METAL, START_ENERGY))
    end

    function gadget:GameFrame(frame)
        if matchEnded then
            return
        end

        local elapsed = Spring.GetGameSeconds() or 0
        local remaining = math.max(0, MATCH_SECONDS - math.floor(elapsed))

        if remaining ~= lastSecondLogged and remaining % 10 == 0 then
            lastSecondLogged = remaining
            Spring.Echo(string.format("%s countdown: %ds", LOG_TAG, remaining))
        end

        if elapsed >= MATCH_SECONDS then
            FinishMatch()
        end
    end

    function gadget:Shutdown()
        Spring.Echo(LOG_TAG, "minimal match gadget shutdown")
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

??? example "`LuaUI/Widgets/minimal_match_hud.lua`"

    ```lua
    -- Unsynced HUD-виджет проекта 02-minimal-game.
    -- Показывает фазу матча, оставшееся время, ресурсы команды и результат.
    -- GameRulesParam доступны для чтения из LuaUI (Spring.GetGameRulesParam).

    function widget:GetInfo()
        return {
            name    = "Minimal Match HUD",
            desc    = "Фаза матча, таймер, ресурсы команды и итог.",
            author  = "Recoil Engine Documentation",
            date    = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer   = 0,
            enabled = true,
        }
    end

    local function FormatResource(current, storage, income)
        return string.format("%d/%d (+%.1f/s)",
            math.floor(current or 0),
            math.floor(storage or 0),
            income or 0)
    end

    function widget:Initialize()
        Spring.Echo("[02-minimal-game] HUD widget initialized")
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        local teamID = Spring.GetMyTeamID()
        local metal, mStorage, _, mIncome = Spring.GetTeamResources(teamID, "metal")
        local energy, eStorage, _, eIncome = Spring.GetTeamResources(teamID, "energy")
        local seconds = Spring.GetGameSeconds() or 0

        local phase = Spring.GetGameRulesParam("match_phase") or "waiting"
        local limit = Spring.GetGameRulesParam("match_time_limit") or 60
        local result = Spring.GetGameRulesParam("match_result") or ""
        local remaining = math.max(0, math.floor(limit - seconds))

        local title = string.format("Minimal Game Project  |  phase: %s  |  t = %ds", phase, math.floor(seconds))
        local timer = string.format("Time limit: %ds  (left: %ds)", limit, remaining)
        local eco = string.format("Metal: %s    Energy: %s",
            FormatResource(metal, mStorage, mIncome),
            FormatResource(energy, eStorage, eIncome))

        gl.Color(1.0, 1.0, 1.0, 0.95)
        gl.Text(title, viewSizeX * 0.5, 22, 17, "cs")

        gl.Color(0.75, 0.9, 1.0, 0.95)
        gl.Text(eco, viewSizeX * 0.5, 48, 15, "cs")
        gl.Text(timer, viewSizeX * 0.5, 70, 13, "cs")

        if phase == "finished" then
            gl.Color(1.0, 0.85, 0.35, 1.0)
            gl.Text("Match finished: " .. result, viewSizeX * 0.5, 98, 18, "cs")
        end

        gl.Color(0.85, 0.85, 0.85, 0.85)
        gl.Text("Юнитов нет: проект проверяет загрузку игры, гаджета, виджета и GameOver по таймеру.",
            viewSizeX * 0.5, viewSizeY - 24, 12, "cs")
    end

    function widget:Shutdown()
        Spring.Echo("[02-minimal-game] HUD widget shutdown")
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
    -- Метаданные игры 'Minimal Game Project' для Recoil Engine 2026.11.11.
    -- Обязательные теги modinfo.lua: name и modtype (ArchiveScanner.cpp).
    local modinfo = {
        name        = "Minimal Game Project",
        shortname   = "MINIG02",
        game        = "Minimal Game Project",
        shortgame   = "MINIG02",
        description = "Минимальная игра с логикой старта и победы по таймеру.",
        version     = "0.1.0",
        modtype     = 1, -- primary game; движок сам добавляет зависимость "Spring content v1"

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/minimal_match.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/LuaRules/Gadgets/minimal_match.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/LuaRules/main.lua)
    - [`LuaUI/Widgets/minimal_match_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/LuaUI/Widgets/minimal_match_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/README.md)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/gamedata/modrules.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/modinfo.lua)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/02-minimal-game/pack.sh)

<div class="lesson-nav" markdown>

[← 01-hello-world — проверка окружения и Hello World](01-hello-world.md){ .md-button }

[Далее: 03-first-unit — первый юнит →](03-first-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
