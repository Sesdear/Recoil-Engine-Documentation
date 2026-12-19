# Маскировка, сенсоры и обнаружение

**Статус:** `VERIFIED_SOURCE` (`Unit.cpp`, `UnitDef.cpp`, `LosHandler.cpp`, `LosHandler.h`, `Weapon.cpp`, `ModInfo.cpp`, `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`). Поля `UnitDef` `cloakCost`/`cloakCostMoving` сохраняются и экспортируются в Lua, но в `2026.11.11` движок не списывает за них энергию автоматически.

## Маскировка (cloak)

Поля `UnitDef` (`UnitDef.cpp#L387`, `#L500-L511`, `#L503-L506`):

| Входной ключ | Поле / Lua | По умолчанию | Смысл |
|---|---|---|---|
| `canCloak` | `canCloak` | `cloakCost != 0` | Разрешена ли маскировка |
| `cloakCost` | `cloakCost` | `0` | Стоимость/сек в покое (legacy; симуляцией для энергии не используется) |
| `cloakCostMoving` | `cloakCostMoving` | `= cloakCost` | Стоимость при движении (legacy) |
| `initCloaked` | `startCloaked` | `false` | Стартовать с `wantCloak = true` (`Unit.cpp#L307`) |
| `minCloakDistance` | `decloakDistance` | `0` | Радиус принудительного снятия маскировки при приближении врага |
| `decloakSpherical` | `decloakSpherical` | `true` | Сферическая (`true`) или цилиндрическая проверка дистанции |
| `decloakOnFire` | `decloakOnFire` | `true` | Вызывать `ScriptDecloak` при выстреле (`Weapon.cpp#L594-L595`) |

**Фактическое поведение (`2026.11.11`):**

- Состояние определяется `wantCloak` (желание) и `isCloaked` (фактическое). Команда `CMD_CLOAK` переключает `wantCloak` (1/0) в `CommandAI::ExecuteStateCommand` (`CommandAI.cpp#L912`). Lua: `Spring.SetUnitCloak(unitID, cloak?, decloakArg?)`.
- `CUnit::SlowUpdateCloak(stunCheck)` (`Unit.cpp#L2526-L2544`) вычисляет `oldCloak = isCloaked`, `newCloak = wantCloak && GetNewCloakState(stunCheck)`; если состояние изменилось, вызывает **до** присваивания `UnitCloaked` (при `newCloak=true`) либо `UnitDecloaked` (при `false`), затем `isCloaked = newCloak`. Если `wantCloak=false`, `GetNewCloakState` не вызывается и `newCloak=false`.
- `CUnit::GetNewCloakState(stunCheck)` (`Unit.cpp#L2504-L2523`): для `stunCheck=true` передаёт в `AllowUnitCloak` в качестве «врага» сам юнит (`closestEnemy = this`), иначе ищет ближайшего врага через `CGameHelper::GetClosestEnemyUnitNoLosTest(this, midPos, decloakDistance, allyteam, unitDef->decloakSpherical, modInfo.decloakRequiresLineOfSight)` и передаёт его (или `nullptr`). Возвращает результат `eventHandler.AllowUnitCloak(this, closestEnemy)`.
- При оглушении (`IsStunned()`) `CUnit::SlowUpdate` вызывает `SlowUpdateCloak(true)` (после проверки `notStunned`/`inFireBase` и `SetStunned(false)`), при обычном slow-update — `SlowUpdateCloak(false)`. При `beingBuilt`/строительстве движок также вызывает `ScriptDecloak(nullptr, nullptr)` (`Unit.cpp#L1137`), а в `SlowUpdate` для stunned-ветки есть ранний `return` после `SlowUpdateCloak(true)`.
- `CUnit::ScriptDecloak(object, weapon)` (`Unit.cpp#L2563-L2580`): если `isCloaked == false`, возвращает `!wantCloak || AllowUnitDecloak(this, object, weapon)` без изменения состояния и без события; если уже замаскирован — спрашивает `AllowUnitDecloak(this, object, weapon)`; при `false` возвращает `false` (маскировка сохраняется), при `true` выставляет `isCloaked=false`, вызывает `UnitDecloaked` и возвращает `true`. Строка `wantCloak = false` в коде закомментирована — `ScriptDecloak` **не меняет `wantCloak`**; юнит может снова замаскироваться на следующем `SlowUpdateCloak`, если `wantCloak` остался `true` и `AllowUnitCloak` разрешает. `ScriptDecloak` вызывается при выстреле (`Weapon.cpp#L594`, если `decloakOnFire`), при ремонте/реклейме/ассисте/строительстве (`Builder.cpp#L269`, `#L291`, `#L343`, `#L381`).
- `Spring.SetUnitCloak(unitID, cloak?, decloakArg?)` (`LuaSyncedCtrl.cpp#L3024-L3047`): boolean-`cloak` задаёт `wantCloak`; число-`cloak` задаёт `wantCloak = (number != 0)` — **режимы 1..4 из комментария к функции не реализованы** (все ненулевые числа просто включают желание маскировки). Изменение применяется на следующем `SlowUpdateCloak`, а не мгновенно. Если 3-й аргумент — число, он записывается в `unit->decloakDistance` (элмо) как есть; если boolean `true` — `decloakDistance = abs(unitDef->decloakDistance)`, если `false` — `unitDef->decloakDistance`.
- **`cloakCost`/`cloakCostMoving` не списываются движком:** в `CUnit::SlowUpdateCloak`/`GetNewCloakState`/`ScriptDecloak` нет проверки энергии и вызова `UseResources`. Стоимость и условие достатка энергии должен реализовать гаджет через `AllowUnitCloak`/`AllowUnitDecloak` (или внешнюю Lua-логику).
- `ScriptCloak` в `Unit.cpp` отключён `#if 0`; отдельного Lua-вызова «принудительно замаскировать» в `2026.11.11` нет.

