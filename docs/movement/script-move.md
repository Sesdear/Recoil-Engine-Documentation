# `Spring.MoveCtrl` и `CScriptMoveType`

Страница описывает синхронизированный Lua API полного управления движением отдельных юнитов в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Сначала — включение, методы, поля и практические примеры, затем — алгоритм работы и внутреннее устройство.

## Что это такое

`Spring.MoveCtrl` позволяет временно заменить обычный `MoveType` юнита на **`CScriptMoveType`** — контроллер, который не следует приказам и пути, а интегрирует заданные из Lua позицию, скорость, вращение, гравитацию, ветер, drag и ограничения. После `Disable` возвращается прежний контроллер.

```lua
Spring.MoveCtrl.Enable(unitID)     -- включить (если уже включён — no-op)
Spring.MoveCtrl.IsEnabled(unitID)  -- boolean
Spring.MoveCtrl.Disable(unitID)    -- вернуть обычный MoveType
```

## Зачем это нужно

`MoveCtrl` используют для:

- катсцен, телепортов, лифтов и плавных перемещений;
- кастомной физики (полёт, невесомость, парашют);
- снарядов-юнитов и баллистических объектов;
- временного отключения обычного движения (например, на время анимации/сцены).

Важно: `CScriptMoveType` сам **не проверяет столкновения** с юнитами и рельефом, кроме `trackGround`/`trackLimits`. Если нужны коллизии — проверяйте их в Lua или оставляйте обычный `MoveType`.

## Практическая реализация

### Шаг 1. Включите и проверьте

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    Spring.MoveCtrl.Enable(unitID)
    Spring.Echo("MoveCtrl enabled:", Spring.MoveCtrl.IsEnabled(unitID))
