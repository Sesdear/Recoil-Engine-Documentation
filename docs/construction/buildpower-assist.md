# Build power, assist и несколько строителей

Страница объясняет, что такое **build power** в Recoil Engine, как скорость `workerTime` складывается при нескольких строителях, как работает assist через `CMD.REPAIR`/`CMD.GUARD` и какие ограничения действуют на ремонт, стройку и лимиты. Сначала — практическое описание и Lua API, затем C++-механизм и источники в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Термин **build power** в документации движка соответствует полю `workerTime` в UnitDef и `buildSpeed` в C++/Lua `UnitDefs`.

## Что такое build power

- В UnitDef тег называется `workerTime`, парсер пишет его в `UnitDef::buildSpeed` ([`UnitDef.cpp#L363`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L363), `VERIFIED_SOURCE`). В Lua он виден как `UnitDefs[id].buildSpeed` ([`LuaUnitDefs.cpp#L760`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L760), `VERIFIED_SOURCE`).
- При создании строителя/фабрики значение переводится в единицы за кадр: `CBuilder::PreInit` делает `buildSpeed = INV_GAME_SPEED * unitDef->buildSpeed` (и так же для repair/reclaim/resurrect/capture/terraform), `CFactory::PreInit` — `unitDef->buildSpeed / GAME_SPEED` ([`Builder.cpp#L103-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103-L118), [`Factory.cpp#L82-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L82-L90), `VERIFIED_SOURCE`).
- Формула шага в `CUnit::AddBuildPower`: `step = min(amount / buildTime, 1 - progress)` для стройки; списание `cost * step`; для ремонта `step = min(amount / buildTime, 1 - health/maxHealth)` со стоимостью `cost * step * repairCostFactor` ([`Unit.cpp#L2071-L2143`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2143), `VERIFIED_SOURCE`). Время постройки одним строителем: `buildTime / workerTime` секунд (см. [../economy/construction-costs.md](../economy/construction-costs.md)).

## Несколько строителей и stacking

- **Стройка складывается.** Каждый строитель в каждом кадре вызывает `curBuildee->AddBuildPower(this, buildSpeed)`; `step` от каждого прибавляется к `buildProgress`, пока не достигнет `1.0` ([`Builder.cpp#L298-L365`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L298-L365), [`Unit.cpp#L2085-L2109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2085-L2109), `VERIFIED_SOURCE`). Пределы — наличие ресурсов у команды (`HaveResources`), `buildProgress` и лимиты юнитов.
- **Ассист без отдельной команды.** `CMD.ASSIST` в `Command.h` отсутствует ([`Command.h#L14-L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L14-L52), `UNSUPPORTED` как отдельный ID). Вместо него используется `CMD_REPAIR` (40): в конструкторе `CBuilderCAI` при `canRepair` создаётся команда «Repair», иначе при `canAssist` — та же `CMD_REPAIR`, но с названием «Assist» ([`BuilderCAI.cpp#L93-L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L93-L130), `VERIFIED_SOURCE`). `ExecuteRepair` обрабатывает и ремонт, и помощь недостроенному юниту (`SetRepairTarget` → `AddBuildPower`).
- **`canAssist` и `canBeAssisted`.** `CBuilder::CanAssistUnit` требует `unitDef->canAssist`, совпадения `UnitDef` (если передан), `u->beingBuilt`, `buildProgress < 1` и `soloBuilder == nullptr || soloBuilder == this` ([`Builder.cpp#L121-L139`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L121-L139), `VERIFIED_SOURCE`). Если у цели `UnitDef.canBeAssisted = false`, `CFactory::StartBuild` или `CBuilder::StartBuild` назначают `soloBuilder` (для фабрики — при `!unitDef->canBeAssisted`; для строителя — `SetSoloBuilder(this, this->unitDef)`), и только этот строитель может продолжать стройку ([`Factory.cpp#L223-L235`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L223-L235), [`Builder.cpp#L860-L880`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L860-L880), `VERIFIED_SOURCE`).
- **Особенность `canAssist = false` у мобильного строителя.** В комментарии `UnitDef.cpp` прямо указано: такой строитель может поставить нанофрейм и вливать в него build power, но не сможет возобновить стройку после перерыва и не сможет помогать чужим нанофреймам ([`UnitDef.cpp#L403-L415`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L403-L415), `VERIFIED_SOURCE`).
- **Guard как assist.** В `CBuilderCAI::ExecuteGuard` строитель, охраняющий другого строителя/фабрику, проверяет текущую задачу guardee и при необходимости кладёт себе внутренний `CMD_REPAIR` на `curBuild`, помогает с терраформингом (`HelpTerraform`), реклеймом или ресёрректом; для фабрики — помогает её `curBuild` ([`BuilderCAI.cpp#L897-L1007`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L897-L1007), `VERIFIED_SOURCE`).

## Ограничения

| Ограничение | Поведение | Источник | Статус |
|---|---|---|---|
| `maxRepairSpeed` | В `UpdateBuild` для ремонта скорость ограничена `min(repairSpeed, unitDef->maxRepairSpeed * 0.5f - curBuildee->repairAmount)`; `repairAmount` сбрасывается в начале каждого `SlowUpdate` (раз в 15 кадров) | [`Builder.cpp#L329-L333`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L329-L333), [`Unit.cpp#L1071-L1084`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1071-L1084), [`Unit.cpp#L2113-L2138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2113-L2138) | `VERIFIED_SOURCE` |
| Нехватка ресурсов | `AddBuildPower` не списывает частично: если `HaveResources(resourceUse)` ложно, прогресс не растёт, в `resPull` добавляется запрошенное | [`Unit.cpp#L2085-L2109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2085-L2109) | `VERIFIED_SOURCE` |
| `AllowUnitBuildStep` | Вызывается на каждом шаге каждого строителя (и для стройки, и для ремонта, и для реклейма); возврат `false` останавливает прогресс | [`LuaHandleSynced.cpp#L737-L774`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L737-L774), [`Unit.cpp#L2093-L2132`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2093-L2132) | `VERIFIED_SOURCE` |
| `AllowBuilderHoldFire` | `CUnit::TempHoldFire` сначала выходит, если у юнита нет оружия (`weapons.empty()`), и только затем вызывает call-in; для безоружных строителей он не срабатывает | [`Unit.cpp#L2454-L2467`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2454-L2467), [`LuaHandleSynced.cpp#L1278-L1320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1278-L1320) | `VERIFIED_SOURCE` |
| `buildDistance` | Минимум `38` эльмов; проверка 3D/2D задаётся `buildRange3D` | [`UnitDef.cpp#L358-L362`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L358-L362), [`BuilderCAI.cpp#L237-L245`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L237-L245) | `VERIFIED_SOURCE` |
| `canBeAssisted = false` | Только `soloBuilder` может продолжать стройку; остальные строители не смогут ассистить | [`Builder.cpp#L121-L139`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L121-L139), [`Factory.cpp#L223-L235`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L223-L235) | `VERIFIED_SOURCE` |
| Лимит типа/команды | `maxThisUnit` проверяется в `CBuilder::StartBuild` и `CFactory::QueueBuild`; общий лимит команды — `AtUnitLimit()` | [`Builder.cpp#L835-L845`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L835-L845), [`Factory.cpp#L313-L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L313-L335) | `VERIFIED_SOURCE` |

## Lua API, связанное с build power

| API | Фактическое поведение | Статус |
|---|---|---|
| `Spring.GetUnitBuildParams(unitID, "buildRange"\|"buildDistance"\|"buildRange3D")` | Возвращает дальность или 3D-флаг **только для союзного `CBuilder`**; скорости/стоимости не возвращает | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4877-L4913`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4877-L4913) |
| `Spring.SetUnitBuildParams(unitID, "buildDistance"\|"buildRange"\|"buildRange3D", value)` | Меняет дальность/3D-флаг у `CBuilder` | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L3242-L3274`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3242-L3274) |
| `Spring.GetUnitEffectiveBuildRange(unitID [, buildeeDefID])` | `buildDistance + радиус модели цели`; без defID — просто `buildDistance` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4762-L4816`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4762-L4816) |
| `Spring.GetUnitCurrentBuildPower(unitID)` | Возвращает `NanoPieceCache::GetBuildPower()` — сглаженную долю активности наночастиц `0..1`, **не** `workerTime` и не ресурсы/с | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4824-L4850`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4824-L4850), [`NanoPieceCache.h#L20-L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/NanoPieceCache.h#L20-L25) |
| `Spring.SetUnitBuildSpeed(unitID, buildSpeed [, repairSpeed, reclaimSpeed, resurrectSpeed, captureSpeed, terraformSpeed])` | Значения в единицах/с; 5-й аргумент — `resurrectSpeed`, 6-й — `captureSpeed`, 7-й — `terraformSpeed` (doc-комментарий пропускает resurrect). Для `CFactory` меняется только `buildSpeed` | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L3286-L3325`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3286-L3325); doc `PARTIAL` |
| `Spring.GetUnitWorkerTask(unitID)` | Возвращает `cmdID, targetID` реальной строительной задачи (учитывает assist/guard), а не просто голову очереди | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4730-L4805`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4730-L4805) |
| `Spring.GetUnitIsBuilding(unitID)` / `GetUnitIsBeingBuilt(unitID)` / `GetUnitInBuildStance(unitID)` | `buildeeID` / `beingBuilt, buildProgress` / флаг `inBuildStance` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4640-L4665`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4640-L4665), [`LuaSyncedRead.cpp#L4265-L4278`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4265-L4278), [`LuaSyncedRead.cpp#L4921-L4935`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4921-L4935) |

## Как ассистить из Lua

```lua
-- Иллюстративно (не запускалось): отправить 4 строителей помогать цели.
-- Для помощи недостроенному юниту/ремонту используется CMD.REPAIR (для canAssist-строителей это и есть Assist).
local helpers = { ... }        -- список UnitID строителей
local targetID = ...           -- недостроенный юнит или цель ремонта
for _, builderID in ipairs(helpers) do
    Spring.GiveOrderToUnit(builderID, CMD.REPAIR, { targetID }, 0)
end

-- Альтернатива: guard на строителя/фабрику — строитель сам будет помогать её текущей стройке.
for _, builderID in ipairs(helpers) do
    Spring.GiveOrderToUnit(builderID, CMD.GUARD, { targetID }, CMD.OPT_SHIFT)
end
```

`CMD.REPAIR = 40`, `CMD.GUARD = 25`, `CMD.OPT_SHIFT = 32` ([`LuaConstCMD.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp), `VERIFIED_SOURCE`). `CMD.REPAIR` допускается только если `canRepair` или `canAssist` (`AllowedCommand`) ([`CommandAI.cpp#L637-L815`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L637-L815), `VERIFIED_SOURCE`). Для немедленного выполнения без очереди передайте `options = 0`; с `CMD.OPT_SHIFT` команда встанет в очередь.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `workertime` (`buildSpeed`) | number | `0` | Build power строителя/фабрики | `workerTime = 100` |
| `buildspeed` в Lua `UnitDefs[id]` | number | `0` | То же значение для чтения в Lua | `UnitDefs[id].buildSpeed` |
| `canassist` (`canAssist`) | bool | `builder` | Разрешает assist | `canassist = true` |
| `canbeassisted` (`canBeAssisted`) | bool | `true` | Разрешает другим помогать этому юниту | `canbeassisted = false` |
| `maxrepairspeed` (`maxRepairSpeed`) | number | — | Ограничение суммарной скорости ремонта | `maxrepairSpeed = 100` |
| `repairSpeed` | number | `workerTime` | Скорость ремонта | `repairSpeed = 50` |
| `buildDistance` | number | `128`, минимум `38` | Дистанция строительных работ | `buildDistance = 160` |
| `buildRange3D` | bool | `false` | Сферическая проверка дистанции | `buildRange3D = true` |
| `CMD.REPAIR` | int | `40` | Команда ремонта/assist | `Spring.GiveOrderToUnit(id, CMD.REPAIR, {targetID}, 0)` |
| `CMD.GUARD` | int | `25` | Охрана/помощь строителю или фабрике | `Spring.GiveOrderToUnit(id, CMD.GUARD, {targetID}, 0)` |
| `buildSpeed` в `SetUnitBuildSpeed` | number | — | Новая скорость в единицах/с; для фабрики меняется только она | `Spring.SetUnitBuildSpeed(unitID, 120)` |

## Проверка в игре

1. Создайте строителя с `builder = true`, `workertime = 100` и здание с `buildTime = 600`.
2. Запустите матч, выполните `/cheat`, создайте одного строителя и поставьте здание; замерьте время (ориентировочно 6 секунд при достатке ресурсов).
3. Создайте второго такого же строителя и отправьте его на тот же нанофрейм через `CMD.REPAIR` или `CMD.GUARD`; время должно сократиться примерно вдвое, суммарный расход ресурсов останется прежним.
4. Проверьте `Spring.GetUnitWorkerTask(builderID)` и `Spring.GetUnitIsBuilding(builderID)`: они показывают реальную цель, включая assist.
5. Убедитесь, что при нехватке ресурсов стройка останавливается, а `pull` в `Spring.GetTeamResources` растёт.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Второй строитель не помогает | У цели `canBeAssisted = false` (назначен `soloBuilder`) или у помощника `canAssist = false` | Проверьте `UnitDefs[defID].canAssist`/`canBeAssisted` и `GetUnitWorkerTask` |
| Строитель с `canAssist = true`, `canRepair = false` не выполняет `CMD_REPAIR` | `CBuilderCAI::ExecuteRepair` первой строкой проверяет `canRepair` и выходит | Не отключайте `canRepair` у ассистента; см. [repair-reclaim-assist.md](repair-reclaim-assist.md) |
| `GetUnitCurrentBuildPower` показывает не скорость | Возвращает сглаженную активность наночастиц `0..1` | Для скорости используйте `UnitDefs[id].buildSpeed` |
| `GetUnitBuildParams` возвращает `nil` | Функция работает только для союзного `CBuilder`; для фабрики или без параметра имени вернёт nil | Проверьте тип юнита и передавайте `"buildDistance"`/`"buildRange3D"` |
| `AllowUnitBuildStep` вызывает лаги | Колбэк вызывается каждый шаг каждого строителя | Держите проверку O(1), без поиска юнитов и тяжёлых циклов; кэшируйте в `RulesParam` |
| `SetUnitBuildSpeed` меняет не тот параметр | Порядок аргументов: 5-й — `resurrectSpeed`, 6-й — `captureSpeed`, 7-й — `terraformSpeed` | Сверьтесь с таблицей Lua API выше |
| Строитель не начинает работу из-за дистанции | `buildDistance` меньше 38 или неверный `buildRange3D` | Задайте `buildDistance >= 38`, при необходимости включите 3D-проверку |
| Ассист через `CMD.GUARD` нестабилен | `ExecuteGuard` периодически ищет цель и перемещает строителя | Для статичного набора используйте явный `CMD.REPAIR` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Скорости в кадр и формулы.** `CBuilder::PreInit` умножает `unitDef->buildSpeed`, `repairSpeed`, `reclaimSpeed`, `resurrectSpeed`, `captureSpeed`, `terraformSpeed` на `INV_GAME_SPEED`; `CFactory::PreInit` делит `unitDef->buildSpeed` на `GAME_SPEED` ([`Builder.cpp#L103-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103-L118), [`Factory.cpp#L82-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L82-L90), `VERIFIED_SOURCE`).

    Стройка: `step = min(amount / buildTime, 1 - buildProgress)`, `resourceUse = cost * step`; при нехватке ресурсов `resPull += resourceUse`, прогресса нет; при `AllowUnitBuildStep == false` шаг отменяется; затем `UseResources`, `health += maxHealth * step`, `buildProgress += step`; при `buildProgress >= 1` — `FinishedBuilding(false)` ([`Unit.cpp#L2085-L2109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2085-L2109), `VERIFIED_SOURCE`).

    Ремонт: `step = min(amount / buildTime, 1 - health/maxHealth)`, стоимость `cost * step * modInfo.repairCostFactor`; по умолчанию фактор нулевой ([`Unit.cpp#L2113-L2138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2113-L2138), [`ModInfo.cpp#L79-L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L79-L83), `VERIFIED_SOURCE`). В `CBuilder::UpdateBuild` для ремонта `adjBuildSpeed = min(repairSpeed, unitDef->maxRepairSpeed * 0.5f - curBuildee->repairAmount)`; `repairAmount` обнуляется в начале `SlowUpdate` ([`Builder.cpp#L324-L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L324-L335), [`Unit.cpp#L1071-L1084`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1071-L1084), [`Unit.cpp#L2129-L2133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2129-L2133), `VERIFIED_SOURCE`).

    **`AllowBuilderHoldFire`.** `CUnit::TempHoldFire` выходит раньше, если у юнита нет оружия (`weapons.empty()`), поэтому для безоружных строителей колбэк не срабатывает ([`Unit.cpp#L2454-L2467`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2454-L2467), [`LuaHandleSynced.cpp#L1278-L1320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1278-L1320), `VERIFIED_SOURCE`).

    **Производительность.** `AllowUnitBuildStep` вызывается на каждом шаге каждого строителя; `GetUnitBuildParams`/`GetUnitCurrentBuildPower`/`GetUnitWorkerTask` — читающие вызовы, но UI может вызывать их каждый кадр для многих юнитов. Кэшируйте результаты и не делайте поиск по карте в горячих колбэках.

??? info "Источники и проверка достоверности"

    - `AddBuildPower` и строители: [`Unit.cpp#L2071-L2143`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2143), [`Builder.cpp#L103-L365`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103-L365), [`BuilderCAI.cpp#L93-L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L93-L130), [`BuilderCAI.cpp#L897-L1007`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L897-L1007).
    - Лимиты и флаги: [`UnitDef.cpp#L358-L415`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L358-L415), [`Factory.cpp#L82-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L82-L90), [`Factory.cpp#L223-L235`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L223-L235).
    - Lua API: [`LuaSyncedRead.cpp#L4265-L4935`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4265-L4935), [`LuaSyncedCtrl.cpp#L3242-L3325`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3242-L3325).
    - `VERIFIED_SOURCE`: формулы, ограничения и поведение API подтверждены по pinned-исходникам; `PARTIAL`: пример Lua-ассиста иллюстративный и не запускался в движке.

## Связанные материалы

- [index.md](index.md) — создание строителя, фабрики и очереди.
- [../economy/construction-costs.md](../economy/construction-costs.md) — формулы стоимости/времени.
- [factories-and-queues.md](factories-and-queues.md) — очереди и отмена производства.
- [repair-reclaim-assist.md](repair-reclaim-assist.md) — ремонт, реклейм, ресёррект и assist.
- [construction-decay.md](construction-decay.md) — распад недостроенных объектов.

## Следующий шаг

[Фабрики, очереди и команды →](factories-and-queues.md)
