# Примеры ботов: Lua AI и внешний AI

**Статус:** `PARTIAL` — код ниже **иллюстративный** (не запускался в движке и не компилировался). API/структуры сверены с Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, `VERIFIED_SOURCE`), но это не готовые боты: перед использованием нужны проверка баланса, обработка ошибок, тестирование и учёт ограничений конкретного мода.

## 1. Lua AI: экономика, очередь фабрики и волны атак

Задача: простой бот для команды с `[TEAM] LuaAI=myLuaAI` — строит генераторы и фабрики, держит очередь танков и отправляет накопленную группу в атаку.

```lua
-- Иллюстративно; не запускалось в движке. LuaRules/main.lua (synced).
-- Требует: в моде есть LuaAI.lua с { name = "myLuaAI" } и UnitDefNames для
-- "solar", "factory", "tank" (подставьте свои имена).

local AI_NAME = "myLuaAI"

local aiTeams = {}        -- teamID -> true
local unitsByTeam = {}    -- teamID -> { [unitID] = { defID = n, role = "builder"|"factory"|"combat" } }
local nextAttackFrame = {} -- teamID -> frame
local ATTACK_INTERVAL = 30 * 90  -- 90 секунд при GAME_SPEED = 30

local function isOurAITeam(teamID)
    local name = Spring.GetTeamLuaAI(teamID)
    return name ~= nil and name == AI_NAME
end

local function roleOf(ud)
    if ud.isFactory then return "factory" end
    if ud.isBuilder and ud.canMove then return "builder" end
    if ud.canAttack then return "combat" end
    return nil
end

local function trackUnit(unitID, unitDefID, teamID)
    if not aiTeams[teamID] then return end
    local ud = UnitDefs[unitDefID]
    local role = ud and roleOf(ud)
    if not role then return end
    unitsByTeam[teamID][unitID] = { defID = unitDefID, role = role }
end

function Initialize()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if isOurAITeam(teamID) then
            aiTeams[teamID] = true
            unitsByTeam[teamID] = {}
            nextAttackFrame[teamID] = 0
            Spring.SetTeamRulesParam(teamID, "luaAIName", AI_NAME)
        end
    end
end

function UnitFinished(unitID, unitDefID, teamID)
    trackUnit(unitID, unitDefID, teamID)
end

function UnitGiven(unitID, unitDefID, newTeam, oldTeam)
    if unitsByTeam[oldTeam] then unitsByTeam[oldTeam][unitID] = nil end
    trackUnit(unitID, unitDefID, newTeam)
end

function UnitDestroyed(unitID, unitDefID, teamID)
    if unitsByTeam[teamID] then
        unitsByTeam[teamID][unitID] = nil
    end
end

local function listRole(teamID, role)
    local result = {}
    for unitID, info in pairs(unitsByTeam[teamID]) do
        if info.role == role and Spring.ValidUnitID(unitID) then
            result[#result + 1] = unitID
        end
    end
    return result
end

local function teamResources(teamID)
    local metal = Spring.GetTeamResources(teamID, "m")      -- 1-е из 9 значений
    local energy = Spring.GetTeamResources(teamID, "e")
    return metal or 0, energy or 0
end

local function queuedCount(factoryID, unitDefID)
    local counts = Spring.GetFactoryCounts(factoryID)       -- { [i] = {[-cmdID]=n}, n = groups }
    if not counts then return 0 end
    local total = 0
    for i = 1, counts.n or 0 do
        total = total + (counts[i][-unitDefID] or 0)
    end
    return total
end

local function tryQueueFactory(teamID)
    local factoryDef = UnitDefNames["factory"]
    local tankDef = UnitDefNames["tank"]
    if not (factoryDef and tankDef) then return end

    local factories = listRole(teamID, "factory")
    local factoryID = factories[1]
    if factoryID and queuedCount(factoryID, tankDef.id) < 8 then
        -- Без SHIFT/CTRL множитель 1: один build-заказ добавляется в очередь производства.
        Spring.GiveOrderToUnit(factoryID, -tankDef.id, {}, 0)
    end
end

local function findBuildSpot(def, x, z, facing)
    -- Простой перебор кандидатов вокруг центра; в реальном боте — аккуратная сетка.
    local offsets = {
        { 0, 0 }, { 160, 0 }, { -160, 0 }, { 0, 160 }, { 0, -160 },
        { 160, 160 }, { -160, 160 }, { 160, -160 }, { -160, -160 },
    }
    for _, off in ipairs(offsets) do
        local px, pz = x + off[1], z + off[2]
        local blocking, featureID = Spring.TestBuildOrder(def.id, px, 0, pz, facing)
        -- 3 (OPEN) мапится в 2 (RECLAIMABLE); 2 без featureID = свободно.
        if blocking == 3 or (blocking == 2 and not featureID) then
            local bx, by, bz = Spring.Pos2BuildPos(def.id, px, 0, pz, facing)
            return bx, by, bz
        end
    end
    return nil
end

local function tryExpand(teamID)
    local solarDef = UnitDefNames["solar"]
    local factoryDef = UnitDefNames["factory"]
    if not solarDef then return end

    local metal = teamResources(teamID)
    local builders = listRole(teamID, "builder")
    local builderID = builders[1]
    if not builderID then return end

    -- Сначала фабрика, если её нет и хватает ресурсов.
    local needFactory = (#listRole(teamID, "factory") == 0)
    local def = (needFactory and factoryDef) or solarDef
    if not def then return end

    local bx, by, bz = Spring.GetUnitPosition(builderID)
    if not bx then return end

    local wantMetal = (def.metalCost or 0)
    if metal < wantMetal * 0.8 then return end   -- грубый порог, чтобы не копить до нуля

    -- Не спамить заказами, если строитель уже занят постройкой:
    local cmdID = Spring.GetUnitCurrentCommand(builderID)
    if cmdID == -def.id then return end

    local px, py, pz = findBuildSpot(def, bx, bz, 0)
    if px then
        Spring.GiveOrderToUnit(builderID, -def.id, { px, py, pz, 0 }, 0)
    end
end

local function tryAttack(teamID, frame)
    if frame < (nextAttackFrame[teamID] or 0) then return end
    local combat = listRole(teamID, "combat")
    if #combat < 5 then return end

    -- Простейшая цель — центр карты; в реальном боте ищите ближайшую видимую цель
    -- или вражескую базу по разведданным.
    local targetX, targetZ = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
    for _, unitID in ipairs(combat) do
        local x, y, z = Spring.GetUnitPosition(unitID)
        if x then
            Spring.GiveOrderToUnit(unitID, CMD.FIGHT, { targetX, y, targetZ }, 0)
        end
    end
    nextAttackFrame[teamID] = frame + ATTACK_INTERVAL
end

function GameFrame(frame)
    if frame % 30 ~= 0 then return end   -- раз в секунду
    for teamID in pairs(aiTeams) do
        tryQueueFactory(teamID)
        tryExpand(teamID)
        tryAttack(teamID, frame)
    end
end
```

