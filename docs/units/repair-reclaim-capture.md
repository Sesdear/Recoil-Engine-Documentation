# Ремонт, реклейм, ресёррект, захват

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`Builder.cpp`, `Unit.cpp`, `UnitDef.cpp`, `Feature.cpp`, `ModInfo.cpp`).

Строитель умеет не только строить, но и восстанавливать здоровье (`repair`), разбирать юниты и фичи на ресурсы (`reclaim`), поднимать юнит из обломка (`resurrect`) и переводить чужой юнит под свою команду (`capture`). Страница описывает, как включить эти способности в `UnitDef`, отдать команду из Lua и как настроить их правила в `modrules.lua`.

## Что включить в `UnitDef`

Способности строителя включаются флагами и скоростями (`UnitDef.cpp#L397-L421`; логика подробно ниже):

```lua
-- units/engineer.lua (фрагмент)
builder        = true,
workerTime     = 120,
buildDistance  = 120,
canRepair      = true,  -- по умолчанию = builder
repairSpeed    = 200,   -- по умолчанию = buildSpeed
maxRepairSpeed = 400,
canReclaim     = true,  -- по умолчанию = builder
reclaimSpeed   = 240,
canResurrect   = true,  -- по умолчанию false
resurrectSpeed = 60,
canCapture     = true,  -- по умолчанию false
captureSpeed   = 80,
canRestore     = true,  -- по умолчанию = builder
terraformSpeed = 60,
canSelfRepair  = true,  -- нужно для ремонта самого себя
```

Свойства *цели* задаются на самом юните: `repairable`, `reclaimable`, `capturable` (все по умолчанию `true`; у неподвижных юнитов/фич учитывайте также `reclaimable` в `FeatureDef`). Для ресёрректа `FeatureDef.resurrectable` управляет тем, можно ли поднять обломок.

## Практическая реализация: команды из Lua

```lua
-- Synced-гаджет: отдать приказы строителю.
local function Repair(engineerID, targetID)
    Spring.GiveOrderToUnit(engineerID, CMD.REPAIR, { targetID }, 0)
end

local function ReclaimFeature(engineerID, featureID)
    -- Для фич ID кодируется как featureID + MaxUnits
    local param = featureID + Game.maxUnits
    Spring.GiveOrderToUnit(engineerID, CMD.RECLAIM, { param }, 0)
end

local function Capture(engineerID, targetID)
    Spring.GiveOrderToUnit(engineerID, CMD.CAPTURE, { targetID }, 0)
end

local function Resurrect(engineerID, featureID)
    local param = featureID + Game.maxUnits
    Spring.GiveOrderToUnit(engineerID, CMD.RESURRECT, { param }, 0)
end
```

Для приказа по области вместо ID передайте координаты и радиус: `{ x, y, z, radius }`. Результат ремонта/захвата можно отслеживать через `Spring.GetUnitHealth(unitID)` (возвращает в том числе `captureProgress`) и `Spring.GetUnitIsBuilding(engineerID)`.

Проверка ресёрректа:

```lua
function gadget:UnitCreated(unitID, unitDefID, teamID, builderID)
    Spring.Echo("created", unitID, UnitDefs[unitDefID].name, "by", builderID)
end
```

После ресёрректа движок создаёт **новый** юнит с новым `unitID`; старый ID недействителен. Не подписывайтесь на старый `featureID` как на «юнит».

## Связанные `modrules.lua` (секции)

| Секция | Ключи (значения по умолчанию из `ModInfo.cpp`) |
|---|---|
| `reclaim` | `multiReclaim=0`, `reclaimMethod=1`, `unitMethod=1`, `unitEfficiency` metal=1 (energy фиксирован 0), `unitEnergyCostFactor` energy=0 (metal фиксирован 0), `featureEnergyCostFactor` energy=0 (metal фиксирован 0), `unitDrainHealth=true`, `allowEnemies=true`, `allowAllies=true` |
| `repair` | `energyCostFactor` energy=0 (metal фиксирован 0) |
| `resurrect` | `energyCostFactor` energy=0.5 (metal фиксирован 0) |
| `capture` | `energyCostFactor` energy=0 (metal фиксирован 0) |

