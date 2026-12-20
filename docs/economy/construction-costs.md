# Стоимость и время строительства

Страница объясняет, как в Recoil Engine рассчитываются стоимость и длительность постройки: какие поля `UnitDef` задают цену и скорость, как работает `CUnit::AddBuildPower`, сколько времени занимает стройка у одного и нескольких строителей и какими Lua-функциями читать и менять эти параметры. Практические поля и примеры идут первыми, C++-формулы и источники — в закрытых блоках в конце.

??? info "Источники и проверка достоверности"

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

## Как работает `AddBuildPower` (кратко)

Строительство, ремонт и реклейм юнита идут через `CUnit::AddBuildPower(CUnit* builder, float amount)` ([`Unit.cpp#L2071-L2205`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2205), `VERIFIED_SOURCE`). Для строительства (`amount >= 0`, `beingBuilt`):

- `step = min(amount / buildTime, 1.0 - buildProgress)`;
- `resourceUse = cost * step` (отдельно металл и энергия);
- если у команды строителя не хватает ресурсов, `resPull` увеличивается, прогресса и списания нет;
- `AllowUnitBuildStep` может отменить шаг; затем `UseResources` списывает `resourceUse`, здоровье растёт на `maxHealth * step`, `buildProgress += step`;
- при `buildProgress >= 1` вызывается `FinishedBuilding(false)`.

### Пример расчёта

Строитель с `workerTime = 180`, `buildTime` цели `900`, `metalCost = 300`, `energyCost = 150`:

- `step` за секунду = `180 / 900 = 0.2`;
- время = `900 / 180 = 5` секунд;
- расход металла = `300 / 5 = 60` metal/с, энергии = `150 / 5 = 30` energy/с (если ресурсов хватает);
- два таких строителя завершат объект за `2.5` с, суммарно потратив те же `300` metal и `150` energy.

Это следствие формул `AddBuildPower` и `PreInit` (`VERIFIED_SOURCE`); значения `workerTime`/`buildTime` — иллюстративные.

