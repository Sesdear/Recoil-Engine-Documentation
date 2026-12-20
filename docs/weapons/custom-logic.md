# Скриптовая логика и Lua-управление оружием

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`UnitScript.h/.cpp`, `LuaUnitScript.cpp`, `CobInstance.cpp`, `Weapon.cpp`, `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`, `LuaHandleSynced.cpp`).

Страница описывает два способа управлять оружием из Lua: через call-in'ы unit-скрипта (наведение, выстрел, блокировка) и через synced Lua API (чтение и изменение состояния оружия, щитов и снарядов). Если вы ещё не добавляли оружие юниту, начните с [Оружие: как добавить пушку юниту](index.md).

## Скриптовые call-in'ы оружия

Для каждого оружия `n` (в Lua-скриптах и Lua API индексация **1-based**; в COB для оружия 2, 3 используются суффиксы `QueryWeapon2`, `AimWeapon3`...) движок вызывает функции из таблицы скрипта юнита. Полный справочник — [animations/events-callins.md](../animations/events-callins.md) и [lua-api/call-ins/unit-script-callins.md](../lua-api/call-ins/unit-script-callins.md).

| Call-in | Аргументы Lua | Возврат | Когда вызывается |
|---|---|---|---|
| `QueryWeapon(weaponNum)` | номер оружия (1..N) | piece (1-based) | `CWeapon::UpdateWeaponPieces` (раз в `SlowUpdate`, перед выстрелом каждого снаряда, в `CBeamLaser::UpdatePosAndMuzzlePos` каждый кадр) — дуло/точка выстрела |
| `AimFromWeapon(weaponNum)` | номер оружия | piece | `SlowUpdate` — точка, из которой считается линия огня и прицеливание (`aimFromPos`) |
| `AimWeapon(weaponNum, heading, pitch)` | rad, rad (в системе юнита) | `true/false` (aim ready) | при наведении (`CWeapon::CallAimingScript`), если `reaimTime` истёк или цель сильно отклонилась от последнего запроса |
| `AimShield(weaponNum)` | номер оружия | `true/false` (enabled) | `CPlasmaRepulser::SlowUpdate`, раз в 15 кадров |
| `FireWeapon(weaponNum)` | номер оружия | — | в `UpdateFire` после списания ресурсов, до первого выстрела очереди |
| `Shot(weaponNum)` | номер оружия | — | перед каждым отдельным снарядом (`projectilesPerShot`) в `UpdateSalvo` |
| `EndBurst(weaponNum)` | номер оружия | — | когда `salvoLeft` дошёл до 0 (или очередь прервана) |
| `BlockShot(weaponNum, targetUnitID?, userTarget)` | ID цели или `nil`, boolean | `true` — заблокировать выстрел | перед списанием ресурсов/выстрелом (`CWeapon::UpdateFire` → `CobBlockShot`), только если функция определена |
| `TargetWeight(weaponNum, targetUnitID?)` | ID цели или `nil` | число (вес цели, по умолчанию 1.0) | при автонаведении, если функция определена (`CWeapon::TargetWeight`) |

**Нумерованные варианты.** В Lua unit-скрипте фреймворк `unit_script.lua` поддерживает имена с номером оружия: `QueryWeapon1()`, `AimFromWeapon1()`, `AimWeapon1(heading, pitch)`, `AimShield1()`, `FireWeapon1()`, `Shot1()`, `EndBurst1()`, `BlockShot1(targetUnitID?, userTarget)`, `TargetWeight1(targetUnitID?)`. В таких функциях **нет** первого аргумента `weaponNum` — его поглощает диспетчер фреймворка. Пример проекта 06 использует именно `AimWeapon1`, `QueryWeapon1` и `AimFromWeapon1`.

## Особенности вызова

