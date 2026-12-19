# Нестандартный рельеф: траншеи, тоннели, мосты, многоуровневые пространства

Страница честно разбирает, что можно и нельзя сделать с рельефом в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): траншеи и кратеры, воду, объекты над/под поверхностью, мосты, тоннели и многоуровневые платформы. Сначала — итоговая таблица и практические обходы, затем — технические причины и что требует C++.

## Что это такое

Рельеф Recoil Engine — **однозначная heightmap-поверхность 2.5D**: одна высота `h(x,z)` на клетку 8×8 эльмов, интерполяция по двум треугольникам. Вода — плоскость `y = 0`. Земное движение и pathfinding работают по 2D-сетке клеток XZ, а 3D-объёмы (`collisionVolume`) есть только у юнитов/фич.

Поэтому:

- **нативно** — траншеи, ямы, кратеры, насыпи, скалы, плато, затопленные низины, морской бой;
- **не нативно** — пещеры, тоннели, проходимые мосты как часть геометрии, многоуровневые этажи для наземных юнитов, локальные водоёмы с разным уровнем;
- **частично в Lua** — имитации через `MoveCtrl`, телепорты, фичи/юниты-«мосты» и логику столкновений.

## Зачем это нужно

Автор карты или мода часто хочет «мост через реку», «тоннель в скале» или «многоэтажную платформу». Важно заранее понимать, какие из этих механик движок поддержит, а какие придётся имитировать в Lua или патчить C++.

## Итоговая таблица возможностей

| Возможность | Нативно | Lua-имитация | C++ |
|---|---|---|---|
| Траншеи/ямы/насыпи | да (деформация heightmap, ограничения slope/depth) | — | — |
| Крутые скалы/плато | да (heightmap, сетка 8 эльмов) | — | — |
| Вода/морской бой | да (плоскость `y = 0`) | — | — |
| Мосты для наземных юнитов | нет | частично (`canFly`/`MoveCtrl`/фичи) | да |
| Тоннели/пещеры | нет | частично (телепорт/логика) | да |
| Многоуровневые платформы/этажи | нет для ground-move | частично (`canFly`/`MoveCtrl`) | да |
| Локальные водоёмы с разным уровнем | нет | визуально/урон в Lua | да |
| Подземные юниты | только бит `UNDERGROUND` | частично | да |

## Что нативно

### 1. Однозначный heightmap (2.5D)

- Поверхность земли — одна функция высоты `h(x,z)` на клетку 8×8 эльмов; вершины `(mapx+1)*(mapy+1)`, интерполяция по двум треугольникам клетки. Статус `VERIFIED_SOURCE`.
- **Надгребневые пространства (пещеры, тоннели, мосты как часть геометрии карты) невозможны**: нет voxel/overhang-слоя, второй поверхности или отдельных collision-мешей террейна. `LineGroundCol` и `GetHeightReal` возвращают одну высоту для каждой `(x,z)`. `UNSUPPORTED`.
- **Траншеи и ямы** нативно возможны: это обычная деформация heightmap (кратеры или `Spring.AdjustHeightMap`/`SetHeightMapFunc`/Builder terraform) с ограничениями по жёсткости/уклону и без превышения физики. `VERIFIED_SOURCE`.
- **Отвесные стены** невозможны как настоящая вертикаль (сетка 8 эльмов, одна высота на вершину); можно сделать крутой уклон, но юниты с `maxSlope`/`slopeMod` могут стать непроходимы, а снаряды/трассы считают террейн по треугольникам.

### 2. Вода как плоскость

- Вода — одна горизонтальная плоскость на `y = 0`; `water.damage`, `waterline`, `voidWater` и параметры рендера не создают локальных водоёмов с разным уровнем. `UNSUPPORTED` для рек/озёр с разными уровнями.
- Затопленные низины (высота < 0) работают нативно: юниты плавают/ходят по дну/под водой в зависимости от `waterline`, `minWaterDepth/maxWaterDepth`, `canSubmerge`, `subMarine`. `VERIFIED_SOURCE`.

### 3. Объекты над/под поверхностью

