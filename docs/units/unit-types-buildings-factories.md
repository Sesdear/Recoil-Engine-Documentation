# Здания и фабрики

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`UnitDef.cpp`, `UnitDef.h`, `UnitDef.cpp#L818-L895`, `Factory.cpp`, `Unit.cpp`).

Здание — неподвижный юнит с `yardMap`, а фабрика — здание-строитель, которое производит юнитов из очереди. Страница объясняет, какие поля `UnitDef` делают юнит зданием или фабрикой, как устроен `yardMap` и как собрать рабочую фабрику и геотермальную станцию.

## Признаки здания и фабрики

- `UnitDef::IsImmobileUnit()` = `pathType == -1U && !canfly && speed <= 0.0f` (`UnitDef.h#L68`). `pathType` остаётся `-1`, если `RequireMoveDef()` ложно (`canMove && speed > 0 && !canFly`). Поэтому для здания **не задавайте** `canMove=true` или `speed>0` (иначе потребуется `movementClass` и юнит станет `CGroundMoveType`); `canFly` также не должен быть `true`.
- `IsBuildingUnit()` = `IsImmobileUnit() && !yardmap.empty()` (`UnitDef.h#L68`). **Без `yardMap` здание не считается зданием** (`IsBuildingUnit=false`), и `isFactory` по умолчанию не включится.
- `IsFactoryUnit()` = `isFactory`; по умолчанию `canBeFactory = IsBuilderUnit() && IsBuildingUnit()`, т.е. `builder=true && buildSpeed>0 && buildDistance>0 && IsBuildingUnit()`. Если `isFactory=true` без этих условий — предупреждение и сброс флага (`UnitDef.cpp#L681-L688`).
- `CUnitHandler::NewUnit`: `IsFactoryUnit()` → `CFactory`; иначе `IsStaticBuilderUnit()` → `CBuilder`; иначе `IsBuildingUnit() && IsExtractorUnit()` → `CExtractorBuilding`; иначе `CUnit`.
- `CUnitLoader::NewCommandAI`: фабрика → `CFactoryCAI`; мобильный/статический строитель (`IsMobileBuilderUnit() || IsStaticBuilderUnit()`) → `CBuilderCAI`; иначе `CMobileCAI` для мобильных/летающих/транспортов и `CCommandAI` для прочих зданий (`UnitLoader.cpp#L44-L67`).

Проверка из Lua:

```lua
local ud = UnitDefs[unitDefID]
Spring.Echo(ud.name, "building:", ud.isBuilding, "factory:", ud.isFactory, "extractor:", ud.isExtractor, "needGeo:", ud.needGeo)
```

## `yardMap`

`UnitDef::CreateYardMap` ([`UnitDef.cpp#L818`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L818)) читает строку `yardMap` и строит `yardmap` размера `xsize*zsize` (в клетках карты; `xsize = footprintX * SPRING_FOOTPRINT_SCALE`, `zsize = footprintZ * SPRING_FOOTPRINT_SCALE`, `SPRING_FOOTPRINT_SCALE = 2`; для `footprintX=2` получается `xsize=4`, и низкорезольная строка `yardMap` должна содержать `xsize/2 × zsize/2 = 2×2` символов).

Символы:

- `g` — геотермальная зона (требует `needGeo=true`, `yardmap` для `IsBuildingUnit`); `j` — геотермальная + stackable;
- `y` — открытая земля (проходима/застраиваема);
- `s` — stackable (`YARDMAP_STACKABLE = 1`): постройка может располагаться поверх `YARDMAP_BLOCKED`; условие `yardmap[ymIdx] <= YARDMAP_STACKABLE` проверяется в `GameHelper.cpp#L1435`/`QueuedBuildOverlap.cpp#L96-L105`;
- `c` — двор фабрики/здание (занимает, блокирует);
- `i` — инвертированный двор;
- `b` — только для постройки (buildonly);
- `u` — не застраиваемо (unbuildable);
- `e` — только выход (exit only, для проходов фабрик);
- `w`, `x`, `f`, `o` — заблокировано.

