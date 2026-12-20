# Инженеры и строители (Builder)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`UnitDef.cpp`, `UnitDef.h`, `Builder.cpp`, `BuilderCAI.cpp`). Механика стройки/ассиста/ремонта — [builders-and-factories.md](builders-and-factories.md), [repair-reclaim-capture.md](repair-reclaim-capture.md).

Инженер — мобильный юнит с `builder = true`, который строит здания, помогает фабрикам, ремонтирует и реклеймит. Страница показывает, какими полями `UnitDef` включаются способности строителя, как задать скорости и дистанцию и как управлять строителем из Lua.

## Как движок определяет строителя

- `builder = true` **и** `workerTime > 0` (`buildSpeed`) **и** `buildDistance > 0` (в коде минимум 38: `buildDistance = max(38, getFloat("buildDistance",128))`, [`UnitDef.cpp#L357-L365`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L357)).
- `builder` маскируется: `builder &= IsBuilderUnit()` — если условия не выполнены, флаг сбрасывается в `false` (`UnitDef.cpp#L365`).
- Мобильный строитель: дополнительно `canMove=true`, `speed>0`, `movementClass=...` (нужен `MoveDef`); `IsMobileBuilderUnit()` = `IsBuilderUnit() && !IsImmobileUnit()`. `CUnitHandler::NewUnit` → `CBuilder`; `CUnitLoader::NewCommandAI` → `CBuilderCAI` (наследник `CMobileCAI`, получает мобильные приказы).
- Статический строитель: `IsStaticBuilderUnit()` = `IsBuilderUnit() && IsImmobileUnit()` (нет MoveDef: не задавайте `canMove/speed`), `CBuilder` + `CBuilderCAI`. Если у него есть непустой `yardMap`, он ещё и `IsBuildingUnit()`.
- Скорости (`UnitDef`, читаются в `UnitDef.cpp#L363-L372`):

| Поле входа | Поле `UnitDef` | По умолчанию | Назначение |
|---|---|---|---|
| `workerTime` | `buildSpeed` | 0 | базовая скорость стройки (внутри `CBuilder` делится на `GAME_SPEED=30`) |
| `repairSpeed` | `repairSpeed` | = `buildSpeed` | скорость ремонта |
| `maxRepairSpeed` | `maxRepairSpeed` | `1e20` | предел суммарного ремонта (`repairAmount`) |
| `reclaimSpeed` | `reclaimSpeed` | = `buildSpeed` | скорость реклейма |
| `resurrectSpeed` | `resurrectSpeed` | = `buildSpeed` | скорость ресёрректа |
| `captureSpeed` | `captureSpeed` | = `buildSpeed` | скорость захвата |
| `terraformSpeed` | `terraformSpeed` | = `buildSpeed` | скорость терраформирования/восстановления рельефа |
| `buildDistance` | `buildDistance` | 128 (мин. 38) | дистанция до цели стройки/реклейма/ремонта (2D или 3D при `buildRange3D=true`) |
| `buildRange3D` | `buildRange3D` | false | использовать 3D-дистанцию вместо 2D |
| `buildeeBuildRadius` | `buildeeBuildRadius` | -1 | переопределение радиуса цели для расчёта дистанции; -1 — радиус модели/коллизии |

## Флаги способностей

`UnitDef.cpp#L397-L421`:

- `canRepair = getBool("canRepair", builder) && repairSpeed > 0`;
- `canReclaim = getBool("canReclaim", builder) && reclaimSpeed > 0`;
- `canRestore = getBool("canRestore", builder) && terraformSpeed > 0`;
- `canCapture = getBool("canCapture", false) && captureSpeed > 0`;
- `canResurrect = getBool("canResurrect", false) && resurrectSpeed > 0`;
- `canAssist = getBool("canAssist", builder)`;
- `canBeAssisted = getBool("canBeAssisted", true)`;
- `canSelfRepair = getBool("canSelfRepair", false)`.

Особенности:

