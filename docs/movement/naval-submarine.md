# Корабли и подводные лодки

Страница описывает водное движение в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): корабли (`Ship`), подводные лодки (`subMarine`), глубину, `waterline`, проходимость и столкновения. Сначала — практическая настройка `MoveDef` и проверка, затем — правила воды и внутреннее устройство.

## Что это такое

Корабли и подводные лодки — обычные `IsGroundUnit()` с `MoveDef.speedModClass == Ship` (`3`). Отдельного «водного» `MoveType` нет: водная специфика сосредоточена в `MoveDef` и функциях `CMoveMath`/`CGroundMoveType`. `VERIFIED_SOURCE`.

Вода в движке — плоскость на `y = 0`; высота дна задаётся heightmap (`CGround::GetHeightReal`), текущая глубина = `-height`.

## Зачем это нужно

- **Корабль** должен ходить только по воде достаточной глубины (`minWaterDepth`) и не выезжать на сушу.
- **Подлодка** (`subMarine = true`) погружается на глубину, заданную `waterline` (по умолчанию `xsize * 8`), и может проходить под надводными препятствиями.
- **Амфибии** (`followGround = true`, `maxWaterDepth > 0`) переходят реки по дну.
- **Ховеры** скользят над водой (`noHoverWaterMove` только при `water.damage >= 1e4`).

## Практическая реализация

### Шаг 1. Создайте `MoveDef` корабля и подлодки

```lua
return {
    {
        name          = "ship_small",
        speedModClass = 3,        -- Ship
        footprintX    = 3,
        footprintZ    = 6,
        minWaterDepth = 2.0,      -- требуется глубина не меньше 2 эльмов
        waterline     = 4,
        crushStrength = 15,
        avoidMobilesOnPath = true,
    },
    {
        name          = "sub_small",
        speedModClass = 3,
        footprintX    = 3,
        footprintZ    = 4,
        minWaterDepth = 5.0,
        subMarine     = true,     -- isSubmarine = true
        waterline     = 32,       -- глубина погружения; по умолчанию xsize*SQUARE_SIZE
    },
}
```

Статус примера — `PARTIAL` (иллюстрация синтаксиса, не запускался). Готовые примеры:

- `examples/projects/10-naval-unit/gamedata/movedefs.lua` (`ship_small` с `minWaterDepth = 0`, `sub_small` с `minWaterDepth = 8`, `waterline = 14`, `submarine = true`);
- `examples/projects/10-naval-unit/units/patrol_boat.lua` (`movementclass = "ship_small"`);
- `examples/projects/10-naval-unit/units/minisub.lua` (`movementclass = "sub_small"`; комментарий подчёркивает, что `canSubmerge` — флаг авиации, а не подлодок).

### Шаг 2. Подключите к `UnitDef`

```lua
return {
    patrol_boat = {
        canmove = true,
        speed = 60, rspeed = 18,
        maxacc = 0.06, maxdec = 0.05,
        turnrate = 500,
        turninplace = false,
        movementclass = "ship_small",
        footprintx = 2, footprintz = 2,
        -- ...
    },
    minisub = {
        canmove = true,
        speed = 45, rspeed = 15,
        maxacc = 0.05, maxdec = 0.04,
        turnrate = 450,
        turninplace = false,
        movementclass = "sub_small",
        -- ...
        -- canSubmerge НЕ используется для подлодки: это флаг авиации
    },
}
```

### Шаг 3. Проверьте в игре

1. Запустите карту с водой. Если воды нет, создайте тестовую карту или проверьте `Spring.GetGroundHeight` в точке (глубина = `-height`; нужно `-height >= minWaterDepth`).
2. Создайте корабль (`/give patrol_boat`) и отдайте приказ по воде и на берег: по воде он должен двигаться, на мелководье/сушу — не проходить (`ShipSpeedMod` вернёт `0`).
3. Проверьте подлодку (`/give minisub`): она должна находиться ниже поверхности (`pos.y` около `-waterline` относительно воды) и проходить под надводными объектами, если включены height checks.
4. `Spring.GetUnitMoveTypeData(unitID).name` должно быть `"ground"`; `Spring.GetUnitMoveTypeData(unitID).maxSpeed` — скорость в эльмах/с.

### Доступные настройки Lua

`Spring.MoveCtrl.SetGroundMoveTypeData(unitID, ...)` позволяет менять `maxSpeed`, `accRate`/`decRate`, `turnRate`/`turnAccel`, `waterline` (общий ключ `AMoveType`) и `maxReverseSpeed` для конкретного корабля/подлодки.

