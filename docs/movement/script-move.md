# `Spring.MoveCtrl` и `CScriptMoveType`

Источники: `rts/Lua/LuaSyncedMoveCtrl.cpp`, `rts/Sim/MoveTypes/ScriptMoveType.*`, `rts/Sim/Units/Unit.cpp`, `rts/Sim/MoveTypes/MoveTypeFactory.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

`Spring.MoveCtrl` — синхронизированный API полного управления движением отдельных юнитов. `MoveCtrl.Enable(unitID)` подменяет обычный MoveType на `CScriptMoveType`; после `Disable` возвращается прежний контроллер ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L33-L92), [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L670-L701)).

## Включение и отключение

```lua
Spring.MoveCtrl.Enable(unitID)     -- включить (если уже включён — no-op)
Spring.MoveCtrl.IsEnabled(unitID)  -- boolean
Spring.MoveCtrl.Disable(unitID)    -- вернуть обычный MoveType
```

- `EnableScriptMoveType()` сохраняет `prevMoveType`, вызывает `prevMoveType->Disconnect()`, создаёт `CScriptMoveType` в `smtMemBuffer` ([Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L670-L679)).
- `DisableScriptMoveType()` удаляет `CScriptMoveType`, восстанавливает `prevMoveType` и `Connect()`, сбрасывает цель на `oldPos` и вызывает `StopMoving()` ([Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L681-L701)).
- Все методы `MoveCtrl.*`, работающие с состоянием, требуют, чтобы `UsingScriptMoveType()` был `true`, иначе тихо возвращают `nil`/ничего (кроме `IsEnabled/Enable/Disable`), см. `ParseScriptMoveType` ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L110-L120)).
- `ParseUnit` проверяет `CanControlUnit(L, unit)` — управлять можно только своими/подконтрольными юнитами ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L97-L107)).

## Поля `CScriptMoveType` и значения по умолчанию

([ScriptMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L53-L90))

| Поле | Default | Смысл |
|---|---|---|
| `velVec` | `0` | Основная скорость, эльмы/кадр; интегрируется при `extrapolate` |
| `relVel` | `0` | Скорость в локальных осях юнита (`rightdir * -x + updir * y + frontdir * z`) |
| `rot` | `0` | Euler-углы ориентации (передаются в `SetDirVectorsEuler`) |
| `rotVel` | `0` | Угловая скорость Euler, рад/кадр (применяется при `useRotVel`) |
| `mins`/`maxs` | `±1e9` | AABB-ограничители позиции (`SetLimits`) |
| `tag` | `0` | Произвольный int-тег (`SetTag/GetTag`) |
| `drag` | `0.0` | Линейное затухание: `velVec *= (1 - drag)` каждый кадр |
| `groundOffset` | `0.0` | Смещение над `GetHeightReal` при `trackGround` |
| `gravityFactor` | `0.0` | Множитель `mapInfo->map.gravity` (0 — гравитации нет) |
| `windFactor` | `0.0` | Множитель текущего ветра |
| `extrapolate` | `true` | Включён ли интегратор скорости/гравитации/ветра/`relVel` |
| `useRelVel` | `false` | Автоматически включается при ненулевом `SetRelativeVelocity` |
| `useRotVel` | `false` | Автоматически включается при ненулевом `SetRotationVelocity` |
| `trackSlope` | `false` | Выравнивать `updir` по рельефу (через `UpdateDirVectors`) |
| `trackGround` | `false` | Не давать уйти ниже `GetHeightReal + groundOffset` |
| `trackLimits` | `false` | Вызывать `MoveCtrlNotify(unitID, unitDefID, unitTeam, 2)` при выходе за `mins/maxs` |
| `noBlocking` | `false` | Не регистрировать юнит в блокировочной карте |
| `groundStop` | `false` | При касании земли обнулять скорости и вызывать `MoveCtrlNotify(unitID, unitDefID, unitTeam, 1)` (`SetCollideStop`) |
| `limitsStop` | `false` | При выходе за limits останавливать на границе |
| `scriptNotify` | `HitNothing=0` | Внутреннее состояние уведомлений: `HitGround=1`, `HitLimit=2` |

`UseHeading(false)` выставляется в конструкторе: `CScriptMoveType` не использует `heading` для управления, а задаёт ориентацию через матрицу (`SetRotation`/`SetPhysics`).

## Методы API

Все методы ниже — синхронизированные, регистрируются в `LuaSyncedMoveCtrl::PushMoveCtrl` ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L33-L92)).

### Состояние и тег

| Метод | Поведение | Источник |
|---|---|---|
| `IsEnabled(unitID)` | `true`, если активен `CScriptMoveType` | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L140-L154) |
| `SetTag(unitID, tag)`, `GetTag(unitID)` | int-тег; `GetTag` возвращает `nil`, если MoveCtrl не активен | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L191-L222) |
| `SetProgressState(unitID, state)` | `0/"done"`, `1/"active"`, `2/"failed"`; иное → Lua error | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L229-L274) |
| `SetExtrapolate(unitID, bool)` | Вкл/выкл интегратор | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L279-L293) |

### Позиция, скорость, вращение

| Метод | Поведение |
|---|---|
| `SetPhysics(unitID, posX,posY,posZ, velX,velY,velZ, rotX,rotY,rotZ)` | `SetPosition + SetVelocity + SetRotation`; аргументы синхронизируются (`ASSERT_SYNCED`) |
| `SetPosition(unitID, x,y,z)` | `owner->Move(pos, false)` — прямое перемещение (без блокировочной проверки) |
| `SetVelocity(unitID, vx,vy,vz)` | `owner->SetVelocityAndSpeed(velVec = vel)` |
| `SetRelativeVelocity(unitID, rx,ry,rz)` | `relVel` в осях юнита; ненулевое значение включает `useRelVel` |
| `SetRotation(unitID, rx,ry,rz)` | `owner->SetDirVectorsEuler(rot = rot)` |
| `SetRotationVelocity(unitID, rvx,rvy,rvz)` | угловая скорость; ненулевое значение включает `useRotVel` |
| `SetHeading(unitID, heading)` | `short` heading; вызывает `owner->SetHeading`/`AddHeading` (см. `CScriptMoveType::SetHeading`) |
| `SetRotationOffset` | **устарел**, no-op (`@deprecated`) |

Источники: [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L298-L470), [ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L196-L230).

### Окружение, ограничения, уведомления

| Метод | Поведение | Источник |
|---|---|---|
| `SetTrackSlope(unitID, bool)` | `trackSlope` | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L475-L489) |
| `SetTrackGround(unitID, bool)` | `trackGround` | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L492-L506) |
| `SetTrackLimits(unitID, bool)` | `trackLimits` | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L509-L523) |
| `SetGroundOffset(unitID, number)` | `groundOffset` для `trackGround` | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L526-L540) |
| `SetGravity(unitID, factor)` | `gravityFactor` (множитель гравитации карты) | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L543-L557) |
| `SetDrag(unitID, drag)` | `velVec *= (1-drag)` каждый кадр (линейный drag) | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L560-L574) |
| `SetWindFactor(unitID, factor)` | множитель ветра | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L577-L591) |
| `SetLimits(unitID, minX,minY,minZ, maxX,maxY,maxZ)` | `mins`/`maxs` | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L594-L614) |
| `SetNoBlocking(unitID, bool)` | убирает/ставит юнит в `GroundBlockingObjectMap`, **не** меняя `collidableStateBits` | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L619-L635) |
| `SetShotStop`, `SetSlopeStop` | no-op (пустые функции) | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L638-L639) |
| `SetCollideStop(unitID, bool)` | `groundStop` (несмотря на имя `SetCollideStop`; останавливает только при касании земли) | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L642-L656) |
| `SetLimitsStop(unitID, bool)` | `limitsStop` | [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L659-L673) |

### Данные MoveType и MoveDef

`SetAirMoveTypeData`, `SetGunshipMoveTypeData`, `SetGroundMoveTypeData` принимают либо таблицу `{key = value}`, либо пару `key, value`, возвращают количество применённых полей и пишут предупреждение при неподходящем типе/ключе ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L778), [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L833-L974)). Списки ключей — в [air.md](air.md#настройка-lua), [hover.md](hover.md#lua-setgunshipmovetypedata), [ground.md](ground.md#настройка-через-lua).

- Эти функции **не требуют** включённого `MoveCtrl`: они работают с текущим обычным MoveType (через `dynamic_cast`) и возвращают Lua error, если тип несовместим (`"[%s] unit %d has incompatible movetype for %s"`) ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L748)).
- `SetMoveDef(unitID, moveDef)` — см. [ground.md](ground.md) и [movement/index.md](index.md); возвращает `true/false`.

## Алгоритм `Update()`

`CScriptMoveType::Update()` ([ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L163)):

1. Если `useRotVel`: `rot += rotVel; owner->SetDirVectorsEuler(rot)`.
2. Если `extrapolate`:
   ```text
   grav = Up * mapInfo->map.gravity * gravityFactor
   wind = envResHandler.GetCurrentWindVec() * windFactor
   unit = useRelVel ? (frontdir*relVel.z + updir*relVel.y - rightdir*relVel.x) : 0
   owner->Move(grav + velVec, true)
   owner->Move(wind, true)
   owner->Move(unit, true)
   velVec += grav
   velVec *= (1 - drag)
   owner->SetVelocityAndSpeed(velVec)
   ```
   Гравитация накапливается в `velVec` (как ускорение), `wind` и `relVel` добавляются к позиции, но **не** накапливаются в скорости.
3. Если `trackGround`:
   ```text
   gndMin = CGround::GetHeightReal(pos.x, pos.z) + groundOffset
   if (owner->pos.y <= gndMin) {
       Move(Up * (gndMin - pos.y), true)
       owner->speed.y = 0
       if (groundStop) {
           velVec = relVel = rotVel = 0
           scriptNotify = HitGround
       }
   }
   ```
4. `CheckLimits()`: клампит `pos` в `[mins, maxs]` и обнуляет скорость по соответствующей оси; если позиция изменилась и `limitsStop` — применяет кламп и скорость; если `trackLimits` — `scriptNotify = HitLimit` и сразу `CheckNotify()`.
5. Если `trackSlope`: `owner->UpdateDirVectors(owner->IsOnGround(), owner->IsInAir(), unitDef->upDirSmoothing); owner->UpdateMidAndAimPos()`.
6. Если позиция не изменилась — `CheckNotify()` и `return false`.
7. `if (!noBlocking) owner->Block()`; `CheckNotify()`; `return true`.

`CheckNotify()` ([ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L83-L95)):

- Если `scriptNotify != HitNothing`, вызывает `eventHandler.MoveCtrlNotify(owner, scriptNotify)`.
- Если Lua-обработчик вернул `true`, MoveCtrl **автоматически отключается** (`owner->DisableScriptMoveType()`), что удаляет `CScriptMoveType` (комментарий в коде).
- Иначе `scriptNotify = HitNothing`.

Имена состояний: `HitGround=1`, `HitLimit=2` ([ScriptMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L31-L35)). Callin `SyncedCallins:MoveCtrlNotify(unitID, unitDefID, unitTeam, data) -> boolean` — синхронизированный; `data` — целое `1`/`2` ([LuaHandleSynced.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1379-L1414)).

## Примеры

### Плавный «лифт» / телепорт с уведомлением

```lua
local unitID = Spring.GetSelectedUnits()[1]

