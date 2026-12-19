# Условия победы и завершение игры

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). В движке есть только примитив завершения игры (`Spring.GameOver` → `CGame::GameEnd` → `Callins:GameOver`) и базовый гаджет `game_end.lua`. Нативных win conditions (захват флага, юниты-цели, таймер, очки, триггеры) **нет** — `UNSUPPORTED`; они пишутся в `LuaRules`.

## Поток завершения игры

```mermaid
sequenceDiagram
    participant L as LuaRules (game_end.lua / мод)
    participant S as LuaSyncedCtrl
    participant G as CGame::GameEnd
    participant N as Сеть
    participant H as Lua-обработчики (LuaRules/LuaGaia/LuaUI)
    participant D as DemoRecorder

    L->>S: Spring.GameOver({allyTeamID, ...})
    S->>S: фильтр валидных AllyTeamID
    S->>G: game->GameEnd(winningAllyTeams)
    alt gameOver уже true
        G-->>S: return (ничего не делает)
    else
        G->>N: SendGameOver (кроме timeout)
        G->>G: gameOver = true
        G->>H: eventHandler.GameOver(winningAllyTeams)
        G->>G: CEndGameBox::Create(winningAllyTeams)
        G->>D: SetWinningAllyTeams + статистика игроков/команд
    end
    S-->>L: количество принятых AllyTeamID
```

Источники: [`LuaSyncedCtrl.cpp#L1119-L1160`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1119-L1160), [`Game.cpp#L1890-L1950`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1890-L1950), [`LuaHandle.cpp#L792-L820`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L792-L820) (`VERIFIED_SOURCE`).

### `Spring.GameOver(winningAllyTeams)`

