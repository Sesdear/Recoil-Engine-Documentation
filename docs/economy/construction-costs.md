# Стоимость и время строительства

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Формулы выведены из `CUnit::AddBuildPower`, `CBuilder::PreInit`, `CFactory::PreInit`, `UnitDef.cpp` и Lua API чтения/записи.

## Поля `UnitDef`, задающие стоимость и скорость

Парсер `UnitDef` ([`rts/Sim/Units/UnitDef.cpp#L308-L374`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L308-L374), `VERIFIED_SOURCE`):

| Тег UnitDef (алиас) | Поле C++ | Lua `UnitDefs[id]` | Значение по умолчанию | Примечание |
|---|---|---|---|---|
| `metalCost` (`buildCostMetal`) | `cost.metal` | `metalCost` | `0` | Отрицательное значение — `content_error` |
| `energyCost` (`buildCostEnergy`) | `cost.energy` | `energyCost` | `0` | Отрицательное значение — `content_error` |
| `buildTime` | `buildTime` | `buildTime` | `100` | `<= 0` — `content_error` |
| `workerTime` | `buildSpeed` | `buildSpeed` | `0` | **Не** `workertime` в Lua API; см. [`LuaUnitDefs.cpp#L760`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L760) |
| `health` (`maxDamage`) | `health` | `health` | `100` | Используется в `step` и здоровье |
| `buildDistance` | `buildDistance` | `buildDistance` | `128`, минимум `38` | Дистанция до буилди |
| `buildRange3D` | `buildRange3D` | `buildRange3D` | `false` | 3D-проверка дистанции |
| `maxThisUnit` (`unitRestricted`) | `maxThisUnit` | `maxThisUnit` | `MAX_UNITS` | Также ограничивается стартовым скриптом через `GetRestrictedUnitLimit` |
| `canBeAssisted` | `canBeAssisted` | `canBeAssisted` | `true` | `false` → `soloBuilder` |
| `canAssist` | `canAssist` | `canAssist` | `builder` | Помощь другим строителям |
| `canRepair`/`repairSpeed`/`maxRepairSpeed` | ... | ... | `canRepair = builder && repairSpeed > 0` | `repairSpeed` по умолчанию равен `buildSpeed` |
| `reclaimSpeed`, `resurrectSpeed`, `captureSpeed`, `terraformSpeed` | ... | ... | по умолчанию `buildSpeed` | См. [../construction/repair-reclaim-assist.md](../construction/repair-reclaim-assist.md) |

> **Ловушка имени.** В UnitDef-файле тег называется `workerTime`, а в Lua `UnitDefs[id]` поле называется `buildSpeed`; тега `workertime` в Lua-таблице нет ([`UnitDef.cpp#L363`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L363), [`LuaUnitDefs.cpp#L759-L766`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L759-L766), `VERIFIED_SOURCE`).

## Формула `AddBuildPower`

Строительство, ремонт и реклейм юнита идут через `CUnit::AddBuildPower(CUnit* builder, float amount)` ([`Unit.cpp#L2071-L2205`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2205), `VERIFIED_SOURCE`). Для строительства (`amount >= 0`, `beingBuilt`):

```text
step = min(amount / buildTime, 1.0 - buildProgress)
resourceUse = cost * step          -- SResourcePack(cost.metal * step, cost.energy * step)
если у команды строителя не хватает resourceUse:
    builderTeam.resPull += resourceUse
    выход (false)                  -- прогресса и списания нет
если AllowUnitBuildStep(builder, this, step) вернул false: выход
builder.UseResources(resourceUse)  -- списывает metal и energy
health += maxHealth * step         -- ограничивается maxHealth
buildProgress += step
если buildProgress >= 1: FinishedBuilding(false)
```