- `canAssist=false` у мобильного строителя: он может начать стройку (создать нанофрейм) и вкладывать build power, но не может помогать чужим нанофреймам и возобновлять прерванную стройку (см. комментарий в `UnitDef.cpp#L405-L413` и `CBuilder::CanAssistUnit`, `Builder.cpp#L121`).
- `canBeAssisted=false` у цели/строителя: при старте стройки/производства ставится `soloBuilder`, другие строители не могут помогать.
- `canSelfRepair` требуется, чтобы `CMD_REPAIR` на самого себя работал (`BuilderCAI.cpp#L805-L812`).
- `repairable`/`reclaimable`/`capturable` — свойства *цели*, а не строителя (по умолчанию все `true`).

## Поведение `CBuilderCAI` и `CBuilder`

- `CBuilderCAI` расширяет `CMobileCAI` командами `CMD_REPAIR`, `CMD_RECLAIM`, `CMD_RESTORE`, `CMD_RESURRECT`, `CMD_CAPTURE` и build-командами (отрицательные ID `-unitDefID`). Для каждой доступной способности добавляет `SCommandDescription` в `possibleCommands` (`BuilderCAI.cpp#L126-L220`).
- `ExecuteBuildCmd` проверяет `buildOptions` (какие юниты доступны), ищет свободное место (`TestUnitBuildSquare`), подходит на `buildDistance` и `StartBuild` (см. `BuilderCAI.cpp#L606-L760`). Если на месте стройки фича — пытается реклеймить её (`ReclaimFeature`), а если это обломок того же типа (`bi.def->wreckName == feature->def->name`) — останавливается.
- `CBuilder::Update`: вызывает `UpdateTerraform`, `UpdateBuild`, `UpdateReclaim`, `UpdateResurrect`, `UpdateCapture` в зависимости от текущей цели (`Builder.cpp#L540`). `inBuildStance` — флаг из скрипта (`SetUnitValue(COB.INBUILDSTANCE, 1/0)`), который переводит строителя в стойку стройки; `ScriptStartBuilding(pos, silent)` вызывает `script->StartBuilding(heading, pitch)` только если у скрипта есть `StartBuilding` (`HasStartBuilding`, `Builder.cpp#L943`); без него `StartBuild` не ждёт стойки (`inWaitStance=false`). В Lua unit script framework (`unit_script.lua`) `StartBuilding` — обычный callin, если он определён; для строителя без `StartBuilding` движок не блокирует старт.
- `inBuildStance` сбрасывается при `StopBuild`; `CBuilder::StopBuild(callScript)` вызывает `script->StopBuilding()`, удаляет зависимости и обнуляет `curBuild/curReclaim/curResurrect/curCapture` (`Builder.cpp#L714-L746`).
- `CBuilder::CreateNanoParticle` — эффект наночастиц; выбор частей: `QueryNanoPiece()` через `CNanoPieceCache` (до `MAX_QUERYNANOPIECE_CALLS` опросов с добавлением частей в кэш; `NanoPieceCache.cpp#L26-L45`), либо `Spring.SetUnitNanoPieces(unitID, {...})` (1-based индексы частей модели).

## Полезные Lua API для строителей

- `Spring.GetUnitBuildParams(unitID, "buildDistance"|"buildRange"|"buildRange3D")` — возвращает одно значение: число дистанции или boolean для `buildRange3D` (только для `CBuilder`; иначе nil) (`LuaSyncedRead.cpp#L4880-L4920`); `Spring.GetUnitWorkerTask(unitID)` → `cmdID, targetID`; `Spring.GetUnitIsBuilding(unitID)`; `Spring.GetUnitCurrentBuildPower(unitID)`; `Spring.GetUnitInBuildStance(unitID)`.
- `Spring.SetUnitBuildSpeed(builderID, buildSpeed, repairSpeed?, reclaimSpeed?, captureSpeed?, terraformSpeed?)` — изменяет скорости на лету (`CBuilder`/`CFactory`; для `CFactory` задаётся только `buildSpeed`); **параметра `resurrectSpeed` в этой функции нет** (`LuaSyncedCtrl.cpp#L3277-L3324`).
- `Spring.SetUnitBuildParams(unitID, "buildDistance"|"buildRange"|"buildRange3D", value)` — одна пара ключ/значение (`LuaSyncedCtrl.cpp#L3244-L3274`).
- `Spring.SetUnitNanoPieces(unitID, {piece1, piece2, ...})` — задать список piece-индексов для наночастиц (заменяет опрос `QueryNanoPiece` и останавливает polling `NanoPieceCache`; значения таблицы — **1-based** индексы частей модели: в коде вычитается 1, `LuaSyncedCtrl.cpp#L3338-L3385`).
- `Spring.GetUnitNanoPieces(unitID)` — массив piece-индексов.
- `Spring.GetUnitEffectiveBuildRange(unitID[, targetRadius])`.
- `Spring.SetUnitBuildeeRadius(unitID, radius)` — переопределить `buildeeRadius`.

