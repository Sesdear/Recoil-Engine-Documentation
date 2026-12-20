# Захват юнитов (capture)

Страница объясняет нативный захват юнитов строителем в Recoil Engine `2026.11.11`: какие поля `UnitDef` включают захват, как растёт `captureProgress`, как считается стоимость (`capture.energyCostFactor`), как происходит смена команды (`CUnit::ChangeTeam`) и какие Lua-call-in'ы позволяют разрешить или запретить захват. Сначала — практические флаги, API и пример, затем C++-подробности и источники в закрытых блоках.

??? info "Источники и проверка достоверности"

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

1. Проверяет `NumUnitsByTeamAndDef(newteam, id) >= maxThisUnit` — при превышении возвращает `false` (лимит на тип юнита; общий `maxUnits` команды здесь не проверяется) ([`Unit.cpp#L1600-L1615`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600-L1615), `VERIFIED_SOURCE`).
2. Вызывает `AllowUnitTransfer(this, newTeam, type == ChangeCaptured)`; при `false` захват не выполняется.
3. Уведомляет `UnitTaken(unit, oldTeam, newTeam)` и `eoh->UnitCaptured` (внешние AI); обновляет статистику (`unitsCaptured`/`unitsOutCaptured`).
4. Переносит вклад склада `storage` между командами (если не `beingBuilt`), меняет `team`, `allyteam`, `paletteIndex`, пересчитывает LOS (`SetLosStatus`) для всех allyteam.
5. Уведомляет `UnitGiven(unit, oldTeam, newTeam)` и `eoh->UnitGiven`.
6. Если команды не союзные — `ChangeTeamReset()`: останавливает атаки/цели по старому союзнику, очищает очередь команд и заказы фабрики ([`Unit.cpp#L1670-L1740`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1670-L1740), [`Unit.cpp#L1678-L1740`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1678-L1740), `VERIFIED_SOURCE`).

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

## Практическая реализация и пример кода

Чтобы включить захват в своей игре:

1. В `units/<строитель>.lua` добавьте `canCapture = true` (и при необходимости `captureSpeed`, по умолчанию равный `workerTime`).
2. В `gamedata/modrules.lua` задайте `capture = { energyCostFactor = 0.5 }` (или оставьте `0`, чтобы захват был бесплатным).
3. Если нужно контролировать захват по технологии или запретить отдельные юниты, реализуйте `AllowUnitTransfer` и/или `AllowUnitCaptureStep` в synced `LuaRules`.

Иллюстративный synced-гаджет: разрешает захват только при технологии `capture_tech` у новой команды и запрещает захват отмеченных юнитов (например, героев миссии).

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

Для прямой передачи юнита из Lua используйте `Spring.TransferUnit(unitID, newTeamID, false, true)` (тип `ChangeCaptured`, с переносом слота лимита) или `true` для `ChangeGiven`; при захвате строителем движок сам вызовет `AllowUnitTransfer`.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `canCapture` | bool | `false` | Разрешает строителю команду `CMD_CAPTURE` (вместе с `captureSpeed > 0`) | `canCapture = true` |
| `captureSpeed` | number | `workerTime` (`buildSpeed`) | Скорость захвата; конвертируется в единицы за кадр | `captureSpeed = 50` |
| `capturable` | bool | `true` | Можно ли захватить этот юнит | `capturable = false` для героев |
| `CMD_CAPTURE` | int | `130` | ID команды захвата | `Spring.GiveOrderToUnit(id, CMD.CAPTURE, {targetID}, 0)` |
| `capture.energyCostFactor` (`modrules.lua`) | number | `0` | Множитель энергии за долю стоимости цели при захвате | `capture = { energyCostFactor = 0.5 }` |
| `Game.captureEnergyCostFactor` | number | `0` | Lua-значение фактора энергии (металлического фактора нет) | `Game.captureEnergyCostFactor` |
| `TransferUnit` `given` | bool | — (не задано явно) | Тип передачи: `false` — `ChangeCaptured`, `true` — `ChangeGiven`; переопределяется при `FullCtrl` | `Spring.TransferUnit(unitID, teamID, false, true)` |
| `TransferUnit` `adjustUnitLimit` | bool | `false` | Перенести слот лимита юнита новой команде | `true` |
| `AllowUnitCaptureStep(part)` | number | — | Доля прогресса захвата за шаг | `return part <= 0.01` |

