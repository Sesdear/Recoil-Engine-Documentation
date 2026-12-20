# Миссии, кампании, сохранения и демо

Страница объясняет, как в Recoil Engine `2026.11.11` организовать миссии и кампании в Lua (нативной системы миссий/целей/триггеров нет), чем отличаются сохранения `.ssf` и `.slsf`, как работают `Callins:Save`/`Load`, `GameLoaded` и демо-реплеи. Практические примеры каркаса миссии и сохранения состояния идут первыми, C++-устройство форматов и источники — в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) для сохранений `.ssf`/`.slsf`, `Callins:Save`/`Load`, `GameLoaded` и демо. Нативной системы миссий/кампаний/целей/триггеров **нет** — `UNSUPPORTED`; ниже описан проверенный Lua-паттерн (`EXPERIMENTAL`, примеры не запускались).

## Миссии и кампании

В движке нет:

- объектов «миссия», «кампания», «цель», «триггер», «брифинг»;
- нативного API `Spring.StartMission`/`Spring.SetObjective` (отсутствуют);
- нативного сохранения прогресса кампании между играми (мета-прогресс храните в Lua-файлах/`VFS`/внешнем лобби; движок сохраняет только состояние текущей игры).

Реализация миссии/кампании строится в `LuaRules`:

| Задача | Инструмент | Статус |
|---|---|---|
| Состояние миссии (фаза, счётчики, цели) | Lua-таблица в `LuaRules` + `GameRulesParam`/`TeamRulesParam` для UI и внешних AI | `VERIFIED_SOURCE` (примитивы) |
| Спавн юнитов/зданий по сценарию | `Spring.CreateUnit(unitDefName, x, y, z, facing, teamID)` + `Spring.GiveOrderToUnit` | `VERIFIED_SOURCE` |
| Скрытые зоны/триггеры | `GameFrame` + `Spring.GetUnitsInCylinder/Rectangle/Sphere`, `Spring.GetUnitPosition`, `Spring.IsUnitInLos`/`GetUnitLosState` | `VERIFIED_SOURCE` |
| Диалоги/брифинги | `LuaUI` (unsynced) + `GameRulesParam`/`SendLuaUIMsg` | `VERIFIED_SOURCE` (механизм сообщений), UI рисуется модом |
| Завершение миссии | `Spring.GameOver({ winningAllyTeams })` (AllyTeamID!) либо свои `RulesParam` и `Spring.KillTeam` | `VERIFIED_SOURCE` |
| Сохранение/загрузка прогресса | `.ssf` (автоматически сериализует `LuaRules` state) или `.slsf` + `Callins:Save`/`Load` | `VERIFIED_SOURCE` |
| Нативные цели/триггеры/кампании | **Нет** | `UNSUPPORTED` |

```mermaid
flowchart TD
    START["GameStart / Initialize"] --> INIT["Загрузить сценарий миссии:<br/>юниты, цели, стартовые параметры"]
    INIT --> LOOP["GameFrame (троттлинг)"]
    LOOP --> CHECK["Проверка триггеров/целей:<br/>GetUnitsInCylinder, GetUnitPosition,<br/>RulesParams, UnitDestroyed"]
    CHECK -->|цель выполнена| NEXT["Следующая фаза / RulesParam"]
    CHECK -->|провал| FAIL["KillTeam / GameOver"]
    CHECK -->|победа| WIN["GameOver(winners)"]
    NEXT --> SAVE["/save name.ssf или /luasave name.slsf"]
    SAVE --> RESTORE["GameLoaded (.ssf) или Load(zip) (.slsf)"]
    RESTORE --> LOOP
```

### Пример каркаса миссии

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
local WINNER_ALLYTEAM = 0   -- AllyTeamID игрока/победителя (задайте под свою миссию)
local mission = {
    phase = "destroy_radar",
    objectives = {
        destroy_radar = { done = false, targetDef = "radar" },
    },
}

local function publicState()
    local obj = mission.objectives[mission.phase]
    Spring.SetGameRulesParam("mission_phase", mission.phase)
    Spring.SetGameRulesParam("mission_done", (obj and obj.done) and 1 or 0)
end

function Initialize()
    publicState()
end