## Сенсоры юнита

`Unit.cpp#L294-L317` инициализирует поля из `UnitDef`:

- `losRadius` (`sightDistance`), `realLosRadius`/`airLosRadius` (`airSightDistance`, по умолчанию `1.5 * losRadius`), `losHeight` (`sightEmitHeight`/`losEmitHeight`, по умолчанию 20), `radarHeight` (`radarEmitHeight`, по умолчанию `losHeight`). В начале `realLosRadius`/`realAirLosRadius` равны нулю; после `FinishedBuilding`/`ChangeLos` текущие `losRadius`/`airLosRadius` меняются по состоянию стройки (`ChangeLos(realLosRadius, realAirLosRadius)`).
- `radarRadius` (`radarDistance`), `sonarRadius` (`sonarDistance`), `jammerRadius` (`radarDistanceJam`), `sonarJamRadius` (`sonarDistanceJam`), `seismicRadius` (`seismicDistance`), `seismicSignature` (если `-1`, по умолчанию вычисляется для Tank/KBot как `sqrt(mass/100)`, иначе `0` — `UnitDef.cpp#L636`).
- `stealth` — невидимость для радара; `sonarStealth` — невидимость для сонара; `leavesGhost` (входной ключ, по умолчанию `IsBuildingUnit()`, `UnitDef.cpp#L690`) — Unit копирует его в `CUnit::leavesGhost` только при `gameSetup->ghostedBuildings` (`Unit.cpp#L310`), используется в `CalcLosStatus` для «призраков» зданий (`seenGhost`); `targfac` (`isTargetingUpgrade`) — при `CUnit::Activate()` вызывает `losHandler->DecreaseAllyTeamRadarErrorSize(allyteam)`, при `Deactivate()` и в `~CUnit` (если `activated`) — `IncreaseAllyTeamRadarErrorSize(allyteam)` (`Unit.cpp#L134`, `#L2396`, `#L2413`), то есть уменьшает/восстанавливает ошибку радара для альянса.
- `alwaysVisible` — поле `CWorldObject`, не `UnitDef`; устанавливается `Spring.SetUnitAlwaysVisible(unitID, bool)`. В `CLosHandler::InLos(const CUnit*, allyTeam)` при `modInfo.alwaysVisibleOverridesCloaked=true` `alwaysVisible` перекрывает даже `isCloaked`; при `false` замаскированный враг всё равно не виден, а `alwaysVisible` даёт видимость только для незамаскированных (`LosHandler.cpp#L873-L895`).

Lua-чтение/запись (synced, `LuaSyncedCtrl`/`LuaSyncedRead`): `Spring.GetUnitSensorRadius(unitID, sensorType)` (типы: `"los"`, `"airLos"`, `"radar"`, `"sonar"`, `"seismic"`, `"radarJammer"`, `"sonarJammer"`), `Spring.SetUnitSensorRadius`, `Spring.SetUnitStealth`, `Spring.SetUnitSonarStealth`, `Spring.SetUnitAlwaysVisible`, `Spring.SetUnitUseAirLos`, `Spring.SetUnitSeismicSignature`, `Spring.SetUnitLeavesGhost`.

