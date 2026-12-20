# Маскировка (cloak) и обнаружение

Страница объясняет, как в Recoil Engine `2026.11.11` работает маскировка юнитов: поля `UnitDef`, переключение `CMD_CLOAK`, проверки `AllowUnitCloak`/`AllowUnitDecloak`, `Spring.SetUnitCloak`, а также её взаимодействие с LOS, радаром, сонаром и `alwaysVisible`. Практические поля, API и примеры идут первыми, C++-механизм и источники — в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Разобраны поля `UnitDef`, `wantCloak`/`isCloaked`, `CMD_CLOAK`, `SlowUpdateCloak`, `AllowUnitCloak`/`AllowUnitDecloak`, `Spring.SetUnitCloak`, обнаружение и проверенные ограничения. Ключевые особенности: **`cloakCost`/`cloakCostMoving` не списываются симуляцией**, а **`minCloakDistance` сам по себе не снимает маскировку** без Lua-колбэка `AllowUnitCloak`.

## Поля `UnitDef`

Парсинг ([`UnitDef.cpp#L387`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L387), [`UnitDef.cpp#L500-L511`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L500-L511), `VERIFIED_SOURCE`):

| Тег UnitDef | Поле C++ | Lua-поле в `UnitDefs` | Default при парсинге | Смысл |
|---|---|---|---|---|
| `canCloak` | `canCloak` | `canCloak` | `cloakCost != 0` | Разрешена ли маскировка (иначе `CMD_CLOAK`/кнопка недоступны) |
| `cloakCost` | `cloakCost` | `cloakCost` | `0` | Заявленная стоимость покоя (энергия/с); **не списывается движком** |
| `cloakCostMoving` | `cloakCostMoving` | `cloakCostMoving` | `cloakCost` | Заявленная стоимость движения; **не списывается движком** |
| `initCloaked` | `startCloaked` | `startCloaked` | `false` | Стартовать с `wantCloak = true` ([`Unit.cpp#L307`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L307)) |
| `minCloakDistance` | `decloakDistance` | `decloakDistance` | `0` | Радиус поиска ближайшего врага для `AllowUnitCloak` |
| `decloakSpherical` | `decloakSpherical` | `decloakSpherical` | `true` | Сферическая (`true`) или цилиндрическая (2D) проверка дистанции |
| `decloakOnFire` | `decloakOnFire` | `decloakOnFire` | `true` | Вызывать `ScriptDecloak` при выстреле оружия |

Lua-экспорт полей: [`LuaUnitDefs.cpp#L782`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L782), [`LuaUnitDefs.cpp#L851-L856`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L851-L856) (`VERIFIED_SOURCE`).

> В конструкторе `UnitDef` поля инициализируются `decloakSpherical=false`, `decloakOnFire=false` ([`UnitDef.cpp#L229-L234`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L229-L234), `VERIFIED_SOURCE`), но при чтении из таблицы UnitDef значения по умолчанию — `true` (`udTable.GetBool("decloakSpherical", true)`, `udTable.GetBool("decloakOnFire", true)`). Для реальных UnitDef из файлов действует парсерный default `true`, если тег явно не выключен.

## Состояние и переключение

