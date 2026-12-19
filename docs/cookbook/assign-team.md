# Назначить игрока команде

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

## Пояснение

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

`Spring.GetPlayerList(teamID?, active?)` фильтрует по команде и активности; вызов без аргументов возвращает всех активных игроков ([`LuaSyncedRead.cpp#L1707`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1707)). `Spring.GetTeamInfo(teamID)` возвращает `teamID, leader, isDead, hasAI, side, allyTeam, incomeMultiplier, customTeamKeys` ([`LuaSyncedRead.cpp#L1761`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1761)).

### Связанные операции

- `Spring.SetTeamStartPosition(teamID, x, y, z)` / `Spring.SetAllyTeamStartBox(allyTeamID, xMin, zMin, xMax, zMax)` — стартовые позиции (synced).
- `Spring.SetAlly(teamID1, teamID2, ally)` — союз/вражда между командами (synced; проверьте допустимость в вашем режиме).
- `Spring.KillTeam(teamID)` — завершить команду (не переводит игрока; используйте осторожно).

## Ограничения

- `AssignPlayerToTeam` меняет состояние матча на лету; в multiplayer это синхронизируемое действие, выполняйте его детерминированно из synced-кода и не в середине обработки сетевого события без необходимости.
- Перевод игрока на мёртвую команду восстанавливает её лимит, но не создаёт юнитов и не меняет `AllyTeam`; при необходимости настройте союзы/старт-позиции отдельно.
- Из LuaUI функции недоступны; отправьте запрос в synced-гаджет через `Spring.SendLuaRulesMsg` (с проверкой прав на сервере/в гаджете, чтобы игрок не мог самовольно перевести себя в чужую команду).
- Не путайте `PlayerID` и `TeamID`: `Spring.GetMyPlayerID()`/`Spring.GetMyTeamID()` возвращают разные идентификаторы.

## Связанные разделы

- [change-unit-team.md](change-unit-team.md) · [../multiplayer/architecture.md](../multiplayer/architecture.md) · [../multiplayer/dedicated-server.md](../multiplayer/dedicated-server.md)
- [../lua-api/synced-read/spring-01.md](../lua-api/synced-read/spring-01.md) · [../lua-api/synced-control/spring-01.md](../lua-api/synced-control/spring-01.md)