Префикс `h` в начале включает высокое разрешение (`highResMap`); тогда `ymSize = xsize*zsize`, иначе `(xsize>>1)*(zsize>>1)`. Для фабрики важно, чтобы `yardMap` допускал размещение буилди и открытие ворот (`CanOpenYard`/`CanCloseYard` в `GroundBlockingObjectMap`). `needGeo` выставляется только наличием `g`/`j` в `yardMap`, а не отдельным ключом `needGeo`.

`footprintX/footprintZ` также задают `xsize`/`zsize` и поворот при `buildFacing` (`CUnit::PreInit`: `xsize = (facing&1)==0 ? def.xsize : def.zsize`).

## Ориентация, основание и рельеф

- `upright`: по умолчанию `false`; для неподвижного юнита без `MoveDef` (`moveDef == nullptr`) выставляется `upright |= !canfly`, то есть у здания `true`. `levelGround` (по умолчанию `true`): здание выравнивает площадку при постройке, если `levelGround=true` и `!mapDamage->Disabled()` (`Unit.cpp`, `Builder.cpp#L889-L916`). `maxHeightDif` ограничивает перепад высот площадки: он вычисляется из входного ключа `UnitDef` `maxSlope` (градусы, clamp 0..89) как `40 * tan(maxSlope * DEG_TO_RAD)` (`UnitDef.cpp#L424-L428`), а не из `MoveDef.maxSlope`.
- `blocking` (`collidable`), `collide`, `blockHeightChanges` (зависит от `levelGround`), `buildingMask` (бит-маска блокировки местности; по умолчанию 1), `leavesGhost` (по умолчанию `IsBuildingUnit()`), `useBuildingGroundDecal` + `buildingDecalType/SizeX/SizeY/DecaySpeed` (`UnitDef::decalDef`), `showNanoFrame`, `showNanoSpray`, `nanoColor`.
- `activateWhenBuilt`: вызвать `Activate()` после завершения стройки (`FinishedBuilding`, `Unit.cpp#L450`); `onoffable` — доступность `CMD_ONOFF`. `targfac` (`isTargetingUpgrade`) — уменьшение ошибки радара при активном здании.
- `factoryHeadingTakeoff` (по умолчанию true) — используется фабриками/авиацией при вылете; `fullHealthFactory` — фабрика не выпускает недоремонтированный юнит; `isFeature` — здание превращается в фичу при завершении (см. `FinishedBuilding`).

## Фабрика

- В `UnitDef`: `builder=true`, `workerTime > 0`, `buildDistance >= 38`, `yardMap`, `isFactory=true` (или авто). `buildSpeed` фабрики используется как мощность стройки буилди (`CFactory::buildSpeed = unitDef->buildSpeed / GAME_SPEED`).
- Очередь юнитов задаётся `buildOptions` — массив имён `UnitDef`: `buildOptions = { "unit_a", "unit_b", ... }` (`UnitDef.cpp#L713-L720`, `buildsTable.GetMap(buildOptions)` с `std::unordered_map<int, std::string>`); `CleanBuildOptions` удаляет несуществующие элементы. В Lua `UnitDefs[id].buildOptions` возвращает массив ID; `Spring.GetFullBuildQueue(factoryID)` — `{[unitDefID]=count}`.
- Фабрика строит на `QueryBuildInfo()` (piece, задаваемый скриптом), выравнивает нанофрейм по матрице piece; `buildFacing`/`buildPieceMat` определяют точку выхода. `SendToEmptySpot` ищет свободное место перед фабрикой по `frontdir`/`rightdir`; `boOffset`/`boRadius`/`boRelHeading` — параметры `BuggerOff` вокруг выхода.
- `CFactory::KillUnit` убивает текущего буилди (`reclaimed=true`, причина `DAMAGE_FACTORY_KILLED`); `StopBuild` возвращает металл за прогресс и убивает нанофрейм (`DAMAGE_FACTORY_CANCEL`). Штатный выход готового юнита: `FinishBuild` → `AssignBuildeeOrders` → `UnitFromFactory`.
- `Spring.CreateUnit` умеет создать юнит сразу в `build=true` без фабрики; `Spring.GetFullBuildQueue`/`GetFactoryCommands` читают очередь фабрики; `Spring.SetFactoryBuggerOff`.