-- Поднять юнит на 200 эльмов за 2 секунды (60 кадров)
function Gadget:GameFrame(frameNum)
    if not unitID then return end
    if frameNum == 0 then
        Spring.MoveCtrl.Enable(unitID)
        Spring.MoveCtrl.SetExtrapolate(unitID, false) -- сами управляем позицией
        Spring.MoveCtrl.SetNoBlocking(unitID, true)
        Spring.MoveCtrl.SetTag(unitID, 42)
    end
    local f = frameNum % 60
    local x, y, z = Spring.GetUnitPosition(unitID)
    Spring.MoveCtrl.SetPosition(unitID, x, y + 200 / 60, z)
    if f == 59 then
        Spring.MoveCtrl.SetNoBlocking(unitID, false) -- сбросить ДО Disable: после Disable метода уже нет
        Spring.MoveCtrl.Disable(unitID)
    end
end
```

> Примечание (`VERIFIED_SOURCE`): `SetNoBlocking` требует активного `CScriptMoveType` (`ParseScriptMoveType`), поэтому вызывать его после `Disable` бессмысленно. Кроме того, деструктор `~CScriptMoveType` всегда вызывает `owner->UnBlock()` ([ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L71-L80)). Пример иллюстративный, `PARTIAL`.

### Баллистический снаряд-юнит с уведомлением о земле

```lua
local unitID = Spring.GetSelectedUnits()[1]
Spring.MoveCtrl.Enable(unitID)
Spring.MoveCtrl.SetExtrapolate(unitID, true)
Spring.MoveCtrl.SetGravity(unitID, 1.0)      -- обычная гравитация карты
Spring.MoveCtrl.SetDrag(unitID, 0.0)
Spring.MoveCtrl.SetVelocity(unitID, 5, 8, 2) -- эльмы/кадр
Spring.MoveCtrl.SetTrackGround(unitID, true)
Spring.MoveCtrl.SetGroundOffset(unitID, 0)
Spring.MoveCtrl.SetCollideStop(unitID, true) -- при касании земли остановиться и уведомить