## `MoveDef` для `Ship`

В `MoveDef::MoveDef(const LuaTable&)`:

- Для `Ship`:
  - `depth = minWaterDepth` (default `-1e6`); `maxSlope` не используется (комментарий `"n/a"`).
  - `isSubmarine = moveDefTable.GetBool("subMarine", false)`.
  - `followGround = false` (только Tank/KBot получают `true`).
- `FloatOnWater()` возвращает `true` для `Hover` и `Ship`.
- `waterline`:
  - для `Ship` default `1` (если не `isSubmarine`);
  - для `isSubmarine` default `xsize * SQUARE_SIZE` (положительное, используется как `-waterline` — глубина погружения);
  - значение задаётся `moveDefTable.GetInt("waterline", defaultWaterline)` и берётся по модулю (`abs`), т.е. отрицательное станет положительным;
  - для не-`FloatOnWater` `waterline = INT_MAX` (приводится к float) — фактически «не используется».
  - `overrideUnitWaterline` (default `true`) определяет, чей `waterline` применять: `MoveDef` или `UnitDef`.
- `height` default = `xsize * SQUARE_SIZE` (половина для не-KBot; для Ship половина) — используется в проверках столкновений/воды.
- `hasUnderwaterCollision = isSubmarine || (followGround && depth > height) || (waterline > 0 && maxWaterDepth > waterline)`; `IsComplexSubmersible() = hasUnderwaterCollision && overrideUnitWaterline`.
- `terrainClass` вычисляется из `followGround`/`maxWaterDepth`/`minWaterDepth`; в самом движке `terrainClass` почти не используется (комментарий в коде: «remove terrainClass, not used anywhere»).
- `UnitDef.minWaterDepth`/`maxWaterDepth` читаются (`UnitDef.cpp`), но в C++-логике движения не используются — только экспонируются в `UnitDefs` Lua. Фактическую глубину задаёт `MoveDef` (`PARTIAL` — проверено grep по `rts/Sim`). `UnitDef.waterline` используется, если `overrideUnitWaterline == false`.

## Вода как плоскость и глубина

- Вода — плоскость `y = 0`; высота дна задаётся heightmap (`CGround::GetHeightReal`), текущая глубина = `-height`.
- `ShipSpeedMod` (`MoveDef::Ship`):
  - обычный вариант: `0`, если `-height < depth`, иначе `1` (уклон вообще не учитывается);
  - направленный (`allowDirectionalPathing`): `0`, если `height >= 0` или (`dirSlopeMod >= 0` и `-height < depth`), иначе `1`.
  - Т.е. `minWaterDepth` — минимальная требуемая глубина: `0` позволяет выходить на берег (`height >= 0` при `-height = 0 >= depth = 0`), положительное значение запрещает мелководье.
- `GroundSpeedMod` (Tank/KBot): при `-height > depth` (обычно `maxWaterDepth`) — `0`; при движении по воде скорость умножается на `waterDamageCost` (`water.damage >= 1e3 ? 0 : 1/(1+damage*0.1)`) и `GetDepthMod(height)`.
- `Hover`: на воде (`height < 0`) скорость `1`, если `!noHoverWaterMove` (`noHoverWaterMove = water.damage >= 1e4`), иначе `0`; на суше — обычный `slopeMod`.

## Позиционирование по высоте (`waterline`)

`CGroundMoveType::GetGroundHeight`:

??? note "Внутреннее устройство движка (C++)"

    ```cpp
    gh = CGround::GetHeightReal(x, z)
    if (owner->FloatOnWater()) {
        wh = (md->overrideUnitWaterline ? -md->waterline : -unitDef->waterline) * (gh <= 0)
        return max(gh, wh);   // на воде не ниже -waterline, на суше — фактическая земля
    }
    return gh;
    ```

- `AdjustPosToWaterLine()` (вызывается в `UpdateOwnerPos`/`Update`/`UpdateSkid`):
  - при `modInfo.allowGroundUnitGravity = false` (по умолчанию) — `pos.y` жёстко ставится в `GetGroundHeight(pos)`;
  - при `true` — для плавающих `max(ground, -waterline)`, иначе `max(ground, pos.y)` (не опускает ниже земли, но позволяет инерцию вверх).
- `CUnit::FloatOnWater()` для юнитов с `moveDef` возвращает `moveDef->FloatOnWater()` (Hover/Ship), иначе `unitDef->floatOnWater`.
- Таким образом, корабль «стоит» на воде (`pos.y = max(дно, -waterline)`), а подводная лодка с `waterline = xsize*8` уходит на глубину `-waterline` под поверхность (если `waterline > 0`).