- **`AimWeapon` (Lua):** низкоуровневый `CLuaUnitScript::AimWeapon` вызывает функцию с аргументами `(weaponNum, heading, pitch)` (радианы в системе юнита) и **не обрабатывает возврат**. Вручную (через `Spring.UnitScript.CreateScript`) нужно вызвать `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1/0)`. Framework `unit_script.lua` оборачивает `AimWeapon` в поток и после возврата `true/false` сам вызывает `SetUnitWeaponState(..., "aimReady", 1.0/0.0)`.
- **`AimShield` (Lua):** низкоуровневый `CLuaUnitScript::AimShieldWeapon` вызывает `AimShield(weaponNum)`; возврат не интерпретируется — вызывайте `Spring.SetUnitShieldState(unitID, weaponNum, enabled)` вручную. Framework `Wrap_AimShield` оборачивает `AimShield` в поток и по возврату вызывает `Spring.SetUnitShieldState(unitID, weaponNum, enabled)`. В COB для щита используется та же функция `AimWeaponX` (с `heading=0, pitch=0`), возврат 0/1 → `SetEnabled` через `CBAimShield`.
- **`BlockShot`:** Lua-функция должна вернуть boolean (`PopBoolean`; не-boolean → ошибка в лог и удаление call-in); COB `BlockShotX` возвращает 0/1. Низкоуровневый вызов передаёт `(weaponNum, targetUnitID, userTarget)`, а нумерованный `BlockShot1(targetUnitID, userTarget)` получает два аргумента после диспетчера.
- **`TargetWeight`:** Lua возвращает обычное число (по умолчанию `1.0`); в COB значение возвращается в единицах `COBSCALE` (`65536` = 1.0) и делится на `COBSCALE`.
- **Синхронность/потоки:** `FireWeapon` в framework обёрнут в поток (`thread_wrap`); `EndBurst` и `Shot` не обёрнуты. Полный список `thread_wrap`: `RockUnit`, `Falling`, `Landed`, `BeginTransport`, `TransportPickup`, `StartUnload`, `EndTransport`, `TransportDrop`, `StartBuilding`, `StopBuilding`, `FireWeapon`; `AimWeapon`/`AimShield`/`Killed` обёрнуты отдельно; `Create` запускается framework'ом после регистрации; `Destroy` перезаписывается framework'ом. `QueryWeapon`/`AimFromWeapon`/`Shot`/`EndBurst`/`BlockShot`/`TargetWeight` вызываются синхронно в кадре симуляции.
- `CWeapon::UpdateWeaponPieces` предупреждает, если оба `QueryWeapon` и `AimFromWeapon` не вернули валидные piece'ы. Если задан только один — второй берётся равным первому.
- `allowNonBlockingAim`: при `false` (по умолчанию) оружие не стреляет, пока `AimWeapon` не завершится; при `true` выстрел разрешён без ожидания завершения скрипта наведения.

## Lua API для оружия

Все перечисленные функции синхронизированные (`LuaSyncedCtrl`, `LuaSyncedRead`); `weaponNum` — 1-based.

### Чтение состояния

- `Spring.GetUnitWeaponState(unitID, weaponNum, stateName?)` — без `stateName` возвращает 5 значений: `angleGood (boolean), reloadReady (boolean), reloadStatus (number), salvoLeft, numStockpiled`.
- Именованные состояния: `reloadState`/`reloadFrame` (кадр), `reloadTime` (сек), `reloadTimeXP` (сек с опытом), `reaimTime` (кадры), `accuracy` (с опытом), `sprayAngle` (с опытом), `range`, `projectileSpeed`, `autoTargetRangeBoost`, `burst`, `burstRate` (сек), `windup` (сек), `projectiles`, `salvoError` (таблица `{x,y,z}`), `salvoLeft`, `nextSalvo` (кадр), `targetMoveError` (с опытом), `avoidFlags`, `collisionFlags`, `ttl` (сек).
- `Spring.GetUnitWeaponDamages(unitID, weaponNum | "selfDestruct" | "explode")` — таблица урона (`WeaponDamages` + индексы брони).
- `Spring.GetUnitWeaponVectors(unitID, weaponNum)` → `aimFromX/Y/Z, muzzleX/Y/Z, dirX/Y/Z`.
- `Spring.GetUnitWeaponTarget(unitID, weaponNum)` → тип цели и параметры.
- `Spring.GetUnitWeaponTryTarget/TestTarget/TestRange/HaveFreeLineOfFire/CanFire(...)` — прямые вызовы проверок (`LuaSyncedRead.cpp`).
- `Spring.GetUnitMaxRange(unitID)` — порог, на котором юнит прекращает сближение (не путать с `WeaponDef::range`).

### Изменение состояния

