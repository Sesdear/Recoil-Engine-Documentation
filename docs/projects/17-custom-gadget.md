<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 17-custom-gadget — пользовательский Gadget и синхронизация состояния в UI

**Каталог проекта:** [`examples/projects/17-custom-gadget/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/17-custom-gadget/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): synced-гаджет считает события
`UnitCreated`/`UnitDestroyed` и состояние мира, передаёт его через
`SendToUnsynced` → `RecvFromSynced` в unsynced-гаджет, оттуда — в LuaUI
(`Script.LuaUI` и `Spring.SendLuaUIMsg` → `widget:RecvLuaMsg`) с резервным
каналом через публичные `GameRulesParams`.

## Назначение

- Показать структуру и жизненный цикл Gadget: `GetInfo()`, `Initialize()`,
  `GameStart()`, `GameFrame(frame)`, `UnitCreated`, `UnitDestroyed`,
  `UnitTaken`/`UnitGiven`, `Shutdown`.
- Продемонстрировать разделение synced/unsynced-кода в LuaRules
  (`gadgetHandler:IsSyncedCode()`), `SendToUnsynced`, `RecvFromSynced`.
- Показать передачу состояния в LuaUI тремя способами:
  1. unsynced-гаджет вызывает `Script.LuaUI.G17Update(...)` — глобальную
     функцию, зарегистрированную виджетом через `widgetHandler:RegisterGlobal`;
  2. `Spring.SendLuaUIMsg` → `widget:RecvLuaMsg(msg, playerID)`;
  3. чтение публичных `Spring.SetGameRulesParam`/`GetGameRulesParam` как
     резервный канал.
- Дать минимальную игровую сцену с юнитом `g17_scout` для наблюдения
  событий создания/уничтожения.

## Требования

- Recoil Engine `2026.11.11`, карта в `maps/`, полное имя игры —
  `Gadget State Demo 0.1.0`.
- `bash`, `zip`/`7z`, Python 3, `luac`.

## Структура

```text
17-custom-gadget/
├── modinfo.lua
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua
│   ├── sidedata.lua                # GadgetDemo, startUnit g17_scout
│   ├── unitdefs.lua                # g17_scout
│   └── weapondefs.lua              # noweapon
├── LuaRules/
│   ├── main.lua                    # synced entry (luagadgets/gadgets.lua)
│   ├── draw.lua                    # unsynced entry (тот же обработчик)
│   └── Gadgets/
│       ├── stats_synced.lua        # synced: счётчики + GameRulesParams + SendToUnsynced
│       └── stats_unsynced.lua      # unsynced: RecvFromSynced -> LuaUI
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── gadget_state_hud.lua    # HUD: Script.LuaUI/RecvLuaMsg/RulesParams
├── objects3d/g17_scout.s3o
├── unittextures/g17_unit.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

## Ресурсы и модели

`g17_scout.s3o` (куб 26×18×32) и `g17_unit.tga` генерируются из
`assets.json` скриптом `tools/generate_assets.py` по формату S3O
(`s3o.h`/`S3OParser.cpp`) и 32-битного TGA. Сторонние ассеты не используются.

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/17-custom-gadget.sdz
./pack.sh sd7        # dist/17-custom-gadget.sd7
```

```bash
cp dist/17-custom-gadget.sdz "$DATA_DIR/games/"
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         --game "Gadget State Demo 0.1.0" --map "<имя карты>"
```

Для наблюдения изменений можно дать команды `/cheat`, `/give g17_scout`,
`/destroy <unitID>` (см. `inventory/commands.json` / `docs/configuration/commands-synced.md`).

## Объяснение реализации

### Synced-гаджет `stats_synced.lua`

При загрузке проверяет `gadgetHandler:IsSyncedCode()`: в unsynced-окружении
возвращает `false`, поэтому активен только в synced LuaRules.

- `Initialize` публикует начальные `g17_units = 0`, `g17_created = 0`,
  `g17_destroyed = 0` через `Spring.SetGameRulesParam`.
- `GameStart`: если юнитов нет, на стартовой позиции каждой не-Gaia команды
  создаются два `g17_scout` (`Spring.CreateUnit`) и выдаётся по 600
  металла/энергии. Если `game_spawn.lua`/`sidedata` уже создал юнита,
  дополнительный спавн не выполняется.
- `UnitCreated` увеличивает `created`, пишет в `UnitRulesParams` (`g17_def`,
  `g17_created_frame`, `g17_team`) и вызывает `Publish`.
- `UnitDestroyed` увеличивает `destroyed` и вызывает `Publish`.
- `UnitTaken`/`UnitGiven` обновляют `g17_team` и публикуют состояние.
- `Publish(reason)` вызывает `Spring.SetGameRulesParam("g17_units"/"g17_created"/
  "g17_destroyed"/"g17_frame"/"g17_reason", ...)` и
  `SendToUnsynced("g17_stats", units, created, destroyed, frame, reason)`.
  `SendToUnsynced` в `2026.11.11` принимает `nil|boolean|number|string|table`
  (таблицы копируются с очисткой от функций/метатаблиц; см.
  `LuaHandleSynced.cpp`) и синхронно вызывает `RecvFromSynced` у unsynced
  handle.
- `GameFrame`: каждые 30 кадров публикует состояние (`tick`), каждые 300
  кадров пишет сводку в лог.

### Unsynced-гаджет `stats_unsynced.lua`

В synced-окружении возвращает `false`. В `RecvFromSynced(magic, units,
created, destroyed, frame, reason)` проверяет `magic == "g17_stats"`, затем:

1. если существует глобальная функция LuaUI `G17Update`
   (`if Script.LuaUI("G17Update") then ...`), вызывает
   `Script.LuaUI.G17Update(units, created, destroyed, frame, reason)`.
   В `rts/Lua/LuaHandleSynced.cpp` для unsynced LuaRules регистрируется
   `LuaInterCall::PushEntriesUnsynced` с целью `LuaUI` (в synced-окружении
   доступны только `LuaRules`/`LuaGaia`), поэтому вызов в LuaUI допустим
   только из unsynced-кода;
2. отправляет `Spring.SendLuaUIMsg("g17_stats:units:created:destroyed:frame:reason")`
   (без mode — всем; см. `LuaUnsyncedCtrl::SendLuaUIMsg`, допустимые режимы
   `"a"`/`"s"`);
3. возвращает `true`, завершая рассылку `gadgetHandler:RecvFromSynced`.

### Виджет `gadget_state_hud.lua`

- Определяет глобальную функцию `G17Update` и регистрирует её в
  `Initialize` через `widgetHandler:RegisterGlobal("G17Update", G17Update)`
  (в `Shutdown` — `DeregisterGlobal`).
- `RecvLuaMsg(msg, playerID)` разбирает строку
  `g17_stats:(%d+):(%d+):(%d+):(%d+):(.*)` и обновляет локальную таблицу
  `stats` (источник помечается `SendLuaUIMsg`).
- `DrawScreen` дополнительно читает публичные `Spring.GetGameRulesParam("g17_*")`,
  обновляя счётчики, если пришло значение (источник `GameRulesParam`), и
  рисует панель `gl.Rect`/`gl.Text` с числом юнитов, созданных/уничтоженных,
  последним событием и источником данных.

```mermaid
sequenceDiagram
  participant G as stats_synced.lua (synced)
  participant U as stats_unsynced.lua (unsynced)
  participant W as gadget_state_hud.lua (LuaUI)
  G->>G: UnitCreated / UnitDestroyed
  G->>G: SetGameRulesParam g17_*
  G->>U: SendToUnsynced("g17_stats", units, created, destroyed, frame, reason)
  U->>W: Script.LuaUI.G17Update(...)
  U->>W: SendLuaUIMsg("g17_stats:...")
  W->>W: RecvLuaMsg -> обновление stats
  W->>W: DrawScreen + fallback GetGameRulesParam
```

## Ожидаемый результат

- В `infolog.txt`: `[gadget-state] synced gadget initialized`,
  `[gadget-state] unsynced relay initialized`, `[gadget-state] HUD widget
  initialized`, строки `UnitCreated id=... def=g17_scout team=...`,
  `UnitDestroyed ...`, сводки `frame=... created=... destroyed=... units=...`.
- На старте — по два `g17_scout` на не-Gaia команду (если спавн не выполнен
  движком ранее) и по 600 металла/энергии.
- В левом верхнем углу — панель «Пользовательский Gadget — состояние»:
  текущее число юнитов, создано, уничтожено, последнее событие/кадр и
  источник данных (`Script.LuaUI`, `SendLuaUIMsg` или `GameRulesParam`).
- При `/destroy` выбранного юнита или создании нового счётчики и строка
  события обновляются; после выполнения команды `/cheat` + `/give g17_scout`
  число созданных и юнитов растёт.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/17-custom-gadget.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1);
- `assets.json` и генератор: созданы `g17_scout.s3o`, `g17_unit.tga`;
- `./pack.sh sdz` создал `dist/17-custom-gadget.sdz` (16 файлов, оба гаджета и
  виджет внутри);
- поведение `SendToUnsynced`/`RecvFromSynced` и допустимые типы аргументов
  проверены по `rts/Lua/LuaHandleSynced.cpp`; доступность `Script.LuaUI` в
  unsynced LuaRules — по `rts/Lua/LuaInterCall.cpp`; `widgetHandler:RegisterGlobal`
  и `widget:RecvLuaMsg` — по `LuaHandler/`/`LuaUI/widgets.lua`;
- факт синхронного вызова `RecvFromSynced` при `SendToUnsynced` — по исходнику
  `CSyncedLuaHandle::SendToUnsynced` (`ulh->RecvFromSynced(L, args)`).

Не проверялось: реальный запуск с картой, доставка `SendLuaUIMsg` между
клиентами/локальным UI, фактический вызов `Script.LuaUI.G17Update`, работа
`RegisterGlobal` в рантайме, отображение панели, счёт событий при стартовом
спавне движком.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/17-custom-gadget.sdz | head -40
```

## Ограничения и риски

- Счётчики `created`/`destroyed` учитывают все юниты, включая нанофреймы
  строящихся зданий (событие `UnitCreated` приходит при появлении каркаса).
- `SendLuaUIMsg` зависит от сетевого пути/режима; поэтому виджет всегда
  читает публичные `GameRulesParams` как запасной канал. `RecvLuaMsg`
  возвращает `false`, чтобы не блокировать другие виджеты.
- `Script.LuaUI` не возвращает значения из LuaUI (one-way XCall); для
  двустороннего обмена используйте `Spring.SendLuaRulesMsg` →
  `gadget:RecvLuaMsg`.
- `widgetHandler:RegisterGlobal` вызывается с проверкой наличия метода;
  если глобальная функция `G17Update` уже занята/зарезервирована, вызов
  вернёт `false` (обработчик не перезапишет существующий глобал).

## Источники

- [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp) — `SendToUnsynced`, `CUnsyncedLuaHandle::RecvFromSynced`, `PushEntriesUnsynced` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaInterCall.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp) — цели `Script.LuaRules`/`LuaGaia`/`LuaUI` по synced/unsynced (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaUnsyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp) — `SendLuaUIMsg` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp) — `SetGameRulesParam`, `SetUnitRulesParam`, `CreateUnit` (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua) — `RecvFromSynced`, загрузка гаджетов, `RegisterGlobal` (`VERIFIED_SOURCE`).
- [`cont/LuaUI/widgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua) — `RecvLuaMsg`, `RegisterGlobal`, `GameFrame` (`VERIFIED_SOURCE`).
- [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) — обзор каналов связи Wupget (`DOCUMENTED`).

См. также шаблон [minimal-game](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/README.md) и
[CLI движка](../getting-started/cli.md).

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/stats_synced.lua`"

    ```lua
    -- Synced-гаджет: ведёт счётчики юнитов и синхронизирует их в UI.
    -- Обмен в unsynced LuaRules: SendToUnsynced("g17_stats", ...).
    -- Публичные GameRulesParams (g17_*) служат резервным каналом для виджета.

    function gadget:GetInfo()
        return {
            name = "State Tracker (Synced)",
            desc = "Считает UnitCreated/UnitDestroyed и отправляет состояние в unsynced.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    if not gadgetHandler:IsSyncedCode() then
        return false
    end

    local LOG_TAG = "[gadget-state]"
    local stats = {
        created = 0,
        destroyed = 0,
        lastReason = "init",
    }

    local function Publish(reason)
        local frame = Spring.GetGameFrame() or 0
        local units = #Spring.GetAllUnits()
        stats.lastReason = reason or stats.lastReason

        Spring.SetGameRulesParam("g17_units", units)
        Spring.SetGameRulesParam("g17_created", stats.created)
        Spring.SetGameRulesParam("g17_destroyed", stats.destroyed)
        Spring.SetGameRulesParam("g17_frame", frame)
        Spring.SetGameRulesParam("g17_reason", stats.lastReason)

        SendToUnsynced("g17_stats", units, stats.created, stats.destroyed, frame, stats.lastReason)
    end

    local function Snap(x, z)
        return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
    end

    local function SpawnScoutsIfNeeded()
        if #Spring.GetAllUnits() > 0 then
            return
        end
        local gaiaTeam = Spring.GetGaiaTeamID()
        for _, teamID in ipairs(Spring.GetTeamList()) do
            if teamID ~= gaiaTeam then
                local x, _, z = Spring.GetTeamStartPosition(teamID)
                if x and z then
                    x, z = Snap(x, z)
                    local y = Spring.GetGroundHeight(x, z)
                    local a = Spring.CreateUnit("g17_scout", x, y, z, "east", teamID)
                    local b = Spring.CreateUnit("g17_scout", x + 64, y, z + 48, "east", teamID)
                    Spring.Echo(LOG_TAG, "spawned scouts", a, b, "for team", teamID)
                end
                Spring.SetTeamResource(teamID, "ms", 600)
                Spring.SetTeamResource(teamID, "m", 0)
                Spring.AddTeamResource(teamID, "m", 600)
                Spring.SetTeamResource(teamID, "es", 600)
                Spring.SetTeamResource(teamID, "e", 0)
                Spring.AddTeamResource(teamID, "e", 600)
            end
        end
    end

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "synced gadget initialized")
        Spring.SetGameRulesParam("g17_units", #Spring.GetAllUnits())
        Spring.SetGameRulesParam("g17_created", 0)
        Spring.SetGameRulesParam("g17_destroyed", 0)
    end

    function gadget:GameStart()
        SpawnScoutsIfNeeded()
        Publish("gamestart")
        Spring.Echo(LOG_TAG, "GameStart, units:", #Spring.GetAllUnits())
    end

    function gadget:GameFrame(frame)
        if frame % 30 == 0 then
            Publish("tick")
        end
        if frame % 300 == 0 then
            Spring.Echo(string.format("%s frame=%d created=%d destroyed=%d units=%d",
                LOG_TAG, frame, stats.created, stats.destroyed, #Spring.GetAllUnits()))
        end
    end

    function gadget:UnitCreated(unitID, unitDefID, unitTeam)
        stats.created = stats.created + 1
        local ud = UnitDefs[unitDefID]
        local defName = ud and (ud.name or "") or ""
        Spring.SetUnitRulesParam(unitID, "g17_def", defName, { allied = true })
        Spring.SetUnitRulesParam(unitID, "g17_created_frame", Spring.GetGameFrame(), { allied = true })
        Spring.SetUnitRulesParam(unitID, "g17_team", unitTeam, { allied = true })
        Publish("unit_created")
        Spring.Echo(string.format("%s UnitCreated id=%d def=%s team=%d",
            LOG_TAG, unitID, tostring(defName), unitTeam))
    end

    function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
        stats.destroyed = stats.destroyed + 1
        Publish("unit_destroyed")
        Spring.Echo(string.format("%s UnitDestroyed id=%d defID=%s team=%d",
            LOG_TAG, unitID, tostring(unitDefID), tostring(unitTeam)))
    end

    function gadget:UnitTaken(unitID, unitDefID, oldTeam, newTeam)
        Spring.SetUnitRulesParam(unitID, "g17_team", newTeam, { allied = true })
        Publish("unit_taken")
    end

    function gadget:UnitGiven(unitID, unitDefID, newTeam, oldTeam)
        Spring.SetUnitRulesParam(unitID, "g17_team", newTeam, { allied = true })
        Publish("unit_given")
    end

    function gadget:Shutdown()
        Spring.Echo(LOG_TAG, "synced gadget shutdown")
    end
    ```

??? example "`LuaRules/Gadgets/stats_unsynced.lua`"

    ```lua
    -- Unsynced-гаджет: принимает RecvFromSynced от synced-гаджета и передаёт
    -- состояние в LuaUI через Script.LuaUI (глобальная функция виджета) и
    -- SendLuaUIMsg -> widget:RecvLuaMsg.

    function gadget:GetInfo()
        return {
            name = "State Relay (Unsynced)",
            desc = "Ретранслирует RecvFromSynced в LuaUI.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    if gadgetHandler:IsSyncedCode() then
        return false
    end

    local LOG_TAG = "[gadget-state]"

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "unsynced relay initialized")
    end

    function gadget:RecvFromSynced(magic, units, created, destroyed, frame, reason)
        if magic ~= "g17_stats" then
            return false
        end

        if Script.LuaUI("G17Update") then
            Script.LuaUI.G17Update(units, created, destroyed, frame, reason)
        end

        Spring.SendLuaUIMsg(string.format("g17_stats:%d:%d:%d:%d:%s",
            tonumber(units) or 0, tonumber(created) or 0,
            tonumber(destroyed) or 0, tonumber(frame) or 0, tostring(reason or "")))
        return true
    end

    function gadget:Shutdown()
        Spring.Echo(LOG_TAG, "unsynced relay shutdown")
    end
    ```

??? example "`LuaRules/draw.lua`"

    ```lua
    -- Unsynced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/draw.lua).
    -- Обязательна для инициализации split-обработчика LuaRules.
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaRules/main.lua`"

    ```lua
    -- Synced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/main.lua).
    -- Обработчик гаджетов берём из basecontent (VFS.BASE -> springcontent.sdz).
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaUI/Widgets/gadget_state_hud.lua`"

    ```lua
    -- Виджет отображает состояние synced-гаджета. Получает данные:
    --   1) напрямую из unsynced LuaRules через Script.LuaUI -> глобальная G17Update;
    --   2) из RecvLuaMsg (SendLuaUIMsg из unsynced-гаджета);
    --   3) fallback: читает публичные GameRulesParams g17_*.

    function widget:GetInfo()
        return {
            name = "Gadget State HUD",
            desc = "Показывает счётчики UnitCreated/UnitDestroyed из synced-гаджета.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    local stats = {
        units = 0,
        created = 0,
        destroyed = 0,
        frame = 0,
        reason = "ожидание",
        source = "rulesparams",
    }

    local function ApplyStats(units, created, destroyed, frame, reason, source)
        stats.units = tonumber(units) or stats.units
        stats.created = tonumber(created) or stats.created
        stats.destroyed = tonumber(destroyed) or stats.destroyed
        stats.frame = tonumber(frame) or stats.frame
        stats.reason = tostring(reason or stats.reason)
        stats.source = source
    end

    function G17Update(units, created, destroyed, frame, reason)
        ApplyStats(units, created, destroyed, frame, reason, "Script.LuaUI")
    end

    function widget:Initialize()
        if widgetHandler.RegisterGlobal then
            widgetHandler:RegisterGlobal("G17Update", G17Update)
        end
        Spring.Echo("[gadget-state] HUD widget initialized")
    end

    function widget:RecvLuaMsg(msg, playerID)
        if type(msg) ~= "string" or msg:sub(1, 10) ~= "g17_stats:" then
            return false
        end
        local units, created, destroyed, frame, reason =
            msg:match("^g17_stats:(%-?%d+):(%-?%d+):(%-?%d+):(%-?%d+):(.*)$")
        if units then
            ApplyStats(units, created, destroyed, frame, reason, "SendLuaUIMsg")
        end
        return false
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        -- Fallback: публичные GameRulesParam доступны всегда.
        local units = Spring.GetGameRulesParam("g17_units")
        if type(units) == "number" then
            stats.units = units
            stats.created = Spring.GetGameRulesParam("g17_created") or stats.created
            stats.destroyed = Spring.GetGameRulesParam("g17_destroyed") or stats.destroyed
            stats.frame = Spring.GetGameRulesParam("g17_frame") or stats.frame
            stats.reason = tostring(Spring.GetGameRulesParam("g17_reason") or stats.reason)
            stats.source = "GameRulesParam"
        end

        local lines = {
            "Пользовательский Gadget — состояние",
            string.format("Юнитов сейчас: %d", stats.units),
            string.format("Создано (UnitCreated): %d", stats.created),
            string.format("Уничтожено (UnitDestroyed): %d", stats.destroyed),
            string.format("Последнее событие: %s (frame %d)", stats.reason, stats.frame),
            string.format("Источник данных: %s", stats.source),
            "Уничтожьте юнита командой /destroy или постройте нового.",
        }

        local x, y = 16, viewSizeY - 200
        gl.Color(0.03, 0.06, 0.04, 0.72)
        gl.Rect(x, y, x + 420, y + 184)
        gl.Color(0.45, 0.9, 0.55, 0.9)
        gl.Rect(x, y + 182, x + 420, y + 184)
        for i, line in ipairs(lines) do
            if i == 1 then
                gl.Color(0.7, 1.0, 0.75, 0.98)
            elseif i == #lines then
                gl.Color(0.65, 0.72, 0.68, 0.9)
            else
                gl.Color(0.92, 0.98, 0.93, 0.95)
            end
            gl.Text(line, x + 12, y + 166 - (i - 1) * 22, i == 1 and 15 or 13, "so")
        end
    end

    function widget:Shutdown()
        if widgetHandler.DeregisterGlobal then
            widgetHandler:DeregisterGlobal("G17Update")
        end
        Spring.Echo("[gadget-state] HUD widget shutdown")
    end
    ```

??? example "`LuaUI/main.lua`"

    ```lua
    --------------------------------------------------------------------------------
    -- Точка входа LuaUI шаблона RTS Starter.
    -- Адаптировано из RecoilExampleMod и basecontent:
    --   rts/Lua/LuaUI.cpp
    --   cont/base/springcontent/LuaHandler/handler.lua
    -- Виджеты находятся в LuaUI/Widgets/*.lua.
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

    VFS.Include("LuaHandler/Utilities/utils.lua", nil, VFS.DEF_MODE)
    include "LuaHandler/handler.lua"

    Spring.Log(LUA_NAME, "info", LUA_VERSION .. " (" .. _VERSION .. ")")
    ```

??? example "`gamedata/modrules.lua`"

    ```lua
    return {
        construction = {
            constructionDecay = false,
        },
    }
    ```

??? example "`gamedata/movedefs.lua`"

    ```lua
    return {
        {
            name = "ground_small",
            footprintx = 2,
            footprintz = 2,
            maxslope = 30,
            maxwaterdepth = 12,
            speedmodclass = 0,
            crushstrength = 0,
        },
    }
    ```

??? example "`gamedata/sidedata.lua`"

    ```lua
    return {
        {
            name = "GadgetDemo",
            startUnit = "g17_scout",
        },
    }
    ```

??? example "`gamedata/unitdefs.lua`"

    ```lua
    local unitDefs = {
        g17_scout = {
            name = "Gadget Scout",
            description = "Мобильный разведчик для наблюдения UnitCreated/UnitDestroyed.",
            objectname = "g17_scout.s3o",
            script = "none.lua",
            health = 260,
            metalcost = 60,
            energycost = 40,
            buildtime = 80,
            canmove = true,
            speed = 110,
            turnrate = 900,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = false,
            canguard = true,
            canpatrol = true,
            sightdistance = 600,
            collisionvolumescales = "26 18 32",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
        },
    }

    return unitDefs
    ```

??? example "`gamedata/weapondefs.lua`"

    ```lua
    return {
        noweapon = {
            weapontype = "Cannon",
            name = "No Weapon",
            range = 1,
            reloadtime = 1.0,
            damage = { default = 0 },
            weaponvelocity = 100,
            size = 1,
            rgbcolor = [[0.2 0.2 0.2]],
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    local modinfo = {
        name        = "Gadget State Demo",
        shortname   = "GSYNC",
        game        = "Gadget State Demo",
        shortgame   = "GSYNC",
        description = "Демо пользовательского gadget: synced-состояние, SendToUnsynced/RecvFromSynced и UI.",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/stats_synced.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaRules/Gadgets/stats_synced.lua)
    - [`LuaRules/Gadgets/stats_unsynced.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaRules/Gadgets/stats_unsynced.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaRules/main.lua)
    - [`LuaUI/Widgets/gadget_state_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaUI/Widgets/gadget_state_hud.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/gamedata/movedefs.lua)
    - [`gamedata/sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/gamedata/sidedata.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/modinfo.lua)
    - [`objects3d/g17_scout.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/objects3d/g17_scout.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/pack.sh)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/tools/generate_assets.py)
    - [`unittextures/g17_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/unittextures/g17_unit.tga)

<div class="lesson-nav" markdown>

[← 16-custom-widget — пользовательский LuaUI-виджет](16-custom-widget.md){ .md-button }

[Далее: 18-detection-system — система обнаружения →](18-detection-system.md){ .md-button .md-button--primary .lesson-next }

</div>
