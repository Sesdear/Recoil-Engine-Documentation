# Маскировка, сенсоры и обнаружение

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`Unit.cpp`, `UnitDef.cpp`, `LosHandler.cpp`, `LosHandler.h`, `Weapon.cpp`, `ModInfo.cpp`, `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`). Поля `UnitDef` `cloakCost`/`cloakCostMoving` сохраняются и экспортируются в Lua, но в `2026.11.11` движок не списывает за них энергию автоматически.

Страница о том, как юнит становится невидимым для врага (маскировка), какими радиусами он видит и обнаруживает цели (LOS, радар, сонар, сейсмика, джаммеры) и как правила видимости влияют на наведение оружия. Основная часть — практическая настройка `UnitDef` и Lua; формулы и C++-логика — в раскрывающихся блоках.

## Маскировка (cloak): поля `UnitDef`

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
- Если `wantCloak=false`, маскировка фактически выключается на следующем slow-update; изменение `SetUnitCloak` применяется не мгновенно.
- `ScriptDecloak` **не меняет `wantCloak`**: юнит может снова замаскироваться на следующем `SlowUpdateCloak`, если `wantCloak` остался `true` и `AllowUnitCloak` разрешает. `ScriptDecloak` вызывается при выстреле (`decloakOnFire=true`), ремонте/реклейме/ассисте/строительстве.
- **`cloakCost`/`cloakCostMoving` не списываются движком:** в `CUnit::SlowUpdateCloak`/`GetNewCloakState`/`ScriptDecloak` нет проверки энергии и вызова `UseResources`. Стоимость и условие достатка энергии должен реализовать гаджет через `AllowUnitCloak`/`AllowUnitDecloak` (или внешнюю Lua-логику).
- `Spring.SetUnitCloak(unitID, cloak?, decloakArg?)`: boolean-`cloak` задаёт `wantCloak`; число-`cloak` задаёт `wantCloak = (number != 0)` — **режимы 1..4 из комментария к функции не реализованы** (все ненулевые числа просто включают желание маскировки). Если 3-й аргумент — число, он записывается в `unit->decloakDistance` (элмо) как есть; если boolean `true` — `decloakDistance = abs(unitDef->decloakDistance)`, если `false` — `unitDef->decloakDistance`.
- `ScriptCloak` в `Unit.cpp` отключён `#if 0`; отдельного Lua-вызова «принудительно замаскировать» в `2026.11.11` нет.

### Практический пример: юнит-невидимка

```lua
-- units/ghost_infantry.lua (фрагмент)
local unitDef = {
    name            = "ghost_infantry",
    objectName      = "light_infantry.s3o",
    canCloak        = true,
    cloakCost       = 5,      -- только экспортируется; энергию списывает гаджет
    cloakCostMoving = 10,
    initCloaked     = true,
    minCloakDistance = 150,
    decloakSpherical = true,
    decloakOnFire   = true,
    -- ...
}
return { ghost_infantry = unitDef }
```

Из Lua:

```lua
-- Synced-гаджет: включить/выключить маскировку и прочитать состояние.
Spring.SetUnitCloak(unitID, true)          -- wantCloak = true (применится на slow-update)
local isCloaked = Spring.GetUnitIsCloaked(unitID)
Spring.SetUnitCloak(unitID, false)         -- wantCloak = false
```

## Сенсоры юнита

`Unit.cpp#L294-L317` инициализирует поля из `UnitDef` (имена `UnitDef` → сенсор):