Что нужно доработать до реального бота:

- **Проверка заказов:** `Spring.GiveOrderToUnit` возвращает `true` при отправке, но команда может быть отклонена `AllowCommand`/`AllowUnitCreation` или заблокирована площадкой; `GetUnitCurrentCommand` возвращает несколько значений, а не только `cmdID` (в примере взято первое — проверяйте `local cur = Spring.GetUnitCurrentCommand(builderID)`).
- **Очередь фабрики:** `GetFactoryCounts` возвращает массив групп `{ [i] = {[-cmdID]=n}, n = groups }`; пример `queuedCount` учитывает это. `Spring.GiveOrderToUnit(factoryID, -tankDef.id, {}, 0)` без `SHIFT`/`CTRL` ставит один заказ (множители 1; с `SHIFT` — 5, с `CTRL` — 20).
- **`TryBuild`/`TestBuildOrder`:** `TestBuildOrder` возвращает `blocking, featureID`; значение 3 мапится в 2, поэтому `blocking == 3` фактически не встречается — в примере оставлено и то, и другое для наглядности; лучше проверять `blocking == 2 and not featureID` ([../construction/index.md](../construction/index.md)).
- **Ресурсы:** `GetTeamResources` возвращает 9 значений; `local metal = Spring.GetTeamResources(...)` берёт первое — корректно.
- **`UnitTaken`/`UnitGiven`:** для Lua существуют `UnitTaken(unitID, unitDefID, oldTeam, newTeam)` (до смены команды) и `UnitGiven(unitID, unitDefID, newTeam, oldTeam)` (после); отдельного Lua call-in'а `UnitCaptured` нет (он есть только у внешних AI). В примере используется `UnitGiven`, который удаляет юнит из старой команды и добавляет в новую ([`LuaHandle.cpp#L1299-L1346`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1299-L1346), `VERIFIED_SOURCE`).
- **Производительность:** `listRole` обходит все юниты команды несколько раз в секунду; при тысячах юнитов кэшируйте списки по ролям и обновляйте инкрементально.
- **Сохранение:** таблицы `aiTeams`/`unitsByTeam` восстанавливаются в `.ssf` (Lua state), но для `.slsf` нужен `Callins:Save/Load` (см. [../game-mechanics/missions-campaigns-save.md](../game-mechanics/missions-campaigns-save.md)).

## 2. Внешний AI на C++ (через wrapper) — эскиз

