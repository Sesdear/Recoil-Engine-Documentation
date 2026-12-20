# Назначить игрока команде

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Spring.AssignPlayerToTeam` и `CTeam::AddPlayer`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Перевести игрока в другую команду из synced-кода: балансировка команд, распределение по командам в лобби-скрипте, режим наблюдателя/кооператива.

## Контекст

- `Spring.AssignPlayerToTeam(playerID, teamID)` находится в `LuaSyncedCtrl` — только **synced** (`LuaRules`/`LuaGaia`) ([`LuaSyncedCtrl.cpp#L945`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L945)).
- Игрок должен быть «синхронизированным» (`IsPlayerSynced`), команда — существовать. В демо/некоторых режимах функция может вернуть без действия.
- Для смены команды **юнита** используйте `Spring.TransferUnit` — см. [change-unit-team.md](change-unit-team.md).

## Минимальный пример

```lua
-- LuaRules/Gadgets/team_balancer.lua
function gadget:GetInfo()
    return {
        name    = "Team Balancer Example",
        desc    = "Переводит игрока в команду 1 по команде /luarules moveteam <playerID> <teamID>",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

function gadget:Initialize()
    gadgetHandler:AddChatAction("moveteam", function(cmd, line, words, playerID)
        -- Для примера: переводит указанного игрока; по умолчанию — в команду 1
        local targetPlayer = tonumber(words[1]) or playerID
        local teamID = tonumber(words[2]) or 1

        local teamInfo = Spring.GetTeamInfo(teamID)
        if not teamInfo then
            Spring.Echo("[teams] invalid teamID", teamID)
            return true
        end

        -- Проверяем, что игрок существует в текущем матче
        local playerList = Spring.GetPlayerList()
        local found = false
        for _, pid in ipairs(playerList) do
            if pid == targetPlayer then
                found = true
                break
            end
        end
        if not found then
            Spring.Echo("[teams] invalid playerID", targetPlayer)
            return true
        end

        Spring.AssignPlayerToTeam(targetPlayer, teamID)
        Spring.Echo(string.format("[teams] player %d assigned to team %d", targetPlayer, teamID))
        return true
    end, " [playerID] [teamID]: перевести игрока в команду")
end
```

`AddChatAction` регистрирует текстовую команду в synced-части LuaRules. Callback получает имя команды, строку аргументов, разобранный массив `words` и `playerID` отправителя; возврат `true` означает, что команда обработана. Перед вызовом `AssignPlayerToTeam` пример проверяет существование команды и игрока, потому что сама функция при ошибке молча ничего не делает.

## Проверка результата

1. Запустите матч с как минимум двумя игроками/командами (или проверьте в локальном матче с несколькими командами) и загрузите гаджет в synced-части.
2. Выполните в чате `/luarules moveteam <playerID> <teamID>`; при запуске без аргументов пример пытается перевести отправителя в команду `1`.
3. Ожидаемо в `infolog.txt` появится `[teams] player <id> assigned to team <team>`. При неверном ID — `[teams] invalid playerID` или `[teams] invalid teamID`.
4. Проверьте, что игрок управляет новой командой (например, его юниты/ресурсы относятся к выбранной команде) и что команда не осталась мёртвой.

## Пояснение

### Что делает AssignPlayerToTeam

`CTeam::AddPlayer(playerNum)` ([`Team.cpp#L227`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L227)):

1. Если команда была мертва, восстанавливает её лимит юнитов (`UpdateTeamUnitLimitsPreSpawn`).
2. Если у команды нет лидера, назначает нового игрока лидером (`SetLeader`).
3. Вызывает `player->JoinTeam(teamNum)` и `SetControlledTeams()` — это переводит игрока в новую команду и обновляет права управления.
4. Помечает команду живой (`isDead = false`).

`Spring.AssignPlayerToTeam` проверяет `playerHandler.IsValidPlayer(playerID)`, `IsPlayerSynced(player)` и `teamHandler.IsValidTeam(teamID)`; при любой неудаче просто возвращает `nil` без сообщения ([`LuaSyncedCtrl.cpp#L952`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L952)). Поэтому в примере заранее проверяются `GetPlayerList()` и `GetTeamInfo(teamID)`.

### Как узнать текущую команду игрока

```lua
local _, _, spectator, teamID = Spring.GetPlayerInfo(playerID)
-- или для списка игроков команды:
for _, pid in ipairs(Spring.GetPlayerList(teamID)) do
    -- pid — PlayerID в этой команде
end
```