| Сенсор / поле | Вход `UnitDef` | По умолчанию | Назначение |
|---|---|---|---|
| `losRadius` | `sightDistance` | `0` | Радиус прямого обзора (LOS) |
| `airLosRadius` | `airSightDistance` | `1.5 * losRadius` | Воздушный обзор; текущие `losRadius`/`airLosRadius` меняются по состоянию стройки (`ChangeLos`) |
| `losHeight` | `sightEmitHeight`/`losEmitHeight` | `20` | Высота точки обзора |
| `radarRadius` | `radarDistance` | `0` | Радар |
| `sonarRadius` | `sonarDistance` | `0` | Сонар (обнаружение в воде/под водой) |
| `jammerRadius` | `radarDistanceJam` | `0` | Подавление радара |
| `sonarJamRadius` | `sonarDistanceJam` | `0` | Подавление сонара |
| `seismicRadius` | `seismicDistance` | `0` | Сейсмический сенсор |
| `seismicSignature` | `seismicSignature` | `-1` → авто | `-1`: для Tank/KBot `sqrt(mass/100)`, иначе `0` (`UnitDef.cpp#L636`) |
| `stealth` | `stealth` | `false` | Невидимость для радара |
| `sonarStealth` | `sonarStealth` | `false` | Невидимость для сонара |
| `leavesGhost` | `leavesGhost` | `IsBuildingUnit()` | «Призрак» здания при `gameSetup->ghostedBuildings` (`CalcLosStatus`, `seenGhost`) |
| `targfac` | `isTargetingUpgrade` | `false` | Уменьшает ошибку радара альянса при активации (`DecreaseAllyTeamRadarErrorSize`) |

Дополнительно:

- `alwaysVisible` — поле `CWorldObject`, не `UnitDef`; устанавливается `Spring.SetUnitAlwaysVisible(unitID, bool)`. В `CLosHandler::InLos(const CUnit*, allyTeam)` при `modInfo.alwaysVisibleOverridesCloaked=true` `alwaysVisible` перекрывает даже `isCloaked`; при `false` замаскированный враг всё равно не виден, а `alwaysVisible` даёт видимость только для незамаскированных (`LosHandler.cpp#L873-L895`).
- Lua-чтение/запись (synced, `LuaSyncedCtrl`/`LuaSyncedRead`): `Spring.GetUnitSensorRadius(unitID, sensorType)` (типы: `"los"`, `"airLos"`, `"radar"`, `"sonar"`, `"seismic"`, `"radarJammer"`, `"sonarJammer"`), `Spring.SetUnitSensorRadius`, `Spring.SetUnitStealth`, `Spring.SetUnitSonarStealth`, `Spring.SetUnitAlwaysVisible`, `Spring.SetUnitUseAirLos`, `Spring.SetUnitSeismicSignature`, `Spring.SetUnitLeavesGhost`.

```lua
-- Пример: прочитать и временно усилить радар юнита.
local radar = Spring.GetUnitSensorRadius(unitID, "radar")
if radar and radar > 0 then
    Spring.SetUnitSensorRadius(unitID, "radar", radar * 1.5)
end
```

## `losStatus` юнита

Каждый юнит хранит `losStatus[allyTeam]` (8 бит; младшие 4 — `LOS_INLOS=1`, `LOS_INRADAR=2`, `LOS_PREVLOS=4`, `LOS_CONTRADAR=8`; старшие 4 — маска «не обновлять»). `CUnit::CalcLosStatus(at)` (`Unit.cpp#L1005-L1026`):

- если `losHandler->InLos(this, at)` → выставляет (в пределах маски) `LOS_INLOS | LOS_INRADAR | LOS_PREVLOS | LOS_CONTRADAR`;
- иначе если `losHandler->InRadar(this, at)` → выставляет `LOS_INRADAR`, сбрасывает `LOS_INLOS`;
- иначе → сбрасывает `LOS_INLOS | LOS_INRADAR | LOS_CONTRADAR` (бит `LOS_PREVLOS` не трогает).

