# Строители и фабрики

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`UnitDef.cpp`, `Builder.cpp`, `BuilderCAI.cpp`, `Factory.cpp`, `FactoryCAI.cpp`, `Unit.cpp`).

Строитель (`CBuilder`) вкладывает рабочую силу в постройку зданий, ремонт и реклейм, а фабрика (`CFactory`) создаёт готовых юнитов из очереди. Страница объясняет, какими полями `UnitDef` включаются эти роли и как заказать стройку или производство из Lua.

## Предикаты строителя и фабрики

`UnitDef` (`UnitDef.h#L66-L73`):

- `IsBuilderUnit()` = `builder && buildSpeed > 0 && buildDistance > 0`;
- `IsMobileBuilderUnit()` — строитель и не `IsImmobileUnit()`;
- `IsStaticBuilderUnit()` — строитель и `IsImmobileUnit()`;
- `IsBuildingUnit()` = `IsImmobileUnit() && !yardmap.empty()`;
- `IsFactoryUnit()` = `isFactory` (по умолчанию вычисляется как `canBeFactory = IsBuilderUnit() && IsBuildingUnit()`, но может быть задан явно; если `isFactory=true` без этих условий, сбрасывается с предупреждением — `UnitDef.cpp#L701`).

Отсюда:

- **Мобильный строитель (инженер/робот-строитель):** `builder=true`, `workerTime > 0` (`buildSpeed`), `buildDistance >= 38` (значение зажимается `std::max(38.f, ...)`), `canMove=true`, `speed>0`, `movementClass=...` (нужен `MoveDef`). Может также иметь `canAssist`, `canRepair`, `canReclaim`, `canResurrect`, `canCapture`, `canRestore` (последние включаются только если `builder` и соответствующий `*Speed > 0`; см. `UnitDef.cpp#L397-L421`).
- **Статический строитель:** то же, но неподвижный (`pathType == -1`, `canMove` не задан/скорость 0). Может иметь `yardMap` — тогда это здание-строитель, но не обязательно фабрика.
- **Фабрика:** неподвижный `IsBuilderUnit()` с непустым `yardMap` (поэтому `yardMap` обязателен для `IsBuildingUnit`!) и `isFactory=true`. Фабрика строит юнитов в своей выходной точке (build piece), используя `buildSpeed` как скорость строительства и `yardMap` для проходимости/открытия ворот.

## Практическая реализация: инженер и фабрика

```lua
-- units/engineer.lua (иллюстративно)
return {
    engineer = {
        name         = "Engineer",
        objectName   = "starter_builder.s3o",
        script       = "none.lua",

        builder      = true,
        workerTime   = 120,
        buildDistance = 120,
        buildRange3D = true,
        canAssist    = true,
        canBeAssisted = true,
        canRepair    = true,
        canReclaim   = true,
        canRestore   = true,
        canResurrect = true,
        canCapture   = true,
        canSelfRepair = true,
        buildOptions = { "solar", "metal_extractor", "land_factory" },

        canMove      = true,
        speed        = 40,
        maxAcc       = 0.2,
        maxDec       = 0.25,
        turnRate     = 2500,
        movementClass = "ground_small",
        footprintX   = 2,
        footprintZ   = 2,
        health       = 300,
        metalCost    = 110,
        energyCost   = 120,
        buildTime    = 10,
        customParams = { role = "builder" },
    },
}
```

```lua
-- units/land_factory.lua (иллюстративно)
return {
    land_factory = {
        name          = "Land Factory",
        objectName    = "starter_factory.s3o",
        script        = "none.lua",

        builder       = true,
        workerTime    = 300,
        buildDistance = 160,
        isFactory     = true, -- можно не указывать: вычислится автоматически
        footprintX    = 4,
        footprintZ    = 4,
        yardMap       = "cccc cccc cccc cccc",

        buildOptions  = { "scout_tank", "battle_tank" },
        health        = 4000,
        metalCost     = 700,
        energyCost    = 400,
        buildTime     = 30,
        levelGround   = true,
        activateWhenBuilt = true,
        onoffable     = true,
        showNanoFrame = true,
        showNanoSpray = true,
        customParams  = { role = "factory" },
    },
}
```

