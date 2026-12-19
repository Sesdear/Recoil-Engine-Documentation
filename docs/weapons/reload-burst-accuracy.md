# Перезарядка, бурсты и точность

**Статус:** `VERIFIED_SOURCE` (`Weapon.cpp`, `WeaponDef.cpp`, `WeaponLoader.cpp`, `Cannon.cpp`, `BeamLaser.cpp`). Все временные интервалы внутри симуляции — в кадрах при `GAME_SPEED = 30`; в тегах `WeaponDef` — секунды, кроме отмеченных.

## Тайминги стрельбы

| Тег `WeaponDef` | Поле `CWeapon` | Значение по умолчанию | Поведение |
|---|---|---|---|
| `reloadTime` (сек) | `reloadTime = max(1, int(reloadTime * 30))` | 1.0 | Минимальный интервал между **началом** очередей (burstable). `reloadStatus` выставляется в `frame + reloadTime / owner->reloadSpeed` в момент выстрела (`CWeapon::UpdateFire`, `Weapon.cpp#L509`), а не после последнего выстрела очереди. Поэтому при `reloadTime < burst * burstRate` оружие может стрелять непрерывно. |
| `burst` | `salvoSize` | 1 | Число выстрелов в очереди (salvo) |
| `burstRate` (сек) | `salvoDelay = int(burstRate * 30)` | 0.1 | Задержка между выстрелами внутри очереди (`nextSalvo = frame + salvoDelay`) |
| `windup` (сек) | `salvoWindup = max(0, int(windup*30))` | 0 | Задержка между `UpdateFire` (списание ресурсов/`FireWeapon`) и первым выстрелом (`nextSalvo = frame + salvoWindup`) |
| `projectiles` | `projectilesPerShot` | 1 | Снарядов за один выстрел; для каждого вызывается `Shot(weaponNum)` и `Fire()`; `QueryWeapon` обновляется после каждого (`Weapon.cpp#L596-L604`) |
| `stockpile` | — | false | Оружие не стреляет без `numStockpiled > 0` |
| `stockpileTime` (сек) | — | fallback `reload` | Время «производства» одного боеприпаса (в `CWeapon::UpdateStockpile`: `owner->UseResources(cost * 1/stockpileTime)`; шкала `buildPercent`, по завершении `numStockpiled++`, `StockpileChanged`) |
| `flighttime` (сек) | `ttl` | 0 | Время жизни/топливо снаряда (в зависимости от типа; `WeaponLoader.cpp#L211`) |

Цикл `CWeapon::Update` (`Weapon.cpp#L318-L357`): `UpdateAim` → `UpdateFire` → `UpdateSalvo`.

- **`UpdateFire`** (`Weapon.cpp#L471-L521`): `CanFire(false,false,false)` (проверяет `angleGood`, `salvoLeft == 0`, `nextSalvo <= frame`, `reloadStatus <= frame`, наличие цели, `stockpile`, `fireSubmersed`, `wantedDir.dot(lastRequestedDir) > maxFireAngle`, FPS-кнопки); `TryTarget`; проверка ресурсов (кроме stockpile); `CobBlockShot()`; списание `WeaponDef::cost` (`metalPerShot`/`energyPerShot`) или `numStockpiled--`; `reloadStatus = frame + reloadTime/reloadSpeed`; `salvoLeft = salvoSize`; `nextSalvo = frame + salvoWindup`; `salvoError = gsRNG.NextVector() * (IsMoving ? movingAccuracy : accuracyError)`; `script->FireWeapon(weaponNum)`.
- **`UpdateSalvo`** (`Weapon.cpp#L548-L616`): при `salvoLeft > 0 && frame >= nextSalvo`: `salvoLeft--`, `nextSalvo = frame + salvoDelay`; если `burstControlWhenOutOfArc` (см. `UnitDefWeapon::burstControlWhenOutOfArc`: 0 — без контроля, 1 — `BURST_CONTROL_OUT_OF_ARC_HOLD` не стрелять вне сектора, 2 — `BURST_CONTROL_OUT_OF_ARC_FIRE_FORWARD` стрелять по текущему направлению) — проверка дуги; `decloakOnFire` снимает маскировку; для `projectilesPerShot`: `script->Shot(weaponNum)`, обновление piece/векторов, `Fire(false)`; `script->WorldRockUnit(-wantedDir)` если скрипт имеет `RockUnit`; `commandAI->WeaponFired(this, searchForNewTarget)`; при `salvoLeft == 0` → `script->EndBurst(weaponNum)`.
- **`CanFire`** проверяет `angleGood` (см. [targeting-and-aiming.md](targeting-and-aiming.md)), отсутствие активной очереди (`salvoLeft == 0 && nextSalvo <= frame`), `reloadStatus <= frame`, наличие цели, `stockpile`, `aimFromPos.y <= 0 && !fireSubmersed`, `wantedDir.dot(lastRequestedDir) <= maxFireAngle` (если `maxFireAngle > -1`) и FPS-кнопки мыши.