Точные значения по умолчанию и имена ключей — в `rts/Sim/Misc/ModInfo.cpp#L74-L89` ([`ModInfo.cpp#L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L74)) и в `rts/Sim/Misc/ModInfo.cpp#L272-L320`.

Пример изменения стоимости ремонта/захвата в `gamedata/modrules.lua`:

```lua
return {
    repair = { energyCostFactor = 0.25 },
    capture = { energyCostFactor = 0.5 },
}
```

`ModInfo::Init` читает из секций `repair`/`resurrect`/`capture` только `energyCostFactor` (металлическая часть в `2026.11.11` остаётся по умолчанию `0`); пример иллюстративный.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Строитель не ремонтирует себя | `canSelfRepair=false` по умолчанию | Включите `canSelfRepair = true` и дайте `CMD_REPAIR` на собственный ID |
| Реклейм юнита не даёт ресурсов/не запускается | `reclaimable=false`, `reclaimAllowEnemies/Allies=false`, или `reclaimUnitEfficiency`/`CostFactor` заданы неверно | Проверьте `UnitDef` цели и секцию `reclaim` в `modrules.lua`; ID фичи должен быть `featureID + Game.maxUnits` |
| `CMD_RESURRECT` не работает | Фича не обломок юнита (`udef == nullptr`), `resurrectable=0`, или это не первая ступень при `resurrectable=-1` | Сверьте `FeatureDef.resurrectable` и [features/wrecks.md](../features/wrecks.md); обычные камни/деревья не воскрешаются |
| После ресёрректа скрипт работает не с тем юнитом | Новый юнит получил новый `unitID`, старый ID недействителен | Обновляйте ссылки по событиям `UnitCreated`/`UnitDestroyed` |
| Захват не идёт или сбрасывается | Цель `beingBuilt`, `capturable=false`, союзная/своя команда, нет LOS, или `ChangeTeam` отклонён (`maxThisUnit`) | Проверьте `AllowUnitTransfer`/`AllowUnitCaptureStep`, видимость цели и лимит типа |
| `CMD_CAPTURE` не появляется в меню | Не включены `canCapture=true` и `captureSpeed > 0` | Проверьте `UnitDefs[id]` в Lua |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Общая модель `AddBuildPower`.** Строительство, ремонт и реклейм юнитов идут через единый метод `CSolidObject::AddBuildPower(CUnit* builder, float amount)`:

    - `amount > 0` — строительство/ремонт (`CUnit::AddBuildPower`, [`Unit.cpp#L2071`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071));
    - `amount < 0` — реклейм (там же, ветка `else`).

    Для фич аналогичный метод `CFeature::AddBuildPower` ([`Feature.cpp#L267`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L267)).

    **Ремонт.**

    - Условие: `health < maxHealth`, `repairable=true` (по умолчанию `true`), строитель имеет `canRepair && repairSpeed > 0` (иначе `canRepair` false при `repairSpeed==0` в `UnitDef.cpp#L397`). Стоимость ремонта — `cost * step * modInfo.repairCostFactor` (`modrules.lua` секция `repair`). Восстановленный объём `maxHealth * step`, `step = min(amount / buildTime, 1 - health/maxHealth)`.
    - `maxRepairSpeed` (по умолчанию `1e20`) ограничивает одновременный ремонт: в `CBuilder::UpdateBuild` используется `min(repairSpeed, maxRepairSpeed * 0.5 - repairAmount)`, а `repairAmount` накапливается за `SlowUpdate` и обнуляется в начале следующего (`Unit.cpp#L1071`) — то есть фактический предел зависит от числа ремонтников и шага slow-update.
    - Саморемонт: `canSelfRepair=true` требуется, чтобы строитель мог ремонтировать себя (`CBuilderCAI::ExecuteRepair`, [`BuilderCAI.cpp#L805`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L805)); `canSelfRepair` не включает автоматический ремонт без приказа, но Lua/гаджеты могут вызывать `AddBuildPower` через API (напрямую `AddBuildPower` не экспортирован; ремонт идёт через приказы или событие `AllowBuilderHoldFire`/скрипты).
    - Команда `CMD_REPAIR` — по юниту (`unitID`) или области (`x,y,z,radius`); при `CMD_WAIT` стройка/ремонт приостанавливается, но нанофрейм не декает (`AddBuildPower(0)`).

    **Реклейм юнитов.** В `CUnit::AddBuildPower` (отрицательный `amount`):

    1. Проверка `AllowedReclaim(builder)` ([`Unit.cpp#L2217`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2217)): юнит должен быть `isReclaimable` (`UnitDef::reclaimable`, по умолчанию `true`); для достроенных юнитов учитываются `modInfo.reclaimAllowAllies`/`reclaimAllowEnemies` (оба по умолчанию `true`).
    2. **Урон/возврат при реклейме юнита** (`CUnit::AddBuildPower`, `Unit.cpp#L2120-L2220`): `step = max(amount / buildTime, -buildProgress)` (отрицательный); `costFraction = cost * -step`; `refund = costFraction * reclaimUnitEfficiency`; `useCost = costFraction * reclaimUnitCostFactor`; `reclaimUnitDrainHealth` (по умолчанию `true`) добавляет к `health` шаг `maxHealth * step`, иначе здоровье не меняется. Далее `modInfo.reclaimUnitMethod`:
       - `0` — постепенный реклейм (`SResourceOrder.add = refund` каждый шаг), юнит переводится в нанофрейм (`TurnIntoNanoframe`, событие `UnitReverseBuilt`), `buildProgress` уменьшается на `step`;
       - любое значение `!= 0` (в том числе документированное `1`) — единовременный возврат в конце: ресурсы `cost * buildProgress * reclaimUnitEfficiency` добавляются только когда `postHealth <= 0` или `postBuildProgress <= 0` (`LuaConstGame.cpp#L156` документирует `0` = gradual и `1` = subtracting HP / full metal at end; для любого ненулевого значения ветка кода одинакова).
       - После успешного `IssueResourceOrder` применяются `health`/`buildProgress`; при `killMe || buildProgress <= 0 || health <= 0` вызывается `KillUnit(builder, false, true, -DAMAGE_RECLAIMED)` (без взрыва, без скрипта `Killed`, без обломка).
    3. Списание/возврат ресурсов выполняется через `SResourceOrder`; `reclaimUnitEfficiency` по умолчанию `{1,0}` (полный возврат металла, 0 энергии), `reclaimUnitCostFactor` по умолчанию `{0,0}` — стоимость самого реклейма.
    4. Когда `health <= 0` или `buildProgress <= 0` — `KillUnit(builder, false, true, -DAMAGE_RECLAIMED)` (без взрыва, без скрипта `Killed`, без обломка: `reclaimed=true` → `deathScriptFinished=true`).
    5. Реклейм фич (`CFeature::AddBuildPower`) уменьшает `reclaimLeft` (1→0) со скоростью `amount/reclaimTime`; возврат ресурсов зависит от `modInfo.reclaimMethod` (0 — постепенно, 1 — в конце, `N>1` — чанками по `1/N`); `multiReclaim=0` запрещает нескольким реклеймерам одновременно обрабатывать одну фичу (по `lastReclaimFrame`); при `reclaimLeft<=0` фича удаляется. `reclaimFeatureCostFactor` — стоимость реклейма фичи, по умолчанию `{0,0}`. См. [features/reclaim-resurrect.md](../features/reclaim-resurrect.md).

    **Выбор цели:** `CBuilderCAI::ExecuteReclaim` ищет фичу/юнита по ID или области (`FindReclaimTarget`) с опциями: `META` — разрешить реклейм юнитов (`REC_UNITS`), `CTRL` — только враги (`REC_ENEMYONLY`) / специальные (`REC_SPECIAL`); для фич ID передаётся как `featureID + unitHandler.MaxUnits()`. Команда `CMD_RECLAIM` по фиче, на которой стоит стройплощадка, автоматически ставится `ReclaimFeature` при попытке постройки (`BuilderCAI.cpp#L573`).

    **Ресёррект.**

    - Ресёррект работает только с фичами-трупами, у которых `CFeature::udef != nullptr`. При создании обломка `CFeatureHandler::CreateWreckage` выставляет `udef` в зависимости от `FeatureDef::resurrectable`:
      - `-1` (по умолчанию) — только первый обломок (wreckLevel 0) возрождаемый; при `wreckLevels > 0` `udef = nullptr`;
      - `0` — никогда;
      - `>0` (обычно `1`) — возрождаемый даже для последующих обломков цепочки `featureDead` ([`FeatureHandler.cpp#L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L157)).
    - `CBuilder::UpdateResurrect` ([`Builder.cpp#L390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L390)):
      - если фичу частично реклеймили (`reclaimLeft < 1`) и `modInfo.reclaimMethod != 1`, сначала восстанавливает её ресурсы (`AddBuildPower(this, resurrectSpeed)`);
      - затем накапливает `resurrectProgress += resurrectSpeed / udef->buildTime`, тратя `udef->cost * step * modInfo.resurrectCostFactor` (по умолчанию `{0, 0.5}` — 50% энергии) и спрашивая `AllowFeatureBuildStep(builder, feature, step)`;
      - по достижении 1 создаёт **новый** юнит через `unitLoader->LoadUnit` (не воскрешает старый объект) в позиции фичи с её `buildFacing`, ставит `soloBuilder`, синхронизирует heading, обновляет очереди других ресёрректоров (заменяя ID фичи на `INT_MAX/2`, чтобы команда не завершилась раньше времени) и удаляет фичу.
    - Стоимость ресёрректа задаёт `modInfo.resurrectCostFactor` (в `modrules.lua` секция `resurrect`, `energyCostFactor`). Команда `CMD_RESURRECT` с параметром `featureID + MaxUnits` или областью.

    **Предупреждение:** после ресёрректа новый юнит получает новый `unitID`; все внешние ссылки на старый ID недействительны. Ресёррект недоступен для фич без `udef` (обычные камни, деревья, декорации).

    **Захват.**

    - `canCapture=true && captureSpeed > 0` у строителя (`UnitDef.cpp#L405-L420`); цель должна иметь `capturable=true` (по умолчанию `true`, `UnitDef.cpp#L378`), быть не `beingBuilt` и принадлежать другой команде (`unit->team != owner->team`), а также быть видимой (`LOS_INLOS | LOS_INRADAR`); `CBuilderCAI::FindCaptureTargetAndCapture` выбирает врагов (или не-союзных при `CTRL`/`META`) и отдаёт предпочтение неподвижным целям. `CBuilderCAI::ExecuteCapture` дополнительно проверяет `unit->unitDef->capturable && unit->team != owner->team`.
    - `CBuilder::UpdateCapture` ([`Builder.cpp#L485-L541`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L485)): `captureMagicNumber = 150 + (buildTime / captureSpeed) * ((health + maxHealth) / maxHealth) * 0.4`; шаг прогресса `captureProgressStep = 1 / captureMagicNumber` за тик; стоимость шага `cost * (captureProgressTemp - captureProgress) * modInfo.captureCostFactor` (по умолчанию `{0, 0}`); вызываются `AllowUnitBuildStep(this, curCapturee, captureProgressStep)` и `AllowUnitCaptureStep(this, curCapturee, captureProgressStep)`, затем `UseResources`; при `captureProgress >= 1` вызывается `curCapturee->ChangeTeam(team, CUnit::ChangeCaptured)`. Если `ChangeTeam` не удался (например, лимит `maxThisUnit`), прогресс сбрасывается в 0; при входе цели в свою команду (`curCapturee->team == team`) стройка останавливается.
    - Захваченный юнит проходит `ChangeTeam`: `AllowUnitTransfer`, `UnitTaken`/`UnitGiven`, сброс очередей (`ChangeTeamReset`); см. [lifecycle.md](lifecycle.md).
    - Lua: `Spring.GetUnitHealth` возвращает `captureProgress` (4-е число); `Spring.SetUnitHealth(unitID, {capture=...})`; событие `AllowUnitCaptureStep(attackerID, attackerTeam, unitID, unitDefID, part)` (`LuaHandleSynced.cpp#L776-L808`) вызывается вместе с `AllowUnitBuildStep` на каждом шаге захвата; `AllowUnitTransfer` — при смене команды.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Unit.cpp` — `AddBuildPower`/`AllowedReclaim`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071)
    - [`rts/Sim/Units/UnitTypes/Builder.cpp` — `UpdateReclaim`/`UpdateResurrect`/`UpdateCapture`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L366)
    - [`rts/Sim/Features/Feature.cpp` — `AddBuildPower`/`DoDamage`/`CreateWreck`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L267)
    - [`rts/Sim/Misc/ModInfo.cpp#L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L74) — значения по умолчанию `reclaim`/`repair`/`resurrect`/`capture`.
    - Пример `modrules.lua` иллюстративный; точные имена ключей проверяйте по `ModInfo.cpp`.

## Связанные материалы

- [Строители и фабрики](builders-and-factories.md) · [Инженеры и строители](unit-types-engineers-builders.md) · [Жизненный цикл](lifecycle.md)
- [Фичи: реклейм и ресёррект](../features/reclaim-resurrect.md) · [Обломки фич](../features/wrecks.md) · [ModRules](../configuration/modrules.md)
- [Команды](commands.md) · [Опыт и ветеранство](experience.md)

## Следующий шаг

Изучите [маскировку, сенсоры и обнаружение](cloaking-detection.md).
