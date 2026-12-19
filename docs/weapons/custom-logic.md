# Скриптовая логика и Lua-управление оружием

**Статус:** `VERIFIED_SOURCE` (`UnitScript.h/.cpp`, `LuaUnitScript.cpp`, `CobInstance.cpp`, `Weapon.cpp`, `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`, `LuaHandleSynced.cpp`).

## Скриптовые call-in'ы оружия

Для каждого оружия `n` (в Lua-скриптах и Lua API индексация 1-based; в COB для оружия 2,3 используются суффиксы `QueryWeapon2`, `AimWeapon3`...) движок вызывает функции из таблицы скрипта юнита (см. [animations/events-callins.md](../animations/events-callins.md) и [lua-api/call-ins/unit-script-callins.md](../lua-api/call-ins/unit-script-callins.md)):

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

**Особенности:**

- **`AimWeapon` (Lua):** низкоуровневый `CLuaUnitScript::AimWeapon` вызывает функцию с аргументами `(weaponNum, heading, pitch)` (радианы в системе юнита) и **не обрабатывает возврат**. Вручную (через `Spring.UnitScript.CreateScript`) нужно вызвать `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1/0)`. Framework `unit_script.lua` оборачивает `AimWeapon` в поток и после возврата `true/false` сам вызывает `SetUnitWeaponState(..., "aimReady", 1.0/0.0)` ([`unit_script.lua#L583-L607`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L583)). В COB `AimWeaponX` возвращает 1/0, что через `CBAimWeapon` становится `angleGood` (`CobInstance.cpp#L450-L461`, `#L712-L733`).
- **`AimShield` (Lua):** низкоуровневый `CLuaUnitScript::AimShieldWeapon` вызывает `AimShield(weaponNum)`; возврат не интерпретируется — вызывайте `Spring.SetUnitShieldState(unitID, weaponNum, enabled)` вручную. Framework `Wrap_AimShield` оборачивает `AimShield` в поток и по возврату вызывает `Spring.SetUnitShieldState(unitID, weaponNum, enabled)`. В COB для щита используется та же функция `AimWeaponX` (с `heading=0, pitch=0`), возврат 0/1 → `SetEnabled` через `CBAimShield`.
- **`BlockShot`:** Lua-функция должна вернуть boolean (`PopBoolean`; не-boolean → ошибка в лог и удаление call-in); COB `BlockShotX` возвращает 0/1 (`CobInstance.cpp#L496-L510`).
- **`TargetWeight`:** Lua возвращает обычное число (по умолчанию `1.0`); в COB значение возвращается в единицах `COBSCALE` (`65536` = 1.0) и делится на `COBSCALE` (`CobInstance.cpp#L512-L524`).
- **Синхронность/потоки:** `FireWeapon` в framework обёрнут в поток (`thread_wrap`); `EndBurst` и `Shot` не обёрнуты. Полный список `thread_wrap`: `RockUnit`, `Falling`, `Landed`, `BeginTransport`, `TransportPickup`, `StartUnload`, `EndTransport`, `TransportDrop`, `StartBuilding`, `StopBuilding`, `FireWeapon`; `AimWeapon`/`AimShield`/`Killed` обёрнуты отдельно; `Create` запускается framework'ом после регистрации; `Destroy` перезаписывается framework'ом. `QueryWeapon`/`AimFromWeapon`/`Shot`/`EndBurst`/`BlockShot`/`TargetWeight` вызываются синхронно в кадре симуляции.
- `CWeapon::UpdateWeaponPieces` предупреждает, если оба `QueryWeapon` и `AimFromWeapon` не вернули валидные piece'ы (`Weapon.cpp#L235-L270`). Если задан только один — второй берётся равным первому.

## Lua API для оружия

Синхронизированные функции (`LuaSyncedCtrl`, `LuaSyncedRead`; `weaponNum` — 1-based):