Заказ постройки из synced-гаджета использует **отрицательный** `cmdID = -unitDefID` (а не отдельной константы `CMD.BUILD`):

```lua
-- Synced-гаджет: заказать здание инженеру и юнит фабрике.
local function UnitDefID(name)
    local ud = UnitDefNames[name] -- доступно в basecontent setupdefs.lua
    return ud and ud.id or nil
end

local function OrderBuild(builderID, unitName, x, y, z, facing)
    local defID = UnitDefID(unitName)
    if not defID then return false end
    -- Для CBuilderCAI обязательны 3 координаты и facing (0..3)
    return Spring.GiveOrderToUnit(builderID, -defID, { x, y, z, facing or 0 }, 0)
end

local function OrderFactoryBuild(factoryID, unitName)
    local defID = UnitDefID(unitName)
    if not defID then return false end
    -- Фабрике параметры не нужны; команда встаёт в commandQue
    return Spring.GiveOrderToUnit(factoryID, -defID, {}, 0)
end
```

Проверка в игре: `Spring.GetUnitIsBuilding(builderID)` вернёт `unitID`/`true` во время стройки; `Spring.GetFullBuildQueue(factoryID)` покажет карту `{[unitDefID] = count}`; `Spring.GetFactoryCommands(factoryID, -1)` — очередь производства. Очередь и отмену заказов подробнее см. в [../construction/factories-and-queues.md](../construction/factories-and-queues.md).

## Поля `UnitDef`, важные для строительства

| Поле `UnitDef` | Эффект |
|---|---|
| `builder` | только при `IsBuilderUnit()`; без него `buildSpeed` игнорируется для `isBuilder` |
| `workerTime` → `buildSpeed` | базовая скорость стройки/ремонта/реклейма и др. (если не переопределены) |
| `buildDistance` | макс. дистанция до цели (минимум 38); `buildRange3D` — сферическая проверка |
| `buildTime` | время постройки в «build power × frames»; `AddBuildPower` шаг = `amount / buildTime` (масштабируется скоростью) |
| `canAssist`/`canBeAssisted` | помощь и возможность получать помощь |
| `canRepair`/`repairSpeed`/`maxRepairSpeed` | ремонт; `maxRepairSpeed` ограничивает скорость; `repairable` — можно ли ремонтировать юнит |
| `canReclaim`/`reclaimSpeed`/`reclaimable` | реклейм (см. [repair-reclaim-capture.md](repair-reclaim-capture.md)) |
| `canResurrect`/`resurrectSpeed` | ресёррект фич |
| `canCapture`/`captureSpeed`/`capturable` | захват |
| `canRestore`/`terraformSpeed`/`levelGround` | терраформинг и восстановление рельефа |
| `isFactory`/`yardMap` | фабрика и проходимость/зона постройки |
| `fullHealthFactory` | фабрика ждёт полного здоровья буилди |
| `factoryHeadingTakeoff` | ориентация вылета/выезда (используется авиацией/фабриками) |
| `showNanoFrame`/`showNanoSpray`/`nanoColor` | визуал наночастиц |
| `maxThisUnit` | лимит типа на команду |
| `canBeAssisted` | запрет помощи (soloBuilder) |

`UnitDef::CreateYardMap` (`UnitDef.cpp#L818`) разбирает символы `g,j,y,s,c,i,b,u,e,w/x/f/o` в маску `YardMapStatus` (геотермаль, открытая земля, застройка, блокировка и т. д.). Для фабрики `yardMap` обязателен хотя бы для определения `IsBuildingUnit`.

## Полезные Lua-функции