(`[`Unit.cpp#L2085-L2109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2085-L2109), `VERIFIED_SOURCE`).

Отсюда:

- **Полная стоимость** постройки при uninterrupted-стройке равна `cost.metal` и `cost.energy` (сумма `cost * step` по всем шагам = `cost * 1`).
- **Время постройки одним строителем** в секундах: `buildTime / buildPower`, где `buildPower` — `workerTime` строителя (или фабрики). Это следует из того, что `CBuilder::PreInit` переводит `buildSpeed = workerTime / GAME_SPEED` в единицы за кадр ([`Builder.cpp#L103-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103-L118)) и `CBuilder::Update` вызывает `AddBuildPower(this, buildSpeed)` каждый кадр (`GAME_SPEED = 30`); для фабрики аналогично `buildSpeed = unitDef->buildSpeed / GAME_SPEED` ([`Factory.cpp#L82-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L82-L90), [`Factory.cpp#L235-L280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L235-L280), `VERIFIED_SOURCE`). Формально за кадр `step = (workerTime / 30) / buildTime`, за 30 кадров — `workerTime / buildTime`, итого `buildTime / workerTime` секунд.
- **Несколько строителей** складывают вклад: каждый вызывает `AddBuildPower` со своей скоростью, `step` суммируется, пока `buildProgress < 1`. Предел — ресурсы команды (`HaveResources`), `buildProgress` и `maxThisUnit`/лимит команды ([`Unit.cpp#L2085-L2109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2085-L2109), `VERIFIED_SOURCE`).
- **Ремонт** использует `step = min(amount / buildTime, 1 - health/maxHealth)` и `resourceUse = cost * step * modInfo.repairCostFactor`; по умолчанию `repairCostFactor = (0, 0)`, то есть ремонт бесплатный ([`Unit.cpp#L2113-L2138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2113-L2138), [`ModInfo.cpp#L79-L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L79-L83), `VERIFIED_SOURCE`). Подробнее — [../construction/repair-reclaim-assist.md](../construction/repair-reclaim-assist.md).
- **Реклейм** возвращает `cost * (-step) * reclaimUnitEfficiency` и может требовать `reclaimUnitCostFactor * (-step)`; см. [../construction/repair-reclaim-assist.md](../construction/repair-reclaim-assist.md).
- **Стоимость ремонта/реклейма/ресёрректа/захвата** настраивается в `gamedata/modrules.lua` секциях `repair`, `reclaim`, `resurrect`, `capture` и экспортируется в `Game.*` ([`ModInfo.cpp#L267-L320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L267-L320), `VERIFIED_SOURCE`).

### Пример расчёта

Строитель с `workerTime = 180`, `buildTime` цели `900`, `metalCost = 300`, `energyCost = 150`:

- `step` за секунду = `180 / 900 = 0.2`;
- время = `900 / 180 = 5` секунд;
- расход металла = `300 / 5 = 60` metal/с, энергии = `150 / 5 = 30` energy/с (если ресурсов хватает);
- два таких строителя завершат объект за `2.5` с, суммарно потратив те же `300` metal и `150` energy.

Это следствие формул `AddBuildPower` и `PreInit` (`VERIFIED_SOURCE`); значения `workerTime`/`buildTime` — иллюстративные.

## Lua API стоимости и строителей

| API | Возвращает / делает | Ограничения | Статус |
|---|---|---|---|
| `Spring.GetUnitBuildParams(unitID, "buildRange"\|"buildDistance")` | `buildDistance` союзного строителя | Только `CBuilder`; для других `nil` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4877-L4913`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4877-L4913) |
| `Spring.GetUnitBuildParams(unitID, "buildRange3D")` | `true`, если проверка дистанции 3D | Только `CBuilder` | `VERIFIED_SOURCE` там же |
| `Spring.SetUnitBuildParams(unitID, "buildRange"\|"buildDistance"\|"buildRange3D", value)` | Меняет дальность/тип проверки | Только `CBuilder`, синхронизировано | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L3242-L3274`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3242-L3274) |
| `Spring.GetUnitCurrentBuildPower(unitID)` | Доля активности наночастиц `0..1` (`NanoPieceCache::GetBuildPower`) | **Не** `workerTime` и не скорость в ресурсах/с; только визуально-сглаженная активность | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4824-L4850`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4824-L4850), [`NanoPieceCache.h#L20-L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/NanoPieceCache.h#L20-L25) |
| `Spring.GetUnitEffectiveBuildRange(unitID [, buildeeDefID])` | `buildDistance + модель/радиус цели` | Для `CBuilderCAI`; без `buildeeDefID` возвращает `buildRange` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4762-L4816`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4762-L4816) |
| `Spring.GetUnitCosts(unitID)` | `buildTime, metalCost, energyCost` | Требует видимости (`ParseInLosUnit`) | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4323-L4339`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4323-L4339) |
| `Spring.GetUnitCostTable(unitID)` | `{metal=..., energy=...}, buildTime` | Требует видимости | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4349-L4370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4349-L4370) |
| `Spring.SetUnitCosts(unitID, {buildTime=..., metalCost=..., energyCost=...})` | Меняет стоимость/время существующего юнита; каждое значение минимум `1.0` | Синхронизировано; не меняет `UnitDef` | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L2100-L2142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2100-L2142) |
| `Spring.SetUnitBuildSpeed(unitID, buildSpeed [, repairSpeed, reclaimSpeed, resurrectSpeed, captureSpeed, terraformSpeed])` | Задаёт скорости в единицах/с; конвертирует в единицы/кадр | Для фабрики меняет только `buildSpeed`; для `CBuilder` — остальные параметры | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L3286-L3325`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3286-L3325) |
| `Spring.GetUnitIsBuilding(unitID)` | `buildeeUnitID` или `nil` | Работает для мобильных строителей и фабрик | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4640-L4665`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4640-L4665) |
| `Spring.GetUnitWorkerTask(unitID)` | `cmdID, targetID` текущей строительной задачи (ремонт/реклейм/ресёррект/захват/restore/стройка) | Не для движения; разрешает `CMD_REPAIR` в стройку/ремонт | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4730-L4805`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4730-L4805) |
| `Spring.GetUnitIsBeingBuilt(unitID)` | `beingBuilt, buildProgress` | Требует LOS | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4265-L4278`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4265-L4278) |
| `Spring.GetUnitHealth(unitID)` | `health, maxHealth, paralyzeDamage, captureProgress, buildProgress` | Для союзных/видимых | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4192-L4235`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4192-L4235) |

> **Расхождение документации `SetUnitBuildSpeed`.** Doc-комментарий перечисляет `captureSpeed` пятым параметром и не упоминает `resurrectSpeed`, но реализация читает: 3 — `repairSpeed`, 4 — `reclaimSpeed`, 5 — `resurrectSpeed`, 6 — `captureSpeed`, 7 — `terraformSpeed` ([`LuaSyncedCtrl.cpp#L3268-L3322`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3268-L3322), `VERIFIED_SOURCE`; комментарий `PARTIAL`).
>
> `Spring.GetUnitBuildParams` возвращает только дальность и `buildRange3D`, а не `workerTime`/`buildTime`/стоимость; скорость и стоимость берите из `UnitDefs[unitDefID]` или из `GetUnitCosts`/`GetUnitCostTable` ([`LuaSyncedRead.cpp#L4880-L4913`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4880-L4913), `VERIFIED_SOURCE`).

## Проверка доступности ресурсов

`Spring.GetTeamResources(teamID, "m"|"e")` возвращает `current, storage, pull, income, expense, share, sent, received, excess`. Для оценки «успеет ли строитель» обычно сравнивают `current / (expense - income)` или просто проверяют `current >= cost * step` на шаг. `expense`/`income` — окно последнего обновления раз в 30 кадров ([`LuaSyncedRead.cpp#L1833-L1890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833-L1890), [`Team.cpp#L254-L307`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L254-L307), `VERIFIED_SOURCE`). При нехватке ресурсов `AddBuildPower` не продвигает стройку и увеличивает `pull`; стройка стоит на месте, пока ресурсы не появятся (или не сработает decay — см. [../construction/construction-decay.md](../construction/construction-decay.md)).

## Иллюстративный пример: оценка времени и стоимости

```lua
-- Не запускалось в движке; LuaRules (synced/unsynced чтение UnitDefs доступно везде).
local function estimateBuild(teamID, builderID, unitDefID)
    local ud = UnitDefs[unitDefID]
    if not ud then return nil end
    local builderUnitDefID = Spring.GetUnitDefID(builderID)
    local bud = builderUnitDefID and UnitDefs[builderUnitDefID]
    if not bud or bud.buildSpeed <= 0 then return nil end

    local seconds = ud.buildTime / bud.buildSpeed
    local metalPerSec = ud.metalCost / seconds
    local energyPerSec = ud.energyCost / seconds

    local m, mStorage, _, mIncome, mExpense = Spring.GetTeamResources(teamID, "metal")
    local e, eStorage, _, eIncome, eExpense = Spring.GetTeamResources(teamID, "energy")
    -- ETA с учётом текущего сальдо; при отрицательном сальдо может быть nil.
    return seconds, metalPerSec, energyPerSec, m, e
end
```

Здесь `UnitDefs[unitDefID]` использует поля `buildTime`, `metalCost`, `energyCost`, `buildSpeed` ([`LuaUnitDefs.cpp#L692-L700`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L692-L700), [`LuaUnitDefs.cpp#L760`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L760), `VERIFIED_SOURCE`). Не запускайте тяжёлые расчёты на каждом кадре: кэшируйте `UnitDefs`.

## Связанные разделы

- [production.md](production.md) — очереди фабрик и отмена с возвратом.
- [../construction/index.md](../construction/index.md) — общий пайплайн строительства и `Allow*` call-in'ы.
- [../construction/buildpower-assist.md](../construction/buildpower-assist.md) — ассист, несколько строителей, ограничения.
- [../construction/construction-decay.md](../construction/construction-decay.md) — распад недостроенных объектов.