## Проходимость, столкновения и «подводные» правила

- `CMoveMath::IsNonBlocking(collidee, collider)`:
  - `collidee->IsBlocking() == false` или вне `CSTATE_BIT_SOLIDOBJECTS` → не блокирует.
  - Когда height checks выключены (`!IsHeightChecksEnabled()`, например Standalone PE или для `overrideUnitWaterline=false`):
    - если collider — подводная лодка (`moveDef->isSubmarine`), то препятствие не блокирует, если оно не под водой и не submarine;
    - если collider — не submarine: амфибии (`followGround`) считают препятствием всё; остальные — только подводные препятствия/подлодки.
  - Когда height checks включены: если оба `IsInWater()` и `collider.pos.y + colliderHeight < collidee.pos.y`, либо наоборот — объекты разнесены по высоте и не блокируют друг друга (позволяет подлодке пройти под надводным DT, кораблю — над подводным зданием).
  - Иначе препятствие блокирует; точная 3D-высота не моделируется, возможны клиппинги (`PARTIAL`, комментарий в коде).
- `UnitDef.canSubmerge` (только для `canFly`) относится к авиации, а не к кораблям/подлодкам; подводная лодка — это `MoveDef` с `subMarine = true` + `waterline`.
- В `CGroundMoveType::HandleObjectCollisions` корабли/подлодки пользуются теми же 2D-столкновениями/толканием/crush, что и танки; `CanApplyImpulse` для них разрешён (комментарий: «ships must be able to receive impulse too (for collision handling)»).
- `CrushResistant`/`CrushStrength` работают одинаково для всех MoveDef-классов.
- `allowHoverUnitStrafing` касается только `Hover`, не `Ship`.

## Подлодки (`subMarine`)

- `MoveDef.subMarine` читается только для `SpeedModClass == Ship`; для остальных классов поле не разбирается (остаётся `false`).
- `isSubmarine` влияет на `waterline` по умолчанию (`xsize*SQUARE_SIZE`), `hasUnderwaterCollision`, `IsNonBlocking` (подлодка может проходить под надводными препятствиями).
- Оружие-торпеды и их поведение (`TorpedoLauncher`, `CTorpedoProjectile`) описаны в [physics/projectile-ballistics.md](../physics/projectile-ballistics.md); `waterweapon`, `submissile` — теги `WeaponDef`.

## Пример кода

```lua
local moveDef = {
    name = "ship",
    speedModClass = 3,            -- Ship
    footprintX = 3,
    footprintZ = 6,
    minWaterDepth = 2.0,          -- требуется глубина не меньше 2 эльмов
    waterline = 4,
    crushStrength = 15,
    avoidMobilesOnPath = true,
}

local subMoveDef = {
    name = "sub",
    speedModClass = 3,
    footprintX = 3,
    footprintZ = 4,
    minWaterDepth = 5.0,
    subMarine = true,             -- isSubmarine = true
    waterline = 32,               -- глубина погружения (по умолчанию xsize*SQUARE_SIZE)
}
```

## Описание параметров