## BeamLaser: особенность перезарядки

- Для `BeamLaser` без `beamburst` (`CBeamLaser::Init`, [`BeamLaser.cpp#L101`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BeamLaser.cpp#L101)): `salvoDelay=0`, `salvoSize = max(1, int(beamtime * GAME_SPEED))`, `salvoDamageMult = 1/salvoSize`. Луч «стреляет» каждый кадр в течение `beamtime`, распределяя урон; `burst`/`burstRate` для него не работают (используйте `beamburst=true`, чтобы включить обычные burst-теги, при этом `beamtime` фактически перестаёт растягивать урон — `CBeamLaser::FireInternal` всё равно наносит урон за один вызов).
- `sweepFire=true`: `CBeamLaser::UpdateSweep` может стрелять при `reloadStatus <= frame` между целями, тратя `cost / salvoSize` за промежуточный луч (`BeamLaser.cpp#L150-L197`); в коде оставлен комментарий о неполной проверке списания полной стоимости. `sweepFire` не работает для `!HaveTarget` и при `sweepFireState.StopSweep` (когда направление почти совпало с целью `dot >= 0.95`).

## Stockpile (накопление боеприпасов)

- `stockpile=true`: оружие требует `numStockpiled > 0`; `CWeapon::UpdateStockpile` (`Weapon.cpp#L522-L547`) при `stockpileTime > 0` и `numStockpileQued > 0` тратит `cost * (1/stockpileTime)` каждый кадр (т.е. стоимость одного выстрела распределена на `stockpileTime` секунд), по достижении `buildPercent >= 1` увеличивает `numStockpiled`, уменьшает `numStockpileQued`, вызывает `StockpileChanged` (Lua callin) и обновляет иконку `CMD_STOCKPILE`. При `stockpileTime=0` прогресс не идёт (можно реализовать вручную через Lua).
- `CMD_STOCKPILE`: `change = 1`, `RIGHT_MOUSE` инвертирует, `SHIFT` ×5, `CTRL` ×20; изменяет `numStockpileQued` (`CommandAI.cpp#L925-L936`).
- Lua: `Spring.GetUnitStockpile(unitID)` → `numStockpiled, numStockpileQued, buildPercent` (три значения; `LuaSyncedRead.cpp#L3911-L3930`), `Spring.GetUnitWeaponState(unitID, weaponNum, ...)`, `CMD_STOCKPILE`. `StockpileChanged(unitID, unitDefID, team, weaponNum, oldCount, newCount)`.
- `stockpile` работает корректно только для первого stockpile-оружия юнита (в `CWeapon::Init` `owner->stockpileWeapon = this`; комментарий в `WeaponDef.cpp#L162`: «Will only correctly function for the first of each stockpiled weapons a unit has»).

## Точность и разброс

Все значения — **неточность** (inaccuracy), в 16-битных угловых единицах (65536 = полный оборот), кроме `movingAccuracy` (fallback на `accuracy`) и `targetMoveError` (доля). Преобразование: `sin(angle * π / 0xafff)` (`AccuracyToSin`, `WeaponDef.cpp#L128-L133`) — для `accuracy`, `sprayAngle`, `movingAccuracy`; поэтому большие значения (> ~45°) дают почти случайное направление.

- **`accuracy`** — неточность всей очереди (salvo): при `UpdateFire` генерируется `salvoError = randomVector * (owner->IsMoving() ? movingAccuracy : accuracyError)`, который добавляется к направлению каждого выстрела очереди (`SalvoErrorExperience()`). Уменьшается с опытом при `ownerExpAccWeight > 0` (`ExperienceErrorScale = max(0, 1 - limXP * ownerExpAccWeight)`).
- **`sprayAngle`** — неточность отдельных снарядов внутри очереди/залпа: добавляется `randomVector * SprayAngleExperience()` к направлению каждого выстрела (`Cannon.cpp#L122`, `LaserCannon.cpp#L58`, `MissileLauncher.cpp#L53`, `BeamLaser.cpp#L323`).
- **`movingAccuracy`** — используется вместо `accuracy` при `owner->IsMoving()` (см. `CWeapon::UpdateFire`). Fallback — `accuracy`.
- **`targetMoveError`** — случайное смещение точки прицеливания для движущихся целей: `errorVector * (MoveErrorExperience() * GAME_SPEED * unit->speed.w)`, где `MoveErrorExperience = ExperienceErrorScale * targetMoveError` (`Weapon.cpp#L1454-L1462`, `#L1715`).
- **`predictBoost`, `leadLimit`, `leadBonus`, `accurateLeading`** — упреждение (см. [targeting-and-aiming.md](targeting-and-aiming.md)).
- **`ownerExpAccWeight`** — по умолчанию `0` (`WeaponDef.cpp#L543`); задавайте `>0` (обычно `0.25…1.0`), чтобы `ExperienceErrorScale()` уменьшал `accuracy`/`sprayAngle`/`targetMoveError` с ростом `limExperience`.
- **`allowNonBlockingAim`** — см. [custom-logic.md](custom-logic.md) / [targeting-and-aiming.md](targeting-and-aiming.md).

## Пример: очередь с задержкой и разбросом

```lua
-- weapons/autocannon.lua (иллюстративно; ключи сверены с inventory/weapondefs.json)
return {
    autocannon = {
        name        = "autocannon",
        weaponType  = "Cannon",
        turret      = true,
        range       = 420,
        weaponVelocity = 520,
        reloadTime  = 2.4,     -- сек между очередями
        burst       = 5,       -- выстрелов в очереди
        burstRate   = 0.12,    -- сек между выстрелами
        windup      = 0.3,     -- сек задержки перед первым выстрелом
        projectiles = 1,
        accuracy    = 120,     -- неточность очереди
        sprayAngle  = 90,      -- разброс внутри очереди
        movingAccuracy = 300,  -- при движении
        targetMoveError = 0.1,
        ownerExpAccWeight = 0.5,
        damage      = { default = 22, light = 30, heavy = 12 },
        areaOfEffect = 8,
        edgeEffectiveness = 0.2,
        soundStart  = "autocannon_fire",
        soundHitDry = "autocannon_hit",
    },
}
```

## Ссылки

- [`rts/Sim/Weapons/Weapon.cpp#L471-L616` — UpdateFire/UpdateStockpile/UpdateSalvo](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L471)
- [`rts/Sim/Weapons/WeaponDef.cpp#L75-L84` — reload/burst/windup](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L75)
- [`rts/Sim/Weapons/WeaponDef.cpp#L128-L139` — accuracy/spray/lead](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L128)
- [`rts/Sim/Weapons/BeamLaser.cpp#L101-L116` — Init BeamLaser](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BeamLaser.cpp#L101)
