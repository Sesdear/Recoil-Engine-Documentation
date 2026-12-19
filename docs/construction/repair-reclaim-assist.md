# Ремонт, реклейм, ресёррект и assist

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Разобраны команды `CMD_REPAIR`/`CMD_RECLAIM`/`CMD_RESURRECT`/`CMD_GUARD`, `CUnit::AddBuildPower`, `CFeature::AddBuildPower`, `CBuilder::Update*`, `CBuilderCAI::Execute*`, `modrules.lua` и Lua API.

## Команды и флаги `UnitDef`

Константы команд ([`Command.h#L14-L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L14-L52), `VERIFIED_SOURCE`): `CMD_REPAIR = 40`, `CMD_RECLAIM = 90`, `CMD_RESURRECT = 125`, `CMD_CAPTURE = 130`, `CMD_RESTORE = 110`, `CMD_GUARD = 25`. Отдельной команды `CMD.ASSIST` в движке **нет** (`UNSUPPORTED`; см. [`Command.h#L14-L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L14-L52)); assist — это тот же `CMD_REPAIR` для строителя с `canAssist` ([`BuilderCAI.cpp#L107-L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L107-L130), `VERIFIED_SOURCE`).

Флаги и скорости ([`UnitDef.cpp#L344-L420`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L344-L420), `VERIFIED_SOURCE`):

- `repairSpeed`/`reclaimSpeed`/`resurrectSpeed`/`captureSpeed`/`terraformSpeed` по умолчанию равны `buildSpeed` (`workerTime`);
- `canRepair = canRepair (default builder) && repairSpeed > 0`;
- `canReclaim = canReclaim (default builder) && reclaimSpeed > 0`;
- `canResurrect = canResurrect (default false) && resurrectSpeed > 0`;
- `canCapture = canCapture (default false) && captureSpeed > 0`;
- `canRestore = canRestore (default builder) && terraformSpeed > 0`;
- `canSelfRepair` по умолчанию `false`;
- `capturable`, `repairable`, `reclaimable` — по умолчанию `true`.

> **Важная особенность `ExecuteRepair`:** в `CBuilderCAI::ExecuteRepair` первой строкой стоит `if (!owner->unitDef->canRepair) return;` ([`BuilderCAI.cpp#L769-L775`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L769-L775), `VERIFIED_SOURCE`). Несмотря на то, что конструктор и `AllowedCommand` допускают `CMD_REPAIR` при одном `canAssist`, строитель с `canAssist=true, canRepair=false` не выполнит команду (и команда не завершится). В обычной конфигурации `canRepair` истинен для любого `builder` (`repairSpeed > 0` по умолчанию), так что assist работает; если отключаете `canRepair` — учитывайте этот нюанс.

## Единый механизм `AddBuildPower`

Стройка, ремонт и реклейм юнита идут через `CUnit::AddBuildPower(CUnit* builder, float amount)` ([`Unit.cpp#L2071-L2215`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2215), `VERIFIED_SOURCE`). Краткая таблица (формулы — из этого метода):

| Ветка | Условие | Шаг | Стоимость/возврат |
|---|---|---|---|
| Стройка | `amount >= 0`, `beingBuilt` | `min(amount/buildTime, 1 - buildProgress)` | `cost * step` списывается; `health += maxHealth*step` |
| Ремонт | `amount >= 0`, не `beingBuilt`, `health < maxHealth` | `min(amount/buildTime, 1 - health/maxHealth)` | `cost * step * repairCostFactor` |
| Реклейм юнита | `amount < 0` | `max(amount/buildTime, -buildProgress)` (отрицательный) | `reclaimUnitCostFactor` списывается, `reclaimUnitEfficiency` возвращается; см. ниже |

Во всех ветках вызывается `AllowUnitBuildStep(builder, unit, step)`; при `false` прогресс и расход не происходят. При нехватке ресурсов `HaveResources` возвращает `false`, `builderTeam.resPull += resourceUse`, и метод выходит (частичного списания нет) ([`Unit.cpp#L2085-L2138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2085-L2138), `VERIFIED_SOURCE`).

## Ремонт

- Ремонт доступен, если цель `repairable`, `health < maxHealth`; саморемонт требует `canSelfRepair` ([`BuilderCAI.cpp#L807-L822`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L807-L822), `VERIFIED_SOURCE`).
- Стоимость по умолчанию нулевая: `repairCostFactor = {0,0}`; в `modrules.lua` парсится только `repair.energyCostFactor` ([`ModInfo.cpp#L79-L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L79-L83), [`ModInfo.cpp#L293-L300`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L293-L300), `VERIFIED_SOURCE`). `Game.repairEnergyCostFactor` экспортируется в Lua ([`LuaConstGame.cpp#L169-L171`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L169-L171), `VERIFIED_SOURCE`).
- Ограничение скорости ремонта: `CBuilder::UpdateBuild` использует `adjBuildSpeed = min(repairSpeed, unitDef->maxRepairSpeed * 0.5f - curBuildee->repairAmount)`; `repairAmount` копится в `AddBuildPower` и обнуляется в начале каждого `SlowUpdate` ([`Builder.cpp#L324-L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L324-L335), [`Unit.cpp#L1071-L1084`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1071-L1084), [`Unit.cpp#L2129-L2133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2129-L2133), `VERIFIED_SOURCE`).
- `CMD_REPAIR` с area-параметрами ищет цель через `FindRepairTargetAndRepair`; при `attackEnemy` (используется в `FIGHT`/guard) может переключаться на атаку врагов ([`BuilderCAI.cpp#L789-L840`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L789-L840), [`BuilderCAI.cpp#L1662-L1783`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1662-L1783), `VERIFIED_SOURCE`).

## Реклейм

### Юниты

Ветка `amount < 0` в `CUnit::AddBuildPower` ([`Unit.cpp#L2144-L2203`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2144-L2203), `VERIFIED_SOURCE`):

- `AllowedReclaim(builder)`: юнит должен быть `isReclaimable` (`reclaimable`); для достроенных юнитов проверяются `modinfo.reclaimAllowAllies` и `reclaimAllowEnemies` (оба по умолчанию `true`) ([`Unit.cpp#L2217-L2234`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2217-L2234), `VERIFIED_SOURCE`).
- `reclaimUnitMethod = 0`: постепенный возврат `cost * -step * reclaimUnitEfficiency`, юнит превращается в нанофрейм (`TurnIntoNanoframe` → `UnitReverseBuilt`), здоровье/прогресс уменьшаются.
- `reclaimUnitMethod = 1` (по умолчанию): ресурсы возвращаются разом при достижении нуля `buildProgress`/`health`: `cost * buildProgress * reclaimUnitEfficiency`; до этого здоровье и/или прогресс уменьшаются (`reclaimUnitDrainHealth` по умолчанию `true`).
- Стоимость реклейма юнита: `reclaimUnitCostFactor` (по умолчанию `{0,0}`, в `modrules.lua`: `unitEnergyCostFactor`/`unitEfficiency`); эффективность по умолчанию `{1,0}` (100% металла, 0 энергии) ([`ModInfo.cpp#L74-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L74-L90), [`ModInfo.cpp#L267-L291`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L267-L291), `VERIFIED_SOURCE`).
- По завершении — `KillUnit(builder, false, true, -DAMAGE_RECLAIMED)`.

### Фичи

`CFeature::AddBuildPower` ([`Feature.cpp#L267-L396`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L267-L396), `VERIFIED_SOURCE`):

- положительный `amount` — «ремонт» повреждённой фичи перед ресёрректом (`isRepairingBeforeResurrect`): стоимость `defResources * step`, шаг `amount / reclaimTime`, вызывает `AllowFeatureBuildStep` с положительным `step`;
- отрицательный — реклейм: `step = -amount / reclaimTime`, проверяет `AllowFeatureBuildStep(builder, this, -step)`; `reclaimLeft` уменьшается;
- `modInfo.multiReclaim = 0` (по умолчанию) не даёт нескольким реклеймерам обрабатывать одну фичу в одном кадре (`lastReclaimFrame`) ([`Feature.cpp#L331-L336`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L331-L336), `VERIFIED_SOURCE`);
- распределение возврата (`modInfo.reclaimMethod`): `0` — постепенно, `1` (по умолчанию) — всё в конце, `N > 1` — чанками по `1/N` ([`Feature.cpp#L339-L389`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L339-L389), [`ModInfo.cpp#L74-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L74-L90), `VERIFIED_SOURCE`);
- при `reclaimLeft <= 0` фича удаляется ([`Feature.cpp#L388-L396`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L388-L396), `VERIFIED_SOURCE`).

`CBuilderCAI::ExecuteReclaim` ([`BuilderCAI.cpp#L1009-L1155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1009-L1155), `VERIFIED_SOURCE`) принимает:
- `CMD_RECLAIM` с 1 или 5 параметрами: ID юнита или `featureID + unitHandler.MaxUnits()` + опционально позиция/радиус; при 5 параметрах — внутренний area-заказ;
- area-форму (4 параметра: `x,y,z,radius`); опции: `META_KEY` — разрешить реклейм юнитов, `META+CONTROL` — только враги, `CONTROL` — специальные цели (в т. ч. фичи с `autoreclaim`).

## Ресёррект

`CBuilder::UpdateResurrect` ([`Builder.cpp#L390-L484`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L390-L484), `VERIFIED_SOURCE`):

- работает только с фичами, у которых `CFeature::udef != nullptr` (т. е. обломок юнита);
- если `reclaimLeft < 1` и `modInfo.reclaimMethod != 1`, сначала восстанавливает ресурсы фичи через `AddBuildPower(this, resurrectSpeed)` (тратит `defResources`);
- шаг `resurrectSpeed / udef->buildTime`; `AllowFeatureBuildStep(builder, feature, step)`; стоимость `udef->cost * step * resurrectCostFactor` (по умолчанию `{0, 0.5}`, парсится `resurrect.energyCostFactor`) ([`ModInfo.cpp#L84-L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L84-L86), [`ModInfo.cpp#L300-L308`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L300-L308), `VERIFIED_SOURCE`);
- при `resurrectProgress >= 1` создаётся **новый** юнит с новым `unitID` в позиции фичи и её `buildFacing`, фича удаляется; другие строители с `CMD_RESURRECT` на эту фичу получают замену цели на ремонт нового юнита;
- `CBuilderCAI::ExecuteResurrect` требует `canResurrect`; если после ресёрректа фичи исчезла и у строителя есть `canRepair`, команда заменяется на `CMD_REPAIR` нового юнита ([`BuilderCAI.cpp#L1162-L1240`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1162-L1240), `VERIFIED_SOURCE`).

## Assist / guard

- `CBuilder::CanAssistUnit` проверяет `canAssist`, соответствие `UnitDef`, `beingBuilt`, `buildProgress < 1`, `soloBuilder` ([`Builder.cpp#L121-L129`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L121-L129), `VERIFIED_SOURCE`); `CanRepairUnit` — `canRepair`, не `beingBuilt`, `health < maxHealth`, `repairable` ([`Builder.cpp#L131-L141`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L131-L141), `VERIFIED_SOURCE`).
- `CMD_GUARD` на строителя/фабрику в `CBuilderCAI::ExecuteGuard` автоматически подставляет внутренний `CMD_REPAIR` на текущий `curBuild` guardee, помогает тушить терраформинг (`HelpTerraform`), реклеймит/ресёрректит те же цели, либо следует за guardee ([`BuilderCAI.cpp#L897-L1007`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L897-L1007), `VERIFIED_SOURCE`).
- `GetDefaultCmd` для строителя: по врагу — `CMD_ATTACK`/`CMD_RECLAIM`, по союзнику — `CMD_REPAIR` (assist/repair), по фиче — `CMD_RESURRECT`/`CMD_RECLAIM`, иначе `CMD_MOVE` ([`BuilderCAI.cpp#L1383-L1418`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1383-L1418), `VERIFIED_SOURCE`).

## Lua API и что можно/нельзя сделать

| Возможность | Нативно / Lua | API и статус |
|---|---|---|
| Добавить build power / мгновенно построить | **Нет** прямого Lua API `AddBuildPower` | `AddBuildPower` не зарегистрирован в Lua; можно использовать `Spring.SetUnitHealth(unitID, {build=1})` (мгновенно завершает постройку/вызывает `FinishedBuilding`), но это обходит стоимость и `AllowUnitBuildStep` ([`LuaSyncedCtrl.cpp#L2358-L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2358-L2405), `VERIFIED_SOURCE`) |
| Установить здоровье юнита | Lua | `Spring.SetUnitHealth(unitID, health)` (до `maxHealth`) или таблица `{health=..., capture=..., paralyze=..., build=...}`; `Spring.GetUnitHealth` возвращает 5 значений ([`LuaSyncedCtrl.cpp#L2358-L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2358-L2405), [`LuaSyncedRead.cpp#L4192-L4235`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4192-L4235), `VERIFIED_SOURCE` |
| Установить `maxHealth` | Lua | `Spring.SetUnitMaxHealth(unitID, maxHealth)`, `SetUnitHealth` зажимает текущее здоровье ([`LuaSyncedCtrl.cpp#L2407-L2425`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2407-L2425), `VERIFIED_SOURCE`) |
| Здоровье/ресурсы/статус фичи | Lua | `SetFeatureHealth(featureID, health [, checkDestruction])`, `SetFeatureMaxHealth`, `SetFeatureResources(featureID, metal, energy [, reclaimTime, reclaimLeft, defMetal, defEnergy])`, `SetFeatureReclaim(featureID, reclaimLeft)`, `SetFeatureReclaimable`, `SetFeatureResurrect(featureID [, unitDef, facing, progress])`, `GetFeatureResurrect` (возвращает `featureDefName`/`buildFacing`, не `UnitDef`!) ([`LuaSyncedCtrl.cpp#L4904-L5035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4904-L5035), [`LuaSyncedRead.cpp#L7297-L7318`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7297-L7318), `VERIFIED_SOURCE` |
| Запретить реклейм/ремонт/ресёррект | Lua call-in | `AllowUnitBuildStep`, `AllowFeatureBuildStep`; `SetUnitReclaimable(unitID, bool)` меняет `isReclaimable` ([`LuaSyncedCtrl.cpp#L3629-L3642`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3629-L3642), `VERIFIED_SOURCE`) |
| `SetUnitResourcing`, `SetUnitExperience`, `SetUnitResources` | Lua | `SetUnitResourcing` — см. [../economy/resources-metal-energy.md](../economy/resources-metal-energy.md); `SetUnitExperience`/`AddUnitExperience` — см. [../game-mechanics/experience-veterancy-statuses.md](../game-mechanics/experience-veterancy-statuses.md). Функции `Spring.SetUnitResources` в API нет; есть `AddUnitResource`/`UseUnitResource`/`SetUnitResourcing`/`SetUnitStorage` ([`LuaSyncedCtrl.cpp#L4566-L4670`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4566-L4670), `VERIFIED_SOURCE`) |
| `Spring.SetUnitResurrect` / `Spring.RepairUnit` / `Spring.ReclaimUnit` | **Не существует** | `UNSUPPORTED`; используйте команды `CMD_REPAIR`/`CMD_RECLAIM`/`CMD_RESURRECT` и очистку/установку состояния через `SetUnitHealth`/`SetFeature*` ([`LuaSyncedCtrl.cpp#L128-L397`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L128-L397)) |

## Иллюстративные примеры

### Ремонт с платной энергией через `AllowUnitBuildStep`

```lua
-- Не запускалось в движке; LuaRules (synced).
-- Начисляет 1 энергию за каждые 100 единиц "части" ремонта (part — доля прогресса).
function AllowUnitBuildStep(builderID, builderTeam, unitID, unitDefID, part)
    local beingBuilt = Spring.GetUnitIsBeingBuilt(unitID)
    if beingBuilt then return true end                    -- стройку не трогаем
    local health, maxHealth = Spring.GetUnitHealth(unitID)
    if not health or health >= maxHealth then return true end
    local cost = math.max(1, math.floor(part * 100))
    if not Spring.UseTeamResource(builderTeam, "energy", cost) then
        return false
    end
    return true
end
```

`AllowUnitBuildStep` вызывается и для ремонта, и для стройки, и для реклейма (с отрицательным `part`), поэтому проверяйте операцию. `Spring.GetUnitIsBeingBuilt` возвращает `beingBuilt, buildProgress` ([`LuaSyncedRead.cpp#L4265-L4278`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4265-L4278), `VERIFIED_SOURCE`).

### Пометить обломок ресёрректируемым и отправить строителя

```lua
-- Иллюстративно (не запускалось): сделать фичу пригодной для ресёрректа в Tank.
local featureID = ...
local targetUnitDefID = UnitDefs.tank.id
Spring.SetFeatureResurrect(featureID, targetUnitDefID, "south", 0)
local builderID = ...
Spring.GiveOrderToUnit(builderID, CMD.RESURRECT, { featureID + Game.maxUnits }, 0)
```

`CMD_RESURRECT` ожидает ID фичи со смещением `unitHandler.MaxUnits()`; в Lua это `Game.maxUnits` ([`LuaConstGame.cpp#L72-L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L72-L74), `VERIFIED_SOURCE`) ([`BuilderCAI.cpp#L1162-L1190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1162-L1190), [`BuilderCAI.cpp#L1009-L1060`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1009-L1060), `VERIFIED_SOURCE`). Учтите, что `Spring.SetFeatureResurrect` выставляет `udef` у фичи; `GetFeatureResurrect` вернёт имя этого `UnitDef` или пустую строку, если ресёррект не настроен.

## Связанные разделы

- [../units/repair-reclaim-capture.md](../units/repair-reclaim-capture.md) — обзорная страница по тем же механикам.
- [capture.md](capture.md), [buildpower-assist.md](buildpower-assist.md), [terraforming.md](terraforming.md).
- [../economy/construction-costs.md](../economy/construction-costs.md) — формулы стоимости.