- `Spring.GetUnitWeaponState(unitID, weaponNum, stateName?)` — без `stateName` возвращает 5 значений: `angleGood (boolean), reloadReady (boolean), reloadStatus (number), salvoLeft, numStockpiled`. Именованные состояния: `reloadState`/`reloadFrame` (кадр), `reloadTime` (сек), `reloadTimeXP` (сек с опытом), `reaimTime` (кадры), `accuracy` (с опытом), `sprayAngle` (с опытом), `range`, `projectileSpeed`, `autoTargetRangeBoost`, `burst`, `burstRate` (сек), `windup` (сек), `projectiles`, `salvoError` (таблица `{x,y,z}`), `salvoLeft`, `nextSalvo` (кадр), `targetMoveError` (с опытом), `avoidFlags`, `collisionFlags`, `ttl` (сек). См. [`LuaSyncedRead.cpp#L5189-L5325`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5189).
- `Spring.SetUnitWeaponState(unitID, weaponNum, key, value)` / таблица `WeaponState`: `reloadState`/`reloadFrame` (кадр), `reloadTime` (сек), `reaimTime` (кадры), `accuracy`, `sprayAngle`, `range`, `projectileSpeed`, `autoTargetRangeBoost`, `burst`, `burstRate` (сек), `windup` (сек), `projectiles`, `salvoLeft`, `nextSalvo` (кадр), `aimReady` (число/boolean → `angleGood`), `forceAim` (сдвигает `lastAimedFrame -= значение или reaimTime`), `avoidFlags`, `collisionFlags`, `ttl` (сек). См. [`LuaSyncedCtrl.cpp#L2483-L2564`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2483).
- `Spring.GetUnitWeaponDamages(unitID, weaponNum | "selfDestruct" | "explode")` — таблица урона (`WeaponDamages` + индексы брони); `Spring.SetUnitWeaponDamages` — изменение (с копированием `DynDamageArray` при необходимости).
- `Spring.GetUnitWeaponVectors(unitID, weaponNum)` → `aimFromX/Y/Z, muzzleX/Y/Z, dirX/Y/Z`; `Spring.GetUnitWeaponTarget(unitID, weaponNum)` → тип цели и параметры; `Spring.GetUnitWeaponTryTarget/TestTarget/TestRange/HaveFreeLineOfFire/CanFire(...)` — прямые вызовы проверок (`LuaSyncedRead.cpp`).
- `Spring.SetUnitMaxRange(unitID, maxRange)` — порог, на котором юнит прекращает сближение (не путать с `WeaponDef::range`); `Spring.GetUnitMaxRange`.
- `Spring.UnitWeaponFire(unitID, weaponNum)` и `Spring.UnitWeaponHoldFire(unitID, weaponNum)` — ручной выстрел/удержание (`LuaSyncedCtrl.cpp`, см. `inventory/lua-api.json`).
- `Spring.SetUnitUseWeapons(unitID, forceUseWeapons?, allowUseWeapons?)` — разрешить/запретить обновление оружия в целом (`CUnit::forceUseWeapons/allowUseWeapons`).
- `Spring.SetUnitStockpile(unitID, stockpile?, buildPercent?)` и `Spring.GetUnitStockpile(unitID)` → `numStockpiled, numStockpileQued, buildPercent` (порядок из `LuaSyncedRead.cpp#L3917-L3930`; работает только при наличии `stockpileWeapon` у юнита).
- Щит: `Spring.SetUnitShieldState(unitID, weaponID?, enabled?, power?)`, `Spring.SetUnitShieldRechargeDelay(unitID, weaponID?, rechargeTime?)` (время в секундах; `nil` эмулирует обычное попадание), `Spring.GetUnitShieldState(unitID, weaponNum?)` → `isEnabled (число 0/1), currentPower`.
- `Spring.SetProjectileCEG(projectileID, cegNameOrID)`, `Spring.SetProjectileDamages`, `Spring.SetProjectileTarget`, `Spring.SetProjectileTimeToLive`, `Spring.SetProjectileMoveControl`, `Spring.SetProjectilePosition/Velocity/Gravity`, `Spring.SetProjectileIsIntercepted`.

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

## Ссылки

- [`rts/Sim/Units/Scripts/UnitScript.cpp#L984` — GetUnitVal](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L984)
- [`rts/Sim/Weapons/Weapon.cpp#L228-L431` — скриптовые вызовы оружия](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L228)
- [`rts/Lua/LuaSyncedCtrl.cpp#L2483-L2631` — SetUnitWeaponState](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2483)
- [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L583)
- [Анимации: call-in'ы](../animations/events-callins.md) · [Оружие: наведение](targeting-and-aiming.md)