- Принимает **таблицу `AllyTeamID`** (не TeamID и не PlayerID). Элементы, не являющиеся числами или не прошедшие `teamHandler.ValidAllyTeam`, молча пропускаются; возвращается число принятых альянсов ([`LuaSyncedCtrl.cpp#L1119-L1160`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1119-L1160), `VERIFIED_SOURCE`).
- Пустая таблица `{}` означает ничью/неопределённый результат; так же вызывается таймаут соединения (`CGame::GameEnd({}, true)`). Число победителей в демо/статистике передаётся как есть.
- `CGame::GameEnd` идемпотентен: при повторном вызове после `gameOver = true` немедленно возвращается ([`Game.cpp#L1890-L1897`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1890-L1897), `VERIFIED_SOURCE`).
- При обрыве связи клиент завершает игру, только если конфиг `GameEndOnConnectionLoss` (default `true`) включён; иначе логирует предупреждение, переинициализирует локальный клиент и продолжает ([`Game.cpp#L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L145), [`Game.cpp#L1901-L1916`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1901-L1916), `VERIFIED_SOURCE`).

### `Callins:GameOver(winningAllyTeams)`

Вызывается у каждого Lua-обработчика (LuaRules, LuaGaia, LuaUI и т. д.) через `eventHandler.GameOver`; в Lua передаётся таблица `AllyTeamID[]` ([`LuaHandle.cpp#L794-L815`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L794-L815), [`EventHandler.cpp#L547-L551`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.cpp#L547-L551), `VERIFIED_SOURCE`). `Callins:GameOver` — уведомление, а не способ отменить завершение.

### Смерть команды и `KillTeam`

- `Spring.KillTeam(teamID)` вызывает `CTeam::Died()`; Gaia-команду убить нельзя (`if (teamID == teamHandler.GaiaTeamID()) return 0;`) ([`LuaSyncedCtrl.cpp#L1088-L1108`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1088-L1108), `VERIFIED_SOURCE`).
- `CTeam::Died` отправляет `SendTeamDied` (сервер), убивает AI команды, переводит её игроков в наблюдатели, вызывает `Callins:TeamDied(teamID)`, перераспределяет лимиты юнитов (`UpdateTeamUnitLimitsOnDeath`) и выставляет `isDead = true` ([`Team.cpp#L192-L221`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L192-L221), `VERIFIED_SOURCE`).
- `Spring.IsGameOver()` возвращает `game->IsGameOver()` (или ничего, если `game == nullptr`) ([`LuaSyncedRead.cpp#L895-L905`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L895-L905), `VERIFIED_SOURCE`).

## Базовый гаджет `game_end.lua`

Файл [`cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua) (`VERIFIED_SOURCE`). Загружается по умолчанию (`enabled = true`, layer 0), работает только в synced-коде.

### ModOptions

| ModOption | Значение по умолчанию | Фактическое использование |
|---|---|---|
| `teamdeathmode` | `"allyzerounits"` | Комментарий перечисляет `"none"`, `"teamzerounits"`, `"allyzerounits"`; в коде **только** `"none"` отключает гаджет в `Initialize`. Различий между `"teamzerounits"` и `"allyzerounits"` в этом гаджете нет — он отслеживает управляемость команд/лидеров и смерть команд (`VERIFIED_SOURCE`; документация/комментарий `PARTIAL`) |
| `shareddynamicalliancevictory` | `0` | `0` → побеждает единственный оставшийся кандидат (`CheckSingleAllyVictoryEnd`); иначе ищутся все живые альянсы, двусторонне союзные друг с другом (`CheckSharedAllyVictoryEnd`) |
| `ignoregaiawinner` | `1` | `1` → Gaia-альянс не считается кандидатом на победу и не учитывается в `teamCount`; `0` → учитывается |

Константы читаются в начале [`game_end.lua#L34-L43`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L34-L43) (`VERIFIED_SOURCE`).

### Инициализация и отключение

- Если `teamdeathmode == "none"`, гаджет удаляет себя (`gadgetHandler:RemoveGadget()`).
- Считаются команды с учётом `ignoreGaia`: если `teamCount < 2` (песочница), гаджет удаляется; если `teamCount == 2`, `playerQuitIsDead = false` (в 1v1 игрок может выйти и переподключиться, команда не убивается сразу по потере лидера) ([`game_end.lua#L96-L115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L96-L115), `VERIFIED_SOURCE`).
- Строится таблица `allyTeamInfos`: для каждого альянса — команды, их `unitCount`, `isAI`, `isControlled`, `hasLeader`, `isGaia`; для движковых AI запоминается хост-игрок (`GetAIInfo(teamID)` → 3-й возврат), чтобы при потере хоста помечать AI-команды неуправляемыми.
- **LuaAI (`GetTeamLuaAI(teamID) ~= ""`)** считается AI и сразу `isControlled = true`; он не привязан к игроку-хосту и не становится неуправляемым при выходе игрока ([`game_end.lua#L126-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L126-L145), [`game_end.lua#L271-L275`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L271-L275), `VERIFIED_SOURCE`).

### Проверка каждый кадр

`gadget:GameFrame()` (каждый кадр, без троттлинга):

1. вызывает `PlayerChanged(playerID)` для всех игроков: обновляет `isControlled`, `hasLeader`; если у команды нет лидера (`hasLeader == false`) и она не мертва — вызывает `Spring.KillTeam(teamID)` (проверка выполняется для любой команды, в т. ч. AI);
2. выбирает победителей:
   - `shareddynamicalliancevictory == 0` → `CheckSingleAllyVictoryEnd()`: возвращает таблицу кандидатов, если их не больше одного (важно: при **нуле** кандидатов возвращает пустую таблицу `{}`, которая в Lua истинна, поэтому `GameOver({})` будет вызван);
   - иначе → `CheckSharedAllyVictoryEnd()`: требует, чтобы все живые кандидаты были **двусторонне** союзны (`AreTeamsAllied(a,b)` и `AreTeamsAllied(b,a)` для всех пар команд), и возвращает их список;
3. если `winners` истинно — `Spring.GameOver(winners)`;
4. по `Callins:GameOver` гаджет удаляет себя ([`game_end.lua#L157-L278`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L157-L278), `VERIFIED_SOURCE`).

## Как сделать собственные условия победы

Штатные точки:

| Инструмент | Назначение | Статус |
|---|---|---|
| `Spring.GameOver({ allyTeamIDs })` | Объявить победителей (AllyTeamID!) | `VERIFIED_SOURCE` |
| `Spring.KillTeam(teamID)` | Убить команду (игроки → наблюдатели, лимиты перераспределяются) | `VERIFIED_SOURCE` |
| `Callins:GameOver(winningAllyTeams)` | Реакция UI/логики на конец игры; отменить нельзя | `VERIFIED_SOURCE` |
| `Callins:TeamDied(teamID)` | Реакция на смерть команды | `VERIFIED_SOURCE` |
| `Spring.SetGameRulesParam` / `GetGameRulesParam` | Хранить счёт, цель, таймер; синхронизируется и виден LuaUI | `VERIFIED_SOURCE` |
| `Spring.GetTeamUnitCount(teamID)` / `Spring.GetAllUnits()` | Подсчёт юнитов для условий | `VERIFIED_SOURCE` |
| `GameFrame(frame)` | Проверка условий (лучше раз в N кадров) | `VERIFIED_SOURCE` |

Нативной системы win conditions, целей, таймеров и триггеров **нет** (`UNSUPPORTED`): всё это реализуется в `LuaRules`, а при использовании `game_end.lua` его нужно либо отключить (`teamdeathmode = "none"`), либо согласовать с ним (иначе он завершит игру по-своему).

### Пример 1: победа по уничтожению всех юнитов противника

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
-- Вспомогательная карта teamID -> allyTeamID.
local teamAlly = {}

function Initialize()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        teamAlly[teamID] = Spring.GetTeamAllyTeamID(teamID)
    end
end

local function checkLastAllyStanding()
    local alive = {}
    local gaia = Spring.GetGaiaTeamID()

    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia then
            local _, leader, isDead = Spring.GetTeamInfo(teamID)
            if not isDead and Spring.GetTeamUnitCount(teamID) > 0 then
                alive[teamAlly[teamID]] = true
            end
        end
    end

    local winners, count = {}, 0
    for allyTeamID in pairs(alive) do
        winners[#winners + 1] = allyTeamID
        count = count + 1
    end

    if count <= 1 then
        Spring.GameOver(winners) -- count == 0 => {} (ничья)
        return true
    end
    return false
end

function GameFrame(frame)
    if frame % 30 == 0 then      -- раз в секунду при GAME_SPEED = 30
        checkLastAllyStanding()
    end
end
```

Учтите: `game_end.lua` по умолчанию тоже активен; в реальном моде либо задайте `teamdeathmode=none` и управляйте условиями сами, либо не дублируйте логику.

### Пример 2: победа по таймеру

```lua
-- Иллюстративно; не запускалось. LuaRules (synced).
local GAME_SECONDS = 15 * 60
local END_FRAME = GAME_SECONDS * Game.gameSpeed
local finished = false

function GameFrame(frame)
    if finished or frame < END_FRAME then return end
    finished = true
    -- Ничья: пустая таблица победителей.
    Spring.GameOver({})
end
```

`Game.gameSpeed` равен 30 ([`LuaConstGame.cpp#L43-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L43-L46), `VERIFIED_SOURCE`); `frame` — номер симулированного кадра (для больших значений `Spring.GetGameFrame()` возвращает два числа — остаток и частное от деления на число кадров в сутках, см. [`LuaSyncedRead.cpp#L907-L925`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L907-L925); в `GameFrame(frame)` приходит полный номер кадра).

## Типичные ошибки и ограничения

| Ошибка / ограничение | Последствие / как правильно |
|---|---|
| Передать в `Spring.GameOver` TeamID вместо AllyTeamID | ID может совпасть случайно (если teamID < числа альянсов), иначе будет отфильтрован; возврат покажет число принятых |
| Ожидать, что `GameOver` остановит симуляцию мгновенно | `gameOver = true` и уведомление; симуляция/клиенты завершают игру штатно через `CGame`/UI |
| Вызов `GameOver` повторно | Игнорируется после первого вызова (`if (gameOver) return`) |
| `game_end.lua` активен + собственный `GameOver` | Два независимых условия: отключите `teamdeathmode=none` или удалите/переопределите гаджет |
| Ожидать нативные миссии/триггеры победы | Отсутствуют (`UNSUPPORTED`); стройте на `GameFrame` + `RulesParams` |
| Пустая таблица `{}` как «никто не победил» | `GameEnd({})` — валидный вызов (ничья/неопределённый результат); `CheckSingleAllyVictoryEnd` может вернуть `{}` при нуле кандидатов |
| Считать `teamdeathmode="teamzerounits"` отдельным поведением | В `game_end.lua` эта строка не различается с `"allyzerounits"` — проверено по исходнику (`VERIFIED_SOURCE`) |

## Связанные разделы

- [index.md](index.md), [teams-allies-diplomacy.md](teams-allies-diplomacy.md) — альянсы и `AreTeamsAllied`.
- [../artificial-intelligence/lua-ai.md](../artificial-intelligence/lua-ai.md) — `GetTeamLuaAI`, поведение в `game_end.lua`.
- [missions-campaigns-save.md](missions-campaigns-save.md) — миссии/кампании и сохранение состояния.
- [../lua-api/index.md](../lua-api/index.md) — `Spring.GameOver`, `Spring.KillTeam`, `Callins:GameOver`.
