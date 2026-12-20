# Смерть, обломки и самоуничтожение

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`Unit.cpp`, `Feature.cpp`, `FeatureHandler.cpp`, `LuaSyncedCtrl.cpp`). Раздел о фичах-обломках см. также [features/wrecks.md](../features/wrecks.md).

Страница о том, что происходит, когда юнит погибает: какие бывают причины смерти, как работает взрыв и скрипт `Killed`, откуда берутся обломки и как запустить или отменить самоуничтожение из Lua.

## Виды прекращения существования юнита

| Причина | Как вызывается | Взрыв/скрипт | Обломок |
|---|---|---|---|
| Урон до `health <= 0` | `CUnit::DoDamage` → `KillUnit(attacker, false, false, weaponDefID)` | Да (`deathExplosion`/`explodeAs`, `script->Killed`) | Да, если скрипт вернул уровень ≥ 1 |
| Самоуничтожение (`CMD_SELFD`, `selfD` по таймеру) | `FinishSelfD` → `KillUnit(nullptr, !beingBuilt, beingBuilt, -DAMAGE_SELFD_EXPIRED)` | Да, если достроен (`selfDestructAs`/`selfDExplosion`) | Да, если скрипт вернул уровень |
| `Spring.DestroyUnit(id, selfd?, reclaimed?, attacker?, cleanup?)` | `ForcedKillUnit(...)`; `selfd=true` — как self-d, `reclaimed=true` — без взрыва и обломка | Зависит от флагов | Только если не `reclaimed` и скрипт вернул уровень |
| Реклейм | `CUnit::AddBuildPower` (amount<0) → `KillUnit(builder, false, true, -DAMAGE_RECLAIMED)` | Нет (`deathScriptFinished=true` сразу) | Нет |
| Снос недостроенного/декай | `KillUnit(..., reclaimed=true)` / `-DAMAGE_CONSTRUCTION_DECAY` | Нет | Нет |
| Превращение в фичу (`isFeature`) | `FinishedBuilding` → `CreateWreckage(...)`, затем `KillUnit(..., reclaimed=true, ...)` | Нет смерти | Создаётся фича-«здание» |
| Транспорт убит, `releaseHeld=false` | `ReleaseTransportees` → `DoDamage(1e6)` + `KillUnit` | Да (пассажиры гибнут) | По общим правилам |

## Практическая реализация

### 1. Настройте взрыв и обломок в `UnitDef`

```lua
-- units/battle_tank.lua (фрагмент)
local unitDef = {
    -- ...
    explodeAs             = "tank_explosion", -- WeaponDef для взрыва при смерти
    selfDestructAs        = "tank_explosion", -- WeaponDef для самоуничтожения (по умолчанию = explodeAs)
    corpse                = "battle_tank_wreck", -- имя FeatureDef обломка
    canSelfDestruct       = true,             -- разрешить CMD_SELFD (Lua: canSelfD)
    selfDestructCountdown = 5,                -- секунд до взрыва
}
return { battle_tank = unitDef }
```

`explodeAs` и `selfDestructAs` ссылаются на `WeaponDef` (можно использовать заглушку `noweapon`). Если `explodeAs` не задан или не найден, движок попытается взять `NOWEAPON` и запишет ошибку в лог, если её нет. `corpse` ссылается на `FeatureDef`; если такой `FeatureDef` не найден, `SanitizeUnitDefs` очищает `wreckName`, и обломок не создаётся.

### 2. Задайте цепочку обломков

