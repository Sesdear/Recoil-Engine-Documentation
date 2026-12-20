# Жизненный цикл юнита

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (порядок и условия вызовов сверены с `Unit.cpp`, `Factory.cpp`, `Builder.cpp`, `UnitHandler.cpp`).

Юнит проходит предсказуемую последовательность состояний: создание → (опционально) строительство → активация/смена команды → смерть → удаление. Страница описывает эти этапы и показывает, какие Lua-события и функции с ними связаны.

## Коротко для Lua-разработчика

- **Создан:** `Spring.CreateUnit` (готовый или `build=true`) либо фабрика/строитель создают нанофрейм. После инициализации приходит `UnitCreated(unitID, unitDefID, teamID, builderID)`.
- **Готов:** если юнит не строится, движок сразу вызывает `FinishedBuilding(true)` и `UnitFinished(unitID, unitDefID, teamID)`. У строящегося юнита `UnitFinished` придёт после завершения стройки.
- **Активен:** команда `CMD_ONOFF` (`onoffable=true`) или `activateWhenBuilt=true` вызывают `Activate`/`Deactivate` и скриптовые callin'ы `Activate`/`Deactivate`.
- **Сменил команду:** `Spring.TransferUnit` или захват вызывают `AllowUnitTransfer`, `UnitTaken`, `UnitGiven`.
- **Умер:** `UnitDestroyed` приходит до взрыва и до `Killed`; затем `script->Killed()`; после завершения скрипта и удаления — `RenderUnitDestroyed`.

## Практический пример: наблюдение за жизненным циклом

```lua
-- Synced-гаджет: журналирует этапы жизни юнита.
local LOG_TAG = "[unit-lifecycle]"

function gadget:UnitCreated(unitID, unitDefID, teamID, builderID)
    local ud = UnitDefs[unitDefID]
    Spring.Echo(LOG_TAG, "UnitCreated", unitID, ud and ud.name or unitDefID, "team", teamID, "builder", builderID)
end

function gadget:UnitFinished(unitID, unitDefID, teamID)
    Spring.Echo(LOG_TAG, "UnitFinished", unitID, UnitDefs[unitDefID].name, "team", teamID)
end

function gadget:UnitDestroyed(unitID, unitDefID, teamID, attackerID, attackerDefID, attackerTeam, weaponDefID)
    Spring.Echo(LOG_TAG, "UnitDestroyed", unitID, UnitDefs[unitDefID].name, "attacker", attackerID)
end

function gadget:UnitTaken(unitID, unitDefID, oldTeam, newTeam)
    Spring.Echo(LOG_TAG, "UnitTaken", unitID, oldTeam, "->", newTeam)
end

function gadget:UnitGiven(unitID, unitDefID, newTeam, oldTeam)
    Spring.Echo(LOG_TAG, "UnitGiven", unitID, oldTeam, "->", newTeam)
end
```

Порядок при создании через `Spring.CreateUnit(..., build=false)`:

```lua
local unitID = Spring.CreateUnit("light_turret", 1000, 0, 1000, 0, teamID, false, true)
-- в логе: UnitCreated, затем сразу UnitFinished
```