| Параметр | Где | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|---|
| `speedModClass` | `MoveDef` | int | авто по имени | `3` для Ship | `speedModClass = 3` |
| `minWaterDepth` | `MoveDef` | float | `-1e6` | Минимальная глубина (`-height >= depth`) для Ship | `minWaterDepth = 2.0` |
| `maxWaterDepth` | `MoveDef` | float | `+1e6` | Допустимая глубина для Tank/KBot/Hover | `maxWaterDepth = 12` |
| `subMarine` | `MoveDef` | bool | `false` | Подлодка (только для Ship) | `subMarine = true` |
| `waterline` | `MoveDef` | int | Ship `1`; sub `xsize*8` | Глубина погружения/уровень плавания; берётся `abs` | `waterline = 32` |
| `overrideUnitWaterline` | `MoveDef` | bool | `true` | `true` — использовать `MoveDef.waterline`, иначе `UnitDef.waterline` | `overrideUnitWaterline = true` |
| `height` | `MoveDef` | int | `xsize*8` (или половина) | Высота корпуса для проверок воды/столкновений | `height = 20` |
| `footprintX` / `footprintZ` | `MoveDef` | int | `1` | Футпринт в клетках heightmap (округляется до нечётного) | `footprintX = 3` |
| `canSubmerge` | `UnitDef` | bool | `false` | Только авиация (`canFly`), не подлодки | `canSubmerge = true` |
| `waterline` | `UnitDef` | number | `0` | Используется, если `overrideUnitWaterline = false` | `waterline = 4` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Корабль не появляется/не движется на воде | `minWaterDepth` больше доступной глубины (`-height`), либо `speedModClass` не `Ship` | Проверьте `Spring.GetGroundHeight(x,z)` (глубина = `-height`); уменьшите `minWaterDepth` или создайте более глубокую карту |
| Корабль выходит на сушу | `minWaterDepth <= 0` или `speedModClass != 3` (например, Tank) | Для Ship при `minWaterDepth = 0` клетки с `height >= 0` всё ещё блокируются только в направленном режиме; проверьте класс и глубину |
| Подлодка не погружается | `subMarine` задан не для Ship или `waterline` перекрыт `UnitDef.waterline` | Проверьте `speedModClass = 3`, `subMarine = true`, `overrideUnitWaterline` |
| `canSubmerge` не помогает подлодке | `canSubmerge` — флаг авиации (`canfly && canSubmerge`) | Для подлодок используйте `MoveDef.subMarine` + `waterline` |
| Подлодка застревает под надводным зданием | Height checks выключены или `pos.y + height` недостаточно ниже препятствия | Проверьте `overrideUnitWaterline`/`waterline` и `IsNonBlocking` |
| `UnitDef.minWaterDepth`/`maxWaterDepth` не действуют | C++-движение использует `MoveDef`, а не `UnitDef` | Задайте глубину в `MoveDef`; поля `UnitDef` доступны только Lua-скриптам |
| Локальный водоём/уровень воды не работает | Вода — плоскость `y=0` | См. [maps/custom-terrain.md](../maps/custom-terrain.md) |

## Ограничения