- `Spring.SetUnitWeaponState(unitID, weaponNum, key, value)` или таблица `WeaponState`. Ключи: `reloadState`/`reloadFrame` (кадр), `reloadTime` (сек), `reaimTime` (кадры), `accuracy`, `sprayAngle`, `range`, `projectileSpeed`, `autoTargetRangeBoost`, `burst`, `burstRate` (сек), `windup` (сек), `projectiles`, `salvoLeft`, `nextSalvo` (кадр), `aimReady` (число/boolean → `angleGood`), `forceAim` (сдвигает `lastAimedFrame -= значение или reaimTime`), `avoidFlags`, `collisionFlags`, `ttl` (сек).
- `Spring.SetUnitWeaponDamages(unitID, weaponNum, key, value)` — изменение урона (с копированием `DynDamageArray` при необходимости); поддерживаемые ключи см. в [projectiles/custom-projectiles.md](../projectiles/custom-projectiles.md) и [damage-and-armor.md](damage-and-armor.md).
- `Spring.SetUnitMaxRange(unitID, maxRange)` — порог сближения; `Spring.GetUnitMaxRange`.
- `Spring.UnitWeaponFire(unitID, weaponNum)` и `Spring.UnitWeaponHoldFire(unitID, weaponNum)` — ручной выстрел/удержание (`LuaSyncedCtrl.cpp`, см. `inventory/lua-api.json`).
- `Spring.SetUnitUseWeapons(unitID, forceUseWeapons?, allowUseWeapons?)` — разрешить/запретить обновление оружия в целом (`CUnit::forceUseWeapons/allowUseWeapons`).
- `Spring.SetUnitStockpile(unitID, stockpileCount?, buildPercent?)` (число патронов и прогресс `0..1`) и `Spring.GetUnitStockpile(unitID)` → `numStockpiled, numStockpileQued, buildPercent` (порядок из `LuaSyncedRead.cpp`; работает только при наличии `stockpileWeapon` у юнита).

### Щиты и снаряды

- Щит: `Spring.SetUnitShieldState(unitID, weaponID?, enabled?, power?)`, `Spring.SetUnitShieldRechargeDelay(unitID, weaponID?, rechargeTime?)` (время в секундах; `nil` эмулирует обычное попадание), `Spring.GetUnitShieldState(unitID, weaponNum?)` → `isEnabled (число 0/1), currentPower`.
- Снаряды: `Spring.SetProjectileCEG(projectileID, cegNameOrID)`, `Spring.SetProjectileDamages`, `Spring.SetProjectileTarget`, `Spring.SetProjectileTimeToLive`, `Spring.SetProjectileMoveControl`, `Spring.SetProjectilePosition/Velocity/Gravity`, `Spring.SetProjectileIsIntercepted`.

## Гаджеты: перехват логики наведения и щитов

Synced call-in'ы (`LuaHandleSynced.cpp`):

- `AllowWeaponTargetCheck(attackerID, attackerWeaponNum, attackerWeaponDefID) -> number`: synced call-in; по умолчанию/без хука возвращается `-1` (использовать стандартную логику). Реализация `CSyncedLuaHandle::AllowWeaponTargetCheck` возвращает одно целое число; в `CWeapon::AllowWeaponAutoTarget` при `checkAllowed >= 0` это значение сразу возвращается как ответ (`0` — запретить автонаведение, непустое/1 — разрешить). Вызывается только для `WeaponDef`, подключённых через `Script.SetWatchAllowTarget` или `Script.SetWatchWeapon`.
- `AllowWeaponTarget(attackerID, targetID, attackerWeaponNum, attackerWeaponDefID, defPriority) -> allowed, newPriority`: фильтр/переопределение приоритета цели при `GenerateWeaponTargets` (вызывается в `AutoTarget`/AI-автогенерации; только для отслеживаемых `WeaponDef` через `SetWatchAllowTarget`/`SetWatchWeapon`). Возврат: boolean `allowed` и число `newPriority`; если не хотите менять приоритет, верните `defPriority`.
- `AllowWeaponInterceptTarget(interceptorUnitID, interceptorWeaponNum, targetProjectileID) -> allowed`: synced call-in, вызывается из `CInterceptHandler::Update` для перехватчика (только при watch через `SetWatchAllowTarget`/`SetWatchWeapon`); `false` запрещает перехват конкретного снаряда.
- `ShieldPreDamaged(projectileID, projectileOwnerID, shieldWeaponNum, shieldCarrierID, bounceProjectile, beamEmitterWeaponNum?, beamEmitterUnitID?, startX/Y/Z, hitX/Y/Z) -> handle`: перехват столкновения со щитом (возврат `true` — движок не вмешивается). Для лучей `projectileID = -1`, `projectileOwnerID = -1`; подробнее — [interceptors-and-shields.md](interceptors-and-shields.md).