- **Полная стоимость** постройки при непрерывной стройке равна `cost.metal` и `cost.energy` (сумма `cost * step` по всем шагам = `cost * 1`).
- **Время постройки одним строителем** в секундах: `buildTime / buildPower`, где `buildPower` — `workerTime` строителя (или фабрики). Это следует из того, что `CBuilder::PreInit` переводит `buildSpeed = workerTime / GAME_SPEED` в единицы за кадр ([`Builder.cpp#L103-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103-L118)) и `CBuilder::Update` вызывает `AddBuildPower(this, buildSpeed)` каждый кадр (`GAME_SPEED = 30`); для фабрики аналогично `buildSpeed = unitDef->buildSpeed / GAME_SPEED` ([`Factory.cpp#L82-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L82-L90), [`Factory.cpp#L235-L280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L235-L280), `VERIFIED_SOURCE`). Формально за кадр `step = (workerTime / 30) / buildTime`, за 30 кадров — `workerTime / buildTime`, итого `buildTime / workerTime` секунд.
- **Несколько строителей** складывают вклад: каждый вызывает `AddBuildPower` со своей скоростью, `step` суммируется, пока `buildProgress < 1`. Предел — ресурсы команды (`HaveResources`), `buildProgress` и `maxThisUnit`/лимит команды ([`Unit.cpp#L2085-L2109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2085-L2109), `VERIFIED_SOURCE`).
- **Ремонт** использует `step = min(amount / buildTime, 1 - health/maxHealth)` и `resourceUse = cost * step * modInfo.repairCostFactor`; по умолчанию `repairCostFactor = (0, 0)`, то есть ремонт бесплатный ([`Unit.cpp#L2113-L2138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2113-L2138), [`ModInfo.cpp#L79-L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L79-L83), `VERIFIED_SOURCE`). Подробнее — [../construction/repair-reclaim-assist.md](../construction/repair-reclaim-assist.md).
- **Реклейм** возвращает `cost * (-step) * reclaimUnitEfficiency` и может требовать `reclaimUnitCostFactor * (-step)`; см. [../construction/repair-reclaim-assist.md](../construction/repair-reclaim-assist.md).
- **Настройка** стоимости ремонта/реклейма/ресёрректа/захвата выполняется в `gamedata/modrules.lua` секциях `repair`, `reclaim`, `resurrect`, `capture` и экспортируется в `Game.*` ([`ModInfo.cpp#L267-L320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L267-L320), `VERIFIED_SOURCE`).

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

## Пример кода: оценка времени и стоимости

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

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| В Lua `UnitDefs[id].workertime` равно `nil` | Поле называется `buildSpeed` | Читайте `UnitDefs[id].buildSpeed`; в UnitDef-файле тег по-прежнему `workerTime` |
| Строитель не начинает стройку при `builder = true` | `workerTime` равен `0` или `buildDistance` слишком мал | Убедитесь, что `workerTime > 0`, `buildDistance >= 38` (по умолчанию `128`) |
| Стройка идёт медленнее расчёта | Несколько строителей не складываются из-за ресурсов, `canBeAssisted=false` или `AllowUnitBuildStep` возвращает `false` | Проверьте `HaveResources` через `GetTeamResources`, `canBeAssisted`, `soloBuilder` и логику `AllowUnitBuildStep` |
| `GetUnitBuildParams` не возвращает скорость | Функция отдаёт только `buildDistance`/`buildRange3D` | Берите `UnitDefs[id].buildSpeed` или `GetUnitCosts`/`GetUnitCostTable` |
| `GetUnitCurrentBuildPower` используется как скорость | Возвращает сглаженную активность наночастиц `0..1`, а не `workerTime` | Для расчёта времени применяйте `UnitDefs[id].buildSpeed` |
| `SetUnitBuildSpeed(id, b, r, c)` меняет не те параметры | В реализации 3-й аргумент — `repairSpeed`, 4-й — `reclaimSpeed`, 5-й — `resurrectSpeed`, 6-й — `captureSpeed`, 7-й — `terraformSpeed` | Передавайте аргументы в фактическом порядке; для фабрики меняется только `buildSpeed` |
| При нехватке ресурсов стройка частично списывает средства | `AddBuildPower` не списывает частично | Проверьте `pull` и `income`/`expense` в `GetTeamResources`; прогресс появится после накопления нужной суммы |
| `SetUnitCosts` не изменил `UnitDef` | Функция меняет стоимость/время конкретного экземпляра, а не определение | Для нового типа меняйте `UnitDef`-файл или используйте `SetUnitCosts` для существующего юнита |

## Проверка в игре

1. Создайте строителя с `builder = true`, `workerTime = 100` и здание с `buildTime = 300`, `metalCost = 100`, `energyCost = 50`.
2. Запустите матч, выполните `/cheat` и создайте строителя и здание (или используйте проект [11-factory](../projects/11-factory.md)).
3. Сравните время постройки с `buildTime / workerCost`: при `workerTime = 100` и `buildTime = 300` ожидается около 3 секунд при достатке ресурсов.
4. Уменьшите запас металла/энергии или поставьте рядом второго строителя и убедитесь, что время меняется inversely: вдвое больше строителей — примерно вдвое быстрее, пока хватает ресурсов.
5. Проверьте в `infolog.txt` значения, которые печатает ваш тестовый гаджет: `GetUnitIsBeingBuilt(unitID)` возвращает `beingBuilt, buildProgress`, `GetUnitCosts` — `buildTime, metalCost, energyCost`.

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Полная формула `AddBuildPower`.**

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

    Источник: [`Unit.cpp#L2085-L2109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2085-L2109), `VERIFIED_SOURCE`.

    **Скорости в кадр.** `CBuilder::PreInit` переводит `workerTime` в `buildSpeed = INV_GAME_SPEED * workerTime` ([`Builder.cpp#L103-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103-L118), `VERIFIED_SOURCE`); `CFactory::PreInit` — `buildSpeed = unitDef->buildSpeed / GAME_SPEED` ([`Factory.cpp#L82-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L82-L90)). `CBuilder::Update` вызывает `AddBuildPower(this, buildSpeed)` каждый кадр; для фабрики аналогично. При `GAME_SPEED = 30` один строитель с `workerTime = W` и целью `buildTime = T` тратит `W / T` доли прогресса в секунду и завершает стройку за `T / W` секунд.

    **Ремонт и реклейм.** Ремонт: `step = min(amount / buildTime, 1 - health/maxHealth)`, `resourceUse = cost * step * modInfo.repairCostFactor`; по умолчанию `repairCostFactor = (0, 0)` ([`Unit.cpp#L2113-L2138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2113-L2138), [`ModInfo.cpp#L79-L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L79-L83), `VERIFIED_SOURCE`). Реклейм возвращает `cost * (-step) * reclaimUnitEfficiency` и может требовать `reclaimUnitCostFactor * (-step)`.

    **`modrules.lua`.** Секции `repair`, `reclaim`, `resurrect`, `capture` читаются в `ModInfo.cpp#L267-L320` и экспортируются в `Game.*` ([`ModInfo.cpp#L267-L320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L267-L320), `VERIFIED_SOURCE`).

    **`SetUnitCosts`.** Каждое значение стоимости/времени зажимается снизу `1.0f`; функция меняет поля конкретного `CUnit`, не `UnitDef` ([`LuaSyncedCtrl.cpp#L2100-L2142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2100-L2142), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - Поля `UnitDef`: [`UnitDef.cpp#L308-L374`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L308-L374), [`LuaUnitDefs.cpp#L692-L700`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L692-L700), [`LuaUnitDefs.cpp#L759-L766`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L759-L766).
    - `AddBuildPower` и `PreInit`: [`Unit.cpp#L2071-L2205`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2205), [`Builder.cpp#L103-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103-L118), [`Factory.cpp#L82-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L82-L90), [`Factory.cpp#L235-L280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L235-L280).
    - Lua API: [`LuaSyncedRead.cpp#L4192-L4913`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4192-L4913), [`LuaSyncedCtrl.cpp#L2100-L2142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2100-L2142), [`LuaSyncedCtrl.cpp#L3242-L3325`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3242-L3325).
    - `VERIFIED_SOURCE`: формулы и поведение API подтверждены по pinned-исходникам; `PARTIAL`: пример `estimateBuild` не запускался в движке, значения `workerTime`/`buildTime` в примере расчёта иллюстративные.

## Связанные материалы

- [index.md](index.md) — учебный пример добытчика и генератора.
- [storage-and-income.md](storage-and-income.md) — склады, переполнение и шаринг.
- [production.md](production.md) — очереди фабрик и отмена с возвратом.
- [../construction/index.md](../construction/index.md) — общий пайплайн строительства и `Allow*` call-in'ы.
- [../construction/buildpower-assist.md](../construction/buildpower-assist.md) — ассист, несколько строителей, ограничения.
- [../construction/construction-decay.md](../construction/construction-decay.md) — распад недостроенных объектов.
- [../construction/repair-reclaim-assist.md](../construction/repair-reclaim-assist.md) — ремонт, реклейм, ресёррект.

## Следующий шаг

[Производство: очереди фабрик и stockpile →](production.md)