## `losStatus` юнита

Каждый юнит хранит `losStatus[allyTeam]` (8 бит; младшие 4 — `LOS_INLOS=1`, `LOS_INRADAR=2`, `LOS_PREVLOS=4`, `LOS_CONTRADAR=8`; старшие 4 — маска «не обновлять»). `CUnit::CalcLosStatus(at)` (`Unit.cpp#L1005-L1026`):

- если `losHandler->InLos(this, at)` → выставляет (в пределах маски) `LOS_INLOS | LOS_INRADAR | LOS_PREVLOS | LOS_CONTRADAR`;
- иначе если `losHandler->InRadar(this, at)` → выставляет `LOS_INRADAR`, сбрасывает `LOS_INLOS`;
- иначе → сбрасывает `LOS_INLOS | LOS_INRADAR | LOS_CONTRADAR` (бит `LOS_PREVLOS` не трогает).

`UpdateLosStatus` пропускает юнит, если все 4 младших бита уже «замаскированы» (`LOS_ALL_MASK_BITS`). События смены состояния: `UnitEnteredLos`/`UnitLeftLos`, `UnitEnteredRadar`/`UnitLeftRadar` (с `allyTeamID`), `UnitSeismicPing`; Lua: `Spring.GetUnitLosState(unitID, allyTeamID?)` (биты/таблица), `Spring.SetUnitLosState`, `Spring.SetUnitLosMask`. Для радарных контактов вне LOS `Spring.GetUnitPosition` отдаёт позицию с ошибкой (см. ниже).

### Правила `CLosHandler`

`LosHandler.cpp#L865-L990` (и `LosHandler.h#L220-L268`):

- **LOS юнита (`InLos(CUnit*, allyTeam)`):** `if (unit->isCloaked && unit->allyteam != allyTeam) return false;` (с оговоркой `alwaysVisibleOverridesCloaked`, см. выше); `if (globalLOS[allyTeam]) return true;`; при `useAirLos` — `InAirLos(pos) || InAirLos(pos + speed)`; если `modInfo.requireSonarUnderWater` и `unit->IsUnderWater() && !InRadar(unit, allyTeam)` → `false`; иначе `InLos(pos) || InLos(pos + speed)`.
- **Воздушный LOS (`InAirLos(CUnit*, allyTeam)`):** аналогично, но проверяет `airLos.InSight`; при `requireSonarUnderWater` подводный юнит также требует `InRadar` (сонар).
- **Радар (`InRadar(const CUnit*, allyTeam)`):**
  1. если `unit->IsInWater()`: при `(!unit->sonarStealth || unit->beingBuilt) && sonar.InSight(unit->pos, allyTeam) && !InSonarJammer(unit, allyTeam)` → `true` (сонар обнаруживает юниты в воде/под водой; `sonarStealth` не мешает строящимся);
  2. если `unit->IsUnderWater()` → `false` (подводный юнит без сонара не виден; радар его не видит);
  3. если `unit->stealth && !unit->beingBuilt` → `false`;
  4. иначе `radar.InSight(unit->pos, allyTeam) && !InJammer(unit, allyTeam)` (радар обнаруживает незамаскированные/не-stealth юниты; джаммер `jammerRadius` подавляет).
- **Радар по точке (`InRadar(pos, allyTeam)`):** для `pos.y < 0` используется `sonar.InSight` (с проверкой `sonarJammer`), для `pos.y >= 0` — `radar.InSight` (с проверкой `jammer`); при `modInfo.separateJammers=true` (по умолчанию) джаммеры каждого альянса отдельные, иначе общие.
- **`InJammer`/`InSonarJammer`:** `InJammer(unit, allyTeam) == false`, если `allyTeam == unit->allyteam`; проверка `jammer.InSight`/`sonarJammer.InSight` для соответствующего альянса.
- **Сейсмика:** `seismicRadius` принимает события `UnitSeismicPing`; `CUnit::SlowUpdate` при движущемся moveType вызывает `DoSeismicPing(seismicSignature)`; пинг отображается как `CSeismicGroundFlash` и событие `UnitSeismicPing` (постоянного радарного контакта не создаёт).
- **Ошибка позиции:** для радарных целей вне LOS позиция искажается случайным вектором `posErrorVector`/`posErrorDelta` (обновляется в `CUnit::UpdatePosErrorParams`, интервал/размер зависят от `ModInfo` и `CloakedError`/`radarErrorSize`; `targfac` уменьшает `radarErrorSize` альянса при активации). Lua: `Spring.GetUnitPosErrorParams(unitID, allyTeamID?)`, `Spring.SetUnitPosErrorParams(unitID, ...)`, `Spring.SetRadarErrorParams(allyTeamID, allyTeamErrorSize, baseErrorSize?, baseErrorMult?)`. Это влияет на наведение оружия по радарным целям (`CWeapon::GetUnitPositionWithError`, `Weapon.cpp#L1454`).