`features/ruin.tdf` (или `.lua`) задаёт `featureDead=debris;`, `debris` — `featureDead=scrap;`. Если `Killed` вернул `1`, создаётся `ruin`; если `2` — `debris`; если `3` — `scrap`. Если у `ruin` `resurrectable=-1` (по умолчанию), `udef` будет установлен только для первого обломка (`wreckLevels=0`), у `debris` — уже `nullptr`, если явно не `resurrectable=1` ([`FeatureHandler.cpp#L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L157)). Правило `SanitizeUnitDefs` обнуляет `wreckName`, если `FeatureDef` не найден (`UnitDefHandler.cpp#L195`).

### 3. Управляйте смертью из Lua

```lua
-- Synced-гаджет: события смерти и ручное создание обломка.
function gadget:UnitDestroyed(unitID, unitDefID, teamID, attackerID, attackerDefID, attackerTeam, weaponDefID)
    Spring.Echo("destroyed", unitID, UnitDefs[unitDefID].name, "by", attackerID, weaponDefID)
end

local function SelfDestructIn(unitID, seconds)
    Spring.SetUnitSelfDTime(unitID, seconds) -- nil отменяет; 0 — взрыв сразу (если не оглушён)
end

local function DestroyReclaimed(unitID)
    -- Без взрыва, скрипта Killed и обломка:
    Spring.DestroyUnit(unitID, false, true)
end

local function SpawnWreck(unitID, wreckLevel, doSmoke)
    local featureID = Spring.CreateUnitWreck(unitID, wreckLevel, doSmoke)
    return featureID
end
```

`UnitDestroyed` приходит **до** взрыва и до вызова `script->Killed`; на этот момент `isDead=true`, но юнит ещё валиден. Для Lua unit script функция `Killed(recentDamage, maxHealth)` должна завершиться через `Spring.UnitScript.SetDeathScriptFinished(wreckLevel)` (или вернуть число); уровень `-1` — без обломка, `1` — первый, `N` — ступень цепочки.

Lua-функции самоуничтожения: `Spring.SetUnitSelfDTime(unitID, seconds?)` (`nil` — отмена; `seconds=0` — взрыв в этот же вызов, если юнит не оглушён), `Spring.GetUnitSelfDTime(unitID)`; `Spring.DestroyUnit(unitID, true)` — форсированный «selfd» без обратного отсчёта. События: `UnitSelfDestructStarted`/`UnitSelfDestructCancelled`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Обломок не появляется | Нет `corpse`/`FeatureDef`, имя не совпадает, или скрипт `Killed` вернул `-1`/не вызвал `SetDeathScriptFinished` | Проверьте `UnitDefs[id].wreckName`, `FeatureDef` и лог `SanitizeUnitDefs`; в Lua-скрипте вызывайте `SetDeathScriptFinished(1)` |
| В логе `Couldn't find WeaponDef NOWEAPON` | Нет `explodeAs`/`selfDestructAs` и заглушки `noweapon` | Добавьте `weapons/noweapon.lua` или укажите существующий `WeaponDef` |
| После смерти юнит остаётся «зомби» и получает урон/команды | `deathScriptFinished=false`: скрипт `Killed` не завершился | Завершите `Killed` через `SetDeathScriptFinished`; для принудительной очистки — `cleanupImmediately=true` в `DestroyUnit` |
| `Spring.DestroyUnit(..., true)` не даёт обломка | Второй аргумент `reclaimed=true` подавляет взрыв/скрипт/обломок | Для обычной смерти передавайте `reclaimed=false` |
| Самоуничтожение не запускается | `canSelfDestruct=false` или юнит оглушён (таймер не идёт в `CUnit::Update`) | Проверьте `UnitDefs[id].canSelfD` и `Spring.GetUnitIsStunned` |
| Самоуничтожение сработало без взрыва | `selfDestructAs`/`explodeAs` не заданы либо юнит недостроен (`beingBuilt`) | Задайте `selfDestructAs`; у недостроенного взрыва нет |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **`KillUnit` / `ForcedKillUnit`.** `CUnit::ForcedKillUnit` ([`Unit.cpp#L493`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L493)):

    1. Если `isDead` — выход; иначе `isDead=true`.
    2. `ReleaseTransportees(attacker, selfDestruct, reclaimed)` — обрабатывает пассажиров (см. [transports.md](transports.md)).
    3. Событие `UnitDestroyed(unitID, unitDefID, team, attackerID, attackerDefID, attackerTeam, weaponDefID)` отправляется **до** смерти скрипта; гаджет может увидеть юнита и, например, создать эффект. `eoh->UnitDestroyed` для внешних AI.
    4. Удаляется wind-генератор; `blockHeightChanges=false`; `deathScriptFinished = (reclaimed || beingBuilt)`. Если `true` — ранний выход (без взрыва и `script->Killed`).
    5. Взрыв: выбирается `selfdExpWeaponDef` (`selfDestructAs`) или `deathExpWeaponDef` (`explodeAs`), вызывается `helper->Explosion(CExplosionParams{...})` с центром `pos`, `gfxMod` = 1 при default damage > 500, иначе 2, `ignoreOwner=false`, `damageGround=true`. Взрыв происходит **до** `script->Killed`; урон может убить соседей/самого юнита, но `isDead` уже защищает от повторного запуска.
    6. `recentDamage += maxHealth * 2 * selfDestruct` (для скрипта `Killed`).
    7. `script->Killed()`.

    Особенности:

    - `ClearUnit`/`Killed` для Lua: `Killed(recentDamage, maxHealth)` (не severity!); `recentDamage` — decays ~10% за кадр, поэтому «свежесть» смерти определяется отношением `recentDamage / maxHealth`. В COB `Killed(severity, 0)` где `severity = int(recentDamage/maxHealth*100)` (`CobInstance::Killed`, [`CobInstance.cpp#L237`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.cpp#L237)).
    - `KilledScriptFinished(wreckLevel)` вызывает скрипт (COB возврат значения из `Killed`/`ThreadCallback`, Lua `SetDeathScriptFinished(wreckLevel)` или возврат числа). `wreckLevel`: `-1` — без обломка; `1` — первый обломок; `N` — спуск по цепочке `featureDead` на `N-1` шагов. Если скрипт не завершил `Killed`, юнит остаётся в `activeUnits`, но `isDead=true` и не получает урон/команды (зомби), пока `KilledScriptFinished` не будет вызван; `UnitHandler::QueueDeleteUnits` ждёт `deathScriptFinished` (а при отсутствии `Killed`/ошибке завершает принудительно, `Unit.cpp` + `LuaUnitScript::Killed`).
    - В COB `Killed` должен вернуть уровень; при отсутствии возврата значение по умолчанию `-1` → обломка не будет. В Lua unit script (`unit_script.lua` gadget) `Wrap_Killed` оборачивает `Killed` в поток и **обязательно** вызывает `Spring.UnitScript.SetDeathScriptFinished(wreckLevel)` в том числе в обработчике ошибки (`unit_script.lua#L631`). Если вы вызываете `Spring.UnitScript.CreateScript` вручную (без gadget-обёртки), возвращайте уровень или вызывайте `SetDeathScriptFinished`.

    **Уровень обломка и `wreckName`.**

    - `UnitDef::corpse` → `wreckName` (`UnitDef.cpp#L285`). В `CUnit::PreInit` движок ищет `FeatureDef` по `wreckName` и сохраняет `featureDefID`; если не найден — предупреждение и `-1`. Предзагружаются и последующие `featureDead` модели (`Unit.cpp#L211-L225`).
    - При создании обломка `CUnit::~CUnit` вызывает `CreateWreck(delayedWreckLevel - 1, 1)` ([`Unit.cpp#L103-L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L103)). Функция передаёт `FeatureLoadParams{this, unitDef, FeatureDefs[featureDefID], ..., heading, buildFacing, wreckLevel, smokeTime=1}` в `CFeatureHandler::CreateWreckage`.
    - `CreateWreckage` ([`FeatureHandler.cpp#L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L157)): `for i in [0, wreckLevels): fd = fd->featureDead`; если цепочка оборвалась (`featureDeadID` отсутствует) — обломок не создаётся (`nullptr`). Затем `AllowFeatureCreation(featureDefID, teamID, pos)` (гаджет может запретить). Для ресёрректа `params.unitDef` сохраняется, только если `fd->resurrectable != 0` и не `(wreckLevels > 0 && fd->resurrectable < 0)`; иначе `nullptr`.
    - `FeatureDef::smokeTime` умножается на `cparams.smokeTime` (при смерти юнита `1`; `Spring.CreateUnitWreck(..., doSmoke=true)` также даёт множитель 1; `FeatureDef::CreateWreck` при разрушении фичи — `0`). `smokeTime = 0` — без дыма.
    - Обломок наследует `team`/`heading`/`buildFacing`/`speed`, `pos`; `resources`/`defResources` берутся из `FeatureDef` (`metal`/`energy`), `reclaimTime` — из `FeatureDef` (`reclaimTime`, по умолчанию `(metal+energy)*6`, минимум 1).
    - Если `wreckName` пуст или не найден — `delayedWreckLevel` остаётся `-1`, обломок не создаётся. Для юнитов, убитых при `beingBuilt=true` или `reclaimed=true`, обломок не создаётся никогда.
    - `UnitDef::featureDefID` — это ID `FeatureDef`, а не `unitDefID`. Lua `Spring.CreateUnitWreck(unitID, wreckLevel?, doSmoke?)` создаёт обломок вручную, возвращая `featureID` (или nil); `Spring.CreateFeatureWreck(featureID, wreckLevel?, doSmoke?)` — обломок от фичи.

    **Самоуничтожение.**

    - `UnitDef.canSelfD` (вход `canSelfDestruct`, по умолчанию `true`) разрешает команду `CMD_SELFD`; `selfDCountdown` (`selfDestructCountdown`, по умолчанию 5 с) — длительность обратного отсчёта. В `CCommandAI::GiveAllowedCommand` ([`CommandAI.cpp#L966-L981`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L966)): без `SHIFT` (или при пустой очереди) `CMD_SELFD` запускает `StartSelfD(owner->unitDef->selfDCountdown)` либо отменяет уже идущий отсчёт (`CancelSelfD`); с `SHIFT` команда ставится в очередь (повторный `CMD_SELFD` в конце очереди снимается).
    - `StartSelfD(seconds)` ставит `selfDTargetFrame = max(1, frame + ceil(seconds * 30))` и отправляет `UnitSelfDestructStarted(unitID, unitDefID, team, seconds)`. `CancelSelfD()` снимает таймер и отправляет `UnitSelfDestructCancelled`. В `CUnit::Update` (каждый кадр) отсчёт не идёт, пока юнит оглушён; по достижении кадра вызывается `FinishSelfD()` → `KillUnit(nullptr, !beingBuilt, beingBuilt, -DAMAGE_SELFD_EXPIRED)` (`Unit.cpp#L704-L735`).
    - `UnitDef.selfDExplosion` (`selfDestructAs`, по умолчанию = `explodeAs`) задаёт `WeaponDef` для взрыва; если не задан ни один, используется `NOWEAPON`. В `ForcedKillUnit` `selfDestruct=true` выбирает `selfdExpWeaponDef` и добавляет `recentDamage += maxHealth * 2`.

    **Lua-события смерти.**

    - `UnitDestroyed(unitID, unitDefID, team, attackerID, attackerDefID, attackerTeam, weaponDefID)` — вызывается в начале `ForcedKillUnit`, до взрыва/создания обломка и до `script->Killed`; на момент вызова `isDead=true`, юнит ещё валиден. Порядок в `ForcedKillUnit`: `ReleaseTransportees` → `UnitDestroyed` → взрыв (если не `reclaimed`/`beingBuilt`) → `script->Killed` (`Unit.cpp#L493-L551`).
    - `RenderUnitDestroyed(unitID, unitDefID, team)` — в `CUnitHandler::DeleteUnit`, когда объект собирается освобождаться (`UnitHandler.cpp#L283`), только для клиентов, видящих юнита.
    - `UnitSelfDestructStarted`/`UnitSelfDestructCancelled`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Unit.cpp#L484` — `KillUnit`/`ForcedKillUnit`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L484)
    - [`rts/Sim/Units/Unit.cpp#L103` — деструктор и создание обломка](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L103)
    - [`rts/Sim/Features/FeatureHandler.cpp#L157` — `CreateWreckage`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L157)
    - [`rts/Sim/Units/UnitHandler.cpp#L253` — `QueueDeleteUnit`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L253)
    - Примеры `UnitDef` и Lua-гаджета иллюстративные, не запускались; имена полей и событий сверены с исходниками.

## Связанные материалы

- [Жизненный цикл](lifecycle.md) · [Транспорт](transports.md) · [Ремонт, реклейм, захват](repair-reclaim-capture.md)
- [Features: обломки](../features/wrecks.md) · [FeatureDefs](../definitions/featuredefs/index.md) · [Смерть и взрывы](../projectiles/damage-explosions.md)
- [Анимации: call-in `Killed`](../animations/events-callins.md) · [Примеры для юнитов](examples.md)

## Следующий шаг

Изучите [группы и выделение](groups-and-selection.md) или перейдите к [типовым классам юнитов](unit-types-infantry.md).