## Пример: блокировка выстрела и ручное наведение (Lua unit script framework)

```lua
-- scripts/my_unit.lua (структура для gadget unit_script; иллюстративно, не запускалось)
function script.Create()
    -- piece-ы ищутся по имени: piece("turret", "barrel")
end

function script.QueryWeapon1()
    return piece("barrel")
end

function script.AimFromWeapon1()
    return piece("turret")
end

-- heading/pitch в радианах в системе юнита; framework сам выставит aimReady по возврату.
function script.AimWeapon1(heading, pitch)
    Turn(piece("turret"), y_axis, heading, 0.2)
    Turn(piece("barrel"), x_axis, pitch, 0.2)
    WaitForTurn(piece("turret"), y_axis)
    WaitForTurn(piece("barrel"), x_axis)
    return true
end

-- Запрещаем стрельбу по союзникам и по целям, которые не "primary" (пример фильтра)
function script.BlockShot1(targetUnitID, userTarget)
    if userTarget or not targetUnitID then return false end
    local ud = UnitDefs[Spring.GetUnitDefID(targetUnitID)]
    return ud and ud.customParams and ud.customParams.ignoreByTurrets == "1"
end
```

Разбор примера:

- `QueryWeapon1` возвращает piece ствола (точка вылета), `AimFromWeapon1` — башню (откуда считается направление). Оба piece'а должны существовать в модели (см. [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md)).
- `AimWeapon1(heading, pitch)` получает углы в радианах; framework сам вызовет `Spring.SetUnitWeaponState(unitID, 1, "aimReady", ...)` после возврата `true`.
- `BlockShot1(targetUnitID, userTarget)` возвращает `true`, чтобы **запретить** выстрел; первый аргумент — цель (или `nil`), второй — признак ручного приказа игрока. В этом примере стрельба блокируется по целям с `customParams.ignoreByTurrets == "1"` и никогда не блокируется при ручном приказе.

## Пример: гаджет-фильтр целей

```lua
-- gadgets/weapon_target_filter.lua (иллюстративно)
function gadget:AllowWeaponTarget(attackerID, targetID, attackerWeaponNum, attackerWeaponDefID, defPriority)
    local targetUD = UnitDefs[Spring.GetUnitDefID(targetID)]
    if targetUD and targetUD.customParams and targetUD.customParams.shielded == "1" then
        return true, defPriority * 0.25   -- реже выбирать такую цель
    end
    return true, defPriority
end
```

Чтобы этот хук вызывался, зарегистрируйте оружие в `Initialize`:

```lua
function gadget:Initialize()
    for id, wd in pairs(WeaponDefs) do
        if wd.name == "pulse_cannon" then -- техническое имя = ключ WeaponDef
            Script.SetWatchAllowTarget(id, true)
        end
    end
end
```

(В реальном гаджете проще один раз найти нужный `WeaponDefID` и сохранить его, чтобы не перебирать таблицу в каждом хуке.)

## Типичные ошибки