function Gadget:MoveCtrlNotify(unit, unitDefID, unitTeam, data)
    if unit == unitID and data == 1 then -- 1 = HitGround, 2 = HitLimit
        Spring.Echo("Landed!")
        return true -- true = вернуть движку обычное управление (MoveCtrl отключается)
    end
    return false
end
```

Статус примера `PARTIAL` (иллюстрация API). Сигнатура callin: `MoveCtrlNotify(unitID, unitDefID, unitTeam, data: integer) -> boolean engineControl`; `data` — `1` для `HitGround`, `2` для `HitLimit` ([ScriptMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L31-L35), [LuaHandleSynced.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1379-L1414)).

### Ограничения и остановка на границе

```lua
Spring.MoveCtrl.Enable(unitID)
Spring.MoveCtrl.SetExtrapolate(unitID, true)
Spring.MoveCtrl.SetLimits(unitID, 0, 0, 0, 1024, 1024, 1024)
Spring.MoveCtrl.SetTrackLimits(unitID, true)
Spring.MoveCtrl.SetLimitsStop(unitID, true)
Spring.MoveCtrl.SetVelocity(unitID, 10, 0, 0)
```

При достижении `x = 1024` скорость по X обнуляется, вызывается `MoveCtrlNotify(..., data = 2)` (`HitLimit`); при возврате `false` уведомление сбрасывается и движение продолжается с оставшимися компонентами (будут упёрты в границу); при возврате `true` `CScriptMoveType` удаляется и юнит возвращается к обычному MoveType.

## Типичные ошибки

- **`SetGravity` не глобальная гравитация**: множитель действует только на `CScriptMoveType` при `extrapolate=true`, на `0` — гравитации нет (`gravityFactor=0`). Для снарядов — `Spring.SetProjectileGravity`, для карты — `mapinfo.gravity`/modrule (`UNSUPPORTED` глобального `Spring.SetGravity`).
- **`SetExtrapolate(false)` не останавливает `SetVelocity`**: скорость сохраняется, но позиция не обновляется автоматически; нужно `SetPosition` вручную или `SetVelocity(0,0,0)`.
- **`SetCollideStop` не проверяет юнитов**: это только `groundStop` для `trackGround`; столкновений с объектами `CScriptMoveType` не делает.
- **`trackGround` использует `GetHeightReal`, а не воду/`waterline`**: для плавающих юнитов и воды `gndMin` — дно, а не поверхность; для удержания на воде вручную учитывайте `-waterline`/`0`.
- **`SetNoBlocking` не меняет `collidableStateBits`**: юнит может остаться коллидируемым для снарядов/трасс, хотя исчезнет из `GroundBlockingObjectMap` ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L619-L635)).
- **`SetPosition` двигает `pos`, `midPos` и `aimPos`**: `CSolidObject::Move` смещает все три на одну и ту же дельту; при `trackSlope` дополнительно вызывается `owner->UpdateDirVectors`/`UpdateMidAndAimPos` ([SolidObject.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L155-L164), [ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L145-L148)).
- **`SetRotationVelocity` использует Euler-углы без инерции/коллизий**: `rot += rotVel` каждый кадр, `drag`/гравитация на вращение не действуют.
- **Несколько `MoveCtrl.Enable` подряд**: повторный вызов — no-op; `Disable` возвращает исходный MoveType и останавливает юнит.
- **MoveCtrl в synced-коде**: API синхронизирован; `SetPhysics/Position/Velocity/Rotation` проверяют `ASSERT_SYNCED` (NaN/бесконечности запрещены).