end
```

`IsEnabled` вернёт `true`; `Spring.GetUnitMoveTypeData(unitID).name` станет `"script"`. Все методы `MoveCtrl.*`, работающие с состоянием, требуют активного `CScriptMoveType` (`ParseScriptMoveType`), иначе тихо возвращают `nil`/ничего (кроме `IsEnabled/Enable/Disable`). Управлять можно только своими/подконтрольными юнитами (`CanControlUnit`).

### Шаг 2. Настройте поведение

- **Позиция/скорость/вращение:** `SetPosition`, `SetVelocity`, `SetPhysics`, `SetRotation`, `SetRotationVelocity`, `SetRelativeVelocity`, `SetHeading`.
- **Интегратор:** `SetExtrapolate(true)` включает автоматическое движение с накоплением скорости/гравитации/ветра/drag; `SetExtrapolate(false)` — позиция меняется только вашими `SetPosition`/`SetVelocity`.
- **Гравитация/среда:** `SetGravity(unitID, factor)` (множитель гравитации карты; по умолчанию `0`), `SetDrag`, `SetWindFactor`.
- **Ограничения/земля:** `SetTrackGround`, `SetGroundOffset`, `SetCollideStop`, `SetLimits`, `SetTrackLimits`, `SetLimitsStop`, `SetTrackSlope`, `SetNoBlocking`.
- **Уведомления:** `SetCollideStop(true)` + `SetTrackGround(true)` вызывают call-in `MoveCtrlNotify(unitID, unitDefID, unitTeam, data)` с `data = 1` (`HitGround`); `SetTrackLimits(true)` — с `data = 2` (`HitLimit`). Если обработчик вернул `true`, `MoveCtrl` автоматически отключается.

### Шаг 3. Проверьте результат

1. Вызовите пример из следующего раздела в synced-гаджете.
2. Наблюдайте юнит: он поднимется/полетит по заданной траектории.
3. Для отладки читайте `Spring.GetUnitPosition(unitID)` и `Spring.GetUnitVelocity(unitID)` каждый кадр или по таймеру; при касании земли проверьте, что `MoveCtrlNotify` получил `data = 1`, а после возврата `true` — `Spring.MoveCtrl.IsEnabled(unitID) == false`.

## Поля `CScriptMoveType` и значения по умолчанию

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
| `trackLimits` | `false` | Вызывать `MoveCtrlNotify(..., 2)` при выходе за `mins/maxs` |
| `noBlocking` | `false` | Не регистрировать юнит в блокировочной карте |
| `groundStop` | `false` | При касании земли обнулять скорости и вызывать `MoveCtrlNotify(..., 1)` (`SetCollideStop`) |
| `limitsStop` | `false` | При выходе за limits останавливать на границе |
| `scriptNotify` | `HitNothing = 0` | Внутреннее состояние: `HitGround = 1`, `HitLimit = 2` |

`UseHeading(false)` выставляется в конструкторе: `CScriptMoveType` не использует `heading` для управления, а задаёт ориентацию через матрицу (`SetRotation`/`SetPhysics`).

## Методы API

Все методы — синхронизированные, регистрируются в `LuaSyncedMoveCtrl::PushMoveCtrl`.

### Состояние и тег

| Метод | Поведение |
|---|---|
| `IsEnabled(unitID)` | `true`, если активен `CScriptMoveType` |
| `SetTag(unitID, tag)`, `GetTag(unitID)` | int-тег; `GetTag` возвращает `nil`, если MoveCtrl не активен |
| `SetProgressState(unitID, state)` | `0/"done"`, `1/"active"`, `2/"failed"`; иное → Lua error |
| `SetExtrapolate(unitID, bool)` | Вкл/выкл интегратор |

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

### Окружение, ограничения, уведомления

| Метод | Поведение |
|---|---|
| `SetTrackSlope(unitID, bool)` | `trackSlope` |
| `SetTrackGround(unitID, bool)` | `trackGround` |
| `SetTrackLimits(unitID, bool)` | `trackLimits` |
| `SetGroundOffset(unitID, number)` | `groundOffset` для `trackGround` |
| `SetGravity(unitID, factor)` | `gravityFactor` (множитель гравитации карты) |
| `SetDrag(unitID, drag)` | `velVec *= (1 - drag)` каждый кадр (линейный drag) |
| `SetWindFactor(unitID, factor)` | множитель ветра |
| `SetLimits(unitID, minX,minY,minZ, maxX,maxY,maxZ)` | `mins`/`maxs` |
| `SetNoBlocking(unitID, bool)` | убирает/ставит юнит в `GroundBlockingObjectMap`, **не** меняя `collidableStateBits` |
| `SetShotStop`, `SetSlopeStop` | no-op (пустые функции) |
| `SetCollideStop(unitID, bool)` | `groundStop` (останавливает только при касании земли) |
| `SetLimitsStop(unitID, bool)` | `limitsStop` |

### Данные MoveType и MoveDef

`SetAirMoveTypeData`, `SetGunshipMoveTypeData`, `SetGroundMoveTypeData` принимают либо таблицу `{key = value}`, либо пару `key, value`, возвращают количество применённых полей и пишут предупреждение при неподходящем типе/ключе. Списки ключей — в [air.md](air.md#настройка-lua), [hover.md](hover.md#lua-setgunshipmovetypedata), [ground.md](ground.md#настройка-через-lua).

- Эти функции **не требуют** включённого `MoveCtrl`: они работают с текущим обычным MoveType (через `dynamic_cast`) и возвращают Lua error, если тип несовместим (`"[%s] unit %d has incompatible movetype for %s"`).
- `SetMoveDef(unitID, moveDef)` — см. [ground.md](ground.md) и [index.md](index.md); возвращает `true/false`.

## Пример кода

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

> Примечание (`VERIFIED_SOURCE`): `SetNoBlocking` требует активного `CScriptMoveType` (`ParseScriptMoveType`), поэтому вызывать его после `Disable` бессмысленно. Кроме того, деструктор `~CScriptMoveType` всегда вызывает `owner->UnBlock()`. Пример иллюстративный, `PARTIAL`.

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

Статус примера `PARTIAL` (иллюстрация API). Сигнатура callin: `MoveCtrlNotify(unitID, unitDefID, unitTeam, data: integer) -> boolean engineControl`; `data` — `1` для `HitGround`, `2` для `HitLimit`.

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

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `extrapolate` | bool | `true` | Автоинтегрирование скорости/гравитации/ветра/drag | `SetExtrapolate(id, false)` |
| `gravityFactor` | number | `0.0` | Множитель гравитации карты | `SetGravity(id, 1.0)` |
| `drag` | number | `0.0` | Линейное затухание `velVec *= (1-drag)` | `SetDrag(id, 0.02)` |
| `windFactor` | number | `0.0` | Множитель ветра | `SetWindFactor(id, 1.0)` |
| `groundOffset` | number | `0.0` | Смещение над землёй при `trackGround` | `SetGroundOffset(id, 4)` |
| `mins`/`maxs` | float3 | `±1e9` | AABB-границы | `SetLimits(id, 0,0,0, 1024,1024,1024)` |
| `trackGround` | bool | `false` | Не пускать ниже земли | `SetTrackGround(id, true)` |
| `trackLimits` | bool | `false` | Уведомлять о выходе за limits | `SetTrackLimits(id, true)` |
| `limitsStop` | bool | `false` | Останавливать на границе | `SetLimitsStop(id, true)` |
| `groundStop` (`SetCollideStop`) | bool | `false` | Останавливать/уведомлять при касании земли | `SetCollideStop(id, true)` |
| `noBlocking` | bool | `false` | Исключить из блокировочной карты | `SetNoBlocking(id, true)` |
| `trackSlope` | bool | `false` | Выравнивать `updir` по рельефу | `SetTrackSlope(id, true)` |
| `rotVel` | float3 | `0` | Угловая скорость Euler, рад/кадр | `SetRotationVelocity(id, 0, 0.01, 0)` |
| `relVel` | float3 | `0` | Скорость в локальных осях | `SetRelativeVelocity(id, 0, 0, 2)` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Методы `MoveCtrl.*` молча ничего не делают | `MoveCtrl.Enable` не вызван или уже `Disable` | Проверьте `Spring.MoveCtrl.IsEnabled(unitID)`; включайте до вызова методов |
| `SetGravity` не глобальная гравитация | Множитель действует только на `CScriptMoveType` при `extrapolate = true`; по умолчанию `gravityFactor = 0` (глобального `Spring.SetGravity` нет — `UNSUPPORTED`) | Включите `SetExtrapolate(true)` и `SetGravity(factor)`; для снарядов — `SetProjectileGravity` |
| `SetExtrapolate(false)` не останавливает `SetVelocity` | Скорость сохраняется, но позиция не обновляется автоматически | Нужно `SetPosition` вручную или `SetVelocity(0,0,0)` |
| `SetCollideStop` не сталкивает с юнитами | Это только `groundStop` для `trackGround`; коллизий с объектами нет | Проверяйте коллизии в Lua (`GetUnitsInCylinder`, `TraceRay*`) |
| `trackGround` держит на дне, а не на воде | Используется `GetHeightReal`, а не вода/`waterline` | Для плавающих вручную учитывайте `-waterline`/`0` |
| `SetNoBlocking` не отключает попадания снарядов | Не меняет `collidableStateBits`, только `GroundBlockingObjectMap` | Используйте `SetUnitBlocking` для битов коллизий |
| `SetNoBlocking` после `Disable` не работает/ошибка | Метод требует активного `CScriptMoveType` | Вызывайте до `Disable`; деструктор сам делает `UnBlock()` |
| `SetRotationVelocity` не создаёт инерцию вращения | `rot += rotVel` каждый кадр, без drag/гравитации/коллизий | Учитывайте при анимации; для физики вращения нужна Lua-логика |
| Повторный `Enable` не сбрасывает состояние | Повторный вызов — no-op; `Disable` возвращает исходный MoveType и останавливает юнит | Сначала `Disable`, затем при необходимости `Enable` снова |
| `MoveCtrlNotify` не вызывается | Не включены оба флага (`SetCollideStop` + `SetTrackGround`) или `trackLimits` | Включите нужную пару; проверьте `data` (1 или 2) |
| `SetPhysics` с NaN/бесконечностью падает | `ASSERT_SYNCED` проверяет значения | Передавайте конечные числа; вызывайте из synced-кода |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Включение/выключение:** `EnableScriptMoveType()` сохраняет `prevMoveType`, вызывает `prevMoveType->Disconnect()`, создаёт `CScriptMoveType` в `smtMemBuffer`; `DisableScriptMoveType()` удаляет `CScriptMoveType`, восстанавливает `prevMoveType` и `Connect()`, сбрасывает цель на `oldPos` и вызывает `StopMoving()`.

    **`ParseUnit`:** проверяет `CanControlUnit`; `ParseScriptMoveType` возвращает `CScriptMoveType*` или `nullptr`.

    **Алгоритм `CScriptMoveType::Update()`:**

    1. Если `useRotVel`: `rot += rotVel; owner->SetDirVectorsEuler(rot)`.
    2. Если `extrapolate`:
       ```cpp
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
       ```cpp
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
    7. `if (!noBlocking) owner->Block(); CheckNotify(); return true`.

    **`CheckNotify()`:** если `scriptNotify != HitNothing`, вызывает `eventHandler.MoveCtrlNotify(owner, scriptNotify)`. Если Lua-обработчик вернул `true`, `MoveCtrl` **автоматически отключается** (`owner->DisableScriptMoveType()`, удаляя `CScriptMoveType`); иначе `scriptNotify = HitNothing`. Имена состояний: `HitGround = 1`, `HitLimit = 2`. Callin `SyncedCallins:MoveCtrlNotify(unitID, unitDefID, unitTeam, data) -> boolean` — синхронизированный; `data` — целое `1`/`2`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L33-L778) — `PushMoveCtrl`, `ParseScriptMoveType`, все методы, `Set*MoveTypeData`.
    - [ScriptMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L31-L90), [ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L57-L193) — поля и `Update`.
    - [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L670-L701) — `EnableScriptMoveType`/`DisableScriptMoveType`.
    - [MoveTypeFactory.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L23-L60) — буферы MoveType.
    - [LuaHandleSynced.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1379-L1414) — `MoveCtrlNotify`.
    - [SolidObject.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L155-L164) — `Move` смещает `pos`, `midPos`, `aimPos`.

    Статус: API, дефолты и алгоритм — `VERIFIED_SOURCE`; примеры — `PARTIAL` (не запускались в движке в рамках документации).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L110-L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L110-L120)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L140-L154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L140-L154)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L191-L222`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L191-L222)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L229-L274`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L229-L274)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L279-L293`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L279-L293)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L298-L470`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L298-L470)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L33-L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L33-L92)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L475-L489`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L475-L489)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L492-L506`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L492-L506)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L509-L523`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L509-L523)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L526-L540`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L526-L540)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L543-L557`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L543-L557)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L560-L574`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L560-L574)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L577-L591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L577-L591)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L594-L614`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L594-L614)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L619-L635`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L619-L635)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L638-L639`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L638-L639)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L642-L656`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L642-L656)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L659-L673`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L659-L673)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L748`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L748)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L778`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L778)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L833-L974`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L833-L974)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L97-L107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L97-L107)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L145-L148`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L145-L148)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L196-L230`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L196-L230)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L71-L80`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L71-L80)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L83-L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L83-L95)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L163)
    - [`rts/Sim/MoveTypes/ScriptMoveType.h#L31-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L31-L35)
    - [`rts/Sim/MoveTypes/ScriptMoveType.h#L53-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L53-L90)
    - [`rts/Sim/Units/Unit.cpp#L670-L679`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L670-L679)
    - [`rts/Sim/Units/Unit.cpp#L681-L701`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L681-L701)

## Связанные материалы

- [index.md](index.md) — выбор MoveType.
- [movetypes.md](movetypes.md) — жизненный цикл MoveType и переключение.
- [ground.md](ground.md) — `SetGroundMoveTypeData` и `CGroundMoveType`.
- [air.md](air.md), [hover.md](hover.md) — `SetAirMoveTypeData`, `SetGunshipMoveTypeData`.
- [physics/falling-and-gravity.md](../physics/falling-and-gravity.md) — гравитация в `MoveCtrl`.
- [physics/limitations.md](../physics/limitations.md) — что нельзя сделать без C++.

## Следующий шаг

[Групповые приказы и формации →](groups-formations.md)