`Spring.GetPlayerList(teamID?, active?)` фильтрует по команде и активности; вызов без аргументов возвращает список игроков текущего матча ([`LuaSyncedRead.cpp#L1707`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1707)). `Spring.GetTeamInfo(teamID)` возвращает `teamID, leader, isDead, hasAI, side, allyTeam, incomeMultiplier, customTeamKeys` ([`LuaSyncedRead.cpp#L1761`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1761)).

### Связанные операции

- `Spring.SetTeamStartPosition(teamID, x, y, z)` / `Spring.SetAllyTeamStartBox(allyTeamID, xMin, zMin, xMax, zMax)` — стартовые позиции (synced).
- `Spring.SetAlly(teamID1, teamID2, ally)` — союз/вражда между командами (synced; проверьте допустимость в вашем режиме).
- `Spring.KillTeam(teamID)` — завершить команду (не переводит игрока; используйте осторожно).

??? note "Внутреннее устройство движка (C++): смена команды игрока"
    - `AssignPlayerToTeam` (`LuaSyncedCtrl.cpp` L952–L970) проверяет `IsValidPlayer`, `IsPlayerSynced`, `IsValidTeam`, затем вызывает `teamHandler.Team(teamID)->AddPlayer(playerID)`; при любой неудаче возвращает 0 значений (в Lua — `nil`).
    - `CTeam::AddPlayer` (`Team.cpp` L227–L243): при `isDead` вызывает `UpdateTeamUnitLimitsPreSpawn(teamNum)`, при отсутствии лидера — `SetLeader`, затем `Player::JoinTeam` и `SetControlledTeams`, и сбрасывает `isDead=false`.
    - `GetPlayerInfo` возвращает 12 значений: `name, active, spectator, teamID, allyTeamID, pingTime, cpuUsage, country, rank, hasSkirmishAIsInTeam, playerOpts, desynced` (`LuaSyncedRead.cpp` L2189–L2230).
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `[teams] invalid playerID` | В матче нет такого `PlayerID` или передан `TeamID` вместо `PlayerID` | Сверьте список через `Spring.GetPlayerList()` и `Spring.GetMyPlayerID()`; `PlayerID` и `TeamID` — разные числа |
| `[teams] invalid teamID` | Команда не существует | Проверьте допустимые команды через `Spring.GetTeamList()` |
| Команда `moveteam` не реагирует | Гаджет не загружен в synced-части или нет префикса `/luarules` | Проверьте `IsSyncedCode()`, `AddChatAction` и лог загрузки гаджета |
| Игрок не может управлять новой командой | Ожидание, что юниты/ресурсы перейдут автоматически; смена игрока не переносит юнитов | Используйте `Spring.TransferUnit` для юнитов и отдельно настройте ресурсы/стартовые позиции |
| `AssignPlayerToTeam` молча ничего не делает | Игрок не `IsPlayerSynced` (например, наблюдатель/демо) или неверный ID | Проверяйте `GetPlayerInfo`/`IsPlayerSynced`; пробуйте в обычном матче |

## Ограничения

- `AssignPlayerToTeam` меняет состояние матча на лету; в multiplayer это синхронизируемое действие, выполняйте его детерминированно из synced-кода и не в середине обработки сетевого события без необходимости.
- Перевод игрока на мёртвую команду восстанавливает её лимит, но не создаёт юнитов и не меняет `AllyTeam`; при необходимости настройте союзы/старт-позиции отдельно.
- Из LuaUI функции недоступны; отправьте запрос в synced-гаджет через `Spring.SendLuaRulesMsg` (с проверкой прав на сервере/в гаджете, чтобы игрок не мог самовольно перевести себя в чужую команду).
- Не путайте `PlayerID` и `TeamID`: `Spring.GetMyPlayerID()`/`Spring.GetMyTeamID()` возвращают разные идентификаторы.

## Связанные разделы

- [change-unit-team.md](change-unit-team.md) · [../multiplayer/architecture.md](../multiplayer/architecture.md) · [../multiplayer/dedicated-server.md](../multiplayer/dedicated-server.md)
- [../lua-api/synced-read/spring-01.md](../lua-api/synced-read/spring-01.md) · [../lua-api/synced-control/spring-01.md](../lua-api/synced-control/spring-01.md)

??? info "Источники и проверка достоверности"
    - `LuaSyncedCtrl.cpp` L945–L970 (`AssignPlayerToTeam`); `Team.cpp` L227–L243 (`CTeam::AddPlayer`); `LuaSyncedRead.cpp` L1707–L1760 (`GetPlayerList`), L1761–L1830 (`GetTeamInfo`), L2189–L2230 (`GetPlayerInfo`).
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`) и в движке не запускался (`PARTIAL`).