| Симптом | Причина | Как исправить |
|---|---|---|
| `AimWeapon` возвращает `true`, но оружие не стреляет | Используется `Spring.UnitScript.CreateScript` без framework: возврат `AimWeapon` не обрабатывается | Вызывать `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1)` вручную или использовать `unit_script.lua` |
| `BlockShot1` получает `nil` вместо цели / путаница аргументов | Для нумерованного варианта framework уже убрал `weaponNum` | `BlockShot(weaponNum, targetID, userTarget)` — общий вид; `BlockShot1(targetID, userTarget)` — нумерованный |
| `BlockShot` не влияет на стрельбу | Функция вернула не boolean (например, число/строку) | Возвращать строго `true`/`false`; иначе движок пишет ошибку и удаляет call-in |
| `AllowWeaponTarget` не вызывается | `WeaponDef` не подключён через `Script.SetWatchAllowTarget`/`SetWatchWeapon` | Добавить регистрацию в `gadget:Initialize` |
| `AimShield` не включает щит | Низкоуровневый вызов не трактует возврат | Вызывать `Spring.SetUnitShieldState(unitID, weaponNum, true/false)` или использовать framework |
| `Spring.GetUnitWeaponState(unitID, 1, "range")` возвращает `nil` | Неверный номер оружия (нужен 1-based) или оружие отсутствует | Проверить `#UnitDefs[udID].weapons` и передавать номер 1..N |
| Ошибка в unit-скрипте приводит к «зависанию» наведения | `allowNonBlockingAim = false` блокирует выстрел до завершения `AimWeapon` | Исправить ошибку Lua или включить `allowNonBlockingAim = true` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `rts/Sim/Units/Scripts/UnitScript.cpp#L984` — `GetUnitVal` и доступ к скриптовым значениям оружия.
    - `rts/Sim/Weapons/Weapon.cpp#L228-L431` — скриптовые вызовы оружия: `CobBlockShot()` вызывает `owner->script->BlockShot(weaponNum, currentTarget.unit, currentTarget.isUserTarget)`; `CallAimingScript`/`CanCallAimingScript` вычисляют `heading`/`pitch`; `UpdateWeaponPieces` запрашивает `QueryWeapon`/`AimFromWeapon`.
    - `rts/Sim/Units/Scripts/LuaUnitScript.cpp` — низкоуровневые `CLuaUnitScript::BlockShot` (3 аргумента: `weaponNum + LUA_WEAPON_BASE_INDEX`, `targetUnit`, `userTarget`), `TargetWeight` (2 аргумента), `AimWeapon` (3 аргумента), `AimShieldWeapon` (1 аргумент), `FireWeapon`, `Shot`, `EndBurst`; `PopBoolean`/`PopNumber` удаляют call-in при неверном типе возврата.
    - `rts/Sim/Units/Scripts/CobInstance.cpp#L450-L461`, `#L496-L524`, `#L712-L733` — COB-обёртки `AimWeaponX`/`BlockShotX`/`TargetWeightX` и `CBAimWeapon`/`CBAimShield`.
    - `rts/Lua/LuaSyncedCtrl.cpp#L2483-L2564` — `SetUnitWeaponState`; `#L2631` — `SetUnitWeaponDamages`; `#L7521` — `SpawnProjectile`.
    - `rts/Lua/LuaSyncedRead.cpp#L5189-L5325` — `GetUnitWeaponState`.
    - `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L583-L607` — `Wrap_AimWeapon` (поток + `aimReady`); `Wrap_AimShield`; диспетчер нумерованных функций `weapon_funcs` (`QueryWeapon`, `AimFromWeapon`, `AimWeapon`, `AimShield`, `FireWeapon`, `Shot`, `EndBurst`, `BlockShot`, `TargetWeight`).
    - `rts/Lua/LuaHandleSynced.cpp` — `AllowWeaponTargetCheck`, `AllowWeaponTarget`, `AllowWeaponInterceptTarget`, `ShieldPreDamaged`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Scripts/UnitScript.cpp#L984` — GetUnitVal](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L984)
    - [`rts/Sim/Weapons/Weapon.cpp#L228-L431` — скриптовые вызовы оружия](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L228)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L2483-L2631` — SetUnitWeaponState](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2483)
    - [`rts/Lua/LuaSyncedRead.cpp#L5189-L5325` — GetUnitWeaponState](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5189)
    - [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L583)
    - [`rts/Sim/Units/Scripts/LuaUnitScript.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp) — `BlockShot` с тремя аргументами, `TargetWeight`, `AimWeapon`.
    - Статус: `VERIFIED_SOURCE`; примеры `scripts/my_unit.lua` и гаджета взяты из оригинальной страницы и не запускались в движке; синтаксис и аргументы сверены с `LuaUnitScript.cpp` и `unit_script.lua`.

## Связанные материалы

- [Оружие: как добавить пушку юниту](index.md) · [Наведение и выбор цели](targeting-and-aiming.md) · [Перехватчики и щиты](interceptors-and-shields.md)
- [Анимации: события и call-in'ы](../animations/events-callins.md) · [Lua Unit Scripts](../animations/lua-unit-scripts.md)
- [Call-in'ы unit script](../lua-api/call-ins/unit-script-callins.md) · [`Spring.UnitScript`](../lua-api/namespaces/spring-unitscript.md)
- [Synced API](../lua-api/synced-control/index.md) · [Synced Read](../lua-api/synced-read/index.md)
- Проект [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md) — живой пример `AimWeapon1`/`QueryWeapon1`/`AimFromWeapon1`.

## Следующий шаг

Освойте перехват снарядов и щиты — переходите к [Перехватчикам и щитам](interceptors-and-shields.md).