Полный ABI и C-скелет — в [cpp-ai.md](cpp-ai.md) и [skirmish-ai.md](skirmish-ai.md). Ниже — краткий C++ эскиз по образцу `CppTestAI` (требует собранного `Cpp_AIWRAPPER`, `springai::OOAICallback` и заголовков `Unit.h`/`UnitDef.h`/`Game.h`; **не компилировался**):

```cpp
// Иллюстративно; не компилировалось. Требует C++ wrapper (AI/Wrappers/Cpp).
#include "OOAICallback.h"
#include "Unit.h"
#include "UnitDef.h"
#include "Game.h"
#include <map>
#include <string>
#include <vector>

class SimpleAI {
public:
    explicit SimpleAI(springai::OOAICallback* cb)
        : callback(cb), aiId(cb ? cb->GetSkirmishAIId() : -1) {}

    int HandleEvent(int topic, const void* data) {
        switch (topic) {
            case EVENT_INIT:
                // В C++ wrapper инициализация обычно уже прошла в конструкторе.
                return 0;
            case EVENT_UNIT_FINISHED: {
                const auto* evt = static_cast<const SUnitFinishedEvent*>(data);
                const int unitId = evt->unit;
                // ... сохранить unitId; при необходимости выдать приказ через wrapper
                return 0;
            }
            case EVENT_UPDATE: {
                const auto* evt = static_cast<const SUpdateEvent*>(data);
                if ((evt->frame % 30) == 0) {   // раз в секунду
                    // Экономика/планирование: не вызывать тяжёлые запросы каждый кадр.
                }
                return 0;
            }
            default:
                return 0;
        }
    }

private:
    springai::OOAICallback* callback;
    int aiId;
};
```

Реалистичный внешний AI хранит собственные списки юнитов (обновляемые по `EVENT_UNIT_CREATED/FINISHED/DESTROYED/GIVEN/CAPTURED`), кэширует `UnitDef`-данные, планирует раз в N кадров и отправляет команды через `Engine_handleCommand`/wrapper. Не полагайтесь на `getEnemyUnits` каждый кадр: без читов он отфильтрован по LOS (`getEnemyUnitsInRadarAndLos` — по LOS/радару), а с читами ломает мультиплеер ([skirmish-ai.md](skirmish-ai.md)).

## 3. Проверка и отладка AI в игре

| Инструмент | Использование | Источник | Статус |
|---|---|---|---|
| `/ailist` (`AIList`) | Печатает список активных AI: ID, команда, локальный ли, Lua ли, имя, short name/version или хост | [`UnsyncedGameCommands.cpp#L1046-L1085`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1046-L1085) | `VERIFIED_SOURCE` |
| `/aicontrol teamToControl aiShortName [aiVersion] [name] [options...]` | Создаёт Skirmish AI для команды в игре; для Lua AI **не поддерживается** (`currently not supported to initialize Lua AIs mid-game`) | [`UnsyncedGameCommands.cpp#L924-L1042`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L924-L1042) | `VERIFIED_SOURCE` |
| `/aikill teamToKill [teamToReceiveUnits]` | Убивает внешний AI (не Lua AI); команда остаётся; можно передать юниты другой команде | [`UnsyncedGameCommands.cpp#L797-L916`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L797-L916) | `VERIFIED_SOURCE` |
| `/aireload teamToReload` | Перезагружает внешний AI (не Lua AI) | [`UnsyncedGameCommands.cpp#L797-L916`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L797-L916) | `VERIFIED_SOURCE` |
| `DebugDrawAI` (команда/конфиг) | Есть в списке unsynced-команд `inventory/runtime/unsynced-commands.json` (`DebugDrawAI`: «Enables/Disables debug drawing for AIs»); поведение в `2026.11.11` детально не проверялось | `inventory/runtime/unsynced-commands.json` | `VERIFIED_RUNTIME` / `PARTIAL` |
| `Spring.Echo`, `infolog.txt` | Отладка Lua AI и логов внешних AI (`Log_log` пишет в `infolog.txt`) | [../debugging/logging.md](../debugging/logging.md) | `VERIFIED_RUNTIME` |

> `/aicontrol`, `/aikill`, `/aireload` требуют прав хоста/лидера/союзника с читом/одиночной игры (см. проверки в `Execute`) и не работают для LuaAI (`isLuaAI` → предупреждение и выход). Lua AI включается только стартовым скриптом/лобби до старта ([lua-ai.md](lua-ai.md)).

## Связанные разделы

- [index.md](index.md), [unit-ai.md](unit-ai.md), [skirmish-ai.md](skirmish-ai.md), [lua-ai.md](lua-ai.md), [cpp-ai.md](cpp-ai.md), [performance.md](performance.md).
- [../construction/index.md](../construction/index.md), [../construction/factories-and-queues.md](../construction/factories-and-queues.md).
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md).
- [../debugging/logging.md](../debugging/logging.md), [../debugging/profilers.md](../debugging/profilers.md).