- `Spring.CreateUnit(unitDef, x, y, z, facing, teamID?, build?, flattenGround?, unitID?, builderID?)` — создание юнита; `build=true` создаёт нанофрейм с `buildProgress=0` (не требует фабрики); `Spring.DestroyUnit`.
- `Spring.TestBuildOrder(...)`, `Spring.TestBuildOrderOverlap(...)`, `Spring.Pos2BuildPos`, `Spring.ClosestBuildPos` (`LuaSyncedRead.cpp`).
- `Spring.GetUnitIsBuilding(unitID)`, `Spring.GetUnitWorkerTask(unitID)`, `Spring.GetUnitCurrentBuildPower(unitID)`, `Spring.GetUnitBuildParams(unitID)`, `Spring.GetUnitInBuildStance(unitID)`, `Spring.GetUnitNanoPieces(unitID)`.
- `Spring.GetFullBuildQueue(factoryID)` — карта `unitDefID -> count`; `Spring.GetFactoryCommands` — команды производства; `Spring.GetFactoryCounts` — агрегированные количества по `cmdID`.
- `Spring.SetUnitBuildeeRadius(unitID, radius)` (влияет на дистанцию стройки), `Spring.SetUnitMoveGoal`, `Spring.SetFactoryBuggerOff`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Строитель ничего не строит | Не выполнено одно из условий `IsBuilderUnit()`: нет `builder=true` или `workerTime=0`/`buildDistance=0` | Проверьте `UnitDefs[id].isBuilder`; `buildDistance` минимум 38, `workerTime > 0` |
| Фабрика не появляется как фабрика | Нет `yardMap` (или он пуст), либо юнит подвижный | У здания не должно быть `canMove=true`/`speed>0`; задайте `yardMap`; `isFactory` сбросится с предупреждением, если условия не выполнены |
| Предупреждение `sets isFactory but is not an immobile builder with a yardMap` | Задан `isFactory=true`, но нет `builder`/`workerTime`/`buildDistance`/`yardMap` | Добавьте поля строителя и `yardMap` либо уберите `isFactory` |
| Заказ `GiveOrderToUnit` возвращает `false` | Отрицательный `cmdID` не найден в `buildOptions` или не хватает параметров | Проверьте `buildOptions`; для строителя передайте `{x, y, z, facing}`, для фабрики — `{}` |
| `Spring.CreateUnit` с `build=true` не достраивается | Нанофрейм создан, но никто не вкладывает build power | Создавайте `build=false` или назначьте строителя/вызовите `AddBuildPower` через механику игры |
| `yardMap` обрезан/лишние символы | Неверный размер строки: низкое разрешение требует `(footprintX) × (footprintZ)` символов (так как `xsize = footprint * 2`) | Сверьте число символов с предупреждениями `CreateYardMap` в логе |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Построение зданий строителем.** `CBuilder` создаётся для мобильных и статических строителей (`CUnitHandler::NewUnit`, [`UnitHandler.cpp#L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L73)). В `CBuilder::PreInit` скорости переводятся в единицы за кадр: `buildSpeed = workerTime / GAME_SPEED`, `repairSpeed/reclaimSpeed/resurrectSpeed/captureSpeed/terraformSpeed` аналогично ([`Builder.cpp#L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103)). `range3D` (флаг `buildRange3D`) определяет, считается ли дистанция 3D или 2D.

    Ключевой цикл (`CBuilder::Update`, `Builder.cpp#L540`):

    1. **`UpdateBuild`**: проверяет, что `curBuild` в радиусе `buildDistance + buildeeRadius`, дистанция до `curBuild` не превышает `buildDistance + buildeeRadius` (для 3D — `range3D`), и что `inBuildStance` (это выставляет скрипт через `SetUnitValue(INBUILDSTANCE, 1)` / `inBuildStance`; движок проверяет `inBuildStance || true` в `UpdateBuild`, но `StartBuild` ждёт `inBuildStance` перед стартом новой стройки, [`Builder.cpp#L748`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L748)).
    2. Если цель в радиусе, `curBuildee->AddBuildPower(this, buildSpeed)` — прогресс идёт, пока цель `beingBuilt` или `health < maxHealth` (ремонт использует `repairSpeed`, ограниченный `maxRepairSpeed * 0.5 - repairAmount`). При завершении стройки/ремонта вызывается `StopBuild`.
    3. **`StartBuild`** (из `CBuilderCAI::ExecuteBuildCmd`): проверяет `TestUnitBuildSquare` (рельеф, уклон, `maxSlope`/`maxHeightDif`, вода, блокировки, `yardMap`), при необходимости терраформирует (`levelGround`, `maxHeightDif`, `terraformSpeed` и `terraformLeft`), создаёт юнита `beingBuilt=true` с `soloBuilder=this` (если `canBeAssisted=false`, иначе другие строители могут помогать), вызывает `script->StartBuilding(absHeading, pitch)` для анимации и `AllowUnitBuildStep` на каждом шаге.
    4. **Терраформирование и восстановление рельефа:** `UpdateTerraform`/`StartRestore`/`CMD_RESTORE`; поддержка `buildRange3D`; при постройке плавучих зданий/на воде терраформирование пропускается (`buildeeOnWater`).
    5. **Ассист:** `canAssist` (по умолчанию `builder`) и `canBeAssisted` (по умолчанию `true`) разрешают/запрещают помогать другим строителям; `CBuilder::CanAssistUnit` проверяет `beingBuilt`, `buildProgress < 1`, `soloBuilder == this` или `nullptr`. Если `canBeAssisted=false`, фабрика/строитель ставит `soloBuilder`, и только он может продолжать стройку.

    `CBuilder::StopBuild` (`Builder.cpp#L714`) сбрасывает цель и вызывает `script->StopBuilding()`, если `callScript=true`; при отмене/остановке стройки нанофрейм может быть уничтожен или возвращён ресурсами (см. `CBuilderCAI::ExecuteStop`/`StopBuild`).

    **Фабрики.** `CFactory` ([`Factory.cpp#L107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L107)):

    - **Очередь производства** хранится в `CFactoryCAI::newUnitCommands` (команды будущим юнитам) и `commandQue` (команды самой фабрики, например `CMD_STOP`/`CMD_WAIT`). `CFactoryCAI::buildOptions` — карта `unitDefID -> количество в очереди`.
    - **`CFactory::Update`**: очередь наночастиц, `BuggerOff` вокруг выхода (`boOffset`/`boRadius`/`boRelHeading` для разгона юнитов с площадки), открытие двора (`CanOpenYard`/`yardOpen` → `script->Activate()`), закрытие через `GAME_SPEED * (UNIT_SLOWUPDATE_RATE >> 1)` кадров простоя (`script->Deactivate()`).
    - **`StartBuild(buildeeDef)`**: берёт `buildPos = CalcBuildPos(script->QueryBuildInfo())`; если точка заблокирована другим объектом, ждёт; создаёт `CUnit` в состоянии `beingBuilt=true`, вызывает `script->StartBuilding()`.
    - **`UpdateBuild(buildee)`**: поворачивает/позиционирует нанофрейм по матрице `QueryBuildInfo()` и добавляет `buildSpeed` через `AddBuildPower`. При `CMD_WAIT` в очереди фабрики стройка приостанавливается; `fullHealthFactory=true` не даёт завершить производство, пока здоровье не восстановится.
    - **`FinishBuild`**: если юнит готов, у фабрики `AssignBuildeeOrders`: при отсутствии приказов у юнита и пустой очереди фабрики — `SendToEmptySpot` (ищет свободную точку перед фабрикой и выдаёт `CMD_MOVE`), иначе копирует `newUnitCommands` (с `SHIFT_KEY`), поворачивая `CMD_MOVE` с небольшим джиттером; уведомляет `eventHandler.UnitFromFactory(unit, factory, userOrders)`.
    - **Отмена/смерть:** `QueueBuild` проверяет лимит `maxThisUnit` и `CanBuildUnit`; `StopBuild` возвращает ресурсы за уже построенную часть (`curBuild->cost.metal * buildProgress`) и убивает нанофрейм (`reclaimed=true`, причина `DAMAGE_FACTORY_CANCEL`); `CFactory::KillUnit` убивает текущего буилди; `ChangeTeam` фабрики переносит и текущего буилди.
    - `CFactory::PreInit` задаёт `boOffset/boRadius` от радиуса модели и `buildSpeed = ud->buildSpeed / GAME_SPEED`.

    **`yardMap`.** `UnitDef::CreateYardMap` ([`UnitDef.cpp#L818`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L818)) читает строку `yardMap` и строит `yardmap` размера `xsize*zsize` (в клетках карты; `xsize = footprintX * SPRING_FOOTPRINT_SCALE`, `zsize = footprintZ * SPRING_FOOTPRINT_SCALE`, `SPRING_FOOTPRINT_SCALE = 2`; для `footprintX=2` получается `xsize=4`, и низкорезольная строка `yardMap` должна содержать `xsize/2 × zsize/2 = 2×2` символов). Символы: `g` — геотермальная зона (требует `needGeo=true`, `yardmap` для `IsBuildingUnit`); `j` — геотермальная + stackable; `y` — открытая земля (проходима/застраиваема); `s` — stackable (`YARDMAP_STACKABLE = 1`): постройка может располагаться поверх `YARDMAP_BLOCKED`; условие `yardmap[ymIdx] <= YARDMAP_STACKABLE` проверяется в `GameHelper.cpp#L1435`/`QueuedBuildOverlap.cpp#L96-L105`; `c` — двор фабрики/здание (занимает, блокирует); `i` — инвертированный двор; `b` — только для постройки (buildonly); `u` — не застраиваемо (unbuildable); `e` — только выход (exit only, для проходов фабрик); `w`, `x`, `f`, `o` — заблокировано. Префикс `h` в начале включает высокое разрешение (`highResMap`); тогда `ymSize = xsize*zsize`, иначе `(xsize>>1)*(zsize>>1)`. Для фабрики важно, чтобы `yardMap` допускал размещение буилди и открытие ворот (`CanOpenYard`/`CanCloseYard` в `GroundBlockingObjectMap`). `needGeo` выставляется только наличием `g`/`j` в `yardMap`, а не отдельным ключом `needGeo`.

    `footprintX/footprintZ` также задают `xsize`/`zsize` и поворот при `buildFacing` (`CUnit::PreInit`: `xsize = (facing&1)==0 ? def.xsize : def.zsize`).

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/UnitTypes/Builder.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103) — `PreInit`, `Update`, `StartBuild`, `StopBuild`.
    - [`rts/Sim/Units/CommandAI/BuilderCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L126) — команды и выбор целей.
    - [`rts/Sim/Units/UnitTypes/Factory.cpp#L107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L107) — фабрика.
    - [`rts/Sim/Units/UnitDef.cpp#L357-L421`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L357) — поля строителя.
    - [`rts/Sim/Units/UnitDef.cpp#L818`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L818) — `CreateYardMap`.
    - [`rts/Sim/Units/UnitHandler.cpp#L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L73) — выбор `CBuilder`.
    - В примере `land_factory` указан `yardMap` из 16 символов; проверьте соответствие модели и размещению на карте — отдельным запуском пример не проверялся.

## Связанные материалы

- [Команды](commands.md) · [Жизненный цикл](lifecycle.md) · [Ремонт/реклейм/захват](repair-reclaim-capture.md) · [Здания и фабрики](unit-types-buildings-factories.md) · [Инженеры и строители](unit-types-engineers-builders.md)
- [Определения `UnitDef`](../definitions/unitdefs/index.md) · [Анимации: `StartBuilding`/`QueryBuildInfo`/`QueryNanoPiece`](../animations/events-callins.md)
- [Строительство: фабрики и очереди](../construction/factories-and-queues.md) · [Создать юнит (cookbook)](../cookbook/create-unit.md)

## Следующий шаг

Изучите [ремонт, реклейм, ресёррект и захват](repair-reclaim-capture.md) — остальные способности строителя.