`UpdateLosStatus` пропускает юнит, если все 4 младших бита уже «замаскированы» (`LOS_ALL_MASK_BITS`). События смены состояния: `UnitEnteredLos`/`UnitLeftLos`, `UnitEnteredRadar`/`UnitLeftRadar` (с `allyTeamID`), `UnitSeismicPing`; Lua: `Spring.GetUnitLosState(unitID, allyTeamID?)` (биты/таблица), `Spring.SetUnitLosState`, `Spring.SetUnitLosMask`. Для радарных контактов вне LOS `Spring.GetUnitPosition` отдаёт позицию с ошибкой (см. ниже).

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

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Энергия не списывается за маскировку | Движок не использует `cloakCost`/`cloakCostMoving` автоматически в `2026.11.11` | Реализуйте списание через `AllowUnitCloak`/`AllowUnitDecloak`, см. пример выше |
| `Spring.SetUnitCloak(unitID, true)` не срабатывает сразу | Изменение `wantCloak` применяется на следующем `SlowUpdateCloak` | Проверьте состояние позже или через `Spring.GetUnitIsCloaked`; учитывайте `minCloakDistance`/врагов |
| `SetUnitCloak(unitID, 1)` ведёт себя не как «режим 1» | Режимы 1..4 из комментария не реализованы, любое ненулевое число = `wantCloak=true` | Используйте boolean `true`/`false` |
| Юнит снова маскируется после выстрела | `ScriptDecloak` не меняет `wantCloak` | Вызывайте `Spring.SetUnitCloak(unitID, false)` в `AllowUnitDecloak`/обработчике выстрела, если нужно постоянное снятие |
| Враг не виден, хотя есть радар | Враг под `stealth`, за джаммером, под водой без сонара или замаскирован | Проверьте `stealth`, `sonarStealth`, `jammerRadius`; см. правила `CLosHandler` |
| Подлодка не видна без сонара | `modInfo.requireSonarUnderWater=true`, подводные цели требуют сонар | Убедитесь, что у вас есть `sonarRadius`/сонар-сенсор и нет `sonarStealth` у цели |
| `GetUnitLosState` вне LOS даёт ошибку позиции | Для радарных целей вне LOS позиция искажается | Учитывайте `Spring.GetUnitPosErrorParams`/`SetUnitPosErrorParams` или стреляйте только по видимым |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Маскировка.** `CUnit::SlowUpdateCloak(stunCheck)` (`Unit.cpp#L2526-L2544`) вычисляет `oldCloak = isCloaked`, `newCloak = wantCloak && GetNewCloakState(stunCheck)`; если состояние изменилось, вызывает **до** присваивания `UnitCloaked` (при `newCloak=true`) либо `UnitDecloaked` (при `false`), затем `isCloaked = newCloak`. Если `wantCloak=false`, `GetNewCloakState` не вызывается и `newCloak=false`.

    `CUnit::GetNewCloakState(stunCheck)` (`Unit.cpp#L2504-L2523`): для `stunCheck=true` передаёт в `AllowUnitCloak` в качестве «врага» сам юнит (`closestEnemy = this`), иначе ищет ближайшего врага через `CGameHelper::GetClosestEnemyUnitNoLosTest(this, midPos, decloakDistance, allyteam, unitDef->decloakSpherical, modInfo.decloakRequiresLineOfSight)` и передаёт его (или `nullptr`). Возвращает результат `eventHandler.AllowUnitCloak(this, closestEnemy)`.

    При оглушении (`IsStunned()`) `CUnit::SlowUpdate` вызывает `SlowUpdateCloak(true)` (после проверки `notStunned`/`inFireBase` и `SetStunned(false)`), при обычном slow-update — `SlowUpdateCloak(false)`. При `beingBuilt`/строительстве движок также вызывает `ScriptDecloak(nullptr, nullptr)` (`Unit.cpp#L1137`), а в `SlowUpdate` для stunned-ветки есть ранний `return` после `SlowUpdateCloak(true)`.

    `CUnit::ScriptDecloak(object, weapon)` (`Unit.cpp#L2563-L2580`): если `isCloaked == false`, возвращает `!wantCloak || AllowUnitDecloak(this, object, weapon)` без изменения состояния и без события; если уже замаскирован — спрашивает `AllowUnitDecloak(this, object, weapon)`; при `false` возвращает `false` (маскировка сохраняется), при `true` выставляет `isCloaked=false`, вызывает `UnitDecloaked` и возвращает `true`. Строка `wantCloak = false` в коде закомментирована — `ScriptDecloak` **не меняет `wantCloak`**; юнит может снова замаскироваться на следующем `SlowUpdateCloak`, если `wantCloak` остался `true` и `AllowUnitCloak` разрешает. `ScriptDecloak` вызывается при выстреле (`Weapon.cpp#L594`, если `decloakOnFire`), при ремонте/реклейме/ассисте/строительстве (`Builder.cpp#L269`, `#L291`, `#L343`, `#L381`).

    `Spring.SetUnitCloak(unitID, cloak?, decloakArg?)` (`LuaSyncedCtrl.cpp#L3024-L3047`): boolean-`cloak` задаёт `wantCloak`; число-`cloak` задаёт `wantCloak = (number != 0)` — режимы 1..4 из комментария к функции не реализованы. Изменение применяется на следующем `SlowUpdateCloak`, а не мгновенно. Если 3-й аргумент — число, он записывается в `unit->decloakDistance` (элмо) как есть; если boolean `true` — `decloakDistance = abs(unitDef->decloakDistance)`, если `false` — `unitDef->decloakDistance`.

    **Детали сенсоров из `Unit.cpp#L294-L317` и `UnitDef.cpp`.** В начале `realLosRadius`/`realAirLosRadius` равны нулю; после `FinishedBuilding`/`ChangeLos` текущие `losRadius`/`airLosRadius` меняются по состоянию стройки (`ChangeLos(realLosRadius, realAirLosRadius)`). `losHeight` берётся из `sightEmitHeight`/`losEmitHeight` (по умолчанию 20), `radarHeight` из `radarEmitHeight` (по умолчанию `losHeight`). `seismicSignature` при `-1` вычисляется в `UnitDef.cpp#L636` как `sqrt(mass / 100)` для Tank/KBot, иначе `0`. `leavesGhost` (входной ключ, по умолчанию `IsBuildingUnit()`, `UnitDef.cpp#L690`) копируется в `CUnit::leavesGhost` только при `gameSetup->ghostedBuildings` (`Unit.cpp#L310`) и используется в `CalcLosStatus` для «призраков» зданий (`seenGhost`). `targfac` (`isTargetingUpgrade`): при `CUnit::Activate()` вызывается `losHandler->DecreaseAllyTeamRadarErrorSize(allyteam)`, при `Deactivate()` и в `~CUnit` (если `activated`) — `IncreaseAllyTeamRadarErrorSize(allyteam)` (`Unit.cpp#L134`, `#L2396`, `#L2413`).

    **Правила `CLosHandler`.** `LosHandler.cpp#L865-L990` (и `LosHandler.h#L220-L268`):

    - **LOS юнита (`InLos(CUnit*, allyTeam)`):** `if (unit->isCloaked && unit->allyteam != allyTeam) return false;` (с оговоркой `alwaysVisibleOverridesCloaked`, см. main); `if (globalLOS[allyTeam]) return true;`; при `useAirLos` — `InAirLos(pos) || InAirLos(pos + speed)`; если `modInfo.requireSonarUnderWater` и `unit->IsUnderWater() && !InRadar(unit, allyTeam)` → `false`; иначе `InLos(pos) || InLos(pos + speed)`.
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

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Unit.cpp` — `SlowUpdateCloak`/`GetNewCloakState`/`ScriptDecloak`/`CalcLosStatus`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2504)
    - [`rts/Sim/Misc/LosHandler.cpp` — `InLos`/`InRadar`/сонар/джаммеры](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L865)
    - [`rts/Sim/Misc/LosHandler.h` — `InLos`/`InAirLos`/`InRadar`/джаммеры](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.h#L220)
    - [`rts/Sim/Units/UnitDef.cpp` — cloak/сенсоры](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L387)
    - [`rts/Lua/LuaSyncedCtrl.cpp` — `SetUnitCloak`/`SetUnitSensorRadius`/`SetUnitPosErrorParams`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3006)
    - Примеры `ghost_infantry` и платного гаджета иллюстративные, не запускались; поля и API сверены с исходниками.

## Связанные материалы

- [Характеристики и броня](stats-armor-categories.md) · [Команды](commands.md) · [Оружие: наведение](../weapons/targeting-and-aiming.md)
- [Оружие: определение](../weapons/weapon-definition-guide.md) · [Game-mechanics: видимость и туман войны](../game-mechanics/visibility-fog-of-war-los-radar-sonar.md)
- [Подлодки](unit-types-submarines.md) · [Пехота](unit-types-infantry.md) · [Примеры для юнитов](examples.md)

## Следующий шаг

Изучите [опыт и ветеранство](experience.md).
