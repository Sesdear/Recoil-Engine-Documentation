# Нестандартный рельеф: траншеи, тоннели, мосты, многоуровневые пространства

Честный разбор возможностей Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Все нативные ограничения подтверждены исходниками; Lua-абстракции помечены отдельно и не являются нативной поддержкой.

## Что нативно

### 1. Однозначный heightmap (2.5D)

- Поверхность земли — одна функция высоты `h(x,z)` на клетку 8×8 эльмов; вершины `(mapx+1)*(mapy+1)`, интерполяция по двум треугольникам клетки ([Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L18-L71), [SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L43-L70)). Статус `VERIFIED_SOURCE`.
- **Надгребневые пространства (пещеры, тоннели, мосты как часть геометрии карты) невозможны**: нет voxel/overhang-слоя, второй поверхности или отдельных collision-мешей террейна. `LineGroundCol` и `GetHeightReal` возвращают одну высоту для каждой `(x,z)` ([Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L10-L65)). `UNSUPPORTED`.
- **Траншеи и ямы** нативно возможны: это обычная деформация heightmap (кратеры или `Spring.AdjustHeightMap`/`SetHeightMapFunc`/Builder terraform) с ограничениями по жёсткости/уклону и без превышения физики ([terrain-deformation.md](terrain-deformation.md)). `VERIFIED_SOURCE`.
- **Отвесные стены** невозможны как настоящая вертикаль (сетка 8 эльмов, одна высота на вершину); можно сделать крутой уклон, но юниты с `maxSlope`/`slopeMod` могут стать не проходимы, а снаряды/трассы считают террейн по треугольникам.

### 2. Вода как плоскость

- Вода — одна горизонтальная плоскость на `y=0`; `water.damage`, `waterline`, `voidWater` и параметры рендера не создают локальных водоёмов с разным уровнем ([Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38)). `UNSUPPORTED` для рек/озёр с разными уровнями.
- Затопленные низины (высота < 0) работают нативно: юниты плавают/ходят по дну/под водой в зависимости от `waterline`, `minWaterDepth/maxWaterDepth`, `canSubmerge`, `subMarine` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L241-L246), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L329-L346)). `VERIFIED_SOURCE`.

### 3. Объекты над/под поверхностью

- Единичные юниты и фичи могут находиться на произвольной высоте: авиация (`canFly`), подлодки (`isSubmarine`, `canSubmerge`), `MoveCtrl.SetPosition/SetPhysics` (только Lua synced), `Spring.SetFeaturePosition`, `Spring.SetUnitPosition` (3D) ([AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L126), [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L299-L326), [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4184-L4223)). Это не «многоуровневый террейн», а отдельные объекты в 3D-пространстве.
- `collisionVolume` юнитов/фич — полноценные 3D-объёмы (сфера/эллипсоид/цилиндр/бокс), а `CollisionHandler::DetectHit` проверяет луч/отрезок в 3D ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L39-L115)). Поэтому снаряды могут летать под/над объектами, а `collisionVolume` позволяет «мост»-объекту перекрывать пространство. `VERIFIED_SOURCE`.

### 4. Наземное движение и pathfinding — 2D-сетка