local function checkObjectives()
    local obj = mission.objectives[mission.phase]
    if not obj or obj.done then return end
    -- Пример: цель «уничтожить все радары врага» через подсчёт юнитов по def.
    -- В реальной миссии лучше отслеживать UnitDestroyed/UnitCreated.
    local remaining = 0
    for _, unitID in ipairs(Spring.GetAllUnits()) do
        local defID = Spring.GetUnitDefID(unitID)
        if defID and UnitDefs[defID].name == obj.targetDef then
            remaining = remaining + 1
        end
    end
    if remaining == 0 then
        obj.done = true
        publicState()
        if mission.phase == "destroy_radar" then
            mission.phase = "complete"
            publicState()
            Spring.GameOver({ WINNER_ALLYTEAM })
        end
    end
end

function GameFrame(frame)
    if frame % 30 ~= 0 then return end   -- раз в секунду
    checkObjectives()
end
```

> В примере `Spring.GetAllUnits()` вызывается каждую секунду — для больших миссий кэшируйте списки по событиям `UnitCreated`/`UnitDestroyed`. Для победы нужен именно `AllyTeamID` (а не `TeamID`); в примере используется заранее заданный `WINNER_ALLYTEAM = 0` ([`LuaSyncedRead.cpp#L4130-L4145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4130-L4145), [`LuaHandle.cpp#L792-L815`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L792-L815), `VERIFIED_SOURCE`).

## Сохранения игры

### Команды и выбор формата

