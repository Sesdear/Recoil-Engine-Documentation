<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 17-custom-gadget — пользовательский Gadget и синхронизация состояния в UI

**Каталог проекта:** [`examples/projects/17-custom-gadget/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/17-custom-gadget/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`stats_synced.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaRules/Gadgets/stats_synced.lua), [`stats_unsynced.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaRules/Gadgets/stats_unsynced.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaRules/main.lua), [`gadget_state_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaUI/Widgets/gadget_state_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/README.md), [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/assets.json), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/gamedata/movedefs.lua), [`sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/gamedata/sidedata.lua), [`unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/gamedata/unitdefs.lua), [`weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/gamedata/weapondefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/modinfo.lua), [`g17_scout.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/objects3d/g17_scout.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/tools/generate_assets.py), [`g17_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/17-custom-gadget/unittextures/g17_unit.tga)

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

<div class="lesson-nav" markdown>

[← 16-custom-widget — пользовательский LuaUI-виджет](16-custom-widget.md){ .md-button }

[Далее: 18-detection-system — система обнаружения →](18-detection-system.md){ .md-button .md-button--primary .lesson-next }

</div>