- Наземные MoveDef (Tank/KBot/Hover/Ship) используют 2D-сетку клеток heightmap и `GroundBlockingObjectMap`; pathfinding QTPFS/HAPFS оперирует квадами/клетками XZ с высотой/типами как стоимостью проходимости, но не строит многоуровневый граф ([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L81-L153), [QTPFS/NodeLayer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/NodeLayer.cpp#L113-L241)). `VERIFIED_SOURCE`.
- Мосты/эстакады как проходимый наземный путь **нативно не поддержаны**: наземный юнит не может находиться «на высоте моста» без своей поверхности/поддержки; `GroundMoveType` прижимается к ground height или waterline. Исключение — юнит может стоять на здании/фиче? Нет: `StaticMoveType`/`GroundMoveType` ставят юнит на землю; фабрики/здания имеют `yardmap` и блокируют клетки, но не создают наземную поверхность на высоте ([StaticMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StaticMoveType.cpp#L32-L48), [MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L52-L76)). `UNSUPPORTED` как нативная механика; `PARTIAL`, если имитировать юнитами с `canFly`/`MoveCtrl`.

### 5. Подземные объекты

- `PSTATE_BIT_UNDERGROUND` вычисляется (`midPos.y + radius < groundHeight`), но это состояние для физики/запросов, а не отдельный слой рельефа ([SolidObject.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L108-L140)). Нативное «копание под землю»/туннели отсутствует. `UNSUPPORTED`.
- `MoveCtrl` с `SetNoBlocking`/`SetPosition` позволяет провести юнит сквозь/под рельеф (коллизии с terrain не проверяются в `ScriptMoveType`, кроме `trackGround`/`trackLimits`), но это скриптовая симуляция, а не поддержка тоннелей движком ([ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L193), [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L619-L635)). `PARTIAL` (Lua-only).

## Что можно сделать в Lua/геймплее (не нативно)

| Задача | Реалистичный обход | Ограничения |
|---|---|---|
| Траншеи, окопы, кратеры | `Spring.AdjustHeightMap`/`SetHeightMapFunc`, `craterMult` у оружия, Builder terraform | Только одна поверхность; нельзя сделать нависание; деформация пересчитывает LOS/pathfinding; на `notDeformable` карте полностью запрещено ([MapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L32)). |
| «Мост» через реку | Спавн юнита/фичи с `canFly`/`MoveCtrl`, либо узкий перешеек/насыпь из heightmap, либо телепорт/скриптовое перемещение | Наземный pathfinder не увидит мост как проходимый; `GroundMoveType` упадёт/прижмётся к земле; юнит-«мост» должен быть статичным и блокировать/пропускать снаряды своей `collisionVolume`; снаряды будут сталкиваться с его объёмом ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L39-L115)). |
| Тоннель/пещера | Телепорт/`MoveCtrl` между «входами», отдельная логическая карта комнат в Lua; визуально — фичи/юниты/`gl.*` | Нет нативного ground collision внутри пещеры; `LineGroundCol`/снаряды упираются в heightmap; ИИ/поиск пути наземных юнитов не понимают тоннель; `Spring.GetGroundHeight` остаётся высотой поверхности. |
| Многоуровневое здание/платформы | Юниты на верхнем уровне с `canFly` + `MoveCtrl`, либо «лифт» через `Spring.SetUnitPosition`/`MoveCtrl.SetPosition`; логика столкновений в Lua | `GroundMoveType` и pathfinding игнорируют этажи; физика падения (`myGravity`) тянет вниз; `collisionVolume` 3D работает для снарядов/трасс, но не для движения наземных юнитов ([collision/index.md](../collision/index.md)). |
| Реки/водоёмы на разной высоте | Разный цвет/эффекты через `SetWaterParams` не меняет уровень; можно визуально имитировать фичами/`gl` и наносить урон в Lua | Вода одна плоскость `y=0`, `GetWaterLevel` всегда 0 ([Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38)). |
| Подземные юниты ( subterranean ) | Только Lua-симуляция: скрыть/сделать некликабельным (`SetUnitBlocking`, `SetUnitNoSelect`), `MoveCtrl` под землю, свои проверки столкновений | Нативная физика/трейсы/снаряды не имеют подземного слоя; LOS/высота земли не учитывают «подземность» кроме бита `PSTATE_BIT_UNDERGROUND`. |

## Что требует изменений в C++

Следующие возможности без патча движка недостижимы:

- **Настоящие многоуровневые поверхности/тоннели/мосты** для наземного движения и pathfinding — нужна замена heightmap-модели на multi-layer/voxel/BSP и соответствующий path graph; текущие `CReadMap`, `CGround`, `CMoveMath`, QTPFS/HAPFS ориентированы на одну heightmap-сетку ([ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L246-L280), [Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L10-L65)).
- **Динамический уровень воды/локальные водоёмы** — `GetWaterPlaneLevel()` `consteval` возвращает 0; рендереры и геймплей завязаны на плоскость `y=0` ([Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38)).
- **Отдельный collision-меш террейна (overhangs)** — `CGround::LineGroundCol` и `GetHeightReal` работают только с heightmap-треугольниками; для пещер нужен дополнительный raytrace/коллизия (сейчас частично роль 3D-препятствий играют `collisionVolume` юнитов/фич и `CollisionHandler`).
- **Нативная поддержка «мостов» для ground-move/pathfinding** — нужна логика «поверхность над клеткой» в `CMoveMath`/`GroundMoveType`/QTPFS.

## Итог

| Возможность | Нативно | Lua-имитация | C++ |
|---|---|---|---|
| Траншеи/ямы/насыпи | да (heightmap deformation, ограничения slope/depth) | — | — |
| Крутые скалы/плато | да (heightmap, grid 8 эльмов) | — | — |
| Вода/морской бой | да (плоскость y=0) | — | — |
| Мосты для наземных юнитов | нет | частично (canFly/MoveCtrl/фичи) | да |
| Тоннели/пещеры | нет | частично (телепорт/логика) | да |
| Многоуровневые платформы/этажи | нет для ground-move | частично (canFly/MoveCtrl) | да |
| Локальные водоёмы с разным уровнем | нет | визуально/урон в Lua | да |
| Подземные юниты | только бит `UNDERGROUND` | частично | да |