## Пример мобильного инженера (иллюстративно)

```lua
-- units/engineer.lua (не запускалось)
local unitDef = {
    name         = "engineer",
    humanName    = "Engineer",
    objectName   = "engineer.s3o",
    script       = "engineer.lua",
    builder      = true,
    workerTime   = 120,          -- buildSpeed
    repairSpeed  = 200,
    reclaimSpeed = 240,
    resurrectSpeed = 60,
    captureSpeed = 80,
    terraformSpeed = 60,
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

    canMove      = true,
    speed        = 40,
    rSpeed       = 25,
    maxAcc       = 0.2,
    maxDec       = 0.25,
    turnRate     = 2500,
    movementClass = "KBot1",
    footprintX   = 1,
    footprintZ   = 1,
    health       = 300,
    metalCost    = 110,
    energyCost   = 120,
    buildTime    = 10,
    buildOptions = { "solar", "metal_extractor", "land_factory", "turret_basic" },
    customParams = { role = "builder" },
}
return { engineer = unitDef }
```

### Проверка способностей из Lua

```lua
local ud = UnitDefs[Spring.GetUnitDefID(builderID)]
Spring.Echo("isBuilder:", ud.isBuilder, "isMobileBuilder:", ud.isMobileBuilder,
            "buildSpeed:", ud.buildSpeed, "buildDistance:", ud.buildDistance)
local range = Spring.GetUnitBuildParams(builderID, "buildDistance")
local taskCmd, targetID = Spring.GetUnitWorkerTask(builderID)
Spring.Echo("range:", range, "task:", taskCmd, targetID)
```