## Пример здания и фабрики (иллюстративно)

```lua
-- units/factory.lua (не запускалось; проверяйте footprint/yardMap под свою модель)
local factoryDef = {
    name          = "land_factory",
    objectName    = "land_factory.s3o",
    script        = "land_factory.lua",
    builder       = true,
    workerTime    = 300,
    buildDistance = 160,
    isFactory     = true,
    footprintX    = 4,     -- xsize = 8
    footprintZ    = 4,     -- zsize = 8
    -- низкое разрешение: (xsize/2) x (zsize/2) = 4x4 = 16 символов;
    -- 'c' — цех, 'e' — выход, 'y' — открытая земля
    yardMap       = "ccee ccee yyyy yyyy",
    health        = 4000,
    metalCost     = 700,
    energyCost    = 400,
    buildTime     = 30,
    levelGround   = true,
    activateWhenBuilt = true,
    onoffable     = true,
    showNanoFrame = true,
    showNanoSpray = true,
    buildOptions  = { "light_tank", "battle_tank" },
    customParams  = { role = "factory" },
}

local plantDef = {
    name          = "geo_plant",
    objectName    = "geo_plant.s3o",
    footprintX    = 2,
    footprintZ    = 2,
    -- 'g' в yardMap требует геотермальную площадку и выставляет needGeo=true;
    -- footprint 2x2 => xsize=zsize=4 => низкорезная сетка 2x2 = 4 символа (пробелы игнорируются)
    yardMap       = "g g g g",
    builder       = true,       -- если здание умеет строить/помогать; иначе false
    workerTime    = 0,          -- без строительства: будет просто зданием
    health        = 1800,
    metalCost     = 300,
    energyCost    = 200,
    buildTime     = 20,
    activateWhenBuilt = true,
    customParams  = { role = "geothermal" },
}
return { land_factory = factoryDef, geo_plant = plantDef }
```

### Проверка в игре

