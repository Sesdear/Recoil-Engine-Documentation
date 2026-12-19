# Корабли и подводные лодки

Источники: `rts/Sim/MoveTypes/MoveDefHandler.*`, `MoveMath/*`, `GroundMoveType.cpp`, `rts/Sim/Units/UnitDef.cpp`, `Unit.cpp`, `rts/Sim/Path/HAPFS/PathManager.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

Корабли и подводные лодки — обычные `IsGroundUnit()` с `MoveDef.speedModClass == Ship` (`3`) ([MoveDefHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L115-L122), [UnitDef.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L74)). Отдельного «водного» MoveType нет: водная специфика сосредоточена в `MoveDef` и функциях `CMoveMath`/`CGroundMoveType`. `VERIFIED_SOURCE`.

## `MoveDef` для Ship

В `MoveDef::MoveDef(table)` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L208-L349)):

- Для `Ship`:
  - `depth = minWaterDepth` (default `-1e6`); `maxSlope` не используется (комментарий `"n/a"`).
  - `isSubmarine = moveDefTable.GetBool("subMarine", false)`.
  - `followGround = false` (только Tank/KBot получают `true`).
- `FloatOnWater()` возвращает `true` для `Hover` и `Ship` ([MoveDefHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L95-L96)).
- `waterline`:
  - для `Ship` default `1` (если не `isSubmarine`);
  - для `isSubmarine` default `xsize * SQUARE_SIZE` (положительное, используется как `-waterline` — глубина погружения);
  - значение задаётся `moveDefTable.GetInt("waterline", defaultWaterline)` и берётся по модулю (`abs`), т.е. отрицательное станет положительным;
  - для не-`FloatOnWater` `waterline = INT_MAX` (приводится к float) — фактически «не используется».
  - `overrideUnitWaterline` (default `true`) определяет, чей `waterline` применять: `MoveDef` или `UnitDef` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L329-L343)).
- `height` default = `xsize * SQUARE_SIZE` (половина для не-KBot; для Ship половина) — используется в проверках столкновений/воды ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L324-L327), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L345)).
- `hasUnderwaterCollision = isSubmarine || (followGround && depth > height) || (waterline > 0 && maxWaterDepth > waterline)`; `IsComplexSubmersible() = hasUnderwaterCollision && overrideUnitWaterline` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L346), [MoveDefHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L108-L110)).
- `terrainClass` вычисляется из `followGround`/`maxWaterDepth`/`minWaterDepth` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L286-L306)); в самом движке `terrainClass`, по комментарию в коде, почти не используется (комментарий в коде: «remove terrainClass, not used anywhere»).
- `UnitDef.minWaterDepth`/`maxWaterDepth` читаются (`UnitDef.cpp`), но в C++-логике движения не используются — только экспонируются в `UnitDefs` Lua (`LuaUnitDefs.cpp`); фактическую глубину задаёт `MoveDef` (`PARTIAL` — проверено grep по `rts/Sim`). `UnitDef.waterline` используется, если `overrideUnitWaterline == false`.

## Вода как плоскость и глубина

- Вода в движке — плоскость `y = 0`; высота дна задаётся heightmap (`CGround::GetHeightReal`), текущая глубина = `-height` ([GroundMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L28)).
- `ShipSpeedMod` (`MoveDef::Ship`):
  - обычный вариант: `0`, если `-height < depth`, иначе `1` (уклон вообще не учитывается);
  - направленный (`allowDirectionalPathing`): `0`, если `height >= 0` или (`dirSlopeMod >= 0` и `-height < depth`), иначе `1` ([ShipMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp#L11-L29)).
  - Т.е. `minWaterDepth` — минимальная требуемая глубина: `0` позволяет выходить на берег (`height >= 0` при `-height = 0 >= depth=0`), положительное значение запрещает мелководье.
- `GroundSpeedMod` (Tank/KBot): при `-height > depth` (обычно `maxWaterDepth`) — `0`; при движении по воде скорость умножается на `waterDamageCost` (`water.damage >= 1e3 ? 0 : 1/(1+damage*0.1)`) и `GetDepthMod(height)` ([GroundMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L52), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L744-L771)).
- `Hover`: на воде (`height < 0`) скорость `1`, если `!noHoverWaterMove` (`noHoverWaterMove = water.damage >= 1e4`), иначе `0`; на суше — обычный slopeMod ([HoverMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/HoverMoveMath.cpp#L12-L38), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L158-L163)).

## Позиционирование по высоте (waterline)

`CGroundMoveType::GetGroundHeight` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3265-L3283)):

```cpp
gh = CGround::GetHeightReal(x, z)
if (owner->FloatOnWater()) {
    wh = (md->overrideUnitWaterline ? -md->waterline : -unitDef->waterline) * (gh <= 0)
    return max(gh, wh);   // на воде не ниже -waterline, на суше — фактическая земля
}
return gh;
```

- `AdjustPosToWaterLine()` (вызывается в `UpdateOwnerPos`/`Update`/`UpdateSkid`):
  - при `modInfo.allowGroundUnitGravity=false` (по умолчанию) — `pos.y` жёстко ставится в `GetGroundHeight(pos)`;
  - при `true` — для плавающих `max(ground, -waterline)`, иначе `max(ground, pos.y)` (не опускает ниже земли, но позволяет инерцию вверх) ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3285-L3303)).
- `CUnit::FloatOnWater()` для юнитов с `moveDef` возвращает `moveDef->FloatOnWater()` (Hover/Ship), иначе `unitDef->floatOnWater` ([Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1788-L1795)).
- Таким образом, корабль «стоит» на воде (`pos.y = max(дно, -waterline)`), а подводная лодка с `waterline = xsize*8` уходит на глубину `-waterline` под поверхность (если `waterline > 0`).

## Проходимость, столкновения и «подводные» правила

- `CMoveMath::IsNonBlocking(collidee, collider)` ([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L220-L293)):
  - `collidee->IsBlocking() == false` или вне `CSTATE_BIT_SOLIDOBJECTS` → не блокирует.
  - Когда height checks выключены (`!IsHeightChecksEnabled()`, например Standalone PE или для `overrideUnitWaterline=false`):
    - если collider — подводная лодка (`moveDef->isSubmarine`), то препятствие не блокирует, если оно не под водой и не submarine;
    - если collider — не submarine: амфибии (`followGround`) считают препятствием всё; остальные — только подводные препятствия/подлодки.
  - Когда height checks включены: если оба `IsInWater()` и `collider.pos.y + colliderHeight < collidee.pos.y`, либо наоборот — объекты разнесены по высоте и не блокируют друг друга (позволяет подлодке пройти под надводным DT, кораблю — над подводным зданием).
  - Иначе препятствие блокирует; точная 3D-высота не моделируется, возможны клиппинги (`PARTIAL`, комментарий в коде).
- `UnitDef.canSubmerge` (только для `canFly`) относится к авиации, а не к кораблям/подлодкам; подводная лодка — это `MoveDef` с `subMarine=true` + `waterline` ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L519), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L245)).
- В `CGroundMoveType::HandleObjectCollisions` корабли/подлодки пользуются теми же 2D-столкновениями/толканием/crush, что и танки; `CanApplyImpulse` для них разрешён (комментарий: «ships must be able to receive impulse too (for collision handling)») ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1461-L1474)).
- `CrushResistant`/`CrushStrength` работают одинаково для всех MoveDef-классов ([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L209-L218)).
- `allowHoverUnitStrafing` касается только `Hover`, не `Ship` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L415-L426)).

## Подлодки (subMarine)

- `MoveDef.subMarine` читается только для `SpeedModClass == Ship`; для остальных классов поле не разбирается (остаётся `false`) ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L219-L247)).
- `isSubmarine` влияет на `waterline` по умолчанию (`xsize*SQUARE_SIZE`), `hasUnderwaterCollision`, `IsNonBlocking` (подлодка может проходить под надводными препятствиями) ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L329-L346), [MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L254-L267)).
- Оружие-торпеды и их поведение (`TorpedoLauncher`, `CTorpedoProjectile`) описаны в [physics/projectile-ballistics.md](../physics/projectile-ballistics.md); `waterweapon`, `submissile` — теги `WeaponDef`.
- `SetGroundMoveTypeData` позволяет менять `maxSpeed`, `accRate`/`decRate`, `turnRate`/`turnAccel`, `waterline` (общий ключ `AMoveType`) и `maxReverseSpeed` для конкретного корабля/подлодки ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L911-L974), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3682-L3707)).

Пример `MoveDef` (иллюстрация, `PARTIAL` — синтаксис, не запускался):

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
    waterline = 32,               -- глубина погружения по умолчанию xsize*SQUARE_SIZE
}
```

## Ограничения

- Гидродинамики/буйancy нет: высота определяется `waterline` и дном; течение, локальные уровни воды, приливы и волны не влияют на движение (`UNSUPPORTED`). Вода — плоскость `y=0` (см. [maps/heightmap-terrain.md](../maps/heightmap-terrain.md)).
- Нет отдельного 3D-теста столкновений для подлодок: `IsNonBlocking` использует эвристику по `pos.y + height`; при сложной геометрии возможны клиппинги (`PARTIAL`).
- `terrainClass` в `MoveDef` вычисляется, но не используется движком (`VERIFIED_SOURCE` по комментарию в `MoveDefHandler.cpp`).
- `UnitDef.minWaterDepth`/`maxWaterDepth` не участвуют в C++-проверках движения — используйте `MoveDef` (`PARTIAL` — проверено grep; возможно, используется внешними скриптами/ИИ через `UnitDefs`).
- Подводные/надводные снаряды не имеют отдельной «водной» физики плавания: торпеды движутся по своим правилам, остальные снаряды просто получают гравитацию и коллизию воды (`y=0`), см. [physics/projectile-ballistics.md](../physics/projectile-ballistics.md).