- Гидродинамики/буйancy нет: высота определяется `waterline` и дном; течение, локальные уровни воды, приливы и волны не влияют на движение (`UNSUPPORTED`). Вода — плоскость `y = 0`.
- Нет отдельного 3D-теста столкновений для подлодок: `IsNonBlocking` использует эвристику по `pos.y + height`; при сложной геометрии возможны клиппинги (`PARTIAL`).
- `terrainClass` в `MoveDef` вычисляется, но не используется движком (`VERIFIED_SOURCE` по комментарию в `MoveDefHandler.cpp`).
- `UnitDef.minWaterDepth`/`maxWaterDepth` не участвуют в C++-проверках движения — используйте `MoveDef` (`PARTIAL` — проверено grep; возможно, используется внешними скриптами/ИИ через `UnitDefs`).
- Подводные/надводные снаряды не имеют отдельной «водной» физики плавания: торпеды движутся по своим правилам, остальные снаряды просто получают гравитацию и коллизию воды (`y = 0`), см. [physics/projectile-ballistics.md](../physics/projectile-ballistics.md).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Файлы:** `rts/Sim/MoveTypes/MoveDefHandler.*`, `MoveMath/ShipMoveMath.cpp`, `MoveMath/GroundMoveMath.cpp`, `MoveMath/HoverMoveMath.cpp`, `MoveMath/MoveMath.cpp`, `GroundMoveType.cpp`, `rts/Sim/Units/UnitDef.cpp`, `Unit.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`.

    **`MoveDef`:** `ParseSpeedModClass` (default: `boat`/`ship`→Ship, `hover`→Hover, `tank`→Tank, иначе KBot); `depth = minWaterDepth` для Ship, `maxWaterDepth` для Tank/KBot/Hover; `isSubmarine = GetBool("subMarine", false)` только для Ship; `waterline` (`abs(GetInt("waterline", defaultWaterline))`, Ship default 1, sub default `xsize*SQUARE_SIZE`, иначе `INT_MAX`); `overrideUnitWaterline = GetBool("overrideUnitWaterline", true)`; `defaultHeight = xsize*SQUARE_SIZE` (>>1 для не-KBot); `hasUnderwaterCollision = isSubmarine || (followGround && depth > height) || (waterline > 0 && maxWaterDepth > waterline)`; `terrainClass` из `followGround`/`maxWaterDepth`/`minWaterDepth` (не используется); `followGround = (speedModClass == Tank || KBot)`; `FloatOnWater() = (Hover || Ship)`.

    **`ShipSpeedMod` (`ShipMoveMath.cpp#L11-L29`):** non-directional: `if (-height < depth) return 0; return 1;`; directional: `if (height >= 0 || (dirSlopeMod >= 0 && -height < depth)) return 0; return 1;`.

    **`GroundSpeedMod` (`GroundMoveMath.cpp#L12-L53`):** `if (slope > maxSlope || -height > maxWaterDepth) return 0; return 1/(1+slope*slopeMod) * (height<0 ? waterDamageCost : 1) * GetDepthMod(height) * terrainSpeed;` directional uses `max(0, slope*dirSlopeMod)`.

    **`HoverSpeedMod` (`HoverMoveMath.cpp#L12-L38`):** water (`height < 0`): `!noHoverWaterMove ? 1 : 0`; land: `slope > maxSlope ? 0 : 1/(1+slope*slopeMod)`.

    **`GetGroundHeight`/`AdjustPosToWaterLine` (`GroundMoveType.cpp#L3265-L3303`):** см. выше; `FloatOnWater` берёт `moveDef->FloatOnWater()` для юнитов с `moveDef`, иначе `unitDef->floatOnWater`.

    **`IsNonBlocking` (`MoveMath.cpp#L220-L293`):** проверяет `IsBlocking`, `CSTATE_BIT_SOLIDOBJECTS`, `IsHeightChecksEnabled()` и `overrideUnitWaterline`, `pos.y + height` для разделения по высоте; `isSubmarine`/`followGround`/`IsUnderWater`; комментарий о возможных клиппингах.

    **`CanApplyImpulse` (`GroundMoveType.cpp#L1461-L1474`):** для кораблей/подлодок разрешён (комментарий про collision handling); `allowHoverUnitStrafing` (`#L415-L426`) применяется только к Hover.

    **Lua:** `SetGroundMoveTypeData` (`LuaSyncedMoveCtrl.cpp#L911-L974`), `maxReverseSpeed` (`GroundMoveType.cpp#L3693-L3707`).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Sim/MoveTypes/MoveDefHandler.*`, `rts/Sim/MoveTypes/MoveMath/{MoveMath,GroundMoveMath,HoverMoveMath,ShipMoveMath}.cpp`, `GroundMoveType.cpp`, `Unit.cpp`, `UnitDef.cpp`, `rts/Sim/Path/HAPFS/PathManager.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`. Ссылки на строки — в C++-блоке выше.

    Статус: правила воды и ограничения — `VERIFIED_SOURCE`; примеры — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L911-L974`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L911-L974)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1461-L1474`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1461-L1474)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L3265-L3283`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3265-L3283)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L3285-L3303`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3285-L3303)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L3682-L3707`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3682-L3707)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L415-L426`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L415-L426)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L158-L163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L158-L163)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L208-L349`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L208-L349)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L219-L247`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L219-L247)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L245`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L245)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L286-L306`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L286-L306)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L324-L327`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L324-L327)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L329-L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L329-L343)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L329-L346`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L329-L346)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L345`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L345)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L346`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L346)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L744-L771`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L744-L771)
    - [`rts/Sim/MoveTypes/MoveDefHandler.h#L108-L110`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L108-L110)
    - [`rts/Sim/MoveTypes/MoveDefHandler.h#L115-L122`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L115-L122)
    - [`rts/Sim/MoveTypes/MoveDefHandler.h#L95-L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L95-L96)
    - [`rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L28)
    - [`rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L52)
    - [`rts/Sim/MoveTypes/MoveMath/HoverMoveMath.cpp#L12-L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/HoverMoveMath.cpp#L12-L38)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L209-L218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L209-L218)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L220-L293`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L220-L293)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L254-L267`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L254-L267)
    - [`rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp#L11-L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp#L11-L29)
    - [`rts/Sim/Units/Unit.cpp#L1788-L1795`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1788-L1795)
    - [`rts/Sim/Units/UnitDef.cpp#L518-L519`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L519)
    - [`rts/Sim/Units/UnitDef.h#L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L74)

## Связанные материалы

- [index.md](index.md) — выбор MoveType и `MoveDef`.
- [ground.md](ground.md) — наземное движение и общие правила `CGroundMoveType`.
- [hover.md](hover.md) — ховеры и ганшипы.
- [physics/projectile-ballistics.md](../physics/projectile-ballistics.md) — торпеды и подводные снаряды.
- [maps/heightmap-terrain.md](../maps/heightmap-terrain.md) — вода как плоскость и высоты.
- [maps/custom-terrain.md](../maps/custom-terrain.md) — локальные водоёмы и нестандартный рельеф.

## Следующий шаг

[Групповые приказы и формации →](groups-formations.md)