1. Убедитесь, что в `gamedata/` есть `movedefs.lua` и определения юнитов `light_tank`/`battle_tank` из `buildOptions` (или замените на существующие, например `aurora_tank` из `rts-starter`).
2. Создайте здание через `/cheat` + `/give land_factory` или постройте строителем; проверьте, что `UnitDefs[id].isFactory == true` и `UnitDefs[id].isBuilding == true`.
3. Закажите производство: `Spring.GiveOrderToUnit(factoryID, -unitDefID, {}, 0)`; проверьте `Spring.GetFullBuildQueue(factoryID)` и появление юнита после завершения.
4. Для `geo_plant` убедитесь, что в `UnitDefs[id].needGeo == true` (появилось из-за `g` в `yardMap`), и ставьте здание только на геотермальный источник.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Здание не считается зданием (`isBuilding == false`) | Нет `yardMap` или юнит подвижный (`canMove=true`, `speed>0`, `canFly=true`) | Задайте непустой `yardMap` и уберите движение/полёт |
| `sets isFactory but is not an immobile builder with a yardMap` | `isFactory=true`, но не выполнены `builder`, `workerTime>0`, `buildDistance>0`, `yardMap` | Добавьте поля или уберите `isFactory=true` |
| `yardMap` обрезан/лишние символы | Неверное число символов: для `footprintX=4` нужно `4×4=16` символов низкого разрешения | Сверьте длину с предупреждениями в логе; пробелы игнорируются |
| `needGeo` не включается | В `yardMap` нет `g`/`j`; ключ `needGeo` в конфиге не читается | Добавьте `g` в `yardMap` (для 2×2: `"g g g g"`) |
| Фабрика не производит юнит | `buildOptions` пуст/юниты не найдены (удалены `CleanBuildOptions`) или не хватает ресурсов | Проверьте `UnitDefs[id].buildOptions` и лог загрузки; используйте `Spring.GetFullBuildQueue` |
| Постройка на склоне не удаётся | `levelGround`/`maxSlope` (`maxHeightDif`) или `maxWaterDepth`/вода | Настройте `maxSlope` у здания (он задаёт `maxHeightDif`, а не проходимость) и `levelGround` |
| `activateWhenBuilt` не срабатывает | Стройка не завершена или скрипт не вызвал `Activate` | Дождитесь `UnitFinished`; проверьте `UnitDefs[id].activateWhenBuilt` и работу скрипта (`Activate`/`Deactivate` call-in) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CUnitHandler::NewUnit` (`UnitHandler.cpp#L73`): порядок проверки — `IsFactoryUnit()` → `CFactory`; `IsStaticBuilderUnit()` → `CBuilder`; `IsBuildingUnit() && IsExtractorUnit()` → `CExtractorBuilding`; иначе `CUnit`. `CUnitLoader::NewCommandAI` (`UnitLoader.cpp#L44-L67`) — `CFactoryCAI`, `CBuilderCAI`, `CMobileCAI`, `CCommandAI`.
    - `UnitDef.cpp#L681-L688`: `canBeFactory = IsBuilderUnit() && IsBuildingUnit()`; `isFactory = GetBool("isFactory", canBeFactory)`; при `isFactory && !canBeFactory` — предупреждение и `isFactory = false`.
    - `CreateYardMap` (`UnitDef.cpp#L818-L895`): `highResMap = tolower(yardMapStr[0]) == 'h'`; `hxSize = xsize >> (1 - highResMap)`, `hzSize = zsize >> (1 - highResMap)`; массив `defYardMap` размера 256×256, предупреждения о лишних/недостающих символах; символы `g/j/y/s/c/i/b/u/e/w/x/f/o` → `YARDMAP_*`; `g`/`j` выставляют `needGeo = true`; результат апсэмплится 2:1 в `yardmap[xsize*zsize]` для низкого разрешения.
    - `CUnit::PreInit`: `xsize = (facing & 1) == 0 ? def.xsize : def.zsize`; `upright |= !canfly` для юнитов без `MoveDef`; `maxHeightDif = 40 * tan(clamp(maxSlope, 0, 89) * DEG_TO_RAD)` (`UnitDef.cpp#L424-L428`).
    - `CFactory` (`Factory.cpp#L107`): очередь производства в `CFactoryCAI::newUnitCommands` + `commandQue`; `buildSpeed = unitDef->buildSpeed / GAME_SPEED`; `StartBuild`/`UpdateBuild`/`FinishBuild`; `AssignBuildeeOrders` копирует `newUnitCommands` с `SHIFT_KEY`; `SendToEmptySpot`; `StopBuild`/`KillUnit` причины `DAMAGE_FACTORY_CANCEL`/`DAMAGE_FACTORY_KILLED`.
    - `FinishedBuilding` (`Unit.cpp#L429-L450`): применяет `storage`, вызывает `Activate()` при `activateWhenBuilt`, уведомляет `UnitFinished`; `isFeature=true` создаёт фичу через `featureHandler.CreateWreckage(...)`.
    - `needGeo`: `UnitDef.needGeo` — вычисляемое поле Lua (`LuaUnitDefs.cpp`), входной ключ `needGeo` не читается; `CreateYardMap` выставляет `needGeo` только для `g`/`j`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/UnitDef.cpp#L660-L720` — building/yardMap/factory](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L660)
    - [`rts/Sim/Units/UnitDef.cpp#L818` — CreateYardMap](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L818)
    - [`rts/Sim/Units/UnitTypes/Factory.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L107)
    - [Строители и фабрики](builders-and-factories.md) · [Ресурсодобывающие здания](unit-types-resource-extractors.md)
    - Примеры `factory`/`geo_plant` иллюстративные, не запускались; `yardMap` требует проверки под конкретную модель/карту.

## Связанные материалы

- [Строители и фабрики](builders-and-factories.md) · [Ресурсодобывающие здания](unit-types-resource-extractors.md) · [Жизненный цикл](lifecycle.md)
- [Команды](commands.md) · [Строительство: фабрики и очереди](../construction/factories-and-queues.md) · [UnitDef reference](../definitions/unitdefs/reference.md)
- [Примеры для юнитов](examples.md) · [`examples/templates/rts-starter`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md)

## Следующий шаг

Изучите [инженеров и строителей](unit-types-engineers-builders.md) или [ресурсодобывающие здания](unit-types-resource-extractors.md).