- Единичные юниты и фичи могут находиться на произвольной высоте: авиация (`canFly`), подлодки (`isSubmarine`, `canSubmerge`), `MoveCtrl.SetPosition/SetPhysics` (только Lua synced), `Spring.SetFeaturePosition`, `Spring.SetUnitPosition` (3D). Это не «многоуровневый террейн», а отдельные объекты в 3D-пространстве.
- `collisionVolume` юнитов/фич — полноценные 3D-объёмы (сфера/эллипсоид/цилиндр/бокс), а `CollisionHandler::DetectHit` проверяет луч/отрезок в 3D. Поэтому снаряды могут летать под/над объектами, а `collisionVolume` позволяет «мост»-объекту перекрывать пространство. `VERIFIED_SOURCE`.

### 4. Наземное движение и pathfinding — 2D-сетка

- Наземные `MoveDef` (Tank/KBot/Hover/Ship) используют 2D-сетку клеток heightmap и `GroundBlockingObjectMap`; pathfinding QTPFS/HAPFS оперирует квадами/клетками XZ с высотой/типами как стоимостью проходимости, но не строит многоуровневый граф. `VERIFIED_SOURCE`.
- Мосты/эстакады как проходимый наземный путь **нативно не поддержаны**: наземный юнит не может находиться «на высоте моста» без своей поверхности/поддержки; `GroundMoveType` прижимается к ground height или waterline. Фабрики/здания имеют `yardmap` и блокируют клетки, но не создают наземную поверхность на высоте. `UNSUPPORTED` как нативная механика; `PARTIAL`, если имитировать юнитами с `canFly`/`MoveCtrl`.

### 5. Подземные объекты

- `PSTATE_BIT_UNDERGROUND` вычисляется (`midPos.y + radius < groundHeight`), но это состояние для физики/запросов, а не отдельный слой рельефа. Нативное «копание под землю»/туннели отсутствует. `UNSUPPORTED`.
- `MoveCtrl` с `SetNoBlocking`/`SetPosition` позволяет провести юнит сквозь/под рельеф (коллизии с terrain не проверяются в `ScriptMoveType`, кроме `trackGround`/`trackLimits`), но это скриптовая симуляция, а не поддержка тоннелей движком. `PARTIAL` (Lua-only).

## Что можно сделать в Lua/геймплее (не нативно)

| Задача | Реалистичный обход | Ограничения |
|---|---|---|
| Траншеи, окопы, кратеры | `Spring.AdjustHeightMap`/`SetHeightMapFunc`, `craterMult` у оружия, Builder terraform | Только одна поверхность; нельзя сделать нависание; деформация пересчитывает LOS/pathfinding; на `notDeformable` карте полностью запрещено |
| «Мост» через реку | Спавн юнита/фичи с `canFly`/`MoveCtrl`, либо узкий перешеек/насыпь из heightmap, либо телепорт/скриптовое перемещение | Наземный pathfinder не увидит мост как проходимый; `GroundMoveType` упадёт/прижмётся к земле; юнит-«мост» должен быть статичным и блокировать/пропускать снаряды своей `collisionVolume`; снаряды будут сталкиваться с его объёмом |
| Тоннель/пещера | Телепорт/`MoveCtrl` между «входами», отдельная логическая карта комнат в Lua; визуально — фичи/юниты/`gl.*` | Нет нативного ground collision внутри пещеры; `LineGroundCol`/снаряды упираются в heightmap; ИИ/поиск пути наземных юнитов не понимают тоннель; `Spring.GetGroundHeight` остаётся высотой поверхности |
| Многоуровневое здание/платформы | Юниты на верхнем уровне с `canFly` + `MoveCtrl`, либо «лифт» через `Spring.SetUnitPosition`/`MoveCtrl.SetPosition`; логика столкновений в Lua | `GroundMoveType` и pathfinding игнорируют этажи; физика падения (`myGravity`) тянет вниз; `collisionVolume` 3D работает для снарядов/трасс, но не для движения наземных юнитов |
| Реки/водоёмы на разной высоте | Разный цвет/эффекты через `SetWaterParams` не меняет уровень; можно визуально имитировать фичами/`gl` и наносить урон в Lua | Вода одна плоскость `y = 0`, `GetWaterLevel` всегда 0 |
| Подземные юниты (subterranean) | Только Lua-симуляция: скрыть/сделать некликабельным (`SetUnitBlocking`, `SetUnitNoSelect`), `MoveCtrl` под землю, свои проверки столкновений | Нативная физика/трейсы/снаряды не имеют подземного слоя; LOS/высота земли не учитывают «подземность» кроме бита `PSTATE_BIT_UNDERGROUND` |