## Обнаружение целей оружием

- `CWeapon::TestTarget` для цели-юнита проверяет `(target->losStatus[owner->allyteam] & (LOS_INLOS | LOS_INRADAR)) != 0` — цель должна быть в LOS или радаре владельца (пользовательская цель `isUserTarget` также проходит эту проверку). Нейтральные цели требуют `fireState >= FIRESTATE_FIREATNEUTRAL` и не выбираются как `isUserTarget`; союзные запрещены для автоцели вне пользовательской команды. `AllowWeaponTarget`/`AllowWeaponTargetCheck` позволяют гаджетам фильтровать/переопределять цели (см. [weapons/targeting-and-aiming.md](../weapons/targeting-and-aiming.md)).
- Замаскированные враги не выбираются автонаведением; `avoidCloaked` (`WeaponDef`) запрещает стрельбу, если на линии огня есть замаскированный юнит (`Weapon.cpp#L1131`); коллизии снаряда с замаскированными юнитами управляются `collideCloaked` (`CheckProjectileCollisionFlags`). `canAttackGround`, `onlyTargetCategory`, `badTargetCategory` и т. п. — см. [weapons/targeting-and-aiming.md](../weapons/targeting-and-aiming.md) и [weapons/weapon-definition-guide.md](../weapons/weapon-definition-guide.md).

## Пример гаджета: платная маскировка

```lua
-- Иллюстративный synced-гаджет (в движке не запускался).
-- Проверяет остаток энергии и списывает её за один slow-update (15 кадров при GAME_SPEED=30).
function gadget:AllowUnitCloak(unitID, enemyID)
    local unitDefID = Spring.GetUnitDefID(unitID)
    local ud = UnitDefs[unitDefID]
    if not ud or not ud.canCloak then return false end

    local vx, vy, vz, speed = Spring.GetUnitVelocity(unitID)  -- 4 значения; 4-е — модуль скорости
    local cost = (speed and speed > 0.1) and ud.cloakCostMoving or ud.cloakCost
    if cost <= 0 then return true end

    local teamID = Spring.GetUnitTeam(unitID)
    local current = Spring.GetTeamResources(teamID, "energy")
    local charge = cost * (15 / 30)   -- стоимость за 15 кадров (при GAME_SPEED=30)
    if not current or current < charge then return false end

    return Spring.UseTeamResource(teamID, "energy", charge) == true
end
```

> `Spring.GetUnitVelocity(unitID)` — synced-read, возвращает 4 значения `vx, vy, vz, speed` (`GetWorldObjectVelocity`); `Spring.GetTeamResources(teamID, "energy")` первым значением возвращает текущий запас; `Spring.UseTeamResource(teamID, "energy", amount)` возвращает boolean. `AllowUnitCloak(unitID, enemyID?)` — synced call-in; `enemyID` может быть `nil` (нет врага в радиусе) или равным `unitID` при проверке оглушения.

## Ссылки

- [`rts/Sim/Units/Unit.cpp` — SlowUpdateCloak/GetNewCloakState/ScriptDecloak/CalcLosStatus](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2504)
- [`rts/Sim/Misc/LosHandler.cpp` — InLos/InRadar/сонар/джаммеры](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L865)
- [`rts/Sim/Misc/LosHandler.h` — InLos/InAirLos/InRadar/джаммеры](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.h#L220)
- [`rts/Sim/Units/UnitDef.cpp` — cloak/сенсоры](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L387)
- [`rts/Lua/LuaSyncedCtrl.cpp` — SetUnitCloak/SetUnitSensorRadius/SetUnitPosErrorParams](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3006)