## Проверка в игре

1. Создайте строителя с `canCapture = true` и юнита-цель с `capturable = true`; задайте в `gamedata/modrules.lua` `capture = { energyCostFactor = 0 }` для бесплатного захвата или ненулевой фактор для платного.
2. Запустите локальный матч с двумя командами (или создайте вражескую цель через `/cheat` и смену команды), подведите строителя к цели и выдайте `CMD.CAPTURE` с `{targetID}`.
3. Наблюдайте за процессом: `Spring.GetUnitHealth(targetID)` в 4-м возврате показывает `captureProgress` (растёт от 0 к 1).
4. После завершения проверьте смену команды: `Spring.GetUnitTeam(targetID)` должен стать командой строителя; в `infolog.txt` не должно быть предупреждения о провале `ChangeTeam`.
5. Проверьте отказ: включите `AllowUnitTransfer`, возвращающий `false`, убедитесь, что захват сбрасывается без смены команды; проверьте также случай, когда у новой команды достигнут `maxThisUnit`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Команда `CMD.CAPTURE` недоступна | `canCapture = false` или `captureSpeed <= 0` | Включите `canCapture = true` и положительный `captureSpeed`/`workerTime`; проверьте `AllowedCommand` |
| Захват не идёт, хотя строитель рядом | Цель в `beingBuilt`, невидима, тот же `team`, `capturable = false` или скрипт не выставляет `inBuildStance` | Проверьте `UnitDef.capturable`, `GetUnitTeam`, LOS и анимацию/скрипт строителя (`inBuildStance`) |
| `captureProgress` виден, но не растёт | Не хватает энергии при ненулевом `capture.energyCostFactor` или `AllowUnitCaptureStep`/`AllowUnitBuildStep` возвращает `false` | Проверьте `GetTeamResources`, `Game.captureEnergyCostFactor` и колбэки |
| Захват сбрасывается в конце | У новой команды достигнут `maxThisUnit` для этого `UnitDef` или `AllowUnitTransfer` вернул `false` | Проверьте лог и лимиты; в `ChangeTeam` общий лимит команды не проверяется, только лимит типа |
| После захвата у юнита пропали приказы/цели | Для не-союзной команды сработал `ChangeTeamReset` | Учитывайте сброс очереди и целей атаки по бывшим союзникам |
| Пытаетесь вызвать `Spring.SetUnitTeam` | Функции нет в API | Используйте `Spring.TransferUnit(unitID, newTeam, given, adjustUnitLimit)` |
| Не удаётся сделать некapturable один конкретный юнит через UnitDef | Нет per-instance API | Используйте `AllowUnitTransfer` и таблицу исключений в synced-гаджете |
| Прогресс захвата «застревает» после отхода строителя | `captureProgress` хранится в `CUnit` и не обнуляется автоматически при отходе | Сбрасывайте вручную через `SetUnitHealth(unitID, {capture = 0})` или учитывайте в логике |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **`UpdateCapture`.** `CBuilder::UpdateCapture` требует `inBuildStance` скрипта ([`Builder.cpp#L485-L491`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L485-L491), `VERIFIED_SOURCE`). Формула `captureMagicNumber = 150 + (capturee.buildTime / captureSpeed) * ((health + maxHealth) / maxHealth) * 0.4`; `captureProgressStep = 1 / captureMagicNumber`; `captureFraction = min(progress + step, 1) - progress`; `resourceUseScaled = capturee.cost * captureFraction * modInfo.captureCostFactor`; проверяются `AllowUnitBuildStep` и `AllowUnitCaptureStep`, затем `UseResources`; при достижении 1 вызывается `ChangeTeam(builder.team, CUnit::ChangeCaptured)`, прогресс обнуляется, вызывается `StopBuild(true)` ([`Builder.cpp#L485-L539`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L485-L539), `VERIFIED_SOURCE`). При провале `ChangeTeam` пишется предупреждение в лог (только `gu->myTeam`) и `captureProgress = 0` ([`Builder.cpp#L520-L539`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L520-L539), `VERIFIED_SOURCE`).

    **`CUnit::ChangeTeam`.** Проверяет `NumUnitsByTeamAndDef(newteam, id) >= maxThisUnit`; вызывает `AllowUnitTransfer(this, newTeam, type == ChangeCaptured)`; уведомляет `UnitTaken` и `eoh->UnitCaptured`; обновляет статистику `unitsCaptured`/`unitsOutCaptured`; переносит вклад `storage` между командами (если не `beingBuilt`), меняет `team`, `allyteam`, `paletteIndex`, пересчитывает LOS (`SetLosStatus`) для всех allyteam; уведомляет `UnitGiven` и `eoh->UnitGiven`; при несоюзных командах вызывает `ChangeTeamReset()` ([`Unit.cpp#L1600-L1740`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600-L1740), `VERIFIED_SOURCE`).

    **Стоимость и `modrules.lua`.** `captureCostFactor` по умолчанию `{0,0}`; `ModInfo.cpp#L310-L318` читает только `capture.energyCostFactor`, металлическая часть остаётся нулевой ([`ModInfo.cpp#L87-L89`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L87-L89), [`ModInfo.cpp#L310-L318`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L310-L318), `VERIFIED_SOURCE`). `Spring.SetUnitHealth(unitID, {capture = value})` напрямую пишет `unit->captureProgress` ([`LuaSyncedCtrl.cpp#L2358-L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2358-L2405), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - `UnitDef` и `modrules`: [`UnitDef.cpp#L374-L420`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L374-L420), [`ModInfo.cpp#L87-L89`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L87-L89), [`ModInfo.cpp#L310-L318`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L310-L318), [`LuaConstGame.cpp#L173-L175`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L173-L175).
    - Захват: [`Builder.cpp#L485-L539`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L485-L539), [`BuilderCAI.cpp#L841-L895`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L841-L895), [`BuilderCAI.cpp#L1607-L1660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1607-L1660), [`Unit.cpp#L1600-L1740`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600-L1740).
    - Lua API и call-in'ы: [`LuaSyncedCtrl.cpp#L2005-L2060`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2005-L2060), [`LuaSyncedCtrl.cpp#L2358-L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2358-L2405), [`LuaHandleSynced.cpp#L700-L830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L700-L830), [`LuaHandle.cpp#L1291-L1355`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1291-L1355).
    - `VERIFIED_SOURCE`: условия, формула, поведение `ChangeTeam` и API подтверждены по pinned-исходникам; `PARTIAL`: пример `AllowUnitTransfer` иллюстративный и в движке не запускался.

## Связанные материалы

- [index.md](index.md) — создание строителя и фабрики.
- [repair-reclaim-assist.md](repair-reclaim-assist.md) — ремонт/реклейм/ресёррект.
- [../game-mechanics/teams-allies-diplomacy.md](../game-mechanics/teams-allies-diplomacy.md) — передача юнитов, `AllowUnitTransfer`, статистика.
- [../game-mechanics/visibility-fog-of-war-los-radar-sonar.md](../game-mechanics/visibility-fog-of-war-los-radar-sonar.md) — требование видимости для area-захвата.
- [../units/repair-reclaim-capture.md](../units/repair-reclaim-capture.md) — обзорная страница.

## Следующий шаг

[Распад конструкций (construction decay) →](construction-decay.md)