## Пример: имитация «моста» юнитом-платформой (иллюстрация)

```lua
-- Идея (PARTIAL, не запускалось): неподвижный юнит-платформа,
-- на который наземные юниты не могут заехать штатно;
-- снаряды сталкиваются с его collisionVolume, а переправа
-- реализуется телепортом/перемещением в Lua.
local function spawnBridge(x, y, z)
    local unitID = Spring.CreateUnit("bridge_platform", x, y, z, 0, Spring.GetMyTeamID())
    if unitID then
        Spring.SetUnitBlocking(unitID, true, true, true, false) -- блокирует землю и снаряды
    end
    return unitID
end
```

Для реальной переправы наземных юнитов через реку без C++ проще всего сделать узкий брод/насыпь из heightmap или использовать `MoveCtrl`/телепорт по триггеру; подробности см. в таблице выше.

## Что требует изменений в C++

Следующие возможности без патча движка недостижимы:

- **Настоящие многоуровневые поверхности/тоннели/мосты** для наземного движения и pathfinding — нужна замена heightmap-модели на multi-layer/voxel/BSP и соответствующий path graph; текущие `CReadMap`, `CGround`, `CMoveMath`, QTPFS/HAPFS ориентированы на одну heightmap-сетку.
- **Динамический уровень воды/локальные водоёмы** — `GetWaterPlaneLevel()` `consteval` возвращает 0; рендереры и геймплей завязаны на плоскость `y=0`.
- **Отдельный collision-меш террейна (overhangs)** — `CGround::LineGroundCol` и `GetHeightReal` работают только с heightmap-треугольниками; для пещер нужен дополнительный raytrace/коллизия (сейчас частично роль 3D-препятствий играют `collisionVolume` юнитов/фич и `CollisionHandler`).
- **Нативная поддержка «мостов» для ground-move/pathfinding** — нужна логика «поверхность над клеткой» в `CMoveMath`/`GroundMoveType`/QTPFS.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Мост из фич/юнитов не проходим для танков | Наземный pathfinder и `GroundMoveType` не видят поверхность над клеткой | Используйте `canFly`/`MoveCtrl`/телепорт или насыпь heightmap; см. таблицу |
| Тоннель/пещера не работают | `LineGroundCol`/`GetGroundHeight` всегда возвращают одну поверхность | Реализуйте логику комнат/телепортов в Lua; для настоящих пещер нужен C++ |
| Локальный водоём с другим уровнем не получается | Вода — плоскость `y=0`; `SetWaterParams` меняет только вид | Имитируйте визуально/уроном; локальные уровни требуют C++ |
| Снаряды не попадают в «мост»-юнит/фичу | У объекта нет `collisionVolume` или он не участвует в `CSTATE_BIT_PROJECTILES` | Настройте `collisionVolume*`; проверьте `SetUnitBlocking`/биты коллизий |
| Подземный юнит виден/получает урон от снарядов | `PSTATE_BIT_UNDERGROUND` не создаёт отдельного слоя; 3D-коллизии и LOS работают по высоте | Скрывайте/отключайте коллизии через `SetUnitBlocking`, `SetUnitNoSelect`, Lua-логику |
| Наземный юнит «проваливается»/прижимается к земле на платформе | `GroundMoveType` прижимает к `GetGroundHeight`/`waterline` | Используйте `canFly` + `MoveCtrl` или `StaticMoveType` для платформы |
| `notDeformable` мешает копать траншеи | Карта помечена недеформируемой (`DisableMapDamage`) | Уберите флаг/modoption; см. [terrain-deformation.md](terrain-deformation.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - **Heightmap:** `Ground.cpp#L18-L71` (треугольники TL→BR), `SMFFormat.h#L43-L70`, `Ground.h#L10-L65` (`GetHeightReal`, `LineGroundCol`, `GetWaterPlaneLevel` `consteval 0`). Одна поверхность на `(x,z)`.
    - **Вода:** `Ground.h#L23-L38` (`GetWaterPlaneLevel`/`GetWaterLevel` всегда 0); `water.*` влияет только на рендер/урон (`MapInfo.cpp#L229-L338`).
    - **Движение и путь:** `MoveMath.cpp#L81-L153` (`GetPosSpeedMod`), `QTPFS/NodeLayer.cpp#L113-L241` (2D XZ-клетки), `GroundMoveType.cpp` (прижатие к `GetGroundHeight`/waterline), `StaticMoveType.cpp#L32-L48`.
    - **3D-объёмы:** `CollisionHandler.cpp#L39-L115` (`DetectHit` по 3D-примитивам); `SolidObject.cpp#L108-L140` (`PSTATE_BIT_UNDERGROUND` по `midPos.y + radius < groundHeight`).
    - **MoveCtrl:** `ScriptMoveType.cpp#L98-L193` (`trackGround`/`trackLimits`), `LuaSyncedMoveCtrl.cpp#L619-L635` (`SetNoBlocking`).
    - **Терраин-деформация:** `InMapDamage`/`BasicMapDamage`; на `notDeformable` — `CDummyMapDamage` (`MapDamage.cpp#L18-L32`).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Map/Ground.*`, `rts/Map/SMF/SMFFormat.h`, `rts/Sim/MoveTypes/MoveMath/MoveMath.cpp`, `rts/Sim/Path/QTPFS/NodeLayer.cpp`, `rts/Sim/MoveTypes/StaticMoveType.cpp`, `rts/Sim/Misc/CollisionHandler.cpp`, `rts/Sim/Objects/SolidObject.cpp`, `rts/Sim/MoveTypes/ScriptMoveType.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`, `rts/Sim/MoveTypes/AAirMoveType.cpp`, `rts/Map/MapDamage.cpp`; ссылки на строки — в C++-блоке выше.

    Статус: нативные ограничения — `VERIFIED_SOURCE`; Lua-имитации — `PARTIAL` (не запускались).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedCtrl.cpp#L4184-L4223`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4184-L4223)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L299-L326`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L299-L326)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L619-L635`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L619-L635)
    - [`rts/Map/Ground.cpp#L18-L71`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L18-L71)
    - [`rts/Map/Ground.h#L10-L65`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L10-L65)
    - [`rts/Map/Ground.h#L23-L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38)
    - [`rts/Map/MapDamage.cpp#L18-L32`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L32)
    - [`rts/Map/ReadMap.h#L246-L280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L246-L280)
    - [`rts/Map/SMF/SMFFormat.h#L43-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L43-L70)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L39-L115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L39-L115)
    - [`rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L126`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L126)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L241-L246`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L241-L246)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L329-L346`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L329-L346)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L52-L76`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L52-L76)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L81-L153`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L81-L153)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L193`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L193)
    - [`rts/Sim/MoveTypes/StaticMoveType.cpp#L32-L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StaticMoveType.cpp#L32-L48)
    - [`rts/Sim/Objects/SolidObject.cpp#L108-L140`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L108-L140)
    - [`rts/Sim/Path/QTPFS/NodeLayer.cpp#L113-L241`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/NodeLayer.cpp#L113-L241)

## Связанные материалы

- [maps/index.md](index.md) — обзор карт.
- [heightmap-terrain.md](heightmap-terrain.md) — heightmap и `CGround`.
- [terrain-deformation.md](terrain-deformation.md) — траншеи/кратеры/терраформация.
- [features-start-positions.md](features-start-positions.md) — фичи из SMF.
- [movement/script-move.md](../movement/script-move.md) — `MoveCtrl`.
- [movement/naval-submarine.md](../movement/naval-submarine.md) — вода и подлодки.

## Следующий шаг

[Производительность карт →](performance.md)