Если создать нанофрейм (`build=true`), `UnitCreated` придёт сразу, а `UnitFinished` — только после того, как строитель или `AddBuildPower` доведут `buildProgress` до 1. `UnitDestroyed` при `Spring.DestroyUnit(unitID, false, true)` (реклейм) придёт без взрыва и без `Killed`; см. [wrecks-and-death.md](wrecks-and-death.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `UnitFinished` не приходит | Юнит создан как нанофрейм (`build=true`) и никто не строит; или фабрика остановлена `CMD_WAIT` / `fullHealthFactory` | Проверьте `beingBuilt`/`buildProgress` через `Spring.GetUnitHealth`; вызовите `AddBuildPower` строителем или создайте с `build=false` |
| После `Spring.DestroyUnit` юнит ещё появляется в `GetAllUnits` | Lua освобождает ID с задержкой, либо скрипт `Killed` ещё не завершён (`deathScriptFinished=false`) | Это штатное поведение «зомби» до завершения смерти; для немедленной очистки передайте `cleanupImmediately=true` |
| `UnitGiven` не приходит после `Spring.TransferUnit` | Юнит уже в этой команде, мёртв или превышен `maxThisUnit` | Проверьте команду юнита и лимит; см. `AllowUnitTransfer` |
| `AllowUnitTransfer` возвращает `false` | Гаджет запрещает передачу | Смотрите реализацию гаджета и причины в логе; отказ блокирует `ChangeTeam` |
| У строящегося юнита странное здоровье (`0.1`) | Так инициализируется `beingBuilt` в `PreInit` | Дождитесь `UnitFinished` или учитывайте `buildProgress` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Создание.** `CUnitLoader::LoadUnit` ([`UnitLoader.cpp#L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L83)):

    1. Проверяется `unitHandler.CanAddUnit(unitID)` и корректность команды (при `teamID < 0` берётся Gaia-команда).
    2. `CUnitHandler::NewUnit(ud)` выделяет объект нужного подкласса из пула (`CUnit`, `CBuilder`, `CFactory`, `CExtractorBuilding`).
    3. Создаётся ECS-сущность `Sim::registry.create()` и записывается в `unit->entityReference`.
    4. `unit->PreInit(params)` ([`Unit.cpp#L202`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L202)): ID, команда/альянс, позиция (clamp по карте), `buildFacing` и поворот `xsize/zsize`, модель и `localModel`, `collisionVolume`/`selectionVolume`, `moveType`, начальные ресурсы/здоровье/броня/категория, сенсоры, флаги маскировки, `flankingBonus*`, `harvestStorage`, `moveType`, `script`, `commandAI`. Для `beingBuilt` здоровье стартует с `0.1`, `mass` не из `UnitDef` до завершения.
    5. `unit->PostInit(builder)` ([`Unit.cpp#L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L335)): загружаются оружия (`CWeaponLoader::LoadWeapons`/`InitWeapons`), вызывается `script->Create()` (для COB — `Create` и `SetMaxReloadTime`; для Lua-скрипта `Create` намеренно пуст), блокируется footprint, регистрируются wind/tidal-генераторы, выставляются `moveState`/`fireState` (наследуются от билдера или берутся из `UnitDef`), затем отправляется `eventHandler.UnitCreated(this, builder)` (и `eoh->UnitCreated` для внешних AI).
    6. Если юнит не строится (`!beingBuilt`), сразу вызывается `FinishedBuilding(true)` → `UnitFinished`. У фабрик и строителей обычно `beingBuilt=true`, поэтому `UnitFinished` откладывается до завершения стройки.

    Начальное состояние задаётся `UnitDef`: `initCloaked` → `startCloaked`, `cloakedOnFire`, `fireState`, `moveState`, `highTrajectory`, `fullHealthFactory`, `factoryHeadingTakeoff` и др. ([`UnitDef.cpp#L274`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L274)).

    **Строительство и завершение.**

    - Прогресс строительства хранится в `buildProgress` (0…1) и `beingBuilt`; `CUnit::AddBuildPower(builder, amount > 0)` увеличивает и то и другое, тратя `cost * step` у команды строителя. При `buildProgress >= 1` вызывается `FinishedBuilding(false)` ([`Unit.cpp#L2071`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071), [`Unit.cpp#L429`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L429)).
    - `FinishedBuilding` снимает `beingBuilt`, ставит `buildProgress=1`, массу из `UnitDef`, удаляет `soloBuilder`, при `activateWhenBuilt` вызывает `Activate()`, применяет `storage`, синхронизирует направление, уведомляет `UnitFinished`. Если `UnitDef::isFeature=true`, при завершении создаётся фича-объект через `featureHandler.CreateWreckage(...)`, юнит разблокируется и уничтожается как превращённый в фичу.
    - Фабрика (`CFactory::StartBuild`) создаёт нанофрейм (`beingBuilt=true`, `buildProgress=0`) в точке `QueryBuildInfo()` и затем каждый кадр добавляет `buildSpeed` через `AddBuildPower`. Когда `FinishBuild` видит готовый юнит (и при `fullHealthFactory` — полное здоровье), она выдаёт ему очередь `newUnitCommands` (или `SendToEmptySpot`), уведомляет `UnitFromFactory` и `StopBuild` ([`Factory.cpp#L179`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L179), [`Factory.cpp#L286`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L286)).
    - Если строитель перестаёт вкладывать build power, недостроенное здание может «декаить» при `modInfo.constructionDecay` (по умолчанию включено; задержка `constructionDecayTime`, скорость `constructionDecaySpeed`). При потере прогресса/здоровья до нуля вызывается `KillUnit(..., reclaimed=true)`, а перед этим — `UnitConstructionDecayed` ([`Unit.cpp#L1112`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1112), `ModInfo.cpp`).
    - `TurnIntoNanoframe()` возвращает живой юнит в состояние стройки (при реклейме) и вызывает `UnitReverseBuilt` ([`Unit.cpp#L2055`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2055)).

    **Активация и переключение.** `Activate()`/`Deactivate()` ([`Unit.cpp#L2387`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2387)) выставляют `activated`, вызывают одноимённые script-callin'ы, для `targfac` меняют множитель ошибки радара у альянса. Команда `CMD_ONOFF` (`onoffable=true`) вызывает `Activate`/`Deactivate`; `UnitDef::activateWhenBuilt` активирует юнит при завершении стройки. `CExtractorBuilding::Activate` дополнительно запускает расчёт добычи металла.

    **Смена команды (`TeamChanged`/`UnitTaken`/`UnitGiven`).** `CUnit::ChangeTeam(newteam, ChangeType)` ([`Unit.cpp#L1600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600)):

    - запрещена для мёртвого юнита и при превышении `maxThisUnit` у новой команды;
    - спрашивает `AllowUnitTransfer(unitID, unitDefID, oldTeam, newTeam, capture)`;
    - снимает выделение и группу (`SetGroup(nullptr)`), уведомляет `UnitTaken` (юнит ещё в старой команде) и `eoh->UnitCaptured`;
    - переносит запись команды (в статистику `RemoveGiven`/`RemoveCaptured` и `AddGiven`/`AddCaptured`), обновляет `team`, `allyteam`, `paletteIndex`, `resStorage` (если не строится);
    - пересчитывает `losStatus` для всех альянсов, возвращает в `quadField`, уведомляет `UnitGiven` (юнит уже в новой команде);
    - если команды не союзные — `ChangeTeamReset()` сбрасывает приказы (`CMD_STOP`), чистит очередь фабрики, выключает `onoff`, `repeat`, `cloak`, ставит `moveState`/`fireState`/`trajectory` по умолчанию. Захваченный юнит (`ChangeType::ChangeCaptured`) проходит тот же путь; `Spring.TransferUnit` использует его.

    События Lua: `UnitTaken(unitID, unitDefID, oldTeam, newTeam)` и `UnitGiven(unitID, unitDefID, newTeam, oldTeam)` (`LuaHandle.cpp#L1291`, `#L1320`), а также `AllowUnitTransfer`. Захват дополнительно использует `AllowUnitCaptureStep` в процессе накопления `captureProgress` (см. [repair-reclaim-capture.md](repair-reclaim-capture.md)).

    **Смерть и удаление.**

    1. Урон накапливается, и при `health <= 0` (или внешнем вызове `KillUnit`/`Spring.DestroyUnit`) вызывается `KillUnit` → `ForcedKillUnit` ([`Unit.cpp#L484`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L484)).
    2. `ForcedKillUnit` ставит `isDead=true`, освобождает транспортируемых (`ReleaseTransportees`), вызывает `UnitDestroyed(unitID, unitDefID, team, attackerID, attackerDefID, team, weaponDefID)` (до смерти скрипта), убирает генератор ветра, вычисляет `deathScriptFinished = (reclaimed || beingBuilt)`.
    3. Если юнит не был реклеймнут/недостроен: выполняется взрыв `deathExplosion` или `selfDExplosion` (WeaponDef `explodeAs` / `selfDestructAs`), затем `script->Killed()`. Скрипт (`Killed`) обязан сообщить о завершении: COB возвращает уровень обломка (или -1), Lua вызывает `Spring.UnitScript.SetDeathScriptFinished(wreckLevel)` или возвращает число; для COB без функции Killed или Lua без Killed движок завершает скрипт сам.
    4. `KilledScriptFinished(wreckLevel)` выставляет `deathScriptFinished=true` и `delayedWreckLevel=wreckLevel` (`Unit.h#L236`).
    5. `CUnitHandler::QueueDeleteUnits` откладывает удаление до следующего тика, если `deathScriptFinished == false` (юнит остаётся «зомби» до конца смерти-анимации). `DeleteUnit` шлёт `RenderUnitDestroyed`, удаляет юнит из `team`/`unitHandler`, освобождает ID и объект; деструктор `~CUnit` при `delayedWreckLevel >= 0` создаёт обломок `CreateWreck(delayedWreckLevel - 1, 1)` ([`Unit.cpp#L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L103), [`Unit.cpp#L159`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L159)). Подробнее — [wrecks-and-death.md](wrecks-and-death.md).

    **Форсированное уничтожение и ресёррект.**

    - `Spring.DestroyUnit(unitID, selfd?, reclaimed?, attackerID?, cleanupImmediately?)` вызывает `ForcedKillUnit`; `reclaimed=true` подавляет взрыв/скрипт и обломок; `cleanupImmediately` вызывает `GarbageCollectUnit(id)` ([`LuaSyncedCtrl.cpp#L1963`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1963)).
    - Начало самоуничтожения: команда `CMD_SELFD` или `Spring.SetUnitSelfDTime` → `StartSelfD(seconds)`/`CancelSelfD()`; отсчёт идёт в `CUnit::Update` только у неоглушённых, по истечении — `KillUnit(nullptr, !beingBuilt, beingBuilt, -DAMAGE_SELFD_EXPIRED)`.
    - Ресёррект (только Lua-гаджеты/фичи): фича-труп с `udef != nullptr` и `resurrectable` превращается строителем в нового юнита через `CBuilder::UpdateResurrect` → `unitLoader->LoadUnit`; старый юнит при этом не воскрешается, а заменяется новым экземпляром (см. [features/reclaim-resurrect.md](../features/reclaim-resurrect.md)).

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Unit.cpp` — `PreInit`/`PostInit`/`FinishedBuilding`/`ForcedKillUnit`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L202)
    - [`rts/Sim/Units/UnitHandler.cpp` — `Add`/`QueueDelete`/`Delete`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L207)
    - [`rts/Sim/Units/UnitTypes/Factory.cpp` — `StartBuild`/`UpdateBuild`/`FinishBuild`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L179)
    - [`rts/Lua/LuaHandle.cpp` — реализации call-in'ов `Unit*`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1123)
    - Пример гаджета на странице иллюстративный и отдельным запуском не проверялся; имена событий сверены с `LuaHandle.cpp` / `inventory/callins.json`.

## Связанные материалы

- [Что такое юнит](what-is-unit.md) · [Смерть и обломки](wrecks-and-death.md) · [Строители и фабрики](builders-and-factories.md)
- [Команды](commands.md) · [Ремонт, реклейм, захват](repair-reclaim-capture.md) · [Ветеранство](veterancy.md)
- [Примеры для юнитов](examples.md) · [Создать юнит (cookbook)](../cookbook/create-unit.md)

## Следующий шаг

Перейдите к [характеристикам, броне и категориям](stats-armor-categories.md).
