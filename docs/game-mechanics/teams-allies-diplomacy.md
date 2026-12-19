# Команды, альянсы и дипломатия

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Описаны структуры `CTeam`/`TeamBase`/`AllyTeam`/`CTeamHandler`, Lua API команд и альянсов, динамические альянсы (`Spring.SetAlly` vs сетевой `NETMSG_ALLIANCE`), `FixedAllies`, стартовые боксы и Gaia.

## Модель: team и allyteam

```mermaid
flowchart TD
    subgraph Handler["CTeamHandler"]
        T0["CTeam 0"] --> A0["AllyTeam 0"]
        T1["CTeam 1"] --> A0
        T2["CTeam 2"] --> A1["AllyTeam 1"]
        T3["CTeam 3 (Gaia)"] --> AG["AllyTeam Gaia<br/>враг всем, кроме себя"]
    end
    A0 --- A1
    A0 <-->|"allies[0][1]"| A1
    T0 --> R["res / resStorage / incomeMultiplier"]
    T0 --> C["color / side / startPos / leader"]
    A0 --> L["общая LOS/видимость союзников"]
    P["CPlayer"] -->|"team"| T0
```

Источники: [`TeamHandler.h#L15-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L15-L125), [`TeamBase.h#L15-L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamBase.h#L15-L128), [`Team.h#L68-L102`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.h#L68-L102), [`TeamHandler.cpp#L80-L115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L80-L115) (`VERIFIED_SOURCE`).

**`CTeam`** — игровая команда (один игрок/один AI-контроллер или несколько игроков/наблюдателей в одной команде):

- `CTeam::teamAllyteam` (из `TeamBase`) — к какому `AllyTeam` привязана команда;
- `res`/`resStorage`/`resShare`/`resIncome`/`resExpense`/`resPull`/… — экономика ([../economy/index.md](../economy/index.md));
- `color`, `sideName`, `startPos`, `leader` (PlayerID), `customValues` (пары ключ→строка из стартового скрипта, доступны через `Spring.GetTeamInfo`);
- `numUnits`/`maxUnits`, `isDead`, `gaia`, `modParams` (`TeamRulesParam`).

**`AllyTeam`** — альянс (дипломатическая и сенсорная единица):

- `std::vector<bool> allies` — матрица союзничества `allies[allyA][allyB]`;
- общая LOS/radar-видимость между командами одного альянса;
- стартовый бокс (`startRectLeft/Top/Right/Bottom`) и `customOpts` (доступны через `Spring.GetAllyTeamInfo`).

Количество команд и альянсов фиксируется на старте (до `MAX_TEAMS`); команда не удаляется при смерти, а помечается `isDead` ([`TeamHandler.h#L33-L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L33-L75), [`TeamHandler.h#L125-L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L125-L150), `VERIFIED_SOURCE`). `MAX_TEAMS` экспортируется как `Game.maxTeams` ([`LuaConstGame.cpp#L37-L43`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L37-L43), `VERIFIED_SOURCE`).

## Lua API команд, альянсов и стартовых позиций

| API | Поведение | Источник | Статус |
|---|---|---|---|
| `Spring.GetTeamList([allyTeamID])` | Все команды или команды указанного альянса; при неверном `allyTeamID` — `nil` | [`LuaSyncedRead.cpp#L1673-L1712`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1673-L1712) | `VERIFIED_SOURCE` |
| `Spring.GetAllyTeamList()` | Массив `AllyTeamID` `0..N-1` | [`LuaSyncedRead.cpp#L1643-L1663`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1643-L1663) | `VERIFIED_SOURCE` |
| `Spring.GetTeamInfo(teamID [, getTeamKeys])` | 7 значений: `teamID, leader, isDead, hasAI, side, allyTeamID, incomeMultiplier` (+ `customTeamKeys` 8-м, если не `false`) | [`LuaSyncedRead.cpp#L1773-L1814`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1773-L1814) | `VERIFIED_SOURCE` |
| `Spring.GetTeamAllyTeamID(teamID)` | `AllyTeamID` команды | [`LuaSyncedRead.cpp#L1816-L1830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1816-L1830) | `VERIFIED_SOURCE` |
| `Spring.GetAllyTeamInfo(allyTeamID)` | Таблица `customOpts` из секции `[ALLYTEAMx]` стартового скрипта | [`LuaSyncedRead.cpp#L2353-L2378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2353-L2378) | `VERIFIED_SOURCE` |
| `Spring.AreTeamsAllied(teamA, teamB)` / `ArePlayersAllied(pA, pB)` | Проверка союза (через `AllyTeam::allies`); `nil` при неверных ID | [`LuaSyncedRead.cpp#L2371-L2410`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2371-L2410) | `VERIFIED_SOURCE` |
| `Spring.FixedAllies()` | Читает `gameSetup->fixedAllies` | [`LuaSyncedRead.cpp#L880-L890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L880-L890) | `VERIFIED_SOURCE` |
| `Spring.SetAlly(allyA, allyB, bool)` | Пишет **односторонне** `allyTeams[allyA].allies[allyB] = bool`; НЕ проверяет `FixedAllies`, НЕ останавливает атаки и НЕ вызывает `TeamChanged` | [`LuaSyncedCtrl.cpp#L888-L910`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L888-L910), [`TeamHandler.h#L98-L108`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L98-L108) | `VERIFIED_SOURCE` |
| `Spring.SetDiplomacy(...)` | **Не существует**; для двустороннего союза вызывайте `SetAlly(a,b,true)` и `SetAlly(b,a,true)` (или сетевой `NETMSG_ALLIANCE`) | Регистрации `LuaSyncedCtrl.cpp#L128-L397` | `UNSUPPORTED` |
| `Spring.GetAllyTeamStartBox` / `SetAllyTeamStartBox` | Чтение/запись прямоугольного стартового бокса в эльмах (внутри хранится в долях карты с clamp `[0,1]`) | [`LuaSyncedRead.cpp#L1552-L1582`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1552-L1582), [`LuaSyncedCtrl.cpp#L913-L942`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L913-L942) | `VERIFIED_SOURCE` |
| `Spring.GetTeamStartPosition` / `SetTeamStartPosition` | Стартовая позиция команды; запись зажимается в её стартовый бокс (`ClampStartPosInStartBox`) | [`LuaSyncedRead.cpp#L1584-L1606`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1584-L1606), [`LuaSyncedCtrl.cpp#L983-L1010`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L983-L1010) | `VERIFIED_SOURCE` |
| `Spring.GetMapStartPositions()` | Массив стартовых позиций с карты по индексу teamID | [`LuaSyncedRead.cpp#L1608-L1640`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1608-L1640) | `VERIFIED_SOURCE` |
| `Spring.AssignPlayerToTeam(playerID, teamID)` | Переназначает синхронизированного игрока в команду через `AddPlayer` | [`LuaSyncedCtrl.cpp#L952-L981`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L952-L981) | `VERIFIED_SOURCE` |
| `Spring.KillTeam(teamID)` | Помечает команду мёртвой (`CTeam::Died`); Gaia убить нельзя | [`LuaSyncedCtrl.cpp#L1088-L1108`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1088-L1108) | `VERIFIED_SOURCE` |
| `Spring.GetGaiaTeamID()` | Возвращает ID Gaia-команды, только если `gs->useLuaGaia`; иначе ничего | [`LuaSyncedRead.cpp#L1542-L1550`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1542-L1550) | `VERIFIED_SOURCE` |
| `Spring.SetTeamRulesParam` / `GetTeamRulesParam` | Расширяемые параметры команды; используются для дипломатии/технологий/территорий в Lua | [`LuaSyncedCtrl.cpp#L1629-L1720`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1629-L1720), [`LuaSyncedRead.cpp#L1180-L1225`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1180-L1225) | `VERIFIED_SOURCE` |

## Односторонний `SetAlly` против сетевого `NETMSG_ALLIANCE`

Это ключевое различие `2026.11.11`:

| Аспект | `Spring.SetAlly(a, b, bool)` (Lua) | Сетевой `NETMSG_ALLIANCE` (UI/команда `/ally`) |
|---|---|---|
| Направление | Меняет **только** `allyTeams[a].allies[b]` | Меняет `allyTeams[fromAllyTeam].allies[toAllyTeam]` (одну ячейку) |
| `FixedAllies` | **Не проверяется** | Проверяется на сервере (`GameServer.cpp#L1778-L1798`): при `fixedAllies` сообщение не рассылается |
| Остановка атак | Нет | При `allied=true` вызывается `u->StopAttackingAllyTeam(toAllyTeam)` для всех юнитов, союзных с новым союзником |
| Call-in `TeamChanged` | Нет | Вызывает `eventHandler.TeamChanged(teamID)` |
| Логи | Нет | Пишет сообщение в чат/лог |
| Где используется | Гаджеты, кастомная дипломатия, динамические альянсы | Команда `/ally` и интерфейс дипломатии лобби/игры |

Источники: [`LuaSyncedCtrl.cpp#L888-L910`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L888-L910), [`TeamHandler.h#L98-L108`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L98-L108), [`NetCommands.cpp#L1395-L1442`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1395-L1442), [`GameServer.cpp#L1778-L1798`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1778-L1798), [`UnsyncedGameCommands.cpp#L1235-L1255`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1235-L1255) (`VERIFIED_SOURCE`).

> **Подводный камень:** если вам нужен полноценный союз через Lua (`SetAlly`), вызовите запись в обе стороны и самостоятельно остановите атаки/уведомите UI. Если достаточно односторонней видимости/нейтралитета — помните, что `Ally(A,B)` в движке читает `allies[A][B]`, поэтому проверки «A союзен B» и «B союзен A» могут расходиться. `game_end.lua` для `shareddynamicalliancevictory` специально проверяет **двусторонний** союз (`AreTeamsAllied(a,b) and AreTeamsAllied(b,a)`) ([`game_end.lua#L150-L167`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L150-L167), `VERIFIED_SOURCE`).

## Обмен ресурсами и юнитами

- **Ресурсы:** синхронизированный `Spring.ShareTeamResource(srcTeam, dstTeam, type, amount)` переводит ресурс напрямую (без `AllowResourceTransfer`); unsynced `Spring.ShareResources(...)` отправляет сетевой `SendShare` (ресурсы или выделенные юниты). Подробности и ограничения — [../economy/storage-and-income.md](../economy/storage-and-income.md).
- **Юниты:** `Spring.TransferUnit(unitID, newTeamID [, given, adjustUnitLimit])` вызывает `CUnit::ChangeTeam` ([construction/capture.md](../construction/capture.md)); `AllowUnitTransfer` может отклонить передачу.
- **Игроки:** `Spring.AssignPlayerToTeam` меняет команду игрока; в лобби это делается стартовым скриптом.

## Gaia

Gaia-команда создаётся движком при `gs->useLuaGaia` (LuaGaia-гаджет). `CTeamHandler` добавляет отдельный `AllyTeam`, который враждебен всем остальным, но в мире сам с собой:

- для каждого существующего `AllyTeam` добавляется `false` в `allies` (враг Gaia);
- новый Gaia-`AllyTeam` получает `false` для всех и `true` для себя ([`TeamHandler.cpp#L70-L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L70-L103), `VERIFIED_SOURCE`);
- `Spring.GetGaiaTeamID()` возвращает ID только при `gs->useLuaGaia` ([`LuaSyncedRead.cpp#L1542-L1550`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1542-L1550), `VERIFIED_SOURCE`);
- базовый `game_spawn.lua` и `game_end.lua` исключают Gaia из числа команд/победителей (см. [victory-modes.md](victory-modes.md) и [factions.md](factions.md)).

Создать дополнительную Gaia-команду через Lua нельзя — Gaia ровно одна и управляется `LuaGaia`/симуляцией.

## Иллюстративный пример: двусторонний союз и проверка дипломатии

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
local function makeAlliance(allyA, allyB, allied)
    if allyA == allyB then return end
    -- SetAlly односторонний: пишем обе ячейки.
    Spring.SetAlly(allyA, allyB, allied)
    Spring.SetAlly(allyB, allyA, allied)

    -- При желании: остановить атаки и уведомить UI через RulesParams.
    Spring.SetGameRulesParam("diplomacyVersion",
        (Spring.GetGameRulesParam("diplomacyVersion") or 0) + 1)
end

function GameFrame(frame)
    if frame % 30 ~= 0 then return end
    -- Пример: каждую секунду проверять, не пора ли объединить альянсы 0 и 1
    -- по какому-то условию (например, оба потеряли союзников).
end

-- Двусторонняя проверка союза для собственной логики:
local function areAlliedBothWays(teamA, teamB)
    return Spring.AreTeamsAllied(teamA, teamB) and Spring.AreTeamsAllied(teamB, teamA)
end
```

## Типичные ошибки

| Ошибка | Последствие / как правильно |
|---|---|
| Вызвать только `Spring.SetAlly(a, b, true)` и ожидать «полного союза» | Вторая сторона может не считать вас союзником (`Ally(b,a)` останется `false`), автонаведение/огонь не остановятся. Пишите обе стороны и проверяйте `AreTeamsAllied` в обе стороны. |
| Ожидать, что `SetAlly` соблюдает `FixedAllies` | Не соблюдает; если хотите уважать настройку, проверяйте `Spring.FixedAllies()` вручную. |
| Ожидать `TeamChanged` после `SetAlly` | Не вызывается; отправьте уведомление через `RulesParam`/`SendLuaMsg`/`SendLuaUIMsg`. |
| Сравнивать `side` с `"ARM"` | `GetTeamInfo` отдаёт `side` в нижнем регистре (`"arm"`). |
| Менять `SetTeamStartPosition` за пределами стартового бокса | Позиция будет зажата `ClampStartPosInStartBox`. Сначала измените бокс через `SetAllyTeamStartBox`. |
| Считать, что команда исчезает после смерти | `CTeam` остаётся с `isDead=true`; `GetTeamList` всё ещё включает её ID. |

## Связанные разделы

- [index.md](index.md), [factions.md](factions.md), [victory-modes.md](victory-modes.md).
- [../economy/storage-and-income.md](../economy/storage-and-income.md) — обмен ресурсами и `AllowResourceTransfer`.
- [../construction/capture.md](../construction/capture.md) — `TransferUnit` и смена команды.
- [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md) — общая LOS альянса.
- [../artificial-intelligence/lua-ai.md](../artificial-intelligence/lua-ai.md) — Lua AI и контроль команд.
