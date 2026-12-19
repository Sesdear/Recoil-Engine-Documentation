# Захват юнитов (capture)

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Захват — нативная механика `CMD_CAPTURE` в `CBuilder`/`CBuilderCAI`; передача юнита команде реализована в `CUnit::ChangeTeam`.

## Как работает нативный захват

### Условия

- У строителя `canCapture = canCapture && captureSpeed > 0`; по умолчанию `canCapture = false`, `captureSpeed = buildSpeed` ([`UnitDef.cpp#L388-L420`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L388-L420), `VERIFIED_SOURCE`).
- У цели `capturable = true` (по умолчанию `true`) ([`UnitDef.cpp#L374-L380`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L374-L380), `VERIFIED_SOURCE`).
- Команда `CMD_CAPTURE = 130`; допустима в `AllowedCommand` только при `canCapture` и корректной позиции цели ([`Command.h#L47-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L47-L50), [`CommandAI.cpp#L735-L745`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L735-L745), `VERIFIED_SOURCE`).
- `CBuilderCAI::ExecuteCapture`: цель должна быть `unitDef->capturable`, `unit->team != owner->team`, и не потеряна (`UpdateTargetLostTimer`); area-поиск (`FindCaptureTargetAndCapture`) дополнительно требует `!unit->beingBuilt`, видимость (`LOS_INLOS | LOS_INRADAR`) и для `CTRL`-опции — `team != owner->team` ([`BuilderCAI.cpp#L841-L895`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L841-L895), [`BuilderCAI.cpp#L1607-L1660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1607-L1660), `VERIFIED_SOURCE`).

### Формула прогресса и стоимость

`CBuilder::UpdateCapture` ([`Builder.cpp#L485-L539`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L485-L539), `VERIFIED_SOURCE`):

```text
captureMagicNumber = 150
    + (capturee.buildTime / captureSpeed) * ((health + maxHealth) / maxHealth) * 0.4
captureProgressStep = 1 / captureMagicNumber
captureProgressTemp = min(capturee.captureProgress + captureProgressStep, 1)
captureFraction     = captureProgressTemp - capturee.captureProgress
resourceUseScaled   = capturee.cost * captureFraction * modInfo.captureCostFactor

buildStepAllowed   = AllowUnitBuildStep(builder, capturee, captureProgressStep)
captureStepAllowed = AllowUnitCaptureStep(builder, capturee, captureProgressStep)

если buildStepAllowed && captureStepAllowed && UseResources(resourceUseScaled):
    capturee.captureProgress = captureProgressTemp
    если captureProgress >= 1:
        capturee.ChangeTeam(builder.team, CUnit::ChangeCaptured)
        capturee.captureProgress = 0
        StopBuild(true)
```

Здесь `captureSpeed` в `CBuilder` — уже единицы за кадр (`unitDef->captureSpeed / GAME_SPEED`), так что формула работает в кадровых единицах ([`Builder.cpp#L103-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103-L118), `VERIFIED_SOURCE`).

Стоимость захвата:

- `modInfo.captureCostFactor` по умолчанию `{0, 0}`; в `gamedata/modrules.lua` парсится только `capture.energyCostFactor`, металлическая часть остаётся `0` (`SResourcePack` инициализируется нулём) ([`ModInfo.cpp#L87-L89`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L87-L89), [`ModInfo.cpp#L310-L318`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L310-L318), `VERIFIED_SOURCE`).
- В Lua экспортируется `Game.captureEnergyCostFactor` ([`LuaConstGame.cpp#L173-L175`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L173-L175), `VERIFIED_SOURCE`); `captureMetalCostFactor` отсутствует.
- В отличие от `cost` захвата, `resourceUseScaled = capturee->cost * captureFraction * captureCostFactor`: если фактор нулевой, захват бесплатный (стандартное поведение).

### Смена команды и события

`CUnit::ChangeTeam` ([`Unit.cpp#L1600-L1676`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600-L1676), `VERIFIED_SOURCE`):

1. Проверяет `NumUnitsByTeamAndDef(newteam, id) >= maxThisUnit` — при превышении возвращает `false` (лимит на тип юнита; общий `maxUnits` команды здесь не проверяется).
2. Вызывает `AllowUnitTransfer(this, newTeam, type == ChangeCaptured)`; при `false` захват не выполняется.
3. Уведомляет `UnitTaken(unit, oldTeam, newTeam)` и `eoh->UnitCaptured` (внешние AI); обновляет статистику (`unitsCaptured`/`unitsOutCaptured`).
4. Переносит вклад склада `storage` между командами (если не `beingBuilt`), меняет `team`, `allyteam`, `paletteIndex`, пересчитывает LOS (`SetLosStatus`) для всех allyteam.
5. Уведомляет `UnitGiven(unit, oldTeam, newTeam)` и `eoh->UnitGiven`.
6. Если команды не союзные — `ChangeTeamReset()`: останавливает атаки/цели по старому союзнику, очищает очередь команд и заказы фабрики ([`Unit.cpp#L1678-L1740`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1678-L1740), `VERIFIED_SOURCE`).

При провале захвата (`ChangeTeam` вернул `false`) `UpdateCapture` пишет предупреждение в лог (только для `gu->myTeam`) и сбрасывает `captureProgress = 0` ([`Builder.cpp#L520-L539`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L520-L539), `VERIFIED_SOURCE`).

```mermaid
sequenceDiagram
    participant B as CBuilder (CMD_CAPTURE)
    participant T as Target CUnit
    participant V as CUnit::ChangeTeam
    participant E as Lua/AI events

    loop каждый кадр, пока цель в радиусе и inBuildStance
        B->>B: AllowUnitBuildStep + AllowUnitCaptureStep
        B->>B: UseResources(cost * fraction * captureCostFactor)
        B->>T: captureProgress += step
    end
    B->>V: captureProgress >= 1 → ChangeTeam(newTeam, ChangeCaptured)
    V->>V: maxThisUnit check
    V->>E: AllowUnitTransfer(capture=true)
    V->>E: UnitTaken(old,new), eoh->UnitCaptured
    V->>V: storage/LOS/allyteam/team
    V->>E: UnitGiven(new,old), eoh->UnitGiven
    V->>V: ChangeTeamReset() если не allied
    B->>T: captureProgress = 0, StopBuild
```

## Lua API захвата

| API / call-in | Что делает | Статус |
|---|---|---|
| `Spring.GetUnitHealth(unitID)` | 4-е возвращаемое значение — `captureProgress` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4192-L4235`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4192-L4235) |
| `Spring.SetUnitHealth(unitID, {capture = value})` | Устанавливает `captureProgress` напрямую | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L2358-L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2358-L2405) |
| `Spring.TransferUnit(unitID, newTeamID [, given, adjustUnitLimit])` | Передаёт/захватывает юнит через `ChangeTeam`; при `given=false` тип `ChangeCaptured`; возвращает успех. `given` можно переопределить только при `FullCtrl`; `adjustUnitLimit=true` переносит слот лимита | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L2005-L2060`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2005-L2060) |
| `Spring.SetUnitTeam` | **Не существует**; используйте `TransferUnit` | `UNSUPPORTED` [`LuaSyncedCtrl.cpp#L128-L397`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L128-L397) |
| `SyncedCallins:AllowUnitCaptureStep(builderID, builderTeam, unitID, unitDefID, part)` | Дополнительный фильтр шага захвата (в дополнение к `AllowUnitBuildStep`) | `VERIFIED_SOURCE` [`LuaHandleSynced.cpp#L776-L830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L776-L830) |
| `SyncedCallins:AllowUnitTransfer(unitID, unitDefID, oldTeam, newTeam, capture)` | Финальный фильтр `ChangeTeam`; `capture=true` при захвате | `VERIFIED_SOURCE` [`LuaHandleSynced.cpp#L700-L737`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L700-L737) |
| `Callins:UnitTaken(unitID, unitDefID, oldTeam, newTeam)` / `UnitGiven(unitID, unitDefID, newTeam, oldTeam)` | Уведомления до/после фактической смены команды | `VERIFIED_SOURCE` [`LuaHandle.cpp#L1291-L1355`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1291-L1355) |
| `Spring.SetUnitNeutral(unitID, bool)` | Помечает юнит нейтральным (не Gaia); нейтральные не автоатакуются некоторыми механизмами | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L3612-L3621`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3612-L3621) |
| `Spring.SetUnitReclaimable` | Не относится к захвату; меняет `isReclaimable` | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L3629-L3642`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3629-L3642) |

Внешние AI получают события `EVENT_UNIT_GIVEN` / `EVENT_UNIT_CAPTURED` ([`AISEvents.h#L150-L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/AISEvents.h#L150-L190), `VERIFIED_SOURCE`), а `UnitCaptured`/`UnitGiven` отправляются из `ChangeTeam` ([`Unit.cpp#L1624-L1668`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1624-L1668), `VERIFIED_SOURCE`).

## Иллюстративный пример: пометить юнит захватываемым и ограничить захват

```lua
-- Не запускалось в движке; LuaRules (synced).
local uncapturable = {}   -- unitID -> true

function MarkUncapturable(unitID)
    uncapturable[unitID] = true
end

-- Разрешить захват только при технологии "capture_tech" у новой команды;
-- запретить захват отдельных юнитов (например, героев миссии).
function AllowUnitTransfer(unitID, unitDefID, oldTeam, newTeam, capture)
    if not capture then return true end
    if uncapturable[unitID] then return false end
    return Spring.GetTeamRulesParam(newTeam, "tech_capture") == true
end
```

> Штатной Lua-функции «сделать юнит некapturable» на уровне экземпляра нет; есть только `UnitDef.capturable` и `AllowUnitTransfer`/`AllowUnitCaptureStep` ([`UnitDef.cpp#L374-L380`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L374-L380), [`LuaHandleSynced.cpp#L700-L830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L700-L830), `VERIFIED_SOURCE`).

## Типичные ошибки и ограничения

- Захват не завершится, если у целевой команды достигнут `maxThisUnit` для этого `UnitDef`; общий лимит юнитов новой команды в `ChangeTeam` не проверяется ([`Unit.cpp#L1600-L1615`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600-L1615), `VERIFIED_SOURCE`).
- `ChangeTeamReset` очищает очередь команд и сбрасывает цели атаки по бывшим союзникам при захвате не-союзной команде ([`Unit.cpp#L1670-L1740`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1670-L1740), `VERIFIED_SOURCE`).
- `captureProgress` не обнуляется автоматически при отходе строителя; он сохраняется в поле юнита и виден через `GetUnitHealth`, пока захват не завершится/не сбросится. (См. `captureProgress` в `CUnit`; сброс в `UpdateCapture` после успеха/провала — [`Builder.cpp#L520-L539`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L520-L539), `VERIFIED_SOURCE`.)
- Захват требует `inBuildStance` скрипта строителя ([`Builder.cpp#L485-L491`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L485-L491), `VERIFIED_SOURCE`): если анимация/скрипт не выставляет `inBuildStance`, прогресс не идёт.

## Связанные разделы

- [repair-reclaim-assist.md](repair-reclaim-assist.md) — ремонт/реклейм/ресёррект.
- [../game-mechanics/teams-allies-diplomacy.md](../game-mechanics/teams-allies-diplomacy.md) — передача юнитов, `AllowUnitTransfer`, статистика.
- [../units/repair-reclaim-capture.md](../units/repair-reclaim-capture.md) — обзорная страница.