Ожидаемый результат в игре: `ud.isBuilder == true`, `GetUnitBuildParams(...)` возвращает число `>= 38`, а после приказа постройки (`-unitDefID`) `GetUnitWorkerTask` показывает команду и цель. В шаблоне `rts-starter` есть `aurora_builder`/`ember_builder` с `builder = true`, `workertime = 10`, `builddistance = 120`, `buildoptions` на фабрику и генератор.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Инженер не строитель (`ud.isBuilder == false`) | Не выполнено одно из условий: `builder=true`, `workerTime>0`, `buildDistance>0`; либо `workerTime`/`buildDistance` равны 0 | Задайте `builder=true`, `workerTime > 0`, `buildDistance >= 38` |
| Инженер не может начать стройку | `canAssist=false` (не может ставить/продолжать чужие нанофреймы) или нет `buildOptions` | Проверьте флаги способностей и список `buildOptions` |
| `canCapture`/`canResurrect` не включаются | По умолчанию они `false`; нужен явный `canCapture=true`/`canResurrect=true` и `*Speed > 0` | Добавьте флаги и скорости; `canRepair`/`canReclaim`/`canRestore` по умолчанию следуют за `builder` |
| `canSelfRepair=true`, но сам себя не чинит | Нужен приказ `CMD_REPAIR` на собственный ID; автоматического ремонта нет | Отправьте `Spring.GiveOrderToUnit(unitID, CMD.REPAIR, { unitID }, 0)` |
| `maxRepairSpeed` в Lua равен `repairSpeed` | Особенность прокси `UnitDefs[id].maxRepairSpeed` в `2026.11.11` (`LuaUnitDefs.cpp#L762` привязан к `ud.repairSpeed`) | Не полагайтесь на Lua-поле для чтения `maxRepairSpeed`; сверяйтесь с конфигом |
| `SetUnitBuildSpeed` не меняет скорость ресёрректа | В функции нет параметра `resurrectSpeed` | Используйте доступные параметры или пересоздайте/настройте иначе |
| Наночастицы появляются не из тех частей | `SetUnitNanoPieces` ожидает **1-based** индексы частей модели | Передавайте индексы как в `piece()` Lua-скрипта; `QueryNanoPiece` опрашивается, если `SetUnitNanoPieces` не вызван |
| `GetUnitBuildParams` возвращает nil | Юнит не `CBuilder` (например, `CFactory`) | Для фабрики используйте `UnitDefs`/`GetFullBuildQueue` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `UnitDef.cpp#L357-L372`: `buildDistance = max(38, GetFloat("buildDistance", 128))`; `buildSpeed = GetFloat("workerTime", 0)`; `builder = GetBool("builder", false) & IsBuilderUnit()`; `repairSpeed`/`reclaimSpeed`/`resurrectSpeed`/`captureSpeed`/`terraformSpeed` по умолчанию = `buildSpeed`; `maxRepairSpeed` default `1e20`.
    - `UnitDef.cpp#L397-L421`: `canRepair/canReclaim/canRestore` default `builder` and require speed > 0; `canCapture/canResurrect` default `false` and require speed > 0; `canAssist` default `builder`; `canBeAssisted` default `true`; `canSelfRepair` default `false`; `repairable/reclaimable/capturable` default `true`.
    - `CBuilder::PreInit` (`Builder.cpp#L103`): скорости делятся на `GAME_SPEED=30`; `CBuilder::Update` (`#L540`) вызывает `UpdateTerraform`/`UpdateBuild`/`UpdateReclaim`/`UpdateResurrect`/`UpdateCapture`; `CBuilder::StopBuild` (`#L714-L746`) сбрасывает цель и вызывает `StopBuilding`; `CBuilder::CanAssistUnit` (`#L121`) проверяет `beingBuilt`/`buildProgress < 1`/`soloBuilder`; `ScriptStartBuilding`/`HasStartBuilding` (`#L943`).
    - `CBuilderCAI::ExecuteBuildCmd` (`BuilderCAI.cpp#L606-L760`): `TestUnitBuildSquare`, `buildDistance`, `StartBuild`, `ReclaimFeature` при фиче на месте стройки и проверка `wreckName`.
    - `Spring.GetUnitBuildParams` (`LuaSyncedRead.cpp#L4880-L4920`); `Spring.SetUnitBuildSpeed` (`LuaSyncedCtrl.cpp#L3277-L3324`) — для `CFactory` только `buildSpeed`, без `resurrectSpeed`; `Spring.SetUnitBuildParams` (`#L3244-L3274`); `Spring.SetUnitNanoPieces` (`#L3338-L3385`) — вычитает 1 из 1-based индексов; `CNanoPieceCache` (`NanoPieceCache.cpp#L26-L45`).
    - `LuaUnitDefs.cpp#L762`: `ADD_FLOAT("maxRepairSpeed", ud.repairSpeed)` — подтверждённая особенность Lua-прокси.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/UnitTypes/Builder.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103)
    - [`rts/Sim/Units/CommandAI/BuilderCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L126)
    - [`rts/Sim/Units/UnitDef.cpp#L357-L421`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L357)
    - [Строители и фабрики](builders-and-factories.md) · [Ремонт/реклейм/захват](repair-reclaim-capture.md)
    - [`rts/Lua/LuaUnitDefs.cpp#L762`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L762) — особенность `maxRepairSpeed`.
    - Пример `engineer` иллюстративный, не запускался; `rts-starter` builder проверен headless-запуском (`VERIFIED_RUNTIME` для спавна/загрузки).

## Связанные материалы

- [Строители и фабрики](builders-and-factories.md) · [Ремонт, реклейм, ресёррект, захват](repair-reclaim-capture.md) · [Здания и фабрики](unit-types-buildings-factories.md)
- [Команды](commands.md) · [Жизненный цикл](lifecycle.md) · [UnitDef reference](../definitions/unitdefs/reference.md)
- [Строительство: ремонт и помощь](../construction/repair-reclaim-assist.md) · [Примеры для юнитов](examples.md)

## Следующий шаг

Изучите [ресурсодобывающие здания](unit-types-resource-extractors.md).