- `CUnit` хранит `wantCloak` (желание игрока/скрипта) и `isCloaked` (фактическое состояние); оба сохраняются в `creg` ([`Unit.h#L533-L535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L533-L535), `VERIFIED_SOURCE`).
- При инициализации `wantCloak |= unitDef->startCloaked`, `decloakDistance = unitDef->decloakDistance` ([`Unit.cpp#L305-L308`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L305-L308), `VERIFIED_SOURCE`).
- `CMD_CLOAK = 95` создаётся в `possibleCommands` как `CMDTYPE_ICON_MODE` с параметрами `{state, "UnCloaked", "Cloaked"}` только при `canCloak` ([`CommandAI.cpp#L355-L370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L355-L370), `VERIFIED_SOURCE`).
- `CCommandAI::ExecuteStateCommand` для `CMD_CLOAK` принимает только `param(0) == 0` или `1`: ставит `wantCloak = false/true` и обновляет UI ([`CommandAI.cpp#L912-L926`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L912-L926), `VERIFIED_SOURCE`); `AllowedCommand` отклоняет команду, если `!ud->canCloak` или параметр не 0/1 ([`CommandAI.cpp#L808-L809`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L808-L809), `VERIFIED_SOURCE`).
- Фактическое состояние пересчитывается в `CUnit::SlowUpdateCloak(stunCheck)` (вызывается в `SlowUpdate` раз в 15 кадров):

```text
SlowUpdateCloak(stunCheck):
    oldCloak = isCloaked
    newCloak = wantCloak && AllowUnitCloak(this, closestEnemy)
    если oldCloak != newCloak:
        newCloak ? Callins:UnitCloaked(unitID, unitDefID, team)
                 : Callins:UnitDecloaked(unitID, unitDefID, team)
    isCloaked = newCloak
```

`GetNewCloakState(stunCheck)` ([`Unit.cpp#L2505-L2541`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2505-L2541), `VERIFIED_SOURCE`):

- если `stunCheck == true` (юнит оглушён; `SlowUpdate` вызывает `SlowUpdateCloak(true)` и возвращается), `closestEnemy = this` — Lua получает `enemyID == unitID`, чтобы отличить проверку стана от обычной;
- иначе `closestEnemy = CGameHelper::GetClosestEnemyUnitNoLosTest(this, midPos, decloakDistance, allyteam, unitDef->decloakSpherical, modInfo.decloakRequiresLineOfSight)` ([`GameHelper.cpp#L823-L847`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L823-L847), `VERIFIED_SOURCE`): поиск ближайшего врага в радиусе `decloakDistance` **без проверки LOS** (если `decloakRequiresLineOfSight=false`, default), сферически или цилиндрически;
- возвращается `eventHandler.AllowUnitCloak(this, closestEnemy)`.

### Критично: `AllowUnitCloak` по умолчанию возвращает `true`

`CSyncedLuaHandle::AllowUnitCloak` ([`LuaHandleSynced.cpp#L954-L982`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L954-L982), `VERIFIED_SOURCE`):

- если в Lua-гаджетах **нет** глобальной функции `AllowUnitCloak`, возвращается `true`;
- если функция есть — получает `(unitID, enemyID?)` (второй аргумент `nil`, если враг не найден), и результат трактуется как boolean (`luaL_optboolean(..., true)`).
- `CEventHandler::AllowUnitCloak` перебирает клиентов через `ControlIterateDefTrue` ([`EventHandler.cpp#L316-L320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.cpp#L316-L320), `VERIFIED_SOURCE`).

Следствие: **сам по себе `minCloakDistance`/`decloakDistance` не снимает и не запрещает маскировку**. Движок лишь находит ближайшего врага и передаёт его ID в `AllowUnitCloak`; если Lua не реализует проверку `enemyID ~= nil`, юнит останется замаскированным даже вплотную к врагу. Это расхождение с комментарием в `UnitDef.h` (`///< if enemy unit come within this range decloaking is forced`) и с обзорной страницей [../units/cloaking-detection.md](../units/cloaking-detection.md), где `minCloakDistance` описан как нативное принудительное снятие маски. Фактическое поведение `2026.11.11` подтверждено исходниками (`VERIFIED_SOURCE`).

Аналогично для `stunCheck`: движок сам **не** снимает маску при оглушении; он передаёт `enemyID == unitID`, и только Lua может решить, запретить ли маскировку (`return enemyID ~= unitID`).

### `ScriptDecloak` и `decloakOnFire`

- `CUnit::ScriptDecloak(object, weapon)` вызывается, в частности:
  - из `CWeapon::Fire` при `unitDef->decloakOnFire`: `owner->ScriptDecloak(target.unit или nullptr, this)` ([`Weapon.cpp#L593-L595`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L593-L595), `VERIFIED_SOURCE`);
  - из строителя при стройке/ремонте/реклейме/терраформинге (`Builder.cpp#L269`, `#L291`, `#L343`, `#L381`), например [`Builder.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L343) (`VERIFIED_SOURCE`);
  - из `CUnit::SlowUpdate` для недостроенного юнита: `ScriptDecloak(nullptr, nullptr)` ([`Unit.cpp#L1137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1137), `VERIFIED_SOURCE`).
- `ScriptDecloak`:
  - если `!isCloaked`, возвращает `(!wantCloak || AllowUnitDecloak(this, object, weapon))` — не меняет состояние, но всё равно спрашивает Lua;
  - если `isCloaked`, вызывает `AllowUnitDecloak(this, object, weapon)`; при `false` возвращает `false` и **оставляет** маску; при `true` выставляет `isCloaked = false`, вызывает `UnitDecloaked` и возвращает `true` ([`Unit.cpp#L2563-L2585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2563-L2585), `VERIFIED_SOURCE`). `wantCloak` при этом не сбрасывается (строка закомментирована), поэтому на следующем `SlowUpdate` юнит снова может замаскироваться, если `AllowUnitCloak` разрешит.
- `AllowUnitDecloak(unitID, objectID?, weaponNum?)` по умолчанию возвращает `true`, если колбэк не определён ([`LuaHandleSynced.cpp#L991-L1024`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L991-L1024), `VERIFIED_SOURCE`).

### `cloakCost`/`cloakCostMoving` не списываются

Поиск по всему `rts/` показывает, что `cloakCost` и `cloakCostMoving`:

- читаются из UnitDef ([`UnitDef.cpp#L500-L501`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L500-L501));
- экспортируются в Lua ([`LuaUnitDefs.cpp#L852-L853`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L852-L853)) и внешним AI (`SSkirmishAICallbackImpl.cpp#L3022-L3026`);
- упоминаются в комментарии `Unit.cpp#L2513`;
- **нигде не списываются** как энергия/ресурс в симуляции. `AllowUnitCloak` также не получает стоимость.

Значит, `cloakCost`/`cloakCostMoving` в `2026.11.11` — только метаданные для Lua/AI (`VERIFIED_SOURCE`; нативная оплата маскировки — `UNSUPPORTED`). Чтобы сделать маскировку платной, реализуйте списание в `AllowUnitCloak` (см. пример).

## `Spring.SetUnitCloak` и Lua API

| API / Call-in | Фактическое поведение | Источник | Статус |
|---|---|---|---|
| `Spring.SetUnitCloak(unitID [, cloak [, cloakArg]])` | Булев `cloak` → `wantCloak = cloak`; число → `wantCloak = (number != 0)` (режимы 1–4 из doc-комментария **не реализованы**). Третий аргумент: число → `decloakDistance = value`; `true` → `abs(unitDef->decloakDistance)`; `false` → `unitDef->decloakDistance`. Изменение применится на следующем `SlowUpdate` | [`LuaSyncedCtrl.cpp#L3005-L3051`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3005-L3051) | `VERIFIED_SOURCE`; doc-режимы `PARTIAL`/`UNSUPPORTED` |
| `Spring.GetUnitIsCloaked(unitID)` | Возвращает `isCloaked` только для союзного/своего юнита (`ParseAllyUnit`); для врага — `nil` | [`LuaSyncedRead.cpp#L3840-L3852`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3840-L3852) | `VERIFIED_SOURCE` |
| `Spring.SetUnitStealth(unitID, bool)` | Включает/выключает радарную скрытность (`unit->stealth`) | [`LuaSyncedCtrl.cpp#L3054-L3069`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3054-L3069) | `VERIFIED_SOURCE` |
| `Spring.SetUnitSonarStealth(unitID, bool)` | Включает/выключает сонарную скрытность | [`LuaSyncedCtrl.cpp#L3072-L3087`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3072-L3087) | `VERIFIED_SOURCE` |
| `Spring.SetUnitAlwaysVisible(unitID, bool)` | `alwaysVisible`; перекрывает маскировку только при `modInfo.alwaysVisibleOverridesCloaked` | [`LuaSyncedCtrl.cpp#L3169-L3178`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3169-L3178) | `VERIFIED_SOURCE` |
| `SyncedCallins:AllowUnitCloak(unitID, enemyID?)` | Вызывается на каждом `SlowUpdateCloak`; разрешает/запрещает `isCloaked`; при стане `enemyID == unitID`; при отсутствии — `true` | [`LuaHandleSynced.cpp#L954-L982`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L954-L982) | `VERIFIED_SOURCE` |
| `SyncedCallins:AllowUnitDecloak(unitID, objectID?, weaponNum?)` | Вызывается из `ScriptDecloak` (выстрел, стройка, ремонт, реклейм, терраформинг); при отсутствии — `true` | [`LuaHandleSynced.cpp#L985-L1024`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L985-L1024) | `VERIFIED_SOURCE` |
| `Callins:UnitCloaked(unitID, unitDefID, unitTeam)` / `UnitDecloaked(...)` | Уведомление при смене `isCloaked` | [`LuaHandle.cpp#L1894-L1925`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1894-L1925) | `VERIFIED_SOURCE` |
| Отдельный Lua API «раскрыть замаскированного врага» | **Нет**; варианты: `alwaysVisible` + `alwaysVisibleOverridesCloaked=true` (глобально), либо `SetUnitLosMask`/`SetUnitLosState` для конкретного альянса, либо Lua-детект (например, `AllowUnitCloak` возвращает `false` рядом с врагом) | [`LosHandler.cpp#L879-L893`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L879-L893), [`LuaSyncedCtrl.cpp#L2910-L3003`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2910-L3003) | `UNSUPPORTED` (прямого API нет) |

## Взаимодействие с обнаружением

### Кто видит замаскированного

- **LOS/airLOS:** `CLosHandler::InLos`/`InAirLos` проверяют `unit->isCloaked && unit->allyteam != allyTeam` **до** `alwaysVisible`, `globalLOS` и сенсоров и возвращают `false`. Исключение — `modInfo.alwaysVisibleOverridesCloaked && unit->alwaysVisible` ([`LosHandler.cpp#L870-L939`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L870-L939), `VERIFIED_SOURCE`). Свои/союзные замаскированные юниты видны (проверка `allyteam != allyTeam`).
- **Радар/сонар:** `CLosHandler::InRadar(unit, allyTeam)` **не проверяет `isCloaked`**! Замаскированный юнит на поверхности, не имеющий `stealth`/джаммера, будет виден радаром (бит `LOS_INRADAR`), хотя прямого LOS на него нет. Аналогично подводный замаскированный юнит с `!sonarStealth` виден сонаром ([`LosHandler.cpp#L954-L976`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L954-L976), `VERIFIED_SOURCE`). Для полной невидимости нужны `stealth`/`sonarStealth` (или джаммеры), а маскировка скрывает только LOS.
- **`alwaysVisible`:** делает юнит видимым в LOS для всех, но если `modInfo.alwaysVisibleOverridesCloaked == false` (default), маскировка всё равно скрывает врага от LOS ([`LosHandler.cpp#L879-L889`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L879-L889), `VERIFIED_SOURCE`). Переключение `alwaysVisibleOverridesCloaked` — только через `modrules.lua` (`UNSUPPORTED` для Lua runtime).
- **Недостроенные юниты:** `SlowUpdate` для `beingBuilt` вызывает `ScriptDecloak(nullptr, nullptr)` каждый `SlowUpdate`, а `AllowUnitDecloak` по умолчанию `true` — поэтому нанофрейм обычно сразу раскрывается. Но если Lua `AllowUnitDecloak` запрещает снятие, `wantCloak`/`isCloaked` могут сохраниться (проверяйте самостоятельно).
- **Стрельба:** при `decloakOnFire=true` выстрел вызывает `ScriptDecloak`; если Lua не запрещает снятие, `isCloaked` станет `false` во время выстрела. Но `wantCloak` остаётся `true`, поэтому после `SlowUpdateCloak` маска может вернуться, если `AllowUnitCloak` разрешает.

### Маскировка и сенсоры: итоговая таблица

| Сенсор/условие | Замаскированный враг (`isCloaked=true`, `!alwaysVisibleOverridesCloaked`) |
|---|---|
| `InLos` / `InAirLos` | Не виден (если не `alwaysVisibleOverridesCloaked=true` + `alwaysVisible`) |
| `InRadar` (поверхность) | Виден, если нет `stealth`/джаммера; `isCloaked` не проверяется |
| `InRadar` (в воде/под водой) | Виден сонаром, если нет `sonarStealth`/сонар-джаммера; `isCloaked` не проверяется |
| `globalLOS` | Не раскрывает замаскированного (проверка cloak раньше `globalLOS`) |
| `alwaysVisible` | Не раскрывает, если `alwaysVisibleOverridesCloaked=false` |
| `SetUnitLosMask`/`SetUnitLosState` | Может принудительно выставить видимость для конкретного альянса в обход правил (используйте осторожно) |

## Примеры

### 1. Платная маскировка через `AllowUnitCloak`

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
-- Списывает энергию за маскировку раз в SlowUpdate (15 кадров = 0.5 с при 30 Гц).
local function cloakCostPerTick(unitID)
    local defID = Spring.GetUnitDefID(unitID)
    local ud = defID and UnitDefs[defID]
    if not ud then return 0 end

    local vx, vy, vz, speed = Spring.GetUnitVelocity(unitID)
    local moving = speed and speed > 0.1
    local costPerSecond = (moving and ud.cloakCostMoving) or ud.cloakCost
    if not costPerSecond or costPerSecond <= 0 then return 0 end

    return costPerSecond * (15 / Game.gameSpeed)
end

function AllowUnitCloak(unitID, enemyID)
    if enemyID == unitID then
        -- Проверка стана: например, разрешить оставаться невидимым под станом
        return true
    end
    if enemyID ~= nil then
        -- Реализация minCloakDistance: снимаем маску, если враг в радиусе.
        -- (В движке это не делается автоматически!)
        return false
    end

    local cost = cloakCostPerTick(unitID)
    if cost <= 0 then return true end

    local teamID = Spring.GetUnitTeam(unitID)
    if not Spring.UseTeamResource(teamID, "energy", cost) then
        return false -- не хватает энергии — маскировка снимается
    end
    return true
end
```

`Spring.GetUnitVelocity(unitID)` возвращает `vx, vy, vz, speed` ([`LuaSyncedRead.cpp#L508-L518`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L508-L518), `VERIFIED_SOURCE`). `UseTeamResource` возвращает `false`, если ресурса не хватает ([`LuaSyncedCtrl.cpp#L1246-L1320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1246-L1320), `VERIFIED_SOURCE`). При каждом `SlowUpdateCloak` вызывается `AllowUnitCloak`, даже если `isCloaked` уже `true` и `wantCloak` не менялся, — поэтому списание идёт периодически, пока маскировка активна (но при `wantCloak=false` вызов `GetNewCloakState` не происходит из-за `&&`, так что `AllowUnitCloak` не вызывается).

> Замечание к примеру: `AllowUnitCloak` вызывается на каждом `SlowUpdateCloak`, но `wantCloak` может остаться `true` после `ScriptDecloak` при выстреле — на следующем `SlowUpdate` маскировка вернётся, если хватает энергии. Для «снятия до конца боя» управляйте `wantCloak` через `Spring.SetUnitCloak` в `AllowUnitDecloak`/`UnitDecloaked`.

### 2. Скрыть юнит от радара и сонара

```lua
-- Иллюстративно; не запускалось.
local function setRadarHidden(unitID, hidden)
    Spring.SetUnitStealth(unitID, hidden)
    Spring.SetUnitSonarStealth(unitID, hidden)
end

-- Пока юнит строится (beingBuilt), stealth/sonarStealth игнорируются
-- (см. LosHandler.cpp#L959-L973); вызывайте после UnitFinished.
```

### 3. Ограничить маскировку по технологии команды

```lua
-- Иллюстрировано; не запускалось.
function AllowUnitCloak(unitID, enemyID)
    local teamID = Spring.GetUnitTeam(unitID)
    if Spring.GetTeamRulesParam(teamID, "tech_cloaking") ~= true then
        return false
    end
    if enemyID and enemyID ~= unitID then
        return false
    end
    return true
end
```

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `canCloak` | bool | `cloakCost != 0` | Разрешает маскировку и `CMD_CLOAK` | `canCloak = true` |
| `cloakCost` | number | `0` | Метаданные стоимости покоя (энергия/с); движок не списывает | `cloakCost = 10` |
| `cloakCostMoving` | number | `cloakCost` | Метаданные стоимости движения | `cloakCostMoving = 20` |
| `initCloaked` (`startCloaked`) | bool | `false` | Стартовать с `wantCloak = true` | `initCloaked = true` |
| `minCloakDistance` (`decloakDistance`) | number | `0` | Радиус поиска ближайшего врага для `AllowUnitCloak` | `minCloakDistance = 200` |
| `decloakSpherical` | bool | `true` (парсер) | Сферическая или 2D-проверка дистанции | `decloakSpherical = true` |
| `decloakOnFire` | bool | `true` (парсер) | Вызывать `ScriptDecloak` при выстреле | `decloakOnFire = true` |
| `Spring.SetUnitCloak(unitID, cloak [, arg])` | bool/number | — | Булев/числовой `wantCloak`; `arg` меняет `decloakDistance` | `Spring.SetUnitCloak(unitID, true)` |
| `AllowUnitCloak(unitID, enemyID?)` | возврат bool | `true` при отсутствии колбэка | Разрешение маскировки; `enemyID == unitID` при стане | `return enemyID == nil or enemyID == unitID` |
| `AllowUnitDecloak(unitID, objectID?, weaponNum?)` | возврат bool | `true` | Разрешение снятия маски | `return true` |
| `SetUnitStealth` / `SetUnitSonarStealth` | bool | — | Скрытность от радара/сонара | `Spring.SetUnitStealth(unitID, true)` |
| `modrules.sensors.alwaysVisibleOverridesCloaked` | bool | `false` | `alwaysVisible` перекрывает маску | `alwaysVisibleOverridesCloaked = false` |
| `modrules.sensors.decloakRequiresLineOfSight` | bool | `false` | LOS-проверка при поиске врага в `decloakDistance` | `decloakRequiresLineOfSight = false` |

## Проверка в игре

1. Создайте юнит с `canCloak = true`, `cloakCost = 10`, `minCloakDistance = 200`; добавьте synced-гаджет с `AllowUnitCloak`, возвращающим `false` при `enemyID ~= nil` и списывающим энергию.
2. Запустите локальный матч с читами, создайте юнита (`/give <имя>`) и включите маскировку (`CMD.CLOAK` или `Spring.SetUnitCloak(unitID, true)`).
3. Проверьте `Spring.GetUnitIsCloaked(unitID)` (свой юнит) и `Spring.GetUnitLosState(unitID, enemyAllyTeam)` для врага: прямой LOS должен пропасть, если `AllowUnitCloak` разрешил.
4. Подведите врага в радиус `minCloakDistance`: при вашем колбэке `AllowUnitCloak` маска снимется; без колбэка она останется — убедитесь в этом, сравнив поведение с стандартным `true`.
5. Включите `decloakOnFire = true` и выстрелите: должен сработать `AllowUnitDecloak`/`UnitDecloaked`; проверьте, возвращается ли маска после `SlowUpdate`.
6. Добавьте `SetUnitStealth(unitID, true)` и проверьте, что радар перестаёт видеть юнит на поверхности; без `stealth` замаскированный юнит остаётся видимым радаром.
7. Проверьте `SetUnitCloak(unitID, 2)`: число трактуется как `!= 0`, режимы 1–4 не реализованы.

## Типичные ошибки

| Ошибка | Факт / решение | Статус |
|---|---|---|
| Ожидать, что `minCloakDistance` автоматически снимает маску | В `2026.11.11` движок только передаёт `enemyID` в `AllowUnitCloak`; без Lua-колбэка маска остаётся | `VERIFIED_SOURCE` [`Unit.cpp#L2505-L2525`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2505-L2525), [`LuaHandleSynced.cpp#L954-L982`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L954-L982) |
| Ожидать, что `cloakCost` тратит энергию | Не списывается; реализуйте в `AllowUnitCloak` | `VERIFIED_SOURCE` (поиск по `cloakCost` в `rts/`) |
| Думать, что `SetUnitCloak(unitID, 2)` включает бесплатную маскировку | Число трактуется как `!= 0`; режимы 1–4 не реализованы | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L3024-L3031`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3024-L3031) |
| Считать, что маскировка скрывает от радара | `InRadar` не проверяет `isCloaked`; нужны `stealth`/`sonarStealth`/джаммеры | `VERIFIED_SOURCE` [`LosHandler.cpp#L954-L976`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L954-L976) |
| Считать, что `globalLOS` раскрывает маскировку | Проверка `isCloaked` находится до `globalLOS` | `VERIFIED_SOURCE` [`LosHandler.cpp#L879-L893`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L879-L893) |
| Забыть про `decloakOnFire` | `Weapon.cpp` вызывает `ScriptDecloak` при выстреле; `AllowUnitDecloak` может запретить снятие | `VERIFIED_SOURCE` [`Weapon.cpp#L593-L595`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L593-L595) |
| Вызывать `GetUnitIsCloaked` для врага | Функция использует `ParseAllyUnit` — вернёт `nil` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L3840-L3852`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3840-L3852) |
| Искать `Spring.SetUnitCloak` режим «недеклассируемая» | Реализуйте через `AllowUnitDecloak` (возвращать `true`/`false` по условию) и `AllowUnitCloak` | `EXPERIMENTAL` (Lua-логика) |
| Вызывать `SetUnitCloak` из LuaUI | Синхронизированная функция; вызывайте из `LuaRules`/`LuaGaia` | `VERIFIED_SOURCE` (регистрация в `LuaSyncedCtrl`) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **`SlowUpdateCloak`/`GetNewCloakState`.** `CUnit::SlowUpdateCloak(stunCheck)` сравнивает `oldCloak = isCloaked` с `newCloak = wantCloak && AllowUnitCloak(this, closestEnemy)`, вызывает `UnitCloaked`/`UnitDecloaked` при изменении и обновляет `isCloaked`. `GetNewCloakState(stunCheck)` при стане возвращает `closestEnemy = this`, иначе ищет ближайшего врага через `CGameHelper::GetClosestEnemyUnitNoLosTest(this, midPos, decloakDistance, allyteam, unitDef->decloakSpherical, modInfo.decloakRequiresLineOfSight)` и возвращает `eventHandler.AllowUnitCloak(this, closestEnemy)` ([`Unit.cpp#L2505-L2541`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2505-L2541), [`GameHelper.cpp#L823-L847`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L823-L847), `VERIFIED_SOURCE`).

    **`AllowUnitCloak`/`AllowUnitDecloak`.** Оба колбэка `CSyncedLuaHandle` при отсутствии глобальной функции возвращают `true`; `AllowUnitCloak` получает `(unitID, enemyID?)` (`nil`, если враг не найден), результат читается как boolean (`luaL_optboolean(..., true)`). `AllowUnitDecloak` получает `(unitID, objectID?, weaponNum?)`, `objectID`/`weaponNum` могут быть `nil` ([`LuaHandleSynced.cpp#L954-L1024`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L954-L1024), `VERIFIED_SOURCE`).

    **`ScriptDecloak` и `decloakOnFire`.** `CUnit::ScriptDecloak(object, weapon)` при `!isCloaked` возвращает `(!wantCloak || AllowUnitDecloak(this, object, weapon))`, состояние не меняет; при `isCloaked` при `AllowUnitDecloak == false` оставляет маску, при `true` ставит `isCloaked = false`, вызывает `UnitDecloaked`; `wantCloak` не сбрасывается (закомментированная строка), поэтому маска может вернуться на следующем `SlowUpdate` ([`Unit.cpp#L2563-L2585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2563-L2585), `VERIFIED_SOURCE`). Вызовы `ScriptDecloak` происходят из `CWeapon::Fire` при `decloakOnFire`, из `Builder.cpp` (стройка/ремонт/реклейм/терраформинг), из `CUnit::SlowUpdate` для недостроенных юнитов ([`Weapon.cpp#L593-L595`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L593-L595), [`Builder.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L343), [`Unit.cpp#L1137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1137), `VERIFIED_SOURCE`).

    **`Spring.SetUnitCloak`.** Булево `cloak` записывает `wantCloak = cloak`; число — `wantCloak = (number != 0)` (режимы 1–4 из doc-комментария не реализованы). Третий аргумент: число → `decloakDistance = value`; `true` → `abs(unitDef->decloakDistance)`; `false` → `unitDef->decloakDistance`. Изменение применяется на следующем `SlowUpdate` ([`LuaSyncedCtrl.cpp#L3005-L3051`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3005-L3051), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - Поля и парсинг `UnitDef`: [`UnitDef.cpp#L229-L234`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L229-L234), [`UnitDef.cpp#L387`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L387), [`UnitDef.cpp#L500-L511`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L500-L511), [`LuaUnitDefs.cpp#L782`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L782), [`LuaUnitDefs.cpp#L851-L856`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L851-L856).
    - Состояние/команды/колбэки: [`Unit.h#L533-L535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L533-L535), [`Unit.cpp#L305-L308`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L305-L308), [`CommandAI.cpp#L355-L370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L355-L370), [`CommandAI.cpp#L808-L926`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L808-L926), [`Unit.cpp#L2505-L2585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2505-L2585), [`LuaHandleSynced.cpp#L954-L1024`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L954-L1024).
    - Взаимодействие с обнаружением: [`LosHandler.cpp#L870-L976`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L870-L976), [`GameHelper.cpp#L823-L847`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L823-L847), [`Weapon.cpp#L593-L595`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L593-L595), [`Builder.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L343), [`Unit.cpp#L1137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1137).
    - Lua API: [`LuaSyncedCtrl.cpp#L3005-L3087`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3005-L3087), [`LuaSyncedCtrl.cpp#L3169-L3178`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3169-L3178), [`LuaSyncedRead.cpp#L3840-L3852`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3840-L3852), [`LuaSyncedRead.cpp#L508-L518`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L508-L518).
    - `VERIFIED_SOURCE`: поведение, ограничения и API подтверждены по pinned-исходникам; `PARTIAL`: примеры Lua и расхождение `minCloakDistance` с комментарием `UnitDef.h` задокументированы по коду, но примеры платной маскировки не запускались в движке.

## Связанные материалы

- [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md) — LOS/радар/сонар/джаммеры/сейсмика.
- [../units/cloaking-detection.md](../units/cloaking-detection.md) — обзорная страница (уточнение по `minCloakDistance` — выше).
- [index.md](index.md), [support-matrix.md](support-matrix.md), [experience-veterancy-statuses.md](experience-veterancy-statuses.md).
- [../configuration/modrules.md](../configuration/modrules.md) — `sensors.alwaysVisibleOverridesCloaked`, `decloakRequiresLineOfSight`.
- [../economy/storage-and-income.md](../economy/storage-and-income.md) — `UseTeamResource` для оплаты маскировки.

## Следующий шаг

[Опыт, ветеранство и статусы →](experience-veterancy-statuses.md)