- `/save <name> [-y]` — сохраняет в `Saves/<name>.ssf` (нативный формат Creg); `/luasave <name> [-y]` — в `Saves/<name>.slsf` (старый Lua-формат). Обе команды — unsynced `ActionExecutor` ([`UnsyncedGameCommands.cpp#L3762-L3786`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L3762-L3786), [`UnsyncedGameCommands.cpp#L4258-L4259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L4258-L4259), `VERIFIED_SOURCE`).
- `-y` разрешает перезапись существующего файла; без него `ILoadSaveHandler::CreateSave` предупреждает и не перезаписывает ([`LoadSaveHandler.cpp#L27-L43`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LoadSaveHandler.cpp#L27-L43), `VERIFIED_SOURCE`).
- `CGame::Save(fileName, args)` только заполняет `globalSaveFileData`; фактическая запись выполняется в начале следующей итерации главного цикла `SpringApp::Run` через `ILoadSaveHandler::CreateSave` ([`Game.cpp#L2189-L2194`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2189-L2194), [`SpringApp.cpp#L932-L937`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L932-L937), `VERIFIED_SOURCE`).
- Формат выбирается по расширению: `.ssf` → `CCregLoadSaveHandler`, `.slsf` → `CLuaLoadSaveHandler`, иначе `DummyLoadSaveHandler` с предупреждением ([`LoadSaveHandler.cpp#L13-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LoadSaveHandler.cpp#L13-L24), `VERIFIED_SOURCE`).
- Выход из игры с сохранением (`QuitBox`) вызывает `game->Save("Saves/<time>_<mod>_<map>.ssf", "")` ([`rts/Game/UI/QuitBox.cpp#L333-L339`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/QuitBox.cpp#L333-L339), `VERIFIED_SOURCE`).
- Загрузка: стартовый скрипт с `SaveFile=save.ssf` ([`ClientSetup.cpp#L78`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L78), [`doc/StartScriptFormat.txt#L36`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/StartScriptFormat.txt#L36), `VERIFIED_SOURCE`); `CPreGame::LoadSaveFile` создаёт нужный handler, проверяет `LoadGameStartInfo(save) || LoadBadSaves` и передаёт сохранённый setup-скрипт в `StartServer` ([`PreGame.cpp#L124-L138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L124-L138), `VERIFIED_SOURCE`). `LoadBadSaves` — конфиг, default `false` ([`PreGame.cpp#L64`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L64), `VERIFIED_SOURCE`).

### Краткое сравнение `.ssf` и `.slsf`

| Аспект | `.ssf` (`CCregLoadSaveHandler`) | `.slsf` (`CLuaLoadSaveHandler`) |
|---|---|---|
| Команда | `/save <name>` | `/luasave <name>` |
| Что сохраняется | Полный `creg`-снимок C++-симуляции + Lua-состояние `LuaRules`/`LuaGaia` + AI data + heightmap | Только setup-скрипт, AI data, heightmap и то, что Lua запишет через `Callins:Save(zip)` |
| Проверка версии движка | Проверяет `SaveVersion::GetSync()`; несовпадение → загрузка только с `LoadBadSaves=1` | Версию не проверяет |
| Lua `LuaRules`/`LuaGaia` | Полное Lua-состояние через `creg::SerializeLuaState` | Только данные, записанные `Save(zip)`; `Load(zipReader)` восстанавливает |
| Lua `LuaUI` | Состояние UI не сохраняется | `Save` для LuaUI не вызывается |
| Загрузка | `GameLoaded` (не `GameStart`) после `LoadGame` | `GameStart` + `Callins:Load(zipReader)`; `GameLoaded` не вызывается |

Подробные составные части снимка (CSim components, `CGameStateCollector`, LuaZip, формат heightmap) — в закрытом блоке [«Внутреннее устройство движка (C++)»](#технические-подробности).

> **Важно:** `Callins:GameLoaded` вызывается только при загрузке нативного `.ssf` (и заменяет `GameStart`); для `.slsf` используется `GameStart` + `Callins:Load` ([`LuaHandle.cpp#L770-L776`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L770-L776), `VERIFIED_SOURCE`). Не выполняйте в `GameLoaded` повторную инициализацию, которая уже восстановлена из снимка `.ssf`.
>
> В `.ssf` сохраняется полное Lua-состояние `LuaRules`/`LuaGaia` через `creg::SerializeLuaState`; `Script.GetRegistry()`/`Script.GetGlobal()` доступны только при `devMode` и **не** являются API для сохранения ([`LuaHandle.cpp#L4651-L4672`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4651-L4672), `VERIFIED_SOURCE`).

### LuaZip: `Callins:Save` и `Callins:Load`

В `.slsf` движок передаёт в `Callins:Save(zip)` объект-писатель `LuaZipFileWriter` (userdata), а в `Callins:Load(zipReader)` — `LuaZipFileReader` ([`LuaHandle.cpp#L667-L683`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L667-L683), [`LuaHandle.cpp#L2569-L2592`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2569-L2592), `VERIFIED_SOURCE`).

| Метод | Поведение | Источник |
|---|---|---|
| `zip:open(name)` (writer) | Открывает новый файл внутри архива; предыдущий открытый файл закрывается; возвращает `true` или `false, err` | [`LuaZip.cpp#L187-L200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L187-L200) |
| `zip:write(...)` (writer) | Пишет строки/числа (как `io.write`, через `luaL_checklstring`); возвращает `true` или `false, err` | [`LuaZip.cpp#L203-L224`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L203-L224) |
| `zip:close()` (writer) | Закрывает архив (`zipClose`); для переданного движком userdata `dontClose=true` — no-op, закрывает движок | [`LuaZip.cpp#L125-L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L125-L157), [`LuaZip.cpp#L173-L184`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L173-L184) |
| `zip:open(name)` (reader) | Извлекает файл из архива в поток; возвращает `true` или `false, err` | [`LuaZip.cpp#L344-L360`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L344-L360) |
| `zip:read(n)` / `zip:read("*a")` | Читает `n` байт или весь файл; `*l`/`*n` **не поддерживаются**, `read()` без аргументов — ошибка | [`LuaZip.cpp#L393-L453`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L393-L453) |
| `zip:close()` (reader) | Освобождает поток/архив (для переданного движком `dontClose=true` — только поток) | [`LuaZip.cpp#L326-L341`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L326-L341) |

Прямое создание writer/reader из Lua (`CreateZipFileWriter` и т. п.) в unsynced-контекстах отключено/закомментировано ([`LuaZip.cpp#L70-L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L70-L86), `VERIFIED_SOURCE`); используйте userdata, переданный в `Save`/`Load`.

Пример сохранения состояния миссии в `.slsf`:

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
-- Сериализация простого Lua-состояния в текстовый формат без внешних JSON-библиотек.
local function serializeValue(v)
    local t = type(v)
    if t == "number" or t == "boolean" then
        return tostring(v)
    elseif t == "string" then
        return string.format("%q", v)
    else
        return "nil"
    end
end

function Save(zip)
    local ok, err = zip:open("mission_state.txt")
    if not ok then
        Spring.Echo("Save failed: " .. tostring(err))
        return
    end
    zip:write("phase=", serializeValue(mission.phase), "\n")
    for k, obj in pairs(mission.objectives) do
        zip:write("objective:", k, "=", obj.done and "1" or "0", "\n")
    end
end

function Load(zipReader)
    if not zipReader:open("mission_state.txt") then
        return -- файла нет (например, сохранение сделано другим модом)
    end
    local data = zipReader:read("*a")
    for line in data:gmatch("[^\r\n]+") do
        local key, value = line:match("^([^=]+)=(.*)$")
        if key == "phase" then
            mission.phase = value:gsub('^"', ''):gsub('"$', '')
        elseif key:match("^objective:") then
            local name = key:match("^objective:(.+)$")
            local obj = mission.objectives[name]
            if obj then obj.done = (value == "1") end
        end
    end
    publicState()
end
```

Учтите: `Save`/`Load` — глобальные call-in'ы, а не `gadget:Save` (если вы используете gadget-фреймворк, проверьте, как он оборачивает call-in'ы; в базовых гаджетах `function gadget:Save(zip)`). В `.ssf` Lua-состояние сохраняется автоматически, но ваш `Callins:Save` в `.ssf` не вызывается (он относится к `CLuaLoadSaveHandler`), поэтому для поддержки обоих форматов храните состояние в Lua-таблицах и пишите `Save`/`Load` для `.slsf`.

## Демо (реплеи)

- Запись/чтение выполняют `CDemoRecorder`/`CDemoReader` ([`DemoRecorder.h#L16-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.h#L16-L70), [`DemoReader.h#L16-L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.h#L16-L75), `VERIFIED_SOURCE`):
  - демо содержит заголовок с версией/статистикой, setup-скрипт, поток пакетов (`SaveToDemo`) и статистику игроков/команд + список победителей (`SetWinningAllyTeams`, `WriteWinnerList`);
  - расширение по умолчанию — `sdfz`; конфиг `DemoFileExtension` принимает список через запятую: первое используется при записи, все — при загрузке (например, `barreplay,sdfz`) ([`DemoFileExtension.cpp#L19-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp#L19-L50), `VERIFIED_SOURCE`);
  - `CDemoReader` проверяет magic/версию/размеры структур и строку версии движка (для release-сборок); `DisableDemoVersionCheck` (default `false`) позволяет открыть несовместимое демо с предупреждением/риском ([`DemoReader.cpp#L12`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L12), [`DemoReader.cpp#L28-L81`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L28-L81), `VERIFIED_SOURCE`).
- Стартовый скрипт: `RecordDemo=1` (default `1` в `GameSetup.cpp#L633`), `DemoFile=demo.sdfz` для воспроизведения, `DemoFromDemo` (default `false`) — записывать демо при просмотре ([`GameSetup.cpp#L633`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L633), [`PreGame.cpp#L63`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L63), [`doc/StartScriptFormat.txt#L35-L37`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/StartScriptFormat.txt#L35-L37), `VERIFIED_SOURCE`).
- Сервер: `ServerRecordDemos` по умолчанию `false` (для dedicated — `true`), при включении создаёт `CDemoRecorder` и пишет setup-пакеты ([`GameServer.cpp#L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L75), [`GameServer.cpp#L271-L275`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L271-L275), `VERIFIED_SOURCE`).
- Lua: единственное связанное поле — `Game.demoPlayName` (базовое имя воспроизводимого демо или `nil`) ([`LuaConstGame.cpp#L65-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L65-L69), `VERIFIED_SOURCE`). Lua API для записи/чтения/управления демо **нет** — `UNSUPPORTED`.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `/save <name>` / `/luasave <name>` | команда | — | Сохранить `.ssf` / `.slsf` в `Saves/` | `/save mission1` |
| `-y` | флаг | — | Разрешить перезапись файла | `/save mission1 -y` |
| `SaveFile` (стартовый скрипт) | string | — | Файл сохранения для загрузки | `SaveFile=mission1.ssf` |
| `LoadBadSaves` (конфиг) | bool | `false` | Разрешить загрузку `.ssf` с несовместимой sync-версией | `LoadBadSaves = 1` |
| `RecordDemo` | int/bool | `1` | Записывать демо | `RecordDemo=1` |
| `DemoFile` | string | — | Имя демо для воспроизведения | `DemoFile=demo.sdfz` |
| `DemoFromDemo` | bool | `false` | Записывать демо при просмотре | `DemoFromDemo=1` |
| `ServerRecordDemos` (конфиг) | bool | `false` (dedicated `true`) | Запись демо сервером | `ServerRecordDemos = 1` |
| `DemoFileExtension` (конфиг) | string | `sdfz` | Список расширений через запятую; первое — для записи | `barreplay,sdfz` |
| `DisableDemoVersionCheck` (конфиг) | bool | `false` | Отключить проверку версии демо | `DisableDemoVersionCheck = 1` |
| `Game.demoPlayName` | string/nil | — | Базовое имя воспроизводимого демо | `local demo = Game.demoPlayName` |
| `Save(zip)` / `Load(zipReader)` | call-in | — | Сериализация/восстановление Lua-состояния в `.slsf` | `function Save(zip) ... end` |

## Проверка в игре

1. Запустите локальный матч с миссионным гаджетом из примера; проверьте `infolog.txt` на ошибки Lua и появление `GameRulesParam` `mission_phase`/`mission_done` (через тестовый вывод).
2. Уничтожьте все целевые юниты и убедитесь, что `checkObjectives` переводит фазу в `complete` и вызывает `Spring.GameOver({ WINNER_ALLYTEAM })` — появится экран завершения.
3. Выполните `/save test1` и проверьте файл `Saves/test1.ssf`; затем запустите игру со стартовым скриптом `SaveFile=test1.ssf` и убедитесь, что состояние восстановлено и `GameLoaded` вызван (в логе вашего гаджета).
4. Выполните `/luasave test2`; проверьте, что `Callins:Save` записал `mission_state.txt` внутрь архива, а при загрузке `SaveFile=test2.slsf` сработали `GameStart` + `Load(zipReader)` и состояние миссии восстановилось.
5. Проверьте `-y`: без флага повторное сохранение не перезаписывает файл; с `-y` — перезаписывает.
6. Проверьте запись демо (`RecordDemo=1`) и воспроизведение (`DemoFile=demo.sdfz`); `Game.demoPlayName` содержит имя демо при просмотре.

## Типичные ошибки и ограничения

| Ошибка / ограничение | Детали | Статус |
|---|---|---|
| Искать нативные миссии/кампании/цели | Отсутствуют; реализуются в LuaRules | `UNSUPPORTED` |
| Ожидать, что `.slsf` сохраняет юнитов/команды/проектили | Сохраняет только startscript, AI data, heightmap и то, что записал Lua через `Save`; для полного состояния используйте `.ssf` | `VERIFIED_SOURCE` [`LuaLoadSaveHandler.cpp#L45-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LuaLoadSaveHandler.cpp#L45-L145) |
| Загрузить `.ssf` от другой sync-версии движка | `LoadGameStartInfo` вернёт `false`; без `LoadBadSaves=1` загрузка не продолжится; `LoadBadSaves` опасен | `VERIFIED_SOURCE` [`CregLoadSaveHandler.cpp#L350-L372`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.cpp#L350-L372), [`PreGame.cpp#L124-L138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L124-L138) |
| Пытаться сохранить игру через `Script.GetRegistry()` | Функция доступна только при `devMode`; полное Lua-состояние `.ssf` сериализуется движком | `VERIFIED_SOURCE` [`LuaHandle.cpp#L4661-L4672`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4661-L4672) |
| Писать `Callins:Save` для `.ssf` | `Save` вызывается только в `CLuaLoadSaveHandler` (`.slsf`); в `.ssf` Lua-состояние сохраняется автоматически | `VERIFIED_SOURCE` [`CregLoadSaveHandler.cpp#L279-L283`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.cpp#L279-L283) |
| Ожидать, что `GameLoaded` вызовется в `.slsf` | Для `.slsf` вызывается `Load` и `GameStart`; `GameLoaded` — только `.ssf` | `VERIFIED_SOURCE` [`LuaHandle.cpp#L770-L776`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L770-L776) |
| Использовать `zip:read()` без аргументов или `*l`/`*n` | Не поддерживается: только число байт или `*a` | `VERIFIED_SOURCE` [`LuaZip.cpp#L415-L445`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L415-L445) |
| Вызывать `Save` для LuaUI | `CLuaHandle::Save` возвращает сразу при `GetUserMode()`; UI-состояние не сохраняется | `VERIFIED_SOURCE` [`LuaHandle.cpp#L2572-L2577`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2572-L2577) |
| Считать, что `/save` пишет файл немедленно в вызывающем кадре | `CGame::Save` лишь ставит задачу; запись выполняется на следующей итерации `SpringApp::Run` | `VERIFIED_SOURCE` [`SpringApp.cpp#L932-L937`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L932-L937) |
| Цели миссии проверяются через `GetAllUnits` каждый кадр | Дорого при больших армиях | Кэшируйте по `UnitCreated`/`UnitDestroyed` и проверяйте раз в N кадров |
| Использовать `TeamID` вместо `AllyTeamID` в `GameOver` | Неверные победители или фильтрация | Передавайте `AllyTeamID[]` — см. [victory-modes.md](victory-modes.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Сравнение `.ssf` и `.slsf` (детально).**

    | Аспект | `.ssf` (`CCregLoadSaveHandler`) | `.slsf` (`CLuaLoadSaveHandler`) |
    |---|---|---|
    | Формат файла | gzip-сжатый бинарный поток `creg` | zip-архив (minizip), читается через `ArchiveLoader` как `sdz` |
    | Проверка версии движка | `SaveVersion::GetSync()` сравнивается с текущей при `LoadGameStartInfo`; несовпадение → `false` (загрузка только с `LoadBadSaves=1`) | `LoadGameStartInfo` версии не проверяет, возвращает `true` после чтения `startscript.0` |
    | Заголовок/метаданные | `syncVersion`, `gameSetup->setupText`, `modName`, `mapName` | `Spring/startscript.0` (setup text) |
    | C++-состояние симуляции | `Sim::SaveComponents`, `CGameStateCollector` (gs, gu, gameSetup, game, readMap, quadField, unitHandler, globalUnitParams, cobEngine, unitScriptEngine, featureHandler, losHandler, interceptHandler, categories, blocking maps, projectileHandler, shields, waitCommandsAI, envResHandler, moveDefHandler, teamHandler, uiGroupHandlers, commandDescriptionCache, skirmishAIHandler, eoh, gameParams, unit drawer saved data, groundDecals) | **Не сохраняется** (кроме heightmap) |
    | Lua `LuaRules`/`LuaGaia` | Полное Lua-состояние через `creg::SerializeLuaState` (`CLuaStateCollector`: `lua_State`, `L_GC`, watch-маски `watchUnitDefs`/…, `delayedCallsByFrame`) | Только то, что Lua-код запишет в `Callins:Save(zip)`; `LuaUI` в `Save` не участвует (`GetUserMode()` проверяется) |
    | Lua `LuaUI` | Не сериализуется как synced state; UI-состояние не сохраняется | Не сохраняется (Save не вызывается для LuaUI) |
    | Состояние AI | `eoh->Save(...)` для каждого Skirmish AI | `Spring/aidata.0.<aiId>` через `eoh->Save` |
    | Heightmap | Входит в C++ game state (`readMap`) | `Spring/heightmap.0`: `current ^ original` по пикселям, gzip/zip-сжатие; при загрузке XOR обратно и `mapDamage->RecalcArea` |
    | Загрузка игрового состояния | `LoadGame`: `Sim::LoadComponents`, `LoadLuaState(luaGaia)`, `LoadLuaState(luaRules)`, `CGameStateCollector`; затем `LoadAIData`; после загрузки `PostLoad` ставит паузу и вызывает `Callins:GameLoaded` (не `GameStart`) | `LoadGame`: `eventHandler.Load(loadfile)` → `Callins:Load(zipReader)`, затем `LoadHeightmap`; `LoadAIData`; `GameLoaded` не вызывается (старый путь: `GameStart` + `Load`) |

    Источники детальной таблицы: [`CregLoadSaveHandler.cpp#L60-L455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.cpp#L60-L455), [`CregLoadSaveHandler.cpp#L60-L205`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.cpp#L60-L205), [`CregLoadSaveHandler.cpp#L255-L320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.cpp#L255-L320), [`CregLoadSaveHandler.cpp#L345-L455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.cpp#L345-L455), [`LuaLoadSaveHandler.cpp#L45-L247`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LuaLoadSaveHandler.cpp#L45-L247), [`LuaLoadSaveHandler.cpp#L165-L247`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LuaLoadSaveHandler.cpp#L165-L247), [`LuaHandle.cpp#L662-L789`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L662-L789), [`LuaHandle.cpp#L662-L683`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L662-L683), [`LuaHandle.cpp#L770-L789`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L770-L789), [`LuaHandle.cpp#L2569-L2592`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2569-L2592) (`VERIFIED_SOURCE`).

    **LuaZip.** `LuaZipFileWriter`/`LuaZipFileReader` передаются как userdata в `Save`/`Load`; `zip:open`, `zip:write`, `zip:read`, `zip:close` реализованы в `LuaZip.cpp`; `read` поддерживает только число байт или `"*a"`; создание writer/reader из unsynced Lua отключено (закомментировано) ([`LuaZip.cpp#L70-L453`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L70-L453), `VERIFIED_SOURCE`).

    **Демо.** `CDemoRecorder`/`CDemoReader` пишут/читают заголовок, setup-скрипт, поток пакетов и статистику; `DemoFileExtension` парсит список расширений; `ServerRecordDemos` включает запись на сервере; `Game.demoPlayName` — единственное Lua-поле ([`DemoRecorder.h#L16-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.h#L16-L70), [`DemoReader.h#L16-L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.h#L16-L75), [`DemoReader.cpp#L12-L81`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L12-L81), [`DemoFileExtension.cpp#L19-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp#L19-L50), [`GameServer.cpp#L75-L275`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L75-L275), [`LuaConstGame.cpp#L65-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L65-L69), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - Команды и загрузка сохранений: [`UnsyncedGameCommands.cpp#L3762-L4259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L3762-L4259), [`LoadSaveHandler.cpp#L13-L43`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LoadSaveHandler.cpp#L13-L43), [`Game.cpp#L2189-L2194`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2189-L2194), [`SpringApp.cpp#L932-L937`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L932-L937), [`QuitBox.cpp#L333-L339`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/QuitBox.cpp#L333-L339), [`ClientSetup.cpp#L78-L78`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L78), [`PreGame.cpp#L64-L138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L64-L138), [`doc/StartScriptFormat.txt#L35-L37`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/StartScriptFormat.txt#L35-L37).
    - Форматы/обработчики: [`CregLoadSaveHandler.cpp#L60-L455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.cpp#L60-L455), [`LuaLoadSaveHandler.cpp#L45-L247`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LuaLoadSaveHandler.cpp#L45-L247), [`LuaHandle.cpp#L662-L789`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L662-L789), [`LuaHandle.cpp#L2569-L2592`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2569-L2592), [`LuaHandle.cpp#L4651-L4672`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4651-L4672).
    - LuaZip: [`LuaZip.cpp#L70-L453`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaZip.cpp#L70-L453).
    - Демо: [`GameSetup.cpp#L633`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L633), [`GameServer.cpp#L75-L275`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L75-L275), [`DemoRecorder.h#L16-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.h#L16-L70), [`DemoReader.h#L16-L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.h#L16-L75), [`DemoReader.cpp#L12-L81`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L12-L81), [`DemoFileExtension.cpp#L19-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp#L19-L50), [`LuaConstGame.cpp#L65-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L65-L69).
    - `VERIFIED_SOURCE`: форматы, команды, call-in'ы и ограничения подтверждены по pinned-исходникам; `UNSUPPORTED`: нативные миссии/цели/триггеры и Lua API управления демо отсутствуют; `EXPERIMENTAL`: примеры каркаса миссии и сохранения состояния иллюстративные и в движке не запускались.

## Связанные материалы

- [index.md](index.md), [support-matrix.md](support-matrix.md), [victory-modes.md](victory-modes.md).
- [custom-commands-and-events.md](custom-commands-and-events.md) — события и команды.
- [../configuration/start-scripts.md](../configuration/start-scripts.md) — `SaveFile`, `DemoFile`, `RecordDemo`.
- [../configuration/springsettings.md](../configuration/springsettings.md) — `LoadBadSaves`, `DisableDemoVersionCheck`, `DemoFileExtension`, `ServerRecordDemos`.
- [../engine-internals/replay-system.md](../engine-internals/replay-system.md), [../file-formats/replays.md](../file-formats/replays.md) — демо и реплеи на уровне движка.

## Следующий шаг

[Матрица поддержки игровых механик →](support-matrix.md)
